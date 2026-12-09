# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cn_README.md](cn_README.md)

</details>



## Purpose and Scope

DDSP-SVC is an open-source singing voice conversion system based on Differentiable Digital Signal Processing (DDSP) techniques. This document provides a high-level overview of the DDSP-SVC system, its architecture, capabilities, and evolution through various versions. The system is designed to enable high-quality voice conversion with lower computational requirements compared to other solutions, making it accessible for use on personal computers.

For detailed information about specific components, refer to [Model Architectures](#2), [Training Pipeline](#3), [Inference Systems](#4), or [Feature Extraction and Enhancement](#5).

Sources: [README.md:159-164](), [cn_README.md:138-144]()

## System Architecture

The DDSP-SVC system consists of several interconnected components that work together to provide voice conversion functionality.

```mermaid
flowchart TD
    subgraph "DDSP-SVC System"
        A["Input Audio"] --> B["Feature Extraction"]
        B --> C["Model Processing"]
        C --> D["Audio Enhancement"]
        D --> E["Output Audio"]
        
        B --> B1["F0 Extraction<br>(RMVPE/FCPE)"]
        B --> B2["Volume Extraction"]
        B --> B3["Unit Encoding<br>(ContentVec/HubertSoft)"]
        
        C --> C1["DDSP Models"]
        C --> C2["Diffusion Models"]
        C --> C3["Rectified Flow Models"]
        
        C1 --> C1a["Sins"]
        C1 --> C1b["CombSub"]
        C1 --> C1c["CombSubFast"]
        C1 --> C1d["CombSubSuperFast"]
        
        F["Speaker ID/Mix"] --> C
        G["Key Change"] --> B1
    end
```

Sources: [README.md:28-34](), [README.md:64-70](), [README.md:101-107](), [README.md:160-168]()

## System Evolution and Versions

DDSP-SVC has evolved through several major versions, each introducing significant improvements in capabilities, processing techniques, and sound quality.

```mermaid
flowchart LR
    A["Original DDSP-SVC"] --> B["Version 3.0"]
    B --> C["Version 4.0"]
    C --> D["Version 5.0"]
    D --> E["Version 6.0<br>(Experimental)"]
    
    subgraph "Version Features"
        B1["3.0: Shallow Diffusion<br>& ContentVec Encoder"]
        C1["4.0: RMVPE Pitch Extractor<br>& Joint DDSP-Diffusion Training"]
        D1["5.0: FCPE Pitch Extractor<br>& Improved Models"]
        E1["6.0: Rectified Flow Models"]
    end
    
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```

Sources: [README.md:5-24](), [README.md:27-62](), [README.md:63-99](), [README.md:101-157](), [cn_README.md:5-140]()

### Original DDSP-SVC

The original system introduced basic voice conversion using DDSP techniques, focused on providing lightweight alternatives to more resource-intensive approaches. It demonstrated the viability of using signal processing techniques in neural networks for voice conversion.

Sources: [README.md:159-168](), [cn_README.md:138-148]()

### Version 3.0 (Shallow Diffusion Model)

Version 3.0 introduced the shallow diffusion model, combining DDSP with diffusion techniques from Diff-SVC. It also changed the default encoder to ContentVec for improved feature extraction. This version significantly improved synthesis quality through the post-processing of DDSP outputs using the diffusion model.

Sources: [README.md:101-157](), [cn_README.md:80-136]()

### Version 4.0 (Joint Training)

Version 4.0 added the RMVPE (Robust Model for Pitch Estimation) pitch extractor and implemented joint training of DDSP and diffusion models. This version consolidated the models into a single model file, simplifying the inference process and improving overall model coherence.

Sources: [README.md:63-99](), [cn_README.md:41-78]()

### Version 5.0 (Improved Models)

Version 5.0 incorporated the faster FCPE (Fast and accurate pitch extraction) pitch extractor and further improved both DDSP and diffusion models. This update enhanced inference and training speed while further improving synthesis quality.

Sources: [README.md:27-62](), [cn_README.md:5-40]()

### Version 6.0 (Rectified Flow Models - Experimental)

The experimental Version 6.0 introduces rectified flow-based models, representing a new approach to voice conversion. This version offers an alternative to diffusion models with potentially faster inference via ODE (Ordinary Differential Equation) solvers.

Sources: [README.md:5-24]()

## Voice Conversion Process

The voice conversion process in DDSP-SVC follows a consistent pipeline across different model versions:

```mermaid
sequenceDiagram
    participant InputAudio as "Input Audio"
    participant FeatureExtraction as "Feature Extraction"
    participant ModelProcessing as "Model Processing"
    participant Enhancement as "Enhancement (Optional)"
    participant OutputAudio as "Output Audio"
    
    InputAudio->>FeatureExtraction: Audio data
    Note over FeatureExtraction: Extract F0 (pitch)<br>Extract volume<br>Extract unit embeddings
    
    FeatureExtraction->>ModelProcessing: Features
    Note over ModelProcessing: DDSP Model<br>or<br>Rectified Flow<br>or<br>Diffusion Model
    
    alt With Enhancement
        ModelProcessing->>Enhancement: Raw synthesized audio
        Enhancement->>OutputAudio: Enhanced audio
    else Direct Output
        ModelProcessing->>OutputAudio: Raw synthesized audio
    end
```

Sources: [README.md:306-321](), [README.md:49-53](), [README.md:87-91](), [README.md:139-150]()

### Input Processing

Audio input is first preprocessed to ensure compatibility with the model's requirements, including resampling to the appropriate sample rate.

### Feature Extraction

Three key features are extracted from the input audio:
- F0 (pitch): Using RMVPE or FCPE pitch extractors
- Volume information: Capturing the energy envelope of the audio
- Unit embeddings: High-level content features extracted using ContentVec or HubertSoft encoders

Sources: [README.md:188-207](), [cn_README.md:178-197]()

### Model Processing

The extracted features are processed by one of the model types:
- DDSP models: Signal processing-based synthesis (Sins, CombSub, etc.)
- Diffusion models: Iterative noise-to-signal conversion
- Rectified Flow models: ODE-based generation

Sources: [README.md:221-230](), [cn_README.md:260-271]()

### Enhancement and Output Generation

The synthesized audio can be directly output or further enhanced using:
- A pre-trained NSF-HiFiGAN vocoder for older versions
- Diffusion-based enhancement for newer versions
- Phase vocoder or SOLA (Synchronous Overlap-Add) for real-time processing

Sources: [README.md:306-321](), [README.md:338-346](), [cn_README.md:337-353]()

## Inference Systems

DDSP-SVC provides multiple methods for performing voice conversion:

| Inference Method | Script | Features | Use Case |
|------------------|--------|----------|----------|
| Non-real-time (Basic) | `main.py` | Pure DDSP inference | Batch processing with basic DDSP |
| Non-real-time (Diffusion) | `main_diff.py` | DDSP + Diffusion inference | Highest quality batch conversion |
| Non-real-time (Rectified Flow) | `main_reflow.py` | Rectified Flow inference | Experimental batch conversion |
| Real-time GUI | `gui.py` | Interactive DDSP inference | Live voice conversion |
| Real-time GUI (Diffusion) | `gui_diff.py` | Interactive DDSP + Diffusion | Higher quality live conversion |

Sources: [README.md:316-322](), [README.md:49-61](), [README.md:87-97](), [README.md:20-24](), [README.md:139-157](), [README.md:338-346]()

## Key Features and Capabilities

DDSP-SVC offers several notable features and capabilities:

1. **Multi-speaker support**: Train models on multiple speakers and mix their voice characteristics
2. **Key change**: Adjust the pitch of the converted voice
3. **Real-time processing**: Low-latency voice conversion suitable for interactive applications
4. **Progressive enhancement**: Multiple levels of quality/performance tradeoffs
5. **Low resource requirements**: Significantly lower hardware requirements compared to alternatives like SO-VITS-SVC

Sources: [README.md:159-167](), [README.md:329-334](), [cn_README.md:138-146](), [cn_README.md:335-341]()

## Technical Requirements

The system is designed to run on consumer hardware, with the following recommended specifications:

- Python 3.8 (Windows/Linux)
- PyTorch (1.9.1+ or 2.0.0+)
- CUDA support for GPU acceleration
- Pre-trained models for feature extraction and enhancement:
  - ContentVec or HubertSoft encoder
  - NSF-HiFiGAN vocoder
  - RMVPE or FCPE pitch extractor

Sources: [README.md:176-186](), [README.md:188-207](), [cn_README.md:162-174](), [cn_README.md:178-197]()

---

# Page: System Evolution and Versions

# System Evolution and Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cn_README.md](cn_README.md)

</details>



This page documents the chronological development of the DDSP-SVC system through its various major versions, highlighting key architectural changes, feature additions, and technical improvements in each version. For information about specific model architectures, see [Model Architectures](#2).

## Version Evolution Timeline

DDSP-SVC has undergone significant evolution since its inception, with each version introducing important enhancements to improve voice conversion quality, performance, and usability.

### Evolution Overview Diagram

```mermaid
graph LR
    A["Original DDSP-SVC"] --> B["Version 2.0"]
    B --> C["Version 3.0"]
    C --> D["Version 4.0"]
    D --> E["Version 5.0"]
    E --> F["Version 6.0 (Experimental)"]
    
    B -- "Added" --> B1["Real-time VST Plugin"]
    B -- "Optimized" --> B2["CombSub Model Training"]
    
    C -- "Added" --> C1["Shallow Diffusion Models"]
    C -- "Changed" --> C2["Default Encoder to ContentVec"]
    
    D -- "Added" --> D1["RMVPE Pitch Extractor"]
    D -- "Added" --> D2["Joint DDSP+Diffusion Training"]
    
    E -- "Added" --> E1["FCPE Pitch Extractor"]
    E -- "Improved" --> E2["DDSP & Diffusion Models"]
    
    F -- "Added" --> F1["Rectified Flow Models"]
```

Sources: [README.md:25-26](), [README.md:41-42](), [README.md:101-102](), [README.md:158-160](), [cn_README.md:5-6](), [cn_README.md:41-42](), [cn_README.md:80-81](), [cn_README.md:156-160]()

## Feature Comparison Across Versions

The following table compares the key features available in each major version of DDSP-SVC:

| Feature | Original | 2.0 | 3.0 | 4.0 | 5.0 | 6.0 |
|---------|:--------:|:---:|:---:|:---:|:---:|:---:|
| Base DDSP Models | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Shallow Diffusion | | | ✓ | ✓ | ✓ | ✓ |
| Joint DDSP+Diffusion Training | | | | ✓ | ✓ | ✓ |
| Real-time VST Plugin | | ✓ | | | | |
| Real-time GUI | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| HubertSoft Encoder | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| ContentVec Encoder | | | ✓ | ✓ | ✓ | ✓ |
| RMVPE Pitch Extractor | | | | ✓ | ✓ | ✓ |
| FCPE Pitch Extractor | | | | | ✓ | ✓ |
| Rectified Flow Models | | | | | | ✓ |
| Multi-speaker Support | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Voice Mixing | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

Sources: [README.md:159-173](), [cn_README.md:138-162]()

## Original DDSP-SVC

The original version of DDSP-SVC introduced a voice conversion system based on Differentiable Digital Signal Processing (DDSP), which combines neural networks with traditional signal processing techniques.

### Key Features

- Two synthesizer types:
  - Sinusoidal additive synthesis (sins)
  - Combtooth subtractive synthesis (combsub)
- NSF-HiFiGAN vocoder for audio enhancement
- Multi-speaker training support
- Voice mixing capability
- Basic real-time conversion GUI

### Architecture

```mermaid
flowchart TD
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["HubertSoft Encoder"]
    B --> C2["Pitch Extractor"]
    B --> C3["Volume Extractor"]
    
    C1 --> |"Unit Embeddings"| D["DDSP Synthesis"]
    C2 --> |"F0"| D
    C3 --> |"Volume"| D
    
    D --> D1["Sinusoidal Additive Model"]
    D --> D2["Combtooth Subtractive Model"]
    
    D1 --> E1["Raw Output"]
    D2 --> E1
    
    E1 --> F["NSF-HiFiGAN Enhancer"]
    
    F --> G["Enhanced Output Audio"]
    E1 --> |"Direct Path"| G
```

Sources: [README.md:159-167](), [README.md:307-334](), [cn_README.md:138-146](), [cn_README.md:316-341]()

## Version 2.0

Version 2.0 significantly improved the system's performance and real-time capabilities.

### Key Features

- Added real-time VST plugin support for DAW integration
- Optimized Combtooth Subtractive model for faster training
- Introduced faster variants:
  - CombSubFast model
  - CombSubSuperFast model
- Maintained backward compatibility with original models
- Significant training speed improvements

### Technical Improvements

The optimization of the Combtooth Subtractive model in Version 2.0 resulted in training speed improvements comparable to other voice conversion systems like RVC, making it much more practical for users with limited computing resources.

Sources: [cn_README.md:152-154]()

## Version 3.0 - Shallow Diffusion Model

Version 3.0 introduced major architectural changes by incorporating diffusion models alongside DDSP.

### Key Features

- Added shallow diffusion models (combining DDSP + Diff-SVC)
- Changed default encoder to ContentVec (previously HubertSoft)
- Discontinued VST plugin support, replaced with an improved standalone real-time frontend
- Introduced a cascade architecture combining DDSP and diffusion models
- Multiple inference methods:
  - DDIM (Denoising Diffusion Implicit Models)
  - PNDM (Pseudo Numerical Methods for Diffusion Models)
  - DPM-solver
  - UniPC

### Architecture

```mermaid
flowchart TD
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["ContentVec/HubertSoft Encoder"]
    B --> C2["Pitch Extractor"]
    B --> C3["Volume Extractor"]
    
    C1 --> |"Unit Embeddings"| D["DDSP Model"]
    C2 --> |"F0"| D
    C3 --> |"Volume"| D
    
    D --> E["Initial Synthesis"]
    
    E --> F["Shallow Diffusion"]
    F --> G["Diffusion Methods"]
    G --> G1["DDIM"]
    G --> G2["PNDM"]
    G --> G3["DPM-solver"]
    G --> G4["UniPC"]
    
    G1 --> H["Final Audio Output"]
    G2 --> H
    G3 --> H
    G4 --> H
    
    I["speedup Parameter"] --> F
    J["kstep Parameter"] --> F
```

### Inference Options

The main_diff.py script introduced in Version 3.0 provides several important parameters for controlling the diffusion process:

- `-ddsp`: Path to DDSP model checkpoint
- `-diff`: Path to diffusion model checkpoint
- `-speedup`: Acceleration factor for diffusion (reasonable values: 1-20)
- `-method`: Diffusion sampling method (ddim, pndm, dpm-solver, unipc)
- `-kstep`: Number of shallow diffusion steps (reasonable values: 100-300)

Sources: [README.md:101-137](), [README.md:138-150](), [cn_README.md:80-136]()

## Version 4.0 - Joint Training

Version 4.0 improved both training efficiency and inference quality through joint model training.

### Key Features

- Added RMVPE (Robust Melodic Pitch Estimation) pitch extractor
- Introduced joint training of DDSP + diffusion models
- Integrated DDSP models directly into diffusion models
- Eliminated the need for separate DDSP model loading during inference
- Improved inference speed with optimized implementation
- Enhanced audio quality with more effective training methodology

### Architecture

```mermaid
flowchart TD
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["ContentVec/HubertSoft Encoder"]
    B --> C2["RMVPE Pitch Extractor"]
    B --> C3["Volume Extractor"]
    
    C1 --> |"Unit Embeddings"| D["Joint DDSP+Diffusion Model"]
    C2 --> |"F0"| D
    C3 --> |"Volume"| D
    
    D --> D1["DDSP Component"]
    D --> D2["Diffusion Component"]
    
    D1 --> E["Initial Synthesis"]
    D2 --> F["Refinement"]
    
    E --> F
    F --> G["Final Audio Output"]
    
    H["speedup Parameter"] --> D2
    I["kstep Parameter"] --> D2
    J["method Parameter"] --> D2
```

### Technical Implementation

Version 4.0 uses a unified configuration file (`diffusion-new.yaml`) and a single training script (`train_diff.py`) to train a model that contains both DDSP and diffusion components. This approach simplifies the workflow and ensures better compatibility between the two components.

Sources: [README.md:63-99](), [cn_README.md:41-78]()

## Version 5.0 - Enhanced Performance

Version 5.0 focused on further improving speed and quality through enhanced models and faster pitch extraction.

### Key Features

- Added FCPE (Fast Context-aware Pitch Estimation) pitch extractor
- Improved DDSP and diffusion models
- Faster inference and training
- Enhanced audio quality
- Maintained architecture similar to 4.0 but with optimized components

### Technical Implementation

The version 5.0 implementation uses the `diffusion-fast.yaml` configuration file and maintains the same training and inference scripts as version 4.0. The main differences are in the model architecture details and the addition of the FCPE pitch extractor.

Sources: [README.md:27-62](), [cn_README.md:5-40](), [cn_README.md:160]()

## Version 6.0 - Rectified Flow Models (Experimental)

The latest version 6.0 introduces rectified flow models as an experimental feature for voice conversion.

### Key Features

- Added rectified-flow based models
- New ODE-based sampling approaches
- Support for Euler and RK4 (Runge-Kutta) sampling methods
- Configurable t_start parameter for ODE integration
- Maintained compatibility with previous DDSP and diffusion approaches

### Architecture

```mermaid
flowchart TD
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["ContentVec/HubertSoft Encoder"]
    B --> C2["FCPE/RMVPE Pitch Extractor"]
    B --> C3["Volume Extractor"]
    
    C1 --> |"Unit Embeddings"| D["Rectified Flow Model"]
    C2 --> |"F0"| D
    C3 --> |"Volume"| D
    
    D --> E["ODE Sampling"]
    E --> E1["Euler Method"]
    E --> E2["RK4 Method"]
    
    E1 --> F["Audio Output"]
    E2 --> F
    
    G["infer_step Parameter"] --> E
    H["method Parameter"] --> E
    I["t_start Parameter"] --> E
```

### Technical Implementation

Version 6.0 introduces new configuration, training, and inference scripts:
- Configuration: `reflow.yaml`
- Training: `train_reflow.py`
- Inference: `main_reflow.py`

The inference process for rectified flow models uses parameters different from those of diffusion models:
- `-step`: Number of sampling steps for rectified-flow ODE
- `-method`: 'euler' or 'rk4' (Runge-Kutta 4th order)
- `-ts`: Start time point of ODE (must be ≥ t_start in configuration file)

Sources: [README.md:5-24]()

## Configuration and Training Workflow Evolution

The system's configuration files and training workflows have evolved across versions:

| Version | Primary Configuration | Training Script | Inference Script | Real-time Interface |
|---------|----------------------|----------------|-----------------|-------------------|
| Original | combsub.yaml, sins.yaml | train.py | main.py | gui.py |
| 2.0 | combsub.yaml, sins.yaml | train.py | main.py | gui.py, VST Plugin |
| 3.0 | diffusion.yaml, combsub.yaml | train_diff.py, train.py | main_diff.py | gui_diff.py |
| 4.0 | diffusion-new.yaml | train_diff.py | main_diff.py | gui_diff.py |
| 5.0 | diffusion-fast.yaml | train_diff.py | main_diff.py | gui_diff.py |
| 6.0 | reflow.yaml | train_reflow.py | main_reflow.py | (TBD) |

Sources: [README.md:9-10](), [README.md:37-38](), [README.md:74-75](), [README.md:114-115](), [README.md:221-231](), [README.md:254-255]()

## Summary

DDSP-SVC has evolved from a simple DDSP-based voice conversion system to a sophisticated platform incorporating multiple synthesis approaches. Each version has brought significant improvements in terms of audio quality, training efficiency, and inference speed while maintaining compatibility with previous versions where possible. The latest experimental version with rectified flow models represents the cutting edge of this development, offering potential for further quality improvements.

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cn_README.md](cn_README.md)
- [ddsp/vocoder.py](ddsp/vocoder.py)

</details>



This document provides an overview of the main components that make up the DDSP-SVC voice conversion system. It describes the fundamental building blocks including models, feature extraction, training, and inference systems that work together to enable voice conversion functionality. For details on the end-to-end audio processing pipeline, see [Audio Processing Pipeline](#1.3).

## System Overview

DDSP-SVC consists of four primary component categories that work together to provide voice conversion capabilities:

```mermaid
flowchart TD
    A["DDSP-SVC System"] --> B["Model Architectures"]
    A --> C["Feature Extraction"]
    A --> D["Training Pipeline"]
    A --> E["Inference Systems"]
    
    B --> B1["DDSP Models"]
    B --> B2["Diffusion Models"]
    B --> B3["Rectified Flow Models"]
    
    C --> C1["F0 Extraction"]
    C --> C2["Volume Extraction"]
    C --> C3["Unit Encoding"]
    
    D --> D1["Data Preprocessing"]
    D --> D2["Model Training"]
    D --> D3["Checkpoint Management"]
    
    E --> E1["Non-real-time Inference"]
    E --> E2["Real-time GUI"]
    E --> E3["API-based Inference"]
```

Sources: [README.md:138-145](), [cn_README.md:138-145]()

## Model Architectures

DDSP-SVC incorporates multiple model architectures, each serving different purposes in the voice conversion process. The system has evolved through several versions, progressively adding more sophisticated models.

### DDSP Models

These models are the foundation of the system, built on Differentiable Digital Signal Processing (DDSP) techniques. They synthesize audio by combining signal processing with neural networks.

```mermaid
flowchart LR
    A["DDSP Models"] --> B["Sins"]
    A --> C["CombSub"]
    A --> D["CombSubFast"]
    A --> E["CombSubSuperFast"]
    
    B --> B1["Sinusoids Additive Synthesizer"]
    C --> C1["Combtooth Subtractive Synthesizer"]
    D --> D1["Faster Implementation"]
    E --> E1["Optimized for Speed"]
    
    B1 -.- F1["Unit2Control"]
    C1 -.- F1
    D1 -.- F1
    E1 -.- F1
    
    F1 --> G1["Parameter Prediction"]
```

Sources: [ddsp/vocoder.py:532-862]()

#### Sins Model

The Sinusoids Additive Synthesizer (`Sins` class) generates audio by combining multiple sinusoidal oscillators with noise. It:
- Creates harmonic content through sinusoidal oscillators
- Applies group delay for phase adjustments
- Adds filtered noise for non-harmonic components

Sources: [ddsp/vocoder.py:532-611]()

#### CombSub Models

There are three variants of the Combtooth Subtractive Synthesizer, each with different performance characteristics:

1. **CombSub**: Original implementation using frequency domain filtering
2. **CombSubFast**: Faster implementation with optimized FFT processing
3. **CombSubSuperFast**: Further optimized version with STFT-based approach

The CombSub models generate audio by:
- Creating a combtooth signal based on the input F0
- Applying spectral filtering to shape the harmonics
- Adding filtered noise for non-harmonic components

Sources: [ddsp/vocoder.py:613-862]()

### Diffusion Models

Added in version 3.0, the diffusion models enhance the quality of DDSP outputs through a shallow diffusion process:

```mermaid
flowchart TD
    A["Diffusion Models"] --> B["Shallow Diffusion"]
    A --> C["Full Diffusion"]
    
    B --> B1["Starts from DDSP Output"]
    B --> B2["Applies Limited Diffusion Steps"]
    
    C --> C1["Starts from Gaussian Noise"]
    C --> C2["Applies Complete Diffusion"]
    
    B1 --> D["Enhanced Audio Output"]
    B2 --> D
    C1 --> D
    C2 --> D
    
    E["Diffusion Sampling Methods"] --> E1["DDIM"]
    E --> E2["PNDM"]
    E --> E3["DPM-Solver"]
    E --> E4["UniPC"]
```

Sources: [README.md:101-157](), [cn_README.md:80-138]()

### Rectified Flow Models

Introduced in version 6.0 as an experimental feature, rectified flow models offer an alternative approach to voice conversion:

```mermaid
flowchart LR
    A["Rectified Flow Models"] --> B["ODE-based Sampling"]
    B --> B1["Euler Method"]
    B --> B2["RK4 Method"]
    
    C["Parameters"] --> C1["inference_step"]
    C --> C2["t_start"]
    
    A --> D["Audio Transformation"]
```

Sources: [README.md:5-24]()

## Feature Extraction

Feature extraction components convert raw audio into representations used by the models.

```mermaid
flowchart TD
    A["Raw Audio Input"] --> B["Feature Extraction"]
    
    B --> C["F0_Extractor"]
    B --> D["Volume_Extractor"]
    B --> E["Units_Encoder"]
    
    C --> C1["Pitch Extraction Methods"]
    C1 --> C11["parselmouth"]
    C1 --> C12["dio / harvest"]
    C1 --> C13["crepe"]
    C1 --> C14["rmvpe"]
    C1 --> C15["fcpe"]
    
    D --> D1["Amplitude Envelope"]
    
    E --> E1["Content Encoders"]
    E1 --> E11["ContentVec"]
    E1 --> E12["HubertSoft"]
    E1 --> E13["HubertBase"]
    E1 --> E14["Other Variants"]
    
    C --> F["F0 Features"]
    D --> G["Volume Features"]
    E --> H["Unit Features"]
    
    F --> I["Model Input"]
    G --> I
    H --> I
```

Sources: [ddsp/vocoder.py:22-157](), [ddsp/vocoder.py:160-464]()

### F0 Extraction

The `F0_Extractor` class supports multiple pitch extraction algorithms:

- **parselmouth**: Based on Praat's pitch detection
- **dio/harvest**: WORLD vocoder's pitch extractors
- **crepe**: CNN-based pitch estimator
- **rmvpe**: Robust Multiple-Voice Pitch Estimation (added in v4.0)
- **fcpe**: Fast and accurate pitch extractor (added in v5.0)

Sources: [ddsp/vocoder.py:22-144]()

### Volume Extraction

The `Volume_Extractor` class computes the amplitude envelope of the audio signal, providing volume information to the models.

Sources: [ddsp/vocoder.py:147-157]()

### Unit Encoding

The `Units_Encoder` class encodes audio into content features using various pre-trained models:

- **ContentVec**: Content vector extraction (default since v3.0)
- **HubertSoft**: Soft speech units from HuBERT
- **HubertBase/Large**: Different variants of HuBERT encoder
- **CNHubertSoft**: Chinese language specific encoder

These encoders transform raw audio into representations that capture phonetic content while removing speaker identity information.

Sources: [ddsp/vocoder.py:160-464]()

## Training Pipeline

The training pipeline prepares data and trains the various models in the system.

```mermaid
flowchart TD
    A["Training Pipeline"] --> B["Preprocessing"]
    B --> C["Dataset Creation"]
    
    A --> D["Model Training"]
    D --> D1["DDSP Training"]
    D --> D2["Diffusion Training"]
    D --> D3["Rectified Flow Training"]
    
    B --> B1["Audio Processing"]
    B1 --> B11["Extract F0"]
    B1 --> B12["Extract Volume"]
    B1 --> B13["Extract Units"]
    
    C --> C1["Training Dataset"]
    C --> C2["Validation Dataset"]
    
    D1 --> E["Model Checkpoints"]
    D2 --> E
    D3 --> E
    
    F["Configuration Files"] --> B
    F --> D
```

Sources: [README.md:209-294](), [cn_README.md:198-300]()

### Preprocessing

The preprocessing stage:
1. Arranges training and validation data
2. Extracts features (F0, volume, units)
3. Caches processed data for efficient training

The system supports both single-speaker and multi-speaker configurations.

Sources: [README.md:209-281](), [cn_README.md:198-286]()

### Model Training

Different training scripts handle various model types:
- `train.py`: For DDSP models
- `train_diff.py`: For diffusion models
- `train_reflow.py`: For rectified flow models

The training process includes:
- Batch creation and processing
- Loss calculation and optimization
- Validation and checkpoint saving
- TensorBoard logging for monitoring

Sources: [README.md:282-305](), [cn_README.md:290-311]()

## Inference Systems

The inference systems allow users to apply trained models for voice conversion.

```mermaid
flowchart TD
    A["Inference Systems"] --> B["Non-real-time Inference"]
    A --> C["Real-time Inference"]
    A --> D["API-based Inference"]
    
    B --> B1["main.py"]
    B --> B2["main_diff.py"]
    B --> B3["main_reflow.py"]
    B --> B4["batch_infer.py"]
    
    C --> C1["gui.py"]
    C --> C2["gui_diff.py"]
    
    D --> D1["flask_api.py"]
    
    B1 --> E["DDSP Inference"]
    B2 --> F["Diffusion Inference"]
    B3 --> G["Rectified Flow Inference"]
    
    C1 --> H["Real-time DDSP"]
    C2 --> I["Real-time Diffusion"]
    
    subgraph "Real-time Techniques"
        J["Sliding Window"]
        K["Cross-fading"]
        L["SOLA Concatenation"]
        M["Phase Vocoder"]
    end
    
    H --- J
    H --- K
    H --- L
    H --- M
    I --- J
    I --- K
    I --- L
    I --- M
```

Sources: [README.md:306-347](), [cn_README.md:312-354]()

### Non-real-time Inference

Non-real-time inference processes entire audio files with maximum quality:

- **Pure DDSP Inference**: Fast but lower quality
- **Enhanced Inference**: Uses vocoder for improved quality
- **Diffusion Inference**: Highest quality but slower
- **Rectified Flow Inference**: Alternative high-quality approach

Key parameters include:
- Input/output audio paths
- Model checkpoints
- Key change (semitones)
- Speaker ID or mixing ratios
- Enhancer settings
- Diffusion parameters (steps, method)

Sources: [README.md:306-334](), [cn_README.md:312-341]()

### Real-time Inference

Real-time inference enables live voice conversion through GUI applications:

- **gui.py**: Real-time interface for DDSP models
- **gui_diff.py**: Real-time interface for diffusion models

These interfaces implement specialized techniques for low-latency processing:
- Sliding window analysis
- Cross-fading for smooth transitions
- SOLA (Synchronous Overlap-Add) for audio concatenation
- Optional phase vocoder for improved quality

Sources: [README.md:336-347](), [cn_README.md:343-354]()

## Integration Pattern

The components work together in a cohesive pipeline for both training and inference:

```mermaid
flowchart LR
    A["Audio Input"] --> B["Feature Extraction"]
    B --> |"F0, Volume, Units"| C["Model Processing"]
    C --> D["Audio Synthesis"]
    D --> E["Post-processing/Enhancement"]
    E --> F["Audio Output"]
    
    G["Training Data"] --> H["Preprocessing"]
    H --> I["Model Training"]
    I --> J["Model Checkpoint"]
    J --> C
    
    K["User Parameters"] --> C
    K --> E
    
    subgraph "Feature Extractors"
        L["F0_Extractor"]
        M["Volume_Extractor"]
        N["Units_Encoder"]
    end
    
    subgraph "Models"
        O["DDSP Models"]
        P["Diffusion Models"]
        Q["Rectified Flow Models"]
    end
    
    L -.-> B
    M -.-> B
    N -.-> B
    
    O -.-> C
    P -.-> C
    Q -.-> C
```

Sources: [README.md](), [cn_README.md](), [ddsp/vocoder.py]()

## Summary

DDSP-SVC's key components are organized in a modular architecture that enables flexible configuration and progressive enhancement of voice conversion quality. The system has evolved through multiple versions, each adding new capabilities while maintaining compatibility with previous versions. This component-based design allows for future expansion and improvement of individual parts without disrupting the overall system.

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_infer.py](batch_infer.py)
- [main.py](main.py)
- [main_diff.py](main_diff.py)

</details>



## Purpose and Scope

This page describes the end-to-end audio processing pipeline in DDSP-SVC, from input audio loading to final voice conversion output. It covers the key components involved in processing audio for both DDSP and diffusion-based inference methods. For information about specific model architectures, see [Model Architectures](#2), and for training details, see [Training Pipeline](#3).

## Overview

The DDSP-SVC audio processing pipeline transforms input audio into converted output through several key stages: feature extraction, audio segmentation, model inference, and audio reconstruction. The system processes audio in segments to handle arbitrary-length inputs and applies various transformations based on user-defined parameters.

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        direction LR
        A["Input Audio"] --> B["Feature Extraction"]
        B --> |"f0, volume, units"| C["Audio Segmentation"]
        C --> D["Model Inference"]
        D --> E["Audio Reconstruction"]
        E --> F["Output Audio"]
        
        G["User Parameters"] --> B
        G --> D
    end
    
    subgraph "Feature Extraction"
        B1["F0 Extraction"]
        B2["Volume Extraction"]
        B3["Units Encoding"]
    end
    
    subgraph "User Parameters"
        G1["Speaker ID/Mix"]
        G2["Key Change"]
        G3["Formant Shift"]
        G4["Response Threshold"]
    end
    
    B -.-> B1
    B -.-> B2
    B -.-> B3
    
    G -.-> G1
    G -.-> G2
    G -.-> G3
    G -.-> G4
```

Sources: [main.py:152-281](), [main_diff.py:196-389](), [batch_infer.py:231-364]()

## Audio Input Handling

The pipeline begins by loading audio using librosa and converting it to mono if necessary. Input audio of any length is supported through a segmentation mechanism that cuts long audio into manageable slices.

```mermaid
flowchart LR
    A["librosa.load()"] --> B["Convert to Mono"]
    B --> C["Slicer"]
    C --> D["Audio Segments"]
    
    E["MD5 Hash Calculation"] --> F["Cache Management"]
    F --> |"For F0"| G["Cache Check"]
    G --> |"Cache Hit"| H["Load F0 from Cache"]
    G --> |"Cache Miss"| I["Calculate F0"]
    I --> J["Save F0 to Cache"]
```

Sources: [main.py:165-168](), [main.py:172-175](), [main.py:176-199](), [main.py:245-249]()

### Audio Segmentation

For efficient processing of long audio files, the system uses a `Slicer` class to break audio into manageable segments. This helps overcome memory limitations and enables processing of arbitrary-length inputs.

```python
def split(audio, sample_rate, hop_size, db_thresh = -40, min_len = 5000):
    slicer = Slicer(
                sr=sample_rate,
                threshold=db_thresh,
                min_length=min_len)       
    chunks = dict(slicer.slice(audio))
    # Process each chunk...
```

The segmentation process:
1. Divides audio based on silence detection (using dB threshold)
2. Ensures minimum segment length
3. Converts time positions to frame positions
4. Returns list of segments with their start frames

Sources: [main.py:123-139](), [main_diff.py:167-183]()

## Feature Extraction

The pipeline extracts three key features from the input audio:

### F0 (Pitch) Extraction

F0 extraction retrieves the fundamental frequency (pitch) contour of the input audio. DDSP-SVC supports multiple pitch extraction methods:

| Method | Description | Characteristics |
|--------|-------------|-----------------|
| rmvpe | Robust Mixed Voice Pitch Estimator | Default method, most robust |
| parselmouth | Based on Praat's algorithm | Good for clean speech |
| dio | DIO algorithm from WORLD vocoder | Fast with decent accuracy |
| harvest | HARVEST algorithm from WORLD | More accurate but slower |
| crepe | Convolutional REpresentation for Pitch Estimation | Deep learning-based |
| fcpe | Fast and accurate pitch estimator | Neural network-based |

The extracted F0 can be cached to speed up repeated conversions of the same audio file. The system also handles key changes (pitch shifting) at this stage.

Sources: [main.py:186-199](), [main_diff.py:230-248]()

### Volume Extraction

Volume extraction captures the amplitude envelope of the audio, which is crucial for reconstructing natural dynamics in the output:

1. The volume extractor calculates volume per frame
2. A threshold is applied to create a mask that identifies active vs. silent regions
3. This mask is further processed to avoid choppy transitions

Sources: [main.py:207-214](), [main_diff.py:254-262]()

### Unit Encoding

The content information (linguistic features) is extracted using a pre-trained encoder:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Units_Encoder"]
    B --> |"encode()"| C["Content Units"]
    
    D["Encoder Types"] --> B
    
    subgraph "Encoder Options"
        D1["ContentVec"]
        D2["HubertSoft"]
        D3["CNHubertSoftFish"]
    end
    
    D -.-> D1
    D -.-> D2
    D -.-> D3
```

The encoder transforms audio into latent representations of speech content, separating the content from speaker characteristics. The system supports several encoder types, with ContentVec being the default in recent versions.

Sources: [main.py:217-228](), [main_diff.py:264-275](), [batch_infer.py:400-411]()

## Model Processing

After feature extraction, the pipeline processes the features through one of several model types:

### DDSP Model Processing

The DDSP model synthesizes audio using the extracted features:

```mermaid
flowchart LR
    A["Units"] --> D["DDSP Model"]
    B["F0"] --> D
    C["Volume"] --> D
    E["Speaker ID/Mix"] --> D
    
    D --> F["Generated Audio"]
    F --> |"Optional"| G["Enhancer"]
    G --> H["Final Audio"]
    
    F --> |"No Enhancement"| H
```

The DDSP model produces audio directly from the extracted features, using the speaker ID (or mix of speaker IDs) to control voice characteristics.

Sources: [main.py:259-260](), [main.py:262-270]()

### Diffusion Model Processing

For diffusion-based processing, the pipeline can use:

1. Pure diffusion inference - generating from Gaussian noise
2. Shallow diffusion - starting from a DDSP-generated mel-spectrogram

```mermaid
flowchart TD
    A["Units"] --> C["Diffusion Model"]
    B["F0"] --> C
    D["Volume"] --> C
    E["Speaker ID/Mix"] --> C
    
    subgraph "Shallow Diffusion Options"
        F1["DDSP Generated Mel"]
        F2["Input Audio Mel"]
        F3["No Initial Condition (Pure Diffusion)"]
    end
    
    F1 --> |"k_step > 0"| C
    F2 --> |"k_step > 0, no DDSP"| C
    F3 --> |"k_step = None"| C
    
    C --> G["Mel-Spectrogram"]
    G --> H["Vocoder"]
    H --> I["Final Audio"]
```

The diffusion model can use various sampling methods (DDPM, DDIM, PNDM, DPM-Solver, UniPC) with configurable speedup parameters.

Sources: [main_diff.py:304-341](), [main_diff.py:356-378](), [batch_infer.py:320-340](), [batch_infer.py:348-362]()

## Audio Reconstruction

Once individual segments are processed, they need to be combined back into a single continuous audio stream:

### Masking

The system applies a volume-based mask to the generated audio to preserve the dynamics of the original audio:

1. The mask is derived from the volume envelope using a threshold
2. Areas below the threshold are set to zero, preserving silence
3. This prevents noise in silent sections

Sources: [main.py:210-214](), [main_diff.py:257-261]()

### Segment Recombination

For segmented audio, the pipeline recombines the processed segments with cross-fading to avoid discontinuities:

```mermaid
flowchart TD
    A["Processed Segments"] --> B["Calculate Silent Length"]
    B --> C{"Silent Length >= 0?"}
    C --> |"Yes"| D["Append Silent Segment + Audio"]
    C --> |"No"| E["Apply Cross-Fade"]
    D --> F["Update Current Length"]
    E --> F
    F --> G["Next Segment"]
    G --> |"Loop"| B
    G --> |"Done"| H["Write Output File"]
```

The cross-fade technique blends the end of one segment with the beginning of the next, creating smooth transitions between segments.

Sources: [main.py:142-149](), [main.py:273-280](), [main_diff.py:186-193](), [main_diff.py:382-388]()

## Inference Methods

DDSP-SVC offers multiple inference methods to accommodate different use cases:

### Single-File Processing

For processing individual audio files, the system provides:
- `main.py` - Pure DDSP inference
- `main_diff.py` - Diffusion-based inference 
- `main_reflow.py` - Rectified Flow-based inference

Sources: [main.py:152-281](), [main_diff.py:196-389]()

### Batch Processing

For processing multiple files, the system offers batch inference capabilities:

```mermaid
flowchart TD
    A["Input Directory"] --> B["File Enumeration"]
    B --> C["Process Each File"]
    C --> D["Output Directory"]
    
    subgraph "Process Each File"
        C1["Load Audio"]
        C2["Extract Features"]
        C3["Model Inference"]
        C4["Save Output"]
    end
    
    C -.-> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
```

The batch processing system traverses directories to find audio files matching specified extensions and processes them one by one.

Sources: [batch_infer.py:20-68](), [batch_infer.py:231-424]()

## User Parameters

The pipeline offers several parameters for controlling the voice conversion process:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| Speaker ID | Speaker identity for multi-speaker models | Controls voice characteristics |
| Speaker Mix Dict | Dictionary for mixing multiple speakers | Creates voice blends |
| Key Change | Semitone shifts for pitch | Changes perceived pitch |
| Formant Shift | Semitone shifts for formants | Changes perceived voice "size" |
| Response Threshold | dB threshold for masking | Controls noise suppression |
| Pitch Extractor | Method for F0 extraction | Affects pitch contour accuracy |
| F0 Min/Max | Frequency range for F0 extraction | Limits pitch extraction range |
| Enhancer | Use of enhancer for DDSP output | Improves audio quality |
| Speedup | Acceleration factor for diffusion sampling | Trades quality for speed |
| Method | Sampling method for diffusion | Controls diffusion process |
| k_step | Steps for shallow diffusion | Controls diffusion starting point |

Sources: [main.py:17-120](), [main_diff.py:29-164](), [batch_infer.py:84-227]()

## Implementation Details

### Caching Mechanism

To improve efficiency, the system implements caching for F0 extraction:

1. Input audio is hashed using MD5
2. The hash is used to check for cached F0 data
3. If available, F0 is loaded from cache
4. If not, F0 is calculated and cached for future use

This significantly speeds up repeated conversions of the same audio file.

Sources: [main.py:172-199](), [main_diff.py:215-243](), [batch_infer.py:238-268]()

### Device Management

The system automatically selects the appropriate computation device (CUDA or CPU):

```python
device = cmd.device
if device is None:
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
```

All models and tensors are loaded to the selected device for optimal performance.

Sources: [main.py:156-159](), [main_diff.py:200-203](), [batch_infer.py:371-374]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cn_README.md](cn_README.md)
- [configs/combsub.yaml](configs/combsub.yaml)
- [ddsp/vocoder.py](ddsp/vocoder.py)

</details>



This page provides a technical overview of the different model architectures used in DDSP-SVC for voice conversion. It covers the core synthesis models, including DDSP-based models, diffusion models, and rectified flow models. For information about the feature extraction process, see [Feature Extraction and Enhancement](#5), and for training details, see [Training Pipeline](#3).

## Overview of Model Architecture Evolution

DDSP-SVC has evolved through several versions, with each iteration adding new model architectures and refining existing ones. The system has progressed from pure DDSP models to hybrid architectures that combine DDSP with diffusion or rectified flow models.

```mermaid
flowchart LR
    A["DDSP Models (Original)"] --> B["DDSP + Shallow Diffusion (v3.0)"]
    B --> C["Integrated DDSP-Diffusion (v4.0)"]
    C --> D["Improved DDSP-Diffusion (v5.0)"]
    D --> E["Rectified Flow Models (v6.0)"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:101-158](), [cn_README.md:80-138]()

## DDSP Models

DDSP (Differentiable Digital Signal Processing) models form the foundation of DDSP-SVC. These models synthesize audio by applying signal processing techniques in a differentiable manner, allowing for end-to-end training. DDSP-SVC implements several variants of DDSP models with different performance characteristics.

### Architecture Components

All DDSP models in the system share a common architecture pattern:

```mermaid
flowchart TD
    Input["Inputs:
    - units_frames
    - f0_frames
    - volume_frames
    - speaker_id"] --> Unit2Ctrl["Unit2Control"]
    
    Unit2Ctrl --> SynthParams["Synthesis Parameters"]
    
    f0["f0 processing"] --> Exciter["Exciter Signal Generation"]
    
    SynthParams --> Filter["Filtering"]
    Exciter --> Filter
    
    Filter --> Output["Synthesized Audio"]
    
    subgraph "Parameters by Model Type"
        direction LR
        Sins["Sins:
        - amplitudes
        - group_delay
        - noise_magnitude"]
        
        CombSub["CombSub:
        - group_delay
        - harmonic_magnitude
        - noise_magnitude"]
        
        CombSubFast["CombSubFast:
        - harmonic_magnitude
        - harmonic_phase
        - noise_magnitude"]
        
        CombSubSuperFast["CombSubSuperFast:
        - harmonic_magnitude
        - harmonic_phase
        - noise_magnitude
        - noise_phase"]
    end
```

Sources: [ddsp/vocoder.py:532-862]()

### Sins Model (Sinusoids Additive Synthesiser)

The Sins model generates audio by additive synthesis of sinusoidal components. It represents the input as a sum of sinusoids with different frequencies and amplitudes.

Key components:
- Generates harmonics using sinusoidal oscillators
- Applies a group delay filter for phase manipulation
- Adds filtered noise for aperiodic components

```python
# Simplified implementation structure
class Sins(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, n_harmonics, n_mag_allpass, n_mag_noise, n_unit, n_spk):
        # Initialize parameters
        # Set up Unit2Control

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate phase from f0
        # Predict control parameters from units
        # Generate sinusoidal components
        # Apply group delay filter
        # Add filtered noise
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:532-611]()

### CombSub Model (Combtooth Subtractive Synthesiser)

The CombSub model uses subtractive synthesis with a combtooth exciter signal. It generates a harmonically rich combtooth waveform and then applies filtering to shape the spectrum.

Key components:
- Generates a combtooth signal as the exciter
- Applies filtering based on predicted parameters
- Uses frequency-domain filtering for harmonic and noise components

```python
# Simplified implementation structure
class CombSub(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, n_mag_allpass, n_mag_harmonic, n_mag_noise, n_unit, n_spk):
        # Initialize parameters
        # Set up Unit2Control

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate phase from f0
        # Predict control parameters from units
        # Generate combtooth exciter signal
        # Apply group delay and harmonic filters
        # Add filtered noise
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:788-862]()

### CombSubFast Model

The CombSubFast model is an optimized version of the CombSub model, designed for faster inference.

Key improvements:
- Uses FFT-based filtering for faster computation
- Eliminates the group delay prediction for simplified processing
- Uses overlap-add technique for frame-by-frame synthesis

```python
# Simplified implementation structure
class CombSubFast(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, n_unit, n_spk, use_pitch_aug, pcmer_norm):
        # Initialize parameters
        # Set up Unit2Control with simplified parameter split

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate phase from f0
        # Predict control parameters
        # Process with FFT-based filtering
        # Overlap-add for synthesis
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:712-786]()

### CombSubSuperFast Model

The CombSubSuperFast model is the most optimized version, using STFT-based processing for even faster computation.

Key improvements:
- Uses STFT instead of custom frequency filtering
- Includes phase prediction for both harmonic and noise components
- Optimized source generation for better performance

```python
# Simplified implementation structure
class CombSubSuperFast(torch.nn.Module):
    def __init__(self, sampling_rate, block_size, win_length, n_unit, n_spk, use_pitch_aug, pcmer_norm):
        # Initialize with STFT parameters
        # Set up Unit2Control with comprehensive parameter split

    def fast_source_gen(self, f0_frames):
        # Optimized combtooth generation

    def forward(self, units_frames, f0_frames, volume_frames, spk_id, ...):
        # Generate combtooth using fast method
        # Predict control parameters
        # Apply STFT-based filtering
        # Return synthesized audio
```

Sources: [ddsp/vocoder.py:613-711](), [configs/combsub.yaml:1-45]()

## Diffusion Models

Starting from version 3.0, DDSP-SVC incorporated diffusion models to enhance the quality of synthesized audio. These models operate on the output of the DDSP models or directly on the audio features.

### Shallow Diffusion (Version 3.0)

In version 3.0, a shallow diffusion model was introduced that works alongside DDSP models:

```mermaid
flowchart TD
    Input["Input Audio"] --> Features["Feature Extraction"]
    Features --> F0["F0 Extraction"]
    Features --> Volume["Volume Extraction"]
    Features --> Units["Units Encoding"]
    
    F0 --> DDSP["DDSP Model"]
    Volume --> DDSP
    Units --> DDSP
    
    DDSP --> DDSPOutput["DDSP Output"]
    
    DDSPOutput --> ShallowDiff["Shallow Diffusion Model"]
    F0 --> ShallowDiff
    Units --> ShallowDiff
    
    ShallowDiff --> EnhancedOutput["Enhanced Output Audio"]
    
    DDSPOutput -- "Direct Output (Optional)" --> FinalOutput["Final Output Audio"]
    EnhancedOutput --> FinalOutput
```

Key characteristics:
- Uses the DDSP output as a starting point for diffusion
- Performs a limited number of diffusion steps (shallow diffusion)
- Can be adjusted with parameters like `kstep` and `speedup`

Sources: [README.md:101-137](), [cn_README.md:80-119]()

### Integrated DDSP-Diffusion (Versions 4.0 and 5.0)

In versions 4.0 and 5.0, the DDSP and diffusion models are integrated into a single model:

```mermaid
flowchart TD
    Input["Input Audio"] --> Features["Feature Extraction"]
    Features --> F0["F0 Extraction"]
    Features --> Volume["Volume Extraction"]
    Features --> Units["Units Encoding"]
    
    F0 --> IntegratedModel["Integrated DDSP-Diffusion Model"]
    Volume --> IntegratedModel
    Units --> IntegratedModel
    Speaker["Speaker ID"] --> IntegratedModel
    
    IntegratedModel --> InternalDDSP["Internal DDSP Processing"]
    InternalDDSP --> DiffusionEnhancement["Diffusion Enhancement"]
    
    DiffusionEnhancement --> Output["Enhanced Output Audio"]
```

Key improvements:
- Joint training of DDSP and diffusion components
- Built-in DDSP model, eliminating the need for separate models
- Improved inference speed and quality
- Configurable sampling parameters like `method` and `kstep`

Sources: [README.md:27-99](), [cn_README.md:5-78]()

## Rectified Flow Models (Version 6.0)

The most recent addition to DDSP-SVC is the rectified flow model in version 6.0. This represents a new approach to generative modeling:

```mermaid
flowchart TD
    Input["Input Audio"] --> Features["Feature Extraction"]
    Features --> F0["F0 Extraction"]
    Features --> Volume["Volume Extraction"]
    Features --> Units["Units Encoding"]
    
    F0 --> ReflowModel["Rectified Flow Model"]
    Volume --> ReflowModel
    Units --> ReflowModel
    Speaker["Speaker ID"] --> ReflowModel
    
    ReflowModel --> ODESolver["ODE Solver (euler/rk4)"]
    ODESolver --> Output["Output Audio"]
```

Key characteristics:
- Uses ordinary differential equation (ODE) solvers for generation
- Configurable sampling with parameters like `infer_step`, `method`, and `t_start`
- Potentially higher quality than diffusion-based approaches

Sources: [README.md:5-24]()

## Model Selection and Configuration

The model type is configured in the YAML configuration files. For example, in `configs/combsub.yaml`, the model type is specified as:

```yaml
model:
  type: 'CombSubSuperFast'
  win_length: 2048
  n_spk: 1 # max number of different speakers
```

Different model types have different parameter requirements:
- `Sins`: Requires `n_harmonics`, `n_mag_allpass`, `n_mag_noise`
- `CombSub`: Requires `n_mag_allpass`, `n_mag_harmonic`, `n_mag_noise`
- `CombSubFast`: Has simplified parameters
- `CombSubSuperFast`: Requires `win_length` for STFT

Sources: [configs/combsub.yaml:18-21](), [ddsp/vocoder.py:474-529]()

## Technical Implementation Details

### Model Loading Mechanism

Models are loaded using the `load_model` function in `ddsp/vocoder.py`, which:
1. Reads the configuration from a YAML file
2. Creates the appropriate model instance based on the model type
3. Loads the model weights from a checkpoint
4. Returns the model and configuration

```python
def load_model(model_path, device='cpu'):
    # Read config file
    # Create model instance based on model type
    # Load model weights
    # Return model and configuration
```

Sources: [ddsp/vocoder.py:474-529]()

### Unit2Control Component

A key component in all DDSP models is the `Unit2Control` class, which:
1. Takes encoded units as input
2. Predicts control parameters for the synthesis
3. Supports speaker conditioning for multi-speaker models
4. Enables speaker mixing for voice timbre interpolation

The control parameters differ by model type, but typically include amplitude, phase, and noise parameters.

Sources: [ddsp/vocoder.py:16](), [ddsp/vocoder.py:549-569](), [ddsp/vocoder.py:631-637](), [ddsp/vocoder.py:728-734](), [ddsp/vocoder.py:804-809]()

## Comparative Analysis

Here's a comparative overview of the different model architectures:

| Model Type | Synthesis Method | Speed | Quality | Use Case |
|------------|------------------|-------|---------|----------|
| Sins | Additive synthesis | Slower | Good for tonal sounds | When harmonic precision is critical |
| CombSub | Subtractive synthesis | Moderate | Good general purpose | Balance of quality and speed |
| CombSubFast | FFT-based subtractive | Fast | Good for real-time | When speed is important |
| CombSubSuperFast | STFT-based subtractive | Very fast | Good for real-time | Default recommended model |
| DDSP+Diffusion | Hybrid | Slower | High | When quality is critical |
| Rectified Flow | ODE-based | Variable | Potentially highest | Experimental, quality-focused |

The CombSubSuperFast model is the recommended default for most uses due to its excellent balance of speed and quality. For highest quality (at the cost of speed), the diffusion or rectified flow models are recommended.

Sources: [README.md:5-158](), [cn_README.md:5-138](), [configs/combsub.yaml:1-45]()

---

# Page: DDSP Models

# DDSP Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/combsub.yaml](configs/combsub.yaml)
- [configs/sins.yaml](configs/sins.yaml)
- [ddsp/pcmer.py](ddsp/pcmer.py)
- [ddsp/unit2control.py](ddsp/unit2control.py)
- [ddsp/vocoder.py](ddsp/vocoder.py)

</details>



This page details the Differentiable Digital Signal Processing (DDSP) models used in DDSP-SVC. These models form the core voice synthesis component of the system, translating content vectors, pitch (F0), and volume information into audio waveforms. For information about Diffusion models used for enhancement, see [Diffusion Models](#2.2), and for Rectified Flow models, see [Rectified Flow Models](#2.3).

## Overview of DDSP Models

DDSP models combine neural networks with digital signal processing techniques to create differentiable synthesizers that can be trained end-to-end. In DDSP-SVC, these models serve as the primary voice synthesis component.

```mermaid
flowchart TD
    subgraph "DDSP Model Types"
        A["Sins<br>(Sinusoidal Additive)"] --> |Older|E["Parameters:<br>- n_harmonics<br>- n_mag_allpass<br>- n_mag_noise"]
        B["CombSub<br>(Combtooth Subtractive)"] --> |Older|F["Parameters:<br>- n_mag_allpass<br>- n_mag_harmonic<br>- n_mag_noise"]
        C["CombSubFast<br>(Optimized Combtooth)"] --> |Newer|G["Parameters:<br>- Simplified for speed"]
        D["CombSubSuperFast<br>(STFT-based Combtooth)"] --> |Current default|H["Parameters:<br>- win_length<br>- Uses STFT processing"]
    end
```

Sources: [ddsp/vocoder.py:532-862](), [configs/combsub.yaml:19-21](), [configs/sins.yaml:19-23]()

## Common Architecture

All DDSP models in the system share a similar architecture and workflow:

```mermaid
flowchart LR
    A["Inputs<br>(units, f0, volume)"] --> B["Unit2Control<br>Neural Network"]
    B --> C["Synthesizer<br>Parameters"]
    D["Source<br>Signal"] --> E["Filter<br>Network"]
    C --> E
    E --> F["Output<br>Audio"]
```

Sources: [ddsp/vocoder.py:486-529](), [ddsp/unit2control.py:26-108]()

### Input Processing

All DDSP models take the following inputs:

- **units_frames**: Content vectors representing linguistic features (B x n_frames x n_unit)
- **f0_frames**: Fundamental frequency information (B x n_frames x 1)
- **volume_frames**: Volume/amplitude information (B x n_frames x 1)
- **spk_id** or **spk_mix_dict**: Speaker identity information for multi-speaker models

These inputs are processed through the Unit2Control network to generate synthesizer parameters.

### Unit2Control System

The Unit2Control system is a neural network that converts content vectors and conditioning signals (F0, volume, speaker ID) into control parameters for the synthesizer.

```mermaid
flowchart TD
    subgraph "Unit2Control System"
        A["Content Vectors<br>(units)"] --> B1["Stack<br>(Conv1D layers)"]
        B1 --> C["Combined Features"]
        F0["F0 Information"] --> B2["F0 Embedding"]
        B2 --> C
        P["Phase"] --> B3["Phase Embedding"]
        B3 --> C
        V["Volume"] --> B4["Volume Embedding"]
        B4 --> C
        S["Speaker ID"] --> B5["Speaker Embedding"]
        B5 --> C
        C --> D["Decoder<br>(PCmer or ConformerNaive)"]
        D --> E["Norm Layer"]
        E --> F["Dense Output Layer"]
        F --> G["Split to Parameters"]
    end
```

Sources: [ddsp/unit2control.py:26-108](), [ddsp/pcmer.py:72-107]()

The Unit2Control architecture:
1. Processes input units through convolutional layers
2. Combines with embedded F0, phase, volume, and speaker information
3. Passes through a decoder network (PCmer or ConformerNaive)
4. Outputs synthesizer control parameters via a dense layer

## DDSP Model Types

### Sins (Sinusoidal Additive Synthesizer)

The Sins model uses additive synthesis to generate audio by summing multiple sine waves with different amplitudes and phases.

```mermaid
flowchart TD
    subgraph "Sins Model"
        A["Input Parameters"] --> B["Exciter Phase<br>Generation"]
        A --> C["Parameter Prediction<br>(Unit2Control)"]
        C --> D1["Amplitudes"]
        C --> D2["Group Delay"]
        C --> D3["Noise Magnitude"]
        B --> E1["Sinusoids Generation"]
        D1 --> E1
        E1 --> F1["Harmonic Signal"]
        D2 --> F1
        N["Random Noise"] --> F2["Noise Signal"]
        D3 --> F2
        F1 --> G["Final Signal"]
        F2 --> G
    end
```

Sources: [ddsp/vocoder.py:532-611](), [configs/sins.yaml:19-23]()

Key characteristics:
- Uses harmonic synthesis with `n_harmonics` sine waves
- Applies group delay for phase manipulation
- Generates and filters noise component
- Parameters controlled through YAML config: `n_harmonics`, `n_mag_allpass`, `n_mag_noise`

### CombSub (Combtooth Subtractive Synthesizer)

The CombSub model uses a combtooth wave (generated using the sinc function) as a source signal, then applies filtering to shape the harmonic content.

```mermaid
flowchart TD
    subgraph "CombSub Model"
        A["Input Parameters"] --> B["Exciter Phase<br>Generation"]
        A --> C["Parameter Prediction<br>(Unit2Control)"]
        C --> D1["Group Delay"]
        C --> D2["Harmonic Magnitude"]
        C --> D3["Noise Magnitude"]
        B --> E1["Combtooth Generation<br>(sinc function)"]
        E1 --> F1["Harmonic Filter"]
        D1 --> F1
        D2 --> F1
        F1 --> G1["Harmonic Signal"]
        N["Random Noise"] --> F2["Noise Filter"]
        D3 --> F2
        F2 --> G2["Noise Signal"]
        G1 --> H["Final Signal"]
        G2 --> H
    end
```

Sources: [ddsp/vocoder.py:788-862](), [configs/combsub.yaml:19-20]()

Key characteristics:
- Uses combtooth waveform generated with sinc function
- Applies dynamic-windowed LTV-FIR filtering with group-delay
- Separate filtering for harmonic and noise components
- Note: Labeled as "Old Version" in the code

### CombSubFast (Fast Combtooth Synthesizer)

A faster implementation of the CombSub model, optimized for performance.

```mermaid
flowchart TD
    subgraph "CombSubFast Model"
        A["Input Parameters"] --> B["Exciter Phase<br>Generation"]
        A --> C["Parameter Prediction<br>(Unit2Control)"]
        C --> D1["Harmonic Magnitude"]
        C --> D2["Harmonic Phase"]
        C --> D3["Noise Magnitude"]
        B --> E1["Combtooth Generation<br>(sinc function)"]
        E1 --> F1["FFT Processing"]
        N["Random Noise"] --> F2["FFT Processing"]
        D1 --> G["Signal Filtering<br>(Frequency Domain)"]
        D2 --> G
        D3 --> G
        F1 --> G
        F2 --> G
        G --> H["IFFT"]
        H --> I["Overlap-Add"]
        I --> J["Final Signal"]
    end
```

Sources: [ddsp/vocoder.py:712-786]()

Key characteristics:
- Uses frequency-domain processing with FFT for efficient computation
- Simplified control parameter structure
- Utilizes overlap-add method for reconstruction
- Faster than the original CombSub but with comparable quality

### CombSubSuperFast (STFT-based Combtooth Synthesizer)

The most optimized implementation, using STFT (Short-Time Fourier Transform) for even faster processing.

```mermaid
flowchart TD
    subgraph "CombSubSuperFast Model"
        A["Input Parameters"] --> B["Fast Source Generation"]
        A --> C["Parameter Prediction<br>(Unit2Control)"]
        C --> D1["Harmonic Magnitude"]
        C --> D2["Harmonic Phase"]
        C --> D3["Noise Magnitude"]
        C --> D4["Noise Phase"]
        B --> E1["Combtooth STFT"]
        N["Random Noise"] --> E2["Noise STFT"]
        D1 --> F["Filter Application<br>(STFT Domain)"]
        D2 --> F
        D3 --> F
        D4 --> F
        E1 --> F
        E2 --> F
        F --> G["ISTFT"]
        G --> H["Final Signal"]
    end
```

Sources: [ddsp/vocoder.py:613-711](), [configs/combsub.yaml:19-21]()

Key characteristics:
- Uses STFT for highly efficient spectral processing
- Complete frequency-domain processing with fast reconstruction
- Current default model type in DDSP-SVC
- Configured with `win_length` parameter for STFT window size

## Model Configuration and Loading

The DDSP models are configured through YAML files and loaded using the `load_model` function:

```mermaid
flowchart LR
    A["YAML Config"] --> B["model.type"]
    B --> C{"Model Type"}
    C --> |"Sins"|D1["Create Sins Model"]
    C --> |"CombSub"|D2["Create CombSub Model"]
    C --> |"CombSubFast"|D3["Create CombSubFast Model"]
    C --> |"CombSubSuperFast"|D4["Create CombSubSuperFast Model"]
    D1 --> E["Load Checkpoint"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["Return Model & Args"]
```

Sources: [ddsp/vocoder.py:475-529](), [configs/combsub.yaml:1-45](), [configs/sins.yaml:1-47]()

The model type and parameters are specified in configuration YAML files:

| Configuration | Description |
|---------------|-------------|
| `model.type` | Model type (Sins, CombSub, CombSubFast, CombSubSuperFast) |
| `model.n_harmonics` | Number of harmonics for Sins model |
| `model.n_mag_allpass` | Number of allpass filter parameters |
| `model.n_mag_harmonic` | Number of harmonic magnitude parameters |
| `model.n_mag_noise` | Number of noise magnitude parameters |
| `model.win_length` | Window length for CombSubSuperFast STFT processing |
| `model.n_spk` | Number of speakers supported by the model |

## Integration with DDSP-SVC System

The DDSP models are integrated into the larger DDSP-SVC voice conversion pipeline:

```mermaid
flowchart LR
    subgraph "DDSP-SVC Pipeline"
        A["Input Audio"] --> B["Feature Extraction"]
        B --> C1["F0 Extraction"]
        B --> C2["Volume Extraction"]
        B --> C3["Content Vector<br>Extraction"]
        C1 --> D["DDSP Model"]
        C2 --> D
        C3 --> D
        D --> E["Output Audio"]
        E --> F["Optional Diffusion<br>Enhancement"]
        F --> G["Final Output"]
    end
```

Sources: [ddsp/vocoder.py:22-145](), [ddsp/vocoder.py:147-157](), [ddsp/vocoder.py:160-464]()

The DDSP model serves as the primary synthesis component, converting the extracted features into audio. The system can optionally use diffusion models or vocoders for further enhancement.

## Model Selection

CombSubSuperFast is the default and recommended model type in current versions of DDSP-SVC due to its combination of high quality and computational efficiency. However, other model types remain available for specialized use cases or research purposes.

Sources: [configs/combsub.yaml:19-21](), [ddsp/vocoder.py:613-711]()

---

# Page: Diffusion Models

# Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/diffusion-new-fp16.yaml](configs/diffusion-new-fp16.yaml)
- [configs/diffusion-new.yaml](configs/diffusion-new.yaml)
- [configs/diffusion.yaml](configs/diffusion.yaml)
- [diffusion/infer_gt_mel.py](diffusion/infer_gt_mel.py)
- [diffusion/vocoder.py](diffusion/vocoder.py)
- [gui_diff_locale.py](gui_diff_locale.py)

</details>



This page documents the diffusion models used in the DDSP-SVC voice conversion system. Diffusion models serve as an enhancement mechanism to improve the quality of synthesized audio. For information about DDSP models themselves, see [DDSP Models](#2.1), and for information about newer Rectified Flow models, see [Rectified Flow Models](#2.3).

## Introduction to Diffusion Models in DDSP-SVC

Diffusion models in DDSP-SVC are neural networks that gradually denoise a signal to generate high-quality mel-spectrograms. They operate by iteratively refining the output through a series of steps, transforming noise into coherent audio representations. Within the DDSP-SVC framework, diffusion models extend the capabilities of the base DDSP models by providing enhanced audio quality.

The system has evolved through several versions:

- **Version 3.0**: Introduced shallow diffusion models as a separate component that enhances DDSP output
- **Version 4.0**: Integrated DDSP and diffusion models into a single unified architecture
- **Version 5.0**: Further improved the integrated model with optimizations for speed and quality

Sources: [README.md:102-148]()

## Diffusion Model Architecture

Diffusion models in DDSP-SVC are implemented using a Gaussian diffusion process. There are three main model architectures that incorporate diffusion:

### Unit2Mel (Version 3.0)

This model converts encoded speech units directly to mel-spectrograms using a diffusion process. It accepts unit embeddings, pitch (f0), volume, and optional speaker embeddings as input.

```mermaid
flowchart LR
    subgraph "Unit2Mel"
        Units["Units\n(B x n_frames x n_unit)"] --> UnitEmbed["unit_embed"]
        F0["F0\n(B x n_frames x 1)"] --> F0Embed["f0_embed"]
        Volume["Volume\n(B x n_frames x 1)"] --> VolumeEmbed["volume_embed"]
        SpeakerId["Speaker ID"] --> SpkEmbed["spk_embed"]
        
        UnitEmbed --> Sum(("+"))
        F0Embed --> Sum
        VolumeEmbed --> Sum
        SpkEmbed --> Sum
        
        Sum --> Decoder["GaussianDiffusion\n(WaveNet backbone)"]
        Decoder --> MelSpec["Mel-Spectrogram\n(B x n_frames x n_mels)"]
    end
```

Sources: [diffusion/vocoder.py:171-218]()

### Unit2Wav (Version 4.0)

This model incorporates both DDSP and diffusion components in a single architecture. It first generates audio using a DDSP model (CombSubFast), then enhances it with a diffusion model.

```mermaid
flowchart LR
    subgraph "Unit2Wav"
        Units["Units\n(B x n_frames x n_unit)"] --> DDSP["DDSP Model\n(CombSubFast)"]
        F0["F0\n(B x n_frames x 1)"] --> DDSP
        Volume["Volume\n(B x n_frames x 1)"] --> DDSP
        SpeakerId["Speaker ID"] --> DDSP
        
        DDSP --> DDSPWav["DDSP Audio"]
        DDSP --> Hidden["Hidden Features"]
        
        DDSPWav --> Vocoder["Vocoder.extract"]
        Vocoder --> DDSPMel["DDSP Mel"]
        
        Hidden --> DiffModel["GaussianDiffusion\n(WaveNet backbone)"]
        DDSPMel --> DiffModel
        
        DiffModel --> EnhancedMel["Enhanced Mel-Spectrogram"]
        EnhancedMel --> VocoderInfer["Vocoder.infer"]
        F0 --> VocoderInfer
        VocoderInfer --> FinalAudio["Final Audio"]
    end
```

Sources: [diffusion/vocoder.py:221-267]()

### Unit2WavFast (Version 5.0)

A faster version of Unit2Wav, using a more efficient DDSP model (CombSubSuperFast) and a different diffusion backbone (NaiveV2Diff).

```mermaid
flowchart LR
    subgraph "Unit2WavFast"
        Units["Units\n(B x n_frames x n_unit)"] --> DDSP["DDSP Model\n(CombSubSuperFast)"]
        F0["F0\n(B x n_frames x 1)"] --> DDSP
        Volume["Volume\n(B x n_frames x 1)"] --> DDSP
        SpeakerId["Speaker ID"] --> DDSP
        
        DDSP --> DDSPWav["DDSP Audio"]
        DDSP --> Hidden["Hidden Features"]
        
        DDSPWav --> Vocoder["Vocoder.extract"]
        Vocoder --> DDSPMel["DDSP Mel"]
        
        DDSPMel --> DiffModel["GaussianDiffusion\n(NaiveV2Diff backbone)"]
        
        DiffModel --> EnhancedMel["Enhanced Mel-Spectrogram"]
        EnhancedMel --> VocoderInfer["Vocoder.infer"]
        F0 --> VocoderInfer
        VocoderInfer --> FinalAudio["Final Audio"]
    end
```

Sources: [diffusion/vocoder.py:269-314]()

## Diffusion Process

The diffusion process in DDSP-SVC follows these key concepts:

1. **Gaussian Diffusion**: The core algorithm that progressively adds and then removes noise.
2. **Neural Network Backbone**: Either WaveNet or NaiveV2Diff that predicts the noise at each step.
3. **Sampling Methods**: Different algorithms for generating samples from the diffusion model.

### Sampling Methods

The system supports multiple diffusion sampling methods:

| Method | Description | Speed vs Quality |
|--------|-------------|-----------------|
| DDIM | Denoising Diffusion Implicit Models | Faster, lower quality |
| PNDM | Pseudo Numerical Methods for Diffusion Models | Balanced speed and quality |
| DPM-Solver | Diffusion Probability Model Solver | Fast with good quality (recommended) |
| UniPC | Unified Predictor-Corrector | High quality, slower |

Sources: [configs/diffusion.yaml:29-31](), [README.md:140-146]()

## Shallow Diffusion vs Full Diffusion

DDSP-SVC implements two diffusion approaches:

```mermaid
flowchart LR
    subgraph "Full Gaussian Diffusion"
        Noise["Random Noise"] --> |"Multiple Denoising Steps (k_step)"| DiffModel1["Diffusion Model"]
        DiffModel1 --> MelSpec1["Mel-Spectrogram"]
    end
    
    subgraph "Shallow Diffusion"
        SourceMel["Source Mel\n(from DDSP)"] --> |"Fewer Denoising Steps (k_step)"| DiffModel2["Diffusion Model"]
        DiffModel2 --> MelSpec2["Enhanced Mel-Spectrogram"]
    end
```

- **Full Gaussian Diffusion**: Starts from random noise and runs the complete diffusion process
- **Shallow Diffusion**: Starts from a mel-spectrogram generated by a DDSP model and applies fewer diffusion steps, preserving some characteristics of the source while enhancing quality

Sources: [README.md:140-146](), [diffusion/vocoder.py:196-217](), [diffusion/vocoder.py:257-266]()

## Inference Parameters

The diffusion models' behavior can be controlled through several key parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `speedup` | Acceleration factor for diffusion process | 10-20 (higher values reduce quality) |
| `k_step` | Number of diffusion steps | 100-300 (more steps = higher quality, slower) |
| `method` | Sampling algorithm | 'ddim', 'pndm', 'dpm-solver', 'unipc' |

Sources: [configs/diffusion.yaml:29-31](), [README.md:140-146]()

## Inference Pipeline

The inference process for diffusion models follows this general workflow:

```mermaid
flowchart TD
    Input["Input Audio"] --> ExtractFeatures["Extract Features\n(Units, F0, Volume)"]
    ExtractFeatures --> |"Units"| DiffusionModel["Diffusion Model"]
    ExtractFeatures --> |"F0"| DiffusionModel
    ExtractFeatures --> |"Volume"| DiffusionModel
    SpeakerId["Speaker ID"] --> DiffusionModel
    
    subgraph "Diffusion Parameters"
        SpeedUp["Speedup"]
        Method["Method\n(ddim/pndm/dpm-solver/unipc)"]
        KStep["k_step\n(Diffusion Steps)"]
    end
    
    SpeedUp --> DiffusionModel
    Method --> DiffusionModel
    KStep --> DiffusionModel
    
    DiffusionModel --> MelSpec["Enhanced Mel-Spectrogram"]
    MelSpec --> Vocoder["Vocoder"]
    ExtractFeatures --> |"F0"| Vocoder
    Vocoder --> OutputAudio["Output Audio"]
```

Sources: [diffusion/infer_gt_mel.py:35-59](), [README.md:138-151]()

## Real-time Usage

For real-time applications, DDSP-SVC provides a GUI interface for working with diffusion models:

```mermaid
flowchart LR
    AudioInput["Audio Input"] --> BufferManagement["Buffer Management"]
    BufferManagement --> |"Audio Chunks"| FeatureExtraction["Feature Extraction"]
    FeatureExtraction --> |"Units, F0, Volume"| DiffusionInference["Diffusion Inference"]
    
    GUIControls["GUI Controls"] --> |"Speaker ID,\nSpeedup,\nk_step,\nMethod"| DiffusionInference
    
    DiffusionInference --> |"Enhanced Mel"| VocoderSynthesis["Vocoder Synthesis"]
    VocoderSynthesis --> |"Audio Chunks"| CrossFade["Cross-Fade Processing"]
    CrossFade --> AudioOutput["Audio Output"]
```

The GUI allows control over:
- Diffusion model selection
- Speedup settings
- Diffusion depth (k_step)
- Diffusion algorithm selection

Sources: [gui_diff_locale.py:38-44](), [README.md:154-158]()

## Training a Diffusion Model

Training a diffusion model in DDSP-SVC requires the following steps:

1. Prepare training data in the correct format
2. Configure the model parameters in the relevant YAML file
3. Run the preprocessing step
4. Train the model

### Key Configuration Parameters

The diffusion model's behavior is controlled by several parameters in the configuration file:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `n_layers` | Number of layers in the diffusion model | model.n_layers |
| `n_chans` | Number of channels in the model | model.n_chans |
| `n_hidden` | Size of hidden layers | model.n_hidden |
| `use_pitch_aug` | Whether to use pitch augmentation | model.use_pitch_aug |
| `k_step_max` | Maximum diffusion steps during training | model.k_step_max |

Sources: [configs/diffusion.yaml:18-24](), [configs/diffusion-new.yaml:18-24]()

### Training Command

```bash
python train_diff.py -c configs/diffusion.yaml
```

Sources: [README.md:126-128](), [README.md:79-81]()

## Integration with Other Components

The diffusion model integrates with several other components in the DDSP-SVC system:

```mermaid
flowchart TD
    ContentVec["ContentVec Encoder"] --> |"Unit Embeddings"| DiffusionModel["Diffusion Model"]
    HubertSoft["HubertSoft Encoder"] --> |"Unit Embeddings"| DiffusionModel
    
    PitchExtractor["Pitch Extractor\n(RMVPE/FCPE)"] --> |"F0"| DiffusionModel
    VolumeExtractor["Volume Extractor"] --> |"Volume"| DiffusionModel
    
    DiffusionModel --> MelSpec["Mel-Spectrogram"]
    MelSpec --> NSFHiFiGAN["NSF-HiFiGAN Vocoder"]
    NSFHiFiGAN --> Audio["Final Audio"]
    
    SpeakerID["Speaker ID"] --> DiffusionModel
```

Sources: [configs/diffusion.yaml:1-13](), [diffusion/vocoder.py:80-91]()

## Version Comparison

Here's a comparison of the different diffusion model versions in DDSP-SVC:

| Feature | Version 3.0 | Version 4.0 | Version 5.0 |
|---------|------------|------------|------------|
| Model Class | Unit2Mel | Unit2Wav | Unit2WavFast |
| Architecture | Separate DDSP + Diffusion | Integrated DDSP + Diffusion | Optimized Integrated Model |
| Backbone | WaveNet | WaveNet | NaiveV2Diff |
| DDSP Component | External | CombSubFast | CombSubSuperFast |
| Inference Command | main_diff.py with -ddsp and -diff | main_diff.py with -diff only | main_diff.py with -diff only |

Sources: [README.md:101-148](), [diffusion/vocoder.py:43-68]()

---

# Page: Rectified Flow Models

# Rectified Flow Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/reflow.yaml](configs/reflow.yaml)
- [main_reflow.py](main_reflow.py)
- [reflow/reflow.py](reflow/reflow.py)

</details>



## Purpose and Scope

This document describes the Rectified Flow Models in DDSP-SVC, introduced as an experimental feature in version 6.0. Rectified Flow Models represent an alternative approach to the diffusion models covered in [Diffusion Models](#2.2), using a different mathematical framework for generating audio spectrograms while maintaining high-quality voice conversion capabilities.

## Overview

Rectified Flow is a generative modeling technique that leverages ordinary differential equations (ODEs) to model the transformation path between noise and data. Unlike diffusion models that use a step-by-step denoising process, Rectified Flow models define continuous transformation paths and can generate samples by solving these ODEs.

```mermaid
flowchart LR
    subgraph "Rectified Flow Architecture"
        A["Random Noise"] -->|"ODE Solver (Euler/RK4)"| B["Generated Mel-Spectrogram"]
        C["Conditioning\n(Units, F0, Volume)"] -->|"Velocity Function"| D["Flow Trajectory"]
        D --> B
    end
```

Sources: [reflow/reflow.py:8-105](), [configs/reflow.yaml:18-25]()

## Core Components

The Rectified Flow implementation consists of two primary components:

1. **Velocity Function**: Predicts the direction and magnitude of flow from noise to data
2. **ODE Solver**: Uses methods like Euler or Runge-Kutta (RK4) to integrate along the flow path

```mermaid
classDiagram
    class RectifiedFlow {
        velocity_fn
        out_dims
        spec_min
        spec_max
        reflow_loss()
        sample_euler()
        sample_rk4()
        forward()
        norm_spec()
        denorm_spec()
    }
    
    class ODE_Solver {
        <<interface>>
        sample()
    }
    
    class Euler_Solver {
        sample_euler()
    }
    
    class RK4_Solver {
        sample_rk4()
    }
    
    RectifiedFlow --> ODE_Solver
    ODE_Solver <|.. Euler_Solver
    ODE_Solver <|.. RK4_Solver
```

Sources: [reflow/reflow.py:8-17](), [reflow/reflow.py:37-49]()

### RectifiedFlow Class

The core implementation is in the `RectifiedFlow` class, which handles both training and inference:

- **Initialization**: Takes a velocity function, output dimensions, and spectrogram normalization parameters
- **Loss Calculation**: `reflow_loss` computes training loss between predicted and actual velocity
- **Sampling Methods**: `sample_euler` and `sample_rk4` implement different ODE solvers
- **Forward Pass**: Manages both training and inference paths

Sources: [reflow/reflow.py:8-111]()

## Mathematical Foundation

Rectified Flow models work by solving the ODE:

dx/dt = v(x_t, t, condition)

Where:
- x_t is the state at time t
- v is the velocity function
- condition is auxiliary information (units, F0, volume)

During training, the model learns to predict the velocity function. During inference, this ODE is solved numerically.

```mermaid
flowchart LR
    subgraph "Training"
        A1["Data Point x₁"] --> B1["Noisy Point x₀"]
        B1 --> C1["Interpolated Point x_t"]
        C1 --> D1["Predict Velocity v(x_t, t)"]
        D1 --> E1["Loss: ||(x₁-x₀) - v||"]
    end
    
    subgraph "Inference"
        A2["Noise x₀"] --> B2["ODE Solver"]
        B2 --> C2["Generated x₁"]
        D2["Velocity Function v(x_t, t)"] --> B2
    end
```

Sources: [reflow/reflow.py:20-35](), [reflow/reflow.py:51-105]()

## Training Process

The training process for Rectified Flow models involves:

1. Initializing a random noise tensor x_0
2. Sampling a random time point t ∈ (0,1)
3. Linearly interpolating between x_0 and the target data x_1 to get x_t
4. Predicting the velocity at x_t
5. Computing the loss between predicted velocity and the optimal velocity (x_1 - x_0)
6. Optimizing the model parameters

```mermaid
sequenceDiagram
    participant T as "Train Loop"
    participant D as "Data Loader"
    participant R as "RectifiedFlow Model"
    participant L as "Loss Function"
    
    T->>D: Load batch (mel-spectrogram)
    D->>T: Return normalized target data (x₁)
    T->>R: Forward pass with data
    R->>R: Generate random noise (x₀)
    R->>R: Sample random time t
    R->>R: Interpolate x_t = x₀ + t(x₁-x₀)
    R->>R: Predict velocity v(x_t, t)
    R->>L: Compute reflow_loss
    L->>T: Return loss value
    T->>R: Backpropagate gradients
```

Sources: [reflow/reflow.py:20-35]()

### Loss Function

The Rectified Flow implementation supports multiple loss types:

- `l1`: L1 distance between true and predicted velocities
- `l2`: Mean squared error between true and predicted velocities
- `l2_lognorm`: Weighted mean squared error with log-normal weighting

The default loss is `l2_lognorm`, which applies time-dependent weights to focus on certain parts of the trajectory.

Sources: [reflow/reflow.py:20-35]()

## Inference Process

During inference, the model generates audio by:

1. Starting from a random noise tensor (or a mixture of noise and the input)
2. Iteratively applying the ODE solver to move along the flow
3. Converting the final state to a mel-spectrogram
4. Using a vocoder to convert the mel-spectrogram to audio

```mermaid
flowchart TD
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["ContentVec\nEncoder"]
    B --> C2["F0 Extraction\n(RMVPE)"]
    B --> C3["Volume Extraction"]
    
    C1 --> D["Condition Vector"]
    C2 --> D
    C3 --> D
    
    E["Random Noise"] --> F["RectifiedFlow\nModel"]
    D --> F
    
    F --> G["ODE Solver\n(Euler/RK4)"]
    G --> H["Generated\nMel-Spectrogram"]
    H --> I["NSF-HiFiGAN\nVocoder"]
    I --> J["Output Audio"]
    
    subgraph "Parameter Controls"
        K["infer_step"]
        L["method (euler/rk4)"]
        M["t_start"]
    end
    
    K --> G
    L --> G
    M --> E
```

Sources: [main_reflow.py:180-336](), [reflow/reflow.py:51-105]()

### Key Inference Parameters

- **infer_step**: Number of sampling steps (higher = better quality, slower inference)
- **method**: ODE solver method ('euler' or 'rk4')
- **t_start**: Starting point for ODE integration (typically between 0 and 1)

Sources: [main_reflow.py:125-146](), [configs/reflow.yaml:30-32]()

## Integration with DDSP-SVC

Rectified Flow models integrate with the existing DDSP-SVC framework, using the same feature extraction and conditioning mechanisms:

```mermaid
flowchart LR
    subgraph "DDSP-SVC System"
        F["Feature Extraction"] --> C["Conditioning"]
        C --> M["Model Selection"]
        
        M -->|"Version 3.0-5.0"| D["Diffusion Models"]
        M -->|"Version 1.0-6.0"| P["DDSP Models"]
        M -->|"Version 6.0"| R["Rectified Flow Models"]
        
        D --> V["Vocoder"]
        P --> V
        R --> V
        
        V --> O["Output Audio"]
    end
```

Sources: [README.md:5-24](), [main_reflow.py:180-336]()

## Configuration

The Rectified Flow models are configured through the `reflow.yaml` configuration file:

| Parameter | Description |
|-----------|-------------|
| `model.type` | Set to 'RectifiedFlow' |
| `model.n_layers` | Number of layers in the velocity network |
| `model.n_chans` | Number of channels in the velocity network |
| `model.t_start` | Starting point for ODE integration during training (default: 0.7) |
| `infer.infer_step` | Default number of sampling steps (default: 20) |
| `infer.method` | Default ODE solver method (default: 'euler') |

Sources: [configs/reflow.yaml:18-32]()

## Usage Examples

### Training a Rectified Flow Model

```bash
# Preprocessing
python preprocess.py -c configs/reflow.yaml

# Training
python train_reflow.py -c configs/reflow.yaml
```

Sources: [README.md:7-17]()

### Inference with a Rectified Flow Model

```bash
python main_reflow.py -i <input.wav> -m <model_ckpt.pt> -o <output.wav> -k <keychange> -id <speaker_id> -step <infer_step> -method <method> -ts <t_start>
```

Sources: [README.md:19-24]()

## Performance Considerations

- The Euler method is faster but potentially less accurate than RK4
- Higher `infer_step` values improve quality but increase inference time
- The `t_start` parameter should be ≥ the value used during training
- Setting `t_start` closer to 1 increases the influence of input audio on output

Sources: [README.md:24](), [main_reflow.py:292-298]()

## Relationship to Diffusion Models

While both Rectified Flow and Diffusion models transform noise to data, they differ in key ways:

| Rectified Flow | Diffusion Models |
|----------------|------------------|
| Continuous ODE-based transformation | Discrete step-by-step denoising |
| Flexible trajectory via ODE solving | Fixed forward process, reverse sampling |
| Often fewer sampling steps | Typically requires more sampling steps |
| Introduced in DDSP-SVC v6.0 | Introduced in DDSP-SVC v3.0-5.0 |

Sources: [README.md:5-24](), [README.md:27-99]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/combsub.yaml](configs/combsub.yaml)
- [data_loaders.py](data_loaders.py)
- [logger/utils.py](logger/utils.py)
- [solver.py](solver.py)

</details>



This page documents the training pipeline for the DDSP-SVC voice conversion system. It covers the complete process from configuration setup to model training, validation, and checkpointing. For information about model architectures, see [Model Architectures](#2), and for inference, see [Inference Systems](#4).

## Overview

The DDSP-SVC training pipeline is a systematic process that prepares data, trains models, and validates performance. The pipeline is designed to be flexible, supporting different model architectures while maintaining a consistent workflow.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        A["Configuration Loading"] --> B["Data Preparation"]
        B --> C["Data Loading"]
        C --> D["Model Initialization"]
        D --> E["Training Loop"]
        E --> F["Validation"]
        F --> G["Model Checkpointing"]
        F --> E
    end
    
    A1["YAML Config Files"] --> A
    B1["Audio Dataset"] --> B
    C1["Data Loaders"] --> C
    D1["Model Architectures"] --> D
    G --> G1["Saved Model Checkpoints"]
```
**Figure: Overview of the DDSP-SVC Training Pipeline**

Sources: [solver.py](), [data_loaders.py](), [configs/combsub.yaml]()

## Configuration Setup

The training pipeline begins with loading configuration parameters from YAML files. These files contain all necessary settings for data preprocessing, model architecture, and training parameters.

### Key Configuration Parameters

| Category | Parameters | Description |
|----------|------------|-------------|
| Data | `f0_extractor`, `sampling_rate`, `block_size`, `duration` | Audio processing parameters |
| Model | `type`, `win_length`, `n_spk` | Model architecture settings |
| Training | `batch_size`, `cache_all_data`, `epochs`, `lr` | Training hyperparameters |
| Environment | `expdir`, `gpu_id` | Environment settings |

The configuration is loaded using the `load_config` function:

```mermaid
flowchart LR
    A["load_config()"] --> B["YAML File"]
    B --> C["DotDict Object"]
    C --> D["Training Pipeline"]
```
**Figure: Configuration Loading Process**

Sources: [logger/utils.py:68-73](), [configs/combsub.yaml]()

## Data Preparation and Loading

### Dataset Structure

The training pipeline expects a specific folder structure for audio data:

```
data/
├── train/
│   ├── audio/
│   ├── f0/
│   ├── volume/
│   └── units/
└── val/
    ├── audio/
    ├── f0/
    ├── volume/
    └── units/
```

Each folder contains preprocessed audio features used during training.

### Data Loading System

The data loading system consists of two main components:
1. `AudioDataset`: A custom PyTorch dataset class that handles loading and preprocessing audio data
2. `get_data_loaders`: A function that creates data loaders for training and validation

```mermaid
classDiagram
    class AudioDataset {
        +path_root
        +waveform_sec
        +sample_rate
        +hop_size
        +paths
        +whole_audio
        +data_buffer
        +__getitem__(file_idx)
        +get_data(name_ext, data_buffer)
        +__len__()
    }
    
    class get_data_loaders {
        +args
        +whole_audio
        +return loader_train, loader_valid
    }
    
    get_data_loaders --> AudioDataset : creates
```
**Figure: Data Loading System Classes**

Sources: [data_loaders.py:52-89](), [data_loaders.py:92-250]()

### Data Loading Process

The data loading process involves several steps:

1. **Initialization**: The `AudioDataset` is initialized with paths to training or validation data.
2. **Feature Loading**: Features (audio, f0, volume, units) are loaded from disk, either all at once or on demand.
3. **Data Batching**: Samples are grouped into batches for efficient training.
4. **Feature Extraction**: During training, random segments are extracted from the audio files.

```mermaid
flowchart TD
    A["get_data_loaders()"] --> B["Create AudioDataset"]
    B --> C["Load Features"]
    C --> |"cache_all_data=True"| D["Cache All Data"]
    C --> |"cache_all_data=False"| E["Load On Demand"]
    D --> F["Create DataLoader"]
    E --> F
    F --> G["Batched Data"]
    
    subgraph "Each Training Iteration"
        H["__getitem__()"] --> I["Select Random Audio Segment"]
        I --> J["Extract Features"]
        J --> K["Return Data Batch"]
    end
    
    G --> H
```
**Figure: Data Loading and Processing Flow**

Sources: [data_loaders.py:52-89](), [data_loaders.py:177-247]()

## Training Process

The training process is managed by the `train` function in [solver.py:69-148](). This function coordinates the entire training loop, including model updates, logging, validation, and checkpointing.

### Training Loop Structure

```mermaid
flowchart TD
    A["train()"] --> B["Initialize Saver"]
    B --> C["Count Model Parameters"]
    C --> D["Start Training Loop"]
    
    D --> E["For each epoch"]
    E --> F["For each batch"]
    
    F --> G["Load Batch Data"]
    G --> H["Forward Pass"]
    H --> I["Calculate Loss"]
    I --> J["Backpropagation"]
    J --> K["Optimizer Step"]
    
    K --> L{"Log Interval?"}
    L --> |"Yes"| M["Log Training Info"]
    L --> |"No"| N{"Validation Interval?"}
    M --> N
    
    N --> |"Yes"| O["Save Checkpoint"]
    N --> |"No"| F
    O --> P["Run Validation"]
    P --> Q["Log Validation Results"]
    Q --> F
```
**Figure: Training Loop Structure**

Sources: [solver.py:69-148]()

### Training Components

1. **Saver**: Manages logging, model saving, and tracking of training progress.
2. **Optimizer**: Updates model parameters based on calculated gradients.
3. **Loss Function**: Computes the loss between generated audio and ground truth.
4. **Model**: The neural network that generates audio based on input features.

### Forward Pass

During training, the model takes four inputs:
- `units`: Content features extracted from the input audio
- `f0`: Fundamental frequency (pitch) information
- `volume`: Volume information
- `spk_id`: Speaker identity

The model outputs:
- `signal`: Generated audio
- Intermediate representations (`s_h`, `s_n`)

```mermaid
flowchart LR
    subgraph "Model Inputs"
        A["units"]
        B["f0"]
        C["volume"]
        D["spk_id"]
    end
    
    subgraph "DDSP Model"
        E["Forward Pass"]
    end
    
    subgraph "Model Outputs"
        F["signal (audio)"]
        G["s_h, s_n (intermediate)"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
```
**Figure: Model Forward Pass**

Sources: [solver.py:93]()

## Validation and Testing

The validation process is handled by the `test` function in [solver.py:9-66](). This function evaluates the model on a separate validation dataset to monitor training progress.

### Validation Process

```mermaid
flowchart TD
    A["test()"] --> B["Set Model to Eval Mode"]
    B --> C["Initialize Metrics"]
    C --> D["For each batch in validation set"]
    
    D --> E["Load Batch Data"]
    E --> F["Forward Pass"]
    F --> G["Calculate Loss"]
    G --> H["Log Audio Samples"]
    
    H --> I["Calculate Average Loss"]
    I --> J["Calculate Real-Time Factor"]
    J --> K["Return Validation Loss"]
```
**Figure: Validation Process**

Sources: [solver.py:9-66]()

### Key Metrics

During validation, several metrics are tracked:
- **Loss**: The reconstruction loss between generated and ground-truth audio
- **Real-Time Factor (RTF)**: The ratio of processing time to audio duration, indicating inference speed

## Model Checkpointing

Model checkpoints are saved at regular intervals during training, allowing for recovery from interruptions and providing snapshots of model performance over time.

### Checkpointing Process

```mermaid
flowchart TD
    A["Training Loop"] --> B{"Validation Interval?"}
    B --> |"No"| A
    B --> |"Yes"| C["Save Model Checkpoint"]
    C --> D["Run Validation"]
    D --> A
    
    C --> E["Model State Dict"]
    C --> F["Optimizer State Dict (optional)"]
    C --> G["Global Step"]
    
    E --> H["Checkpoint File"]
    F --> H
    G --> H
```
**Figure: Model Checkpointing Process**

Sources: [solver.py:129-130](), [logger/utils.py:97-122]()

### Checkpoint Structure

Each checkpoint includes:
- **Model state dict**: The weights of the model
- **Optimizer state dict** (optional): The state of the optimizer
- **Global step**: The current training step

## Practical Training Guide

### Starting Training

Training is initiated by calling the `train` function with appropriate arguments:
- Configuration parameters
- Model instance
- Optimizer
- Loss function
- Training and validation data loaders

### Training Configuration Examples

For training a CombSub model, the configuration would include:

```yaml
# Model type
model:
  type: 'CombSubSuperFast'
  win_length: 2048
  n_spk: 1

# Training settings
train:
  batch_size: 24
  cache_all_data: true
  cache_device: 'cpu'
  cache_fp16: true
  epochs: 100000
  interval_log: 10
  interval_val: 2000
  lr: 0.0005
```

### Common Training Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `batch_size` | Number of samples per batch | 16-32 |
| `lr` | Learning rate | 0.0001-0.001 |
| `cache_all_data` | Whether to cache all data in memory | true/false |
| `cache_device` | Device for caching data | 'cpu'/'cuda' |
| `epochs` | Maximum number of training epochs | 100-1000+ |
| `interval_val` | Steps between validation | 1000-5000 |

Sources: [configs/combsub.yaml:33-44]()

## Conclusion

The DDSP-SVC training pipeline provides a robust framework for training voice conversion models. Its modular design allows for flexibility in model architecture and training configuration while maintaining a consistent workflow for data loading, training, validation, and checkpointing.

For information about specific model architectures, see [Model Architectures](#2), and for using trained models for inference, see [Inference Systems](#4).

---

# Page: Preprocessing

# Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [draw.py](draw.py)
- [preprocess.py](preprocess.py)
- [requirements.txt](requirements.txt)

</details>



This document explains the preprocessing pipeline used in DDSP-SVC to prepare audio data for model training. Preprocessing is a critical step that transforms raw audio files into the feature representations required by the various models (DDSP, Diffusion, and Rectified Flow). For information about data loading during training, see [Data Loading](#3.2), and for detailed training processes, see [Training DDSP Models](#3.3) and [Training Diffusion Models](#3.4).

## Overview of Preprocessing

The preprocessing step in DDSP-SVC extracts and organizes several key features from raw audio files:

1. **F0 (Fundamental Frequency)**: Pitch information extracted from the audio
2. **Volume**: Amplitude envelope information
3. **Units**: Content representations encoded from the audio
4. **Mel Spectrograms**: Generated for diffusion or rectified flow models when applicable

These features are computed for both training and validation datasets and stored in a structured directory format for efficient access during training.

```mermaid
flowchart TD
    A["Raw Audio Files"] --> B["Preprocessing Script"]
    B --> C1["F0 Extraction"]
    B --> C2["Volume Extraction"]
    B --> C3["Units Encoding"]
    B --> C4["Mel Spectrogram\nExtraction (Optional)"]
    
    C1 --> D["NPY Files Storage"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    E["Configuration File"] --> B
```

Sources: [preprocess.py:35-141](). [preprocess.py:152-197]()

## Directory Structure

The preprocessing pipeline organizes extracted features into a specific directory structure:

```mermaid
flowchart TD
    A["Data Root Directory"] --> B1["train"]
    A --> B2["val"]
    
    B1 --> C1["audio/"]
    B1 --> C2["f0/"]
    B1 --> C3["volume/"]
    B1 --> C4["units/"]
    B1 --> C5["mel/ (optional)"]
    B1 --> C6["aug_mel/ (optional)"]
    B1 --> C7["aug_vol/ (optional)"]
    B1 --> C8["skip/"]
    
    B2 --> D1["audio/"]
    B2 --> D2["f0/"]
    B2 --> D3["volume/"]
    B2 --> D4["units/"]
    B2 --> D5["mel/ (optional)"]
    B2 --> D6["aug_mel/ (optional)"]
    B2 --> D7["aug_vol/ (optional)"]
    B2 --> D8["skip/"]
```

Sources: [preprocess.py:37-44](), [preprocess.py:194-197]()

## Feature Extraction Process

### F0 Extraction

F0 (fundamental frequency) represents the pitch contour of the audio. The system supports multiple F0 extraction methods, including:

- **RMVPE**: Robust model-based pitch estimator
- **FCPE**: Fast and accurate pitch estimator
- **CREPE**: Convolutional representation for pitch estimation
- **Parselmouth**: Praat-based pitch extraction
- **Dio**: Digital signal processing-based method from WORLD vocoder

The extracted F0 values are interpolated for unvoiced segments to provide a continuous pitch representation.

### Volume Extraction

Volume information is extracted using a simple moving-average based approach that captures the amplitude envelope of the audio signal. This is crucial for correctly reproducing dynamics in the synthesized output.

### Units Encoding

Content units are encoded using a pre-trained model (such as ContentVec, HuBERT, or WavLM) that extracts semantic content features from the audio. These features represent the linguistic and timbral content of the speech, independent of pitch and volume.

### Mel Spectrogram Extraction (Optional)

For diffusion and rectified flow models, mel spectrograms are additionally extracted to provide a more detailed spectral representation of the audio. These models may also use data augmentation techniques during preprocessing:

```mermaid
flowchart TD
    A["Audio Input"] --> B["Standard Feature Extraction"]
    A --> C["Augmented Feature Extraction"]
    
    B --> B1["Mel Spectrogram"]
    B --> B2["Volume"]
    
    C --> C1["Random Volume Shift"]
    C1 --> C2["Augmented Mel Spectrogram"]
    C1 --> C3["Augmented Volume"]
    
    C --> C4["Random Pitch Shift\n(Optional)"]
    C4 --> C2
```

Sources: [preprocess.py:80-94](), [preprocess.py:171-178]()

## Preprocessing Implementation

The preprocessing pipeline is implemented in `preprocess.py` and is driven by a configuration file that specifies parameters such as:

- Sampling rate and hop size
- F0 extractor type and parameters
- Encoder type and checkpoint
- Paths to training and validation datasets
- Model type (which determines additional preprocessing steps)

The core preprocessing function processes each audio file:

1. Loads the audio and converts to mono if necessary
2. Extracts volume information
3. Extracts mel spectrograms (if required) and performs augmentation
4. Encodes units from the audio
5. Extracts F0 and performs interpolation
6. Saves all extracted features as numpy files

Files that fail F0 extraction (typically completely silent files) are moved to a `skip` directory.

```mermaid
flowchart TD
    A["Configuration\nLoading"] --> B["Initialize Extractors"]
    B --> C["Process Training Data"]
    C --> D["Process Validation Data"]
    
    subgraph "For Each Audio File"
    E["Load Audio"] --> F["Extract Features"]
    F --> G{"F0 Extraction\nSuccessful?"}
    G -->|"Yes"| H["Save Features as NPY"]
    G -->|"No"| I["Move to Skip Directory"]
    end
    
    C --> E
    D --> E
```

Sources: [preprocess.py:35-127](), [preprocess.py:193-197]()

## Data Splitting for Training and Validation

For creating a validation set from training data, DDSP-SVC includes a utility script (`draw.py`) that:

1. Randomly selects a percentage of files from the training directory
2. Moves these files to the validation directory
3. Maintains the original directory structure
4. Ensures selected files meet minimum length requirements (default 2 seconds)

This helps maintain a proper separation between training and validation data while ensuring the validation set is representative.

```mermaid
flowchart TD
    A["Training Directory"] --> B["draw.py Script"]
    B --> C["Extract Sample Rate %"]
    C --> D["Select Files"]
    D --> E{"File Length > Min?"}
    E -->|"Yes"| F["Move to Validation"]
    E -->|"No"| G["Skip File"]
    
    H["Command Line\nArguments"] --> B
```

Sources: [draw.py:10-136]()

## Feature Format and Storage

All extracted features are stored as NumPy (`.npy`) files with the same name as the original audio file but with the `.npy` extension. This allows for efficient loading during training.

| Feature Type | Directory | Format | Dimensions |
|--------------|-----------|--------|------------|
| F0 | f0/ | NumPy array | [Time frames] |
| Volume | volume/ | NumPy array | [Time frames] |
| Units | units/ | NumPy array | [Time frames, Unit dimension] |
| Mel Spectrogram | mel/ | NumPy array | [Time frames, Mel bins] |
| Augmented Mel | aug_mel/ | NumPy array | [Time frames, Mel bins] |
| Augmented Volume | aug_vol/ | NumPy array | [Time frames] |

For pitch augmentation, an additional dictionary file `pitch_aug_dict.npy` is saved in the data root directory to store the pitch shift values used for each file.

Sources: [preprocess.py:62-67](), [preprocess.py:108-122](), [preprocess.py:135-136]()

## Running the Preprocessing Pipeline

The preprocessing pipeline is executed through the command line:

```
python preprocess.py -c path/to/config.yaml [-d device]
```

Where:
- `-c` or `--config`: Path to the configuration file (required)
- `-d` or `--device`: Computing device ('cpu' or 'cuda', defaults to 'cuda' if available)

The system will process all audio files in the specified directories and generate the necessary feature files for training.

Sources: [preprocess.py:17-33](), [preprocess.py:143-150]()

## Requirements and Dependencies

The preprocessing pipeline depends on several Python libraries:

- **librosa**: Audio loading and processing
- **numpy**: Numerical operations
- **torch**: Deep learning operations
- **pyworld**: F0 extraction (Dio method)
- **parselmouth**: F0 extraction (Praat method)
- **torchcrepe**: F0 extraction (CREPE method)
- **torchfcpe**: F0 extraction (FCPE method)

These dependencies must be installed before running the preprocessing script.

Sources: [requirements.txt:1-27]()

---

# Page: Data Loading

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_loaders.py](data_loaders.py)
- [diffusion/data_loaders.py](diffusion/data_loaders.py)
- [diffusion/solver.py](diffusion/solver.py)
- [logger/utils.py](logger/utils.py)
- [solver.py](solver.py)

</details>



This page documents the data loading system in DDSP-SVC, which is responsible for preparing and processing audio data for model training and validation. The data loading system handles audio files, features (F0, volume), and unit encodings, providing them to the training pipeline in an efficient manner.

For information about preprocessing steps before data loading, see [Preprocessing](#3.1). For details on how the loaded data is used in training, see [Training DDSP Models](#3.3) and [Training Diffusion Models](#3.4).

## Overview

The DDSP-SVC data loading system is designed to efficiently load and process training data from disk, with options for caching to memory for faster training. It supports both DDSP models and diffusion models with slight differences in implementation.

```mermaid
flowchart TD
    A["Audio Dataset Directory"] --> B["traverse_dir"]
    B --> C["File Paths"]
    C --> D["AudioDataset"]
    
    D --> E["__init__"]
    E --> F["Load Features"]
    F --> G1["f0 files (.npy)"]
    F --> G2["volume files (.npy)"]
    F --> G3["unit files (.npy)"]
    F --> G4["audio files (.wav)"]
    
    D --> H["__getitem__"]
    H --> I["get_data"]
    I --> J["Data Batch"]
    
    K["get_data_loaders"] --> L["DataLoader"]
    D --> L
    L --> M["Training Loop"]
```

Sources: [data_loaders.py:10-251](), [diffusion/data_loaders.py:10-277]()

## Directory Structure

The data loading system expects a specific directory structure for the dataset:

```
dataset_root/
├── audio/         # Original audio files (.wav)
├── f0/            # Extracted F0 features (.npy)
├── volume/        # Extracted volume features (.npy)
├── units/         # Extracted content units (.npy)
└── mel/           # MEL spectrograms (for diffusion models) (.npy)
```

For diffusion models, additional directories are required:
```
dataset_root/
├── ...
├── aug_mel/       # Augmented MEL spectrograms (.npy)
├── aug_vol/       # Augmented volume features (.npy)
└── pitch_aug_dict.npy  # Pitch augmentation dictionary
```

Sources: [data_loaders.py:112-119](), [diffusion/data_loaders.py:112-123]()

## Core Components

### File Traversal Function

The `traverse_dir` function is used to find all files with specific extensions in a directory, with options for filtering by included or excluded strings.

```mermaid
flowchart TD
    A["traverse_dir Function"] --> B["Walk Directory Tree"]
    B --> C{"File Extension Match?"}
    C -->|"Yes"| D{"Amount Limit Reached?"}
    C -->|"No"| B
    D -->|"Yes"| E["Return File List"]
    D -->|"No"| F{"String Include Check"}
    F -->|"Pass"| G{"String Exclude Check"}
    G -->|"Pass"| H["Add to File List"]
    H --> B
    F -->|"Fail"| B
    G -->|"Fail"| B
```

Sources: [data_loaders.py:11-49](), [diffusion/data_loaders.py:11-49]()

### Data Loaders Creation

The `get_data_loaders` function creates DataLoader instances for both training and validation sets.

| Parameter | Description |
|-----------|-------------|
| `args.data.train_path` | Path to training data directory |
| `args.data.valid_path` | Path to validation data directory |
| `args.data.duration` | Audio segment duration in seconds |
| `args.data.block_size` | Hop size for processing |
| `args.data.sampling_rate` | Audio sampling rate |
| `args.train.cache_all_data` | Whether to load all data into memory |
| `args.train.batch_size` | Batch size for training |
| `args.train.num_workers` | Number of worker processes for data loading |
| `args.model.n_spk` | Number of speakers for multi-speaker models |

Sources: [data_loaders.py:52-89](), [diffusion/data_loaders.py:52-89]()

## AudioDataset Class

The `AudioDataset` class is the core component for data handling, responsible for loading audio files and associated features.

### Initialization

During initialization, the dataset:
1. Finds all audio files in the specified directory
2. Optionally loads all data into memory (when `load_all_data=True`)
3. Always loads F0 and volume data for efficient random access
4. For multi-speaker training, extracts speaker IDs from directory names

```mermaid
sequenceDiagram
    participant A as "AudioDataset.__init__"
    participant B as "traverse_dir"
    participant C as "Data Files"
    participant D as "Memory Cache"
    
    A->>B: Get file paths
    B->>A: Return file list
    
    loop For each file
        A->>C: Load f0, volume data
        C->>A: Return features
        
        alt load_all_data=True
            A->>C: Load audio and units
            C->>A: Return audio and units
            A->>D: Store all data in data_buffer
        else load_all_data=False
            A->>D: Store only f0 and volume in data_buffer
        end
    end
```

Sources: [data_loaders.py:92-176](), [diffusion/data_loaders.py:92-195]()

### Data Retrieval Process

When a batch of data is requested during training:

1. The `__getitem__` method selects a file based on the index
2. The method checks if the audio duration is sufficient
3. It calls `get_data` to retrieve or load the relevant portion of data
4. For random access in training, it selects a random segment of the audio
5. For validation or when `whole_audio=True`, it processes the entire audio file

```mermaid
flowchart TD
    A["__getitem__(file_idx)"] --> B{"Check Duration"}
    B -->|"Too Short"| C["Get Next File"]
    B -->|"Sufficient"| D["get_data()"]
    
    D --> E{"whole_audio?"}
    E -->|"Yes"| F["Process Entire File"]
    E -->|"No"| G["Select Random Segment"]
    
    G --> H{"Data in Memory?"}
    H -->|"Yes"| I["Retrieve from data_buffer"]
    H -->|"No"| J["Load from Disk"]
    
    F --> K["Return Data Dictionary"]
    I --> K
    J --> K
```

Sources: [data_loaders.py:178-247](), [diffusion/data_loaders.py:198-275]()

### Data Structure

Each data item returned from the dataset is a dictionary with the following keys:

| Key | Description | Shape |
|-----|-------------|-------|
| `audio` | Audio waveform | `[1, T]` |
| `f0` | Fundamental frequency | `[N, 1]` |
| `volume` | Volume envelope | `[N, 1]` |
| `units` | Content units | `[N, D]` |
| `spk_id` | Speaker ID | `[1]` |
| `name` | File name | string |

For diffusion models, the dictionary also includes:
- `mel`: MEL spectrogram
- `aug_shift`: Pitch augmentation value
- `name_ext`: Full file name with extension

Where:
- `T` is the number of audio samples
- `N` is the number of frames
- `D` is the dimension of the unit features

Sources: [data_loaders.py:247](), [diffusion/data_loaders.py:275]()

## Data Augmentation

The DDSP-SVC data loading system supports two types of augmentation:

### 1. Volume Augmentation

For standard DDSP models, volume augmentation is applied by:
1. Calculating the maximum amplitude of the audio
2. Determining a safe range for volume shift
3. Applying a random volume shift in log10 scale
4. Adjusting both audio and volume features by this shift

```python
max_amp = float(torch.max(torch.abs(audio))) + 1e-5
max_shift = min(1, np.log10(1/max_amp))
log10_vol_shift = random.uniform(-1, max_shift)
audio_aug = audio * (10 ** log10_vol_shift)
volume_frames_aug = volume_frames * (10 ** log10_vol_shift)
```

Sources: [data_loaders.py:236-245]()

### 2. Pitch and Volume Augmentation for Diffusion Models

For diffusion models, the system supports:
1. Pitch augmentation using a pre-computed dictionary
2. Selection between original and augmented MEL spectrograms and volume features

```mermaid
flowchart LR
    A["get_data()"] --> B{"Use Augmentation?"}
    B -->|"Yes"| C["Load aug_mel & aug_vol"]
    B -->|"No"| D["Load original mel & volume"]
    
    C --> E["Apply Pitch Shift from pitch_aug_dict"]
    
    E --> F["Return Augmented Data"]
    D --> G["Return Original Data"]
```

Sources: [diffusion/data_loaders.py:215-273]()

## Integration with Training Pipeline

The data loaders are integrated into the training pipeline through the `train` function in `solver.py`:

```mermaid
flowchart TD
    A["get_data_loaders()"] --> B["loader_train"]
    A --> C["loader_valid"]
    
    B --> D["train()"]
    C --> E["test()"]
    
    D -->|"For each epoch"| F["For each batch"]
    F --> G["Get data batch"]
    G --> H["Model forward pass"]
    H --> I["Calculate loss"]
    I --> J["Backpropagate"]
    
    E -->|"Periodic validation"| K["Evaluate model"]
    K --> L["Log results"]
```

The training loop:
1. Iterates through batches provided by the data loader
2. Moves tensor data to the appropriate device (CPU/GPU)
3. Feeds the data to the model
4. Calculates loss and performs backpropagation
5. Periodically validates the model using the validation data loader

Sources: [solver.py:69-146](), [diffusion/solver.py:88-193]()

## Memory Management and Performance Optimization

The DDSP-SVC data loading system includes several optimizations:

1. **Data Caching**: Option to load all data into memory with `load_all_data=True`
2. **Device Selection**: Data can be cached directly on the training device (CPU/GPU)
3. **Half Precision**: Option to use FP16 for cached data with `fp16=True`
4. **Parallel Loading**: Multi-worker data loading for CPU-cached data

```mermaid
flowchart TD
    A["Data Loading Options"] --> B["Cache Strategy"]
    B --> B1["load_all_data=True"]
    B --> B2["load_all_data=False"]
    
    A --> C["Device Strategy"]
    C --> C1["cache_device='cpu'"]
    C --> C2["cache_device='cuda'"]
    
    A --> D["Precision Strategy"]
    D --> D1["cache_fp16=True"]
    D --> D2["cache_fp16=False"]
    
    A --> E["Parallel Loading"]
    E --> E1["num_workers > 0"]
    E --> E2["num_workers = 0"]
    
    B1 --> F["Fast Training"]
    C2 --> F
    D1 --> F
    B2 --> G["Lower Memory Usage"]
```

Sources: [data_loaders.py:58-71](), [diffusion/data_loaders.py:58-71](), [data_loaders.py:149-176](), [diffusion/data_loaders.py:154-195]()

## Differences Between Standard and Diffusion Model Data Loading

While the core data loading logic is similar, there are key differences between the standard DDSP and diffusion model data loaders:

| Feature | Standard DDSP | Diffusion Models |
|---------|--------------|------------------|
| Primary audio representation | Raw waveform | MEL spectrogram |
| Augmentation | Simple volume augmentation | Pitch and volume augmentation |
| Additional data | - | `aug_mel`, `aug_vol`, `pitch_aug_dict.npy` |
| Return structure | Uses `audio` key | Uses `mel` key |

Sources: [data_loaders.py:92-250](), [diffusion/data_loaders.py:92-277]()

## Conclusion

The DDSP-SVC data loading system efficiently manages audio data for model training, providing a flexible framework that can be adapted to different model architectures. The system balances memory usage and processing speed through various caching strategies, while supporting data augmentation to improve model robustness.

---

# Page: Training DDSP Models

# Training DDSP Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/combsub.yaml](configs/combsub.yaml)
- [data_loaders.py](data_loaders.py)
- [logger/utils.py](logger/utils.py)
- [solver.py](solver.py)

</details>



This page explains the process of training DDSP (Differentiable Digital Signal Processing) models in the DDSP-SVC voice conversion system. For information about training diffusion models, see [Training Diffusion Models](#3.4).

## Purpose and Scope

This document covers the complete workflow for training DDSP models, including data preparation, configuration settings, the training process, validation, and model saving. The focus is on the technical implementation details that enable users to effectively train their own DDSP models for voice conversion tasks.

## Training Overview

Training a DDSP model in DDSP-SVC involves several interconnected components that work together to enable the model to learn the mapping between input features and audio output.

```mermaid
flowchart TD
    A["Audio Dataset"] --> B["Data Preprocessing"]
    B --> C["Data Loading"]
    C --> D["Training Loop"]
    D --> E["Model Update"]
    E --> |"Iteration"| D
    D --> |"Periodic"| F["Validation"]
    F --> G["Model Checkpoint"]
    H["Configuration File"] --> B
    H --> C
    H --> D
```

The training process follows these main steps:
1. **Data Preparation**: Audio files are preprocessed to extract features like F0 (pitch), volume, and content units
2. **Data Loading**: The preprocessed data is loaded in batches for training
3. **Training Loop**: The model is iteratively updated to minimize the loss between generated and target audio
4. **Validation**: The model is periodically evaluated on a validation set
5. **Checkpoint Saving**: Model states are saved at regular intervals

Sources: [solver.py:69-147](), [data_loaders.py:52-89]()

## Configuration Settings

Training parameters are defined in YAML configuration files. These settings control various aspects of the training process, from data processing to model architecture and training hyperparameters.

### Key Configuration Components

```mermaid
graph TD
    A["Configuration File (YAML)"] --> B["Data Configuration"]
    A --> C["Model Configuration"]
    A --> D["Training Configuration"]
    A --> E["Environment Configuration"]
    
    B --> B1["F0 Extractor Selection"]
    B --> B2["Audio Parameters"]
    B --> B3["Encoder Settings"]
    B --> B4["Data Paths"]
    
    C --> C1["Model Type"]
    C --> C2["Model Parameters"]
    C --> C3["Speaker Count"]
    
    D --> D1["Batch Size"]
    D --> D2["Learning Rate"]
    D --> D3["Cache Settings"]
    D --> D4["Logging Intervals"]
    
    E --> E1["Experiment Directory"]
    E --> E2["GPU ID"]
```

### Example Configuration

The configuration file includes important settings such as:

- **Data settings**: Define F0 extractor, audio parameters, and data paths
- **Model settings**: Specify the model type and parameters
- **Training settings**: Set batch size, learning rate, and other training hyperparameters
- **Environment settings**: Configure experiment directory and GPU usage

Sources: [configs/combsub.yaml:1-45]()

## Data Preparation and Loading

The data preparation and loading process converts raw audio files into the features needed for training DDSP models.

### Data Flow Pipeline

```mermaid
flowchart LR
    A["Raw Audio Files"] --> B["Feature Extraction"]
    B --> C1["F0 (Pitch)"]
    B --> C2["Volume"]
    B --> C3["Content Units"]
    
    C1 --> D["AudioDataset"]
    C2 --> D
    C3 --> D
    
    D --> E["Data Loader"]
    E --> F["Training Loop"]
    
    G["Configuration"] --> D
    G --> E
```

### AudioDataset Class

The `AudioDataset` class handles loading and processing of audio data and features:

- Loads audio data and corresponding features (F0, volume, units)
- Optional caching of all data in memory for faster training
- Support for whole audio or random segments during training
- Handling of multi-speaker training with speaker IDs
- Volume augmentation during training

Sources: [data_loaders.py:92-250]()

## Training Process Implementation

The training process is implemented in the `train` function in `solver.py`. This function orchestrates the entire training workflow.

### Training Components Interaction

```mermaid
classDiagram
    class train {
        +run(args, initial_global_step, model, optimizer, loss_func, loader_train, loader_test)
    }
    
    class Saver {
        +log_info()
        +log_value()
        +log_audio()
        +save_model()
        +global_step_increment()
    }
    
    class Model {
        +forward(units, f0, volume, spk_id)
    }
    
    class Optimizer {
        +zero_grad()
        +step()
    }
    
    class DataLoader {
        +__iter__()
        +__next__()
    }
    
    class test {
        +run(args, model, loss_func, loader_test, saver)
    }
    
    train --> Saver : creates
    train --> Model : forwards data
    train --> Optimizer : updates model
    train --> DataLoader : gets batches
    train --> test : runs validation
```

### Training Loop Steps

1. **Initialization**: Create a `Saver` instance for logging and checkpointing
2. **Epoch Iteration**: Loop through the specified number of epochs
3. **Batch Processing**:
   - Load a batch of data (audio, F0, volume, units)
   - Forward pass through the model
   - Calculate loss between generated and target audio
   - Backward pass to compute gradients
   - Update model parameters
4. **Logging**: Periodically log training progress and metrics
5. **Validation**: At specified intervals, evaluate the model on validation data
6. **Model Saving**: Save model checkpoints based on the validation schedule

Sources: [solver.py:69-147]()

## Validation and Testing

Validation is performed periodically during training to evaluate model performance on unseen data.

### Testing Process

The `test` function in `solver.py` performs the following steps:

1. Set model to evaluation mode
2. Process validation batches
3. Calculate loss on validation data
4. Compute real-time factor (RTF) for performance evaluation
5. Log audio samples for subjective evaluation
6. Return average validation loss

This validation step is critical for:
- Monitoring training progress
- Detecting overfitting
- Comparing different model configurations
- Selecting the best model checkpoint

Sources: [solver.py:9-66]()

## Model Checkpointing

Model checkpoints are saved periodically during training to preserve progress and allow for resumption of training.

### Checkpoint Contents

A model checkpoint contains:
- Model state dictionary
- Optimizer state (optional)
- Global step counter
- Other metadata

### Loading and Saving

The utility functions in `logger/utils.py` handle loading and saving model checkpoints:

- `load_model`: Restores model and optimizer states from a checkpoint
- `save_model` (via Saver): Saves model and optimizer states to a checkpoint

Sources: [logger/utils.py:97-122](), [solver.py:130]()

## Training Data Requirements

For effective DDSP model training, the data should be prepared according to specific requirements:

| Component | Requirement |
|-----------|-------------|
| Audio Files | Placed in `train_path/audio/` and `valid_path/audio/` |
| F0 Features | Extracted using specified F0 extractor, stored in `train_path/f0/` and `valid_path/f0/` |
| Volume Features | Extracted and stored in `train_path/volume/` and `valid_path/volume/` |
| Unit Features | Encoded using specified encoder, stored in `train_path/units/` and `valid_path/units/` |
| Audio Format | Mono, at the specified sampling rate (default: 44.1kHz) |
| Duration | Each file should be longer than the training segment duration (default: 2 seconds) |

Sources: [configs/combsub.yaml:6-15](), [data_loaders.py:113-119]()

## Training Hyperparameters

Key hyperparameters that affect training performance and outcomes:

| Hyperparameter | Default | Description |
|----------------|---------|-------------|
| batch_size | 24 | Number of samples processed in each training step |
| learning_rate | 0.0005 | Learning rate for the optimizer |
| cache_all_data | true | Whether to load all data into memory |
| cache_device | 'cpu' | Device to cache data on ('cpu' or 'cuda') |
| epochs | 100000 | Maximum number of training epochs |
| interval_log | 10 | Steps between logging training metrics |
| interval_val | 2000 | Steps between validation and checkpoint saving |

Adjusting these hyperparameters can significantly impact training speed, memory usage, and model performance.

Sources: [configs/combsub.yaml:33-44]()

## Practical Training Recommendations

Based on the implementation details, here are some practical recommendations for training DDSP models:

1. **Data Quality**: Ensure training data is clean and representative of the target voice
2. **Data Quantity**: More diverse training data generally leads to better generalization
3. **Memory Management**: 
   - Set `cache_all_data` to false if memory is limited
   - Use `cache_device: 'cuda'` for faster training if GPU memory allows
4. **Training Duration**: 
   - Monitor validation loss to determine when to stop training
   - Typically requires 200k-500k steps for good results depending on data size
5. **Model Selection**: 
   - The `CombSubSuperFast` model type offers a good balance between quality and speed
   - Experiment with different model types based on your requirements

Sources: [configs/combsub.yaml:19-21](), [configs/combsub.yaml:35-37]()

---

# Page: Training Diffusion Models

# Training Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/diffusion-fast.yaml](configs/diffusion-fast.yaml)
- [configs/diffusion.yaml](configs/diffusion.yaml)
- [diffusion/data_loaders.py](diffusion/data_loaders.py)
- [diffusion/solver.py](diffusion/solver.py)
- [train_diff.py](train_diff.py)

</details>



This page provides a detailed guide on how to train diffusion models within the DDSP-SVC system. Diffusion models serve as an enhancement layer that can significantly improve the quality of voice conversion outputs. For information about training the base DDSP models, see [Training DDSP Models](#3.3).

## Overview

Diffusion models in DDSP-SVC learn to reverse a gradual noising process applied to mel spectrograms to generate high-quality audio. The system supports three types of diffusion models:

- `Diffusion`: Standard diffusion model converting unit embeddings to mel spectrograms
- `DiffusionNew`: Improved model that directly converts unit embeddings to waveform
- `DiffusionFast`: Optimized for faster inference with reduced layers

```mermaid
flowchart TD
    dataConfig["Data Configuration"] --> trainingProcess
    modelConfig["Model Configuration"] --> trainingProcess
    trainingConfig["Training Configuration"] --> trainingProcess
    
    trainingProcess["Training Process"] --> modelArtifacts
    
    subgraph modelArtifacts["Model Artifacts"]
        diffusionModel["Diffusion Model Checkpoint"]
    end
    
    diffusionModel --> inference["Inference"]
    
    subgraph modelVariants["Model Variants"]
        standard["Unit2Mel (Standard)"]
        direct["Unit2Wav (Direct)"]
        fast["Unit2WavFast (Fast)"]
    end
    
    modelConfig --> modelVariants
    modelVariants --> trainingProcess
```

Sources: [configs/diffusion.yaml:1-51](), [configs/diffusion-fast.yaml:1-53](), [train_diff.py:34-71]()

## Configuration

Training is controlled by YAML configuration files. The two main configuration files are:

- `configs/diffusion.yaml`: Standard diffusion model configuration
- `configs/diffusion-fast.yaml`: Fast diffusion model configuration

Key configuration parameters include:

### Data Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `f0_extractor` | Pitch extraction method | 'rmvpe' |
| `sampling_rate` | Audio sampling rate | 44100 Hz |
| `block_size` | Hop size for audio processing | 512 |
| `duration` | Duration of training audio segments | 2 seconds |
| `encoder` | Content encoder type | 'contentvec768l12' |
| `train_path` | Training data directory | 'data/train' |
| `valid_path` | Validation data directory | 'data/val' |

### Model Configuration

| Parameter | Description | Standard | Fast |
|-----------|-------------|----------|------|
| `type` | Model type | 'Diffusion' | 'DiffusionFast' |
| `n_layers` | Number of model layers | 20 | 6 |
| `n_chans` | Number of channels | 512 | 512 |
| `n_hidden` | Hidden dimension size | 256 | N/A |
| `win_length` | Window length | N/A | 2048 |
| `use_pitch_aug` | Use pitch augmentation | true | true |
| `n_spk` | Number of speakers | 1 | 1 |

### Training Configuration

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `batch_size` | Batch size | 48 |
| `cache_all_data` | Cache data in memory | true |
| `cache_device` | Device for caching | 'cpu' |
| `epochs` | Maximum epochs | 100000 |
| `interval_log` | Logging interval | 1 |
| `interval_val` | Validation interval | 2000 |
| `lr` | Learning rate | 0.0002 |
| `decay_step` | Steps before lr decay | 100000/50000 |
| `gamma` | Learning rate decay | 0.5 |

Sources: [configs/diffusion.yaml:1-51](), [configs/diffusion-fast.yaml:1-53]()

## Data Requirements and Preparation

The diffusion model training requires preprocessed data including:

```mermaid
flowchart TD
    audioFiles["Audio Files (.wav)"] --> preprocessing["Preprocessing"]
    
    preprocessing --> featureExtraction["Feature Extraction"]
    
    featureExtraction --> f0["F0 Features (.npy)"]
    featureExtraction --> volume["Volume Features (.npy)"]
    featureExtraction --> mel["Mel Spectrograms (.npy)"]
    featureExtraction --> units["Unit Embeddings (.npy)"]
    featureExtraction --> augVol["Augmented Volume (.npy)"]
    featureExtraction --> augMel["Augmented Mel (.npy)"]
    
    f0 --> AudioDataset["AudioDataset Class"]
    volume --> AudioDataset
    mel --> AudioDataset
    units --> AudioDataset
    augVol --> AudioDataset
    augMel --> AudioDataset
    
    AudioDataset --> dataloaders["get_data_loaders()"]
    dataloaders --> trainingLoop["Training Loop"]
```

The expected data folder structure:

```
data/
  train/
    audio/        # Original audio files
    f0/           # Pitch (F0) features
    volume/       # Volume features
    mel/          # Mel spectrograms
    aug_mel/      # Augmented mel spectrograms
    units/        # Content unit embeddings
    aug_vol/      # Augmented volume features
  val/            # Same structure as train/
```

Additionally, a `pitch_aug_dict.npy` file is expected in both train and val folders, containing pitch shift augmentation parameters.

Sources: [diffusion/data_loaders.py:92-278]()

## Training Process

The training process follows these steps:

```mermaid
flowchart TD
    parseArgs["parse_args()"] --> loadConfig["Load Config"]
    loadConfig --> vocoder["Initialize Vocoder"]
    
    vocoder --> modelInit["Initialize Model"]
    modelInit --> modelType{Model Type}
    
    modelType -->|"type='Diffusion'"| unit2mel["Unit2Mel()"]
    modelType -->|"type='DiffusionNew'"| unit2wav["Unit2Wav()"]
    modelType -->|"type='DiffusionFast'"| unit2wavFast["Unit2WavFast()"]
    
    unit2mel --> optimizer["Setup AdamW Optimizer"]
    unit2wav --> optimizer
    unit2wavFast --> optimizer
    
    optimizer --> scheduler["Setup LR Scheduler"]
    scheduler --> dataLoaders["get_data_loaders()"]
    dataLoaders --> trainFunc["train() Function"]
    
    trainFunc --> forwardPass["Model Forward Pass"]
    forwardPass --> loss["Calculate Loss"]
    loss --> backward["Backpropagation"]
    backward --> optimStep["Optimizer Step"]
    optimStep --> schedStep["Scheduler Step"]
    schedStep --> logging["Log Progress"]
    logging --> validation{Validation Time?}
    
    validation -->|Yes| test["test() Function"]
    validation -->|No| nextBatch["Next Batch"]
    test --> saveModel["saver.save_model()"]
    saveModel --> nextBatch
    nextBatch --> forwardPass
```

### Key Training Functions

1. **Initialization**: The `train_diff.py` script handles argument parsing, model initialization, and training setup.

2. **Data Loading**: The `get_data_loaders()` function creates data loaders for training and validation.

3. **Training Loop**: The `train()` function in `diffusion/solver.py` manages the training process, including:
   - Forward pass through the model
   - Loss calculation
   - Backpropagation
   - Optimizer and scheduler steps
   - Logging and validation

4. **Validation**: The `test()` function evaluates the model on validation data and calculates metrics like RTF (Real-Time Factor).

Sources: [train_diff.py:9-96](), [diffusion/solver.py:11-195]()

## Detailed Model Architecture

The diffusion model architecture depends on the chosen type:

### Standard Diffusion (Unit2Mel)

```mermaid
flowchart LR
    units["Unit Embeddings"] --> unitEncoder["Unit Encoder"]
    f0["F0 Features"] --> pitchEncoder["Pitch Encoder"]
    volume["Volume Features"] --> volumeEncoder["Volume Encoder"]
    speakerId["Speaker ID"] --> speakerEncoder["Speaker Encoder"]
    
    unitEncoder --> concat["Feature Concatenation"]
    pitchEncoder --> concat
    volumeEncoder --> concat
    speakerEncoder --> concat
    
    concat --> diffusionUNet["Diffusion U-Net"]
    diffusionUNet --> noisePrediction["Noise Prediction"]
    noisePrediction --> melGen["Mel Spectrogram Generation"]
    melGen --> vocoder["NSF-HiFiGAN Vocoder"]
    vocoder --> audio["Audio Output"]
```

### Fast Diffusion (Unit2WavFast)

The fast diffusion model has fewer layers (6 vs 20) and uses a more efficient architecture optimized for inference speed.

Sources: [train_diff.py:35-69]()

## Monitoring and Evaluation

Training progress is monitored through:

1. **Loss Logging**: Loss values are logged at intervals specified by `interval_log`
2. **Validation**: Model is validated at intervals specified by `interval_val`
3. **Checkpoints**: Models are saved automatically during validation
4. **Audio Samples**: Generated audio samples are saved for quality evaluation
5. **RTF Measurement**: Real-Time Factor is calculated during validation

For diffusion models, key metrics include:
- Training loss
- Validation loss
- Real-Time Factor (RTF)
- Quality of generated audio samples

Sources: [diffusion/solver.py:87-195]()

## Running the Training

To start training a diffusion model:

```bash
python train_diff.py -c configs/diffusion.yaml
```

For faster diffusion models:

```bash
python train_diff.py -c configs/diffusion-fast.yaml
```

You can customize the configuration files to adjust parameters as needed.

## Tips and Best Practices

1. **GPU Memory Management**:
   - If you encounter memory issues, reduce `batch_size` or use `amp_dtype: fp16`/`bf16`
   - Set `cache_device: 'cpu'` if GPU memory is limited

2. **Training Speed**:
   - Enable `cache_all_data: true` for faster training if you have sufficient RAM
   - Increase `num_workers` for faster data loading if CPU is strong

3. **Model Quality**:
   - Standard diffusion models (20 layers) provide higher quality but slower inference
   - Fast diffusion models (6 layers) provide good quality with significantly faster inference

4. **Multi-speaker Models**:
   - Set `n_spk` to the number of speakers in your dataset
   - Ensure speaker IDs are correctly assigned in the dataset

5. **Learning Rate Tuning**:
   - Start with the default `lr: 0.0002`
   - Adjust `decay_step` and `gamma` based on loss curves

Sources: [configs/diffusion.yaml:24-50](), [configs/diffusion-fast.yaml:25-52]()

## Common Issues and Solutions

| Issue | Possible Solution |
|-------|------------------|
| Out of memory errors | Reduce batch size, use fp16/bf16, or set cache_device to 'cpu' |
| Slow training | Enable cache_all_data, increase num_workers, or use a faster GPU |
| Poor quality results | Train longer, use more layers, or check data preprocessing quality |
| NaN loss values | Check for extreme values in your dataset or reduce learning rate |
| Overfitting | Add more training data or implement regularization techniques |

By following this guide, you should be able to successfully train diffusion models for enhancing voice conversion quality in DDSP-SVC.

---

# Page: Inference Systems

# Inference Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_infer.py](batch_infer.py)
- [gui.py](gui.py)
- [gui_diff.py](gui_diff.py)
- [gui_locale.py](gui_locale.py)
- [main.py](main.py)
- [main_diff.py](main_diff.py)

</details>



This page documents the various inference systems available in DDSP-SVC for voice conversion. The inference systems are responsible for taking trained models and using them to convert voice characteristics in audio files. For information about model architectures, see [Model Architectures](#2), and for training these models, see [Training Pipeline](#3).

## Overview of Inference Systems

DDSP-SVC provides multiple methods for voice conversion inference, each designed for different use cases:

1. **Command-line Inference** - For processing single audio files with precise control
2. **Batch Processing** - For converting multiple audio files efficiently
3. **Real-time GUI Applications** - For interactive, low-latency voice conversion
4. **API-based Inference** - For integration with other applications

```mermaid
flowchart TD
    A["Trained Models"] --> B["Inference Systems"]
    
    B --> C1["Command-line Inference"]
    B --> C2["Batch Processing"]
    B --> C3["Real-time GUI"]
    B --> C4["API-based Inference"]
    
    C1 --> D1["main.py (DDSP)"]
    C1 --> D2["main_diff.py (Diffusion)"]
    C1 --> D3["main_reflow.py (Rectified Flow)"]
    
    C2 --> E["batch_infer.py"]
    
    C3 --> F1["gui.py (DDSP)"]
    C3 --> F2["gui_diff.py (Diffusion)"]
    
    C4 --> G["flask_api.py"]
```

Sources: [main.py](), [main_diff.py](), [batch_infer.py](), [gui.py](), [gui_diff.py]()

## Common Inference Process

Despite the different interfaces, all inference systems share a common core process:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["F0 (Pitch) Extraction"]
    B --> C2["Volume Extraction"]
    B --> C3["Unit Encoding"]
    
    C1 --> D["Model Inference"]
    C2 --> D
    C3 --> D
    
    D --> E1["Direct Output"]
    D --> E2["Enhancement (optional)"]
    
    E1 --> F["Output Audio"]
    E2 --> F
    
    G["Speaker ID/Mix"] --> D
    H["Key Change"] --> C1
```

Sources: [main.py:166-170](), [gui.py:90-147](), [gui_diff.py:90-154]()

## Command-line Inference

Command-line tools provide flexible, non-interactive voice conversion for single audio files.

### DDSP Model Inference

The `main.py` script handles voice conversion using DDSP models:

```
python main.py -m <model_path> -i <input_audio> -o <output_audio> [options]
```

Key parameters:
- `-m, --model_path`: Path to the DDSP model file
- `-i, --input`: Input audio file path
- `-o, --output`: Output audio file path
- `-id, --spk_id`: Speaker ID (default: 1)
- `-k, --key`: Pitch adjustment in semitones
- `-e, --enhance`: Whether to use vocoder-based enhancement (true/false)
- `-pe, --pitch_extractor`: Pitch extraction method (parselmouth, dio, harvest, crepe, fcpe, rmvpe)

Sources: [main.py:17-120]()

### Diffusion Model Inference

The `main_diff.py` script handles voice conversion using diffusion models:

```
python main_diff.py -diff <diff_ckpt> -i <input_audio> -o <output_audio> [options]
```

Additional parameters:
- `-diff, --diff_ckpt`: Path to the diffusion model checkpoint
- `-ddsp, --ddsp_ckpt`: Optional DDSP model for shallow diffusion
- `-speedup`: Diffusion acceleration factor
- `-method`: Sampling method (ddim, pndm, dpm-solver, unipc)
- `-kstep`: Shallow diffusion steps

Sources: [main_diff.py:29-164]()

## Batch Processing

The `batch_infer.py` script processes multiple audio files in a directory:

```
python batch_infer.py -diff <diff_ckpt> -i <input_dir> -o <output_dir> [options]
```

Key features:
- Processes all audio files in a directory
- Supports file extension filtering
- Preserves directory structure
- Same conversion options as command-line tools

```mermaid
flowchart TD
    A["Input Directory"] --> B["File Discovery"]
    B --> C["Filter by Extension"]
    C --> D["Process Each File"]
    D --> E["Feature Extraction"]
    E --> F["Model Inference"]
    F --> G["Save to Output Directory"]
```

Sources: [batch_infer.py:20-68](), [batch_infer.py:231-424]()

## Real-time Inference with GUI

The GUI applications provide real-time voice conversion with immediate feedback:

### DDSP GUI (`gui.py`)

Provides real-time conversion using DDSP models with configurable parameters:
- Speaker ID and mixing capabilities
- Audio device selection
- Pitch adjustment
- Response threshold
- Various performance settings

### Diffusion GUI (`gui_diff.py`)

Extends the DDSP GUI with diffusion model capabilities:
- Diffusion acceleration settings
- Sampling method selection
- Shallow diffusion options

```mermaid
flowchart TD
    A["Audio Input Stream"] --> B["Audio Buffer"]
    B --> C["Feature Extraction"]
    C --> D1["F0 Extraction"]
    C --> D2["Volume Extraction"]
    C --> D3["Unit Encoding"]
    
    D1 --> E["Model Inference"]
    D2 --> E
    D3 --> E
    
    E --> F["Audio Concatenation"]
    F --> G["SOLA Processing"]
    G --> H["Crossfading"]
    H --> I["Audio Output Stream"]
    
    J["GUI Controls"] --> K["Parameter Updates"]
    K --> C
    K --> E
```

Sources: [gui.py:34-185](), [gui.py:393-460](), [gui_diff.py:37-147](), [gui_diff.py:437-507]()

### Real-time Processing Techniques

The real-time GUIs employ several advanced techniques for smooth audio processing:

1. **Buffering**: Maintains a buffer of audio longer than the processing block to provide context
   ```python
   self.input_wav = np.zeros(self.input_frame, dtype='float32')
   self.input_wav[:] = np.roll(self.input_wav, -self.block_frame)
   self.input_wav[-self.block_frame:] = librosa.to_mono(indata.T)
   ```

2. **SOLA (Synchronous Overlap-Add)**: Aligns audio segments for natural concatenation
   ```python
   conv_input = temp_wav[None, None, : self.crossfade_frame + self.sola_search_frame]
   cor_nom = F.conv1d(conv_input, self.sola_buffer[None, None, :])
   cor_den = torch.sqrt(F.conv1d(conv_input ** 2, torch.ones(1, 1, self.crossfade_frame, device=self.device)) + 1e-8)
   sola_shift = torch.argmax(cor_nom[0, 0] / cor_den[0, 0])
   ```

3. **Crossfading**: Smooths transitions between audio blocks
   ```python
   temp_wav[: self.crossfade_frame] *= self.fade_in_window
   temp_wav[: self.crossfade_frame] += self.sola_buffer * self.fade_out_window
   ```

4. **Phase Vocoder**: Optional enhancement for better quality at block boundaries
   ```python
   if self.config.use_phase_vocoder:
       temp_wav[: self.crossfade_frame] = phase_vocoder(
           self.sola_buffer,
           temp_wav[: self.crossfade_frame],
           self.fade_out_window,
           self.fade_in_window)
   ```

Sources: [gui.py:15-32](), [gui.py:393-460](), [gui_diff.py:17-34](), [gui_diff.py:437-507]()

## Key Components in Inference Systems

### SvcDDSP Class

Both GUI applications use an inference class that handles model loading and inference:
- `SvcDDSP` in gui.py for DDSP models
- `SvcDDSP` in gui_diff.py for diffusion models

These classes manage:
- Model loading and updates
- Feature extraction (F0, volume, units)
- Audio conversion
- Enhancement (if enabled)

Sources: [gui.py:35-147](), [gui_diff.py:37-154]()

### GUI Class

The GUI class manages:
- Interface components and events
- Audio device configuration
- Audio stream handling
- Configuration saving/loading

Sources: [gui.py:185-492](), [gui_diff.py:194-538]()

### Feature Extractors

Three key feature extractors are used across all inference systems:

1. **F0_Extractor**: Extracts pitch information, with multiple algorithms:
   - parselmouth, dio, harvest, crepe, rmvpe, fcpe

2. **Volume_Extractor**: Extracts volume envelope to maintain dynamics

3. **Units_Encoder**: Extracts content features using:
   - ContentVec, HubertSoft, or other encoders

Sources: [main.py:187-194](), [gui.py:100-123](), [gui_diff.py:112-135]()

## Performance Considerations

### Audio Segmentation

For long audio files, the command-line tools segment the audio to manage memory usage:

```python
segments = split(audio, sample_rate, hop_size)
print('Cut the input audio into ' + str(len(segments)) + ' slices')
with torch.no_grad():
    for segment in tqdm(segments):
        # Process each segment...
```

Sources: [main.py:346-348](), [main_diff.py:346-348]()

### Caching

Pitch extraction results are cached to improve performance:

```python
cache_file_path = os.path.join(cache_dir_path, f"{cmd.pitch_extractor}_{hop_size}_{cmd.f0_min}_{cmd.f0_max}_{md5_hash}.npy")
is_cache_available = os.path.exists(cache_file_path)
if is_cache_available:
    # f0 cache load
    print('Loading pitch curves for input audio from cache directory...')
    f0 = np.load(cache_file_path, allow_pickle=False)
```

Sources: [main.py:177-184](), [main_diff.py:221-228](), [batch_infer.py:245-253]()

### Diffusion Acceleration

Diffusion models provide acceleration options:
- Sampling methods: DDIM, PNDM, DPM-Solver, and UniPC
- Speedup factor control
- Shallow diffusion to reduce steps

Sources: [main_diff.py:290-323](), [batch_infer.py:305-341]()

## Configuration and Customization

All inference systems provide extensive customization options:

| Parameter Category | Description | Example Parameters |
|-------------------|-------------|-------------------|
| Model Selection | Choose which model to use | model_path, ddsp_ckpt, diff_ckpt |
| Audio Processing | Control audio processing parameters | samplerate, block_time, crossfade_time |
| Voice Characteristics | Adjust voice properties | spk_id, key, formant_shift_key |
| Algorithm Selection | Choose algorithms for different tasks | pitch_extractor, method |
| Enhancement | Control audio enhancement | enhance, enhancer_adaptive_key |
| Performance | Tune performance settings | speedup, k_step |

The GUI applications provide a comprehensive interface for these parameters, while command-line tools use arguments for the same functionality.

Sources: [main.py:17-120](), [main_diff.py:29-164](), [batch_infer.py:84-228](), [gui.py:150-183](), [gui_diff.py:156-183]()

## Conclusion

DDSP-SVC offers a comprehensive suite of inference systems for different use cases, from batch processing to real-time conversion. The systems share common functionality while providing specialized features for specific needs. For more details on specific inference methods, see the following pages:

- [Command-line Inference](#4.1)
- [Real-time Inference with GUI](#4.2)
- [API-based Inference](#4.3)

---

# Page: Command-line Inference

# Command-line Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [batch_infer.py](batch_infer.py)
- [main.py](main.py)
- [main_diff.py](main_diff.py)

</details>



This page documents the command-line inference tools provided by DDSP-SVC for non-real-time voice conversion. These tools allow you to convert audio files using trained DDSP, Diffusion, and Rectified Flow models. For real-time voice conversion using a graphical interface, see [Real-time Inference with GUI](#4.2).

## Overview of Command-Line Tools

DDSP-SVC provides multiple command-line tools for different inference needs:

| Tool | Purpose | Model Type | File |
|------|---------|------------|------|
| `main.py` | Basic voice conversion using DDSP | Pure DDSP | [main.py]() |
| `main_diff.py` | Enhanced quality with diffusion models | Diffusion/Shallow diffusion | [main_diff.py]() |
| `main_reflow.py` | Experimental rectified flow inference | Rectified Flow | Referenced in [README.md]() |
| `batch_infer.py` | Process multiple audio files | Supports all model types | [batch_infer.py]() |

## Inference Process Overview

The diagram below illustrates the general voice conversion workflow used by all command-line tools:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["F0 Extraction"]
    B --> C2["Volume Extraction"] 
    B --> C3["Units Encoding"]
    
    C1 --> |"f0"| D["Model Inference"]
    C2 --> |"volume"| D
    C3 --> |"units"| D
    
    D --> E["Audio Generation"]
    
    F["Model Parameters"] --> D
    G["Speaker ID/Mix"] --> D
    H["Key Change"] --> C1
    
    E --> I["Output Audio"]
```

Sources: [main.py](), [main_diff.py]()

## Pure DDSP Inference (`main.py`)

The basic inference tool uses a pure DDSP model for voice conversion, with optional vocoder-based enhancement.

### Command Syntax

```
python main.py -i <input.wav> -m <model_file.pt> -o <output.wav> -k <keychange> -id <speaker_id> -e <enhance>
```

### Parameters

```mermaid
classDiagram
    class MainArguments {
        -m --model_path: "Path to model file (required)"
        -i --input: "Input audio file (required)"
        -o --output: "Output audio file (required)"
        -id --spk_id: "Speaker ID (default: 1)"
        -mix --spk_mix_dict: "Mix speaker dictionary (default: None)"
        -k --key: "Key change in semitones (default: 0)"
        -e --enhance: "Use enhancer (default: true)"
        -pe --pitch_extractor: "Pitch extractor type (default: rmvpe)"
        -fmin --f0_min: "Min F0 in Hz (default: 50)"
        -fmax --f0_max: "Max F0 in Hz (default: 1100)"
        -th --threhold: "Response threshold in dB (default: -60)"
        -eak --enhancer_adaptive_key: "Adapt enhancer (default: 0)"
    }
```

Sources: [main.py:17-120]()

### Examples

Basic voice conversion:
```bash
python main.py -i input.wav -m trained_model.pt -o output.wav -k 0 -id 1
```

Voice conversion with pitch shift:
```bash
python main.py -i input.wav -m trained_model.pt -o output.wav -k 4 -id 1
```

Raw DDSP output without enhancement:
```bash
python main.py -i input.wav -m trained_model.pt -o output.wav -k 0 -id 1 -e false
```

Mix-speaker voice conversion (blending characteristics):
```bash
python main.py -i input.wav -m trained_model.pt -o output.wav -mix "{1:0.5, 2:0.5}" -eak 0
```

Sources: [README.md:306-334]()

## Diffusion-based Inference (`main_diff.py`)

For higher-quality voice conversion, DDSP-SVC provides diffusion-based inference. The system supports both pure diffusion models and shallow diffusion (combining DDSP and diffusion).

### Command Syntax

```
python main_diff.py -i <input.wav> -diff <diff_ckpt.pt> -ddsp <ddsp_ckpt.pt> -o <output.wav> -k <keychange> -id <speaker_id> -diffid <diffusion_speaker_id> -speedup <speedup> -method <method> -kstep <kstep>
```

### Parameters

```mermaid
classDiagram
    class DiffInferenceArguments {
        -diff --diff_ckpt: "Path to diffusion model (required)"
        -ddsp --ddsp_ckpt: "Path to DDSP model (optional)"
        -i --input: "Input audio file (required)"
        -o --output: "Output audio file (required)"
        -id --spk_id: "DDSP Speaker ID (default: 1)"
        -diffid --diff_spk_id: "Diffusion Speaker ID (default: auto)"
        -mix --spk_mix_dict: "Mix speaker dictionary (default: None)"
        -k --key: "Key change in semitones (default: 0)"
        -f --formant_shift_key: "Formant shift in semitones (default: 0)"
        -pe --pitch_extractor: "Pitch extractor type (default: rmvpe)"
        -speedup --speedup: "Acceleration speed (default: auto)"
        -method --method: "Sampling method (default: auto)"
        -kstep --k_step: "Shallow diffusion steps (default: None)"
    }
```

Sources: [main_diff.py:29-164]()

### Examples

For version 3.0 (separate DDSP and diffusion models):
```bash
python main_diff.py -i input.wav -ddsp ddsp_model.pt -diff diff_model.pt -o output.wav -k 0 -id 1 -diffid 1 -speedup 20 -method ddim -kstep 200
```

For versions 4.0/5.0 (with built-in DDSP):
```bash
python main_diff.py -i input.wav -diff diff_model.pt -o output.wav -k 0 -id 1 -speedup 20 -method dpm-solver -kstep 100
```

Sources: [README.md:137-148](), [README.md:86-91](), [README.md:48-53]()

### Sampling Methods and Performance

The diffusion model supports several sampling methods:

| Method | Description | Use Case |
|--------|-------------|----------|
| `ddim` | Fast but may have lower quality | When speed is a priority |
| `pndm` | Better quality but slower than DDIM | Balanced approach |
| `dpm-solver` | Good balance of speed and quality | Recommended default |
| `unipc` | High quality but slower | When quality is critical |

The `speedup` parameter controls how many steps to skip during sampling. Higher values (10-30) are faster but may reduce quality. The `kstep` parameter (shallow diffusion steps) typically works well between 100-300.

## Rectified Flow Inference (`main_reflow.py`)

For version 6.0 experimental models, DDSP-SVC provides rectified flow-based inference.

### Command Syntax

```
python main_reflow.py -i <input.wav> -m <model_ckpt.pt> -o <output.wav> -k <keychange> -id <speaker_id> -step <infer_step> -method <method> -ts <t_start>
```

### Parameters

```mermaid
classDiagram
    class ReflowArguments {
        -i --input: "Input audio file"
        -m --model_ckpt: "Path to model"
        -o --output: "Output audio file"
        -k --key: "Key change in semitones"
        -id --speaker_id: "Speaker ID"
        -step --infer_step: "Sampling steps for ODE"
        -method --method: "ODE method (euler or rk4)"
        -ts --t_start: "Start time point of ODE"
    }
```

### Example

```bash
python main_reflow.py -i input.wav -m reflow_model.pt -o output.wav -k 0 -id 1 -step 100 -method euler -ts 0.7
```

Source: [README.md:21-24]()

## Batch Inference (`batch_infer.py`)

For processing multiple audio files at once, DDSP-SVC provides the `batch_infer.py` script.

### Command Syntax

```
python batch_infer.py -diff <diff_ckpt.pt> -ddsp <ddsp_ckpt.pt> -i <input_directory> -o <output_directory> -k <keychange> -id <speaker_id> -speedup <speedup> -method <method> -kstep <kstep>
```

### Parameters

Batch inference supports most of the same parameters as `main_diff.py`, with the key difference being that `-i` and `-o` specify directories instead of individual files.

```mermaid
classDiagram
    class BatchArguments {
        -diff --diff_ckpt: "Path to diffusion model (required)"
        -ddsp --ddsp_ckpt: "Path to DDSP model (optional)"
        -i --input: "Input audio directory (required)"
        -o --output: "Output audio directory (required)"
        -id --spk_id: "Speaker ID (default: 1)"
        -diffid --diff_spk_id: "Diffusion Speaker ID (default: auto)"
        -mix --spk_mix_dict: "Mix speaker dictionary"
        -k --key: "Key change in semitones (default: 0)"
        -f --formant_shift_key: "Formant shift (default: 0)"
        -pe --pitch_extractor: "Pitch extractor type (default: rmvpe)"
        -e --extensions: "Audio file extensions to process"
    }
```

Sources: [batch_infer.py:84-227]()

### Example

```bash
python batch_infer.py -diff diff_model.pt -i input_folder -o output_folder -k 0 -id 1 -speedup 20 -method dpm-solver -kstep 100
```

## Detailed Inference Pipeline

The diagram below illustrates the internal processing pipeline used by the command-line tools:

```mermaid
flowchart TD
    A["Load Input Audio"] --> B["Extract F0 (Pitch)"]
    B --> B1["Apply Key Change"]
    
    A --> C["Extract Volume"]
    C --> C1["Apply Threshold Mask"]
    
    A --> D["Encode Units"]
    
    B1 --> E["Model Inference"]
    C1 --> E
    D --> E
    
    F["Load Model"] --> E
    G["Speaker ID/Mix"] --> E
    
    E --> H{"Model Type"}
    H --> |"DDSP"| I["Generate Audio with DDSP"]
    H --> |"Diffusion"| J["Generate Audio with Diffusion"]
    H --> |"Rectified Flow"| K["Generate Audio with Rectified Flow"]
    
    I --> L{"Enhance?"}
    L --> |"Yes"| M["Apply Vocoder Enhancement"]
    L --> |"No"| N["Raw Output"]
    
    J --> O["Final Audio"]
    K --> O
    M --> O
    N --> O
    
    O --> P["Save Output File"]
```

Sources: [main.py:152-281](), [main_diff.py:196-389](), [batch_infer.py:231-364]()

### Feature Extraction Process

All inference methods begin by extracting key features from the input audio:

1. **F0 (Pitch) Extraction**: 
   - Uses the specified extraction method (parselmouth, dio, harvest, crepe, fcpe, rmvpe)
   - Applies key change based on user input
   - Caches results based on audio file MD5 hash to speed up repeated processing

2. **Volume Extraction**:
   - Extracts volume envelope from input audio
   - Applies threshold to create a mask for silent parts

3. **Units Encoding**:
   - Uses ContentVec or HuBERT encoder to extract content information
   - Preserves linguistic content while removing speaker characteristics

Sources: [main.py:184-228](), [main_diff.py:230-275]()

## Audio Processing Techniques

The command-line tools employ several advanced techniques for processing audio:

### Audio Slicing and Crossfading

For long audio files, the inference tools automatically:
1. Slice the input audio into manageable segments
2. Process each segment independently 
3. Crossfade the processed segments to avoid discontinuities

This is handled by the `split` and `cross_fade` functions:

Sources: [main.py:123-149](), [main_diff.py:167-193]()

### Caching Mechanism

To improve performance when processing the same file multiple times:
- F0 extraction results are cached using the audio file's MD5 hash
- The cache is stored in the `cache` directory
- This significantly speeds up processing when running inference with different parameters

Sources: [main.py:170-199](), [main_diff.py:214-243]()

## Performance Considerations

### Pitch Extractor Selection

| Pitch Extractor | Quality | Speed | Best For |
|-----------------|---------|-------|----------|
| `rmvpe` | Highest | Slower | Default choice, high accuracy |
| `fcpe` | High | Fast | Good balance of quality/speed |
| `crepe` | High | Slow | Singing voice |
| `parselmouth` | Medium | Fastest | Quick testing |
| `dio`/`harvest` | Medium | Fast | Speech with clear pitch |

### Diffusion Parameters

- **Speedup**: Values between 10-30 provide good balance of speed and quality
- **Shallow diffusion steps (`kstep`)**: 100-300 steps typically work well
- **Sampling method**: `dpm-solver` offers good balance, `unipc` for highest quality

Sources: [main.py](), [main_diff.py](), [batch_infer.py]()

---

# Page: Real-time Inference with GUI

# Real-time Inference with GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui.py](gui.py)
- [gui_diff.py](gui_diff.py)
- [gui_locale.py](gui_locale.py)

</details>



This page documents the real-time voice conversion capabilities of DDSP-SVC using graphical user interfaces. The system provides two GUI applications for real-time voice conversion: a standard version for DDSP models and an enhanced version that supports diffusion models. For batch processing or API-based inference, see [Command-line Inference](#4.1) and [API-based Inference](#4.3).

## Overview

DDSP-SVC offers real-time voice conversion through intuitive graphical interfaces that allow users to:
1. Select input/output audio devices
2. Configure voice conversion parameters
3. Process audio in real-time with minimal latency
4. Adjust settings on-the-fly

The system includes two GUI applications:
- `gui.py` - For standard DDSP-based conversion
- `gui_diff.py` - For DDSP with diffusion model enhancement

```mermaid
flowchart TD
    A["Audio Input\n(Microphone)"] --> B["Real-time\nGUI Application"]
    B --> C["Audio Output\n(Speakers)"]
    
    subgraph "GUI Application"
        D["Audio Stream\nHandler"] --> E["Feature\nExtraction"]
        E --> F["Model Inference"]
        F --> G["Audio\nPostprocessing"]
        H["User Interface\nControls"] --> I["Parameter\nManagement"]
        I --> E
        I --> F
    end
```

Sources: [gui.py:373-382](), [gui_diff.py:416-426]()

## GUI Architecture

The real-time inference system is built around three main components:

```mermaid
classDiagram
    class "GUI" {
        +Config config
        +SvcDDSP svc_model
        +launcher()
        +event_handler()
        +audio_callback()
        +start_vc()
        +stop_stream()
    }
    
    class "SvcDDSP" {
        +update_model()
        +infer()
    }
    
    class "Config" {
        +samplerate: int
        +block_time: float
        +f_pitch_change: float
        +spk_id: int
        +save()
        +load()
    }
    
    GUI --> SvcDDSP: uses
    GUI --> Config: uses
```

Sources: [gui.py:35-147](), [gui.py:150-182](), [gui.py:185-492](), [gui_diff.py:37-154](), [gui_diff.py:156-192](), [gui_diff.py:194-538]()

### Core Components

1. **GUI Class**: Main application class that:
   - Creates and manages the user interface
   - Handles audio devices
   - Manages the audio streaming process
   - Processes user input

2. **SvcDDSP Class**: Model interface that:
   - Loads and manages the conversion models
   - Performs inference on audio blocks
   - Handles feature extraction (pitch, volume, and units)

3. **Config Class**: Configuration manager that:
   - Stores user preferences and settings
   - Handles saving/loading configurations
   - Provides defaults for all parameters

### Key Differences Between GUI Versions

| Feature | gui.py | gui_diff.py |
|---------|--------|------------|
| Model Support | DDSP only | DDSP + Diffusion |
| Enhancement | NSF-HiFiGAN vocoder | Diffusion model |
| UI Sections | Basic + Performance | Basic + Performance + Diffusion |
| Configuration | Standard parameters | Additional diffusion parameters |

Sources: [gui.py:211-265](), [gui_diff.py:211-286]()

## Real-time Audio Processing Pipeline

The real-time audio processing pipeline is built around a block-based approach with overlapping frames and crossfade to ensure smooth transitions.

```mermaid
flowchart TD
    A["Audio Input\nStream"] --> B["Buffer\nManagement"]
    B --> C["Feature\nExtraction"]
    C --> D["Model\nInference"]
    D --> E["SOLA\nAlignment"]
    E --> F["Crossfade\nBlending"]
    F --> G["Audio Output\nStream"]
    
    H1["F0 Extraction"] --> C
    H2["Volume Extraction"] --> C
    H3["Units Encoding"] --> C
    
    I["Previous\nOutput Buffer"] --> E
    I --> F
    F --> I
```

Sources: [gui.py:393-460](), [gui_diff.py:437-507]()

### Key Processing Steps

1. **Buffer Management**: Audio is captured in fixed-size blocks and stored in a rolling buffer that includes additional context for feature extraction.

2. **Feature Extraction**:
   - F0 (pitch) extraction using selected algorithm (e.g., RMVPE, FCPE, Harvest)
   - Volume extraction to identify active speech segments
   - Units encoding using content encoder (e.g., ContentVec, HuBERT)

3. **Model Inference**: The input features are passed to the DDSP model (and optionally diffusion model) to generate converted audio.

4. **SOLA Alignment**: Synchronous Overlap-Add algorithm aligns new audio blocks with previous output to maintain phase coherence.

5. **Crossfade Blending**: Gradual fade-in/fade-out between consecutive blocks to eliminate discontinuities.

### Phase Vocoder Enhancement

For improved quality at block transitions, an optional phase vocoder can be enabled, which performs spectral analysis and resynthesis to preserve phase continuity between blocks.

```python
if self.config.use_phase_vocoder:
    temp_wav[: self.crossfade_frame] = phase_vocoder(
        self.sola_buffer,
        temp_wav[: self.crossfade_frame],
        self.fade_out_window,
        self.fade_in_window)
else:
    temp_wav[: self.crossfade_frame] *= self.fade_in_window
    temp_wav[: self.crossfade_frame] += self.sola_buffer * self.fade_out_window
```

Sources: [gui.py:443-452](), [gui_diff.py:490-501]()

## Configuration Options

The GUI provides extensive configuration options for controlling the voice conversion process.

### Basic Settings

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Speaker ID | The target speaker identity | 1 |
| Response Threshold | Volume threshold (dB) for processing | -45 |
| Pitch Adjustment | Semitones to shift the pitch | 0 |
| Sample Rate | Audio sampling rate (Hz) | 44100 |
| Speaker Mixing | Enable voice mixing between multiple speakers | Disabled |

Sources: [gui.py:234-245](), [gui_diff.py:234-255]()

### Performance Settings

| Parameter | Description | Default Value | Notes |
|-----------|-------------|---------------|-------|
| Segmentation Size | Audio block size (seconds) | 0.3 (gui.py) / 0.5 (gui_diff.py) | Smaller blocks reduce latency but increase CPU usage |
| Cross Fade Duration | Crossfade time between blocks (seconds) | 0.04 | Helps smooth transitions |
| Extra Inference Time | Additional context for better quality (seconds) | 2.0 | Increases quality at the cost of latency |
| F0 Prediction Mode | Algorithm for pitch extraction | FCPE | Options include RMVPE, FCPE, Harvest, Crepe, etc. |
| Phase Vocoder | Enhanced block blending | Disabled | Improves quality but increases CPU usage |

Sources: [gui.py:246-261](), [gui_diff.py:256-271]()

### Diffusion Settings (gui_diff.py only)

| Parameter | Description | Default Value | Notes |
|-----------|-------------|---------------|-------|
| Diffusion Steps | Number of diffusion steps (k_step) | 100 | More steps yield higher quality but increase latency |
| Diffusion Acceleration | Optimization factor (diff_acc) | 10 | Higher values reduce quality but improve speed |
| Diffusion Method | Sampling algorithm | ddim | Options include ddim, pndm, dpm-solver, unipc |
| Diffusion Silence | Skip diffusion for silent parts | Disabled | Can improve performance |

Sources: [gui_diff.py:273-282]()

## Using the GUI

### Starting the Application

Run either `gui.py` or `gui_diff.py` to launch the interface:

```python
# For DDSP-only conversion
python gui.py

# For DDSP with diffusion enhancement
python gui_diff.py
```

### Interface Layout

The GUI is divided into several sections:

1. **Model Selection**: Choose model files and manage configurations
2. **Audio Devices**: Select input/output devices
3. **Basic Settings**: Configure speaker ID, threshold, pitch, etc.
4. **Performance Settings**: Adjust block size, crossfade, etc.
5. **Diffusion Settings** (gui_diff.py only): Configure diffusion parameters
6. **Control Buttons**: Start/stop conversion and view timing information

```mermaid
flowchart TD
    subgraph "GUI Interface Layout"
        A["Model Selection\nSection"] --> F["Control\nButtons"]
        B["Audio Devices\nSection"] --> F
        C["Basic Settings\nSection"] --> F
        D["Performance Settings\nSection"] --> F
        E["Diffusion Settings\nSection"] --> F
    end
    
    F --> G["Start Voice\nConversion"]
    G --> H["Real-time\nProcessing"]
    I["Stop Voice\nConversion"] --> H
```

Sources: [gui.py:210-272](), [gui_diff.py:210-296]()

### Configuration Management

The interface allows saving and loading configuration profiles:

1. Enter your preferred settings
2. Click "Save Config File" to store them
3. Use "Load Config File" to restore settings later

This is particularly useful for switching between different voice conversion scenarios or speakers.

Sources: [gui.py:167-182](), [gui_diff.py:177-192]()

### Real-time Conversion

1. Select the appropriate model file
2. Choose input and output audio devices
3. Adjust settings as needed
4. Click "Start Conversion" to begin processing
5. Speak into the microphone to convert your voice
6. Monitor inference time to gauge performance
7. Click "Stop Conversion" when finished

The interface displays real-time feedback on the processing time per audio block, helping you optimize settings.

Sources: [gui.py:362-382](), [gui_diff.py:405-426]()

## Performance Considerations

### Optimization Factors

Several factors affect real-time performance:

1. **Hardware**:
   - GPU availability significantly impacts performance
   - CPU speed affects feature extraction and audio processing

2. **Block Size**:
   - Smaller blocks reduce latency but increase processing overhead
   - Larger blocks improve efficiency but increase perceived delay

3. **Model Complexity**:
   - DDSP-only conversion is faster than diffusion-enhanced conversion
   - Diffusion steps can be reduced for better speed at the cost of quality

4. **Feature Extraction**:
   - Different F0 extractors have varying speed/accuracy tradeoffs
   - FCPE and RMVPE provide good balance of speed and accuracy

### Recommended Settings for Different Hardware

| Hardware | Block Size | Crossfade | Extra Time | Diffusion Steps (if applicable) |
|----------|------------|-----------|------------|--------------------------------|
| High-end GPU | 0.3s | 0.04s | 2.0s | 100-200 |
| Mid-range GPU | 0.5s | 0.04s | 1.5s | 50-100 |
| CPU-only | 0.7s | 0.03s | 1.0s | 20-50 or disable diffusion |

Sources: [gui.py:336-344](), [gui_diff.py:376-384](), [gui_diff.py:317-327]()

### Troubleshooting

If you experience issues with real-time performance:

1. **Audio Dropouts**:
   - Increase block size
   - Reduce crossfade time
   - Use a faster F0 extractor (e.g., FCPE instead of RMVPE)
   - Disable phase vocoder

2. **High Latency**:
   - Reduce extra inference time
   - Use smaller diffusion steps
   - Increase diffusion acceleration
   - Enable "Diffusion Silence" option

3. **Poor Quality**:
   - Ensure proper microphone gain and positioning
   - Adjust response threshold
   - Increase extra inference time
   - Use more diffusion steps

Sources: [gui.py:393-460](), [gui_diff.py:437-507]()

## Internationalization

Both GUI applications support multiple languages through the internationalization system. The interface automatically detects the system language and displays text accordingly, with support for:

- English
- Chinese
- Japanese

The language files are stored in `gui_locale.py` for the standard GUI and `gui_diff_locale.py` for the diffusion GUI.

Sources: [gui_locale.py:6-101]()

## Conclusion

The real-time GUI applications in DDSP-SVC provide an accessible way to perform voice conversion with minimal latency. By understanding the configuration options and performance considerations, users can optimize the system for their specific hardware and quality requirements.

For batch processing of pre-recorded audio files, see [Command-line Inference](#4.1). For integration with other applications through an API, see [API-based Inference](#4.3).

---

# Page: API-based Inference

# API-based Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flask_api.py](flask_api.py)

</details>



## Purpose and Scope

This document describes the API-based inference system for DDSP-SVC, which allows for voice conversion through HTTP requests. The Flask-based API server enables integration with web applications, services, and other software that can make HTTP requests. For information about command-line inference, see [Command-line Inference](#4.1), and for real-time GUI-based inference, see [Real-time Inference with GUI](#4.2).

## API Architecture Overview

The DDSP-SVC API is implemented as a Flask web server that exposes endpoints for voice conversion. The system loads trained models and provides a REST API interface for submitting audio files and receiving converted results.

```mermaid
flowchart TD
    A["Client Application"] -->|"HTTP POST Request"| B["Flask API Server"]
    B -->|"Response (Converted Audio)"| A
    
    B -->|"Process Request"| C["SvcDDSP Class"]
    
    C -->|"Load"| D["DDSP Model"]
    C -->|"Load"| E["Units Encoder"]
    C -->|"Load (optional)"| F["Vocoder Enhancer"]
    
    G["Audio Input"] -->|"Uploaded in Request"| B
    H["Parameters"] -->|"Included in Request"| B
    
    C -->|"Extract"| I["F0 (Pitch)"]
    C -->|"Extract"| J["Volume"]
    C -->|"Extract"| K["Units"]
    
    I -->|"Input to"| D
    J -->|"Input to"| D
    K -->|"Input to"| D
    
    D -->|"Generate"| L["Output Audio"]
    L -->|"Optional Enhancement"| F
    L -->|"Return"| B
```

**API Server Components**

Sources: [flask_api.py:16-18](), [flask_api.py:151-178]()

## API Endpoint Details

The API server provides the following endpoint:

### `/voiceChangeModel` (POST)

This endpoint accepts audio files and parameters for voice conversion and returns the converted audio.

**Request Parameters:**
- `sample`: Audio file (required)
- `fSafePrefixPadLength`: Safe prefix padding length in seconds (default: 0)
- `fPitchChange`: Pitch change in semitones (default: 0)
- `sSpeakId`: Speaker ID (default: 0)
- `sampleRate`: Target sample rate for output audio (default: system sample rate)

**Response:**
- Converted audio file in WAV format

Sources: [flask_api.py:23-48]()

## Implementation Architecture

The core of the API-based inference system is the `SvcDDSP` class, which encapsulates the voice conversion functionality. The Flask server routes API requests to this class for processing.

```mermaid
classDiagram
    class Flask_API {
        +app: Flask
        +svc_model: SvcDDSP
        +voice_change_model()
    }
    
    class SvcDDSP {
        -model_path: str
        -vocoder_based_enhancer: bool
        -enhancer_adaptive_key: int
        -input_pitch_extractor: str
        -f0_min: float
        -f0_max: float
        -threhold: float
        -device: str
        -spk_id: int
        -spk_mix_dict: dict
        -enable_spk_id_cover: bool
        -model: DDSPModel
        -args: Namespace
        -units_encoder: Units_Encoder
        -enhancer: Enhancer
        +__init__(model_path, vocoder_based_enhancer, enhancer_adaptive_key, input_pitch_extractor, f0_min, f0_max, threhold, spk_id, spk_mix_dict, enable_spk_id_cover)
        +infer(input_wav, pitch_adjust, speaker_id, safe_prefix_pad_length): tuple
    }
    
    Flask_API --> SvcDDSP : uses
```

Sources: [flask_api.py:51-148]()

## Inference Process Flow

The API-based inference process follows these steps:

```mermaid
sequenceDiagram
    participant Client
    participant Flask as "Flask Server"
    participant SvcDDSP as "SvcDDSP Class"
    participant Units as "Units Encoder"
    participant F0 as "F0 Extractor"
    participant Vol as "Volume Extractor"
    participant DDSP as "DDSP Model"
    participant Enhancer as "Vocoder Enhancer"
    
    Client->>Flask: POST /voiceChangeModel with audio and parameters
    Flask->>SvcDDSP: infer(input_wav, pitch_adjust, speaker_id, safe_prefix_pad_length)
    SvcDDSP->>SvcDDSP: Load audio
    SvcDDSP->>F0: extract(audio)
    F0-->>SvcDDSP: f0 values
    SvcDDSP->>SvcDDSP: Apply pitch adjustment
    SvcDDSP->>Vol: extract(audio)
    Vol-->>SvcDDSP: volume values
    SvcDDSP->>Units: encode(audio)
    Units-->>SvcDDSP: units encoding
    SvcDDSP->>DDSP: forward(units, f0, volume, spk_id, spk_mix_dict)
    DDSP-->>SvcDDSP: raw output audio
    alt Enhancer Enabled
        SvcDDSP->>Enhancer: enhance(output, sample_rate, f0)
        Enhancer-->>SvcDDSP: enhanced audio
    end
    SvcDDSP-->>Flask: output audio, sample_rate
    Flask->>Flask: Resample to target sample rate
    Flask-->>Client: Converted audio file
```

Sources: [flask_api.py:86-148]()

## Configuration Options

The API server can be configured with the following parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `checkpoint_path` | Path to the model checkpoint | "exp/multi_speaker/model_300000.pt" |
| `use_vocoder_based_enhancer` | Whether to use a vocoder-based enhancer | True |
| `enhancer_adaptive_key` | Adaptive key setting for enhancer (0 for normal range) | 0 |
| `select_pitch_extractor` | F0 extraction method (parselmouth, dio, harvest, crepe) | "crepe" |
| `limit_f0_min` | Minimum F0 limit in Hz | 50 |
| `limit_f0_max` | Maximum F0 limit in Hz | 1100 |
| `threhold` | Volume response threshold in dB | -60 |
| `spk_id` | Default speaker ID | 1 |
| `enable_spk_id_cover` | Whether to prioritize default speaker ID over request parameter | True |
| `spk_mix_dict` | Dictionary for speaker mixing (overrides spk_id if not None) | None |

Sources: [flask_api.py:152-173]()

## Setting Up and Running the API Server

To run the API server:

1. Ensure you have all dependencies installed
2. Configure the model path and other parameters at the bottom of `flask_api.py`
3. Run the script:
   ```bash
   python flask_api.py
   ```

The server will start on port 6844 by default, accessible at `http://0.0.0.0:6844`.

Sources: [flask_api.py:177-178]()

## Making Requests to the API

The API is designed to receive HTTP POST requests with audio data and conversion parameters. Here's an example of how to make a request to the API:

```python
import requests

# API endpoint
url = 'http://localhost:6844/voiceChangeModel'

# Audio file to convert
audio_file = open('input.wav', 'rb')

# Parameters
data = {
    'fPitchChange': '0',            # Pitch shift in semitones
    'sSpeakId': '1',                # Speaker ID
    'fSafePrefixPadLength': '0.1',  # Safe prefix padding length in seconds
    'sampleRate': '44100'           # Target sample rate
}

# File to upload
files = {
    'sample': ('input.wav', audio_file, 'audio/wav')
}

# Make the request
response = requests.post(url, data=data, files=files)

# Save the result
with open('output.wav', 'wb') as f:
    f.write(response.content)
```

Sources: [flask_api.py:23-48]()

## Internal Processing Details

The `SvcDDSP` class handles the core voice conversion process. Here's a detailed breakdown of what happens during inference:

```mermaid
flowchart TD
    subgraph "SvcDDSP.infer()"
        A["Load input audio"] --> B["Apply safe prefix padding"]
        B --> C["Extract F0 (pitch)"]
        C --> D["Apply pitch adjustment"]
        D --> E["Extract volume"]
        E --> F["Create volume mask"]
        B --> G["Extract units encoding"]
        G --> H["Determine speaker ID"]
        
        D --> I["Model Inference"]
        F --> I
        G --> I
        H --> I
        
        I --> J["Apply volume mask"]
        
        J --> K{"Enhancer enabled?"}
        K -->|"Yes"| L["Apply vocoder enhancement"]
        K -->|"No"| M["Use raw output"]
        
        L --> N["Return output audio"]
        M --> N
    end
```

Sources: [flask_api.py:86-148]()

## Integration with External Applications

The DDSP-SVC API is designed to integrate with external applications, particularly VST plugins like VST_NetProcess. When used with a VST plugin, the API can provide real-time voice conversion capabilities to digital audio workstations (DAWs) and other audio software.

```mermaid
flowchart LR
    subgraph "External Application"
        A["Digital Audio Workstation"]
        B["VST Plugin (VST_NetProcess)"]
    end
    
    subgraph "DDSP-SVC API Server"
        C["Flask API"]
        D["SvcDDSP Class"]
        E["DDSP Model"]
    end
    
    A -->|"Audio signal"| B
    B -->|"HTTP POST Request"| C
    C -->|"Process Request"| D
    D -->|"Model Inference"| E
    E -->|"Generated Audio"| D
    D -->|"Processed Result"| C
    C -->|"HTTP Response"| B
    B -->|"Converted Audio"| A
```

Sources: [flask_api.py:152-154]()

## Performance Considerations

The API-based inference system has several factors that affect its performance:

1. **Hardware**: The system can use GPU acceleration if available, falling back to CPU otherwise.
   
2. **Model Size**: Larger models provide better quality but require more computational resources.
   
3. **Enhancer**: The vocoder-based enhancer improves audio quality but increases computational load.
   
4. **Batch Processing**: The current implementation handles one request at a time (threaded=False).

For optimal performance in production environments, consider:
- Using GPU acceleration
- Adjusting the model size according to available resources
- Disabling the enhancer if low latency is a priority
- Fine-tuning the server configuration based on expected load

Sources: [flask_api.py:61-84](), [flask_api.py:177-178]()

## Advanced Usage: Speaker Mixing

The API supports speaker mixing, which allows blending the voice characteristics of multiple speakers. This is controlled through the `spk_mix_dict` parameter, which takes a dictionary mapping speaker IDs to their mixing weights.

For example, to mix speaker 1 and speaker 2 in equal proportions:

```python
spk_mix_dict = {1: 0.5, 2: 0.5}
```

This functionality can be used to create unique voice characteristics that are not available from any individual speaker in the training data.

Sources: [flask_api.py:172-173]()

## Troubleshooting

If you encounter issues with the API server:

1. **Check the logs**: The server outputs information about requests and any errors.
   
2. **Verify model paths**: Ensure the model checkpoint path is correct.
   
3. **Check audio format**: The API expects valid audio files.
   
4. **Hardware resources**: Ensure sufficient RAM and GPU memory if applicable.
   
5. **Network issues**: Check that the port (6844 by default) is accessible and not blocked by firewalls.

Sources: [flask_api.py:20](), [flask_api.py:87]()

---

# Page: Feature Extraction and Enhancement

# Feature Extraction and Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddsp/vocoder.py](ddsp/vocoder.py)
- [enhancer.py](enhancer.py)
- [nsf_hifigan/models.py](nsf_hifigan/models.py)
- [nsf_hifigan/nvSTFT.py](nsf_hifigan/nvSTFT.py)

</details>



This page documents the feature extraction and audio enhancement components in the DDSP-SVC voice conversion system. These components are critical for converting source audio into high-quality target voice.

Feature extraction transforms raw audio into representations needed for model training and inference, while enhancement improves the output audio quality. For information about model architectures, see [Model Architectures](#2), and for inference systems, see [Inference Systems](#4).

## Overview of Feature Extraction and Enhancement

The DDSP-SVC system employs multiple feature extractors to capture essential characteristics of speech, and an enhancer to improve synthesized audio quality.

```mermaid
flowchart LR
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["F0 Extraction"]
    B --> C2["Volume Extraction"] 
    B --> C3["Unit Encoding"]
    
    C1 --> |"f0"| D["DDSP Model"]
    C2 --> |"volume"| D
    C3 --> |"encoded units"| D
    
    D --> |"raw audio"| E["NSF-HiFiGAN Enhancer"]
    E --> F["Enhanced Audio Output"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [ddsp/vocoder.py:22-467](), [enhancer.py:8-115]()

## Feature Extraction

Feature extraction involves three key components:

1. **F0 (Pitch) Extraction**: Extracts the fundamental frequency contour
2. **Volume Extraction**: Computes the volume envelope
3. **Unit Encoding**: Encodes audio into semantic/content units

### F0 Extraction

The `F0_Extractor` class supports multiple pitch extraction algorithms, each with different characteristics and trade-offs.

```mermaid
classDiagram
    class "F0_Extractor" {
        +String f0_extractor
        +int sample_rate
        +int hop_size
        +float f0_min
        +float f0_max
        +extract(audio, uv_interp, device, silence_front)
    }
    
    "F0_Extractor" --> "parselmouth"
    "F0_Extractor" --> "dio"
    "F0_Extractor" --> "harvest"
    "F0_Extractor" --> "crepe"
    "F0_Extractor" --> "rmvpe"
    "F0_Extractor" --> "fcpe"
    
    class "parselmouth" {
        "Praat-based pitch tracking"
    }
    class "dio" {
        "Fast F0 estimation algorithm"
    }
    class "harvest" {
        "Accurate F0 estimation"
    }
    class "crepe" {
        "Neural pitch estimator"
    }
    class "rmvpe" {
        "Robust mixed voice pitch estimator"
    }
    class "fcpe" {
        "Fast and accurate CNN-based pitch estimator"
    }
```

Sources: [ddsp/vocoder.py:22-144]()

The F0 extraction methods vary in accuracy, speed, and robustness:

| Extractor | Description | Strengths | Weaknesses |
|-----------|-------------|-----------|------------|
| parselmouth | Praat-based algorithm | Accurate for clean speech | Sensitive to noise |
| dio | Fast F0 estimation | Computationally efficient | May miss certain pitch details |
| harvest | Accurate F0 estimation | Better accuracy than dio | Slower than dio |
| crepe | Neural pitch estimator | Robust, handles noisy inputs | GPU-intensive, slower |
| rmvpe | Robust mixed voice pitch estimator | Excellent for mixed voice sources | Requires model loading |
| fcpe | Fast CNN-based pitch estimator | Fast and accurate | Requires model loading |

The extraction process typically follows these steps:
1. Calculate number of frames based on audio length and hop size
2. Apply the selected algorithm to extract pitch values
3. Optional interpolation for unvoiced segments

### Volume Extraction

The `Volume_Extractor` class calculates the volume envelope of the audio signal:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Square Signal"]
    B --> C["Sliding Window Mean"]
    C --> D["Square Root"]
    D --> E["Volume Envelope"]
```

Sources: [ddsp/vocoder.py:147-157]()

The volume extraction algorithm:
1. Squares the audio signal to get energy
2. Applies a sliding window to calculate mean energy per frame
3. Takes the square root to convert back to amplitude scale

### Unit Encoding

The `Units_Encoder` class extracts semantic content from speech using various pre-trained encoders:

```mermaid
classDiagram
    class "Units_Encoder" {
        +String encoder
        +String encoder_ckpt
        +int encoder_sample_rate
        +int encoder_hop_size
        +encode(audio, sample_rate, hop_size)
    }
    
    "Units_Encoder" --> "Audio2HubertSoft"
    "Units_Encoder" --> "Audio2ContentVec"
    "Units_Encoder" --> "Audio2HubertBase"
    "Units_Encoder" --> "CNHubertSoftFish"
    "Units_Encoder" --> "Audio2ContentVec768"
    "Units_Encoder" --> "Audio2HubertBase768"
    
    class "Audio2HubertSoft" {
        +forward(audio)
    }
    class "Audio2ContentVec" {
        +__call__(audio)
    }
    class "Audio2HubertBase" {
        +__call__(audio)
    }
    class "CNHubertSoftFish" {
        +forward(audio)
    }
    class "Audio2ContentVec768" {
        +__call__(audio)
    }
    class "Audio2HubertBase768" {
        +__call__(audio)
    }
```

Sources: [ddsp/vocoder.py:159-464]()

The unit encoding process:
1. Resamples audio to the encoder's expected sample rate (typically 16kHz)
2. Passes the audio through the selected encoder model
3. Extracts features from a specific layer of the model
4. Aligns the extracted features to match the frame rate of other features

Available encoders include:
- **HubertSoft**: Soft labels from Hubert model
- **ContentVec**: Content vector encoder focused on semantic content
- **HubertBase/Large**: Different sizes of HuBERT model with various output dimensions
- **CNHubertSoftFish**: Chinese Hubert model with top-k gating mechanism

## Audio Enhancement

The audio enhancement component improves the quality of synthesized speech using neural vocoder technology.

### NSF-HiFiGAN Enhancer

The `Enhancer` class uses NSF-HiFiGAN to enhance DDSP-generated audio:

```mermaid
flowchart LR
    A["DDSP Output"] --> B["Resample to Enhancer Rate"]
    B --> C["Extract Mel Spectrogram"]
    F0["F0 Trajectory"] --> D["Align F0 to Mel Frames"]
    C --> E["NSF-HiFiGAN Generator"]
    D --> E
    E --> F["Enhanced Audio"]
    
    subgraph "NsfHifiGAN"
    C
    D
    E
    end
```

Sources: [enhancer.py:8-115](), [nsf_hifigan/models.py:15-264]()

The enhancement process involves:
1. Resampling DDSP output to the enhancer's sample rate
2. Extracting mel-spectrogram from DDSP audio
3. Aligning F0 to match the mel-spectrogram frame rate
4. Passing both through the NSF-HiFiGAN generator
5. Generating enhanced audio that preserves pitch and timing while improving quality

The NSF-HiFiGAN generator combines:
- Neural source excitation using harmonic sine generation
- Convolutional upsampling networks
- ResBlock-based refinement

```mermaid
classDiagram
    class "Enhancer" {
        +String enhancer_type
        +String enhancer_ckpt
        +enhance(audio, sample_rate, f0, hop_size, adaptive_key, silence_front)
    }
    
    class "NsfHifiGAN" {
        +forward(audio, f0)
        +sample_rate()
        +hop_size()
    }
    
    class "Generator" {
        +SourceModuleHnNSF m_source
        +forward(mel, f0)
    }
    
    "Enhancer" --> "NsfHifiGAN"
    "NsfHifiGAN" --> "Generator"
    "Generator" --> "SourceModuleHnNSF"
    "Generator" --> "ResBlock1"
    "Generator" --> "ResBlock2"
```

Sources: [enhancer.py:8-115](), [nsf_hifigan/models.py:15-274](), [nsf_hifigan/nvSTFT.py:59-124]()

The NSF-HiFiGAN combines neural source-filter synthesis with the HiFiGAN vocoder architecture:

| Component | Purpose |
|-----------|---------|
| SourceModuleHnNSF | Generates harmonic sine waves based on F0 |
| ConvTranspose Upsamples | Gradually increase resolution of audio |
| ResBlocks | Refine audio quality through residual connections |
| STFT | Converts audio to mel-spectrogram for processing |

## Integration with Voice Conversion Pipeline

Feature extraction and enhancement are integrated into the DDSP-SVC pipeline as follows:

```mermaid
flowchart TB
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C1["F0_Extractor"]
    B --> C2["Volume_Extractor"]
    B --> C3["Units_Encoder"]
    
    C1 --> |"f0_frames"| D["DDSP Model"]
    C2 --> |"volume_frames"| D
    C3 --> |"units_frames"| D
    E["Speaker ID"] --> D
    
    D --> |"audio signal"| F["Direct Output"]
    D --> |"audio signal"| G["Enhancer"]
    
    G --> H["Enhanced Output"]
    
    subgraph "Training Process"
    I["Audio Dataset"] --> J["Extract Features"]
    J --> K["Train DDSP Model"]
    end
```

Sources: [ddsp/vocoder.py:22-467](), [enhancer.py:8-115]()

During inference, the feature extraction and enhancement pipeline:
1. Extracts F0, volume, and units from source audio
2. Passes these features to the DDSP model with target speaker ID
3. Generates raw audio using the DDSP synthesizer
4. Optionally enhances the output using NSF-HiFiGAN
5. Produces the final high-quality voice conversion result

## Key Parameters and Configuration

The feature extraction and enhancement components have several important parameters:

### F0 Extraction Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| f0_extractor | Algorithm for pitch extraction | "parselmouth", "dio", "harvest", "crepe", "rmvpe", "fcpe" |
| f0_min | Minimum F0 frequency in Hz | 65-80 Hz |
| f0_max | Maximum F0 frequency in Hz | 800-1000 Hz |
| hop_size | Frame spacing in samples | 512 |

### Unit Encoder Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| encoder | Type of encoder | "hubertsoft", "contentvec", "hubertbase", etc. |
| encoder_ckpt | Path to encoder model checkpoint | "hubert_soft.pt", "vec768_l12.pt" |
| encoder_sample_rate | Sample rate for encoder input | 16000 Hz |
| encoder_hop_size | Hop size used by encoder | 320 |

### Enhancer Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| enhancer_type | Type of enhancer | "nsf-hifigan" |
| enhancer_ckpt | Path to enhancer model checkpoint | "nsf_hifigan_20221211.pt" |
| adaptive_key | Pitch adjustment for better enhancement | 0-12 or "auto" |

These parameters can be adjusted to optimize the voice conversion quality for different speakers and recording conditions.

---

# Page: F0 and Volume Extraction

# F0 and Volume Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddsp/vocoder.py](ddsp/vocoder.py)
- [preprocess.py](preprocess.py)

</details>



This page documents the F0 (fundamental frequency) and volume extraction components of DDSP-SVC. These features are critical inputs for the voice conversion process, as they capture the pitch and dynamics of vocal performances. For information about unit encoding (which extracts timbral features), see [Unit Encoding](#5.2).

## Overview

F0 and volume extraction are preprocessing steps that extract essential vocal characteristics from audio. These features, along with unit encodings, serve as inputs to the DDSP models during both training and inference.

```mermaid
flowchart TD
    A["Audio Signal"] --> B["Feature Extraction"]
    B --> C["F0 Extraction"]
    B --> D["Volume Extraction"]
    B --> E["Unit Encoding"]
    
    C --> F["DDSP Model"]
    D --> F
    E --> F
    
    F --> G["Synthesized Audio"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333,stroke-width:2px
    style D fill:#f5f5f5,stroke:#333,stroke-width:2px
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Sources: [ddsp/vocoder.py:22-144](), [ddsp/vocoder.py:147-157](), [preprocess.py:35-137]()

## F0 Extraction

F0 extraction identifies the fundamental frequency (pitch) of a vocal signal across time frames. DDSP-SVC supports multiple F0 extraction algorithms, each with different characteristics and tradeoffs.

### F0 Extractor Implementation

The `F0_Extractor` class provides a unified interface for different F0 extraction methods, handling initialization of appropriate models and parameters.

```mermaid
classDiagram
    class F0_Extractor {
        +f0_extractor: string
        +sample_rate: int
        +hop_size: int
        +f0_min: float
        +f0_max: float
        +__init__(f0_extractor, sample_rate, hop_size, f0_min, f0_max)
        +extract(audio, uv_interp, device, silence_front): numpy.ndarray
    }
    
    F0_Extractor -- "parselmouth"
    F0_Extractor -- "dio"
    F0_Extractor -- "harvest"
    F0_Extractor -- "crepe"
    F0_Extractor -- "rmvpe"
    F0_Extractor -- "fcpe"
```

Sources: [ddsp/vocoder.py:22-144]()

### Supported F0 Extraction Methods

DDSP-SVC provides multiple F0 extraction algorithms that offer different balances of accuracy, speed, and robustness:

| Method | Type | Library | Characteristics |
|--------|------|---------|-----------------|
| parselmouth | Signal processing | Parselmouth | Fast, based on Praat's autocorrelation method |
| dio | Signal processing | pyworld | Fast, good for clean signals |
| harvest | Signal processing | pyworld | More robust than dio but slower |
| crepe | Deep learning | torchcrepe | High accuracy, especially for noisy signals |
| rmvpe | Deep learning | rmvpe | Advanced model for robust F0 extraction |
| fcpe | Deep learning | torchfcpe | Fast version of crepe-like deep learning approach |

The extraction process follows these general steps:

1. Compute F0 values for each frame using the selected algorithm
2. Apply silence detection to avoid processing silent regions
3. Handle unvoiced segments (zero F0) - either leaving them as is or interpolating

For deep learning-based extractors (crepe, rmvpe, fcpe), pretrained models are loaded during initialization.

Sources: [ddsp/vocoder.py:54-136]()

### Algorithm Details

Each F0 extraction algorithm works in a specific way:

1. **Parselmouth**: Uses autocorrelation analysis from the Praat software (via the Parselmouth library)
   ```python
   # Key parameters
   time_step = hop_size / sample_rate
   voicing_threshold = 0.6
   pitch_floor = f0_min
   pitch_ceiling = f0_max
   ```

2. **DIO/Harvest**: WORLD vocoder's F0 estimators
   ```python
   # DIO followed by StoneMask refinement
   _f0, t = pw.dio(audio, sample_rate, f0_floor=f0_min, f0_ceil=f0_max)
   f0 = pw.stonemask(audio, _f0, t, sample_rate)
   ```

3. **CREPE**: Convolutional REpresentation for Pitch Estimation (neural network)
   ```python
   # Audio is resampled to 16kHz before processing
   f0, pd = torchcrepe.predict(wav16k_torch, 16000, 80, f0_min, f0_max, pad=True)
   # Post-processing with median pooling and thresholding
   ```

4. **RMVPE/FCPE**: More recent neural network approaches
   ```python
   # Custom loading of pretrained models
   f0 = self.rmvpe.infer_from_audio(audio, sample_rate, device=device)
   # or
   f0 = self.fcpe(_audio, sr=sample_rate, decoder_mode="local_argmax")
   ```

Sources: [ddsp/vocoder.py:54-136]()

## Volume Extraction

Volume extraction calculates the amplitude envelope of the audio signal, which represents how loud the signal is at each moment. This information is crucial for controlling the dynamics of the synthesized output.

### Volume Extractor Implementation

The `Volume_Extractor` class provides a simple RMS-based method for extracting volume information frame by frame.

```mermaid
classDiagram
    class Volume_Extractor {
        +hop_size: int
        +__init__(hop_size)
        +extract(audio): numpy.ndarray
    }
```

Sources: [ddsp/vocoder.py:147-157]()

### Volume Calculation

The volume extraction process follows these steps:

1. Square the audio samples to get the power
2. Pad the array to handle edge cases properly
3. Calculate the mean power for each frame
4. Take the square root to convert from power to amplitude

```python
# Process for each frame
volume = np.array([np.mean(audio2[int(n * self.hop_size) : int((n + 1) * self.hop_size)]) for n in range(n_frames)])
volume = np.sqrt(volume)
```

This produces a volume envelope that follows the dynamics of the original audio.

Sources: [ddsp/vocoder.py:151-157]()

## Integration in Preprocessing Pipeline

F0 and volume extraction are key components of the preprocessing workflow that prepares training data for DDSP-SVC models.

```mermaid
flowchart TD
    A["Audio Files"] --> B["preprocess.py"]
    B --> C["F0_Extractor"]
    B --> D["Volume_Extractor"]
    B --> E["Units_Encoder"]
    
    C --> F["F0 (.npy files)"]
    D --> G["Volume (.npy files)"]
    E --> H["Units (.npy files)"]
    
    F --> I["Training Data"]
    G --> I
    H --> I
    
    I --> J["DDSP Model Training"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333,stroke-width:2px
    style D fill:#f5f5f5,stroke:#333,stroke-width:2px
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
```

The preprocessing workflow:

1. Audio files are loaded and converted to mono if necessary
2. Volume is extracted using the `Volume_Extractor`
3. F0 is extracted using the configured `F0_Extractor`
4. Units are encoded using the `Units_Encoder`
5. All features are saved as NumPy files in their respective directories
6. Files with F0 extraction failures are moved to a "skip" directory

During preprocessing, unvoiced F0 segments (where pitch couldn't be reliably detected) are typically interpolated to create a continuous pitch contour:

```python
uv = f0 == 0
if len(f0[~uv]) > 0:
    # interpolate the unvoiced f0
    f0[uv] = np.interp(np.where(uv)[0], np.where(~uv)[0], f0[~uv])
```

Sources: [preprocess.py:35-137](), [preprocess.py:158-197]()

## Practical Considerations

### F0 Extractor Selection

When choosing an F0 extraction method, consider:

1. **Accuracy requirements**: Deep learning methods (crepe, rmvpe, fcpe) are generally more accurate, especially for noisy recordings
2. **Processing speed**: Signal processing methods (parselmouth, dio, harvest) are faster but may be less accurate in challenging conditions
3. **Hardware availability**: Deep learning methods benefit from GPU acceleration

### Parameters for F0 Extraction

Critical parameters for F0 extraction include:

- **f0_min**: Minimum F0 to detect (typically 65Hz for male vocals)
- **f0_max**: Maximum F0 to detect (typically 800Hz for high female vocals)
- **sample_rate**: Audio sampling rate
- **hop_size**: Frame size for analysis

Example configuration:

```python
f0_extractor = F0_Extractor(
    "rmvpe",                # extraction method
    sample_rate=44100,      # audio sample rate
    hop_size=512,           # analysis frame size
    f0_min=65,              # minimum pitch
    f0_max=800              # maximum pitch
)
```

Sources: [ddsp/vocoder.py:23-44](), [preprocess.py:159-164]()

---

# Page: Unit Encoding

# Unit Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddsp/vocoder.py](ddsp/vocoder.py)
- [preprocess.py](preprocess.py)

</details>



## Purpose and Scope

This document explains the unit encoding process in DDSP-SVC, which transforms raw audio into content-based embeddings (units) while separating speaker-specific characteristics. These units serve as essential inputs for the voice conversion models. For information about other types of feature extraction such as F0 (pitch) and volume, see [F0 and Volume Extraction](#5.1).

## Overview of Unit Encoding

Unit encoding converts audio waveforms into abstract representations that capture linguistic and phonetic content while separating speaker identity characteristics. In DDSP-SVC, these units are critical inputs for the synthesis models, allowing them to preserve content while changing vocal characteristics.

```mermaid
flowchart LR
    A["Audio Waveform"] --> B["Units Encoder"]
    B --> C["Encoded Units"]
    
    B --> |"ContentVec / HuBERT"| B1["Deep Neural Network"]
    B1 --> |"Extract Features"| B2["Feature Extraction"]
    B2 --> |"Layer Selection"| B3["Layer Output Selection"]
    B3 --> C
    
    C --> D["DDSP Model Input"]
    E["F0 (Pitch)"] --> D
    F["Volume"] --> D
```

Sources: [ddsp/vocoder.py:160-226]()

## Unit Encoder Architecture

The `Units_Encoder` class serves as a wrapper that manages various pre-trained models for content encoding. It handles audio resampling, model selection, and alignment of extracted features to the desired frame rate.

```mermaid
classDiagram
    class "Units_Encoder" {
        +encoder_type: str
        +device: str
        +encoder_sample_rate: int
        +encoder_hop_size: int
        +model: EncoderModel
        +resample_kernel: dict
        +__init__(encoder, encoder_ckpt, encoder_sample_rate, encoder_hop_size, device, cnhubertsoft_gate)
        +encode(audio, sample_rate, hop_size): Tensor
    }
    
    "Units_Encoder" --> "Audio2HubertSoft"
    "Units_Encoder" --> "Audio2HubertBase"
    "Units_Encoder" --> "Audio2ContentVec"
    "Units_Encoder" --> "CNHubertSoftFish"
    "Units_Encoder" --> "Audio2ContentVec768"
    "Units_Encoder" --> "Audio2HubertBase768"
    
    class "EncoderModel" {
        +__call__(audio): Tensor
    }
    
    "Audio2HubertSoft" --|> "EncoderModel"
    "Audio2HubertBase" --|> "EncoderModel" 
    "Audio2ContentVec" --|> "EncoderModel"
    "CNHubertSoftFish" --|> "EncoderModel"
    "Audio2ContentVec768" --|> "EncoderModel"
    "Audio2HubertBase768" --|> "EncoderModel"
```

Sources: [ddsp/vocoder.py:160-226](), [ddsp/vocoder.py:228-464]()

## Supported Encoder Models

DDSP-SVC supports multiple pre-trained encoder models, each with different capabilities and output dimensions:

| Encoder Type | Class | Description | Output Dimension | Implementation |
|--------------|-------|-------------|------------------|----------------|
| `hubertsoft` | `Audio2HubertSoft` | HuBERT model with softmax output | 256 | [ddsp/vocoder.py:228-243]() |
| `contentvec` | `Audio2ContentVec` | ContentVec model (layer 9) | 256 | [ddsp/vocoder.py:246-271]() |
| `contentvec768` | `Audio2ContentVec768` | ContentVec with 768-dim features | 768 | [ddsp/vocoder.py:274-299]() |
| `contentvec768l12` | `Audio2ContentVec768L12` | ContentVec with layer 12 output | 768 | [ddsp/vocoder.py:302-327]() |
| `hubertbase` | `Audio2HubertBase` | Base HuBERT model | 256 | [ddsp/vocoder.py:367-389]() |
| `hubertbase768` | `Audio2HubertBase768` | HuBERT Base with 768-dim features | 768 | [ddsp/vocoder.py:392-414]() |
| `hubertbase768l12` | `Audio2HubertBase768L12` | HuBERT Base with layer 12 output | 768 | [ddsp/vocoder.py:417-439]() |
| `hubertlarge1024l24` | `Audio2HubertLarge1024L24` | HuBERT Large with layer 24 output | 1024 | [ddsp/vocoder.py:442-464]() |
| `cnhubertsoftfish` | `CNHubertSoftFish` | Chinese HuBERT with top-k gating | 256 | [ddsp/vocoder.py:330-364]() |

Sources: [ddsp/vocoder.py:228-464]()

## Encoding Process

The unit encoding process involves several steps, from preprocessing the audio to extracting the final units:

```mermaid
flowchart TD
    A["Input Audio"] --> B["Audio Resampling"]
    B --> |"Match Encoder Sample Rate"| C["Encoder Forward Pass"]
    C --> D["Extract Features"]
    D --> E["Layer Selection"]
    E --> F["Frame Alignment"]
    F --> G["Encoded Units"]
    
    subgraph "Feature Extraction Details"
        D1["Extract Hidden States"] --> D2["Project Features"]
        D2 --> D3["Apply Model-Specific Processing"]
    end
    
    D --> D1
```

The key steps in the encoding process are:

1. **Audio Resampling**: Convert the audio to the sample rate required by the encoder (typically 16kHz)
2. **Feature Extraction**: Pass the audio through the encoder model to extract deep features
3. **Frame Alignment**: Align the extracted features to match the target frame rate determined by the hop size

Sources: [ddsp/vocoder.py:202-226]()

### Implementation Details

The encoding is performed by the `encode()` method, which handles:

1. **Resampling**: Uses a cached resampling kernel to convert between sample rates efficiently
2. **Padding**: Ensures audio is at least 400 samples long to avoid errors in short clips
3. **Model Inference**: Passes audio through the selected encoder model
4. **Alignment**: Uses interpolation to match the encoder's frame rate to the system's desired frame rate

```python
def encode(self, audio, sample_rate, hop_size):
    # Resample if needed
    if sample_rate != self.encoder_sample_rate:
        audio_res = self.resample_kernel[str(sample_rate)](audio)
    else:
        audio_res = audio
    
    # Encode with model
    units = self.model(audio_res)
    
    # Align units to target frame rate
    ratio = (hop_size / sample_rate) / (self.encoder_hop_size / self.encoder_sample_rate)
    index = torch.round(ratio * torch.arange(n_frames))
    units_aligned = torch.gather(units, 1, index.unsqueeze(-1).repeat([1, 1, units.size(-1)]))
    
    return units_aligned
```

Sources: [ddsp/vocoder.py:202-226]()

## Integration in the Training Pipeline

In the preprocessing stage, unit encoding is used to prepare training data alongside F0 and volume extraction:

```mermaid
flowchart LR
    A["Audio Dataset"] --> B["Preprocessing"]
    B --> C1["F0 Extraction"]
    B --> C2["Volume Extraction"]
    B --> C3["Unit Encoding"]
    
    C1 --> D1["F0 Features"]
    C2 --> D2["Volume Features"]
    C3 --> D3["Unit Features"]
    
    D1 --> E["Training Data"]
    D2 --> E
    D3 --> E
    
    E --> F["Training Loop"]
```

During preprocessing, each audio file is:
1. Loaded and converted to mono if needed
2. Processed to extract units, F0, and volume
3. Saved as numpy arrays for later use in training

Sources: [preprocess.py:35-136]()

## Model-Specific Details

### ContentVec

ContentVec encoders extract semantic content features from audio using a pre-trained model. The standard implementation uses layer 9 outputs, projected to 256 dimensions:

```python
def __call__(self, audio):
    feats = audio.view(1, -1)
    padding_mask = torch.BoolTensor(feats.shape).fill_(False)
    inputs = {
        "source": feats,
        "padding_mask": padding_mask,
        "output_layer": 9,  # layer 9
    }
    with torch.no_grad():
        logits = self.hubert.extract_features(**inputs)
        feats = self.hubert.final_proj(logits[0])
    return feats
```

Sources: [ddsp/vocoder.py:246-271]()

### HuBERT Models

HuBERT encoders are similar to ContentVec but may use different architectures and pre-trained weights. The base implementation uses layer 9 outputs:

```python
def __call__(self, audio):
    with torch.no_grad():
        padding_mask = torch.BoolTensor(audio.shape).fill_(False)
        inputs = {
            "source": audio,
            "padding_mask": padding_mask,
            "output_layer": 9,  # layer 9
        }
        logits = self.hubert.extract_features(**inputs)
        units = self.hubert.final_proj(logits[0])
        return units
```

Sources: [ddsp/vocoder.py:367-389]()

### Chinese HuBERT Soft Fish

The `CNHubertSoftFish` encoder is specialized for Chinese speech, with an added top-k gating mechanism to increase robustness:

```python
def _forward(self, input_values):
    features = self.model(input_values)
    features = self.proj(features.last_hidden_state)

    # Top-k gating
    topk, indices = torch.topk(features, self.gate_size, dim=2)
    features = torch.zeros_like(features).scatter(2, indices, topk)
    features = features / features.sum(2, keepdim=True)

    return features
```

Sources: [ddsp/vocoder.py:330-364]()

## Practical Considerations

When choosing an encoder for your project, consider:

1. **Dimension Size**: Encoders with larger dimensions (768 or 1024) capture more information but require more memory
2. **Layer Selection**: Later layers (12 or 24) capture more semantic content but may lose some phonetic details
3. **Language Support**: Some encoders like `CNHubertSoftFish` are optimized for specific languages
4. **Performance**: Larger models require more computational resources but may provide better quality

The default encoder used in DDSP-SVC is `contentvec`, but this can be configured in the project's configuration file.

## Usage in the Full Voice Conversion Pipeline

In the complete voice conversion process, unit encoding is part of a larger pipeline:

```mermaid
flowchart TD
    A["Source Audio"] --> B["Feature Extraction"]
    B --> C1["F0 Extraction"]
    B --> C2["Volume Extraction"]
    B --> C3["Unit Encoding"]
    
    C1 --> |"f0"| D["DDSP Model"]
    C2 --> |"volume"| D
    C3 --> |"units"| D
    
    D --> E["Synthesized Audio"]
    F["Target Speaker ID"] --> D
```

During inference, the unit encoding step separates content from speaker characteristics, allowing the DDSP model to reconstruct the audio with the target speaker's voice while preserving the original content.

Sources: [preprocess.py:35-136](), [ddsp/vocoder.py:160-226]()

---

# Page: Audio Enhancement

# Audio Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [enhancer.py](enhancer.py)
- [nsf_hifigan/models.py](nsf_hifigan/models.py)
- [nsf_hifigan/nvSTFT.py](nsf_hifigan/nvSTFT.py)

</details>



This page documents the audio enhancement subsystems within DDSP-SVC that improve the quality of synthesized vocals after initial voice conversion. DDSP models alone produce outputs that may sound synthetic or lack certain audio characteristics; enhancement techniques address these limitations to produce more natural-sounding results.

For information about feature extraction prior to synthesis, see [F0 and Volume Extraction](#5.1) and [Unit Encoding](#5.2).

## Overview of Enhancement Methods

DDSP-SVC supports multiple enhancement methods to improve the quality of synthesized audio:

1. **NSF-HiFiGAN Vocoder Enhancement**: A neural vocoder-based approach that refines the DDSP output (documented on this page)
2. **Shallow Diffusion Model**: A diffusion-based approach for higher quality enhancement (see versions 3.0-5.0 in README)
3. **Rectified Flow Model**: An experimental model (version 6.0) for enhancement

This document focuses primarily on the NSF-HiFiGAN vocoder enhancement method, which is the baseline enhancement technique and more lightweight than the diffusion-based alternatives.

Sources: [README.md:161-169](), [README.md:308-314]()

## Enhancement Architecture

The enhancement system consists of two main components:

```mermaid
flowchart LR
    A["DDSP Output Audio"] --> B["Enhancer"]
    F["F0 (Pitch)"] --> B
    B --> C["Enhanced Audio"]
    
    subgraph "Enhancer Components"
        B --> D["Mel-Spectrogram Extraction"]
        D --> E["NSF-HiFiGAN Generator"]
        F --> E
    end
```

The `Enhancer` class serves as a wrapper that handles input preprocessing, model invocation, and output processing. It currently supports the NSF-HiFiGAN enhancer type.

Sources: [enhancer.py:8-22]()

## NSF-HiFiGAN Enhancer

The NSF-HiFiGAN (Neural Source-Filter HiFi Generative Adversarial Network) enhancer combines signal processing with neural network techniques to produce high-fidelity audio.

```mermaid
flowchart TD
    A["Audio Input"] --> B["STFT + Mel Extraction"]
    B --> C["Conv Pre-processing"]
    F["F0 (Pitch)"] --> G["Source Module"]
    G --> H["Harmonic Source"]
    
    C --> D["Upsampling Blocks"]
    H --> D
    D --> E["Residual Blocks"]
    E --> I["Conv Post-processing"]
    I --> J["Enhanced Audio"]
    
    subgraph "NSF-HiFiGAN Generator"
        C
        D
        E
        G
        H
        I
    end
```

1. **Source Module**: Generates harmonic components based on F0 (pitch) information
2. **Convolutional Backbone**: Processes mel-spectrograms and combines with harmonic sources
3. **Upsampling & Residual Blocks**: Progressively increase resolution while maintaining audio quality

Sources: [enhancer.py:88-115](), [nsf_hifigan/models.py:207-273](), [nsf_hifigan/models.py:168-204]()

## Enhancement Process Flow

The enhancement process involves several steps to adapt the audio for optimal processing:

```mermaid
sequenceDiagram
    participant Audio as "DDSP Output Audio"
    participant F0 as "F0 (Pitch Track)"
    participant Enhancer as "Enhancer"
    participant NSF as "NSF-HiFiGAN"
    
    Audio->>Enhancer: Raw audio (1, T)
    F0->>Enhancer: Pitch information (1, n_frames, 1)
    Note over Enhancer: Process silence frames
    Note over Enhancer: Calculate adaptive_factor based on key
    Note over Enhancer: Resample audio to adaptive_sample_rate
    Note over Enhancer: Resample F0 to match frames
    Enhancer->>NSF: Resampled audio & F0
    NSF->>NSF: Extract mel-spectrogram
    NSF->>NSF: Generate enhanced audio
    NSF->>Enhancer: Enhanced audio
    Note over Enhancer: Resample to target rate if needed
    Note over Enhancer: Restore silence frames
    Enhancer->>Audio: Enhanced audio output
```

The enhancement process handles:
1. Silence frame processing
2. Adaptive key adjustment (pitch shifting)
3. Sample rate conversion
4. Mel-spectrogram extraction
5. Audio synthesis via NSF-HiFiGAN

Sources: [enhancer.py:23-85]()

## Adaptive Key Handling

A notable feature of the enhancement system is its ability to adapt to different vocal ranges through the `adaptive_key` parameter:

1. **Manual Mode**: User specifies a semitone shift value
2. **Auto Mode**: System automatically calculates the appropriate shift based on pitch content

The adaptive key mechanism works by:
1. Calculating an adaptive factor: `2^(-adaptive_key/12)`
2. Determining a new sample rate based on this factor
3. Resampling the audio and F0 to match this new rate
4. Processing with the enhancer at this modified rate
5. Resampling back to the target rate

This approach helps maintain enhancer performance across different vocal ranges, particularly for high-pitched content.

Sources: [enhancer.py:38-47](), [README.md:311-313]()

## Integration with Main DDSP-SVC Pipeline

The enhancer integrates with the main DDSP-SVC system as a post-processing stage:

```mermaid
flowchart LR
    A["Input Audio"] --> B["Feature Extraction"]
    B --> C["F0 Extraction"]
    B --> D["Content Extraction"]
    B --> E["Volume Extraction"]
    
    C --> F["DDSP Model"]
    D --> F
    E --> F
    
    F --> G["Raw DDSP Output"]
    
    subgraph "Enhancement Path"
        G --> H["NSF-HiFiGAN Enhancer"]
        C --> H
        H --> I["Enhanced Output"]
    end
    
    subgraph "Direct Path"
        G --> J["Direct Output"]
    end
    
    I --> K["Final Audio"]
    J --> K["Final Audio"]
```

The enhancer can be enabled or disabled via command-line options, allowing users to choose between faster processing (direct DDSP output) or higher quality (enhanced output).

Sources: [README.md:308-321]()

## Usage and Configuration

The enhancer is configured during system initialization and then invoked during inference. Key configurations include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `enhancer_type` | Type of enhancer to use | 'nsf-hifigan' |
| `enhancer_ckpt` | Path to enhancer checkpoint | 'pretrain/nsf_hifigan/model' |
| `enhancer_adaptive_key` | Semitone adjustment for enhancer | 0 |

### Command-line Usage:

```
python main.py -i <input.wav> -m <model_file.pt> -o <output.wav> -k <keychange> -id <speaker_id> -eak <enhancer_adaptive_key>
```

To disable enhancement and use raw DDSP output:

```
python main.py -i <input.wav> -m <model_file.pt> -o <output.wav> -k <keychange> -id <speaker_id> -e false
```

Sources: [README.md:308-321](), [enhancer.py:9-21]()

## NSF-HiFiGAN Architecture Details

The NSF-HiFiGAN vocoder consists of several specialized components:

1. **SourceModuleHnNSF**: Generates harmonic components from F0
   - Uses `SineGen` to create sine waves at fundamental and harmonic frequencies
   - Combines harmonics through a linear layer and tanh activation

2. **Generator**: The main network architecture
   - Initial convolutional layer processes mel-spectrograms
   - Multiple upsampling blocks progressively increase resolution
   - Harmonic sources are combined at each upsampling stage
   - Residual blocks refine the audio quality
   - Final convolutional layer produces the waveform

3. **STFT Module**: Handles audio-to-mel conversion
   - Implements the Short-Time Fourier Transform
   - Converts to mel-scale representation
   - Supports key shifting and time stretching

Sources: [nsf_hifigan/models.py:168-204](), [nsf_hifigan/models.py:207-273](), [nsf_hifigan/nvSTFT.py:59-122]()

## Conclusion

The audio enhancement subsystem is a critical component of DDSP-SVC that significantly improves the quality of synthesized vocals. The NSF-HiFiGAN enhancer provides a good balance between quality and computational efficiency, though more advanced options like diffusion models are available for even higher quality at the cost of increased computation.

For real-time applications, the enhancer's performance characteristics should be considered, as it adds additional processing time but substantially improves output quality.

Sources: [README.md:306-321](), [README.md:336-346]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [data/train/.gitignore](data/train/.gitignore)
- [draw.py](draw.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a step-by-step guide for installing DDSP-SVC and setting up all necessary dependencies. This covers environment setup, required packages, pre-trained models configuration, and directory structure preparation. For information on preprocessing and training, see [Preprocessing](#3.1) and [Training DDSP Models](#3.3).

## System Requirements

Before installing DDSP-SVC, ensure your system meets the following requirements:

| Component | Recommendation |
|-----------|---------------|
| **Operating System** | Windows/Linux (Windows tested more extensively) |
| **Python Version** | 3.8 (recommended) |
| **GPU** | CUDA-compatible NVIDIA GPU (GTX 1660 or better) |
| **RAM** | 16GB+ recommended (especially for large datasets) |
| **Storage** | Depends on dataset size (10GB+ recommended) |

The system can run on CPU-only machines, but a GPU is strongly recommended for both training and real-time inference.

Sources: [README.md:183-186]()

## Installation Process

The installation of DDSP-SVC follows this sequence:

```mermaid
flowchart TD
    A["Install PyTorch"] --> B["Install Dependencies"]
    B --> C["Configure Pre-trained Models"]
    C --> D1["Feature Encoder"]
    C --> D2["Vocoder/Enhancer"]
    C --> D3["Pitch Extractor"]
    D1 --> E["Prepare Directory Structure"]
    D2 --> E
    D3 --> E
    E --> F["Ready for Training/Inference"]
```

Sources: [README.md:175-183]()

### 1. Installing PyTorch

First, install PyTorch from the official website to ensure compatibility with your CUDA version:

1. Visit [https://pytorch.org/](https://pytorch.org/)
2. Select your preferences (CUDA version, OS, etc.)
3. Run the provided installation command

Recommended configurations that have been tested:
- Python 3.8 + torch 1.9.1 + torchaudio 0.6.0
- Python 3.8 + cuda 11.8 + torch 2.0.0 + torchaudio 2.0.1 (faster training)

Sources: [README.md:177-186]()

### 2. Installing Dependencies

After installing PyTorch, install the remaining dependencies:

```bash
pip install -r requirements.txt
```

The requirements include:

```mermaid
graph TD
    A["DDSP-SVC Dependencies"] --> B["Audio Processing"]
    A --> C["ML Frameworks"]
    A --> D["Web/API"]
    A --> E["Visualization"]
    A --> F["Utils"]
    
    B --> B1["librosa"]
    B --> B2["praat-parselmouth"]
    B --> B3["pyworld"]
    B --> B4["resampy"]
    B --> B5["SoundFile"]
    B --> B6["sounddevice"]
    B --> B7["wave"]
    
    C --> C1["torch (pre-installed)"]
    C --> C2["fairseq"]
    C --> C3["transformers"]
    C --> C4["torchcrepe"]
    C --> C5["torchfcpe"]
    C --> C6["local_attention"]
    
    D --> D1["flask"]
    D --> D2["flask_cors"]
    D --> D3["gradio"]
    
    E --> E1["tensorboard"]
    E --> E2["matplotlib"]
    
    F --> F1["numpy"]
    F --> F2["scipy"]
    F --> F3["scikit_learn"]
    F --> F4["tqdm"]
    F --> F5["FreeSimpleGUI"]
    F --> F6["einops"]
    F --> F7["gin/gin_config"]
    F --> F8["PyYAML"]
```

Sources: [requirements.txt:1-27]()

### 3. Configuring Pre-trained Models

DDSP-SVC requires several pre-trained models to function. These must be downloaded and placed in specific locations.

#### Feature Encoder (choose one)

**Option 1: ContentVec (Recommended)**
1. Download from: [https://ibm.ent.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr](https://ibm.ent.box.com/s/z1wgl1stco8ffooyatzdwsqn2psd9lrr)
2. Place in `pretrain/contentvec/` folder

**Option 2: HubertSoft**
1. Download from: [https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt](https://github.com/bshall/hubert/releases/download/v0.1/hubert-soft-0d54a1f4.pt)
2. Place in `pretrain/hubert/` folder
3. Update the configuration file to use HubertSoft instead of ContentVec

#### Vocoder/Enhancer

1. Download NSF-HiFiGAN: [https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-44.1k-hop512-128bin-2024.02/nsf_hifigan_44.1k_hop512_128bin_2024.02.zip](https://github.com/openvpi/vocoders/releases/download/nsf-hifigan-44.1k-hop512-128bin-2024.02/nsf_hifigan_44.1k_hop512_128bin_2024.02.zip)
2. Unzip and rename the checkpoint file to match the path specified in your configuration file (default: `pretrain/nsf_hifigan/model`)
3. Ensure the `config.json` is in the same directory (e.g., `pretrain/nsf_hifigan/config.json`)

#### Pitch Extractor

1. Download RMVPE: [https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip](https://github.com/yxlllc/RMVPE/releases/download/230917/rmvpe.zip)
2. Unzip into the `pretrain/` directory

Sources: [README.md:187-208]()

## Directory Structure

DDSP-SVC requires a specific directory structure, especially for training data:

```mermaid
graph TD
    A["Project Root"] --> B["data/"]
    A --> C["pretrain/"]
    A --> D["configs/"]
    A --> E["exp/"]
    
    B --> B1["train/audio/"]
    B --> B2["val/audio/"]
    
    C --> C1["contentvec/"]
    C --> C2["hubert/"]
    C --> C3["nsf_hifigan/"]
    C --> C4["rmvpe/"]
    
    D --> D1["combsub.yaml"]
    D --> D2["sins.yaml"]
    D --> D3["diffusion.yaml"]
    D --> D4["diffusion-new.yaml"]
    D --> D5["diffusion-fast.yaml"]
    D --> D6["reflow.yaml"]
    
    E --> E1["Training Checkpoints"]
    
    B1 --> F1["Single Speaker Setup"]
    B1 --> F2["Multi-Speaker Setup"]
    B2 --> G1["Single Speaker Setup"]
    B2 --> G2["Multi-Speaker Setup"]
    
    F1 --> H1["audio files (.wav)"]
    F2 --> H2["1/audio files"]
    F2 --> H3["2/audio files"]
    F2 --> H4[".../"]
    G1 --> I1["audio files (.wav)"]
    G2 --> I2["1/audio files"]
    G2 --> I3["2/audio files"]
    G2 --> I4[".../"]
```

### Single-Speaker Setup

For single-speaker models (`n_spk = 1` in config), the directory structure is:

```
data/
├── train/
│   └── audio/
│       ├── file1.wav
│       ├── file2.wav
│       └── ...
└── val/
    └── audio/
        ├── file1.wav
        ├── file2.wav
        └── ...
```

### Multi-Speaker Setup

For multi-speaker models (`n_spk > 1` in config), use integer folder names (1, 2, ...) for each speaker:

```
data/
├── train/
│   └── audio/
│       ├── 1/
│       │   ├── file1.wav
│       │   └── ...
│       ├── 2/
│       │   ├── file1.wav
│       │   └── ...
│       └── .../
└── val/
    └── audio/
        ├── 1/
        │   ├── file1.wav
        │   └── ...
        ├── 2/
        │   ├── file1.wav
        │   └── ...
        └── .../
```

Sources: [README.md:209-280](), [data/train/.gitignore:1-3]()

## Validation Data Selection

You can use the provided utility script to help select validation data from your training set:

```bash
python draw.py
```

This script extracts a small subset of your training data to use as validation data. You can adjust parameters like:

- Sample percentage with `-r` (default: 1%)
- Minimum number of extracted files: 2 (hardcoded)
- Maximum number of extracted files: 10 (hardcoded)
- Only files longer than 2 seconds are selected

The script maintains the folder structure when extracting validation data, making it suitable for both single and multi-speaker setups.

Sources: [draw.py:1-143](), [README.md:212-217]()

## Installation Verification

After completing all installation steps, you can verify your installation by:

1. Ensuring all pre-trained models are correctly placed
2. Checking all directories are properly set up
3. Running a small preprocessing task:

```bash
python preprocess.py -c configs/combsub.yaml
```

If this command runs without errors, your installation is likely successful.

Sources: [README.md:221-224]()

## Common Issues and Troubleshooting

### Dependency Conflicts
- Ensure PyTorch is installed before other dependencies
- Very new or very old dependency versions may cause compatibility issues

### Audio File Compatibility
- All audio files should have the same sampling rate as specified in your config file
- Audio duration should be at least 2 seconds

### Pre-trained Model Issues
- Check for download corruption of pre-trained models
- Ensure the model paths in configuration files match your actual directory structure

### Memory Issues
- If loading data causes out-of-memory errors, set `cache_all_data` to `false` in configuration files
- Consider reducing batch size for large datasets

### Preprocessing Speed
- If audio sampling rates don't match the configuration, preprocessing will be slow due to resampling

Sources: [README.md:183-186](), [README.md:237-244]()