<!-- source: DeepWiki mcp.deepwiki.com · repo breizhn/DTLN · page 5 Environment Setup · fetched 2026-12-09 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [eval_env.yml](eval_env.yml)
- [tflite_env.yml](tflite_env.yml)
- [train_env.yml](train_env.yml)

</details>



This document provides a comprehensive guide for setting up the required environments for training, evaluating, and deploying the DTLN (Dual-signal Transformation LSTM Network) noise suppression system. The guide covers different environment configurations for specific use cases, including training, evaluation, and real-time processing with various model formats.

## Overview of Environment Requirements

The DTLN system requires different Python environments depending on your intended use case:

1. **Training Environment**: For training new DTLN models (requires GPU)
2. **Evaluation Environment**: For evaluating and processing audio with trained models (CPU sufficient)
3. **TF-Lite Environment**: For real-time processing using TensorFlow Lite models (optimized for edge devices)

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Training Environment"]
    A --> C["Evaluation Environment"]
    A --> D["TF-Lite Environment"]
    
    B --> E["GPU Required"]
    B --> F["TensorFlow 2.x with CUDA"]
    
    C --> G["CPU Sufficient"]
    C --> H["TensorFlow 2.x"]
    
    D --> I["Edge Devices"]
    D --> J["TF-Lite Runtime"]
```

Sources: [README.md:156-181]()

## Common Dependencies

All environments share some common Python package dependencies:

| Package | Purpose |
|---------|---------|
| TensorFlow | Core deep learning framework (version varies by environment) |
| librosa | Audio processing library |
| wavinfo | WAV file metadata handling |
| numpy | Numerical computing |
| soundfile | Audio file I/O |

Additional packages are installed automatically when using conda environments.

Sources: [README.md:156-164]()

## Training Environment Setup

The training environment requires a GPU with at least 5 GB of memory. The recommended configuration includes:

- TensorFlow 2.1 or higher
- NVIDIA driver 418 or higher
- CUDA 10.1
- cuDNN 7.6.5

To create the training environment using conda:

```bash
conda env create -f train_env.yml
```

After creating the environment, activate it with:

```bash
conda activate train_env
```

```mermaid
flowchart LR
    A["Hardware Requirements"] --> B["GPU (5GB+ Memory)"]
    A --> C["NVIDIA Driver 418+"]
    
    D["Software Stack"] --> E["CUDA 10.1"]
    D --> F["cuDNN 7.6.5"]
    D --> G["TensorFlow 2.1+ GPU"]
    
    H["Training Process"] --> I["run_training.py"]
    I --> J["DTLN_model.py"]
```

Sources: [README.md:164-170](), [train_env.yml:1-121]()

## Evaluation Environment Setup

For evaluation and inference using trained models, a CPU-only environment is sufficient. This environment is lighter and doesn't require GPU support:

To create the evaluation environment using conda:

```bash
conda env create -f eval_env.yml
```

After creating the environment, activate it with:

```bash
conda activate eval_env
```

The evaluation environment includes TensorFlow 2.2 CPU version and all necessary dependencies for processing audio files with the DTLN model.

```mermaid
flowchart LR
    A["Evaluation Environment"] --> B["TensorFlow 2.2 CPU"]
    A --> C["Audio Processing Libraries"]
    
    D["Processing Scripts"] --> E["run_evaluation.py"]
    D --> F["real_time_processing.py"]
    
    E --> G["Batch Processing"]
    F --> H["Real-time Processing"]
```

Sources: [README.md:171-175](), [eval_env.yml:1-118]()

## TF-Lite Environment Setup

For deploying models on edge devices or for real-time processing with minimal resources, the TF-Lite environment is recommended:

```bash
conda env create -f tflite_env.yml
```

After creating the environment, activate it with:

```bash
conda activate tflite-env
```

The TF-Lite environment requires the TensorFlow Lite runtime, which must be downloaded separately. The runtime can be installed with:

```bash
pip install tflite_runtime
```

Note: The TF-Lite runtime version should match your TensorFlow version. For the provided environment, version 2.1.0.post1 is used.

```mermaid
flowchart TD
    A["TF-Lite Environment"] --> B["TF-Lite Runtime"]
    A --> C["Audio Libraries"]
    A --> D["sounddevice"]
    
    E["Processing Scripts"] --> F["real_time_processing_tf_lite.py"]
    E --> G["real_time_dtln_audio.py"]
    
    F --> H["Block Processing"]
    G --> I["Live Audio Processing"]
```

Sources: [README.md:176-181](), [tflite_env.yml:1-72]()

## Hardware Requirements and Performance Considerations

The hardware requirements vary depending on the deployment scenario:

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Desktop PC | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Macbook Air 2012 | Intel I7 3667U @ 2.0 GHz | 1.4 ms | 0.6 ms | 0.4 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, the execution time must be below 8 ms (the block shift time). The quantized TF-Lite model is the only option that runs in real-time on the Raspberry Pi 3 B+.

```mermaid
flowchart LR
    A["Hardware Performance"] --> B["Desktop PC"]
    A --> C["Laptop"]
    A --> D["Raspberry Pi"]
    
    B --> E["All Models Real-time"]
    C --> F["All Models Real-time"]
    D --> G["Only TF-Lite Quantized Real-time"]
    
    H["Real-time Threshold"] --> I["< 8ms Execution Time"]
```

Sources: [README.md:99-108]()

## ONNX Environment Setup

For cross-platform deployment, ONNX format is supported. To set up an environment for ONNX conversion and inference:

1. Install TensorFlow 2.1
2. Install keras2onnx from source (https://github.com/onnx/keras-onnx)
3. Install the ONNX runtime:

```bash
pip install onnxruntime
```

Note: The ONNX conversion does not work on MacOS.

```mermaid
flowchart TD
    A["ONNX Environment"] --> B["TensorFlow 2.1"]
    A --> C["keras2onnx"]
    A --> D["onnxruntime"]
    
    E["Conversion Process"] --> F["convert_weights_to_onnx.py"]
    F --> G["model_1.onnx + model_2.onnx"]
    
    H["Inference"] --> I["real_time_processing_onnx.py"]
```

Sources: [README.md:288-302]()

## Environment Verification

After setting up your environment, you can verify it by running a simple test:

For evaluation environment:
```bash
python run_evaluation.py -i test_audio -o test_output -m ./pretrained_model/model.h5
```

For TF-Lite environment:
```bash
python real_time_processing_tf_lite.py
```

For ONNX environment:
```bash
python real_time_processing_onnx.py
```

## Troubleshooting Common Issues

1. **CUDA/cuDNN compatibility issues**: Ensure your NVIDIA driver, CUDA, and cuDNN versions are compatible with your TensorFlow version.

2. **Audio device issues**: When using `real_time_dtln_audio.py`, check available audio devices with:
   ```bash
   python real_time_dtln_audio.py --list-devices
   ```
   If experiencing input underflow, increase latency:
   ```bash
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx --latency 0.3
   ```

3. **TF-Lite runtime installation**: If pip installation fails, download the appropriate wheel file from the TensorFlow website and install manually.

Sources: [README.md:276-285]()

## Environment Selection Guide

Choose the appropriate environment based on your use case:

1. **Training new models**: Use the training environment with GPU support
2. **Batch processing audio files**: Use the evaluation environment
3. **Real-time processing on desktop/laptop**: Use any environment
4. **Real-time processing on edge devices**: Use the TF-Lite environment with quantized models
5. **Cross-platform deployment**: Use the ONNX environment

For more information about model deployment options, see [Model Deployment](#3).

Sources: [README.md:156-181]()

---

