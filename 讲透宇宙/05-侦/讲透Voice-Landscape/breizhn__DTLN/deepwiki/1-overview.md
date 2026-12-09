<!-- source: DeepWiki mcp.deepwiki.com · repo breizhn/DTLN · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides an introduction to the Dual-signal Transformation LSTM Network (DTLN) repository, a real-time noise suppression system implemented in TensorFlow 2.x. DTLN is designed to remove background noise from speech signals while maintaining speech quality and intelligibility.

## Purpose and Scope

The DTLN repository contains:
1. A neural network architecture for speech enhancement
2. Training and evaluation scripts
3. Pretrained models in various formats (SavedModel, TF-lite, ONNX)
4. Real-time processing implementations
5. Model conversion utilities

For detailed information about the DTLN model architecture, see [DTLN Model Architecture](#2). For deployment options, see [Model Deployment](#3).

Sources: [README.md:1-15](), [README.md:128-152]()

## System Overview

DTLN combines two signal transformation approaches in a stacked network architecture:
1. Short-time Fourier transform (STFT) for processing in the frequency domain
2. A learned analysis and synthesis basis for capturing additional signal characteristics

This dual-signal approach enables robust extraction of information from magnitude spectra while incorporating phase information from the learned feature basis.

```mermaid
flowchart TD
    subgraph "DTLN System"
        A["Audio Input"] --> B["DTLN Model"]
        B --> C["Audio Output"]
        
        subgraph "DTLN_model.py"
            D["First Stage (STFT-based)"] --> E["Second Stage (Learned basis)"]
        end
        
        B --> D
        E --> C
    end
```

Sources: [README.md:9-13](), [README.md:130-131]()

## Key Features

- **Real-time processing**: One frame in, one frame out with low latency
- **Compact model**: Less than one million parameters
- **Cross-platform compatibility**: Deployable on various platforms from servers to Raspberry Pi
- **Multiple model formats**: SavedModel, TF-lite, and ONNX for different deployment scenarios

Sources: [README.md:3-4](), [README.md:12]()

## Performance

DTLN achieves competitive results in noise suppression tasks:

| Model | PESQ [mos] | STOI [%] | SI-SDR [dB] |
|-------|------------|----------|-------------|
| Unprocessed | 2.45 | 91.52 | 9.07 |
| DTLN (500h) | 3.04 | 94.76 | 16.34 |
| DTLN norm (40h) | 3.05 | 94.57 | 16.88 |

The model is capable of real-time processing even on resource-constrained devices:

| System | Processor | SavedModel | TF-lite | TF-lite quantized |
|--------|-----------|------------|---------|-------------------|
| Ubuntu 18.04 | Intel I5 6600k @ 3.5 GHz | 0.65 ms | 0.36 ms | 0.27 ms |
| Raspberry Pi 3 B+ | ARM Cortex A53 @ 1.4 GHz | 15.54 ms | 9.6 ms | 2.2 ms |

For real-time capability, execution time must be below 8 ms (the block shift duration).

Sources: [README.md:72-93](), [README.md:99-108]()

## Repository Structure

```mermaid
flowchart TD
    subgraph "Core Components"
        A["DTLN_model.py"] --> B["Model Definition"]
        A --> C["Training Routines"]
        A --> D["Data Generator"]
    end
    
    subgraph "Processing Scripts"
        E["run_training.py"] --> F["Training Script"]
        G["run_evaluation.py"] --> H["Batch Processing"]
        I["real_time_processing.py"] --> J["SavedModel Inference"]
        K["real_time_processing_tf_lite.py"] --> L["TF-Lite Inference"]
        M["real_time_dtln_audio.py"] --> N["Live Audio Processing"]
        O["real_time_processing_onnx.py"] --> P["ONNX Inference"]
        Q["measure_execution_time.py"] --> R["Performance Benchmarking"]
    end
    
    subgraph "Conversion Tools"
        S["convert_weights_to_saved_model.py"] --> T[".h5 to SavedModel"]
        U["convert_weights_to_tf_lite.py"] --> V[".h5 to TF-Lite"]
        W["convert_weights_to_onnx.py"] --> X[".h5 to ONNX"]
    end
    
    subgraph "Pretrained Models"
        Y["model.h5/DTLN_norm_*.h5"] --> Z["Keras Models"]
        AA["dtln_saved_model"] --> AB["SavedModel Format"]
        AC["model_*.tflite"] --> AD["TF-Lite Models"]
        AE["model_*.onnx"] --> AF["ONNX Models"]
    end
```

Sources: [README.md:128-152]()

## Model Workflow

The DTLN system follows a typical workflow from training to deployment:

```mermaid
flowchart LR
    A["Training Data"] --> B["run_training.py"]
    B --> C["Trained Model (.h5)"]
    
    C --> D["run_evaluation.py"]
    D --> E["Batch Processing"]
    
    C --> F["Model Conversion"]
    
    F --> G["SavedModel Format"]
    F --> H["TF-lite Format"]
    F --> I["ONNX Format"]
    
    G --> J["real_time_processing.py"]
    H --> K["real_time_processing_tf_lite.py"]
    H --> L["real_time_dtln_audio.py"]
    I --> M["real_time_processing_onnx.py"]
```

Sources: [README.md:130-152]()

## Real-Time Processing Pipeline

The real-time processing pipeline operates on audio blocks with the following characteristics:
- Fixed sampling rate: 16 kHz
- Block length: 32 ms
- Block shift: 8 ms
- Input-output delay: 32 ms

```mermaid
flowchart LR
    A["Audio Input Block"] --> B["First Stage (STFT)"]
    B --> C["Second Stage (Learned Basis)"]
    C --> D["Enhanced Audio Block"]
    
    E["LSTM States"] --> B
    B --> F["Updated LSTM States"]
    F --> E
    
    G["LSTM States"] --> C
    C --> H["Updated LSTM States"]
    H --> G
```

Sources: [README.md:249-258]()

## Usage Examples

The repository provides several ways to use the DTLN model:

1. **Batch processing** of audio files:
   ```
   python run_evaluation.py -i /path/to/input -o /path/for/processed -m ./pretrained_model/model.h5
   ```

2. **Real-time processing** with various model formats:
   - SavedModel: `real_time_processing.py`
   - TF-lite: `real_time_processing_tf_lite.py`
   - ONNX: `real_time_processing_onnx.py`

3. **Live audio processing** with sounddevice and TF-lite:
   ```
   python real_time_dtln_audio.py -i in_device_idx -o out_device_idx
   ```

Sources: [README.md:134-137](), [README.md:249-258](), [README.md:264-286]()

## License and Citation

The DTLN repository is licensed under the MIT license. If you use DTLN in your research, please cite the original paper:

```
@inproceedings{Westhausen2020,
  author={Nils L. Westhausen and Bernd T. Meyer},
  title={{Dual-Signal Transformation LSTM Network for Real-Time Noise Suppression}},
  year=2020,
  booktitle={Proc. Interspeech 2020},
  pages={2477--2481},
  doi={10.21437/Interspeech.2020-2631},
  url={http://dx.doi.org/10.21437/Interspeech.2020-2631}
}
```

Sources: [README.md:30-50](), [LICENSE:1-22]()

---

