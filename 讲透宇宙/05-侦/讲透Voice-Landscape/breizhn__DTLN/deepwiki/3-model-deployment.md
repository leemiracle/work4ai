<!-- source: DeepWiki mcp.deepwiki.com · repo breizhn/DTLN · page 3 Model Deployment · fetched 2026-12-09 -->

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an overview of the different deployment options available for the DTLN (Dual-signal Transformation LSTM Network) model. The DTLN model can be deployed in various formats to accommodate different hardware platforms and performance requirements, from high-performance servers to resource-constrained devices like the Raspberry Pi.

For information about the core DTLN model architecture, see [DTLN Model Architecture](#2).

## Deployment Options Overview

The DTLN model supports three primary deployment formats:

1. **SavedModel Format** - TensorFlow's standard serialization format
2. **TensorFlow Lite Format** - Optimized for mobile and embedded devices
3. **ONNX Format** - Cross-platform neural network format

Each format has different characteristics in terms of performance, compatibility, and ease of use.

```mermaid
flowchart TD
    A["Trained DTLN Model (.h5)"] --> B["SavedModel Format"]
    A --> C["TensorFlow Lite Format"]
    A --> D["ONNX Format"]
    
    B --> E["High-performance servers"]
    C --> F["Mobile/Embedded devices"]
    C --> G["Raspberry Pi"]
    D --> H["Cross-platform deployment"]
    
    subgraph "Conversion Tools"
        I["convert_weights_to_saved_model.py"]
        J["convert_weights_to_tf_lite.py"]
        K["convert_weights_to_onnx.py"]
    end
    
    A --> I --> B
    A --> J --> C
    A --> K --> D
```

Sources: [README.md:142-151](), [README.md:209-211](), [README.md:264-266](), [README.md:290-292]()

## Performance Comparison

The choice of deployment format significantly impacts execution time, which is critical for real-time audio processing. For real-time capability, the execution time must be below 8 ms (the block shift duration).

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air mid 2012 | Intel I7 3667U @ 2.0 GHz | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

Sources: [README.md:99-108]()

## Model Quality Comparison

Converting the model to different formats can affect its performance quality:

| Model Format | PESQ [mos] | STOI [%] | SI-SDR [dB] |
|--------------|------------|----------|-------------|
| DTLN (500h) | 3.04 | 94.76 | 16.34 |
| DTLN (500h) TF-lite | 2.98 | 94.75 | 16.20 |
| DTLN (500h) TF-lite quantized | 2.95 | 94.47 | 15.71 |

Sources: [README.md:74-88]()

## Deployment Workflow

The deployment process follows a common pattern regardless of the target format:

```mermaid
flowchart LR
    A["Train Model"] --> B["Save Model (.h5)"]
    B --> C["Convert to Target Format"]
    C --> D["Deploy for Inference"]
    
    subgraph "Conversion Options"
        E["SavedModel Format"]
        F["TF-lite Format"]
        G["ONNX Format"]
    end
    
    C --> E
    C --> F
    C --> G
    
    E --> H["real_time_processing.py"]
    F --> I["real_time_processing_tf_lite.py"]
    F --> J["real_time_dtln_audio.py"]
    G --> K["real_time_processing_onnx.py"]
```

Sources: [README.md:127-151]()

## Real-Time Processing Architecture

Regardless of the deployment format, the real-time processing pipeline follows a similar structure:

```mermaid
flowchart LR
    A["Audio Input"] --> B["Block Processing"]
    B --> C["First Stage (STFT)"]
    C --> D["Second Stage (Learned)"]
    D --> E["Enhanced Block"]
    E --> F["Overlap-Add"]
    F --> G["Audio Output"]
    
    subgraph "First Stage"
        C --> H["FFT"]
        H --> I["Magnitude & Phase"]
        I --> J["LSTM Processing"]
        J --> K["Mask Generation"]
        K --> L["Apply Mask"]
        L --> M["IFFT"]
    end
    
    subgraph "Second Stage"
        D --> N["Learned Analysis"]
        N --> O["LSTM Processing"]
        O --> P["Learned Synthesis"]
    end
    
    M --> N
```

Sources: [README.md:248-258]()

## Model Conversion Process

### SavedModel Format

The SavedModel format preserves the complete TensorFlow program, including trained parameters and computation. It's the recommended format for TensorFlow serving.

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_saved_model.py"]
    B --> C["SavedModel Format"]
    C --> D["real_time_processing.py"]
    
    subgraph "Key Components"
        E["Stateful LSTM Layers"]
        F["Preserved Computation Graph"]
        G["Signature Definitions"]
    end
    
    C --- E
    C --- F
    C --- G
```

Sources: [README.md:209-245]()

### TensorFlow Lite Format

TensorFlow Lite is designed for mobile and embedded devices. For the DTLN model, the conversion process splits the model into two parts due to TF Lite limitations with complex numbers.

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_tf_lite.py"]
    B --> C["model_1.tflite"]
    B --> D["model_2.tflite"]
    
    C --> E["First Stage Processing"]
    D --> F["Second Stage Processing"]
    
    E --> G["real_time_processing_tf_lite.py"]
    F --> G
    
    subgraph "Optional"
        H["Quantization"]
    end
    
    B --> H
    H --> I["model_quant_1.tflite"]
    H --> J["model_quant_2.tflite"]
    
    I --> K["Reduced Size"]
    J --> K
    K --> L["Faster Inference"]
    L --> M["Lower Precision"]
```

Sources: [README.md:264-269](), [README.md:270-286]()

### ONNX Format

ONNX (Open Neural Network Exchange) provides interoperability across different frameworks and platforms.

```mermaid
flowchart TD
    A["Trained Model (.h5)"] --> B["convert_weights_to_onnx.py"]
    B --> C["model_1.onnx"]
    B --> D["model_2.onnx"]
    
    C --> E["First Stage Processing"]
    D --> F["Second Stage Processing"]
    
    E --> G["real_time_processing_onnx.py"]
    F --> G
    
    subgraph "Requirements"
        H["TensorFlow 2.1"]
        I["keras2onnx"]
        J["onnxruntime"]
    end
    
    H --- B
    I --- B
    J --- G
```

Sources: [README.md:289-302]()

## Implementation Details

### State Management

A key consideration in deploying DTLN for real-time processing is managing the LSTM states between processing blocks. Each deployment format handles this differently:

1. **SavedModel**: States are managed internally within the stateful LSTM layers
2. **TF Lite & ONNX**: States must be managed externally due to format limitations

```mermaid
flowchart LR
    A["Audio Block"] --> B["Process Block"]
    B --> C["Enhanced Block"]
    
    subgraph "SavedModel"
        D["Internal State Management"]
    end
    
    subgraph "TF Lite/ONNX"
        E["External State Management"]
        F["State Variables"]
        G["State Update"]
    end
    
    B --- D
    B --- E
    E --- F
    E --- G
    G --> F
```

Sources: [README.md:214-237](), [README.md:264-266]()

### FFT/IFFT Handling

Another important implementation detail is the handling of Fast Fourier Transform (FFT) and Inverse Fast Fourier Transform (IFFT) operations:

1. **SavedModel**: FFT/IFFT operations are included in the model
2. **TF Lite & ONNX**: FFT/IFFT operations must be performed outside the model due to limitations with complex number support

```mermaid
flowchart LR
    A["Audio Block"] --> B["Pre-processing"]
    B --> C["Model Inference"]
    C --> D["Post-processing"]
    D --> E["Enhanced Block"]
    
    subgraph "SavedModel"
        F["All operations in model"]
    end
    
    subgraph "TF Lite/ONNX"
        G["FFT in pre-processing"]
        H["IFFT in post-processing"]
    end
    
    B --- G
    D --- H
    C --- F
```

Sources: [README.md:264-266](), [README.md:290-292]()

## Deployment Considerations

When choosing a deployment format, consider the following factors:

1. **Hardware Constraints**: For resource-constrained devices like Raspberry Pi, TF Lite with quantization is recommended
2. **Execution Time**: Ensure the execution time is below 8 ms for real-time processing
3. **Audio Quality**: Be aware of potential quality degradation with quantized models
4. **Fixed Parameters**: The model operates with fixed parameters:
   - 16 kHz sampling rate
   - 32 ms block length
   - 8 ms block shift
   - 32 ms input-output delay

Sources: [README.md:248-258](), [README.md:99-108](), [README.md:74-93]()

## Available Pretrained Models

The repository provides several pretrained models in different formats:

1. **Original Models**:
   - `model.h5`: Original DNS-Challenge DTLN model
   - `DTLN_norm_500h.h5`: Model trained on 500h with normalization
   - `DTLN_norm_40h.h5`: Model trained on 40h with normalization

2. **SavedModel Format**:
   - `./dtln_saved_model`: Stateful version of `model.h5`
   - `./DTLN_norm_500h_saved_model`: Stateful version of `DTLN_norm_500h.h5`
   - `./DTLN_norm_40h_saved_model`: Stateful version of `DTLN_norm_40h.h5`

3. **TF Lite Format**:
   - `model_1.tflite` and `model_2.tflite`: TF Lite version of `model.h5`
   - `model_quant_1.tflite` and `model_quant_2.tflite`: Quantized TF Lite version

4. **ONNX Format**:
   - `model_1.onnx` and `model_2.onnx`: ONNX version of `model.h5`

Sources: [README.md:142-151]()

For more detailed information on specific deployment formats, see:
- [SavedModel Format](#3.1)
- [TensorFlow Lite Format](#3.2)
- [ONNX Format](#3.3)

---

