<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/resemble-enhance · page 2 Installation and Setup · fetched 2026-12-09 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages.txt](packages.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document details how to install and set up the Resemble Enhance system - a speech denoising and enhancement tool that improves audio quality using AI. For information about using the system after installation, see [Command Line Interface](#5), and for understanding the architecture, see [System Architecture](#3).

## System Requirements

### Hardware Requirements
- **Recommended**: CUDA-compatible GPU with at least 4GB VRAM
- **Minimum**: Multi-core CPU (processing will be slower)

### Software Requirements
- **Operating System**: Linux, macOS, or Windows
- **Python**: Version 3.10 or higher
- **System Libraries**: libsox-dev (audio processing)

Sources: [setup.py:38](), [packages.txt:1]()

## Installation Methods

### Standard Installation
Install the stable version from PyPI:

```bash
pip install resemble-enhance --upgrade
```

For the latest pre-release version:

```bash
pip install resemble-enhance --upgrade --pre
```

Sources: [README.md:16-26]()

### Development Installation
For developers or those wanting the latest features:

```bash
git clone https://github.com/resemble-ai/resemble-enhance.git
cd resemble-enhance
pip install -e .
```

## Installation Architecture

### Installation and Package Structure

```mermaid
flowchart TD
    PipInstall["pip install resemble-enhance"] --> PyPI["PyPI Package Repository"]
    PyPI --> ResembleEnhancePackage["resemble_enhance Package"]
    
    ResembleEnhancePackage --> MainModule["__main__.py Module"]
    ResembleEnhancePackage --> EnhancerModule["enhancer Module"]
    ResembleEnhancePackage --> DenoiserModule["denoiser Module"]
    
    MainModule --> CommandLineEntry["Entry Point:\nresemble_enhance.enhancer.__main__:main"]
    
    CommandLineEntry --> ModelDownloader["Model Downloader\n(HuggingFace)"]
    
    ModelDownloader --> PretrainedModels["Pre-trained Models:\n- Denoiser\n- Enhancer"]
```

Sources: [setup.py:48-52](), [README.md:14-26]()

## Dependencies

Resemble Enhance automatically installs required Python packages during installation:

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Audio Processing** | librosa | ≥0.10.1 | Audio analysis and feature extraction |
| | soundfile | ≥0.12.1 | Audio file I/O |
| | torchaudio | ≥2.1.1 | PyTorch audio utilities |
| | resampy | ≥0.4.2 | Audio resampling |
| **Machine Learning** | torch | ≥2.1.1 | PyTorch deep learning framework |
| | torchvision | ≥0.16.1 | PyTorch computer vision utilities |
| | deepspeed | ≥0.12.4 | Optimization library for training |
| **UI & Visualization** | matplotlib | ≥3.8.1 | Plotting and visualization |
| | gradio | ≥4.8.0 | Web interface for demos |
| **Core Utilities** | numpy | ≥1.26.2 | Numerical computing |
| | scipy | ≥1.11.4 | Scientific computing |
| | omegaconf | ≥2.3.0 | Configuration management |
| | tqdm | ≥4.66.1 | Progress bars |
| | tabulate | ≥0.8.10 | Tabular data formatting |

Sources: [requirements.txt:1-19](), [setup.py:44]()

### System Library Installation

#### Debian/Ubuntu:
```bash
sudo apt-get install libsox-dev
```

#### macOS:
```bash
brew install sox
```

#### Windows:
Install [Sox](https://sourceforge.net/projects/sox/files/sox/) and ensure it's in your PATH.

## Component Dependencies

### Component Dependency Graph

```mermaid
flowchart TD
    ResembleEnhance["resemble_enhance Package"] --> EnhancerComponent["enhancer Module"]
    ResembleEnhance --> DenoiserComponent["denoiser Module"]
    
    EnhancerComponent --> TorchDep["torch & torchaudio\n(Neural Networks)"]
    EnhancerComponent --> LibrosaDep["librosa\n(Audio Processing)"]
    EnhancerComponent --> NumpyDep["numpy\n(Numerical Computing)"]
    
    DenoiserComponent --> TorchDep
    DenoiserComponent --> LibrosaDep
    DenoiserComponent --> NumpyDep
    
    EnhancerComponent --> LCFM["LCFM\n(Latent Conditional Flow Matching)"]
    EnhancerComponent --> UnivNet["UnivNet Vocoder"]
    DenoiserComponent --> DenoiserModel["Denoiser Model"]
    
    WebInterface["Web Interface\n(app.py)"] --> GradioDep["gradio\n(Web UI Framework)"]
    WebInterface --> EnhancerComponent
    WebInterface --> DenoiserComponent
```

Sources: [requirements.txt:1-19](), [README.md:40-46]()

## Verifying Installation

After installation, verify that Resemble Enhance was installed correctly:

```bash
resemble-enhance --help
```

This should display the command-line interface help information.

## First Run and Model Download

When you first run Resemble Enhance, it automatically downloads required pre-trained models from HuggingFace. This requires an internet connection for the first run, and models are cached locally for future use.

### Initial Run Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "resemble-enhance CLI"
    participant Downloader as "ModelDownloader"
    participant HF as "HuggingFace Hub"
    participant Cache as "Local Cache"
    participant Pipeline as "Processing Pipeline"
    
    User->>CLI: resemble-enhance in_dir out_dir
    CLI->>Downloader: Check for models
    Downloader->>Cache: Check local cache
    
    alt Models not in cache
        Downloader->>HF: Request models
        HF->>Downloader: Download models
        Downloader->>Cache: Store models
    end
    
    Downloader->>CLI: Models ready
    CLI->>Pipeline: Process audio files
    Pipeline->>User: Enhanced audio in out_dir
```

Sources: [README.md:28-38]()

## Web Demo Setup

To run the web interface:

```bash
python app.py
```

This starts a local Gradio web server accessible in your browser.

Sources: [README.md:40-46]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Error**
   - Error: `SyntaxError` or message about incompatible Python version
   - Solution: Ensure Python 3.10+ is installed (`python --version`)

2. **Package Installation Failures**
   - Error: `ERROR: Could not build wheels for ...`
   - Solution: Install build tools (Linux: `build-essential`, Windows: Visual C++ Build Tools)

3. **Missing System Libraries**
   - Error: `ImportError: libsox.so.3: cannot open shared object file`
   - Solution: Install libsox-dev as shown in the System Library Installation section

4. **GPU Acceleration Issues**
   - Error: CUDA-related errors
   - Solution: Ensure compatible CUDA and cuDNN versions for your PyTorch version

## Next Steps

After installation, you can:

1. Learn how to use the command-line interface: [Command Line Interface](#5)
2. Understand the system architecture: [System Architecture](#3)
3. Run the web demo: [Web Demo](#7)
4. Train your own models: [Training](#6)

---

