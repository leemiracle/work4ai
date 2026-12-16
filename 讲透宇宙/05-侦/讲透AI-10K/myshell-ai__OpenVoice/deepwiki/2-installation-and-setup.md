<!-- source: DeepWiki mcp.deepwiki.com · repo myshell-ai/OpenVoice · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/USAGE.md](docs/USAGE.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and setting up OpenVoice, a versatile instant voice cloning system. It covers different installation methods, required dependencies, and version-specific setup procedures. For information about how to use OpenVoice after installation, refer to the [Usage Guide](#4).

## System Requirements

Before installing OpenVoice, ensure your system meets these requirements:

- Python 3.9 or higher
- Git for repository access
- Conda (recommended for environment management)
- Storage space for models (approximately 1-2GB)
- Internet connection for downloading dependencies and model checkpoints

Sources: [setup.py:27-27]()

## Installation Options

OpenVoice can be set up through multiple methods depending on your needs and technical environment:

```mermaid
flowchart TD
    A["OpenVoice Installation Options"] --> B["Direct Use"]
    A --> C["Linux Installation"]
    A --> D["Windows Installation"]
    A --> E["Docker Installation"]
    
    B --> B1["Pre-deployed Services"]
    B --> B2["Minimal Demos"]
    
    C --> C1["OpenVoice V1"]
    C --> C2["OpenVoice V2"]
    
    C1 --> F["Base Installation + V1 Checkpoints"]
    C2 --> G["Base Installation + V2 Checkpoints + MeloTTS"]
    
    D --> H["Community Guide by @Alienpups"]
    E --> I["Community Guide by @StevenJSCF"]
```

Sources: [docs/USAGE.md:5-9]()

### Direct Use (No Installation)

For quick testing without installation, OpenVoice offers pre-deployed services for various languages:

| Language | Pre-deployed Service |
|----------|----------------------|
| British English | [Link](https://app.myshell.ai/widget/vYjqae) |
| American English | [Link](https://app.myshell.ai/widget/nEFFJf) |
| Indian English | [Link](https://app.myshell.ai/widget/V3iYze) |
| Australian English | [Link](https://app.myshell.ai/widget/fM7JVf) |
| Spanish | [Link](https://app.myshell.ai/widget/NNFFVz) |
| French | [Link](https://app.myshell.ai/widget/z2uyUz) |
| Chinese | [Link](https://app.myshell.ai/widget/fU7nUz) |
| Japanese | [Link](https://app.myshell.ai/widget/IfIB3u) |
| Korean | [Link](https://app.myshell.ai/widget/q6ZjIn) |

Additionally, minimal demos are available on MyShell AI and Hugging Face for users who want to try OpenVoice without installation.

Sources: [docs/USAGE.md:11-33]()

## Linux Installation

The Linux installation is the official method recommended for developers and researchers who are familiar with Linux, Python, and PyTorch.

### Installation Process Overview

```mermaid
sequenceDiagram
    participant User
    participant Git as "Git Repository"
    participant Conda as "Conda Environment"
    participant Pip as "Pip Package Manager"
    participant Models as "Model Checkpoints"
    
    User->>Git: Clone OpenVoice repository
    User->>Conda: Create Python 3.9 environment
    User->>Conda: Activate environment
    User->>Pip: Install package with "pip install -e ."
    User->>Models: Download checkpoints (V1 or V2)
    User->>User: Extract checkpoints to appropriate folder
    opt For OpenVoice V2
        User->>Pip: Install MeloTTS
        User->>Pip: Download unidic dictionary
    end
    User->>User: Run demo notebooks
```

Sources: [docs/USAGE.md:35-47]()

### Step-by-Step Instructions

1. **Base Installation (Common to V1 and V2)**:
   ```bash
   conda create -n openvoice python=3.9
   conda activate openvoice
   git clone git@github.com:myshell-ai/OpenVoice.git
   cd OpenVoice
   pip install -e .
   ```

2. **OpenVoice V1 Setup**:
   - Download checkpoints from the [V1 checkpoint link](https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_1226.zip)
   - Extract to the `checkpoints` folder in the repository
   - Explore provided notebooks:
     - `demo_part1.ipynb` for flexible style control
     - `demo_part2.ipynb` for cross-lingual voice cloning
   - Optional: Launch gradio demo with `python -m openvoice_app --share`

3. **OpenVoice V2 Setup**:
   - Download checkpoints from the [V2 checkpoint link](https://myshell-public-repo-host.s3.amazonaws.com/openvoice/checkpoints_v2_0417.zip)
   - Extract to the `checkpoints_v2` folder in the repository
   - Install MeloTTS:
     ```bash
     pip install git+https://github.com/myshell-ai/MeloTTS.git
     python -m unidic download
     ```
   - Explore `demo_part3.ipynb` for examples of using OpenVoice V2 with its enhanced multilingual capabilities

Sources: [docs/USAGE.md:49-71]()

## Alternative Installation Methods

### Windows Installation

Windows installation is supported through a community-contributed guide by [@Alienpups](https://github.com/Alienpups). The installation process follows similar steps as the Linux installation but includes Windows-specific adjustments and troubleshooting.

Refer to the detailed instructions at: [Windows Installation Guide](https://github.com/Alienpups/OpenVoice/blob/main/docs/USAGE_WINDOWS.md)

### Docker Installation

Docker installation provides a containerized setup option through a community-contributed guide by [@StevenJSCF](https://github.com/StevenJSCF). This method is useful for ensuring consistent environment across different systems.

Refer to the detailed instructions at: [Docker Installation Guide](https://github.com/StevenJSCF/OpenVoice/blob/update-docs/docs/DF_USAGE.md)

Sources: [docs/USAGE.md:74-83]()

## Dependencies

OpenVoice depends on several external libraries for audio processing, text processing, and speech recognition. These dependencies are automatically installed when using the setup method described above.

### Dependency Architecture

```mermaid
graph TD
    A["OpenVoice"] --> B["BaseSpeakerTTS"]
    A --> C["ToneColorConverter"]
    A --> D["SE_Extractor"]
    
    B --> E["Text Processing"]
    B --> F["Audio Generation"]
    C --> G["Audio Processing"]
    D --> H["Voice Feature Extraction"]
    
    E --> E1["eng_to_ipa"]
    E --> E2["inflect"]
    E --> E3["unidecode"]
    E --> E4["pypinyin"]
    E --> E5["jieba"]
    E --> E6["cn2an"]
    E --> E7["langid"]
    
    G --> G1["librosa"]
    G --> G2["pydub"]
    G --> G3["wavmark"]
    
    H --> H1["faster-whisper"]
    H --> H2["whisper-timestamped"]
    
    A --> I["gradio Interface"]
```

### Key Dependencies Table

| Dependency | Version | Purpose |
|------------|---------|---------|
| librosa | 0.9.1 | Audio signal processing and feature extraction |
| faster-whisper | 0.9.0 | Efficient speech recognition |
| pydub | 0.25.1 | Audio file manipulation |
| wavmark | 0.0.3 | Audio watermarking |
| numpy | 1.22.0 | Numerical operations |
| eng_to_ipa | 0.0.2 | English text to phonetic conversion |
| inflect | 7.0.0 | Word inflection handling |
| unidecode | 1.3.7 | Unicode to ASCII conversion |
| whisper-timestamped | 1.14.2 | Timestamped speech recognition |
| pypinyin | 0.50.0 | Chinese pinyin conversion |
| cn2an | 0.5.22 | Chinese number conversion |
| jieba | 0.42.1 | Chinese text segmentation |
| gradio | 3.48.0 | Web interface creation |
| langid | 1.1.6 | Language identification |

Sources: [setup.py:28-42](), [requirements.txt:1-16]()

## Installation Verification

After installation, verify that OpenVoice is working correctly by following these steps:

```mermaid
flowchart TD
    A["Installation Verification"] --> B["Activate Environment"]
    B --> C["Run Demo Notebook"]
    C --> D{"Check for Errors"}
    D -->|"No Errors"| E["Generate Test Audio"]
    D -->|"Errors"| F["Troubleshooting"]
    E --> G["Verify Audio Quality"]
    F --> H["Check Dependencies"]
    F --> I["Verify Checkpoints"]
    H --> C
    I --> C
    G -->|"Good Quality"| J["Installation Successful"]
    G -->|"Poor Quality"| F
```

1. **Activate your environment**: `conda activate openvoice`
2. **Navigate to the OpenVoice directory**
3. **Run one of the demo notebooks**:
   - For V1: `jupyter notebook demo_part1.ipynb`
   - For V2: `jupyter notebook demo_part3.ipynb`
4. **Generate test audio** using the provided examples
5. **Verify that audio is generated** properly with the expected voice characteristics

## Troubleshooting

Here are solutions to common installation issues:

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run `pip install -r requirements.txt` to ensure all dependencies are installed |
| Checkpoint loading errors | Verify that checkpoint files are extracted to the correct folders (`checkpoints` for V1 or `checkpoints_v2` for V2) |
| CUDA errors | Ensure you have a compatible PyTorch version installed for your CUDA version |
| MeloTTS installation issues | Verify MeloTTS installation with `pip list \| grep MeloTTS` |
| Audio playback issues in notebooks | Install additional system audio libraries as needed for your platform |
| Import errors | Ensure you're in the correct conda environment with `conda activate openvoice` |

For persistent issues, check the GitHub repository's issues section or consider opening a new issue with detailed information about your environment and the specific error messages you're encountering.

---

