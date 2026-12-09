<!-- source: DeepWiki mcp.deepwiki.com · repo yxlllc/DDSP-SVC · page 1 Overview · fetched 2026-12-09 -->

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

