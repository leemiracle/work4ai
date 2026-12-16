<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · page 2 Installation · fetched 2026-11-19 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/results/20250225113521.wav](example/results/20250225113521.wav)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing Spark-TTS and its dependencies. It covers environment setup, dependency installation, model downloading, and verification of the setup. For information about using the installed system, see [Usage Interfaces](#4).

## System Requirements

Before installing Spark-TTS, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Linux (primary support) |
| Python Version | 3.12+ |
| PyTorch Version | 2.5+ |
| GPU | CUDA-compatible (recommended) |
| Storage | ~2GB for model |

**Note for Windows Users**: While Linux is the primary supported platform, Windows installation is possible. For detailed Windows installation instructions, refer to the [Windows Installation Guide](https://github.com/SparkAudio/Spark-TTS/issues/5).

## Installation Process

### Installation Flowchart

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Setup Conda Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Pre-trained Model"]
    D --> E["Verify Installation"]
    
    classDef process fill:#f5f5f5,stroke:#333,stroke-width:1px
    class A,B,C,D,E process
```

Sources: [README.md:68-88]()

### 1. Clone the Repository

Begin by cloning the Spark-TTS repository and navigating to the project directory:

```bash
git clone https://github.com/SparkAudio/Spark-TTS.git
cd Spark-TTS
```

Sources: [README.md:74-77]()

### 2. Set Up Conda Environment

Spark-TTS requires Python 3.12. The recommended method for creating the environment is using Conda:

1. Install Miniconda or Anaconda if not already installed (see the [official Conda documentation](https://docs.conda.io/en/latest/miniconda.html))
2. Create and activate a new Conda environment:

```bash
conda create -n sparktts -y python=3.12
conda activate sparktts
```

Sources: [README.md:79-85]()

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

For users in mainland China, you can use Aliyun mirror to speed up the installation:

```bash
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host=mirrors.aliyun.com
```

Sources: [README.md:85-88](), [requirements.txt:1-13]()

## Dependency Overview

The following diagram illustrates the key dependencies of Spark-TTS:

```mermaid
graph TD
    SparkTTS["Spark-TTS"] --> Torch["torch==2.5.1"]
    SparkTTS --> TorchAudio["torchaudio==2.5.1"]
    SparkTTS --> Transformers["transformers==4.46.2"]
    SparkTTS --> Gradio["gradio==5.18.0"]
    
    Torch --> CUDA["CUDA (recommended)"]
    
    subgraph "Audio Processing"
        TorchAudio --> Soundfile["soundfile==0.12.1"]
        TorchAudio --> Soxr["soxr==0.5.0.post1"]
    end
    
    subgraph "Model Utilities"
        Transformers --> Safetensors["safetensors==0.5.2"]
        SparkTTS --> Einops["einops==0.8.1"]
        SparkTTS --> Einx["einx==0.3.0"]
        SparkTTS --> NumPy["numpy==2.2.3"]
        SparkTTS --> OmegaConf["omegaconf==2.3.0"]
    end
    
    subgraph "UI Components"
        Gradio --> Tqdm["tqdm==4.66.5"]
    end
```

Sources: [requirements.txt:1-13]()

## Model Download

After setting up the environment, you need to download the pre-trained Spark-TTS model. There are two methods:

### Method 1: Download via Python

```python
from huggingface_hub import snapshot_download

snapshot_download("SparkAudio/Spark-TTS-0.5B", local_dir="pretrained_models/Spark-TTS-0.5B")
```

### Method 2: Download via Git LFS

```bash
mkdir -p pretrained_models

# Make sure you have git-lfs installed (https://git-lfs.com)
git lfs install

git clone https://huggingface.co/SparkAudio/Spark-TTS-0.5B pretrained_models/Spark-TTS-0.5B
```

Sources: [README.md:90-107]()

## Installation Verification

To verify your installation, run the included example script:

```bash
cd example
bash infer.sh
```

This script performs basic inference to ensure all components are correctly installed and functioning.

Sources: [README.md:112-115]()

## Component Architecture After Installation

The following diagram shows how the installed components relate to each other in the Spark-TTS system:

```mermaid
graph TD
    subgraph "User Interfaces"
        WebUI["Web UI (webui.py)"]
        CLI["CLI Interface (cli/inference.py)"]
    end
    
    subgraph "Core Model Components"
        LLM["LLM Component (Qwen2.5-based)"]
        AudioTokenizer["Audio Tokenizer (BiCodecTokenizer)"]
        Vocoder["Vocoder (BiCodec)"]
    end
    
    subgraph "File Structure"
        ModelDir["pretrained_models/Spark-TTS-0.5B/"]
        ModelDir --> LLMWeights["LLM Weights"]
        ModelDir --> TokenizerWeights["Tokenizer Weights"]
        ModelDir --> VocoderWeights["Vocoder Weights"]
    end
    
    WebUI --> LLM
    CLI --> LLM
    
    LLM --> AudioTokenizer
    LLM --> Vocoder
    
    LLMWeights --> LLM
    TokenizerWeights --> AudioTokenizer
    VocoderWeights --> Vocoder
```

Sources: [README.md:108-127]()

## Next Steps

After completing the installation:

1. For basic command-line usage, see the [Command Line Interface](#4.1)
2. To use the web interface, run `python webui.py --device 0` and refer to the [Web UI](#4.2) documentation
3. For deployment in production environments, explore [Deployment Options](#6)

Sources: [README.md:129-137](), [README.md:146-159]()

## Troubleshooting

If you encounter issues during installation:

1. Ensure all system requirements are met, particularly Python and PyTorch versions
2. Check that the correct CUDA version is installed if using GPU acceleration
3. Verify that all dependencies installed correctly
4. Ensure the model was downloaded completely

For Windows-specific issues, refer to the [Windows Installation Guide](https://github.com/SparkAudio/Spark-TTS/issues/5).

---

