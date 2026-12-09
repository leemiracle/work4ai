<!-- source: DeepWiki mcp.deepwiki.com · repo breizhn/DTLN · page 4 Usage Guide · fetched 2026-12-09 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This guide provides practical instructions for using the DTLN (Dual-signal Transformation LSTM Network) system for noise suppression. It covers batch processing of audio files, real-time audio processing, and performance benchmarking across different platforms and model formats.

For information about the DTLN model architecture, see [DTLN Model Architecture](#2). For details on model deployment options, see [Model Deployment](#3).

## Overview of Usage Options

The DTLN system offers several ways to process audio:

1. **Batch Processing**: Process a folder of audio files using a trained model
2. **Real-time Processing**: Process audio in real-time using different model formats:
   - TensorFlow SavedModel format
   - TensorFlow Lite format
   - ONNX format
3. **Live Audio Processing**: Process audio from input devices in real-time

```mermaid
flowchart TD
    A["Audio Input"] --> B["DTLN Processing"]
    B --> C["Audio Output"]
    
    B --> D["Batch Processing<br>run_evaluation.py"]
    B --> E["Real-time Processing"]
    
    E --> F["SavedModel Format<br>real_time_processing.py"]
    E --> G["TF-Lite Format<br>real_time_processing_tf_lite.py"]
    E --> H["ONNX Format<br>real_time_processing_onnx.py"]
    E --> I["Live Audio<br>real_time_dtln_audio.py"]
```

Sources: [README.md:134-137](), [README.md:249-259](), [README.md:264-269](), [README.md:272-285](), [README.md:289-302]()

## Batch Processing

The DTLN system can process a folder of audio files using the `run_evaluation.py` script. This is useful for processing a large number of files without real-time constraints.

### Basic Usage

To process a folder of audio files:

```bash
python run_evaluation.py -i /path/to/input -o /path/for/processed -m ./pretrained_model/model.h5
```

Where:
- `-i` specifies the input folder containing .wav files
- `-o` specifies the output folder for processed files
- `-m` specifies the path to the model weights file

The script will create a new folder with the same structure as the input folder, and the processed files will have the same names as the input files.

### Available Pretrained Models

The repository includes several pretrained models:

| Model File | Description | Format |
|------------|-------------|--------|
| `model.h5` | Original DNS-Challenge model | Keras H5 |
| `DTLN_norm_500h.h5` | Model trained on 500h with normalization | Keras H5 |
| `DTLN_norm_40h.h5` | Model trained on 40h with normalization | Keras H5 |

Sources: [README.md:134-137](), [README.md:142-151]()

## Real-time Processing

The DTLN system supports real-time processing using different model formats. The processing pipeline is similar across formats but with implementation differences.

```mermaid
flowchart LR
    A["Audio Block<br>(32ms)"] --> B["Processing Pipeline"]
    B --> C["Enhanced Block"]
    
    subgraph "Processing Pipeline"
        D["Signal<br>Transformation"] --> E["LSTM<br>Processing"] --> F["Signal<br>Reconstruction"]
        G["State Management"] --> E
        E --> G
    end
```

### Key Considerations for Real-time Processing

- Fixed sampling rate: 16 kHz
- Fixed block length: 32 ms
- Fixed block shift: 8 ms
- Input-output delay: 32 ms
- For real-time capability, execution time must be below 8 ms

Sources: [README.md:254-258]()

### Using SavedModel Format

The SavedModel format provides a portable way to deploy the model. The `real_time_processing.py` script demonstrates how to use this format for real-time processing.

Basic workflow:

1. Load the SavedModel
2. Get the inference function
3. Process audio blocks sequentially, maintaining state between blocks

```python
# Load model
model = tf.saved_model.load('pretrained_model/dtln_saved_model')
infer = model.signatures['serving_default']

# Process block by block
y = infer(tf.constant(audio_block))['conv1d_1']
```

Sources: [README.md:249-259](), [README.md:214-237]()

### Using TensorFlow Lite Format

TensorFlow Lite provides optimized models for mobile and embedded devices. The `real_time_processing_tf_lite.py` script demonstrates how to use TF-Lite models for real-time processing.

Due to TF-Lite limitations, the DTLN model is split into two submodels:
1. First model: Processes STFT magnitude
2. Second model: Processes learned features

The FFT and iFFT operations are performed outside the models.

```mermaid
flowchart LR
    A["Audio Block"] --> B["FFT"]
    B --> C["Magnitude & Phase"]
    C --> D["model_1.tflite"]
    D --> E["Apply Mask"]
    E --> F["IFFT"]
    F --> G["model_2.tflite"]
    G --> H["Enhanced Block"]
    
    I["States 1"] --> D
    D --> J["Updated States 1"]
    J --> I
    
    K["States 2"] --> G
    G --> L["Updated States 2"]
    L --> K
```

Sources: [README.md:264-269]()

### Using ONNX Format

ONNX provides a cross-platform format for model deployment. The `real_time_processing_onnx.py` script demonstrates how to use ONNX models for real-time processing.

Similar to TF-Lite, the ONNX implementation splits the model into two parts with external FFT/iFFT processing.

Sources: [README.md:289-302]()

## Live Audio Processing

The `real_time_dtln_audio.py` script demonstrates how to process live audio using the TF-Lite model and the `sounddevice` library.

### Setup and Usage

1. Check available audio devices:
   ```bash
   python real_time_dtln_audio.py --list-devices
   ```

2. Start processing with selected input and output devices:
   ```bash
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx
   ```

3. Optional: Adjust latency if experiencing underflow issues:
   ```bash
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx --latency 0.3
   ```

This script has been tested on various platforms, including Raspberry Pi 3B+ with the quantized model.

Sources: [README.md:272-285]()

## Performance Benchmarking

The DTLN system provides tools to measure execution time across different hardware and model formats.

### Measuring Execution Time

To measure the execution time of the SavedModel format:

```bash
python measure_execution_time.py
```

### Benchmark Results

Execution times for different platforms and model formats:

| System | Processor | #Cores | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|--------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 4 | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 2 | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 4 | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift duration).

Sources: [README.md:99-108](), [README.md:238-244]()

## Model Conversion

The repository provides scripts to convert models between formats:

| Script | Purpose |
|--------|---------|
| `convert_weights_to_saved_model.py` | Convert .h5 weights to SavedModel format |
| `convert_weights_to_tf_lite.py` | Convert .h5 weights to TF-Lite format |
| `convert_weights_to_onnx.py` | Convert .h5 weights to ONNX format |

Example of ONNX conversion:
```bash
python convert_weights_to_onnx.py -m /name/of/the/model.h5 -t onnx_model_name
```

Sources: [README.md:289-297]()

---

