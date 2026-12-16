<!-- source: DeepWiki mcp.deepwiki.com · repo neonbjb/tortoise-tts · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tortoise/tts_stream.py](tortoise/tts_stream.py)

</details>



This document provides comprehensive instructions for installing and setting up Tortoise TTS on various platforms. It covers different installation methods, system requirements, and initial configuration steps to get Tortoise TTS running properly.

For information about using the command-line interfaces after installation, see [Command-line Interfaces](#3).

## System Requirements

Before installing Tortoise TTS, ensure your system meets these requirements:

- **GPU**: An NVIDIA GPU is required for local installation
- **VRAM**: At least 4GB VRAM recommended (more for higher quality presets)
- **Operating System**: Windows, Linux, or macOS
- **Python**: Version 3.9 recommended (minimum 3.6)

Sources: [README.md:46-47]()

## Installation Methods Overview

Tortoise TTS can be installed using several methods, each suited for different environments and user preferences.

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    
    Start --> Pip["1. Pip Installation"]
    Start --> Conda["2. Conda Installation"]
    Start --> Docker["3. Docker Installation"]
    Start --> Apple["4. Apple Silicon"]
    
    Pip --> PipSimple["Simple: pip install tortoise-tts"]
    Pip --> PipGit["Development: pip install from GitHub"]
    
    Conda --> CondaSteps["Recommended for Windows
                         Environment with dependencies"]
    
    Docker --> DockerSteps["Container-based
                          Isolated environment"]
    
    Apple --> AppleSteps["Special PyTorch nightly build
                         MPS fallback configuration"]
    
    PipSimple --> ModelDownload["Automatic Model Download"]
    PipGit --> ModelDownload
    CondaSteps --> ModelDownload
    DockerSteps --> ModelDownload
    AppleSteps --> ModelDownload
    
    ModelDownload --> TestInstall["Test Installation"]
```

Sources: [README.md:17-133]()

## 1. Pip Installation (Simple Method)

For a straightforward installation, you can install Tortoise TTS directly from PyPI:

```bash
pip install tortoise-tts
```

For the latest development version, install directly from GitHub:

```bash
pip install git+https://github.com/neonbjb/tortoise-tts
```

Sources: [README.md:17-26](), [setup.py:6-41]()

## 2. Conda Installation (Recommended for Windows)

Conda installation is strongly recommended for Windows users to avoid dependency conflicts.

### Step-by-step Conda installation:

1. Install Miniconda from https://docs.conda.io/en/latest/miniconda.html
2. Open Anaconda Prompt or any terminal configured with conda
3. Run the following commands:

```bash
conda create --name tortoise python=3.9 numba inflect
conda activate tortoise
conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia
conda install transformers=4.29.2
git clone https://github.com/neonbjb/tortoise-tts.git
cd tortoise-tts
python setup.py install
```

4. For Windows users who encounter audio-related issues:
```bash
conda install -c conda-forge pysoundfile
```

Sources: [README.md:48-78]()

## 3. Docker Installation

Docker provides an isolated environment with all dependencies pre-configured:

1. Clone the repository:
```bash
git clone https://github.com/neonbjb/tortoise-tts.git
cd tortoise-tts
```

2. Build the Docker image:
```bash
docker build . -t tts
```

3. Run the Docker container:
```bash
docker run --gpus all \
    -e TORTOISE_MODELS_DIR=/models \
    -v /path/to/models:/models \
    -v /path/to/results:/results \
    -v /path/to/.cache/huggingface:/root/.cache/huggingface \
    -v /root:/work \
    -it tts
```

4. Inside the container, you can run Tortoise TTS commands:
```bash
cd app
conda activate tortoise
python tortoise/do_tts.py --output_path /results --preset ultra_fast --voice geralt --text "Your text here"
```

Sources: [README.md:80-110](), [Dockerfile:1-35]()

## 4. Installation on Apple Silicon (M1/M2)

Apple Silicon requires special handling:

1. Create and activate a Python environment:
```bash
python3.10 -m venv .venv
source .venv/bin/activate
```

2. Install required packages and PyTorch nightly build:
```bash
pip install numba inflect psutil
pip install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cpu
pip install transformers
```

3. Clone and install Tortoise TTS:
```bash
git clone https://github.com/neonbjb/tortoise-tts.git
cd tortoise-tts
pip install .
```

**Note:** DeepSpeed is not supported on Apple Silicon. You may need to prepend `PYTORCH_ENABLE_MPS_FALLBACK=1` to commands to ensure compatibility.

Sources: [README.md:112-136]()

## Dependencies

Tortoise TTS relies on several dependencies, which are automatically installed during the installation process:

| Category | Key Dependencies |
|----------|-----------------|
| Core ML | PyTorch, Transformers (4.31.0), Tokenizers |
| Audio Processing | Librosa, Torchaudio, SoundDevice |
| Text Processing | Inflect, Unidecode, Spacy |
| Optimization | DeepSpeed, Numba, Rotary Embedding |
| Utilities | Tqdm, Pydantic, Psutil |

Sources: [requirements.txt:1-27](), [setup.py:21-33]()

## Model and Data Management

```mermaid
flowchart LR
    Install["Installation"] --> |"Automatic\ndownload"| Models["Model Checkpoints"]
    Install --> |"Included\nin package"| SampleVoices["Sample Voices"]
    
    subgraph "Disk Storage"
        Models
        SampleVoices
        CustomVoices["Custom Voice Samples"]
    end
    
    subgraph "Runtime Components"
        API["TextToSpeech API"]
        ARModel["Autoregressive Model"]
        DiffModel["Diffusion Model"]
        Vocoder["HiFiGAN Vocoder"]
    end
    
    Models --> ARModel
    Models --> DiffModel
    Models --> Vocoder
    
    SampleVoices --> API
    CustomVoices --> API
    
    API --> ARModel
    API --> DiffModel
    API --> Vocoder
```

### Default Model Location

By default, model checkpoints are downloaded to the following locations:

- Windows: `%USERPROFILE%\.cache\tortoise\models`
- Linux/macOS: `~/.cache/tortoise/models`

You can override this location by setting the `TORTOISE_MODELS_DIR` environment variable.

### Voice Samples

Sample voices are included in the package at `tortoise/voices/`. You can add your own custom voices to this directory or specify paths to voice samples when using the API.

Sources: [MANIFEST.in:1-3](), [tortoise/tts_stream.py:7-10]()

## Testing Your Installation

After installation, verify that Tortoise TTS is working correctly by generating a simple audio sample:

```bash
# Activate your environment if using conda
conda activate tortoise

# Generate a sample audio using a random voice
python -m tortoise.do_tts --text "This is a test of Tortoise TTS" --voice random --preset fast
```

If the command executes without errors and produces audio output, your installation is successful.

Sources: [README.md:137-142]()

## Performance Optimization Options

Tortoise TTS provides several optimization options that can be enabled during setup:

1. **DeepSpeed**: Accelerates model parallelism
   ```python
   tts = api.TextToSpeech(use_deepspeed=True)
   ```

2. **KV Cache**: Improves inference speed
   ```python
   tts = api.TextToSpeech(kv_cache=True)
   ```

3. **Half Precision**: Reduces memory usage
   ```python
   tts = api.TextToSpeech(half=True)
   ```

You can combine these options for maximum performance:
```python
tts = api.TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
```

Sources: [README.md:183-212](), [tortoise/tts_stream.py:34-36]()

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| CUDA errors | Ensure you have a compatible NVIDIA GPU and correct CUDA version |
| Audio playback issues on Windows | Install pysoundfile: `conda install -c conda-forge pysoundfile` |
| "ModuleNotFoundError" | Ensure you're in the correct environment: `conda activate tortoise` |
| Memory errors | Try half precision: `--half True` or reduce batch size |
| Slow generation | Enable optimizations: DeepSpeed, KV cache, half precision |
| Apple Silicon errors | Use `PYTORCH_ENABLE_MPS_FALLBACK=1` before commands |

Sources: [README.md:76-78](), [README.md:133-134]()

## Next Steps

After successfully installing Tortoise TTS, you can:

1. Generate single phrases using the `do_tts.py` script (see [Single Phrase Generation](#3.1))
2. Process longer texts with `read.py` (see [Long-form Text Reading](#3.2))
3. Use the API programmatically in your own Python code (see [API Reference](#4))
4. Experiment with different voice samples (see [Voice System](#5))

Sources: [README.md:137-169](), [README.md:174-212]()

---

