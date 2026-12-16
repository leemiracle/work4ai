<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla/TTS · page 4 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.compute](.compute)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [requirements_tests.txt](requirements_tests.txt)
- [setup.py](setup.py)
- [tests/inputs/server_config.json](tests/inputs/server_config.json)
- [tests/test_server_package.sh](tests/test_server_package.sh)

</details>



This page provides detailed instructions for installing and setting up Mozilla TTS. It covers the various installation methods, prerequisites, and configuration steps needed to get both the command-line interface and server components working properly. For information about using the command-line interface after installation, see [Command-Line Interface](#4.1). For details about the server API, see [Server API](#4.2).

## Prerequisites

Before installing Mozilla TTS, ensure your system meets the following requirements:

### System Requirements

- **Operating System**: Linux (primary support), macOS, or Windows
- **Python Version**: 3.6.0 to 3.8.x (Python 3.9+ is not currently supported)
- **System Dependencies**: Some features require external tools:
  - `espeak`: Required for phonemizer
  - `sox`: Used for audio processing
  - `ffmpeg`: Used for audio file conversion

### Hardware Requirements

- **CPU**: Any modern multi-core CPU
- **RAM**: Minimum 4GB (8GB+ recommended for training)
- **GPU**: Optional but recommended for training and faster inference
  - CUDA-compatible GPU with at least 4GB VRAM for training
  - Inference can run on CPU at acceptable speeds

Sources: [.compute:2-6](), [setup.py:124]()

## Installation Methods

Mozilla TTS can be installed using multiple methods depending on your needs.

### Installing with pip

The simplest way to install Mozilla TTS is directly from PyPI:

```bash
pip install TTS
```

### Installing from Source

For the latest development version or if you need to modify the code:

```bash
# Clone the repository
git clone https://github.com/mozilla/TTS
cd TTS

# Install the package
pip install -e .
```

This will install TTS in development mode, allowing you to modify the code while still using it as an installed package.

### Installing with Additional Dependencies

If you plan to run the tests or need additional development tools:

```bash
pip install -e ".[dev,test]"
```

Sources: [setup.py:95-150](), [requirements.txt:1-25]()

## Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckPrereq["Check Prerequisites"]
    CheckPrereq --> InstallSystem["Install System Dependencies"]
    InstallSystem --> CheckPython["Verify Python Version"]
    CheckPython --> ChooseMethod["Choose Installation Method"]
    
    ChooseMethod --> PipInstall["Install via pip"]
    ChooseMethod --> SourceInstall["Install from Source"]
    
    PipInstall --> Pip["pip install TTS"]
    SourceInstall --> Clone["git clone repository"]
    Clone --> Setup["pip install -e ."]
    
    Pip --> VerifyInstall["Verify Installation"]
    Setup --> VerifyInstall
    
    VerifyInstall --> CLITest["Test CLI\ntts --list_models"]
    VerifyInstall --> DownloadModels["Download Models"]
    
    CLITest --> End["Installation Complete"]
    DownloadModels --> End
```

Sources: [setup.py:95-150](), [requirements.txt:1-25]()

## Post-Installation Setup

After installing Mozilla TTS, you'll need to set up models to use the system.

### Verifying Installation

Verify that the installation was successful by checking the available command-line tools:

```bash
# Should display TTS command help
tts --help

# List available pre-trained models
tts --list_models
```

### Downloading Models

Mozilla TTS requires both a text-to-spectrogram model and a vocoder model to generate speech. You can download pre-trained models using the CLI:

```bash
# Download a TTS model
tts --download_model tts_models/en/ljspeech/tacotron2-DDC

# Download a vocoder model
tts --download_model vocoder_models/en/ljspeech/multiband-melgan
```

These will be stored in a platform-specific directory:
- Linux: `~/.local/share/tts`
- macOS: `~/Library/Application Support/tts`
- Windows: `C:\Users\<USERNAME>\AppData\Local\tts`

Sources: [setup.py:125-129]()

## System Components

```mermaid
flowchart TB
    subgraph "Installation Components"
        Package["TTS Python Package"] --> CLI["Command-Line Interface\n(tts)"]
        Package --> ServerAPI["Server API\n(tts-server)"]
        Package --> PythonAPI["Python API"]
    end
    
    subgraph "Model Files"
        ModelsDir["Models Directory"] --> TTSModels["TTS Models\n(.pth.tar files)"]
        ModelsDir --> VocoderModels["Vocoder Models\n(.pth.tar files)"]
        ModelsDir --> Configs["Model Configs\n(.json files)"]
    end
    
    CLI --> Synthesizer["TTS.synthesizer.Synthesizer"]
    ServerAPI --> Synthesizer
    PythonAPI --> Synthesizer
    
    Synthesizer --> TTSModels
    Synthesizer --> VocoderModels
    Synthesizer --> Configs
    
    style Package fill:white,stroke:black
    style Synthesizer fill:white,stroke:black
```

Sources: [setup.py:95-150](), [setup.py:125-129]()

## Server Setup

Mozilla TTS includes a web server that provides a REST API and a simple web interface for synthesizing speech.

### Server Configuration

Create a server configuration file (e.g., `server_config.json`):

```json
{
    "tts_checkpoint": "path/to/tts/model.pth.tar",
    "tts_config": "path/to/tts/config.json",
    "tts_speakers": null,
    "vocoder_checkpoint": "path/to/vocoder/model.pth.tar",
    "vocoder_config": "path/to/vocoder/config.json",
    "port": 5002,
    "use_cuda": false,
    "debug": false
}
```

Alternatively, you can use pretrained models without specifying paths:

```json
{
    "model_name": "tts_models/en/ljspeech/tacotron2-DDC",
    "vocoder_name": "vocoder_models/en/ljspeech/multiband-melgan",
    "port": 5002,
    "use_cuda": false,
    "debug": false
}
```

### Running the Server

Start the server using the following command:

```bash
# With config file
tts-server --config_path server_config.json

# Or directly specifying models
tts-server --model_name tts_models/en/ljspeech/tacotron2-DDC --vocoder_name vocoder_models/en/ljspeech/multiband-melgan
```

By default, the server runs on port 5002 and can be accessed at `http://localhost:5002`.

Sources: [tests/inputs/server_config.json:1-14](), [setup.py:128](), [tests/test_server_package.sh:20-22]()

## Server Architecture

```mermaid
flowchart LR
    subgraph "Client Side"
        WebBrowser["Web Browser"] --> RESTClient["REST Client"]
        RESTClient --> ServerAPI["Server API\nhttp://localhost:5002"]
    end
    
    subgraph "Server Side"
        ServerAPI --> Flask["Flask Application\n(tts-server)"]
        Flask --> APIRoutes["API Routes\n/api/tts"]
        Flask --> WebInterface["Web Interface\n/"]
        
        APIRoutes --> SynthController["Synthesizer Controller"]
        WebInterface --> SynthController
        
        SynthController --> TTSInstance["TTS.synthesizer.Synthesizer"]
        TTSInstance --> TTSModel["TTS Model\n(Tacotron2, Glow-TTS, etc.)"]
        TTSInstance --> VocInstance["Vocoder Model\n(MelGAN, WaveRNN, etc.)"]
    end
    
    TTSModel --> Mel["Mel Spectrograms"]
    Mel --> VocInstance
    VocInstance --> Audio["Audio Output"]
    Audio --> ServerAPI
    
    style Flask fill:white,stroke:black
    style TTSInstance fill:white,stroke:black
```

Sources: [tests/inputs/server_config.json:1-14](), [tests/test_server_package.sh:20-32]()

## Creating a Self-Contained Package

For deployment, you can create a wheel package that includes embedded models:

```bash
python setup.py bdist_wheel --checkpoint path/to/model.pth.tar --model_config path/to/config.json
```

This will create a wheel file in the `dist/` directory that includes the specified model and config files, making it simple to deploy the TTS service in new environments.

Sources: [setup.py:71-82](), [tests/test_server_package.sh:9-10]()

## Troubleshooting

### Common Issues

1. **Missing system dependencies**:
   - Error: `ImportError: No module named 'soundfile._soundfile'`
   - Solution: Install libsndfile using your system's package manager

2. **CUDA compatibility issues**:
   - Error: `RuntimeError: CUDA error: no kernel image is available for execution on the device`
   - Solution: Ensure you have the correct CUDA version matching your PyTorch installation

3. **Phonemizer errors**:
   - Error: `RuntimeError: Phonemizer backend 'espeak' is not installed on your system`
   - Solution: Install espeak using your system's package manager

4. **Version conflicts**:
   - Error: Various dependency conflicts
   - Solution: Consider using a virtual environment to isolate the TTS installation

### Platform-Specific Notes

#### Windows

- You may need to install Visual C++ Build Tools for some dependencies
- CUDA support requires matching NVIDIA drivers and CUDA toolkit

#### macOS

- Use Homebrew to install system dependencies: `brew install espeak ffmpeg sox`
- Apple Silicon (M1/M2) users may experience compatibility issues with some dependencies

#### Linux

- Use your distribution's package manager to install dependencies:
  ```bash
  # Ubuntu/Debian
  sudo apt-get install -y espeak ffmpeg sox libsndfile1
  ```

Sources: [.compute:2-6](), [requirements.txt:1-25]()

---

