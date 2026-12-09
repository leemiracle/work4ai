<!-- source: DeepWiki mcp.deepwiki.com · repo breizhn/DTLN · page 6 Pretrained Models · fetched 2026-12-09 -->

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [pretrained_model/DTLN_norm_500h_saved_model/saved_model.pb](pretrained_model/DTLN_norm_500h_saved_model/saved_model.pb)
- [pretrained_model/model_quant_1.tflite](pretrained_model/model_quant_1.tflite)
- [pretrained_model/model_quant_2.tflite](pretrained_model/model_quant_2.tflite)

</details>



This page provides an overview of the pretrained models available in the DTLN repository, their characteristics, performance metrics, and how to use them for noise suppression tasks. For information about model deployment options, see [Model Deployment](#3).

## Overview of Available Models

The DTLN repository includes several pretrained models in different formats, each optimized for specific deployment scenarios. These models have been trained on noise and speech datasets and are ready to use for real-time noise suppression.

### Model Formats

The repository provides the following model formats:

| Format | Description | Use Case |
|--------|-------------|----------|
| `.h5` | Original Keras model weights | Training and evaluation |
| SavedModel | TensorFlow's deployment format | Server-side deployment |
| TF-Lite | Optimized for mobile/embedded | Resource-constrained devices |
| ONNX | Cross-platform format | Platform-independent deployment |

Sources: [README.md:142-151]()

## Model Variants

### Training Dataset Variants

The repository includes models trained on different amounts of data:

1. **DTLN (500h)** - Trained on 500 hours of noisy speech data
2. **DTLN norm (500h)** - Trained on 500 hours with normalization of STFT log magnitudes
3. **DTLN norm (40h)** - Trained on 40 hours with normalization of STFT log magnitudes

The normalization of log magnitudes makes the model more robust against level variations without decreasing performance.

Sources: [README.md:79-93]()

### Model File Structure

```mermaid
flowchart TD
    subgraph "Pretrained Models"
        A["pretrained_model/"] --> B["model.h5"]
        A --> C["DTLN_norm_500h.h5"]
        A --> D["DTLN_norm_40h.h5"]
        A --> E["dtln_saved_model/"]
        A --> F["DTLN_norm_500h_saved_model/"]
        A --> G["DTLN_norm_40h_saved_model/"]
        A --> H["model_1.tflite"]
        A --> I["model_2.tflite"]
        A --> J["model_quant_1.tflite"]
        A --> K["model_quant_2.tflite"]
        A --> L["model_1.onnx"]
        A --> M["model_2.onnx"]
    end
```

Sources: [README.md:142-151]()

## Performance Metrics

The following table shows the performance of different model variants on the DNS-Challenge non-reverberant test set:

| Model | PESQ [mos] | STOI [%] | SI-SDR [dB] | TF version |
|-------|------------|----------|-------------|------------|
| Unprocessed | 2.45 | 91.52 | 9.07 | - |
| NsNet (Baseline) | 2.70 | 90.56 | 12.57 | - |
| DTLN (500h) | 3.04 | 94.76 | 16.34 | 2.1 |
| DTLN (500h) TF-lite | 2.98 | 94.75 | 16.20 | TF-lite |
| DTLN (500h) TF-lite quantized | 2.95 | 94.47 | 15.71 | TF-lite quantized |
| DTLN norm (500h) | 3.04 | 94.47 | 16.10 | 2.2 |
| DTLN norm (40h) | 3.05 | 94.57 | 16.88 | 2.2 |
| DTLN norm (40h) TF-lite | 2.98 | 94.56 | 16.58 | TF-lite |
| DTLN norm (40h) TF-lite quantized | 2.98 | 94.51 | 16.22 | TF-lite quantized |

Key observations:
- The conversion to TF-lite slightly reduces performance
- Dynamic range quantization introduces some quantization noise but maintains high audio quality
- The normalization of STFT log magnitudes makes the model more robust against level variations
- With data augmentation, the model can be effectively trained on just 40 hours of data

Sources: [README.md:72-93]()

## Execution Times

The execution times for different model formats across various hardware platforms:

| System | Processor | #Cores | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|--------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 4 | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 2 | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 4 | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms. The TF-lite quantized model is real-time capable even on the Raspberry Pi 3 B+.

Sources: [README.md:99-108]()

## Model Architecture and Processing Flow

The DTLN model consists of two stages that process audio frames sequentially. When deployed in formats like TF-lite or ONNX, the model is split into two separate models that need to be executed in sequence.

```mermaid
flowchart LR
    subgraph "DTLN Processing Pipeline"
        A["Audio Input"] --> B["Block Processing"]
        B --> C["FFT"]
        C --> D["Magnitude & Phase"]
        D --> E["model_1.tflite/model_1.onnx"]
        E --> F["Mask"]
        F --> G["Apply Mask"]
        G --> H["IFFT"]
        H --> I["model_2.tflite/model_2.onnx"]
        I --> J["Enhanced Block"]
        J --> K["Overlap-Add"]
        K --> L["Audio Output"]
        
        M["States 1"] --> E
        E --> N["Updated States 1"]
        N --> M
        
        O["States 2"] --> I
        I --> P["Updated States 2"]
        P --> O
    end
```

Sources: [README.md:264-275]()

## Using Pretrained Models

### Batch Processing with Original Model

To process a folder of audio files using the pretrained model:

```bash
python run_evaluation.py -i /path/to/input -o /path/for/processed -m ./pretrained_model/model.h5
```

This will create a new folder with the same structure as the input folder, and the processed files will have the same names as the input files.

Sources: [README.md:134-137]()

### Real-time Processing with Different Model Formats

#### SavedModel Format

The SavedModel format is used for server-side deployment and can be loaded using TensorFlow's saved_model API:

```python
import tensorflow as tf
model = tf.saved_model.load('pretrained_model/dtln_saved_model')
infer = model.signatures['serving_default']
```

For more details on real-time processing with SavedModel, see [SavedModel Format](#3.1).

Sources: [README.md:209-246]()

#### TF-Lite Format

The TF-Lite format is optimized for mobile and embedded devices. The model is split into two parts:

1. `model_1.tflite` - Processes the STFT magnitude
2. `model_2.tflite` - Processes the output of the first model

For more details on real-time processing with TF-Lite, see [TensorFlow Lite Format](#3.2).

Sources: [README.md:264-275]()

#### ONNX Format

The ONNX format provides cross-platform compatibility. Similar to TF-Lite, the model is split into two parts:

1. `model_1.onnx` - Processes the STFT magnitude
2. `model_2.onnx` - Processes the output of the first model

For more details on real-time processing with ONNX, see [ONNX Format](#3.3).

Sources: [README.md:289-302]()

## Model Conversion Workflow

The following diagram illustrates the workflow for converting the original `.h5` model to different deployment formats:

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_saved_model.py"]
    A --> C["convert_weights_to_tf_lite.py"]
    A --> D["convert_weights_to_onnx.py"]
    
    B --> E["SavedModel Format"]
    C --> F["TF-lite Format"]
    D --> G["ONNX Format"]
    
    E --> H["real_time_processing.py"]
    F --> I["real_time_processing_tf_lite.py"]
    F --> J["real_time_dtln_audio.py"]
    G --> K["real_time_processing_onnx.py"]
```

Sources: [README.md:209-302]()

## Considerations for Model Selection

When choosing which pretrained model to use, consider the following factors:

1. **Hardware constraints**: For resource-constrained devices like Raspberry Pi, use the TF-lite quantized model
2. **Performance requirements**: If maximum audio quality is needed, use the original `.h5` model or SavedModel format
3. **Cross-platform compatibility**: For deployment across different platforms, use the ONNX format
4. **Robustness to level variations**: Use the normalized models (`DTLN_norm_*`) for better handling of varying input levels

The DTLN norm (40h) model provides the best balance of performance and efficiency, achieving a PESQ score of 3.05 while being trainable on a smaller dataset.

Sources: [README.md:72-108]()

## Audio Samples

The repository includes audio samples processed with the TF-lite model to demonstrate the noise suppression capabilities:

| Noise Type | Noisy Sample | Enhanced Sample |
|------------|--------------|-----------------|
| Air conditioning | Sample 1 | Sample 1 (enhanced) |
| Music | Sample 2 | Sample 2 (enhanced) |
| Bus | Sample 3 | Sample 3 (enhanced) |

Sources: [README.md:113-123]()

## Technical Specifications

All pretrained models have the following fixed specifications:

- Sampling rate: 16 kHz
- Block length: 32 ms
- Block shift: 8 ms
- Input-output delay: 32 ms

For real-time capability, the execution time must be below the block shift (8 ms).

Sources: [README.md:248-258]()