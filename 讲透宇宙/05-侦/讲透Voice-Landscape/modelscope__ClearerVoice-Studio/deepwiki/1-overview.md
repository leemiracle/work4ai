<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ClearerVoice-Studio · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of ClearerVoice-Studio, an open-source speech processing toolkit designed for researchers, developers, and end-users. It covers the system's architecture, core components, and their interactions within the unified platform.

ClearerVoice-Studio encompasses three distinct but integrated subsystems: ClearVoice (inference platform), Train (model development), and SpeechScore (quality assessment). For detailed installation instructions, see [Installation and Setup](#2). For specific usage of individual components, refer to [ClearVoice Inference Platform](#3), [Training Platform](#4), and [SpeechScore Evaluation Platform](#5).

## System Purpose and Capabilities

ClearerVoice-Studio provides state-of-the-art speech processing capabilities through pre-trained models and comprehensive training infrastructure. The toolkit supports multiple speech processing tasks including speech enhancement, speech separation, speech super-resolution, and target speaker extraction across various sampling rates and conditioning modalities.

### Repository Architecture

```mermaid
graph TB
    subgraph "ClearerVoice-Studio Repository Structure"
        ROOT["/"]
        CV["clearvoice/<br/>Unified Inference Platform"]
        TR["train/<br/>Model Development Pipeline"]
        SS["speechscore/<br/>Quality Assessment Toolkit"]
        README["README.md<br/>Project Documentation"]
        LICENSE["LICENSE<br/>Apache 2.0"]
    end
    
    subgraph "ClearVoice Components"
        CV_MAIN["clearvoice/__init__.py"]
        CV_MODELS["clearvoice/ClearVoice.py"]
        CV_DEMO["clearvoice/demo_*.py"]
    end
    
    subgraph "Training Components"
        TR_SE["train/speech_enhancement/"]
        TR_SS["train/speech_separation/"]
        TR_SR["train/speech_super_resolution/"]
        TR_TSE["train/target_speaker_extraction/"]
        TR_DATA["train/data_generation/"]
    end
    
    subgraph "SpeechScore Components"
        SS_MAIN["speechscore/__init__.py"]
        SS_FACTORY["speechscore/SpeechScore.py"]
        SS_METRICS["speechscore/scores/"]
    end
    
    ROOT --> CV
    ROOT --> TR
    ROOT --> SS
    ROOT --> README
    ROOT --> LICENSE
    
    CV --> CV_MAIN
    CV --> CV_MODELS
    CV --> CV_DEMO
    
    TR --> TR_SE
    TR --> TR_SS
    TR --> TR_SR
    TR --> TR_TSE
    TR --> TR_DATA
    
    SS --> SS_MAIN
    SS --> SS_FACTORY
    SS --> SS_METRICS
```

Sources: [README.md:36-66]()

## Core System Components

### 1. ClearVoice Inference Platform

ClearVoice serves as the unified inference platform providing access to pre-trained models for immediate use. It offers a simplified interface that abstracts the complexity of different model architectures while maintaining flexibility for advanced users.

**Key Features:**
- Unified API for multiple speech processing tasks
- Support for various audio formats and sampling rates
- Pre-trained model integration from HuggingFace and ModelScope
- Python package installation via `pip install clearvoice`

### 2. Training Platform

The training platform provides comprehensive infrastructure for model development, fine-tuning, and research. It supports multiple speech processing tasks with dedicated training pipelines and extensive configuration options.

**Supported Training Tasks:**
- Speech Enhancement (16kHz & 48kHz)
- Speech Separation (8kHz & 16kHz) 
- Speech Super-Resolution (48kHz)
- Target Speaker Extraction with multiple conditioning modalities

### 3. SpeechScore Evaluation Platform

SpeechScore provides a comprehensive toolkit for speech quality assessment, implementing both intrusive and non-intrusive metrics commonly used in speech processing research.

**Evaluation Capabilities:**
- 16+ speech quality metrics
- Intrusive metrics (PESQ, STOI, SI-SDR)
- Non-intrusive metrics (DNSMOS, NISQA, DISTILL_MOS)
- Unified evaluation interface

## System Integration and Data Flow

```mermaid
graph LR
    subgraph "Input Sources"
        AUDIO["Audio Files<br/>wav, mp3, flac, etc."]
        VIDEO["Video Files<br/>avi, mp4, mov, webm"]
        NUMPY["NumPy Arrays<br/>Programmatic Interface"]
        DATASETS["Training Datasets<br/>Research Collections"]
    end
    
    subgraph "ClearVoice Processing"
        CV_CLASS["ClearVoice class"]
        CV_CALL["__call__ method"]
        CV_MODELS["Model Implementations<br/>FRCRN, MossFormer2, etc."]
    end
    
    subgraph "Training Pipeline"
        TR_SOLVER["Solver classes"]
        TR_CONFIG["YAML Configurations"]
        TR_DATA["DataLoader implementations"]
    end
    
    subgraph "Evaluation System"
        SS_FACTORY["SpeechScore Factory"]
        SS_SCORELIST["ScoresList orchestration"]
        SS_METRICS["Metric implementations"]
    end
    
    subgraph "Model Storage"
        HF_MODELS["HuggingFace Models"]
        MS_MODELS["ModelScope Models"]
        CHECKPOINTS["Training Checkpoints"]
    end
    
    subgraph "Output Products"
        ENHANCED["Enhanced Audio"]
        SEPARATED["Separated Sources"]
        METRICS_OUT["Quality Scores"]
        TRAINED_MODELS["Trained Models"]
    end
    
    AUDIO --> CV_CLASS
    VIDEO --> CV_CLASS
    NUMPY --> CV_CLASS
    
    CV_CLASS --> CV_CALL
    CV_CALL --> CV_MODELS
    CV_MODELS --> ENHANCED
    CV_MODELS --> SEPARATED
    
    DATASETS --> TR_SOLVER
    TR_SOLVER --> TR_CONFIG
    TR_SOLVER --> TR_DATA
    TR_DATA --> TRAINED_MODELS
    TRAINED_MODELS --> HF_MODELS
    TRAINED_MODELS --> MS_MODELS
    
    HF_MODELS --> CV_MODELS
    MS_MODELS --> CV_MODELS
    
    ENHANCED --> SS_FACTORY
    SEPARATED --> SS_FACTORY
    SS_FACTORY --> SS_SCORELIST
    SS_SCORELIST --> SS_METRICS
    SS_METRICS --> METRICS_OUT
    
    SS_METRICS -.->|"evaluation feedback"| TR_SOLVER
```

Sources: [README.md:39-65]()

## Supported Tasks and Models

### Speech Processing Tasks

| Task | Sampling Rates | Models | Component |
|------|----------------|---------|-----------|
| Speech Enhancement | 16kHz, 48kHz | FRCRN, MossFormer2, MossFormerGAN | ClearVoice + Train |
| Speech Separation | 8kHz, 16kHz | MossFormer2_SS | ClearVoice + Train |
| Speech Super-Resolution | 48kHz | MossFormer2_SR | ClearVoice + Train |
| Target Speaker Extraction | 8kHz, 16kHz | Audio-Visual, Neuro-steered | Train |

### Model Architecture Integration

```mermaid
graph TB
    subgraph "Model Architectures"
        FRCRN["FRCRN_SE_16K<br/>Frequency Recurrent CRN"]
        MOSS_SE["MossFormer2_SE_48K<br/>Full-band Enhancement"]
        MOSS_GAN["MossFormerGAN_SE_16K<br/>GAN-based Enhancement"]
        MOSS_SS["MossFormer2_SS_16K<br/>Speech Separation"]
        MOSS_SR["MossFormer2_SR_48K<br/>Super-Resolution"]
        AV_TSE["AV_MossFormer2_TSE_16K<br/>Audio-Visual TSE"]
    end
    
    subgraph "ClearVoice Interface"
        CV_INIT["ClearVoice.__init__<br/>task + model_names"]
        CV_CALL["ClearVoice.__call__<br/>input processing"]
        CV_DECODE["decode_one_audio_batch<br/>model-specific logic"]
    end
    
    subgraph "Training Interface"
        SOLVER_BASE["SolverBase<br/>Abstract training logic"]
        SE_SOLVER["SESolver<br/>Enhancement training"]
        SS_SOLVER["SSSolver<br/>Separation training"]
        SR_SOLVER["SRSolver<br/>Super-resolution training"]
        TSE_SOLVER["TSESolver<br/>Extraction training"]
    end
    
    CV_INIT --> CV_CALL
    CV_CALL --> CV_DECODE
    
    CV_DECODE --> FRCRN
    CV_DECODE --> MOSS_SE
    CV_DECODE --> MOSS_GAN
    CV_DECODE --> MOSS_SS
    CV_DECODE --> MOSS_SR
    CV_DECODE --> AV_TSE
    
    SOLVER_BASE --> SE_SOLVER
    SOLVER_BASE --> SS_SOLVER
    SOLVER_BASE --> SR_SOLVER
    SOLVER_BASE --> TSE_SOLVER
    
    SE_SOLVER --> FRCRN
    SE_SOLVER --> MOSS_SE
    SE_SOLVER --> MOSS_GAN
    SS_SOLVER --> MOSS_SS
    SR_SOLVER --> MOSS_SR
    TSE_SOLVER --> AV_TSE
```

Sources: [README.md:45-53]()

## External Interfaces and Deployment

ClearerVoice-Studio provides multiple access methods for different user needs:

### Web Interfaces
- **HuggingFace Demo**: Interactive web interface for ClearVoice inference
- **ModelScope Demo**: Alternative web interface with extended GPU quota
- **SpeechScore Demo**: Dedicated interface for quality assessment

### Programmatic Access
- **Python Package**: `pip install clearvoice` for direct integration
- **Command Line Interface**: CLI tools for batch processing
- **NumPy Interface**: Direct array processing for pipeline integration

### Model Distribution
- **HuggingFace Hub**: Pre-trained model hosting and distribution
- **ModelScope Platform**: Alternative model hosting for Chinese users

## Quality Assurance and Metrics

The integrated SpeechScore system provides comprehensive evaluation capabilities with 16+ metrics covering:

- **Perceptual Quality**: PESQ, DNSMOS, NISQA
- **Intelligibility**: STOI measurements
- **Signal Fidelity**: SI-SDR, SNR variants
- **Spectral Analysis**: LSD, MCD, LLR metrics
- **Source Separation**: BSSEval metrics

This evaluation framework enables continuous quality monitoring across all speech processing tasks and supports research validation workflows.

Sources: [README.md:57-64](), [README.md:7](), [README.md:18](), [README.md:21-27]()

---

