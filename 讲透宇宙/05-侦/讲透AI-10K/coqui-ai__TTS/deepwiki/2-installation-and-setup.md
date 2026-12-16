<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [README.md](README.md)
- [TTS/.models.json](TTS/.models.json)
- [TTS/api.py](TTS/api.py)
- [TTS/bin/synthesize.py](TTS/bin/synthesize.py)
- [TTS/tts/utils/synthesis.py](TTS/tts/utils/synthesis.py)
- [TTS/utils/manage.py](TTS/utils/manage.py)
- [TTS/utils/synthesizer.py](TTS/utils/synthesizer.py)
- [docs/source/inference.md](docs/source/inference.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up the Coqui TTS (Text-to-Speech) system. It covers system requirements, installation methods, dependency management, and initial setup steps to get the system ready for use. For information about using the system after installation, see [Core Architecture](#3) and [Inference](#6).

## System Requirements

Before installing Coqui TTS, ensure your system meets the following requirements:

### Python Version

Coqui TTS requires Python 3.9 or newer, but less than Python 3.12:

```mermaid
graph LR
    A["Python Version Support"] --> B["Python 3.9"]
    A --> C["Python 3.10"]
    A --> D["Python 3.11"]
    A -.- E["Python 3.12+"] 
    style E fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
```

Sources: [setup.py:35-36](), [README.md:147]()

### Operating System

Coqui TTS is officially tested on Ubuntu 18.04, but works on most Linux distributions, macOS, and Windows:

| Operating System | Support Level | Notes |
|------------------|---------------|-------|
| Ubuntu (Debian-based) | Fully supported | Primary development platform |
| Other Linux | Supported | May require manual dependency installation |
| macOS | Supported | May require additional setup for some features |
| Windows | Supported | See special installation instructions below |

Sources: [README.md:147-169]()

### Hardware Requirements

While Coqui TTS can run on CPU-only machines, GPU acceleration is recommended for:
- Training models
- Running large inference models like XTTS
- Faster synthesis with complex models

## Installation Methods

Coqui TTS can be installed using several methods, depending on your needs and environment.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Choose Installation Method"]
        A --> B["PyPI Installation\n(End users)"]
        A --> C["Development Installation\n(Contributors)"]
        A --> D["System-level Installation\n(Debian/Ubuntu)"]
        A --> E["Docker Installation\n(Containerized)"]
    end
    
    B --> F["pip install TTS"]
    C --> G["git clone\npip install -e .[all,dev,notebooks]"]
    D --> H["make system-deps\nmake install"]
    E --> I["docker run\nghcr.io/coqui-ai/tts-cpu"]
    
    F --> J["Ready to use\n🐸TTS"]
    G --> J
    H --> J
    I --> J
```

Sources: [README.md:145-182](), [setup.py:113-119]()

### PyPI Installation (Recommended for End Users)

The simplest installation method is through PyPI, which is recommended if you only need to use pre-trained models for speech synthesis:

```bash
pip install TTS
```

This installs all core dependencies and provides access to the command-line tools and Python API.

Sources: [README.md:151-153]()

### Development Installation (Contributors)

If you plan to develop or customize Coqui TTS, install it from source:

```bash
git clone https://github.com/coqui-ai/TTS
pip install -e .[all,dev,notebooks]  # Install with all extras
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code and see changes immediately. The optional extras (`all`, `dev`, `notebooks`) install additional dependencies for different use cases.

Sources: [README.md:155-159](), [setup.py:113-119]()

### System-level Installation (Debian/Ubuntu)

For Ubuntu or other Debian-based systems, you can use the provided Makefile:

```bash
make system-deps  # Installs system dependencies
make install      # Installs the Python package
```

This method handles both system-level and Python dependencies automatically.

Sources: [README.md:162-166]()

### Docker Installation

To try Coqui TTS without installing it directly on your system, use the Docker image:

```bash
docker run --rm -it -p 5002:5002 --entrypoint /bin/bash ghcr.io/coqui-ai/tts-cpu
```

Inside the Docker container, you can run:

```bash
python3 TTS/server/server.py --list_models  # List available models
python3 TTS/server/server.py --model_name tts_models/en/vctk/vits  # Start server
```

The TTS server will be available at http://localhost:5002/.

Sources: [README.md:172-183]()

### Windows Installation

For Windows users, additional steps may be required due to dependencies that assume a Unix-like environment. Follow these general steps:

1. Install Python 3.9-3.11 from the official Python website
2. Install Visual C++ Build Tools for compiling dependencies
3. Install Git for Windows to clone the repository
4. Use `pip install TTS` or follow the development installation steps above

Sources: [README.md:169]()

## Dependency Management

Coqui TTS has several categories of dependencies:

### Core Dependencies

These dependencies are always installed and are required for basic functionality:

| Dependency | Purpose |
|------------|---------|
| numpy | Numerical computing |
| torch | Deep learning framework |
| torchaudio | Audio processing in PyTorch |
| soundfile | Audio file loading/saving |
| librosa | Audio processing |
| scikit-learn | Machine learning utilities |
| inflect | Text normalization |
| pyyaml | Configuration parsing |
| aiohttp | Async HTTP client/server |
| coqpit | Configuration management |

Sources: [requirements.txt:1-33]()

### Optional Dependencies

Coqui TTS uses optional dependencies for specific features:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| Server | flask | Web server for demos |
| Notebooks | umap-learn, pandas | Visualization and analysis |
| Training | matplotlib | Plotting training progress |
| Language support | gruut, jieba, pypinyin | Multi-language text processing |
| Special models | transformers, encodec | For specific models like XTTS |

These are installed with the appropriate extras when using pip:
```bash
pip install TTS[all]       # All dependencies
pip install TTS[dev]       # Development dependencies
pip install TTS[notebooks] # Jupyter notebook dependencies
pip install TTS[ja]        # Japanese language support
```

Sources: [requirements.txt:21-57](), [setup.py:113-119]()

## Package Structure after Installation

After installation, the Coqui TTS package has the following structure:

```mermaid
graph TD
    subgraph "TTS Package Structure"
        TTS["TTS Package"]
        TTS --> A["bin - CLI Tools"]
        TTS --> B["tts - Core Models"]
        TTS --> C["utils - Utilities"]
        TTS --> D["vocoder - Vocoder Models"]
        TTS --> E["speaker_encoder - Speaker Models"]
        TTS --> F["api.py - High-level API"]
        TTS --> G[".models.json - Model Registry"]
    end
    
    A --> A1["synthesize.py - TTS CLI"]
    A --> A2["other executables"]
    
    B --> B1["models - Model Definitions"]
    B --> B2["layers - Neural Network Layers"]
    B --> B3["utils - Model Utilities"]
    
    C --> C1["manage.py - Model Manager"]
    C --> C2["synthesizer.py - Synthesis Engine"]
    C --> C3["audio.py - Audio Processing"]
```

Sources: [README.md:391-407]()

## Model Management System

A key component of Coqui TTS is the model management system that handles downloading, storing, and loading pre-trained models.

```mermaid
flowchart TD
    subgraph "Model Management System"
        A["ModelManager\nTTS/utils/manage.py"]
        B[".models.json\nModel Registry"]
        C["User Data Directory\n~/.local/share/tts/"]
        D["Model Download APIs"]
        
        A --> B
        A --> C
        A --> D
        
        B --> E["TTS Models"]
        B --> F["Vocoder Models"]
        B --> G["Voice Conversion Models"]
        
        A --> H["download_model()"]
        A --> I["list_models()"]
        A --> J["model_info_by_name()"]
    end
    
    H --> K["Downloaded Model\nCheckpoint + Config"]
    
    subgraph "API Interface"
        L["TTS.api.TTS"]
        L --> A
    end
    
    subgraph "CLI Interface"
        M["bin/synthesize.py"]
        M --> A
    end
```

Sources: [TTS/utils/manage.py:30-503](), [TTS/api.py:64-127](), [TTS/bin/synthesize.py:342-373]()

### Model Storage Location

Downloaded models are stored in the user's data directory:
- Linux: `~/.local/share/tts/`
- macOS: `~/Library/Application Support/tts/`
- Windows: `C:\Users\<username>\AppData\Local\tts\`

Each model is stored in its own directory with a structure like:
```
tts_models--<language>--<dataset>--<model_name>/
├── config.json           # Model configuration
├── model_file.pth        # Model weights
├── scale_stats.npy       # Preprocessing statistics (if applicable)
├── speakers.json         # Speaker mappings (for multi-speaker models)
└── vocab.json            # Vocabulary mapping (if applicable)
```

Sources: [TTS/utils/manage.py:48-60](), [TTS/utils/manage.py:387-422]()

## Verifying Installation

After installing Coqui TTS, you can verify the installation by running:

### Command Line Interface

```bash
tts --list_models  # List available pre-trained models
```

This should display a list of available models. If this works, the installation is successful.

Sources: [TTS/bin/synthesize.py:145-151]()

### Python API

```python
from TTS.api import TTS
# List available models
tts = TTS()
models = tts.list_models()
print(models)
```

If this executes without errors, the Python API is correctly installed.

Sources: [TTS/api.py:123-126]()

## Initial Setup for First Use

After installation, follow these steps for initial setup:

1. **Download a model**: The first time you use a model, it will be automatically downloaded.
   ```bash
   tts --text "Hello world" --model_name "tts_models/en/ljspeech/tacotron2-DDC" --out_path output.wav
   ```

2. **Run the demo server** to test the web interface:
   ```bash
   tts-server --model_name "tts_models/en/ljspeech/tacotron2-DDC"
   ```
   Then navigate to http://localhost:5002/ in your web browser.

Sources: [TTS/bin/synthesize.py:367-397](), [README.md:186-225]()

## Troubleshooting Common Installation Issues

### CUDA/GPU Setup

If you want to use GPU acceleration, ensure you have:
1. A compatible NVIDIA GPU
2. CUDA toolkit installed (compatible with your PyTorch version)
3. Installed PyTorch with CUDA support

You can verify GPU support with:
```python
import torch
print("CUDA available:", torch.cuda.is_available())
```

### Python Version Errors

If you encounter errors about Python version compatibility, ensure you're using Python 3.9, 3.10, or 3.11.

Sources: [setup.py:35-36]()

### Missing Dependencies

If you encounter missing dependency errors, try installing with all extras:
```bash
pip install TTS[all]
```

For development-specific dependencies:
```bash
pip install TTS[dev]
```

Sources: [setup.py:113-119]()

### Windows-Specific Issues

On Windows, you might encounter issues with:
1. C++ compiler missing for building extensions
2. Path length limitations when downloading models

Solutions:
- Install Visual C++ Build Tools
- Enable long path support in Windows 10/11
- Use a shorter path for downloading models

Sources: [README.md:169]()

---

