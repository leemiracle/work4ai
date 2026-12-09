<!-- source: DeepWiki mcp.deepwiki.com · repo haoheliu/voicefixer · page 4 Interfaces · fetched 2026-12-09 -->

# Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bin/voicefixer](bin/voicefixer)
- [test/streamlit.py](test/streamlit.py)
- [voicefixer/__main__.py](voicefixer/__main__.py)

</details>



This document describes the various interfaces available for interacting with the VoiceFixer system. VoiceFixer offers multiple ways to access its audio restoration capabilities, catering to different user needs and technical environments. This page focuses on how to use each interface rather than the underlying restoration algorithms. For details about the core architecture and processing pipeline, see [Architecture](#2) and [Core Components](#3).

## Interface Overview

VoiceFixer provides four primary interfaces:

1. Command Line Interface (CLI) - for batch processing and script integration
2. Python API - for programmatic use within Python applications
3. Streamlit Web UI - for interactive use through a browser
4. Docker Interface - for containerized deployment

The following diagram illustrates how these interfaces connect to the core VoiceFixer functionality:

```mermaid
graph TD
    User(["User"]) --> Interfaces
    
    subgraph "Interfaces"
        CLI["Command Line Interface"]
        PythonAPI["Python API"]
        WebUI["Streamlit Web UI"]
        DockerCont["Docker Container"]
    end
    
    CLI --> Core
    PythonAPI --> Core
    WebUI --> Core
    DockerCont --> Core
    
    subgraph "Core"
        VF["VoiceFixer Class"]
        VF --> Processor["Audio Processing"]
        VF --> Vocoder["Neural Vocoder"]
    end
    
    Processor --> Output["Restored Audio"]
    Vocoder --> Output
```

Sources: [README.md:42-196](). [voicefixer/__main__.py:1-219]()

## Command Line Interface

The Command Line Interface (CLI) provides a straightforward way to process audio files using VoiceFixer. It supports processing individual files or entire directories of audio files.

### Installation

To use the CLI, first install VoiceFixer via pip:

```bash
pip install git+https://github.com/haoheliu/voicefixer.git
```

### Command Structure and Arguments

The CLI is implemented as a shell command `voicefixer` with the following structure:

```mermaid
flowchart TD
    VF["voicefixer command"] --> Input["Input Specification"]
    VF --> Options["Processing Options"]
    
    subgraph "Input Specification"
        SingleFile["Single File Mode"]
        Folder["Batch Processing Mode"]
        
        SingleFile --> infile["--infile/-i\nInput file path"]
        SingleFile --> outfile["--outfile/-o\nOutput file path"]
        
        Folder --> infolder["--infolder/-ifdr\nInput folder path"]
        Folder --> outfolder["--outfolder/-ofdr\nOutput folder path"]
    end
    
    subgraph "Processing Options"
        mode["--mode\n0, 1, 2, or all"]
        cuda["--disable-cuda\nDisable GPU"]
        silent["--silent\nSuppress messages"]
        weights["--weight_prepare\nOnly download weights"]
    end
```

The key arguments include:

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--infile` | `-i` | Path to input audio file | - |
| `--outfile` | `-o` | Path for output file | "outfile.wav" |
| `--infolder` | `-ifdr` | Input folder for batch processing | - |
| `--outfolder` | `-ofdr` | Output folder for batch processing | "outfolder" |
| `--mode` | - | Processing mode (0, 1, 2, or all) | "0" |
| `--disable-cuda` | - | Disable GPU acceleration | False |
| `--silent` | - | Suppress output messages | False |
| `--weight_prepare` | - | Only download weights | False |

Sources: [voicefixer/__main__.py:69-126](), [README.md:52-91]()

### Processing Modes

VoiceFixer provides three processing modes:

| Mode | Description |
|------|-------------|
| `0` | Original Model (default) |
| `1` | Add preprocessing module (remove higher frequencies) |
| `2` | Train mode (might work on seriously degraded real speech) |
| `all` | Run all modes - will output 1 wav file for each supported mode |

Sources: [README.md:43-50]()

### Example Usage

Basic file processing:
```bash
voicefixer --infile input.wav --outfile output.wav
```

Specifying a processing mode:
```bash
voicefixer --infile input.wav --outfile output.wav --mode 1
```

Processing all files in a folder:
```bash
voicefixer --infolder /path/to/input --outfolder /path/to/output
```

Running all processing modes:
```bash
voicefixer --infile input.wav --outfile output.wav --mode all
```

Sources: [README.md:59-82](), [voicefixer/__main__.py:147-212]()

### CLI Processing Flow

```mermaid
flowchart LR
    Input["Input File"] -->|"parse arguments"| Parse["Argument Parser"]
    Parse -->|"initialize"| VF["VoiceFixer()"]
    VF -->|"process file(s)"| Mode{"Mode Selection"}
    Mode -->|"mode 0, 1, or 2"| Process["Process with selected mode"]
    Mode -->|"mode all"| ProcessAll["Process with all 3 modes"]
    Process --> Output["Output File(s)"]
    ProcessAll --> Output
```

Sources: [voicefixer/__main__.py:69-216]()

## Python API

The Python API allows developers to integrate VoiceFixer directly into their Python applications.

### Installation

```bash
pip install voicefixer
```

### Key Components

The API consists of two main classes:

```mermaid
classDiagram
    class VoiceFixer {
        +restore(input, output, cuda, mode, vocoder_func)
        +restore_inmem(wav_10k, cuda, mode, vocoder_func)
        -_load_wav(path, sample_rate, threshold)
        -_pre(model, input, cuda)
        +remove_higher_frequency(wav, ratio)
    }
    
    class Vocoder {
        +sample_rate
        +forward(mel, cuda)
        +oracle(fpath, out_path, cuda)
        -_load_pretrain(pth)
    }
    
    VoiceFixer ..> Vocoder : uses
```

Sources: [README.md:129-188]()

### VoiceFixer Class

The `VoiceFixer` class is the main entry point for audio restoration:

| Method | Description |
|--------|-------------|
| `restore(input, output, cuda, mode, vocoder_func)` | Processes an audio file and saves results |
| `restore_inmem(wav_10k, cuda, mode, vocoder_func)` | Processes in-memory audio data and returns results |
| `remove_higher_frequency(wav, ratio)` | Utility to remove higher frequencies from audio |

#### Example Usage:

```python
from voicefixer import VoiceFixer

# Initialize
voicefixer = VoiceFixer()

# Process a file
voicefixer.restore(
    input="input.wav",     # Input file path
    output="output.wav",   # Output file path
    cuda=True,            # Use GPU if available
    mode=0                # Processing mode
)
```

### Vocoder Class

The `Vocoder` class handles the conversion between mel spectrograms and audio:

| Method | Description |
|--------|-------------|
| `forward(mel, cuda)` | Converts mel spectrogram to audio |
| `oracle(fpath, out_path, cuda)` | Processes a file through the vocoder |

#### Example Usage:

```python
from voicefixer.vocoder import Vocoder

# Initialize a vocoder
vocoder = Vocoder(sample_rate=44100)

# Process a file through the vocoder
vocoder.oracle(
    fpath="input.wav",     # Input file
    out_path="output.wav", # Output file
    cuda=True              # Use GPU if available
)
```

### Custom Vocoder Integration

VoiceFixer supports using custom vocoders through the `vocoder_func` parameter:

```python
def convert_mel_to_wav(mel):
    """
    :param mel: [batchsize, 1, t-steps, n_mel]
    :return: [batchsize, 1, samples]
    """
    # Your custom vocoder implementation
    return wav

voicefixer.restore(
    input="input.wav",
    output="output.wav",
    cuda=True,
    mode=0,
    vocoder_func=convert_mel_to_wav
)
```

Sources: [README.md:230-253]()

## Streamlit Web UI

The Streamlit Web UI provides a user-friendly browser interface for VoiceFixer.

### Setup and Launching

First, clone the repository and install dependencies:

```bash
git clone https://github.com/haoheliu/voicefixer.git
cd voicefixer
```

Then, launch the Streamlit application:

```bash
streamlit run test/streamlit.py
```

Note: For Windows users, ensure you have [WGET](https://eternallybored.org/misc/wget) installed and added to the system path.

### Features and Usage

```mermaid
flowchart TD
    Upload["Upload WAV file"] --> Process["Process Audio"]
    Process --> Select["Select Processing Mode\n(0, 1, or 2)"]
    Select --> GPU{"GPU Available?"}
    GPU -->|"Yes"| ChooseGPU["Select GPU/CPU"]
    GPU -->|"No"| CPU["Process on CPU"]
    ChooseGPU --> Run["Run Processing"]
    CPU --> Run
    Run --> Results["Display Results\n- Original Audio\n- Processed Audio\n- Processing Time"]
```

The web interface allows users to:
1. Upload a WAV audio file
2. Select a processing mode (0, 1, or 2)
3. Choose whether to use GPU acceleration (if available)
4. Process the file and listen to the results directly in the browser

Sources: [README.md:94-128](), [test/streamlit.py:1-69]()

## Docker Interface

The Docker interface provides a containerized environment for running VoiceFixer.

### Building the Docker Image

```bash
# Clone the repository
git clone https://github.com/haoheliu/voicefixer.git
cd voicefixer

# Build the Docker image
docker build -t voicefixer:cpu .
```

For Linux and macOS users, a wrapper script is available:
```bash
./docker-build-local.sh
```

### Running VoiceFixer in Docker

The basic command structure for running VoiceFixer in Docker is:

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu [arguments]
```

Where `[arguments]` are the same arguments you would pass to the CLI.

For Linux and macOS users, a wrapper script is available:
```bash
./run.sh [arguments]
```

### Example

```bash
docker run --rm -v "$(pwd)/data:/opt/voicefixer/data" voicefixer:cpu --infile data/my-input.wav --outfile data/my-output.wav --mode all
```

Sources: [README.md:192-226]()

## Interface Selection Guide

The following table can help you choose the most appropriate interface for your needs:

| Interface | Best For | Requirements | Advantages |
|-----------|----------|--------------|------------|
| Command Line | Batch processing, script integration | Python environment | Simple, scriptable |
| Python API | Integration with other Python code | Python environment | Flexible, programmable |
| Streamlit UI | Casual users, testing | Python environment, web browser | User-friendly, visual |
| Docker | Deployment, isolation | Docker | Consistent environment, no dependency conflicts |

Sources: [README.md:42-226]()

---

