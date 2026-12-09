# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [paper.bib](paper.bib)
- [paper.md](paper.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive introduction to Spleeter, a music source separation library developed by Deezer Research. Spleeter enables the isolation of individual components (stems) from mixed audio tracks using state-of-the-art deep learning techniques. For detailed installation instructions, see [Installation and Setup](#1.1), or for usage information, refer to the [Command Line Interface](#1.2) and [Python API](#1.3) pages.

Sources: [README.md:10-13](), [pyproject.toml:2-8]()

## What is Spleeter?

Spleeter is an open-source audio source separation tool that uses pre-trained neural network models to separate music recordings into isolated components. It allows users to extract stems such as vocals, drums, bass, and other instruments from mixed audio files. Developed by Deezer, it combines high-quality separation with exceptional processing speed, making it suitable for both research and production environments.

The library offers pre-trained models for:
- **2-stem separation**: vocals and accompaniment
- **4-stem separation**: vocals, drums, bass, and other
- **5-stem separation**: vocals, drums, bass, piano, and other

These models achieve performance comparable to state-of-the-art approaches while being significantly faster, capable of processing audio at up to 100x real-time speed on GPU.

Sources: [README.md:14-18](), [paper.md:27-34]()

## Key Features

| Feature | Description |
|---------|-------------|
| **Multiple Stem Separation** | Separate audio into 2, 4, or 5 stems with a single command |
| **High Performance** | State-of-the-art separation quality on the musdb18 benchmark |
| **Exceptional Speed** | Process audio up to 100x faster than real-time on GPU |
| **Easy to Use** | Simple command-line interface and Python API |
| **Pre-trained Models** | Ready-to-use models with no need for training |
| **Customizable** | Support for training custom models or fine-tuning existing ones |
| **Platform Support** | Available as Python package, conda recipe, and Docker container |

Sources: [README.md:19-37](), [paper.md:36-42](), [pyproject.toml:47-58]()

## System Architecture

### High-Level Architecture Diagram

```mermaid
flowchart TD
    User["User"] -->|"Uses"| CLI["Command Line Interface"]
    User -->|"Uses"| PythonAPI["Python API"]
    User -->|"Uses"| Docker["Docker Container"]
    
    CLI -->|"Invokes"| Separator["Separator"]
    PythonAPI -->|"Uses"| Separator
    Docker -->|"Runs"| CLI
    
    Separator -->|"Uses"| AudioAdapter["AudioAdapter"]
    Separator -->|"Uses"| ModelProvider["ModelProvider"]
    Separator -->|"Uses"| TFEstimator["TensorFlow Estimator"]
    
    AudioAdapter -->|"Default"| FFMPEGAdapter["FFMPEGAdapter"]
    ModelProvider -->|"Default"| GithubModelProvider["GithubModelProvider"]
    
    GithubModelProvider -->|"Downloads"| PretrainedModels["Pre-trained Models"]
    
    TFEstimator -->|"Uses"| UNet["U-Net Model"]
    
    Separator -->|"Creates"| SeparatedSources["Separated Audio Sources"]
    
    subgraph "Core Components"
        Separator
        AudioAdapter
        ModelProvider
        TFEstimator
    end
    
    subgraph "Model Architecture"
        UNet
    end
```

The architecture follows a modular design with clear separation of concerns. The central `Separator` class orchestrates the separation process, relying on several key components:

- **AudioAdapter**: Handles audio I/O operations (default implementation uses FFMPEG)
- **ModelProvider**: Manages model retrieval and loading (default implementation downloads from GitHub)
- **TensorFlow Estimator**: Performs the actual source separation using neural networks

Sources: [README.md:21-23](), [paper.md:44-54]()

### Audio Processing Pipeline

```mermaid
flowchart LR
    Input["Input Audio File"] --> AudioAdapter["AudioAdapter"]
    AudioAdapter -->|"Load"| Waveform["Audio Waveform"]
    Waveform --> STFT["STFT"]
    STFT -->|"Compute"| Spectrogram["Spectrogram"]
    Spectrogram --> Model["U-Net Model"]
    Model -->|"Generate"| Masks["Source Masks"]
    
    STFT --> MaskedSTFT["Masked STFT"]
    Masks --> MaskedSTFT
    
    MaskedSTFT -->|"Optional"| MWF["Multi-channel Wiener Filter"]
    MaskedSTFT -->|"Direct"| ISTFT["Inverse STFT"]
    MWF --> ISTFT
    
    ISTFT --> OutputWaveforms["Output Waveforms"]
    OutputWaveforms --> AudioAdapter
    AudioAdapter -->|"Save"| OutputFiles["Output Audio Files"]
```

The audio processing pipeline transforms input audio through several stages:
1. The audio file is loaded and converted to waveform
2. Short-Time Fourier Transform (STFT) is applied to obtain the spectrogram
3. The neural network model generates source masks for each stem
4. Masks are applied to the spectrogram
5. Optional Multi-channel Wiener Filtering may be applied
6. Inverse STFT transforms the processed spectrogram back to waveforms
7. Waveforms are saved as separate audio files for each stem

Sources: [paper.md:51-54](), [paper.md:62-64]()

## Pre-trained Models

Spleeter provides three pre-trained models with different separation capabilities:

```mermaid
graph TD
    Spleeter["Spleeter"] --> Models["Pre-trained Models"]
    
    Models --> TwoStem["2 Stems"]
    Models --> FourStem["4 Stems"]
    Models --> FiveStem["5 Stems"]
    
    TwoStem --> Vocals1["Vocals"]
    TwoStem --> Accompaniment["Accompaniment"]
    
    FourStem --> Vocals2["Vocals"]
    FourStem --> Drums["Drums"]
    FourStem --> Bass["Bass"]
    FourStem --> Other1["Other"]
    
    FiveStem --> Vocals3["Vocals"]
    FiveStem --> Drums2["Drums"]
    FiveStem --> Bass2["Bass"]
    FiveStem --> Piano["Piano"]
    FiveStem --> Other2["Other"]
    
    Spleeter --> ProcessingOptions["Processing Options"]
    ProcessingOptions --> MWF["Multi-channel Wiener Filtering"]
    ProcessingOptions --> GPU["GPU Acceleration"]
    ProcessingOptions --> CPU["CPU Processing"]
```

Each model is a U-net architecture trained on Deezer's internal datasets, optimized for different separation tasks:

- **2-stems model**: Separates vocals from accompaniment, useful for karaoke applications or vocal analysis
- **4-stems model**: Provides more detailed separation including drums and bass, suitable for remixing or music analysis
- **5-stems model**: Adds piano separation, offering the most detailed stem isolation currently available

These models are automatically downloaded when first used and cached locally for future use.

Sources: [README.md:14-18](), [paper.md:46-52]()

## Performance and Speed

Spleeter achieves competitive performance compared to other state-of-the-art source separation tools while offering significantly faster processing speeds. On the benchmark musdb18 dataset, Spleeter achieves comparable Signal to Distortion Ratio (SDR) scores to other leading solutions.

Speed-wise, Spleeter can process audio approximately 100 times faster than real-time when running on GPU hardware. This makes it particularly valuable for batch processing large music collections or for integration into production workflows where processing time is critical.

For example, Spleeter can separate the entire musdb18 test dataset (approximately 3.5 hours of audio) into 4 stems in under 2 minutes on a modern GPU.

Sources: [README.md:19](), [paper.md:57-64]()

## Distribution and Installation Options

Spleeter is available through multiple distribution channels to accommodate different user preferences and environments:

```mermaid
graph TD
    Spleeter["Spleeter"] --> Distribution["Distribution Methods"]
    
    Distribution --> PyPI["PyPI Package"]
    Distribution --> Conda["Conda Package"]
    Distribution --> Docker["Docker Images"]
    
    Docker --> CPUImage["CPU Image"]
    Docker --> GPUImage["GPU Image"]
    
    Spleeter --> Requirements["Requirements"]
    Requirements --> Python["Python ≥3.8, <3.12"]
    Requirements --> FFmpeg["FFmpeg"]
    Requirements --> TensorFlow["TensorFlow"]
```

The recommended installation method is via pip:

```
pip install spleeter
```

For detailed installation instructions including Docker and conda options, please refer to the [Installation and Setup](#1.1) page.

Sources: [README.md:50-57](), [pyproject.toml:47-58](), [paper.md:87-89]()

## Quick Usage Examples

### Command Line Interface

Separate a song into two stems (vocals and accompaniment):

```bash
spleeter separate -p spleeter:2stems -o output audio_example.mp3
```

### Python API

```python
from spleeter.separator import Separator

# Load the 4-stems separator
separator = Separator('spleeter:4stems')

# Separate the audio file
separator.separate_to_file('audio_example.mp3', 'output')
```

For more detailed usage examples, see the [Command Line Interface](#1.2) and [Python API](#1.3) pages.

Sources: [README.md:58-61](), [README.md:21-23]()

## Applications and Use Cases

Spleeter can be valuable for various applications, including:

- **Music research**: Isolating specific instruments for analysis
- **Music remixing**: Creating remixes by manipulating individual stems
- **Audio enhancement**: Improving specific elements of a recording
- **Dataset creation**: Generating training data for other music information retrieval tasks
- **Feature extraction**: Computing features on isolated stems for improved ML model performance

Several commercial audio software products have incorporated Spleeter's technology for stem separation features, including iZotope RX 8, SpectralLayers 7, Acoustica 7, and VirtualDJ.

Sources: [README.md:25-39](), [paper.md:36-42]()

## Limitations and Considerations

While Spleeter provides state-of-the-art separation quality, users should be aware of certain limitations:

- Separation quality varies depending on the complexity of the mix and recording quality
- The pre-trained models cannot be modified without retraining
- Processing requires temporary storage for spectrogram data
- Copyright considerations apply when processing copyrighted material

Sources: [README.md:115-118]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docker/conda-entrypoint.sh](docker/conda-entrypoint.sh)
- [docker/spleeter-conda.dockerfile](docker/spleeter-conda.dockerfile)
- [docker/spleeter.dockerfile](docker/spleeter.dockerfile)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page guides you through installing Spleeter, Deezer's audio source separation library, and setting up your environment for audio processing. This document focuses on getting the software installed and ready to use. For information on using the command line interface, see [Command Line Interface](#1.2). For details on using Spleeter as a Python library, see [Python API](#1.3).

## System Requirements

Before installing Spleeter, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Python      | Python 3.8, 3.9, 3.10, or 3.11 |
| Operating System | Windows, macOS, or Linux |
| Dependencies | FFmpeg and libsndfile |
| Storage     | ~150MB for each separation model you use |
| RAM         | 4GB minimum (8GB+ recommended) |
| GPU (optional) | CUDA-compatible NVIDIA GPU for faster processing |

Sources: [pyproject.toml:47-58](), [README.md:50-57]()

## Installation Methods

Spleeter can be installed through several methods, depending on your preferences and requirements:

```mermaid
flowchart TD
    A["Installation Methods"]
    A --> B["pip install"]
    A --> C["conda install"]
    A --> D["Docker"]
    
    B --> B1["Standard Installation: 
    pip install spleeter"]
    B --> B2["Development Installation:
    git clone + poetry install"]
    
    C --> C1["conda install -c deezer-research spleeter"]
    
    D --> D1["Standard Image:
    docker pull deezer/spleeter"]
    D --> D2["Model-specific Images:
    deezer/spleeter:2stems, etc."]
    
    B1 -.-> E["Dependencies"]
    C1 -.-> E
    E --> E1["ffmpeg-python"]
    E --> E2["tensorflow 2.12.1"]
    E --> E3["numpy"]
    E --> E4["httpx"]
    E --> E5["norbert"]
```

Sources: [pyproject.toml:47-58](), [README.md:50-67](), [CHANGELOG.md:1-12]()

## Standard Pip Installation

The simplest way to install Spleeter is using pip, Python's package manager.

### Prerequisites

First, make sure you have the necessary system dependencies installed:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y ffmpeg libsndfile1

# macOS (using Homebrew)
brew install ffmpeg libsndfile

# Windows
# Install ffmpeg from https://ffmpeg.org/download.html
# Add ffmpeg to your PATH
```

### Installation Command

To install Spleeter:

```bash
pip install spleeter
```

### Verification

To verify your installation, run:

```bash
spleeter --version
```

This should display the current version of Spleeter.

Sources: [README.md:50-60](), [pyproject.toml:1-58]()

## Installation with Conda

Conda provides an alternative installation method, especially useful for managing complex environments.

### Installation Command

```bash
conda install -c conda-forge ffmpeg libsndfile
conda install -c deezer-research spleeter
```

### Note About Conda

While Conda installation is supported, the project's maintainers now recommend using pip for installing Spleeter, as noted in the README: "*Note that we no longer recommend using `conda` for installing spleeter.*"

Sources: [README.md:53-63](), [CHANGELOG.md:21-30]()

## Installation with Docker

Docker allows you to run Spleeter in an isolated container with all dependencies pre-installed.

### Pull the Docker Image

```bash
docker pull deezer/spleeter
```

### Running Spleeter with Docker

To separate an audio file using Docker:

```bash
docker run -v $(pwd):/data deezer/spleeter separate -p spleeter:2stems -o /data/output /data/audio_example.mp3
```

This command:
- Mounts your current directory (`$(pwd)`) to `/data` inside the container
- Processes the file `audio_example.mp3` from your current directory
- Outputs the separated audio to a folder named `output` in your current directory

### Model-Specific Docker Images

Spleeter provides different Docker images for specific models:

```bash
docker pull deezer/spleeter:2stems  # 2-stem separation model
docker pull deezer/spleeter:4stems  # 4-stem separation model
docker pull deezer/spleeter:5stems  # 5-stem separation model
```

Sources: [docker/spleeter.dockerfile:1-14](), [docker/spleeter-conda.dockerfile:1-13](), [README.md:22-23]()

## Docker Container Architecture

The following diagram shows the structure of the Spleeter Docker container:

```mermaid
flowchart TD
    A["Docker Container"]
    A --> B["Base Image: python:3.x or conda"]
    A --> C["Spleeter Package"]
    A --> D["FFmpeg & libsndfile"]
    A --> E["Entrypoint Script"]
    A --> F["Model Path Mount Point (/model)"]
    
    E --> G["spleeter CLI Command"]
    
    subgraph "Volume Mounts"
        H["Host Input Directory"] <--> I["Container /data Directory"]
        J["Host Output Directory"] <--> K["Container Output Directory"]
        L["Model Cache (Optional)"] <--> F
    end
```

Sources: [docker/spleeter.dockerfile:1-14](), [docker/spleeter-conda.dockerfile:1-13](), [docker/conda-entrypoint.sh:1-13]()

## Development Installation

For developers who want to contribute to Spleeter or need the latest features, you can install from source:

```bash
# Clone the repository
git clone https://github.com/deezer/spleeter
cd spleeter

# Install poetry if not already installed
pip install poetry

# Install Spleeter and its dependencies
poetry install

# Verify installation
poetry run spleeter --version
```

Sources: [README.md:71-85](), [pyproject.toml:1-86]()

## Installation Flow

The following diagram shows the installation flow and how components interact at setup time:

```mermaid
sequenceDiagram
    participant User
    participant Package_Manager as "Package Manager (pip/conda)"
    participant Spleeter_Package as "Spleeter Package"
    participant Dependencies as "Dependencies"
    participant Model_Provider as "ModelProvider"
    
    User->>Package_Manager: Install command
    Package_Manager->>Dependencies: Install dependencies
    Package_Manager->>Spleeter_Package: Install spleeter
    
    User->>Spleeter_Package: First run (separation)
    Spleeter_Package->>Model_Provider: Request model
    Model_Provider->>User: Ask for download confirmation
    User->>Model_Provider: Confirm download
    Model_Provider-->>Spleeter_Package: Download model
    Spleeter_Package-->>User: Process audio
```

Sources: [pyproject.toml:47-58](), [README.md:57-66]()

## Troubleshooting

### Windows Users

If the `spleeter` command doesn't work on Windows, use this alternative:

```bash
python -m spleeter separate -p spleeter:2stems -o output audio_example.mp3
```

This issue is known and mentioned in the README.

### Apple M1/M2 Chips

There are known issues with Apple M1/M2 chips, primarily due to TensorFlow compatibility. As a workaround:

1. Create a Conda environment with Python 3.8:
   ```bash
   conda create -n spleeter python=3.8
   conda activate spleeter
   ```

2. Install TensorFlow and Spleeter:
   ```bash
   pip install tensorflow-macos
   pip install spleeter
   ```

### Common Issues

| Issue | Solution |
|-------|----------|
| "Command not found" | Ensure pip installation path is in your PATH |
| Missing dependencies | Install ffmpeg and libsndfile |
| Memory errors | Try using a smaller batch size with `-b` option |
| GPU not detected | Check CUDA installation and TensorFlow GPU compatibility |

Sources: [README.md:120-126](), [README.md:65-66]()

## First Separation Test

After installation, test Spleeter with a sample audio file:

```bash
# Download a sample file if you don't have one
wget https://github.com/deezer/spleeter/raw/master/audio_example.mp3

# Separate vocals from accompaniment
spleeter separate -p spleeter:2stems -o output audio_example.mp3
```

If successful, you'll find two files in the `output/audio_example` directory:
- `vocals.wav`: Contains the isolated vocals
- `accompaniment.wav`: Contains everything except vocals

Sources: [README.md:57-67]()

## Spleeter Dependencies

The following diagram shows the main dependencies that Spleeter relies on:

```mermaid
graph TD
    A["spleeter"] --> B["tensorflow 2.12.1"]
    A --> C["ffmpeg-python"]
    A --> D["httpx"]
    A --> E["typer"]
    A --> F["norbert"]
    A --> G["pandas"]
    A --> H["numpy"]
    
    subgraph "Optional Dependencies"
        A -.-> I["musdb/museval (for evaluation)"]
    end
    
    B --> J["tensorflow-io-gcs-filesystem"]
    
    C --> K["FFmpeg (system dependency)"]
    
    style A stroke-width:2px
    
    classDef essential fill:#fff,stroke:#333,stroke-width:1px
    class B,C,F,H essential
```

Sources: [pyproject.toml:47-58](), [pyproject.toml:70-74]()

The dependencies are defined in the `pyproject.toml` file and are automatically installed when you install Spleeter via pip or poetry.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [spleeter/__main__.py](spleeter/__main__.py)
- [spleeter/options.py](spleeter/options.py)

</details>



This page documents the Command Line Interface (CLI) for Spleeter, which provides direct access to source separation capabilities from a terminal environment. For information about using Spleeter as a Python library, see [Python API](#1.3).

## Overview

The Spleeter CLI enables users to perform three main operations:

1. **Separate** audio files into isolated stems
2. **Train** new separation models 
3. **Evaluate** model performance

```
spleeter {separate|train|evaluate} [options] [arguments]
```

## CLI Architecture

```mermaid
graph TD
    User["User"] -->|"invokes"| CLI["Command Line Interface"]
    CLI -->|"dispatches to"| Commands["Commands"]
    
    subgraph "Commands"
        Separate["separate command"]
        Train["train command"]
        Evaluate["evaluate command"]
    end
    
    Separate -->|"creates"| Separator["Separator class"]
    Train -->|"configures"| Estimator["TensorFlow Estimator"]
    Evaluate -->|"uses"| Museval["musdb evaluation"]
    
    Separator -->|"processes"| AudioFiles["Audio Files"]
    Estimator -->|"trains"| Model["Separation Model"]
    Museval -->|"computes"| Metrics["Evaluation Metrics"]
    
    subgraph "Implementation"
        MainModule["__main__.py"]
        OptionsModule["options.py"]
    end
    
    CLI -->|"defined in"| MainModule
    CLI -->|"options defined in"| OptionsModule
```

Sources: [spleeter/__main__.py:1-48](), [spleeter/options.py:1-17]()

## The `separate` Command

The `separate` command is the most frequently used CLI feature, which processes audio files and splits them into separate instrument stems.

### Usage

```
spleeter separate [options] audio_file1 [audio_file2 ...]
```

### Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--output_path` | `-o` | `/tmp/separated_audio` | Output directory |
| `--params_filename` | `-p` | `spleeter:2stems` | Separation model configuration |
| `--codec` | `-c` | `wav` | Output audio codec |
| `--bitrate` | `-b` | `128k` | Output audio bitrate |
| `--filename_format` | `-f` | `{filename}/{instrument}.{codec}` | Output filename template |
| `--duration` | `-d` | `600.0` | Maximum duration to process (seconds) |
| `--offset` | `-s` | `0.0` | Starting offset for processing (seconds) |
| `--mwf` | | `False` | Whether to use Wiener filtering |
| `--adapter` | `-a` | `spleeter.audio.ffmpeg.FFMPEGProcessAudioAdapter` | Audio adapter |

Sources: [spleeter/__main__.py:109-152](), [spleeter/options.py:18-91]()

### Separation Process Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Separator as "Separator class"
    participant AudioAdapter as "AudioAdapter"
    participant ModelProvider as "ModelProvider"
    
    User->>CLI: spleeter separate audio.mp3
    CLI->>Separator: Separator(params_filename, MWF=mwf)
    CLI->>Separator: separate_to_file(filename, output_path, ...)
    Separator->>AudioAdapter: load(audio.mp3)
    AudioAdapter-->>Separator: waveform, sample_rate
    Separator->>ModelProvider: get_model()
    ModelProvider-->>Separator: model
    Separator->>Separator: separate_tensorflow(waveform)
    Separator->>AudioAdapter: save(separated_sources, output_path)
    AudioAdapter-->>CLI: Success
    CLI-->>User: Completed
```

Sources: [spleeter/__main__.py:110-152]()

### Examples

Basic separation using the 2-stem model (vocals + accompaniment):
```
spleeter separate -p spleeter:2stems -o output_directory audio_file.mp3
```

Separation with 4-stem model and Wiener filtering:
```
spleeter separate -p spleeter:4stems --mwf -o output_directory audio_file.mp3
```

Processing only a portion of an audio file:
```
spleeter separate -p spleeter:5stems -d 30 -s 60 audio_file.mp3
```

Sources: [README.md:52-61]()

## The `train` Command

The `train` command allows users to train custom source separation models using their own datasets.

### Usage

```
spleeter train --data /path/to/training/data [options]
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `--adapter` | `spleeter.audio.ffmpeg.FFMPEGProcessAudioAdapter` | Audio adapter to use |
| `--data` | (required) | Directory containing training data |
| `--params_filename` | `spleeter:2stems` | Model parameters configuration |
| `--verbose` | `False` | Enable verbose logging |

Sources: [spleeter/__main__.py:60-106](), [spleeter/options.py:104-116]()

### Training Process

```mermaid
graph TD
    TrainCmd["train command"] -->|"invokes"| LoadConfig["Load Configuration"]
    LoadConfig -->|"creates"| Estimator["TensorFlow Estimator"]
    Estimator -->|"uses"| ModelFn["model_fn"]
    
    TrainCmd -->|"creates"| TrainDs["Training Dataset"]
    TrainCmd -->|"creates"| ValDs["Validation Dataset"]
    
    TrainDs -->|"input to"| TrainSpec["TrainSpec"]
    ValDs -->|"input to"| EvalSpec["EvalSpec"]
    
    TrainSpec -->|"used by"| TrainEval["train_and_evaluate"]
    EvalSpec -->|"used by"| TrainEval
    Estimator -->|"used by"| TrainEval
    
    TrainEval -->|"saves"| ModelDir["Model Directory"]
    TrainEval -->|"writes"| ModelProbe["Model Probe"]
```

Sources: [spleeter/__main__.py:60-106]()

## The `evaluate` Command

The `evaluate` command measures the performance of a separation model using the musDB test dataset.

### Usage

```
spleeter evaluate --mus_dir /path/to/musdb [options]
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `--mus_dir` | (required) | Path to musDB dataset |
| `--output_path` | `/tmp/separated_audio` | Output directory |
| `--params_filename` | `spleeter:2stems` | Model configuration to evaluate |
| `--mwf` | `False` | Whether to use Wiener filtering |
| `--adapter` | `spleeter.audio.ffmpeg.FFMPEGProcessAudioAdapter` | Audio adapter |

Sources: [spleeter/__main__.py:206-261](), [spleeter/options.py:93-102]()

### Evaluation Metrics

The evaluation process calculates standard source separation metrics for each instrument:

| Metric | Description |
|--------|-------------|
| SDR | Source to Distortion Ratio |
| SAR | Source to Artifacts Ratio |
| SIR | Source to Interference Ratio |
| ISR | Image to Spatial Ratio |

Each metric is reported as a median value across all song frames in the dataset.

Sources: [spleeter/__main__.py:155-202]()

### Evaluation Process

```mermaid
graph TD
    EvalCmd["evaluate command"] -->|"processes"| SongMixtures["Song Mixtures"]
    SongMixtures -->|"input to"| SeparateCmd["separate command"]
    
    SeparateCmd -->|"produces"| SeparatedAudio["Separated Audio"]
    SeparatedAudio -->|"compared with"| GroundTruth["Ground Truth"]
    
    GroundTruth -->|"used by"| MusEval["museval.eval_mus_dir()"]
    SeparatedAudio -->|"used by"| MusEval
    
    MusEval -->|"outputs to"| MetricsDir["Metrics Directory"]
    MetricsDir -->|"compiled by"| CompileMetrics["_compile_metrics"]
    
    CompileMetrics -->|"generates"| Results["Evaluation Results"]
```

Sources: [spleeter/__main__.py:206-261]()

## Model Configurations

The `-p/--params_filename` option specifies which separation model to use:

| Value | Stems | Description |
|-------|-------|-------------|
| `spleeter:2stems` | 2 | Vocals + Accompaniment |
| `spleeter:4stems` | 4 | Vocals + Drums + Bass + Other |
| `spleeter:5stems` | 5 | Vocals + Drums + Bass + Piano + Other |

Sources: [README.md:15-17](), [spleeter/options.py:81-86]()

## Output Format Customization

The `-f/--filename_format` option allows customization of output filenames using a template with variables:
- `{filename}`: Original filename without extension
- `{instrument}`: Stem name (vocals, drums, etc.)
- `{codec}`: Audio format extension (wav, mp3, etc.)

For example, a format of `{filename}/{instrument}.{codec}` with a file named `song.mp3` would create files like `song/vocals.wav`, `song/drums.wav`, etc.

Sources: [spleeter/options.py:69-79]()

## Common Troubleshooting

### Windows Command Issues

Windows users may encounter issues with the `spleeter` shortcut command. As a workaround, use:
```
python -m spleeter separate [options] audio_file.mp3
```

Sources: [README.md:124-126]()

### Deprecated Input Option

The `-i/--inputs` option for specifying input files has been deprecated. Instead, provide input files as arguments after all options:

```
# Deprecated:
spleeter separate -i audio_file.mp3 -o output_dir

# Correct usage:
spleeter separate -o output_dir audio_file.mp3
```

Sources: [spleeter/__main__.py:130-136](), [spleeter/options.py:28-30]()

## Versioning

To check the installed Spleeter version:
```
spleeter --version
```

Sources: [spleeter/options.py:119-133]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [CHANGELOG.md](CHANGELOG.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [spleeter/separator.py](spleeter/separator.py)
- [tests/test_eval.py](tests/test_eval.py)
- [tests/test_separator.py](tests/test_separator.py)

</details>



The Python API provides programmatic access to Spleeter's music source separation capabilities. This page documents how to use Spleeter as a Python library in your own applications and scripts. For command-line usage, see [Command Line Interface](#1.2).

## Installation

Before using the Python API, ensure you have Spleeter installed:

```bash
pip install spleeter
```

Sources:
[pyproject.toml:1-85]()

## Core Components

The Python API is centered around the `Separator` class which provides access to all separation capabilities.

```mermaid
graph TD
    User["User Code"] -->|"Uses"| Separator["Separator Class"]
    Separator -->|"Loads/Saves Audio"| AudioAdapter["AudioAdapter Interface"]
    Separator -->|"Gets Models"| ModelProvider["ModelProvider"]
    Separator -->|"Uses"| TFEstimator["TensorFlow Estimator"]
    
    AudioAdapter -->|"Default"| FFMPEGAdapter["FFMPEGProcessAudioAdapter"]
    ModelProvider -->|"Default"| GithubProvider["GithubModelProvider"]
    
    Separator -->|"Methods"| Separate["separate()"]
    Separator -->|"Methods"| SeparateToFile["separate_to_file()"]
```

Sources:
[spleeter/separator.py:73-109]()
[spleeter/separator.py:4-15]()

## Basic Usage

### Creating a Separator Instance

The first step is to create a `Separator` instance with your desired configuration:

```python
from spleeter.separator import Separator

# Create a separator with 2 stems (vocals and accompaniment)
separator = Separator('spleeter:2stems')

# Optional: Enable multi-channel Wiener filtering for improved separation
separator_mwf = Separator('spleeter:2stems', MWF=True)
```

The configuration parameter defines the type of separation to perform:

| Configuration | Description | Output Stems |
|---------------|-------------|--------------|
| spleeter:2stems | Basic vocal/accompaniment separation | vocals, accompaniment |
| spleeter:4stems | Separates into 4 components | vocals, drums, bass, other |
| spleeter:5stems | Separates into 5 components | vocals, drums, bass, piano, other |

Sources:
[spleeter/separator.py:76-106]()
[tests/test_separator.py:25-29]()

### Separating Audio Files

To separate an audio file and save the results:

```python
# Basic usage - saves to default filenames
separator.separate_to_file('input_file.mp3', 'output_directory')

# With custom parameters
separator.separate_to_file(
    'input_file.mp3',
    'output_directory',
    codec='mp3',
    bitrate='320k',
    filename_format='{filename}/{instrument}.{codec}'
)
```

The separation process follows this workflow:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Separator as "Separator"
    participant AudioAdapter as "AudioAdapter"
    participant TFEstimator as "TensorFlow Estimator"
    
    User->>+Separator: "separate_to_file(audio_file, destination)"
    Separator->>+AudioAdapter: "load(audio_file)"
    AudioAdapter-->>-Separator: "waveform, sample_rate"
    
    Separator->>+TFEstimator: "predict(waveform)"
    TFEstimator-->>-Separator: "separated_sources"
    
    Separator->>+AudioAdapter: "save(separated_sources, destination)"
    AudioAdapter-->>-Separator: "success"
    Separator-->>-User: "None"
```

Sources:
[spleeter/separator.py:211-275]()
[tests/test_separator.py:59-68]()

### Working with Waveform Data

If you already have audio data loaded as a numpy array, you can use the `separate` method:

```python
import numpy as np
from spleeter.audio.adapter import AudioAdapter

# Load audio file using AudioAdapter
audio_adapter = AudioAdapter.default()
waveform, sample_rate = audio_adapter.load('input_file.mp3')

# Perform separation
sources = separator.separate(waveform)

# sources is a dictionary containing the separated stems as numpy arrays
vocals = sources['vocals']      # Numpy array of shape (duration, channels)
accompaniment = sources['accompaniment']  # For 2stems configuration
```

Sources:
[spleeter/separator.py:193-209]()
[tests/test_separator.py:39-56]()

## Advanced Usage

### Custom Filename Format

You can customize how output files are named and organized:

```python
separator.separate_to_file(
    'input_file.mp3',
    'output_directory',
    filename_format='{filename}/{instrument}.{codec}'
)
```

The `filename_format` parameter supports the following placeholders:
- `{filename}`: Original filename without extension
- `{instrument}`: Name of the separated stem (vocals, drums, etc.)
- `{codec}`: Output file format (wav, mp3, etc.)
- `{foldername}`: Name of the folder containing the input file

Sources:
[spleeter/separator.py:277-348]()
[tests/test_separator.py:71-84]()

### Available Models and Outputs

The Separator can be configured to use different models for different separation needs:

```mermaid
graph TD
    Separator["Separator"] -->|"Configuration Parameter"| Models["Model Configurations"]
    
    Models -->|"spleeter:2stems"| TwoStem["2 Stems"]
    Models -->|"spleeter:4stems"| FourStem["4 Stems"]
    Models -->|"spleeter:5stems"| FiveStem["5 Stems"]
    
    TwoStem -->|"Returns"| Vocals1["vocals"]
    TwoStem -->|"Returns"| Accompaniment["accompaniment"]
    
    FourStem -->|"Returns"| Vocals2["vocals"]
    FourStem -->|"Returns"| Drums["drums"]
    FourStem -->|"Returns"| Bass["bass"]
    FourStem -->|"Returns"| Other1["other"]
    
    FiveStem -->|"Returns"| Vocals3["vocals"]
    FiveStem -->|"Returns"| Drums2["drums"]
    FiveStem -->|"Returns"| Bass2["bass"]
    FiveStem -->|"Returns"| Piano["piano"]
    FiveStem -->|"Returns"| Other2["other"]
```

Sources:
[tests/test_separator.py:25-29]()

### Selecting Audio Codec and Bitrate

You can specify the output audio format and quality:

```python
separator.separate_to_file(
    'input_file.mp3',
    'output_directory',
    codec='mp3',  # Output format (WAV is default)
    bitrate='320k'  # Bitrate for compressed formats
)
```

Sources:
[spleeter/separator.py:211-256]()

### Asynchronous Processing

For processing multiple files without waiting for each one to complete:

```python
# Start separations without waiting
for file in audio_files:
    separator.separate_to_file(
        file, 
        'output_directory',
        synchronous=False
    )

# Wait for all pending tasks to complete
separator.join()
```

Sources:
[spleeter/separator.py:127-138]()
[spleeter/separator.py:211-256]()

## API Reference

### Separator Class

The central class that handles audio source separation.

```python
Separator(
    params_descriptor: str,
    MWF: bool = False,
    multiprocess: bool = True
)
```

Parameters:
- `params_descriptor`: Model configuration (e.g., "spleeter:2stems")
- `MWF`: Whether to use multi-channel Wiener filtering
- `multiprocess`: Enable multiprocessing for faster separation

Methods:
- `separate(waveform, audio_descriptor='')`: Separates a waveform array
- `separate_to_file(audio_descriptor, destination, ...)`: Separates an audio file and saves the results
- `join(timeout=200)`: Waits for all pending asynchronous tasks to complete

Sources:
[spleeter/separator.py:73-109]()
[spleeter/separator.py:193-209]()
[spleeter/separator.py:211-275]()

### AudioAdapter

Interface for audio I/O operations.

```python
from spleeter.audio.adapter import AudioAdapter

# Get default audio adapter (FFmpeg)
audio_adapter = AudioAdapter.default()

# Load audio file
waveform, sample_rate = audio_adapter.load('audio_file.mp3')

# Save audio data
audio_adapter.save('output.wav', waveform, sample_rate)
```

Sources:
[spleeter/separator.py:259-315]()

## Internal Workflow

The following diagram shows how the Python API components interact during the separation process:

```mermaid
flowchart TD
    subgraph "Initialization"
        User["User Code"] -->|"Creates"| Sep["Separator(params_descriptor)"]
        Sep -->|"Loads"| Config["Configuration"]
        Sep -->|"Initializes"| TF["TensorFlow Graph"]
    end

    subgraph "Audio Processing"
        SepCall["separate() or separate_to_file()"]
        SepCall -->|"1. Loads audio"| AA["AudioAdapter"]
        AA -->|"Returns waveform"| Wave["Waveform Array"]
        Wave -->|"2. Processes"| EstCall["TF Estimator.predict()"]
        EstCall -->|"Returns separated sources"| Sources["Dictionary of Sources"]
        Sources -->|"3. Saves (if separate_to_file)"| AAOut["AudioAdapter.save()"]
        AAOut -->|"Creates"| Files["Output Files"]
    end
    
    Sep -->|"Invokes"| SepCall
```

Sources:
[spleeter/separator.py:166-191]()
[spleeter/separator.py:211-275]()

## Example Code

Here's a complete example showing how to use the Python API for a simple separation task:

```python
from spleeter.separator import Separator
from spleeter.audio.adapter import AudioAdapter

# Create a separator for a 4-stem separation
separator = Separator('spleeter:4stems')

# Method 1: Direct file processing
separator.separate_to_file(
    'path/to/input.mp3',
    'output_directory',
    codec='wav'
)

# Method 2: Manual processing with waveform data
audio_adapter = AudioAdapter.default()
waveform, sample_rate = audio_adapter.load('path/to/input.mp3')

# Perform separation
sources = separator.separate(waveform)

# Access individual stems
vocals = sources['vocals']
drums = sources['drums']
bass = sources['bass']
other = sources['other']

# Save individual stems manually if needed
audio_adapter.save('vocals.wav', vocals, sample_rate)
```

Sources:
[spleeter/separator.py:9-15]()
[tests/test_separator.py:39-56]()

## Performance Considerations

- Enable the `MWF` parameter for higher quality separation at the cost of increased processing time
- Use `multiprocess=True` (default) to take advantage of multi-core processors
- For batch processing, use `synchronous=False` with `join()` at the end
- GPU acceleration is automatically used if TensorFlow detects available GPUs

Sources:
[spleeter/separator.py:73-109]()
[spleeter/separator.py:44-70]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/audio/adapter.py](spleeter/audio/adapter.py)
- [spleeter/audio/spectrogram.py](spleeter/audio/spectrogram.py)
- [spleeter/model/__init__.py](spleeter/model/__init__.py)
- [spleeter/separator.py](spleeter/separator.py)

</details>



This document provides a comprehensive overview of Spleeter's core system architecture, explaining the main components and their interactions within the music source separation pipeline. For information about specific components, see [Separator Component](#2.1), [Audio Adaptation System](#2.2), and [Model Management](#2.3).

## System Overview

Spleeter is built around a modular architecture with clear separation of concerns. The core components work together to transform input audio files into separated instrument stems through a series of processing steps powered by TensorFlow-based neural networks.

```mermaid
graph TD
    subgraph "Core Components"
        S["Separator Class"] --> AA["AudioAdapter Interface"]
        S --> MP["ModelProvider Interface"]
        S --> TFE["TF Estimator"]
        
        TFE --> ESB["EstimatorSpecBuilder"]
        TFE --> IPF["InputProviderFactory"]
        
        MP --> GMP["GithubModelProvider"]
        AA --> FPA["FFMPEGProcessAudioAdapter"]
    end
    
    subgraph "Audio Processing"
        WF["Waveform"] --> STFT["Short-Time Fourier Transform"]
        STFT --> SPEC["Spectrogram"]
        SPEC --> NNM["Neural Network Model"]
        NNM --> MASK["Source Masks"]
        MASK --> ISTFT["Inverse STFT"]
        ISTFT --> SW["Separated Waveforms"]
    end
    
    S --> WF
    S --> SW
```

Sources: [spleeter/separator.py:73-108](), [spleeter/model/__init__.py:89-109](), [spleeter/audio/adapter.py:30-42]()

## Architectural Principles

Spleeter's architecture follows several key design principles:

1. **Modularity**: Components are designed with clear interfaces, enabling easy replacement or extension
2. **Separation of concerns**: Audio I/O, model management, and audio processing are handled by separate components
3. **Flexibility**: The system supports multiple audio formats, separation configurations, and deployment scenarios
4. **Performance**: Processing is optimized to achieve faster-than-real-time separation

## Key Components and Their Relationships

The following diagram illustrates the key classes and their relationships in Spleeter's core architecture:

```mermaid
classDiagram
    class Separator {
        +__init__(params_descriptor, MWF, multiprocess)
        +separate(waveform, audio_descriptor)
        +separate_to_file(audio_descriptor, destination)
        +save_to_file(sources, audio_descriptor, destination)
        -_separate_tensorflow(waveform, audio_descriptor)
        -_get_prediction_generator(data)
    }
    
    class AudioAdapter {
        <<abstract>>
        +load(audio_descriptor, offset, duration, sample_rate)
        +save(path, data, sample_rate, codec, bitrate)
        +default() static
        +get(descriptor) static
    }
    
    class ModelProvider {
        <<abstract>>
        +get(model_directory)
        +default() static
    }
    
    class EstimatorSpecBuilder {
        +__init__(features, params)
        +build_predict_model()
        +build_evaluation_model(labels)
        +build_train_model(labels)
        -_build_model_outputs()
        -_build_loss(labels)
        -_build_optimizer()
    }
    
    Separator --> AudioAdapter : uses
    Separator --> ModelProvider : uses
    Separator --> EstimatorSpecBuilder : creates via model_fn
```

Sources: [spleeter/separator.py:73-348](), [spleeter/model/__init__.py:89-584](), [spleeter/audio/adapter.py:30-200]()

## Separator: The Central Component

The `Separator` class is the central orchestrator of the source separation process. It loads audio data, processes it using TensorFlow models, and saves the separated results.

```mermaid
flowchart TB
    subgraph "Separator Class Initialization"
        Init["__init__(params_descriptor, MWF, multiprocess)"] --> LoadConf["Load configuration"]
        LoadConf --> SetupGraph["Setup TF graph"]
        SetupGraph --> MP["Setup multiprocessing (optional)"]
    end
    
    subgraph "Main Public Methods"
        Separate["separate(waveform, audio_descriptor)"]
        SeparateToFile["separate_to_file(audio_descriptor, destination, ...)"]
        SaveToFile["save_to_file(sources, audio_descriptor, destination, ...)"]
    end
    
    subgraph "Internal Processing"
        SeparateTF["_separate_tensorflow(waveform, audio_descriptor)"]
        GetPredGen["_get_prediction_generator(data)"]
        CreateEst["create_estimator(params, MWF)"]
    end
    
    Separate --> SeparateTF
    SeparateTF --> GetPredGen
    GetPredGen --> CreateEst
    SeparateToFile --> Separate
    SeparateToFile --> SaveToFile
```

Sources: [spleeter/separator.py:73-210](), [spleeter/separator.py:44-70]()

Key aspects of the Separator:

1. **Initialization**: The Separator is initialized with parameters describing the model to use, whether to apply Multi-channel Wiener Filtering (MWF), and whether to enable multiprocessing.

2. **Separation Methods**:
   - `separate(waveform, audio_descriptor)`: Separates audio from a numpy array
   - `separate_to_file(audio_descriptor, destination, ...)`: Loads audio, separates it, and saves results
   - `save_to_file(sources, audio_descriptor, destination, ...)`: Saves already separated sources

3. **TensorFlow Integration**: The Separator creates a TensorFlow estimator for performing the actual separation, using the `create_estimator` function.

## Audio Processing Pipeline

The audio processing pipeline transforms input audio through several stages, from loading to final separated outputs:

```mermaid
flowchart LR
    InputAudio["Input Audio"] --> Load["AudioAdapter.load()"]
    Load --> Waveform["Audio Waveform"]
    Waveform --> STFT["STFT via TensorFlow"]
    STFT --> Spec["Spectrogram"]
    Spec --> Model["Neural Network\n(U-Net/BLSTM)"]
    Model --> Masks["Source Masks"]
    
    Masks --> MWF{"Apply MWF?"}
    MWF -- "Yes" --> WienerFilter["Multi-channel\nWiener Filter"]
    MWF -- "No" --> DirectMask["Direct Masking"]
    
    WienerFilter --> ISTFT["Inverse STFT"]
    DirectMask --> ISTFT
    
    ISTFT --> OutputWaveforms["Separated Waveforms"]
    OutputWaveforms --> Save["AudioAdapter.save()"]
    Save --> OutputFiles["Output Audio Files"]
```

Sources: [spleeter/model/__init__.py:301-507](), [spleeter/audio/spectrogram.py:18-177](), [spleeter/separator.py:193-348]()

## Model Infrastructure

Spleeter uses a flexible model infrastructure to handle different separation configurations:

1. **Model Provider**: The `ModelProvider` class is responsible for fetching pre-trained models, with a default implementation that downloads models from GitHub.

2. **EstimatorSpecBuilder**: This class handles the creation of TensorFlow estimators for different modes (prediction, training, evaluation).

3. **Input Handling**: The `InputProviderFactory` creates input providers that handle different input types.

```mermaid
flowchart TD
    subgraph "Model Management"
        MP["ModelProvider.default()"] --> GMP["GithubModelProvider"]
        GMP --> Models["Pre-trained Models\n(2stems, 4stems, 5stems)"]
    end
    
    subgraph "Estimation Building"
        MF["model_fn(features, labels, mode, params)"] --> ESB["EstimatorSpecBuilder"]
        ESB --> P["build_predict_model()"]
        ESB --> E["build_evaluation_model()"]
        ESB --> T["build_train_model()"]
    end
    
    subgraph "Input Handling"
        IPF["InputProviderFactory.get()"] --> WIP["WaveformInputProvider"]
        WIP --> Features["Features Dictionary"]
    end
    
    MP --> MF
    IPF --> MF
```

Sources: [spleeter/model/__init__.py:51-87](), [spleeter/model/__init__.py:89-576](), [spleeter/separator.py:44-70]()

## Component Interaction Sequence

The following sequence diagram illustrates how components interact during a typical separation process:

```mermaid
sequenceDiagram
    participant Client
    participant Sep as Separator
    participant AA as AudioAdapter
    participant MP as ModelProvider
    participant TF as TensorFlow Estimator
    
    Client->>Sep: separate_to_file(audio_file, output_path)
    Sep->>AA: load(audio_file, offset, duration, sample_rate)
    AA-->>Sep: waveform, sample_rate
    
    Sep->>MP: get(model_directory)
    MP-->>Sep: model_path
    
    Sep->>Sep: _separate_tensorflow(waveform, audio_descriptor)
    Sep->>TF: create_estimator(params, MWF)
    Sep->>TF: predict(data) via _get_prediction_generator
    TF-->>Sep: prediction (separated sources)
    
    Sep->>AA: save(path, data, sample_rate, codec, bitrate)
    AA-->>Sep: success
    Sep-->>Client: completed separation
```

Sources: [spleeter/separator.py:193-276](), [spleeter/separator.py:44-70](), [spleeter/audio/adapter.py:135-158]()

## Technical Implementation Details

### Model Architecture Integration

The core architecture integrates different models through a flexible function retrieval system:

| Model Type | Description | Instrument Outputs |
|------------|-------------|-------------------|
| unet.unet | Default U-Net model | Depends on configuration (2/4/5 stems) |
| unet.softmax_unet | U-Net with softmax output | Depends on configuration (2/4/5 stems) |
| BLSTM | Bidirectional LSTM model | Depends on configuration (2/4/5 stems) |

The `get_model_function` method dynamically loads the specified model implementation:

Sources: [spleeter/model/__init__.py:27-48]()

### Audio Processing Implementation

The core spectrogram processing steps include:

1. **STFT Computation**: Converting waveforms to time-frequency representation
2. **Spectrogram Generation**: Computing magnitude/power spectrograms
3. **Model Application**: Applying neural network to generate separation masks
4. **Mask Application**: Applying masks to create source-specific spectrograms
5. **Inverse STFT**: Converting spectrograms back to waveforms

Sources: [spleeter/model/__init__.py:320-350](), [spleeter/audio/spectrogram.py:18-60]()

### Multiprocessing Support

The Separator class includes optional multiprocessing support to parallelize the saving of separated audio files:

Sources: [spleeter/separator.py:102-106](), [spleeter/separator.py:340-348]()

## Conclusion

Spleeter's core architecture provides a modular, extensible framework for music source separation. The separation of concerns between audio handling, model management, and separation logic allows for flexibility in how the system is used and extended. The TensorFlow-based processing pipeline enables efficient, GPU-accelerated separation for a variety of source separation configurations.

---

# Page: Separator Component

# Separator Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/separator.py](spleeter/separator.py)
- [tests/test_eval.py](tests/test_eval.py)
- [tests/test_separator.py](tests/test_separator.py)

</details>



The Separator Component serves as the central orchestrator for music source separation in Spleeter. It provides a unified interface for loading audio, applying pre-trained neural network models, and exporting the resulting separated instrument tracks.

For information about audio loading and saving, see [Audio Adaptation System](#2.2). For details about model management, see [Model Management](#2.3).

## Overview

The `Separator` class is the primary entry point for performing audio source separation. It encapsulates the complete workflow from loading audio data through processing with TensorFlow models to saving the separated tracks.

```mermaid
graph TD
    subgraph "Separator Component"
        Separator["Separator Class"]
        EstimatorCreation["create_estimator()"]
    end
    
    User["Client Code"] -->|"initialize"| Separator
    Separator -->|"uses"| EstimatorCreation
    Separator -->|"loads config"| Configuration["Model Configuration"]
    Separator -->|"creates"| TFEstimator["TensorFlow Estimator"]
    
    Separator -->|"calls"| AudioAdapter["AudioAdapter"]
    Separator -->|"queries"| ModelProvider["ModelProvider"]
    
    AudioAdapter -->|"load/save"| AudioFiles["Audio Files"]
    ModelProvider -->|"get"| PretrainedModels["Pretrained Models"]
```

Sources: [spleeter/separator.py:73-74](), [spleeter/separator.py:44-70]()

## Class Interface

The `Separator` class exposes a straightforward API for audio source separation:

```mermaid
classDiagram
    class Separator {
        -_params: Dict
        -_sample_rate: int
        -_MWF: bool
        -_tf_graph: tf.Graph
        -_pool: Pool
        -_tasks: List
        -estimator: tf.Estimator
        +__init__(params_descriptor, MWF, multiprocess)
        +separate(waveform, audio_descriptor): Dict
        +separate_to_file(audio_descriptor, destination, ...)
        +save_to_file(sources, audio_descriptor, destination, ...)
        +join(timeout)
    }
```

Sources: [spleeter/separator.py:73-348]()

## Initialization

The `Separator` is initialized with a model configuration descriptor and optional parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `params_descriptor` | Model configuration name (e.g., "spleeter:2stems") | (Required) |
| `MWF` | Enable multi-channel Wiener filtering for improved separation | `False` |
| `multiprocess` | Enable parallel processing for file I/O | `True` |

Sources: [spleeter/separator.py:76-107]()

## Available Models

Spleeter provides multiple pre-trained models that can be used with the `Separator`:

| Model Descriptor | Output Sources | Description |
|------------------|----------------|-------------|
| `spleeter:2stems` | vocals, accompaniment | Basic vocal/instrumental separation |
| `spleeter:4stems` | vocals, drums, bass, other | Standard multi-instrument separation |
| `spleeter:5stems` | vocals, drums, bass, piano, other | Advanced multi-instrument separation with piano |

Sources: [tests/test_separator.py:25-29]()

## Core Methods

### Audio Separation

The `separate` method performs the core separation task, taking an audio waveform and returning a dictionary of separated sources:

```mermaid
sequenceDiagram
    participant Client
    participant Separator
    participant TFEstimator
    
    Client->>Separator: separate(waveform, audio_descriptor)
    Separator->>Separator: _separate_tensorflow(waveform, audio_descriptor)
    Separator->>Separator: _get_prediction_generator(data)
    
    alt Estimator not initialized
        Separator->>Separator: create_estimator(params, MWF)
    end
    
    Separator->>TFEstimator: predict(data)
    TFEstimator-->>Separator: prediction
    
    Separator->>Client: sources dictionary
```

The method returns a dictionary mapping instrument names to their corresponding waveforms.

Sources: [spleeter/separator.py:193-209](), [spleeter/separator.py:166-191]()

### File-Based Processing

The `separate_to_file` method streamlines the process of loading audio, performing separation, and saving the results:

```mermaid
flowchart TD
    A["separate_to_file()"] --> B["Load audio via AudioAdapter"]
    B --> C["Call separate() to process waveform"]
    C --> D["Call save_to_file() with sources"]
    D --> E["Generate output paths"]
    E --> F["Save files (async or sync)"]
    
    subgraph "Source Files"
        F --> G["vocals.wav"]
        F --> H["drums.wav"]
        F --> I["bass.wav"]
        F --> J["other.wav"]
    end
```

Sources: [spleeter/separator.py:211-275]()

### Source Export

The `save_to_file` method handles the saving of separated audio sources to disk:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sources` | Dictionary of separated sources from `separate()` | (Required) |
| `audio_descriptor` | Description of input audio (usually filename) | (Required) |
| `destination` | Target directory for output files | (Required) |
| `filename_format` | Format template for output filenames | `"{filename}/{instrument}.{codec}"` |
| `codec` | Output audio format (e.g., WAV, MP3) | `Codec.WAV` |
| `audio_adapter` | Audio adapter for file operations | `AudioAdapter.default()` |
| `bitrate` | Bitrate for compressed formats | `"128k"` |
| `synchronous` | Wait for all file operations to complete | `True` |

The `filename_format` parameter supports the following variables:
- `{instrument}`: Name of the separated track (e.g., "vocals")
- `{filename}`: Original filename without extension
- `{foldername}`: Name of the parent directory
- `{codec}`: Output file format

Sources: [spleeter/separator.py:277-348]()

## Internal Implementation

### TensorFlow Integration

The `Separator` uses TensorFlow as its backend for neural network inference. The separation process:

1. Creates a TensorFlow estimator using the specified pre-trained model
2. Ensures input audio is in stereo format
3. Sends the waveform to the estimator for prediction
4. Returns the separated sources as a dictionary

Sources: [spleeter/separator.py:44-70](), [spleeter/separator.py:166-191]()

### Asynchronous Processing

When multiprocessing is enabled, the `Separator` uses a process pool to handle file saving operations asynchronously:

```mermaid
flowchart LR
    A["Separator"] --> B["save_to_file()"]
    B --> C{Pool enabled?}
    C -->|Yes| D["pool.apply_async()"]
    C -->|No| E["audio_adapter.save()"]
    D --> F["Add task to _tasks list"]
    
    G["join()"] --> H["Wait for all tasks"]
```

The `join()` method can be used to wait for all pending tasks to complete.

Sources: [spleeter/separator.py:127-138](), [spleeter/separator.py:277-348]()

## Usage Examples

### Basic Separation

```python
from spleeter.separator import Separator

# Create a separator with the 2-stem model
separator = Separator('spleeter:2stems')

# Separate an audio file and save results
separator.separate_to_file('audio_example.mp3', 'output_directory')
```

### Custom File Organization

```python
# Use custom filename format for better organization
separator.separate_to_file(
    'audio_example.mp3',
    'output_directory',
    filename_format='export/{filename}/{instrument}.{codec}'
)
```

### Memory-Based Processing

```python
from spleeter.audio.adapter import AudioAdapter

# Load audio file
audio_adapter = AudioAdapter.default()
waveform, sample_rate = audio_adapter.load('audio_example.mp3')

# Separate the waveform
sources = separator.separate(waveform)

# Access individual sources
vocals = sources['vocals']
accompaniment = sources['accompaniment']
```

Sources: [tests/test_separator.py:40-56](), [tests/test_separator.py:59-84]()

## Error Handling

The `Separator` implements error checking to prevent filename conflicts during source export. If the `filename_format` would result in the same output path for different instruments, a `SpleeterError` is raised.

Sources: [spleeter/separator.py:333-338](), [tests/test_separator.py:87-95]()

---

# Page: Audio Adaptation System

# Audio Adaptation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/__init__.py](spleeter/__init__.py)
- [spleeter/audio/__init__.py](spleeter/audio/__init__.py)
- [spleeter/audio/adapter.py](spleeter/audio/adapter.py)
- [spleeter/audio/ffmpeg.py](spleeter/audio/ffmpeg.py)
- [spleeter/audio/spectrogram.py](spleeter/audio/spectrogram.py)
- [spleeter/model/provider/__init__.py](spleeter/model/provider/__init__.py)
- [spleeter/utils/configuration.py](spleeter/utils/configuration.py)

</details>



## Introduction and Purpose

The Audio Adaptation System is a core component of Spleeter that provides an abstraction layer for audio I/O operations across the library. It handles loading audio files from various sources, manages format conversions, and saves separated audio outputs. Using the adapter pattern, the system enables flexibility in how audio is processed while maintaining a consistent interface for the rest of Spleeter's components.

For information about how this audio data is processed after loading, see [Audio Processing Pipeline](#3.1). For details on how the Audio Adaptation System is used within the separation process, see [Separator Component](#2.1).

Sources: [spleeter/audio/adapter.py:1-66](), [spleeter/audio/__init__.py:4-11]()

## Architecture

### Class Hierarchy

The Audio Adaptation System is built around the `AudioAdapter` abstract class and its concrete implementations:

```mermaid
classDiagram
    class AudioAdapter {
        <<abstract>>
        +load(audio_descriptor, offset, duration, sample_rate, dtype) Signal
        +save(path, data, sample_rate, codec, bitrate) None
        +load_waveform(audio_descriptor, offset, duration, sample_rate, dtype, waveform_name) Dict
        +default() AudioAdapter
        +get(descriptor) AudioAdapter
    }
    
    class FFMPEGProcessAudioAdapter {
        +SUPPORTED_CODECS Dict
        +load(path, offset, duration, sample_rate, dtype) Signal
        +save(path, data, sample_rate, codec, bitrate) None
    }
    
    AudioAdapter <|-- FFMPEGProcessAudioAdapter
```

Sources: [spleeter/audio/adapter.py:30-200](), [spleeter/audio/ffmpeg.py:35-185]()

### Core Components

1. **AudioAdapter (Abstract)**: Defines the interface for audio operations with methods for loading and saving audio data.
2. **FFMPEGProcessAudioAdapter**: The default implementation that uses FFMPEG for audio processing.
3. **Codec Enumeration**: Defines supported audio formats (WAV, MP3, OGG, M4A, WMA, FLAC).

Sources: [spleeter/audio/adapter.py:30-34](), [spleeter/audio/ffmpeg.py:35-42](), [spleeter/audio/__init__.py:29-37]()

## Integration with Spleeter

The following diagram illustrates how the Audio Adaptation System integrates with other Spleeter components:

```mermaid
flowchart TD
    Client["Client (CLI/API)"] --> |"separate_to_file()"| Separator["Separator"]
    
    subgraph "Core Components"
        Separator --> |"Uses"| AudioAdapter["AudioAdapter"]
        Separator --> |"Uses"| ModelProvider["ModelProvider"]
        Separator --> |"Uses"| TFEstimator["TensorFlow Estimator"]
    end
    
    subgraph "Audio Adaptation System"
        AudioAdapter --> |"default()"| FFMPEGAdapter["FFMPEGProcessAudioAdapter"]
        AudioAdapter --> |"get(descriptor)"| CustomAdapter["Custom Audio Adapter"]
    end
    
    Separator --> |"1. Passes audio path"| AudioAdapter
    AudioAdapter --> |"2. Returns waveform"| Separator
    Separator --> |"3. Processes waveform"| SeparatedSources["Separated Sources"]
    Separator --> |"4. Passes separated sources"| AudioAdapter
    AudioAdapter --> |"5. Writes to files"| OutputFiles["Output Audio Files"]
```

Sources: [spleeter/audio/adapter.py:161-200](), [spleeter/audio/ffmpeg.py:35-185]()

## Audio Adapter Interface

The `AudioAdapter` abstract class defines the interface that all audio adapters must implement:

### Loading Audio

```python
@abstractmethod
def load(
    self,
    audio_descriptor: AudioDescriptor,
    offset: Optional[float] = None,
    duration: Optional[float] = None,
    sample_rate: Optional[float] = None,
    dtype: bytes = b"float32",
) -> Signal:
    """Loads audio file and returns it as a waveform."""
    pass
```

This method:
- Accepts a source descriptor (typically a file path)
- Supports loading specific segments with `offset` and `duration`
- Allows resampling via the `sample_rate` parameter
- Returns a tuple of `(waveform, sample_rate)` where waveform is a numpy array

Sources: [spleeter/audio/adapter.py:36-66]()

### Saving Audio

```python
@abstractmethod
def save(
    self,
    path: Union[Path, str],
    data: np.ndarray,
    sample_rate: float,
    codec: Codec = None,
    bitrate: str = None,
) -> None:
    """Save audio data to a file."""
    pass
```

This method:
- Writes audio data to the specified path
- Saves at the specified sample rate
- Supports various audio codecs
- Allows bitrate configuration for compressed formats

Sources: [spleeter/audio/adapter.py:134-159]()

### TensorFlow Integration

The `load_waveform()` method provides TensorFlow compatibility:

```python
def load_waveform(
    self,
    audio_descriptor,
    offset: float = 0.0,
    duration: float = 1800.0,
    sample_rate: int = 44100,
    dtype: bytes = b"float32",
    waveform_name: str = "waveform",
) -> Dict[str, Any]:
    """Load audio and convert to a TensorFlow waveform."""
```

This method:
- Wraps the regular `load()` method
- Handles loading errors safely
- Returns a dictionary with waveform and error status
- Used by the TensorFlow-based separation process

Sources: [spleeter/audio/adapter.py:68-132]()

### Factory Methods

The `AudioAdapter` class includes two factory methods:

1. `default()`: Returns the default `FFMPEGProcessAudioAdapter` instance
2. `get(descriptor)`: Dynamically loads an `AudioAdapter` implementation based on a class descriptor string

Sources: [spleeter/audio/adapter.py:161-200]()

## Audio Processing Flow

The following sequence diagram shows the typical audio loading and saving process:

```mermaid
sequenceDiagram
    participant Client
    participant Separator
    participant AudioAdapter
    participant FFMPEGAdapter as "FFMPEGProcessAudioAdapter"
    participant FFMPEG as "FFMPEG Process"
    
    Client->>Separator: separate_to_file(audio_file)
    
    alt Using default adapter
        Separator->>AudioAdapter: default()
        AudioAdapter-->>Separator: FFMPEGAdapter instance
    else Using custom adapter
        Separator->>AudioAdapter: get(descriptor)
        AudioAdapter-->>Separator: Custom adapter instance
    end
    
    Separator->>FFMPEGAdapter: load(audio_file)
    FFMPEGAdapter->>FFMPEG: ffmpeg.probe(path)
    FFMPEG-->>FFMPEGAdapter: metadata
    FFMPEGAdapter->>FFMPEG: ffmpeg.input(path).output().run_async()
    FFMPEG-->>FFMPEGAdapter: audio_buffer
    FFMPEGAdapter->>FFMPEGAdapter: np.frombuffer(buffer)
    FFMPEGAdapter-->>Separator: (waveform, sample_rate)
    
    Separator->>Separator: Process separation
    
    Separator->>FFMPEGAdapter: save(path, separated_data)
    FFMPEGAdapter->>FFMPEG: ffmpeg.input("pipe:").output(path)
    FFMPEGAdapter->>FFMPEG: process.stdin.write(data)
    FFMPEG-->>FFMPEGAdapter: process complete
    FFMPEGAdapter-->>Separator: None
    Separator-->>Client: Separation complete
```

Sources: [spleeter/audio/adapter.py:68-132](), [spleeter/audio/ffmpeg.py:64-185]()

## FFMPEG Implementation

The `FFMPEGProcessAudioAdapter` is the default concrete implementation of the `AudioAdapter` interface. It uses FFMPEG for audio processing, providing a robust solution that works across platforms without additional Python dependencies.

### Dependencies

The adapter requires both `ffmpeg` and `ffprobe` binaries to be available in the system PATH. The adapter checks for these dependencies during initialization and raises a `SpleeterError` if they are not found.

Sources: [spleeter/audio/ffmpeg.py:52-62]()

### Supported Codecs

The implementation defines a mapping of supported codecs to their FFMPEG names:

| Codec | FFMPEG Codec Name |
|-------|-------------------|
| M4A   | aac              |
| OGG   | libvorbis        |
| WMA   | wmav2            |

Other formats like WAV, MP3, and FLAC are handled natively without requiring special codec mapping.

Sources: [spleeter/audio/ffmpeg.py:45-50]()

### Loading Implementation

The `load()` method in `FFMPEGProcessAudioAdapter`:

1. Uses `ffprobe` to extract metadata from the audio file
2. Identifies audio stream properties (channels, sample rate)
3. Creates an FFMPEG process to convert the audio to raw PCM format
4. Reads the output buffer into a NumPy array
5. Reshapes the array based on the channel count
6. Returns the audio waveform along with the sample rate

Sources: [spleeter/audio/ffmpeg.py:64-130]()

### Saving Implementation

The `save()` method in `FFMPEGProcessAudioAdapter`:

1. Checks that the output directory exists
2. Sets up FFMPEG input and output parameters
3. Applies the appropriate codec based on the file extension or explicit codec parameter
4. Creates an FFMPEG process to handle the encoding
5. Writes the NumPy audio data to the process's stdin
6. Waits for the process to complete

Sources: [spleeter/audio/ffmpeg.py:132-185]()

## Custom Audio Adapters

The modular design of the Audio Adaptation System allows developers to create their own `AudioAdapter` implementations. This enables:

- Integration with specialized audio libraries
- Support for additional audio formats
- Custom pre-processing or post-processing of audio data

To create a custom adapter:

1. Create a class that inherits from `AudioAdapter`
2. Implement the required `load()` and `save()` methods
3. Register or use your adapter with `AudioAdapter.get()`

Sources: [spleeter/audio/adapter.py:176-200]()

## Performance Considerations

The Audio Adaptation System is designed to handle audio files efficiently:

- FFMPEG provides optimized performance for audio format conversion
- The system supports loading specific segments of audio files to reduce memory usage
- Error handling is built-in to gracefully handle corrupted or unsupported files
- The adapter pattern allows for specialized implementations when needed

Sources: [spleeter/audio/ffmpeg.py:64-185](), [spleeter/audio/adapter.py:68-132]()

## Supported Audio Formats

Through the `Codec` enumeration, the Audio Adaptation System supports multiple audio formats:

| Format | Description |
|--------|-------------|
| WAV    | Uncompressed audio format |
| MP3    | Common compressed audio format |
| OGG    | Open container format |
| M4A    | AAC audio in MPEG-4 container |
| WMA    | Windows Media Audio format |
| FLAC   | Free Lossless Audio Codec |

Sources: [spleeter/audio/__init__.py:29-37]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/__init__.py](spleeter/__init__.py)
- [spleeter/audio/__init__.py](spleeter/audio/__init__.py)
- [spleeter/model/provider/__init__.py](spleeter/model/provider/__init__.py)
- [spleeter/model/provider/github.py](spleeter/model/provider/github.py)
- [spleeter/utils/configuration.py](spleeter/utils/configuration.py)
- [spleeter/utils/logging.py](spleeter/utils/logging.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_github_model_provider.py](tests/test_github_model_provider.py)

</details>



This page documents Spleeter's model management system, which handles the retrieval, verification, and local storage of pre-trained separation models. The system provides a consistent interface for accessing models while abstracting the underlying storage and download mechanisms.

For information about the neural network architecture of these models, see [Neural Network Architecture](#3.2).

## Architecture Overview

Spleeter's model management system follows a provider pattern that abstracts model retrieval and storage operations. This architecture allows the separation process to work with models consistently regardless of where they are stored.

```mermaid
classDiagram
    class ModelProvider {
        <<abstract>>
        +DEFAULT_MODEL_PATH: str
        +MODEL_PROBE_PATH: str
        +download(name: str, path: str)* 
        +writeProbe(directory: str)
        +get(model_directory: str): str
        +default(): ModelProvider
    }
    
    class GithubModelProvider {
        +DEFAULT_HOST: str
        +DEFAULT_REPOSITORY: str
        +CHECKSUM_INDEX: str
        +LATEST_RELEASE: str
        +checksum(name: str): str
        +download(name: str, path: str)
        +from_environ(): GithubModelProvider
    }
    
    class Separator {
        +get_model_provider()
    }
    
    ModelProvider <|-- GithubModelProvider
    Separator --> ModelProvider : uses
```

Sources: [spleeter/model/provider/__init__.py:24-98](), [spleeter/model/provider/github.py:59-163]()

## Model Provider Interface

The model management system is built around the abstract `ModelProvider` class, which defines the interface for all model providers:

```mermaid
flowchart TD
    subgraph "ModelProvider Interface"
        A["download(name, path)"] -->|"abstract method"| B["Provider-specific implementation"]
        C["get(model_directory)"] -->|"ensures model exists"| D["Returns path to model"]
        E["writeProbe(directory)"] -->|"creates .probe file"| F["Marks model as valid"]
        G["default()"] -->|"factory method"| H["Returns default provider"]
    end
```

Sources: [spleeter/model/provider/__init__.py:24-98]()

Key components:

- `download(name, path)`: Abstract method that must be implemented by concrete providers to download a model
- `get(model_directory)`: Ensures a model is available, downloading it if necessary
- `writeProbe(directory)`: Creates a marker file indicating the model is complete and valid
- `default()`: Factory method that returns the default provider implementation (GitHub)

## GitHub Model Provider

The primary model provider implementation is `GithubModelProvider`, which retrieves pre-trained models from GitHub releases.

```mermaid
sequenceDiagram
    participant App as "Spleeter Application"
    participant Provider as "GithubModelProvider"
    participant GitHub as "GitHub Repository"
    
    App->>Provider: get("4stems")
    Provider->>Provider: check if model exists locally
    
    alt Model not found locally
        Provider->>GitHub: Download checksum.json
        GitHub-->>Provider: Return checksum.json
        Provider->>GitHub: Download 4stems.tar.gz
        GitHub-->>Provider: Return 4stems.tar.gz
        Provider->>Provider: compute_file_checksum()
        Provider->>Provider: Verify checksum matches
        Provider->>Provider: Extract archive to local path
        Provider->>Provider: writeProbe(directory)
    end
    
    Provider-->>App: Return path to model
```

Sources: [spleeter/model/provider/github.py:59-163](), [spleeter/model/provider/__init__.py:59-85]()

### Configuration Parameters

The `GithubModelProvider` can be configured with the following parameters:

| Parameter | Description | Default Value | Environment Variable |
|-----------|-------------|---------------|---------------------|
| host | GitHub host URL | https://github.com | GITHUB_HOST |
| repository | Repository path | deezer/spleeter | GITHUB_REPOSITORY |
| release | Release tag name | v1.4.0 | GITHUB_RELEASE |
| model path | Local storage directory | pretrained_models | MODEL_PATH |

Sources: [spleeter/model/provider/github.py:62-66](), [spleeter/model/provider/github.py:84-97](), [spleeter/model/provider/__init__.py:30]()

## Model Download and Verification Process

When a model is requested through the `get()` method, the provider follows this workflow:

1. Check if the model exists locally by looking for a `.probe` file
2. If not found:
   - Create the target directory if needed
   - Download the model archive from GitHub
   - Verify the archive's checksum against the expected value
   - Extract the archive to the target directory
   - Create a `.probe` file to mark successful installation

### Checksum Verification

To ensure model integrity, each downloaded archive is verified using SHA-256 checksums:

```mermaid
flowchart LR
    A["Download model archive"] --> B["Compute SHA-256 checksum"]
    B --> C["Download checksum.json"]
    C --> D{"Checksums match?"}
    D -->|"Yes"| E["Extract archive"]
    D -->|"No"| F["Raise IOError: 'Downloaded file is corrupted'"]
```

Sources: [spleeter/model/provider/github.py:132-162](), [spleeter/model/provider/github.py:40-56]()

## Available Pre-trained Models

Spleeter provides three pre-trained models for different source separation scenarios:

| Model Name | Description | Stems | Checksum |
|------------|-------------|-------|----------|
| 2stems | Vocals + Accompaniment | 2 | f3a90b39dd2874269e8b05a48a86745df897b848c61f3958efc80a39152bd692 |
| 4stems | Vocals + Drums + Bass + Other | 4 | 3adb4a50ad4eb18c7c4d65fcf4cf2367a07d48408a5eb7d03cd20067429dfaa8 |
| 5stems | Vocals + Drums + Bass + Piano + Other | 5 | 25a1e87eb5f75cc72a4d2d5467a0a50ac75f05611f877c278793742513cc7218 |

Sources: [tests/test_github_model_provider.py:11-27]()

## Local Model Storage

Models are stored in a designated directory structure:

```
pretrained_models/
├── 2stems/
│   ├── model.data-00000-of-00001
│   ├── model.index
│   ├── model.meta
│   └── .probe
├── 4stems/
│   ├── model.data-00000-of-00001
│   ├── model.index
│   ├── model.meta
│   └── .probe
└── 5stems/
    ├── model.data-00000-of-00001
    ├── model.index
    ├── model.meta
    └── .probe
```

The `.probe` file is a simple marker created after successful model extraction, containing only the text "OK".

Sources: [spleeter/model/provider/__init__.py:47-57](), [spleeter/model/provider/__init__.py:30-31]()

## Integration with Separation Process

The model management system is integrated with the main separation process through the `Separator` component:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Separator
    participant ModelProvider
    
    User->>CLI: spleeter separate --model_name 4stems audio.mp3
    CLI->>Separator: create(model_name="4stems")
    Separator->>ModelProvider: get("4stems")
    ModelProvider-->>Separator: /path/to/pretrained_models/4stems
    Separator->>Separator: Load TensorFlow model
    Separator->>Separator: Perform separation
    Separator-->>CLI: Separated tracks
    CLI-->>User: Output files
```

Sources: [spleeter/model/provider/__init__.py:59-85]()

## Logging and Error Handling

The model provider uses the Spleeter logging system to report download progress and errors. If a model download fails or the checksum verification fails, appropriate error messages are logged and exceptions are raised.

Sources: [spleeter/model/provider/github.py:145-163](), [spleeter/utils/logging.py:20-56]()

## Environment Configuration

The model management system can be configured through several environment variables:

- `MODEL_PATH`: Base directory for storing models (default: `pretrained_models`)
- `GITHUB_HOST`: GitHub host URL (default: `https://github.com`)
- `GITHUB_REPOSITORY`: Repository path (default: `deezer/spleeter`)
- `GITHUB_RELEASE`: Release tag (default: `v1.4.0`)

Sources: [spleeter/model/provider/__init__.py:30](), [spleeter/model/provider/github.py:84-97]()

## Advanced Usage: Custom Model Providers

For advanced use cases where models need to be retrieved from custom sources, developers can implement their own `ModelProvider` subclass. This requires implementing at minimum the `download()` method to handle model retrieval from the custom source.

Sources: [spleeter/model/provider/__init__.py:24-44]()

---

# Page: Technical Implementation

# Technical Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/model/__init__.py](spleeter/model/__init__.py)
- [spleeter/model/functions/__init__.py](spleeter/model/functions/__init__.py)
- [spleeter/model/functions/blstm.py](spleeter/model/functions/blstm.py)
- [spleeter/model/functions/unet.py](spleeter/model/functions/unet.py)
- [spleeter/utils/tensor.py](spleeter/utils/tensor.py)

</details>



This document details the technical implementation of Spleeter's core audio separation system, focusing on how the library processes audio data and applies deep learning models to separate music into distinct instrument stems. We cover the audio processing pipeline, neural network architecture, and implementation details for prediction, evaluation, and training modes.

For installation and usage information, see [Installation and Setup](#1.1) and [Command Line Interface](#1.2).

## Audio Processing Pipeline

Spleeter implements a complete audio source separation pipeline that follows a series of transformations from raw audio to separated stems:

```mermaid
flowchart LR
    A["Input Waveform"] --> B["STFT"]
    B --> C["Spectrogram"]
    C --> D["Neural Network Model"]
    D --> E["Source Masks"]
    E --> F["Masked STFTs"]
    F --> G["Optional MWF"]
    G --> H["ISTFT"]
    F -.-> H
    H --> I["Output Waveforms"]
    
    subgraph "Tensor Processing"
        B
        C
        D
        E
        F
        G
        H
    end
```

The pipeline consists of these key steps:

1. **Short-Time Fourier Transform (STFT)**: Converts the time-domain waveform into a time-frequency representation.
2. **Spectrogram Computation**: Takes the magnitude of the STFT to create a spectrogram.
3. **Neural Network Processing**: Applies a model (U-Net or BLSTM) to estimate masks for each instrument.
4. **Mask Application**: Applies the estimated masks to the original STFT.
5. **Optional Wiener Filtering**: Can apply multi-channel Wiener filtering for refinement.
6. **Inverse STFT**: Converts the masked STFTs back to time-domain waveforms.

Sources: [spleeter/model/__init__.py:249-351](), [spleeter/model/__init__.py:119-151]()

### STFT and Spectrogram Generation

The STFT operation is implemented in the `_build_stft_feature` method of the `EstimatorSpecBuilder` class:

```mermaid
flowchart TD
    A["Input Waveform"] --> B["Zero Padding"]
    B --> C["STFT Computation\n(tf.signal.stft)"]
    C --> D["Transposition"]
    D --> E["Padding & Partitioning"]
    E --> F["Spectrogram\n(magnitude of STFT)"]
```

The code uses TensorFlow's `stft` function with Hann windows and appropriate padding to ensure consistent processing. The resulting spectrogram is partitioned into segments of a specific length using the `pad_and_partition` utility.

Sources: [spleeter/model/__init__.py:249-283](), [spleeter/utils/tensor.py:96-126]()

### Mask Generation and Application

Source separation is achieved through a masking approach:

```mermaid
flowchart LR
    A["Model Outputs"] --> B["Separation Exponent\nApplication"]
    B --> C["Mask Computation"]
    C --> D["Mask Extension"]
    D --> E["Mask Reshaping"]
    E --> F["Mask Application\n(to original STFT)"]
    F --> G["Masked STFTs"]
```

Masks are computed using the model outputs raised to a separation exponent and normalized to ensure they sum to one. The masks are then extended to match the full STFT frequency range and applied to the original STFT to obtain separate instrument STFTs.

Sources: [spleeter/model/__init__.py:425-464](), [spleeter/model/__init__.py:392-423]()

### Inverse STFT and Output Generation

The separation process is completed by converting the masked STFTs back to waveforms:

```mermaid
flowchart TD
    A["Masked STFTs"] --> B["Inverse STFT\n(tf.signal.inverse_stft)"]
    B --> C["Window Compensation"]
    C --> D["Transposition"]
    D --> E["Time Cropping"]
    E --> F["Output Waveforms"]
```

The inverse STFT operation uses the same parameters as the forward STFT to ensure consistency. A window compensation factor is applied to account for the overlap-add effects of the windowing function.

Sources: [spleeter/model/__init__.py:320-350](), [spleeter/model/__init__.py:466-504]()

## Neural Network Architecture

Spleeter implements two primary model architectures for source separation:

### U-Net Model

The main source separation model is a U-Net convolutional neural network:

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Encoder["Encoder Path\n(6 Conv2D layers)"]
    Encoder --> Bottleneck["Bottleneck"]
    Bottleneck --> Decoder["Decoder Path\n(6 Conv2DTranspose layers)"]
    Decoder --> Output["Output Masks"]
    
    subgraph "Skip Connections"
        Skip1["Concatenate\n(layer 1 & 6)"]
        Skip2["Concatenate\n(layer 2 & 5)"]
        Skip3["Concatenate\n(layer 3 & 4)"]
        Skip4["Concatenate\n(layer 4 & 3)"]
        Skip5["Concatenate\n(layer 5 & 2)"]
    end
    
    Encoder -.- Skip1 & Skip2 & Skip3 & Skip4 & Skip5
    Skip1 & Skip2 & Skip3 & Skip4 & Skip5 -.- Decoder
```

Key features of the U-Net implementation:
- Six convolutional layers in the encoder path (5×5 kernel, stride 2)
- Six transposed convolutional layers in the decoder path
- Skip connections between corresponding encoder and decoder layers
- BatchNormalization and activation functions (LeakyReLU, ReLU, or ELU)
- Final 4×4 convolutional layer with sigmoid activation

Sources: [spleeter/model/functions/unet.py:82-196]()

### BLSTM Model

An alternative model is a Bidirectional LSTM network:

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Flatten["TimeDistributed\n(Flatten)"]
    Flatten --> BLSTM1["Bidirectional LSTM\n(Layer 1)"]
    BLSTM1 --> BLSTM2["Bidirectional LSTM\n(Layer 2)"]
    BLSTM2 --> BLSTM3["Bidirectional LSTM\n(Layer 3)"]
    BLSTM3 --> Dense["TimeDistributed\n(Dense, ReLU)"]
    Dense --> Reshape["TimeDistributed\n(Reshape)"]
    Reshape --> Output["Output Spectrogram"]
```

The BLSTM model consists of:
- Three stacked bidirectional LSTM layers
- Each LSTM layer has a configurable number of units (default 250)
- TimeDistributed Dense layer with ReLU activation
- TimeDistributed Reshape to match the input spectrogram dimensions

Sources: [spleeter/model/functions/blstm.py:47-98]()

### Model Selection and Application

Models are dynamically selected and applied to the input spectrogram:

```mermaid
flowchart LR
    Input["Input Tensor"] --> GetModel["get_model_function()"]
    GetModel --> ModelFunc["Model Function\n(unet or blstm)"]
    ModelFunc --> Apply["apply()"]
    Apply --> ForEach["For each instrument"]
    ForEach --> Output["Output Dict\n{instrument_spectrogram: tensor}"]
```

The system uses a factory pattern to dynamically load and apply the appropriate model function based on the configuration. The default model is "unet.unet", but this can be configured via parameters.

Sources: [spleeter/model/__init__.py:27-48](), [spleeter/model/functions/__init__.py:19-48]()

## EstimatorSpec Building Process

The core of Spleeter's TensorFlow implementation is the `EstimatorSpecBuilder` class, which handles different modes of operation:

```mermaid
flowchart TD
    Features["Features\n(waveform or spectrogram)"] --> Builder["EstimatorSpecBuilder"]
    Builder --> Modes{"Mode?"}
    
    Modes -->|"PREDICT"| Predict["build_predict_model()"]
    Modes -->|"EVAL"| Eval["build_evaluation_model()"]
    Modes -->|"TRAIN"| Train["build_train_model()"]
    
    Predict --> PredictFlow["1. Build Model Outputs\n2. Generate Masks\n3. Apply Masks\n4. Convert to Waveform"]
    Eval --> EvalFlow["1. Build Model Outputs\n2. Compute Loss\n3. Build Metrics"]
    Train --> TrainFlow["1. Build Model Outputs\n2. Compute Loss\n3. Build Optimizer\n4. Create Train Op"]
    
    PredictFlow --> PredictSpec["EstimatorSpec(PREDICT)"]
    EvalFlow --> EvalSpec["EstimatorSpec(EVAL)"]
    TrainFlow --> TrainSpec["EstimatorSpec(TRAIN)"]
```

### Prediction Mode

In prediction mode, the builder:
1. Takes a waveform input
2. Performs STFT to create a spectrogram
3. Applies the neural network to generate masks
4. Applies masks to the STFT
5. Optionally applies Multi-channel Wiener Filtering
6. Performs inverse STFT to get output waveforms

Sources: [spleeter/model/__init__.py:512-526](), [spleeter/model/__init__.py:465-511]()

### Evaluation Mode

In evaluation mode, the builder:
1. Takes a spectrogram input
2. Applies the neural network to estimate source spectrograms
3. Computes loss between estimated and ground truth spectrograms
4. Builds evaluation metrics

Sources: [spleeter/model/__init__.py:528-547](), [spleeter/model/__init__.py:184-218]()

### Training Mode

In training mode, the builder:
1. Takes a spectrogram input
2. Applies the neural network to estimate source spectrograms
3. Computes loss between estimated and ground truth spectrograms
4. Creates an optimizer and training operation

Sources: [spleeter/model/__init__.py:549-574](), [spleeter/model/__init__.py:220-235]()

## Tensor Utilities

Spleeter includes several tensor utility functions to support the audio processing pipeline:

### Padding and Reshaping

Two key utilities handle tensor manipulation for spectrograms:

```mermaid
flowchart LR
    subgraph "pad_and_partition"
        A1["Input Tensor"] --> B1["Calculate Padding Size"]
        B1 --> C1["Pad Tensor"]
        C1 --> D1["Reshape to Segments"]
        D1 --> E1["Output Partitioned Tensor"]
    end
    
    subgraph "pad_and_reshape"
        A2["Input Spectrogram"] --> B2["Create Extension Row"]
        B2 --> C2["Tile to Match Size"]
        C2 --> D2["Concatenate with Input"]
        D2 --> E2["Reshape"]
        E2 --> F2["Output Reshaped Tensor"]
    end
```

These utilities ensure that tensors have appropriate dimensions for processing by the neural networks and for reconstruction after separation.

Sources: [spleeter/utils/tensor.py:96-138]()

## Implementation Considerations

### Multi-channel Wiener Filtering

An optional post-processing step using Multi-channel Wiener Filtering (MWF) can be applied:

```mermaid
flowchart LR
    A["Model Outputs"] --> B["Stack Outputs"]
    B --> C["TF-to-NumPy Conversion"]
    C --> D["Norbert Wiener Function"]
    D --> E["NumPy-to-TF Conversion"]
    E --> F["Inverse STFT"]
    F --> G["Output Waveforms"]
```

This implementation uses the external `norbert` library to perform Wiener filtering, which requires conversion between TensorFlow tensors and NumPy arrays.

Sources: [spleeter/model/__init__.py:352-390]()

### Model Function Dynamics

The model function selection system uses Python's dynamic import capabilities:

```mermaid
flowchart TD
    ModelType["Model Type\n(e.g., 'unet.unet')"] --> Split["Split Path"]
    Split --> ModulePath["Module Path\n(e.g., 'unet')"]
    Split --> FunctionName["Function Name\n(e.g., 'unet')"]
    ModulePath --> Import["Import Module"]
    FunctionName --> GetAttr["Get Function Attribute"]
    Import --> GetAttr
    GetAttr --> ModelFunction["Return Model Function"]
```

This allows for flexible model selection without hardcoding dependencies.

Sources: [spleeter/model/__init__.py:27-48]()

## Summary

Spleeter's technical implementation centers around a TensorFlow-based audio processing pipeline that converts audio waveforms to spectrograms, applies deep learning models to generate separation masks, and reconstructs individual instrument stems. The system supports two primary model architectures (U-Net and BLSTM) and can operate in three modes (prediction, evaluation, and training).

The `EstimatorSpecBuilder` class serves as the central orchestrator, managing the different phases of the separation process based on the operational mode. Utility functions for tensor manipulation support the pipeline by ensuring proper data formatting and transformation.

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/model/functions/__init__.py](spleeter/model/functions/__init__.py)
- [spleeter/separator.py](spleeter/separator.py)
- [spleeter/utils/tensor.py](spleeter/utils/tensor.py)

</details>



This document explains the sequence of operations in Spleeter's audio processing pipeline, from loading input audio files to generating separated audio stems. For information about neural network architecture details, see [Neural Network Architecture](#3.2).

## Overview

The audio processing pipeline transforms a mixed audio track into separate instrument stems through a series of signal processing and machine learning operations. Spleeter's pipeline follows these key steps:

1. Loading audio data from files or other sources
2. Converting audio to internal waveform representation
3. Transforming waveforms to spectrograms using Short-time Fourier Transform (STFT)
4. Processing spectrograms through neural networks to generate source masks
5. Applying masks to create source-specific spectrograms
6. Optional Multi-channel Wiener Filter (MWF) for improved separation
7. Converting back to waveforms using Inverse STFT
8. Saving separated stems as audio files

## Pipeline Architecture

The `Separator` class is the central component that orchestrates the entire audio processing pipeline.

```mermaid
flowchart TD
    subgraph "Audio Data Loading"
        AudioFile["Audio File"] --> AudioAdapter
        AudioAdapter --> Waveform["Waveform (numpy array)"]
    end
    
    subgraph "Separation Process"
        Waveform --> Separator["Separator Class"]
        ModelProvider["Model Provider"] --> |"Provides model"| Separator
        Separator --> |"Creates estimator"| TFEstimator["TensorFlow Estimator"]
        TFEstimator --> |"Performs prediction"| Masks["Source Masks"]
    end
    
    subgraph "Output Processing"
        Masks --> |"Applied to spectrograms"| SeparatedSources["Separated Sources"]
        SeparatedSources --> AudioAdapter
        AudioAdapter --> OutputFiles["Output Audio Files"]
    end
```

Sources: [spleeter/separator.py:73-349]()

## Detailed Pipeline Flow

The following diagram shows the detailed data flow through the audio processing components:

```mermaid
flowchart LR
    AudioFile["Input Audio File"] --> |"load()"| AudioAdapter
    AudioAdapter --> |"Returns"| Waveform["Waveform + Sample Rate"]
    
    Waveform --> |"Input to"| Separator["separator.separate()"]
    Separator --> |"Creates"| Estimator["TensorFlow Estimator"]
    
    Waveform --> |"Transformed to"| Spectrogram["Spectrogram (STFT)"]
    Spectrogram --> |"Input to"| NeuralNet["Neural Network Model"]
    
    NeuralNet --> |"Generates"| Masks["Source Masks"]
    Spectrogram --> MaskApply["Apply Masks"]
    Masks --> MaskApply
    
    MaskApply --> |"Produces"| MaskedSTFT["Masked Spectrograms"]
    
    subgraph "Optional Path"
        MaskedSTFT --> MWF["Multi-channel Wiener Filter"]
        MWF --> FilteredSTFT["Filtered Spectrograms"]
    end
    
    MaskedSTFT --> ISTFT["Inverse STFT"]
    FilteredSTFT --> ISTFT
    
    ISTFT --> |"Produces"| SeparatedWaveforms["Separated Waveforms"]
    SeparatedWaveforms --> |"save()"| AudioAdapter
    AudioAdapter --> |"Writes"| OutputFiles["Output Audio Files"]
```

Sources: [spleeter/separator.py:193-209](), [spleeter/separator.py:211-276]()

## Core Classes and Components

### Separator Class

The `Separator` class is the main entry point for the source separation process. It initializes and manages the TensorFlow models and orchestrates the entire separation pipeline.

Key methods:
- `separate(waveform)`: Performs separation on a waveform array
- `separate_to_file(audio_descriptor, destination)`: Combines loading, separation, and saving in one operation
- `save_to_file(sources, audio_descriptor, destination)`: Exports separated sources to files

```mermaid
classDiagram
    class Separator {
        +__init__(params_descriptor, MWF, multiprocess)
        +separate(waveform, audio_descriptor)
        +separate_to_file(audio_descriptor, destination, ...)
        +save_to_file(sources, audio_descriptor, destination, ...)
        -_separate_tensorflow(waveform, audio_descriptor)
        -_get_prediction_generator(data)
    }
```

Sources: [spleeter/separator.py:73-107](), [spleeter/separator.py:193-209](), [spleeter/separator.py:211-276]()

### TensorFlow Processing Flow

The following diagram shows how TensorFlow is used in the separation process:

```mermaid
sequenceDiagram
    participant sep as Separator
    participant est as TensorFlow Estimator
    participant model as Neural Network Model
    
    sep->>sep: Prepare waveform data
    sep->>est: create_estimator(params, MWF)
    sep->>est: _get_prediction_generator(data)
    est->>model: predict(dataset)
    model-->>est: prediction results
    est-->>sep: separated sources dictionary
    sep->>sep: Process sources
```

Sources: [spleeter/separator.py:110-125](), [spleeter/separator.py:44-70]()

## Step-by-Step Process Breakdown

### 1. Audio Loading

Audio is loaded using the `AudioAdapter` interface, which provides methods to read audio files in various formats and convert them to a standard internal representation (waveform arrays).

```python
waveform, _ = audio_adapter.load(
    audio_descriptor,
    offset=offset,
    duration=duration,
    sample_rate=self._sample_rate,
)
```

Sources: [spleeter/separator.py:259-264]()

### 2. Waveform to Spectrogram

The raw waveform is converted to a stereo representation if needed, then transformed into a spectrogram using Short-time Fourier Transform (STFT). This happens internally within the TensorFlow model.

```python
if not waveform.shape[-1] == 2:
    waveform = to_stereo(waveform)
```

Sources: [spleeter/separator.py:183-184]()

### 3. Neural Network Processing

The spectrogram is processed through a neural network (either U-Net or BLSTM, depending on configuration) to generate masks for each source.

```python
prediction_generator = self._get_prediction_generator(
    {"waveform": waveform, "audio_id": np.array(audio_descriptor)}
)
prediction = next(prediction_generator)
```

Sources: [spleeter/separator.py:185-189]()

### 4. Mask Application and Optional Filtering

The generated masks are applied to the original spectrogram to create source-specific spectrograms. If Multi-channel Wiener Filtering (MWF) is enabled, an additional filtering step is applied to improve separation quality.

```python
# MWF is configured during estimator creation
params["MWF"] = MWF
estimator = tf.estimator.Estimator(
    model_fn=model_fn, model_dir=params["model_dir"], params=params, config=config
)
```

Sources: [spleeter/separator.py:61-69]()

### 5. Inverse STFT and Output Generation

Spectrograms are converted back to waveforms using Inverse STFT. The output is a dictionary mapping instrument names to separated waveforms.

```python
# Result is returned from TensorFlow model
prediction.pop("audio_id")
return prediction  # Dictionary of separated waveforms
```

Sources: [spleeter/separator.py:189-191]()

### 6. Saving Separated Sources

Finally, separated waveforms are saved to disk using the configured audio adapter and codec.

```python
for instrument, data in sources.items():
    path = join(
        destination,
        filename_format.format(
            filename=filename,
            instrument=instrument,
            foldername=foldername,
            codec=codec,
        ),
    )
    # ...
    audio_adapter.save(path, data, self._sample_rate, codec, bitrate)
```

Sources: [spleeter/separator.py:319-346]()

## Tensor Operations

Several tensor manipulation utilities support the audio processing pipeline:

### Padding and Reshaping

To handle variable-length inputs, audio data is often padded and reshaped to fit the model's requirements:

```mermaid
flowchart LR
    Input["Input Tensor"] --> Pad["Pad to Multiple of Segment Length"]
    Pad --> Reshape["Reshape for Model Input"]
    Reshape --> Process["Process Through Model"]
    Process --> UnReshape["Reshape to Original Dimensions"]
```

Sources: [spleeter/utils/tensor.py:96-126](), [spleeter/utils/tensor.py:129-138]()

### Tensor Function Application

The model applies processing functions to tensors for each instrument:

```mermaid
flowchart TD
    InputTensor["Input Tensor (Spectrogram)"] --> FunctionApplication["apply() Function"]
    Instruments["Instrument Names"] --> FunctionApplication
    Function["Processing Function (U-Net/BLSTM)"] --> FunctionApplication
    
    FunctionApplication --> |"For each instrument"| OutputDict["Output Dictionary"]
    OutputDict --> |"Contains"| Instr1["instrument1_spectrogram"]
    OutputDict --> |"Contains"| Instr2["instrument2_spectrogram"]
    OutputDict --> |"Contains"| InstrN["instrumentN_spectrogram"]
```

Sources: [spleeter/model/functions/__init__.py:19-48]()

## Performance Considerations

The audio processing pipeline includes several optimizations for performance:

1. **Multiprocessing**: Optional parallel processing for saving output files
2. **GPU Acceleration**: TensorFlow operations leverage GPU when available
3. **Memory Management**: Controlled GPU memory fraction (0.7) to prevent out-of-memory errors
4. **Batch Processing**: Support for processing multiple segments concurrently

```python
# GPU configuration for TensorFlow
session_config = tf.compat.v1.ConfigProto()
session_config.gpu_options.per_process_gpu_memory_fraction = 0.7
```

Sources: [spleeter/separator.py:63-65]()

## Summary

Spleeter's audio processing pipeline transforms input audio into separated instrument stems through a series of carefully orchestrated steps. The `Separator` class coordinates this process, leveraging TensorFlow for the computationally intensive spectral processing and mask generation steps. The pipeline's modular design allows for flexibility in audio formats, separation configurations, and output options.

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/model/__init__.py](spleeter/model/__init__.py)
- [spleeter/model/functions/blstm.py](spleeter/model/functions/blstm.py)
- [spleeter/model/functions/unet.py](spleeter/model/functions/unet.py)

</details>



This document provides a technical overview of the neural network architectures used in Spleeter for music source separation. We focus specifically on the model architectures, their implementations, and how they are integrated into the overall separation pipeline. For information about the audio processing pipeline, see [Audio Processing Pipeline](#3.1), and for training custom models, refer to [Training Custom Models](#4.1).

## Architecture Overview

Spleeter supports two main neural network architectures for source separation:

1. **U-Net** - A convolutional/deconvolutional network with skip connections (default architecture)
2. **BLSTM** - A bidirectional LSTM network

Both architectures take spectrograms as input and output separated source spectrograms or masks that are applied to the input spectrogram.

```mermaid
flowchart TD
    subgraph "Neural Network Architectures"
        Input["Input Spectrogram"] --> ModelSelect["Model Selection"]
        ModelSelect --> UNet["U-Net Model"]
        ModelSelect --> BLSTM["BLSTM Model"]
        UNet --> Output["Output Masks/Spectrograms"]
        BLSTM --> Output
    end
    
    subgraph "Model Integration"
        EstimatorBuilder["EstimatorSpecBuilder"] --> |"Builds"| ModelFn["model_fn"]
        ModelFn --> |"Selects"| ModelType["get_model_function()"]
        ModelType --> |"Loads"| ModelImplementation["model implementation (unet/blstm)"]
        ModelImplementation --> |"Creates"| SeparatedOutputs["Separated Outputs"]
    end
```

Sources: [spleeter/model/__init__.py:27-48](), [spleeter/model/functions/unet.py:45-62](), [spleeter/model/functions/blstm.py:47-67]()

## U-Net Architecture

The U-Net architecture is the default model used in Spleeter, based on the approach described in "Singing voice separation with deep u-net convolutional networks" (ISMIR 2017). This architecture is particularly effective for spectrogram-based source separation tasks.

### Structure

The U-Net follows an encoder-decoder design with skip connections:

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Conv1["Conv2D (5×5, 16 filters)"]
    Conv1 --> BatchNorm1["BatchNormalization"]
    BatchNorm1 --> Activation1["Activation (LeakyReLU)"]
    
    Activation1 --> Conv2["Conv2D (5×5, 32 filters)"]
    Conv2 --> BatchNorm2["BatchNormalization"]
    BatchNorm2 --> Activation2["Activation (LeakyReLU)"]
    
    Activation2 --> Conv3["Conv2D (5×5, 64 filters)"]
    Conv3 --> BatchNorm3["BatchNormalization"]
    BatchNorm3 --> Activation3["Activation (LeakyReLU)"]
    
    Activation3 --> Conv4["Conv2D (5×5, 128 filters)"]
    Conv4 --> BatchNorm4["BatchNormalization"]
    BatchNorm4 --> Activation4["Activation (LeakyReLU)"]
    
    Activation4 --> Conv5["Conv2D (5×5, 256 filters)"]
    Conv5 --> BatchNorm5["BatchNormalization"]
    BatchNorm5 --> Activation5["Activation (LeakyReLU)"]
    
    Activation5 --> Conv6["Conv2D (5×5, 512 filters)"]
    Conv6 --> BatchNorm6["BatchNormalization"]
    BatchNorm6 --> Activation6["Activation (LeakyReLU)"]
    
    Activation6 --> Deconv1["Conv2DTranspose (5×5, 256 filters)"]
    Deconv1 --> DeconvActivation1["Activation (ReLU)"]
    DeconvActivation1 --> BatchNorm7["BatchNormalization"]
    BatchNorm7 --> Dropout1["Dropout (0.5)"]
    Dropout1 --> Concat1["Concatenate"]
    Activation5 --> Concat1
    
    Concat1 --> Deconv2["Conv2DTranspose (5×5, 128 filters)"]
    Deconv2 --> DeconvActivation2["Activation (ReLU)"]
    DeconvActivation2 --> BatchNorm8["BatchNormalization"]
    BatchNorm8 --> Dropout2["Dropout (0.5)"]
    Dropout2 --> Concat2["Concatenate"]
    Activation4 --> Concat2
    
    Concat2 --> Deconv3["Conv2DTranspose (5×5, 64 filters)"]
    Deconv3 --> DeconvActivation3["Activation (ReLU)"]
    DeconvActivation3 --> BatchNorm9["BatchNormalization"]
    BatchNorm9 --> Dropout3["Dropout (0.5)"]
    Dropout3 --> Concat3["Concatenate"]
    Activation3 --> Concat3
    
    Concat3 --> Deconv4["Conv2DTranspose (5×5, 32 filters)"]
    Deconv4 --> DeconvActivation4["Activation (ReLU)"]
    DeconvActivation4 --> BatchNorm10["BatchNormalization"]
    BatchNorm10 --> Concat4["Concatenate"]
    Activation2 --> Concat4
    
    Concat4 --> Deconv5["Conv2DTranspose (5×5, 16 filters)"]
    Deconv5 --> DeconvActivation5["Activation (ReLU)"]
    DeconvActivation5 --> BatchNorm11["BatchNormalization"]
    BatchNorm11 --> Concat5["Concatenate"]
    Activation1 --> Concat5
    
    Concat5 --> Deconv6["Conv2DTranspose (5×5, 1 filter)"]
    Deconv6 --> DeconvActivation6["Activation (ReLU)"]
    DeconvActivation6 --> BatchNorm12["BatchNormalization"]
    
    BatchNorm12 --> FinalConv["Conv2D (4×4, 2 filters, dilation=(2,2))"]
    FinalConv --> |"Sigmoid"| Mask["Source Mask"]
    
    Mask --> Multiply["Multiply"]
    Input --> Multiply
    
    Multiply --> Output["Source Spectrogram"]
```

Sources: [spleeter/model/functions/unet.py:82-196]()

### Implementation Details

The U-Net implementation consists of:

1. **Encoder**: 6 downsampling convolution layers with filter counts [16, 32, 64, 128, 256, 512]
2. **Decoder**: 6 upsampling transposed convolution layers with decreasing filter counts
3. **Skip connections**: Concatenating corresponding encoder outputs to decoder inputs
4. **Final layers**: A dilation convolution with sigmoid activation to produce the mask

Key characteristics:
- All convolutions use 5×5 kernels with stride (2,2)
- BatchNormalization is applied after each convolutional layer
- LeakyReLU activation (α=0.2) for downsampling, ReLU for upsampling (configurable)
- Dropout (rate=0.5) applied in the decoder path to prevent overfitting
- He uniform initialization for all kernels

The U-Net can function in two modes:
1. **Standard mode**: Outputs a mask that is multiplied with the input spectrogram
2. **Logit mode**: Outputs logits that can be used with softmax for multi-instrument separation

Sources: [spleeter/model/functions/unet.py:82-196]()

### Multi-instrument Softmax Variant

For separating multiple instruments simultaneously, Spleeter offers a `softmax_unet` variant which:

1. Creates a separate mask for each instrument using the U-Net
2. Applies softmax across all masks to ensure they sum to 1 at each time-frequency bin
3. Multiplies each mask with the input spectrogram to get source spectrograms

```mermaid
flowchart LR
    Input["Input Spectrogram"] --> UNet1["U-Net (Instrument 1)"]
    Input --> UNet2["U-Net (Instrument 2)"]
    Input --> UNetN["U-Net (Instrument N)"]
    
    UNet1 --> LogitMask1["Logit Mask 1"]
    UNet2 --> LogitMask2["Logit Mask 2"]
    UNetN --> LogitMaskN["Logit Mask N"]
    
    LogitMask1 --> Softmax["Softmax Layer"]
    LogitMask2 --> Softmax
    LogitMaskN --> Softmax
    
    Softmax --> Mask1["Mask 1"]
    Softmax --> Mask2["Mask 2"]
    Softmax --> MaskN["Mask N"]
    
    Mask1 --> Multiply1["Multiply"]
    Mask2 --> Multiply2["Multiply"]
    MaskN --> MultiplyN["Multiply"]
    
    Input --> Multiply1
    Input --> Multiply2
    Input --> MultiplyN
    
    Multiply1 --> Output1["Source 1 Spectrogram"]
    Multiply2 --> Output2["Source 2 Spectrogram"]
    MultiplyN --> OutputN["Source N Spectrogram"]
```

Sources: [spleeter/model/functions/unet.py:206-240]()

## BLSTM Architecture

The BLSTM (Bidirectional Long Short-Term Memory) architecture in Spleeter is based on the approach described by Uhlich et al. in "Improving music source separation based on deep neural networks through data augmentation and network blending" (ICASSP, 2017).

### Structure

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Flatten["TimeDistributed(Flatten)"]
    Flatten --> BLSTM1["Bidirectional LSTM (250 units)"]
    BLSTM1 --> BLSTM2["Bidirectional LSTM (250 units)"]
    BLSTM2 --> BLSTM3["Bidirectional LSTM (250 units)"]
    BLSTM3 --> Dense["TimeDistributed(Dense)"]
    Dense --> Reshape["TimeDistributed(Reshape)"]
    Reshape --> Output["Output Spectrogram"]
```

Sources: [spleeter/model/functions/blstm.py:47-91]()

### Implementation Details

The BLSTM implementation consists of:

1. **Input processing**: TimeDistributed Flatten layer to process each time step
2. **LSTM layers**: 3 bidirectional LSTM layers, each with 250 units by default
3. **Output processing**: TimeDistributed Dense layer followed by a Reshape to restore original dimensions

Key characteristics:
- Uses CuDNNLSTM for performance optimization on GPU
- He uniform initialization for weights
- ReLU activation in the Dense layer
- Returns full sequences from each LSTM layer

The BLSTM architecture processes the entire spectrogram as a time series, with each time step corresponding to a spectrogram frame. This approach allows the model to capture temporal dependencies in the audio.

Sources: [spleeter/model/functions/blstm.py:47-91]()

## Model Selection and Integration

Spleeter dynamically selects and instantiates the appropriate model architecture based on the configuration parameters.

### Model Function Selection

Models are loaded through the `get_model_function` function which dynamically imports the specified model implementation:

```mermaid
flowchart TD
    Config["Model Configuration"] --> |"model_type"| GetModelFunction["get_model_function()"]
    GetModelFunction --> |"Imports"| ModulePath["model.functions.[path]"]
    ModulePath --> |"Returns"| ModelFunction["Model Function (unet/blstm)"]
    ModelFunction --> |"Applied to"| InputTensor["Input Tensor"]
    InputTensor --> |"Produces"| OutputDict["Output Dictionary"]
```

Sources: [spleeter/model/__init__.py:27-48]()

### EstimatorSpecBuilder Integration

The `EstimatorSpecBuilder` class orchestrates the entire model lifecycle:

1. **Model creation**: Dynamically loads the model function and applies it to the input spectrogram
2. **Mask generation**: Processes model outputs to produce source masks
3. **Source separation**: Applies masks to the input STFT and performs inverse STFT
4. **Training/evaluation**: Handles loss calculation, optimization, and metrics

```mermaid
flowchart TD
    Features["Features Dict"] --> EstimatorSpecBuilder["EstimatorSpecBuilder"]
    Params["Parameters Dict"] --> EstimatorSpecBuilder
    
    EstimatorSpecBuilder --> ModelOutputs["_build_model_outputs()"]
    ModelOutputs --> |"Calls"| GetModelFunction["get_model_function()"]
    GetModelFunction --> |"Returns"| ModelFunction["Model Function"]
    ModelFunction --> |"Produces"| OutputDict["Model Outputs Dict"]
    
    OutputDict --> BuildMasks["_build_masks()"]
    BuildMasks --> Masks["Source Masks"]
    
    Masks --> BuildMaskedSTFTs["_build_masked_stfts()"]
    BuildMaskedSTFTs --> MaskedSTFTs["Masked STFTs"]
    
    MaskedSTFTs --> BuildOutputs["_build_outputs()"]
    BuildOutputs --> |"MWF=False"| ManualOutput["_build_manual_output_waveform()"]
    BuildOutputs --> |"MWF=True"| MWFOutput["_build_mwf_output_waveform()"]
    
    ManualOutput --> InverseSTFT["_inverse_stft()"]
    MWFOutput --> WienerFilter["Norbert Wiener Filter"]
    WienerFilter --> InverseSTFT
    
    InverseSTFT --> OutputWaveforms["Output Waveforms Dict"]
```

Sources: [spleeter/model/__init__.py:89-507]()

## Model Configuration Parameters

The neural network architectures can be configured through various parameters:

| Parameter | Description | Default | Affects |
|-----------|-------------|---------|---------|
| `model.type` | Model architecture to use | `"unet.unet"` | Model selection |
| `model.params.conv_n_filters` | Filter counts for U-Net | `[16, 32, 64, 128, 256, 512]` | U-Net complexity |
| `model.params.conv_activation` | Activation for encoder | `"LeakyReLU"` | U-Net encoder |
| `model.params.deconv_activation` | Activation for decoder | `"ReLU"` | U-Net decoder |
| `model.params.lstm_units` | Units per LSTM layer | `250` | BLSTM complexity |
| `separation_exponent` | Exponent for mask computation | N/A | Separation quality |
| `mask_extension` | Method for mask extension | `"average"` | Frequency extension |
| `MWF` | Whether to use Wiener filtering | `false` | Post-processing |

Sources: [spleeter/model/functions/unet.py:46-79](), [spleeter/model/functions/blstm.py:67-68](), [spleeter/model/__init__.py:392-423](), [spleeter/model/__init__.py:500-503]()

## Inference Process

During inference (prediction), the models go through the following steps:

1. **Input processing**: 
   - Convert waveform to STFT
   - Compute magnitude spectrogram
   - Pad and partition into frames

2. **Model application**:
   - Apply selected neural network to generate spectrograms or masks
   - For multiple instruments, apply softmax to ensure masks sum to 1

3. **Output processing**:
   - Generate full-frequency masks (extend if needed)
   - Apply masks to input STFT
   - Optionally apply multi-channel Wiener filtering
   - Convert back to waveform using inverse STFT

This process is handled by the `build_predict_model` method of the `EstimatorSpecBuilder` class.

Sources: [spleeter/model/__init__.py:512-526](), [spleeter/model/__init__.py:392-423](), [spleeter/model/__init__.py:485-507]()

---

# Page: Dataset Handling

# Dataset Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/dataset.py](spleeter/dataset.py)
- [tests/test_command.py](tests/test_command.py)
- [tests/test_ffmpeg_adapter.py](tests/test_ffmpeg_adapter.py)
- [tests/test_train.py](tests/test_train.py)

</details>



This page documents how Spleeter processes and manages audio datasets for training music source separation models. The dataset handling system transforms raw audio files into formatted TensorFlow datasets that feed the neural network training process. For information about training custom models, see [Training Custom Models](#4.1).

## Overview of Dataset Handling

Spleeter's dataset handling system is responsible for building data preprocessing pipelines using TensorFlow's data API. It performs critical operations including audio loading, spectrogram computation, feature extraction, data augmentation, and caching. The system transforms raw audio files into properly formatted input/output pairs where:

- **Input**: A dictionary containing the mixed audio spectrogram (the full song)
- **Output**: A dictionary containing spectrograms of each isolated track (the ground truth stems)

```mermaid
flowchart TD
    AudioFiles["Audio Files (MP3/WAV)"] --> CSVMetadata["CSV Metadata File"]
    CSVMetadata --> DatasetBuilder["DatasetBuilder"]
    AudioFiles --> DatasetBuilder
    DatasetBuilder --> Preprocessing["Data Preprocessing"]
    Preprocessing --> CacheStorage["Optional Cache Storage"]
    CacheStorage --> TFDataset["TensorFlow Dataset"]
    TFDataset --> Training["Model Training"]
    
    subgraph "Dataset Pipeline"
        Preprocessing --> |"1"| LoadAudio["Load Audio"]
        LoadAudio --> |"2"| ComputeSpectrograms["Compute Spectrograms"]
        ComputeSpectrograms --> |"3"| TimeSegmentation["Time Segmentation"]
        TimeSegmentation --> |"4"| DataAugmentation["Optional Data Augmentation"]
        DataAugmentation --> |"5"| FormatOutput["Format Input/Output Pairs"]
    end
```

Sources: [spleeter/dataset.py:14-46](), [spleeter/dataset.py:518-607]()

## Dataset Structure and Format

Spleeter expects training and validation data to be organized in a specific structure. The dataset consists of audio files for each instrument plus a CSV file describing the dataset.

### CSV Metadata Format

The CSV file must contain:
- `mix_path`: Path to the mixed audio file
- `{instrument}_path`: Path to each isolated instrument (one column per instrument)
- `duration`: Duration of the audio in seconds

```
mix_path,vocals_path,other_path,duration
train/song0/mix.wav,train/song0/vocals.wav,train/song0/other.wav,6.0
train/song1/mix.wav,train/song1/vocals.wav,train/song1/other.wav,6.0
```

### Folder Structure

A typical dataset folder structure:

```
dataset/
├── train/
│   ├── song0/
│   │   ├── mix.wav
│   │   ├── vocals.wav
│   │   ├── bass.wav
│   │   ├── drums.wav
│   │   └── other.wav
│   ├── song1/
│   │   ├── ...
│   └── train.csv
└── validation/
    ├── song2/
    │   ├── ...
    └── validation.csv
```

Sources: [tests/test_train.py:50-81](), [spleeter/dataset.py:530-532]()

## Dataset Builder Architecture

The dataset handling system is built around two main classes:
- `DatasetBuilder`: Responsible for the complete dataset building pipeline
- `InstrumentDatasetBuilder`: Handles instrument-specific processing

```mermaid
classDiagram
    class DatasetBuilder {
        -_T: int
        -_F: int
        -_sample_rate: int
        -_frame_length: int
        -_frame_step: int
        -_mix_name: str
        -_n_channels: int
        -_instruments: list
        -_chunk_duration: float
        -_audio_adapter: AudioAdapter
        +build(csv_path, batch_size, etc...)
        +compute_segments(dataset, n_chunks_per_song)
        +cache(dataset, cache, wait)
        +instruments()
    }
    
    class InstrumentDatasetBuilder {
        -_parent: DatasetBuilder
        -_instrument: str
        -_spectrogram_key: str
        -_min_spectrogram_key: str
        -_max_spectrogram_key: str
        +load_waveform(sample)
        +compute_spectrogram(sample)
        +filter_frequencies(sample)
        +convert_to_uint(sample)
        +filter_infinity(sample)
        +convert_to_float32(sample)
        +time_crop(sample)
        +filter_shape(sample)
        +reshape_spectrogram(sample)
    }
    
    DatasetBuilder --> InstrumentDatasetBuilder : creates
    DatasetBuilder --> "AudioAdapter" : uses
```

Sources: [spleeter/dataset.py:131-255](), [spleeter/dataset.py:258-607]()

## Dataset Building Process

The `build()` method of `DatasetBuilder` orchestrates the creation of a TensorFlow dataset through a series of transformations:

```mermaid
flowchart TD
    CSVInput["CSV Input"] --> Segments["Compute Segments"]
    Segments --> ExpandPath["Expand Audio Paths"]
    ExpandPath --> AudioProcessing["Audio Processing"]
    
    subgraph "Audio Processing"
        LoadWaveform["Load Waveform"] --> FilterError["Filter Errors"]
        FilterError --> ComputeSpectrogram["Compute Spectrogram"]
        ComputeSpectrogram --> FilterFrequencies["Filter Frequencies"]
    end
    
    AudioProcessing --> ConvertToUint["Convert to UInt (Optional)"]
    ConvertToUint --> CacheDataset["Cache Dataset (Optional)"]
    CacheDataset --> HarmonizeSpectrogram["Harmonize Spectrogram"]
    HarmonizeSpectrogram --> FilterShortSegments["Filter Short Segments"]
    FilterShortSegments --> TimeCrop["Time Crop"]
    TimeCrop --> ConvertToFloat["Convert Back to Float (Optional)"]
    ConvertToFloat --> DataAug["Data Augmentation (Optional)"]
    DataAug --> FilterShape["Filter by Shape"]
    FilterShape --> MapFeatures["Map Features"]
    MapFeatures --> BatchData["Batch Data"]
    BatchData --> Output["TensorFlow Dataset"]
```

Sources: [spleeter/dataset.py:518-607]()

### Key Configuration Parameters

The dataset building process accepts various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `csv_path` | Path to the CSV file describing the dataset | (Required) |
| `batch_size` | Number of samples per batch | 8 |
| `shuffle` | Whether to shuffle the dataset | True |
| `convert_to_uint` | Whether to convert to uint before caching | True |
| `random_data_augmentation` | Whether to apply data augmentation | False |
| `random_time_crop` | Whether to randomly crop in time domain | True |
| `infinite_generator` | Whether to repeat the dataset indefinitely | True |
| `cache_directory` | Directory to cache preprocessed data | None |
| `wait_for_cache` | Whether to wait for cache to be available | False |
| `num_parallel_calls` | Number of parallel calls for data loading | 4 |
| `n_chunks_per_song` | Number of chunks to extract per song | 2 |

Sources: [spleeter/dataset.py:517-530](), [spleeter/dataset.py:60-94]()

## Data Segmentation

Spleeter segments songs into fixed-length chunks during dataset creation. This is necessary because:
1. Training requires fixed-size inputs
2. Memory constraints prevent loading entire songs
3. Increasing training data variety improves model performance

The `compute_segments` method creates chunks based on the `n_chunks_per_song` parameter:

- If `n_chunks_per_song = 1`: Takes the central segment of each song
- If `n_chunks_per_song > 1`: Divides the song into evenly spaced segments

Each segment has a duration specified by the `chunk_duration` configuration parameter (default is 20 seconds).

Sources: [spleeter/dataset.py:418-469]()

## Data Augmentation

To improve model generalization, Spleeter includes two data augmentation techniques:

1. **Random Time Stretching**: Randomly stretches or compresses the audio in time (factors between 0.9 and 1.1)
2. **Random Pitch Shifting**: Randomly shifts the pitch up or down (shifts between -1.0 and 1.0 semitones)

These augmentations are applied synchronously to both the mix and the isolated tracks to maintain alignment.

```mermaid
flowchart LR
    Input["Input Spectrogram"] --> TimeStretch["Random Time Stretch (0.9-1.1x)"]
    TimeStretch --> PitchShift["Random Pitch Shift (±1 semitone)"]
    PitchShift --> Output["Augmented Spectrogram"]
```

Sources: [spleeter/dataset.py:380-405](), [spleeter/dataset.py:592-596]()

## Dataset Caching

Preprocessing audio data is computationally expensive. Spleeter includes a caching mechanism to avoid repeated processing:

1. Preprocessed data can be stored in a cache directory
2. The cache is created after audio loading and spectrogram computation
3. Data is converted to uint format before caching to save space
4. The system can wait for cache to be available if another process is creating it

This approach significantly speeds up training when using the same dataset multiple times.

Sources: [spleeter/dataset.py:489-515](), [spleeter/dataset.py:558]()

## Training and Validation Dataset Generation

Spleeter provides two helper functions for creating datasets:

1. `get_training_dataset`: Creates a dataset with data augmentation and random chunking for training
2. `get_validation_dataset`: Creates a dataset with fixed central segments for validation

```mermaid
flowchart TD
    Audio["Audio Files"] --> TrainingCSV["Training CSV"]
    Audio --> ValidationCSV["Validation CSV"]
    
    TrainingCSV --> TrainingBuilder["get_training_dataset()"]
    ValidationCSV --> ValidationBuilder["get_validation_dataset()"]
    
    TrainingBuilder --> |"Augmentation = True\nRandom chunks = True"| TrainDataset["Training Dataset"]
    ValidationBuilder --> |"Augmentation = False\nCentral chunks only"| ValidationDataset["Validation Dataset"]
    
    TrainDataset --> ModelFit["Model Training"]
    ValidationDataset --> ModelEval["Model Evaluation"]
```

Sources: [spleeter/dataset.py:60-128]()

## Example Dataset Usage

Below is an example of how Spleeter creates and uses a dataset during the training process:

1. Define audio parameters (sample rate, frame length, instruments, etc.)
2. Create a CSV file describing the dataset
3. Call `get_training_dataset` to build the training pipeline
4. Call `get_validation_dataset` to build the validation pipeline
5. Pass these datasets to the TensorFlow model training function

The test suite includes a `generate_fake_training_dataset` function that demonstrates how to create a dataset for testing purposes:

1. Create a directory structure
2. Generate random audio files for each instrument
3. Create a CSV file listing all the generated files

Sources: [tests/test_train.py:50-81](), [tests/test_train.py:84-118]()

## Performance Considerations

When working with large datasets, consider the following performance optimizations:

1. **Enable caching**: Set `cache_directory` to avoid repeated preprocessing
2. **Adjust batch size**: Larger batches improve GPU utilization but require more memory
3. **Tune parallel calls**: Increase `num_parallel_calls` on systems with many CPU cores
4. **Optimize chunk duration**: Shorter chunks increase variety but add processing overhead
5. **Limit frequency bins**: Reducing `F` parameter decreases memory usage but may reduce separation quality

For more information on performance optimization, see [Performance Optimization](#4.2).

Sources: [spleeter/dataset.py:558](), [spleeter/dataset.py:546-553]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [spleeter/dataset.py](spleeter/dataset.py)
- [tests/test_command.py](tests/test_command.py)
- [tests/test_ffmpeg_adapter.py](tests/test_ffmpeg_adapter.py)
- [tests/test_train.py](tests/test_train.py)

</details>



This document covers advanced use cases and features of Spleeter, including training custom models, optimizing performance, and evaluating separation quality. This guide assumes familiarity with basic Spleeter usage. For basic usage through the command line interface, refer to [Command Line Interface](#1.2). For using Spleeter as a Python library, see [Python API](#1.3).

## Training Custom Models

While Spleeter comes with pre-trained models, you can train your own separation models if you have a dataset of isolated sources. This section explains the dataset requirements, training configuration, and execution process.

### Dataset Structure and Preparation

Custom training requires a dataset with isolated stems (vocals, drums, bass, etc.). Spleeter expects a specific directory structure and CSV files that describe the dataset contents.

```mermaid
graph TD
    DataDir["Dataset Directory"] --> TrainDir["train/"]
    TrainDir --> CSVFile["train.csv"]
    TrainDir --> SongDirs["Song Directories"]
    SongDirs --> Song1["song1/"]
    SongDirs --> Song2["song2/"]
    Song1 --> Mix1["mix.wav"]
    Song1 --> Vocals1["vocals.wav"]
    Song1 --> Other1["other.wav"]
    
    CSVFile --> DataFrame["Pandas DataFrame"]
    DataFrame --> MixPath["mix_path column"]
    DataFrame --> VocalsPath["vocals_path column"]
    DataFrame --> OtherPath["other_path column"]
    DataFrame --> Duration["duration column"]
```

Sources: [spleeter/dataset.py:60-94](), [tests/test_train.py:50-81]()

The CSV file should contain paths to each audio file and track duration:

| mix_path | vocals_path | other_path | duration |
|----------|-------------|------------|----------|
| train/song1/mix.wav | train/song1/vocals.wav | train/song1/other.wav | 300.5 |
| train/song2/mix.wav | train/song2/vocals.wav | train/song2/other.wav | 245.2 |

Sources: [tests/test_train.py:65-81]()

The `DatasetBuilder` class handles dataset processing, including loading audio, computing spectrograms, and applying data augmentation. It creates an efficient TensorFlow data pipeline for training.

```mermaid
flowchart LR
    Dataset["Dataset CSV"] --> Build["DatasetBuilder.build()"]
    Build --> ComputeSegments["compute_segments()"]
    ComputeSegments --> LoadWaveform["load_waveform()"]
    LoadWaveform --> ComputeSpectrogram["compute_spectrogram()"]
    ComputeSpectrogram --> FilterFrequencies["filter_frequencies()"]
    FilterFrequencies --> Cache["cache()"]
    Cache --> DataAugmentation["random_time_stretch()/random_pitch_shift()"]
    DataAugmentation --> MapFeatures["map_features()"]
    MapFeatures --> BatchProcessing["batch()"]
    BatchProcessing --> TrainingDataset["Final Training Dataset"]
```

Sources: [spleeter/dataset.py:258-607](), [spleeter/dataset.py:131-256]()

### Training Configuration

Training requires a JSON configuration file that specifies model architecture, audio parameters, and training settings. Here's the structure of the configuration file:

```mermaid
graph TD
    Config["Training Configuration"] --> AudioParams["Audio Parameters"]
    Config --> ModelParams["Model Parameters"]
    Config --> TrainingParams["Training Parameters"]
    Config --> DataParams["Data Parameters"]
    
    AudioParams --> SampleRate["sample_rate: 44100"]
    AudioParams --> FrameLength["frame_length: 4096"]
    AudioParams --> FrameStep["frame_step: 1024"]
    AudioParams --> Channels["n_channels: 2"]
    AudioParams --> InstrumentList["instrument_list: ['vocals', 'other']"]
    
    ModelParams --> ModelType["type: 'unet.unet'"]
    ModelParams --> Activation["conv_activation: 'ELU'"]
    
    TrainingParams --> LearningRate["learning_rate: 1e-4"]
    TrainingParams --> BatchSize["batch_size: 2"]
    TrainingParams --> MaxSteps["train_max_steps: 10000"]
    
    DataParams --> TrainCSV["train_csv: path/to/train.csv"]
    DataParams --> ValidationCSV["validation_csv: path/to/validation.csv"]
    DataParams --> CachePath["training_cache: path/to/cache"]
    DataParams --> ChunkDuration["chunk_duration: 4"]
```

Sources: [tests/test_train.py:23-47]()

### Running the Training Process

To train a custom model, use the `train` command with your configuration file:

```
spleeter train -p config.json -d /path/to/dataset --verbose
```

The training process builds the dataset pipeline, creates the model (UNet or BLSTM), trains it with TensorFlow, and saves model checkpoints that can be used for separation.

```mermaid
flowchart LR
    ConfigFile["JSON Config File"] --> CLI["spleeter train command"]
    CLI --> BuildDataset["Build Dataset"]
    BuildDataset --> TrainDataset["Training Dataset"]
    BuildDataset --> ValidationDataset["Validation Dataset"]
    TrainDataset --> ModelTraining["Model Training"]
    ValidationDataset --> ModelTraining
    ModelTraining --> SaveCheckpoints["Save Model Checkpoints"]
    SaveCheckpoints --> ModelDir["model_dir/*.ckpt"]
```

Sources: [tests/test_train.py:84-118]()

Model checkpoints are saved based on the `save_checkpoints_steps` parameter in your configuration. You can monitor training progress with TensorFlow metrics.

## Performance Optimization

Spleeter offers several options for optimizing performance, particularly for processing large audio files or for real-time applications.

### Processing Options

The main performance optimization options include:

```mermaid
graph TD
    Performance["Performance Optimization"] --> GPUAccel["GPU Acceleration"]
    Performance --> BatchProc["Batch Processing"]
    Performance --> ChunkSize["Chunk Size Control"]
    Performance --> MWFToggle["MWF Toggle"]
    
    GPUAccel --> TensorflowGPU["Tensorflow GPU Support"]
    GPUAccel --> DockerGPU["Docker GPU Image"]
    
    BatchProc --> ParallelProcessing["Parallel Processing"]
    BatchProc --> LargerBatchSize["Larger Batch Size"]
    
    ChunkSize --> MemoryUsage["Reduced Memory Usage"]
    ChunkSize --> ProcessingSpeed["Balanced Processing Speed"]
    
    MWFToggle --> DisableMWF["Disable for Speed"]
    MWFToggle --> EnableMWF["Enable for Quality"]
```

Sources: [README.md:19](), [README.md:60-61]()

### GPU Acceleration

For significantly faster processing (up to 100x real-time for 4-stem separation), Spleeter can utilize GPU acceleration with a compatible NVIDIA GPU.

Spleeter automatically detects and uses available GPUs when TensorFlow with GPU support is installed. For Docker users, a specific GPU image is available:

```
docker run -it --gpus all deezer/spleeter:gpu separate -o /output audio_example.mp3
```

Sources: [README.md:19](), [README.md:62-66]()

### Batch Processing and Memory Management

For processing multiple audio files or large files efficiently:

1. **Chunk Duration**: The `chunk_duration` parameter in the training configuration controls how audio is split into manageable chunks to reduce memory usage
2. **Batch Size**: Increasing `batch_size` can improve processing efficiency, especially on GPUs
3. **Caching**: The `cache` method in `DatasetBuilder` enables caching of preprocessed audio to speed up training

```mermaid
flowchart LR
    Audio["Audio Files"] --> ExpandPath["expand_path()"]
    ExpandPath --> LoadWaveform["load_waveform()"]
    LoadWaveform --> Chunking["compute_segments()"]
    Chunking --> BatchCreation["batch()"]
    BatchCreation --> ProcessingPipeline["Processing Pipeline"]
    
    subgraph "Memory Optimization"
        LoadWaveform
        Chunking
    end
    
    subgraph "Performance Optimization"
        BatchCreation
        ProcessingPipeline
    end
```

Sources: [spleeter/dataset.py:418-469](), [spleeter/dataset.py:489-515](), [spleeter/dataset.py:517-607]()

The `num_parallel_calls` parameter in `DatasetBuilder.build()` controls parallel processing, which can significantly improve performance on multi-core systems.

### Multi-channel Wiener Filtering

Multi-channel Wiener Filtering (MWF) improves separation quality but increases processing time. For maximum speed, disable MWF. When quality is more important than processing speed, enable it.

## Evaluation

Evaluating separation quality and performance is crucial, especially when working with custom-trained models.

### Separation Quality Metrics

The standard metrics for evaluating source separation quality are:

```mermaid
flowchart LR
    Reference["Reference Stems"] --> ReferenceWaveform["Reference Waveforms"]
    MixAudio["Mix Audio"] --> Separation["Spleeter Separation"]
    Separation --> PredictedStems["Predicted Stems"]
    
    ReferenceWaveform --> Comparison["Metrics Computation"]
    PredictedStems --> Comparison
    
    Comparison --> SDR["SDR (Source to Distortion Ratio)"]
    Comparison --> SIR["SIR (Source to Interference Ratio)"]
    Comparison --> SAR["SAR (Source to Artifacts Ratio)"]
```

Sources: [README.md:15-19]()

Spleeter's pre-trained models have been evaluated on the [musdb](https://sigsep.github.io/datasets/musdb.html) dataset, which is a standard benchmark for source separation.

### Performance Benchmarking

To benchmark Spleeter's performance, you can measure:

1. **Processing Time**: The time taken to separate audio files
2. **Memory Usage**: Peak memory consumption during separation
3. **Throughput**: Number of audio files or audio duration processed per unit time

The `FFMPEGProcessAudioAdapter` class provides methods for loading and saving audio that can be used in benchmarking:

```mermaid
flowchart LR
    AudioFile["Audio File"] --> FFMPEGAdapter["FFMPEGProcessAudioAdapter"]
    FFMPEGAdapter --> Load["load()"]
    Load --> Waveform["Waveform Array"]
    
    Separator["Separator"] --> Separate["separate()"]
    Waveform --> Separate
    Separate --> SeparatedAudio["Separated Stems"]
    
    SeparatedAudio --> Save["save()"]
    Save --> OutputFiles["Output Files"]
    
    subgraph "Performance Measurement Points"
        LoadTime["Time load()"]
        SeparateTime["Time separate()"]
        SaveTime["Time save()"]
        TotalTime["Total Processing Time"]
        MemoryUsage["Memory Usage"]
    end
```

Sources: [tests/test_ffmpeg_adapter.py:32-79]()

## Advanced Configuration Options

### Audio Processing Parameters

For specialized audio processing needs, you can adjust parameters in your configuration file:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sample_rate` | Audio sample rate | 44100 |
| `frame_length` | STFT frame length | 4096 |
| `frame_step` | STFT hop length | 1024 |
| `T` | Time dimension of spectrogram patches | 512 |
| `F` | Frequency dimension of spectrogram patches | 1024 |
| `chunk_duration` | Duration of audio chunks in seconds | 20.0 |
| `n_channels` | Number of audio channels | 2 |

Sources: [spleeter/dataset.py:48-57](), [spleeter/dataset.py:266-294]()

### Data Augmentation

For training more robust models, Spleeter supports data augmentation techniques:

1. **Time Stretching**: `random_time_stretch()` alters the tempo without changing pitch
2. **Pitch Shifting**: `random_pitch_shift()` changes the pitch without affecting tempo

These can be enabled in the training pipeline by setting `random_data_augmentation=True` in the `DatasetBuilder.build()` method.

Sources: [spleeter/dataset.py:380-405]()

## Troubleshooting Advanced Usage

When working with advanced features, you may encounter several issues:

1. **GPU Memory Errors**: Reduce batch size or chunk duration to decrease memory usage
2. **Training Convergence Problems**: Adjust learning rate or increase training steps
3. **Model Compatibility**: Ensure your custom-trained models follow the same structure as the pre-trained models
4. **Parameter Compatibility**: Check for compatibility between frame_length, F, chunk_duration, and T parameters

The `check_parameters_compatibility` method in `DatasetBuilder` verifies that your audio parameters are compatible:

Sources: [spleeter/dataset.py:297-312]()

For Windows users experiencing command issues, use `python -m spleeter separate` instead of the `spleeter` shortcut command.

Sources: [README.md:124-126]()

## Conclusion

This advanced usage guide covers the more complex aspects of Spleeter, including training custom models, optimizing performance, and evaluating separation quality. By leveraging these advanced features, you can tailor Spleeter to your specific audio separation needs and achieve optimal results.

Sources: [README.md:10-19]()

---

# Page: Training Custom Models

# Training Custom Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/__main__.py](spleeter/__main__.py)
- [spleeter/dataset.py](spleeter/dataset.py)
- [spleeter/options.py](spleeter/options.py)
- [tests/test_command.py](tests/test_command.py)
- [tests/test_ffmpeg_adapter.py](tests/test_ffmpeg_adapter.py)
- [tests/test_train.py](tests/test_train.py)

</details>



This document provides detailed instructions for training custom source separation models with Spleeter. While Spleeter comes with pre-trained models for 2, 4, and 5 stems separation, you may want to create your own models to improve separation quality for specific instruments or to use different source configurations. For information on using the pre-trained models, see [Core Architecture](#2) and [Model Management](#2.3).

## 1. Overview of the Training Process

Spleeter allows you to train custom neural network models for audio source separation by providing appropriate training data and configuration parameters. The training process involves preparing a dataset of mixed audio and isolated stems, configuring the training parameters, and executing the training command.

```mermaid
flowchart TD
    subgraph "Training Process"
        TD["Training Data"] --> PP["Data Preprocessing"]
        PP --> DS["Dataset Creation"]
        DS --> TR["Training Loop"]
        CP["Configuration Parameters"] --> TR
        TR --> MD["Trained Model"]
    end
    
    subgraph "Training Data Structure"
        Mix["Mixed Audio Files"]
        V["Vocals Audio Files"]
        D["Drums Audio Files"]
        B["Bass Audio Files"]
        O["Other Audio Files"]
        CSV["Dataset CSV File"]
    end
    
    Mix --- CSV
    V --- CSV
    D --- CSV
    B --- CSV
    O --- CSV
    
    CSV --> TD
```

Sources: [spleeter/__main__.py:59-106](), [spleeter/dataset.py:60-93]()

## 2. Preparing Training Data

Spleeter requires a specific data structure for training that includes both the mixed audio files and the isolated stems.

### 2.1 Data Directory Structure

The training data should be organized with audio files containing both the mixed tracks and the isolated stems. The audio file paths are then described in a CSV file.

```mermaid
graph TD
    subgraph "Training Data Directory"
        Root["data_directory/"] --> Train["train/"]
        Root --> Valid["validation/"]
        Train --> Song1["song1/"]
        Train --> Song2["song2/"]
        Train --> CSVTrain["train.csv"]
        Valid --> Song3["song3/"]
        Valid --> CSVValid["validation.csv"]
        
        Song1 --> Mix1["mix.wav"]
        Song1 --> Vocals1["vocals.wav"]
        Song1 --> Other1["other.wav"]
        
        Song2 --> Mix2["mix.wav"]
        Song2 --> Vocals2["vocals.wav"]
        Song2 --> Other2["other.wav"]
    end
```

Sources: [tests/test_train.py:50-81]()

### 2.2 CSV File Format

The CSV file describes the dataset with paths to audio files and their durations. Here's an example format for a 2-stems (vocals/other) separation model:

| mix_path | vocals_path | other_path | duration |
|----------|-------------|------------|----------|
| train/song1/mix.wav | train/song1/vocals.wav | train/song1/other.wav | 213.4 |
| train/song2/mix.wav | train/song2/vocals.wav | train/song2/other.wav | 189.7 |

Paths in the CSV are relative to the data directory specified with the `-d` option when running the training command.

Sources: [tests/test_train.py:65-81](), [spleeter/dataset.py:517-607]()

### 2.3 Audio File Requirements

- Audio files should be in a format supported by the audio adapter (WAV is recommended)
- Files should be at the sample rate specified in your configuration (typically 44.1 kHz)
- The number of audio channels should match your configuration (mono or stereo)
- All stems for a given song should have the same duration

Sources: [tests/test_ffmpeg_adapter.py:40-43](), [spleeter/dataset.py:150-161]()

## 3. Training Configuration

Training a custom model requires a JSON configuration file that defines the model architecture, training parameters, and data processing settings.

### 3.1 Configuration File Format

Here's an example configuration for a 2-stems separation model:

```json
{
  "mix_name": "mix",
  "instrument_list": ["vocals", "other"],
  "sample_rate": 44100,
  "frame_length": 4096,
  "frame_step": 1024,
  "T": 128,
  "F": 128,
  "n_channels": 2,
  "chunk_duration": 4,
  "n_chunks_per_song": 1,
  "separation_exponent": 2,
  "mask_extension": "zeros",
  "learning_rate": 1e-4,
  "batch_size": 2,
  "train_max_steps": 100000,
  "throttle_secs": 20,
  "save_checkpoints_steps": 1000,
  "save_summary_steps": 5,
  "random_seed": 0,
  "model": {
    "type": "unet.unet",
    "params": {"conv_activation": "ELU", "deconv_activation": "ELU"}
  },
  "train_csv": "train/train.csv",
  "validation_csv": "validation/validation.csv",
  "model_dir": "path/to/model_output",
  "training_cache": "path/to/cache/training",
  "validation_cache": "path/to/cache/validation"
}
```

Sources: [tests/test_train.py:23-47](), [tests/test_train.py:100-105]()

### 3.2 Key Configuration Parameters

The configuration file contains several important parameters:

| Parameter | Description |
|-----------|-------------|
| `instrument_list` | List of instruments to separate |
| `sample_rate` | Audio sample rate (default: 44100 Hz) |
| `frame_length`, `frame_step` | STFT parameters for spectrogram computation |
| `T`, `F` | Time and frequency dimensions for the spectrogram |
| `n_channels` | Number of audio channels (1 for mono, 2 for stereo) |
| `chunk_duration` | Duration in seconds of audio chunks for training |
| `n_chunks_per_song` | Number of chunks to extract from each song |
| `batch_size` | Number of samples per training batch |
| `train_max_steps` | Maximum number of training steps |
| `model` | Neural network model configuration |
| `train_csv`, `validation_csv` | Paths to training and validation dataset CSVs |
| `model_dir` | Directory to save the trained model |

Sources: [spleeter/dataset.py:265-293](), [spleeter/__main__.py:82-93]()

### 3.3 Model Architectures

Spleeter supports multiple model architectures for source separation:

```mermaid
graph TD
    subgraph "Available Model Architectures"
        UNet["U-Net"]
        BLSTM["BLSTM"]
    end
    
    UNet --> |"Default for"| TwoStem["2-stems separation"]
    UNet --> |"Default for"| FourStem["4-stems separation"]
    UNet --> |"Default for"| FiveStem["5-stems separation"]
    
    BLSTM --> |"Alternative for"| CustomSep["Custom separations"]
    
    UNet --> |"Parameters"| UNetParams["conv_activation,\ndeconv_activation,\netc."]
    BLSTM --> |"Parameters"| BLSTMParams["lstm_units,\nconv_activation,\netc."]
```

Sources: [tests/test_train.py:43-46]()

## 4. Running the Training

### 4.1 Command Line Interface

To train a custom model using the command line interface:

```bash
spleeter train -p config.json -d /path/to/training/data --verbose
```

Where:
- `config.json` is your configuration file
- `/path/to/training/data` is the directory containing your training data

Sources: [spleeter/__main__.py:59-106](), [spleeter/options.py:104-114]()

### 4.2 Training Process Details

When the training command is executed, Spleeter performs the following steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant AudioAdapter
    participant DatasetBuilder
    participant TFEstimator as "TensorFlow Estimator"
    participant ModelFn as "Model Function"
    
    User->>CLI: spleeter train command
    CLI->>AudioAdapter: get_adapter()
    CLI->>CLI: load_configuration()
    CLI->>TFEstimator: create Estimator
    TFEstimator->>ModelFn: model_fn
    
    CLI->>DatasetBuilder: get_training_dataset()
    DatasetBuilder->>DatasetBuilder: build()
    DatasetBuilder->>DatasetBuilder: compute_segments()
    DatasetBuilder->>DatasetBuilder: load_waveform()
    DatasetBuilder->>DatasetBuilder: compute_spectrogram()
    
    CLI->>DatasetBuilder: get_validation_dataset()
    
    CLI->>TFEstimator: train_and_evaluate()
    TFEstimator-->>CLI: training completed
    CLI->>CLI: writeProbe()
    CLI-->>User: "Model training done"
```

Sources: [spleeter/__main__.py:77-106](), [spleeter/dataset.py:517-607]()

### 4.3 Dataset Processing Pipeline

The dataset processing pipeline includes several steps to prepare the audio data for training:

```mermaid
flowchart TD
    CSV["CSV Dataset"] --> Segments["Compute Segments"]
    Segments --> Expand["Expand Audio Paths"]
    Expand --> LoadWAV["Load Waveforms"]
    LoadWAV --> Spectrogram["Compute Spectrograms"]
    Spectrogram --> Filter["Filter Frequencies"]
    Filter --> Convert["Convert to uint"]
    Convert --> Cache["Cache Dataset"]
    Cache --> Harmonize["Harmonize Spectrograms"]
    Harmonize --> Crop["Random Time Crop"]
    Crop --> ConvertBack["Convert Back to float32"]
    ConvertBack --> Augment["Data Augmentation"]
    Augment --> Features["Map Features"]
    Features --> Batch["Create Batches"]
```

Sources: [spleeter/dataset.py:517-607](), [spleeter/dataset.py:150-176]()

## 5. Data Augmentation Options

Spleeter's training pipeline includes data augmentation capabilities to improve model robustness:

### 5.1 Available Augmentation Methods

- **Random Time Stretching**: Randomly stretches or compresses spectrograms in the time dimension
- **Random Pitch Shifting**: Randomly shifts spectrograms in the frequency dimension
- **Random Time Cropping**: Extracts random segments from the full spectrograms

These augmentations are applied to both the mixture and the isolated sources to maintain consistency.

Sources: [spleeter/dataset.py:380-405](), [spleeter/dataset.py:363-378]()

### 5.2 Controlling Augmentation

Data augmentation is controlled by the parameters passed to the `build` method in `DatasetBuilder`:

| Parameter | Description |
|-----------|-------------|
| `random_data_augmentation` | Enable/disable time stretching and pitch shifting |
| `random_time_crop` | Enable/disable random time cropping |

For training, `random_data_augmentation` is typically disabled by default but can be enabled for better results on limited datasets. `random_time_crop` is enabled by default for training.

Sources: [spleeter/dataset.py:85-93](), [spleeter/dataset.py:125-126]()

## 6. Model Evaluation

After training, you can evaluate your model using the `evaluate` command:

```bash
spleeter evaluate --mus_dir /path/to/musdb --output_path /path/to/output -p /path/to/model_config
```

This will:
1. Run your model on the musDB test dataset
2. Compute separation metrics (SDR, SIR, SAR)
3. Output the evaluation results

Sources: [spleeter/__main__.py:205-261]()

## 7. Using Your Custom Model

After training, your model will be saved in the directory specified by `model_dir` in your configuration. To use this model for separation:

```bash
spleeter separate -p /path/to/model_config audio_file.mp3
```

The model configuration should point to your custom model directory.

Sources: [spleeter/__main__.py:109-152]()

## 8. Example Workflow

Here's a complete example workflow for training a custom 2-stems model:

1. Prepare your training data with mixed audio and isolated vocals/accompaniment
2. Create a CSV file describing your dataset
3. Create a configuration JSON file
4. Run the training command:
   ```bash
   spleeter train -p config.json -d /path/to/data --verbose
   ```
5. Evaluate your model:
   ```bash
   spleeter evaluate --mus_dir /path/to/musdb --output_path /path/to/output -p config.json
   ```
6. Use your model for separation:
   ```bash
   spleeter separate -p config.json audio_file.mp3
   ```

Sources: [tests/test_train.py:84-118](), [spleeter/__main__.py:59-106]()

## 9. Troubleshooting

Common issues when training custom models:

| Issue | Solution |
|-------|----------|
| Out of memory errors | Reduce batch size or chunk duration in configuration |
| Poor separation quality | Increase training data, adjust learning rate, or increase training steps |
| Slow training | Enable caching, adjust number of parallel calls, or use GPU acceleration |
| Incompatible shapes | Ensure your configuration has compatible T and F values with your frame_length and frame_step |

Sources: [spleeter/dataset.py:297-312]()

## 10. Advanced Configuration

For advanced users, several components of the training pipeline can be customized:

- **Audio Adapter**: Custom audio loading and processing through `-a` option
- **Model Parameters**: Advanced neural network configurations in the config file
- **Dataset Caching**: Performance optimization through caching parameters

For particularly large datasets, consider:

1. Setting appropriate cache directories
2. Increasing the number of parallel calls
3. Using smaller chunk durations with more chunks per song

Sources: [spleeter/options.py:32-37](), [spleeter/dataset.py:489-515]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker/cuda-10-0.dockerfile](docker/cuda-10-0.dockerfile)
- [docker/cuda-9.2.dockerfile](docker/cuda-9.2.dockerfile)
- [docker/spleeter-model.dockerfile](docker/spleeter-model.dockerfile)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [spleeter/separator.py](spleeter/separator.py)

</details>



This page documents methods and strategies for optimizing the performance of Spleeter, focusing on processing speed and resource utilization. It covers GPU acceleration, memory management, multiprocessing, and batch processing considerations. For information about model training optimization, see [Training Custom Models](#4.1).

## 1. Performance Overview

Spleeter is designed to process audio separation tasks at high speeds, capable of performing separation up to 100x faster than real-time when properly configured with GPU acceleration. Understanding the available optimization options can significantly impact processing efficiency, especially when working with large audio files or batch processing multiple files.

```mermaid
flowchart TD
    subgraph "Performance Factors"
        HW["Hardware Selection"]
        ACC["Acceleration Method"]
        MEM["Memory Allocation"]
        PAR["Parallelization"]
        BAT["Batch Processing"]
    end
    
    IN["Input Audio"] --> SEP["Separator"]
    SEP --> OUT["Separated Stems"]
    
    HW --> SEP
    ACC --> SEP
    MEM --> SEP
    PAR --> SEP
    BAT --> SEP
```

Sources: [spleeter/separator.py](), [README.md:19-19]()

## 2. Hardware Considerations

### 2.1 CPU vs. GPU

Spleeter can run on both CPU and GPU hardware, with significant performance differences:

| Hardware | Relative Speed | Best For |
|----------|---------------|----------|
| CPU | 1x (baseline) | Small files, limited resources, deployment simplicity |
| GPU | 10-100x faster | Batch processing, large files, production environments |

The library automatically detects and uses available GPUs when properly configured with TensorFlow GPU support.

### 2.2 GPU Requirements

For GPU acceleration, Spleeter requires:

- CUDA-compatible GPU (NVIDIA)
- CUDA Toolkit (compatible versions: 9.2, 10.0 supported)
- cuDNN library
- TensorFlow with GPU support

Sources: [docker/cuda-10-0.dockerfile](), [docker/cuda-9.2.dockerfile]()

## 3. GPU Acceleration

### 3.1 GPU Configuration

Spleeter manages GPU memory allocation through TensorFlow's configuration system. The default setting allocates 70% of available GPU memory to Spleeter processes:

```mermaid
flowchart LR
    subgraph "GPU Memory Management"
        INIT["Estimator Initialization"] --> CONF["TensorFlow Config"]
        CONF --> MEM["memory_fraction = 0.7"]
        MEM --> EST["TensorFlow Estimator"]
    end
```

The GPU memory fraction is set in the `create_estimator` function:

Sources: [spleeter/separator.py:63-65]()

### 3.2 Enabling GPU Processing

To use GPU acceleration:

1. Ensure you have installed TensorFlow with GPU support
2. Verify CUDA and cuDNN are properly configured
3. No additional code changes are required - Spleeter will automatically use available GPUs

For Docker deployments, use the GPU-specific images:

```bash
docker run -it --rm -v /path/to/audio:/audio -v /path/to/output:/output --gpus all deezer/spleeter separate -i /audio/mysong.mp3 -p spleeter:2stems -o /output
```

Sources: [docker/cuda-10-0.dockerfile]()

## 4. Memory Management

Memory usage grows with the length of processed audio files and the complexity of the separation model (2stems, 4stems, 5stems). Optimize memory usage with these strategies:

### 4.1 Processing Segments

For very long audio files, process the file in segments:

```mermaid
flowchart LR
    subgraph "Segment Processing"
        AUDIO["Long Audio File"] --> SPLIT["Split Into Segments"]
        SPLIT --> SEG1["Process Segment 1"]
        SPLIT --> SEG2["Process Segment 2"]
        SPLIT --> SEG3["Process Segment N"]
        SEG1 --> MERGE["Merge Results"]
        SEG2 --> MERGE
        SEG3 --> MERGE
        MERGE --> OUT["Final Output"]
    end
```

This can be achieved by using the `offset` and `duration` parameters in the `separate_to_file` method:

Sources: [spleeter/separator.py:211-275]()

### 4.2 TensorFlow Session Management

The separator creates TensorFlow sessions as needed. For repeated operations, reuse the same Separator instance to avoid session recreation overhead:

```python
# Efficient: Create separator once, use multiple times
separator = Separator('spleeter:2stems')
for file in files:
    separator.separate_to_file(file, output_dir)
```

Sources: [spleeter/separator.py:73-108]()

## 5. Multiprocessing

Spleeter implements multiprocessing to leverage multiple CPU cores for audio file I/O operations, significantly improving performance when saving multiple output files.

### 5.1 Enabling Multiprocessing

Multiprocessing is enabled by default in the `Separator` class constructor:

```mermaid
flowchart TD
    subgraph "Multiprocessing Architecture"
        INIT["Separator.__init__"]
        POOL["Process Pool Creation"]
        SEP["Audio Separation"]
        SAVE["save_to_file Method"]
        TASK["Async Task Creation"]
        JOIN["join Method"]
        
        INIT --> |"multiprocess=True"| POOL
        SEP --> SAVE
        SAVE --> |"if self._pool"| TASK
        TASK --> JOIN
    end
```

Sources: [spleeter/separator.py:73-108](), [spleeter/separator.py:127-138]()

### 5.2 Controlling Synchronicity

The `separate_to_file` and `save_to_file` methods have a `synchronous` parameter that controls whether file saving operations wait for completion:

- When `synchronous=True` (default), the method will wait for all file-saving operations to complete
- When `synchronous=False`, operations run in the background, allowing for parallel processing

Sources: [spleeter/separator.py:211-275](), [spleeter/separator.py:277-348]()

## 6. Batch Processing

For processing multiple files, optimizing the workflow can provide significant speed improvements.

### 6.1 Task Pooling

When processing multiple files, leverage the internal task pool:

```mermaid
flowchart TD
    subgraph "Batch Processing Flow"
        INIT["Initialize Separator"] --> FILES["Audio Files"]
        FILES --> |"For each file"| PROC["separate_to_file()"]
        PROC --> |"synchronous=False"| QUEUE["Task Queue"]
        QUEUE --> JOIN["separator.join()"]
    end
```

Example implementation:

```python
separator = Separator('spleeter:2stems')
for audio_file in audio_files:
    separator.separate_to_file(
        audio_file, 
        destination,
        synchronous=False  # Don't wait for completion
    )
# Wait for all separations to complete
separator.join()
```

Sources: [spleeter/separator.py:127-138](), [spleeter/separator.py:277-348]()

## 7. Docker and Containerization

Docker offers optimized environments with pre-configured dependencies for both CPU and GPU processing.

### 7.1 Pre-built GPU Docker Images

Spleeter provides specialized Docker images with CUDA support:

```mermaid
flowchart TD
    subgraph "Docker Images"
        BASE["Base Spleeter Image"]
        CPU["CPU Image"]
        GPU["GPU Image"]
        MODEL["Model-specific Images"]
        
        BASE --> CPU
        BASE --> GPU
        GPU --> |"Pre-loaded models"| MODEL
        
        MODEL --> STEMS2["2stems"]
        MODEL --> STEMS4["4stems"]
        MODEL --> STEMS5["5stems"]
    end
```

The images have pre-configured GPU memory settings and optimized TensorFlow builds.

Sources: [docker/cuda-10-0.dockerfile](), [docker/spleeter-model.dockerfile]()

## 8. Performance Benchmarks

Spleeter's performance varies significantly based on hardware and configuration:

| Configuration | 3-minute track (2stems) | 3-minute track (4stems) |
|---------------|-------------------------|-------------------------|
| CPU (4 cores) | 15-30 seconds | 30-60 seconds |
| GPU (NVIDIA GTX 1080) | 1-3 seconds | 3-6 seconds |
| GPU (NVIDIA Tesla V100) | <1 second | 1-2 seconds |

These numbers represent approximate processing times and may vary based on specific hardware configurations.

Sources: [README.md:19-19]()

## 9. Troubleshooting

### 9.1 Memory Issues

If encountering GPU memory errors:

1. Reduce the GPU memory fraction in the `create_estimator` function
2. Process audio in smaller segments
3. Use a model with fewer stems (2stems instead of 4stems)

### 9.2 Slow Performance

If experiencing slower than expected performance:

1. Verify GPU is being used (check TensorFlow logs)
2. Ensure multiprocessing is enabled
3. Check for CPU/IO bottlenecks when saving multiple files
4. Consider file format and bitrate settings (WAV is faster than MP3 for output)

Sources: [spleeter/separator.py:63-65]()

## 10. Real-world Optimization Example

For a production environment processing multiple audio files:

```mermaid
flowchart TD
    subgraph "Optimized Production Pipeline"
        INPUT["Input Audio Files"]
        QUEUE["Processing Queue"]
        SEP["Separator with GPU"]
        OUTPUT["Output Directory"]
        
        INPUT --> QUEUE
        QUEUE --> |"Parallel Processing"| SEP
        SEP --> |"Asynchronous Saving"| OUTPUT
    end
```

Implementing batch processing with asynchronous file saving and GPU acceleration can reduce processing time by orders of magnitude compared to sequential CPU-based processing.

Sources: [spleeter/separator.py:73-108](), [spleeter/separator.py:277-348]()

## Summary

Optimizing Spleeter's performance involves a combination of hardware selection, configuration adjustments, and workflow design. For most use cases, enabling GPU processing provides the most significant performance boost. Combining GPU acceleration with multiprocessing and asynchronous file handling creates an efficient separation pipeline suitable for both batch processing and real-time applications.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spleeter/__main__.py](spleeter/__main__.py)
- [spleeter/options.py](spleeter/options.py)
- [tests/test_eval.py](tests/test_eval.py)
- [tests/test_separator.py](tests/test_separator.py)

</details>



This document explains how to evaluate the separation quality of Spleeter models and how to benchmark their performance. For information about training custom models, see [Training Custom Models](#4.1), and for optimizing Spleeter's performance, see [Performance Optimization](#4.2).

## Overview of Evaluation in Spleeter

Spleeter provides a built-in evaluation system that measures the quality of source separation using industry-standard metrics. The evaluation process compares separated audio stems against ground truth references from the musDB dataset to produce quantitative quality measurements.

Sources: [spleeter/__main__.py:155-261]()

## Evaluation Metrics

Spleeter uses four standard metrics from the Music Information Retrieval (MIR) community to evaluate separation quality:

| Metric | Full Name | Description |
|--------|-----------|-------------|
| SDR | Source to Distortion Ratio | Overall separation quality |
| SAR | Source to Artifacts Ratio | Measures absence of artifacts introduced during separation |
| SIR | Source to Interference Ratio | Measures isolation from other sources (less bleeding) |
| ISR | Image to Spatial Ratio | Measures spatial reconstruction quality |

These metrics are computed for each instrument (vocals, drums, bass, other, piano) depending on the model configuration. Higher values indicate better separation quality.

Sources: [spleeter/__main__.py:158]()

## Evaluation Workflow

The evaluation process follows a systematic workflow from input audio to metric calculation:

```mermaid
flowchart TD
    A["Input Dataset (musDB)"] --> B["Separate Mixtures"]
    B --> C["Generate Separated Stems"]
    D["Ground Truth References"] --> E["Compare Separation vs Reference"]
    C --> E
    E --> F["Calculate Metrics (SDR, SAR, SIR, ISR)"]
    F --> G["Compile Results"]
    G --> H["Report Median Values"]
    
    subgraph "Input Processing"
        A
        D
    end
    
    subgraph "Separation Phase"
        B
        C
    end
    
    subgraph "Evaluation Phase"
        E
        F
        G
        H
    end
```

Sources: [spleeter/__main__.py:205-261](), [tests/test_eval.py:26-44]()

## Running Evaluation

### Prerequisites

To perform evaluation, you need:

1. The **musDB** dataset - A standard dataset for music source separation containing mixture tracks and isolated stems
2. The **museval** Python package - Used to compute separation metrics
3. The **musdb** Python package - Used to handle the musDB dataset

If these packages are not installed, Spleeter will show an error message.

Sources: [spleeter/__main__.py:221-226]()

### Evaluation Command

Spleeter provides the `evaluate` command for running evaluations:

```bash
python -m spleeter evaluate --mus_dir=/path/to/musdb --params_filename=spleeter:4stems --output_path=/path/to/output
```

### Command Options

| Option | Description | Default |
|--------|-------------|---------|
| `--mus_dir` | Path to musDB dataset directory | Required |
| `--params_filename` | Model configuration | "spleeter:2stems" |
| `--output_path` | Path to write output files | temp directory |
| `--adapter` | Audio adapter to use | FFMPEG |
| `--mwf` | Use multichannel Wiener filtering | False |
| `--verbose` | Enable verbose output | False |

Sources: [spleeter/options.py:93-102](), [spleeter/__main__.py:205-213]()

## Evaluation Implementation Details

```mermaid
sequenceDiagram
    participant User
    participant Evaluator as "evaluate() Function"
    participant Separator as "Separator"
    participant musdb as "musdb Library"
    participant museval as "museval Library"
    participant Metrics as "Metrics Compiler"
    
    User->>Evaluator: evaluate(mus_dir, params_filename, ...)
    Evaluator->>musdb: Load dataset
    musdb-->>Evaluator: Test songs
    
    loop For each song
        Evaluator->>Separator: separate_to_file(song, output_path)
        Separator-->>Evaluator: Separated stems
    end
    
    Evaluator->>museval: eval_mus_dir(dataset, estimates_dir, output_dir)
    museval->>museval: Process all songs
    museval-->>Evaluator: Raw metrics in JSON
    
    Evaluator->>Metrics: _compile_metrics(metrics_directory)
    Metrics->>Metrics: Process JSON files
    Metrics->>Metrics: Calculate median values
    Metrics-->>Evaluator: Compiled metrics
    
    Evaluator->>User: Return and display metrics
```

Sources: [spleeter/__main__.py:206-261](), [spleeter/__main__.py:163-202]()

The evaluation process consists of three main phases:

1. **Separation Phase**: All songs from the test dataset are processed using the specified model
2. **Metric Calculation Phase**: museval compares the separated stems against the reference stems
3. **Compilation Phase**: Results are aggregated, and median values are calculated

Sources: [spleeter/__main__.py:247-253]()

## Interpreting Results

After running evaluation, Spleeter outputs the median metrics for each instrument:

```
vocals:
SDR: 4.747
SAR: 5.120
SIR: 8.683
ISR: 9.012
drums:
SDR: 4.325
...
```

Higher values indicate better performance. Typical values for state-of-the-art models range:
- SDR: 3-6 dB
- SAR: 3-7 dB
- SIR: 5-12 dB
- ISR: 7-12 dB

Sources: [spleeter/__main__.py:257-260]()

## Setting Up Custom Evaluation

For testing or development purposes, you can create custom evaluation datasets without using the full musDB. The `test_eval.py` file demonstrates how to create a synthetic dataset:

```mermaid
graph TD
    A["Create test directory structure"] --> B["Generate random audio data"]
    B --> C["Save as WAV files"]
    C --> D["Run evaluation on synthetic dataset"]
    D --> E["Compare results with expected values"]
    
    subgraph "Directory Structure"
        F["test/"]
        F --> G["song0/"]
        F --> H["song1/"]
        G --> I["mixture.wav, vocals.wav, drums.wav,<br>bass.wav, other.wav"]
        H --> J["mixture.wav, vocals.wav, drums.wav,<br>bass.wav, other.wav"]
    end
```

Sources: [tests/test_eval.py:27-43](), [tests/test_eval.py:46-62]()

The synthetic dataset must follow the same structure as musDB, with each song having a mixture file and isolated stems for each instrument.

## Implementation Details

The evaluation command is implemented in the `evaluate` function in [spleeter/__main__.py:205-261](). The function:

1. Verifies that the required dependencies (musdb and museval) are installed
2. Separates the test dataset using the specified model configuration
3. Runs museval evaluation on the separated audio
4. Compiles and reports the metrics

The metrics are computed for each frame of audio and then aggregated to produce median values for each song and instrument.

Sources: [spleeter/__main__.py:163-202]()

## Testing the Evaluation System

Spleeter includes tests for the evaluation system in [tests/test_eval.py](). These tests:

1. Generate a synthetic dataset with random audio
2. Run the evaluation process on this dataset
3. Compare the results with expected values

This ensures that the evaluation system works correctly and provides consistent results.

Sources: [tests/test_eval.py:46-62](), [tests/test_eval.py:19-24]()

## Conclusion

The evaluation system in Spleeter provides a standardized way to measure the quality of source separation models. By comparing with ground truth references, it produces quantitative metrics that can be used to assess model performance and compare different separation approaches.

For information on training custom models that you can later evaluate, see [Training Custom Models](#4.1).

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page provides technical documentation for developers who want to contribute to Spleeter or deploy it in different environments. It covers the development environment setup, contribution process, and deployment options including Python packages and Docker containers. For specific contribution guidelines, see [Contributing Guidelines](#5.1). For detailed Docker deployment information, see [Docker Deployment](#5.2), and for Conda packaging specifics, see [Conda Packaging](#5.3).

## Development Environment Setup

Spleeter uses Poetry for dependency management and packaging. This section outlines how to set up a proper development environment.

### Setting Up with Poetry

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Poetry"]
    B --> C["Install Dependencies with poetry install"]
    C --> D["Run Tests with poetry run pytest"]
    D --> E["Make Changes to Codebase"]
    E --> F["Format Code with Black/iSort"]
    F --> G["Run Tests Again"]
    G -- "Tests Pass" --> H["Create Pull Request"]
```

To set up your development environment:

1. Clone the repository and navigate to the project directory
2. Install Poetry if you don't have it already
3. Install dependencies using Poetry
4. Run tests to verify your setup

```bash
# Clone the repository
git clone https://github.com/deezer/spleeter
cd spleeter

# Install Poetry (if not already installed)
pip install poetry

# Install all dependencies including development dependencies
poetry install

# Run tests to verify setup
poetry run pytest tests/
```

The project configuration is defined in `pyproject.toml`, which specifies the supported Python versions (3.8-3.11) and all required dependencies.

Sources: [pyproject.toml:1-46](), [.github/CONTRIBUTING.md:12-27]()

### Dependencies

Spleeter has the following key dependencies:

| Category | Dependencies |
|----------|--------------|
| Core | tensorflow (2.12.1), numpy, pandas |
| Audio Processing | ffmpeg-python, norbert |
| CLI | typer |
| HTTP | httpx (with HTTP/2 support) |
| Development | pytest, black, isort, flake8, mypy |

Sources: [pyproject.toml:47-68]()

## Contributing to Spleeter

This section outlines the process for contributing to Spleeter, from forking to submitting a pull request.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Format Code"]
    F --> G["Push Changes"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I -- "Approved" --> J["Merged"]
    I -- "Changes Requested" --> D
```

### Contribution Workflow

1. Fork the Spleeter repository on GitHub
2. Clone your fork and set up the development environment
3. Create a branch for your changes
4. Make your changes and add tests if necessary
5. Ensure code is formatted properly and tests pass
6. Submit a pull request

Before submitting a PR, run:

```bash
# Run the test suite
poetry run pytest tests/

# Format code according to project standards
poetry run black spleeter
poetry run isort spleeter
```

The project enforces code quality through automated checks in the CI pipeline. All code must pass formatting with Black and import sorting with isort.

Sources: [.github/CONTRIBUTING.md:1-41](), [.github/PULL_REQUEST_TEMPLATE.md:1-22](), [.flake8:1-3]()

## Deployment Options

Spleeter offers multiple deployment options to suit different use cases and environments.

```mermaid
flowchart TD
    A["Spleeter Deployment Options"] --> B["PyPI Package"]
    A --> C["Docker Images"]
    A --> D["Conda Package"]
    
    C --> E["CPU Images"]
    C --> F["GPU Images"]
    
    E --> G["Base Image deezer/spleeter:3.8"]
    F --> H["Base Image deezer/spleeter-gpu:3.8"]
    
    G --> I["deezer/spleeter:3.8-2stems"]
    G --> J["deezer/spleeter:3.8-4stems"]
    G --> K["deezer/spleeter:3.8-5stems"]
    
    H --> L["deezer/spleeter-gpu:3.8-2stems"]
    H --> M["deezer/spleeter-gpu:3.8-4stems"]
    H --> N["deezer/spleeter-gpu:3.8-5stems"]
    
    B --> O["pip install spleeter"]
    D --> P["conda install -c conda-forge spleeter"]
```

### PyPI Package

Spleeter is available on PyPI and can be installed with pip:

```bash
pip install spleeter
```

The PyPI package includes the core Spleeter code but not the pre-trained models, which are downloaded automatically on first use.

Deployment to PyPI is handled by the GitHub Actions workflow defined in `.github/workflows/pypi.yml`. This automated process builds and publishes the package when triggered.

Sources: [.github/workflows/pypi.yml:1-24](), [pyproject.toml:1-10]()

### Docker Deployment

Spleeter provides a comprehensive set of Docker images for different use cases:

1. Base CPU and GPU images
2. Model-specific images with pre-downloaded models (2stems, 4stems, 5stems)
3. Conda-based images

```mermaid
flowchart TD
    subgraph "Docker Image Build Process"
        A["Base Images"] --> B["python:3.6/3.7/3.8"]
        A --> C["CUDA Base Images"]
        
        B --> D["deezer/spleeter:3.x"]
        C --> E["deezer/spleeter-gpu:3.x"]
        
        D --> F["Model Images"]
        E --> G["GPU Model Images"]
        
        F --> H["deezer/spleeter:3.x-2stems"]
        F --> I["deezer/spleeter:3.x-4stems"]
        F --> J["deezer/spleeter:3.x-5stems"]
        
        G --> K["deezer/spleeter-gpu:3.x-2stems"]
        G --> L["deezer/spleeter-gpu:3.x-4stems"]
        G --> M["deezer/spleeter-gpu:3.x-5stems"]
    end
```

Docker images are built and published to Docker Hub using the GitHub Actions workflow defined in `.github/workflows/docker.yml`. The workflow creates several types of images to suit different needs:

1. **Base images**: General-purpose Spleeter installations
2. **Pre-trained model images**: Include downloaded models for immediate use
3. **GPU-enabled images**: Optimized for GPU acceleration

These images are organized in a hierarchical structure, with specialized images building upon base images.

Sources: [.github/workflows/docker.yml:1-127]()

### Conda Packaging

Spleeter is also available as a Conda package, which can be installed with:

```bash
conda install -c conda-forge spleeter
```

This is useful for environments where Conda is the preferred package manager.

Sources: [.github/workflows/docker.yml:66-95]()

## CI/CD Pipeline

Spleeter uses GitHub Actions for continuous integration and deployment. This section describes the automated workflows for building, testing, and deploying Spleeter.

```mermaid
flowchart TD
    A["GitHub Repository"] --> B["Code Changes/PR"]
    A --> C["Manual Deployment Trigger"]
    
    B --> D["Run Tests"]
    D --> E["Code Quality Checks"]
    E -- "Checks Pass" --> F["Merge to Main"]
    
    C --> G["PyPI Workflow"]
    C --> H["Docker Workflow"]
    
    G --> I["Build Python Package"]
    I --> J["Publish to PyPI"]
    
    H --> K["Build Docker Images"]
    K --> L["Test Images"]
    L --> M["Push to Docker Hub"]
    
    subgraph "Testing Workflow"
        D
        E
    end
    
    subgraph "Deployment Workflows"
        G
        H
        I
        J
        K
        L
        M
    end
```

### PyPI Workflow

The PyPI workflow (`pypi.yml`) is triggered manually and performs these steps:

1. Set up Python environment
2. Install Poetry
3. Configure Poetry with PyPI credentials
4. Build the package
5. Publish to PyPI

Sources: [.github/workflows/pypi.yml:1-24]()

### Docker Workflow

The Docker workflow (`docker.yml`) builds and publishes several types of Docker images:

1. **Base CUDA images**: `deezer/python-cuda-10-1:3.x`
2. **Spleeter images**:
   - CPU versions: `deezer/spleeter:3.x`
   - GPU versions: `deezer/spleeter-gpu:3.x`
3. **Conda-based images**: `deezer/spleeter:conda` and `deezer/spleeter-gpu:conda`
4. **Model-specific images**: Images with pre-downloaded models (2stems, 4stems, 5stems)

The workflow includes testing to ensure each image functions correctly before publishing.

Sources: [.github/workflows/docker.yml:1-127]()

## Version Management

Spleeter follows semantic versioning. The version history is documented in `CHANGELOG.md`. Key version changes include:

| Version | Major Changes |
|---------|--------------|
| 2.4.2 | Dependency upgrades, Python 3.11 support added, Python 3.7 support dropped |
| 2.3.0 | TensorFlow 2.5 support, Python 3.9 support, `Separator` class destructor removed |
| 2.1.0 | Transition to Typer for CLI, Poetry for build system, deprecated `-i` option |
| 2.0.0 | TensorFlow 2 compatibility, Python 3.8 support |

Version updates typically involve:
1. Updating the version in `pyproject.toml`
2. Adding an entry to `CHANGELOG.md`
3. Creating a GitHub release
4. Triggering deployment workflows

Sources: [CHANGELOG.md:1-107](), [pyproject.toml:1-3]()

## Issue Reporting

When encountering issues with Spleeter, follow these guidelines for reporting:

1. Check if a similar issue already exists
2. Ensure the issue is related to Spleeter itself, not a derivative product
3. Provide detailed steps to reproduce
4. Include environment information (OS, installation type, hardware)
5. Use the issue template provided in the repository

Sources: [.github/ISSUE_TEMPLATE/bug.md:1-45]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug.md](.github/ISSUE_TEMPLATE/bug.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document outlines the process and requirements for contributing to the Spleeter project. It covers the development setup, code quality standards, testing procedures, and pull request workflow. For information about deploying Spleeter, see [Docker Deployment](#5.2) or [Conda Packaging](#5.3).

## Development Environment Setup

Spleeter uses [Poetry](https://python-poetry.org/) for dependency management and packaging. Follow these steps to set up your development environment.

### Forking and Cloning the Repository

```bash
# Create your own fork of Spleeter on GitHub first, then:
git clone https://github.com/<your_username>/spleeter.git
cd spleeter
```

### Installing Poetry and Dependencies

```bash
# Install Poetry
pip install poetry

# Install dependencies including development dependencies
poetry install
```

### Verifying Your Setup

```bash
# Run the test suite to ensure everything is working
poetry run pytest tests/
```

Sources: [.github/CONTRIBUTING.md:12-27]()

## Contribution Workflow

The following diagram illustrates the standard contribution workflow for Spleeter:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E -->|"Tests Pass"| F["Format Code"]
    F --> G["Create PR"]
    G --> H["PR Review"]
    H -->|"Approved"| I["Merge to Master"]
    E -->|"Tests Fail"| D
    H -->|"Changes Requested"| D
```

Sources: [.github/CONTRIBUTING.md:29-32](), [.github/PULL_REQUEST_TEMPLATE.md:1-22]()

## Code Quality Standards

Spleeter maintainers expect all contributions to follow specific code quality standards:

1. **Code formatting**: All code must be formatted using Black and isort
2. **PEP 8 compliance**: Code should follow Python's PEP 8 style guide
3. **Clean dependencies**: Avoid unnecessary dependencies, especially those difficult to install
4. **Intellectual property**: Ensure contributions don't include proprietary code or copyright infringements

### Code Formatting Tools

Spleeter uses the following tools to enforce code quality:

```mermaid
flowchart LR
    A["Python Code"] --> B["Black"]
    A --> C["isort"]
    A --> D["flake8"]
    B --> E["Formatted Code"]
    C --> E
    D --> E
    E --> F["Pull Request"]
    
    subgraph "Code Quality Checks"
        B
        C
        D
    end
```

Before submitting a PR, run these commands to ensure your code meets quality standards:

```bash
poetry run black spleeter
poetry run isort spleeter
```

The CI pipeline will automatically check code formatting during the pull request process.

Sources: [.github/CONTRIBUTING.md:7-8](), [.github/CONTRIBUTING.md:35-41](), [.github/workflows/test.yml:46-49](), [.flake8:1-3]()

## Testing Requirements

All contributions should be properly tested. When adding new features, include appropriate tests to verify functionality.

### Running Tests

```bash
# Run the complete test suite
poetry run pytest tests/
```

The test suite runs on multiple Python versions (3.8, 3.9, 3.10, 3.11) as part of the CI process to ensure compatibility.

Sources: [.github/workflows/test.yml:9-12](), [.github/workflows/test.yml:50-51](), [pyproject.toml:60-68]()

## Continuous Integration Pipeline

Spleeter uses GitHub Actions for continuous integration. Every pull request triggers the following workflow:

```mermaid
flowchart TD
    PR["Pull Request"] --> Setup["Setup Python Environment"]
    Setup --> Cache["Cache Poetry Dependencies"]
    Cache --> Install["Install Dependencies"]
    Install --> Quality["Code Quality Checks"]
    Quality --> Tests["Run Tests"]
    Tests -->|"Pass"| Ready["Ready for Review"]
    Tests -->|"Fail"| Failure["Build Failure"]
    
    subgraph "Matrix Testing"
        M1["Python 3.8"]
        M2["Python 3.9"]
        M3["Python 3.10"]
        M4["Python 3.11"]
    end
    
    Tests --- M1
    Tests --- M2
    Tests --- M3
    Tests --- M4
```

The CI pipeline ensures that code works across supported Python versions and meets all code quality standards.

Sources: [.github/workflows/test.yml:1-52](), [pyproject.toml:23-27]()

## Pull Request Guidelines

When submitting a pull request, follow these guidelines to ensure a smooth review process:

1. Fill out the pull request template completely
2. Reference any related issues
3. Describe your changes in detail
4. Document how your changes were tested
5. Ensure all CI checks pass

### PR Template Checklist

The PR template includes a checklist to verify that:

- You've read the contribution guidelines
- Your PR is not duplicating an existing PR
- Your changes are related to Spleeter only
- All tests pass
- Code is properly formatted

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-22]()

## Issue Reporting

When reporting bugs or requesting features, use the appropriate issue templates and provide as much detail as possible.

### Bug Report Requirements

The bug report template asks you to verify:

1. The issue doesn't already exist
2. You've read the documentation
3. You have FFmpeg installed
4. The issue is related to Spleeter and not a derivative product

Include detailed steps to reproduce the issue, expected vs. actual results, and information about your environment.

```
| Field           | Details                    |
|-----------------|----------------------------|
| OS              | Windows/Linux/MacOS/other  |
| Installation    | Conda/pip/other            |
| RAM available   | Amount in GB               |
| Hardware specs  | GPU/CPU details            |
```

Sources: [.github/ISSUE_TEMPLATE/bug.md:1-45]()

## Development Tools and Dependencies

Spleeter uses a set of development dependencies for testing, formatting, and linting:

```mermaid
flowchart TD
    Spleeter["Spleeter Development"] --> Poetry["Poetry"]
    Poetry --> DevDeps["Development Dependencies"]
    DevDeps --> Testing["pytest/pytest-forked"]
    DevDeps --> Formatting["black/isort"]
    DevDeps --> Linting["flake8/mypy"]
    DevDeps --> Evaluation["musdb/museval"]
    
    Poetry --> RunDeps["Runtime Dependencies"]
    RunDeps --> Audio["ffmpeg-python"]
    RunDeps --> ML["tensorflow"]
    RunDeps --> Net["httpx"]
    RunDeps --> CLI["typer"]
    RunDeps --> DSP["norbert"]
    RunDeps --> Data["pandas"]
```

Sources: [pyproject.toml:47-68](), [pyproject.toml:73-86]()

## Project Structure and Contributions

When contributing, be aware of the main project structure and components:

```mermaid
flowchart TD
    Code["Spleeter Code"] --> Core["Core Components"]
    Code --> CLI["Command Line Interface"]
    Code --> API["Python API"]
    
    Core --> Separator["Separator"]
    Core --> AudioAdapter["Audio Adapter"]
    Core --> ModelProvider["Model Provider"]
    Core --> TFEstimator["TensorFlow Estimator"]
    
    subgraph "Contribution Areas"
        Bug["Bug Fixes"]
        Feature["New Features"]
        Doc["Documentation"]
        Test["Tests"]
    end
    
    Bug --> Code
    Feature --> Code
    Doc --> Code
    Test --> Code
```

When making changes, consider which component you're modifying and test accordingly.

Sources: [pyproject.toml:1-46]()

## Version Control and Releases

Spleeter follows a semantic versioning pattern as seen in the changelog. When contributing, be aware of the current version and expected compatibility.

```
| Version | Python Support     | Key Changes                                |
|---------|-------------------|-------------------------------------------|
| 2.4.2   | 3.8, 3.9, 3.10, 3.11 | Dependency upgrades, Python 3.11 support |
| 2.3.2   | 3.7, 3.8, 3.9, 3.10 | Dependency constraints, dropped Python 3.6 |
| 2.3.0   | 3.7, 3.8, 3.9, 3.10 | TensorFlow 2.5 support, Python 3.9 support |
| 2.2.0   | 3.7, 3.8, 3.9     | Bug fixes (mono training, CLI version arg) |
| 2.1.0   | 3.7, 3.8, 3.9     | Transition to Typer and Poetry            |
```

Sources: [CHANGELOG.md:1-108](), [pyproject.toml:3]()

## Final Checklist Before Submitting

Before submitting your contribution, run through this checklist:

1. ✅ Your changes pass all tests (`poetry run pytest tests/`)
2. ✅ Your code is properly formatted (`poetry run black spleeter && poetry run isort spleeter`)
3. ✅ You've added documentation for any new features
4. ✅ You've updated any relevant tests or added new ones
5. ✅ Your changes don't introduce any new dependencies without strong justification
6. ✅ You've verified your changes work as expected

Sources: [.github/CONTRIBUTING.md:35-41](), [.github/PULL_REQUEST_TEMPLATE.md:14-17]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [docker/conda-entrypoint.sh](docker/conda-entrypoint.sh)
- [docker/cuda-10-0.dockerfile](docker/cuda-10-0.dockerfile)
- [docker/cuda-9.2.dockerfile](docker/cuda-9.2.dockerfile)
- [docker/spleeter-conda.dockerfile](docker/spleeter-conda.dockerfile)
- [docker/spleeter-model.dockerfile](docker/spleeter-model.dockerfile)
- [docker/spleeter.dockerfile](docker/spleeter.dockerfile)

</details>



This page describes how to deploy and use Spleeter using Docker containers. Docker provides an isolated, consistent environment for running Spleeter without worrying about dependencies or system compatibility issues. For information about other deployment methods like PyPI or Conda, see [Installation and Setup](#1.1) and [Conda Packaging](#5.3).

## Available Docker Images

Spleeter provides a variety of Docker images to suit different needs, categorized by:
- Processing platform (CPU or GPU)
- Python version (3.6, 3.7, 3.8)
- Package manager (pip or conda)
- Pre-loaded models (2stems, 4stems, 5stems)

All official Spleeter Docker images are available on Docker Hub under the `deezer` organization.

### Docker Image Hierarchy

```mermaid
flowchart TD
    subgraph "Base Images"
        PythonBase["Python Base Images<br>(python:3.6/3.7/3.8)"]
        CUDABase["CUDA Base Images<br>(deezer/python-cuda-10-1)"]
    end

    subgraph "Spleeter Images"
        CPU["CPU Images<br>(deezer/spleeter)"]
        GPU["GPU Images<br>(deezer/spleeter-gpu)"]
        CondaCPU["Conda CPU Images<br>(deezer/spleeter:conda)"]
        CondaGPU["Conda GPU Images<br>(deezer/spleeter-gpu:conda)"]
    end

    subgraph "Model-specific Images"
        CPU2Stems["deezer/spleeter:*-2stems"]
        CPU4Stems["deezer/spleeter:*-4stems"]
        CPU5Stems["deezer/spleeter:*-5stems"]
        GPU2Stems["deezer/spleeter-gpu:*-2stems"]
        GPU4Stems["deezer/spleeter-gpu:*-4stems"]
        GPU5Stems["deezer/spleeter-gpu:*-5stems"]
    end

    PythonBase --> CPU
    CUDABase --> GPU
    PythonBase --> CUDABase
    CPU --> CPU2Stems & CPU4Stems & CPU5Stems
    GPU --> GPU2Stems & GPU4Stems & GPU5Stems
    PythonBase --> CondaCPU
    CUDABase --> CondaGPU
```

Sources: [docker/cuda-10-1.dockerfile](), [docker/spleeter.dockerfile](), [docker/spleeter-conda.dockerfile](), [docker/spleeter-model.dockerfile](), [.github/workflows/docker.yml:9-127]()

### Image Naming Convention

Images follow a consistent naming pattern:

| Image Name | Description |
|------------|-------------|
| `deezer/spleeter:3.6` | CPU-based Spleeter using Python 3.6 |
| `deezer/spleeter:3.7` | CPU-based Spleeter using Python 3.7 |
| `deezer/spleeter:3.8` | CPU-based Spleeter using Python 3.8 (also tagged as `latest`) |
| `deezer/spleeter-gpu:3.6` | GPU-accelerated Spleeter using Python 3.6 |
| `deezer/spleeter-gpu:3.7` | GPU-accelerated Spleeter using Python 3.7 |
| `deezer/spleeter-gpu:3.8` | GPU-accelerated Spleeter using Python 3.8 (also tagged as `latest`) |
| `deezer/spleeter:conda` | Conda-based CPU Spleeter installation |
| `deezer/spleeter-gpu:conda` | Conda-based GPU Spleeter installation |
| `deezer/spleeter:*-2stems` | CPU image with pre-loaded 2stems model |
| `deezer/spleeter:*-4stems` | CPU image with pre-loaded 4stems model |
| `deezer/spleeter:*-5stems` | CPU image with pre-loaded 5stems model |
| `deezer/spleeter-gpu:*-2stems` | GPU image with pre-loaded 2stems model |
| `deezer/spleeter-gpu:*-4stems` | GPU image with pre-loaded 4stems model |
| `deezer/spleeter-gpu:*-5stems` | GPU image with pre-loaded 5stems model |

Sources: [.github/workflows/docker.yml:38-56](), [.github/workflows/docker.yml:97-127]()

## Using Spleeter Docker Images

### Basic Usage

To separate audio using a Spleeter Docker image:

```bash
docker run -v /path/to/audio:/audio -v /path/to/output:/output deezer/spleeter:3.8 separate -o /output /audio/song.mp3
```

This command:
1. Mounts local input directory at `/audio` in the container
2. Mounts local output directory at `/output` in the container
3. Runs the Spleeter container with the `separate` command
4. Processes `song.mp3` and outputs the separated stems to the output directory

### Docker Container Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Docker as Docker Engine
    participant Container as Spleeter Container
    participant Spleeter as Spleeter CLI
    participant Model as Pretrained Model

    User->>Docker: docker run deezer/spleeter
    Docker->>Container: Create & start container
    Container->>Spleeter: Execute spleeter command
    
    alt Conda-based image
        Container->>Container: Activate conda environment
    end
    
    alt Model not pre-downloaded
        Spleeter->>Model: Download model from GitHub
    end
    
    Spleeter->>Spleeter: Process audio file
    Spleeter->>User: Return separated stems
```

Sources: [docker/spleeter.dockerfile:11-13](), [docker/conda-entrypoint.sh:10-13]()

### Using Pre-loaded Model Images

The model-specific images come with pre-downloaded models, which speeds up initial execution by avoiding the model download step:

```bash
docker run -v /path/to/audio:/audio -v /path/to/output:/output deezer/spleeter:3.8-2stems separate -o /output /audio/song.mp3
```

### Using GPU Acceleration

To use GPU acceleration, you must have NVIDIA Docker installed. Then simply use the GPU version of the image:

```bash
docker run --gpus all -v /path/to/audio:/audio -v /path/to/output:/output deezer/spleeter-gpu:3.8 separate -o /output /audio/song.mp3
```

The `--gpus all` flag makes the NVIDIA GPU available to the container.

Sources: [docker/cuda-10-1.dockerfile](), [.github/workflows/docker.yml:42-45]()

## Docker Image Architecture

### Base Images Structure

```mermaid
flowchart TD
    subgraph "Base Images"
        PythonBase["python:3.x<br>Standard Python Image"]
        CUDABase["deezer/python-cuda-10-1:3.x<br>Python + CUDA Libraries"]
    end

    subgraph "Spleeter Components"
        SpleeterPkg["Spleeter Package<br>(pip or conda)"]
        FFmpeg["FFmpeg<br>Audio Processing"]
        libsndfile["libsndfile<br>Audio I/O Library"]
        Models["Pretrained Models<br>(Optional)"]
    end

    subgraph "Final Images"
        SpleeterCPU["deezer/spleeter<br>(CPU Image)"]
        SpleeterGPU["deezer/spleeter-gpu<br>(GPU Image)"]
    end

    PythonBase --> |"Add FFmpeg + libsndfile"| SpleeterCPU
    PythonBase --> |"Add CUDA 10.1"| CUDABase
    CUDABase --> |"Add FFmpeg + libsndfile"| SpleeterGPU
    SpleeterPkg --> SpleeterCPU & SpleeterGPU
    FFmpeg --> SpleeterCPU & SpleeterGPU
    libsndfile --> SpleeterCPU & SpleeterGPU
    Models --> |"For model-specific images"| SpleeterCPU & SpleeterGPU
```

Sources: [docker/spleeter.dockerfile:1-13](), [docker/cuda-10-1.dockerfile](), [docker/spleeter-model.dockerfile:1-9]()

## Building Custom Docker Images

You can build custom Spleeter Docker images to fit your specific needs.

### Building a Standard Spleeter Image

This builds a standard CPU-based Spleeter image:

```bash
docker build \
  --build-arg BASE=python:3.8 \
  --build-arg SPLEETER_VERSION=2.1.2 \
  -t my-spleeter:latest \
  -f docker/spleeter.dockerfile .
```

### Building a GPU-Enabled Image

First, build the CUDA base image:

```bash
docker build \
  --build-arg BASE=python:3.8 \
  -t my-python-cuda:3.8 \
  -f docker/cuda-10-1.dockerfile .
```

Then build the Spleeter GPU image:

```bash
docker build \
  --build-arg BASE=my-python-cuda:3.8 \
  --build-arg SPLEETER_VERSION=2.1.2 \
  -t my-spleeter-gpu:latest \
  -f docker/spleeter.dockerfile .
```

### Building an Image with Pre-loaded Models

```bash
docker build \
  --build-arg BASE=my-spleeter:latest \
  --build-arg MODEL=2stems \
  -t my-spleeter:2stems \
  -f docker/spleeter-model.dockerfile .
```

Sources: [.github/workflows/docker.yml:38-56](), [.github/workflows/docker.yml:97-127](), [docker/spleeter-model.dockerfile:1-9]()

## Container Environment Variables

Spleeter Docker containers use the following environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `MODEL_PATH` | Path where models are stored | `/model` |

Sources: [docker/spleeter.dockerfile:6-7](), [docker/spleeter-conda.dockerfile:6-7]()

## Docker Image Build Workflow

The official Spleeter Docker images are built through an automated GitHub Actions workflow that:

1. Builds the CUDA base images for each Python version
2. Creates the pip-based Spleeter images (CPU and GPU)
3. Creates the conda-based Spleeter images (CPU and GPU)
4. Creates model-specific images for 2stems, 4stems, and 5stems variants

```mermaid
flowchart TD
    BuildCUDA["Build CUDA Base Images<br>For Python 3.6/3.7/3.8"]
    BuildPip["Build pip-based Images<br>CPU & GPU"]
    BuildConda["Build conda-based Images<br>CPU & GPU"]
    BuildModel["Build Model-specific Images<br>2stems/4stems/5stems"]
    Test["Test Images<br>Run separation on example audio"]
    Push["Push Images to Docker Hub"]

    BuildCUDA --> BuildPip & BuildConda
    BuildPip --> Test --> Push
    BuildConda --> Push
    BuildPip & BuildConda --> BuildModel --> Test --> Push
```

Sources: [.github/workflows/docker.yml:10-127]()

## Performance Considerations

### CPU vs GPU Images

- **CPU Images**: Suitable for small-scale processing or environments without GPUs
- **GPU Images**: Significantly faster for batch processing and larger audio files, but require NVIDIA GPUs with CUDA support

### Resource Allocation

When running Docker containers, you can limit resources using Docker's resource constraints:

```bash
docker run --cpus=2 --memory=4g -v /path/to/audio:/audio -v /path/to/output:/output deezer/spleeter:3.8 separate -o /output /audio/song.mp3
```

For GPU containers, you can specify which GPUs to use:

```bash
docker run --gpus '"device=0,1"' -v /path/to/audio:/audio -v /path/to/output:/output deezer/spleeter-gpu:3.8 separate -o /output /audio/song.mp3
```

This command makes only GPUs 0 and 1 available to the container.

Sources: [docker/cuda-10-1.dockerfile](), [docker/spleeter.dockerfile]()

## Troubleshooting

### Common Issues

1. **Model download failures**: When using standard images (not model-specific), ensure the container has internet access to download models from GitHub
2. **Permission issues**: Make sure mounted volumes have appropriate permissions
3. **CUDA compatibility**: For GPU images, ensure your NVIDIA drivers are compatible with CUDA 10.1
4. **Memory issues**: Spleeter can be memory-intensive; consider using the `--memory` flag to allocate more memory to the container

---

# Page: Conda Packaging

# Conda Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.github/workflows/conda.yml](.github/workflows/conda.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [conda/spleeter/meta.yaml](conda/spleeter/meta.yaml)
- [docker/conda.dockerfile](docker/conda.dockerfile)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page documents how Spleeter is packaged for the Conda package manager and provides guidance on using Spleeter via Conda. For information about Docker deployment, see [Docker Deployment](#5.2), and for PyPI packaging information, see [Installation and Setup](#1.1).

## Overview of Conda Distribution

Spleeter is distributed through Conda as an alternative installation method to pip and Docker. The Conda packages are built for both Linux and Windows environments (macOS is not officially supported) and are published to the Anaconda Cloud repository.

### Diagram: Spleeter Conda Distribution Workflow

```mermaid
flowchart TD
    SRC["Source Code (GitHub)"] --> CONDA["Conda Build Process"]
    SRC --> PYPI["PyPI Package"]
    PYPI --> CONDA
    
    CONDA --> META["meta.yaml Configuration"]
    
    subgraph "GitHub Actions Workflow"
        GACTION["conda.yml Workflow"]
        LINUX["Linux Build Job"]
        WIN["Windows Build Job"]
        GACTION --> LINUX
        GACTION --> WIN
    end
    
    META --> GACTION
    
    LINUX --> ANAC["Anaconda Cloud Repository"]
    WIN --> ANAC
    
    ANAC --> USER["End User Installation"]
    
    USER --> ENV["Conda Environment"]
    ENV --> SPLT["Spleeter CLI/API"]
```

Sources: [.github/workflows/conda.yml](), [conda/spleeter/meta.yaml]()

## Conda Package Specifications

The Spleeter Conda package is defined in the `meta.yaml` file, which specifies package metadata, dependencies, build instructions, and testing requirements.

### Package Version and Metadata

The package version is specified in the meta.yaml file. As of the latest information in the repository, the Conda package is at version 2.4.0, which might differ from the current PyPI package version (2.4.2 as indicated in the pyproject.toml file).

```yaml
package:
  name: spleeter
  version: 2.4.0
```

### Diagram: Conda Package Structure

```mermaid
graph TD
    PACKAGE["spleeter Conda Package"]
    
    PACKAGE --> META["Package Metadata"]
    PACKAGE --> DEPS["Dependencies"]
    PACKAGE --> ENTRY["Entry Points"]
    PACKAGE --> TEST["Test Specifications"]
    
    META --> NAME["Name: spleeter"]
    META --> VER["Version: 2.4.0"]
    META --> LICENSE["License: MIT"]
    META --> HOME["Home: GitHub Repository"]
    
    DEPS --> HOST["Host Dependencies"]
    DEPS --> RUN["Runtime Dependencies"]
    
    HOST --> HPYTHON["Python"]
    HOST --> PIP["pip"]
    HOST --> POETRY["poetry"]
    
    RUN --> TF["tensorflow==2.5.0"]
    RUN --> NP["numpy"]
    RUN --> PANDAS["pandas"]
    RUN --> FFMPEG["ffmpeg-python"]
    RUN --> NORBERT["norbert"]
    RUN --> TYPER["typer"]
    RUN --> HTTPX["httpx"]
    
    ENTRY --> CLI["spleeter CLI Command"]
    
    TEST --> IMPORTS["Import Tests"]
```

Sources: [conda/spleeter/meta.yaml]()

### Dependencies

The Conda package has two sets of dependencies:

1. **Host dependencies** (required for building the package):
   - Python
   - pip
   - poetry

2. **Runtime dependencies** (required for running the package):
   - Python
   - tensorflow 2.5.0 (pinned version for both Linux and Windows)
   - numpy
   - pandas
   - ffmpeg-python
   - norbert
   - typer
   - httpx

Note that the Conda package pins the tensorflow version to 2.5.0, while the PyPI package uses 2.12.1 as specified in pyproject.toml.

## Building the Conda Package

The Spleeter team uses GitHub Actions to automate the building and publishing of Conda packages. This process is defined in the `.github/workflows/conda.yml` file.

### Automated Build Process

The GitHub Actions workflow has two main jobs:

1. **build-linux**: Builds Conda packages for Linux with Python 3.7 and 3.8
2. **build-windows**: Builds Conda packages for Windows with Python 3.7

The workflow uses the `conda-build` tool to build the packages and `anaconda-client` to upload them to Anaconda Cloud.

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant conda as "conda-build"
    participant client as "anaconda-client"
    participant cloud as "Anaconda Cloud"
    
    GHA->>conda: Configure channels (anaconda, conda-forge)
    GHA->>conda: Build package (conda build conda/spleeter)
    conda-->>GHA: Package built (.bz2 files)
    GHA->>client: Login to Anaconda Cloud
    GHA->>client: Upload packages
    client->>cloud: Store packages
```

Sources: [.github/workflows/conda.yml]()

### Manual Building

If you want to build the Conda package locally, you can:

1. Clone the Spleeter repository
2. Install conda-build: `conda install conda-build`
3. Add required channels: 
   ```bash
   conda config --add channels anaconda
   conda config --add channels conda-forge
   ```
4. Build the package:
   ```bash
   conda build conda/spleeter
   ```

## Installing and Using the Conda Package

### Installation

To install Spleeter using Conda, you need to have Anaconda or Miniconda installed on your system. Then, you can install Spleeter with:

```bash
conda install -c deezer spleeter
```

It's recommended to create a dedicated Conda environment for Spleeter to avoid dependency conflicts:

```bash
conda create -n spleeter-env -c deezer spleeter
conda activate spleeter-env
```

### Using Spleeter in a Conda Environment

Once installed, you can use Spleeter through its command-line interface:

```bash
spleeter separate -h  # Show help
spleeter separate input_audio.mp3 -p spleeter:2stems -o output_directory
```

Or import it in your Python code:

```python
from spleeter.separator import Separator

separator = Separator('spleeter:2stems')
separator.separate_to_file('input_audio.mp3', 'output_directory')
```

### Conda vs. Other Installation Methods

Conda packaging offers several advantages for certain use cases:

| Installation Method | Advantages | Disadvantages |
|---------------------|------------|---------------|
| **Conda** | - Environment isolation<br>- Binary packages (no compilation needed)<br>- Consistent dependency resolution<br>- Supports both CPU and GPU | - Larger installation size<br>- Not supported on macOS |
| **PyPI (pip)** | - Widely used<br>- Smaller installation footprint<br>- Supports all platforms | - May require compilation of dependencies<br>- Dependency conflicts possible |
| **Docker** | - Complete isolation<br>- Pre-configured environment<br>- No installation needed | - Container overhead<br>- More complex file exchange |

Sources: [conda/spleeter/meta.yaml](), [pyproject.toml]()

## Docker Integration with Conda

The repository also contains a Dockerfile that sets up a Conda environment for Spleeter. This provides another deployment option that combines the isolation of Docker with the package management of Conda.

```mermaid
graph TD
    base["Base Python Image"] --> conda_install["Install Miniconda"]
    conda_install --> config["Configure Conda"]
    config --> env["Create Conda Environment"]
    env --> install["Install Spleeter"]
    install --> entrypoint["Set Entrypoint"]
```

Sources: [docker/conda.dockerfile]()

## Troubleshooting Common Issues

### Version Mismatch

The Conda package may have a different version from the PyPI package. As of the latest repository state, the Conda package is at version 2.4.0 while the PyPI package is at 2.4.2. This may lead to differences in behavior or available features.

### Platform Support

The Conda package is not built for macOS as indicated by the `skip: True  # [osx]` directive in the meta.yaml file. Users on macOS should use the PyPI package instead.

### Tensorflow Compatibility

The Conda package pins tensorflow to version 2.5.0, which may be different from the version used in the PyPI package (2.12.1). This may lead to differences in performance or compatibility.

## Best Practices

1. **Always use a dedicated Conda environment** for Spleeter to avoid dependency conflicts.
2. **Be aware of version differences** between Conda and PyPI packages.
3. **Consider your use case** when choosing between Conda, PyPI, and Docker installations.
4. **Check the repository** for updates on the Conda package version and compatibility.

Sources: [conda/spleeter/meta.yaml](), [pyproject.toml](), [.github/workflows/conda.yml]()

---

# Page: Research Background

# Research Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/spleeter_logo.png](images/spleeter_logo.png)
- [paper.bib](paper.bib)
- [paper.md](paper.md)

</details>



## Purpose and Scope

This document explains the research foundation behind Spleeter, covering the underlying source separation techniques, model architectures, training methodology, performance benchmarks, and academic context. It provides technical insight into how and why Spleeter was developed, and how it relates to the broader Music Information Retrieval (MIR) research landscape. For practical usage information, see [Command Line Interface](#1.2) or [Python API](#1.3).

Sources: [README.md:88-92](), [paper.md:36-42]()

## Music Source Separation Overview

Source separation is a fundamental problem in signal processing that aims to isolate individual sound sources from mixed audio recordings. In the context of music, this typically involves separating a song into its constituent components like vocals, drums, bass, and other instruments.

### Evolution of Music Source Separation

```mermaid
flowchart LR
    subgraph "Research Progression"
        direction LR
        BSS["Blind Source Separation"] --> Matrix["Matrix Factorization\n(NMF/PLCA)"] --> DNN["Deep Neural Networks"] --> CNN["CNN-based Models"] --> UNet["U-Net Architecture"] --> Spleeter["Spleeter\n(State-of-the-art)"]
    end

    subgraph "Evaluation Frameworks"
        SISEC["SiSec Evaluation\nCampaigns"] --> MUSDB["MUSDB18 Dataset"] --> Metrics["SDR/SIR/SAR/ISR\nMetrics"]
    end

    DNN --> SISEC
    MUSDB --> Spleeter
```

Sources: [paper.md:28-29](), [paper.bib:3-11](), [paper.bib:54-65]()

### Source Separation Metrics

The research community evaluates source separation algorithms using four standard metrics:

| Metric | Full Name | Measures |
|--------|-----------|----------|
| SDR | Signal to Distortion Ratio | Overall separation quality |
| SIR | Signal to Interference Ratio | Isolation from other sources |
| SAR | Signal to Artifacts Ratio | Freedom from algorithmic artifacts |
| ISR | source Image to Spatial distortion Ratio | Spatial accuracy preservation |

Sources: [paper.md:62-64](), [paper.bib:54-65]()

## Neural Architecture and Training

Spleeter implements state-of-the-art deep learning techniques for source separation. This section explains the technical details of the neural network architecture and training process.

### U-Net Architecture

Spleeter's models are based on the U-Net architecture, an encoder-decoder convolutional neural network specifically adapted for source separation tasks.

```mermaid
flowchart TD
    Input["Input Spectrogram"] --> Encoder
    
    subgraph "U-Net Architecture"
        Encoder["Encoder (6 layers)"] --> Bottleneck["Bottleneck Layer"]
        Bottleneck --> Decoder["Decoder (6 layers)"]
        
        Encoder -->|"Skip Connections"| Decoder
    end
    
    Decoder --> Masks["Source Masks"]
    Masks --> MaskedSTFT["Masked STFT"]
    Input --> MaskedSTFT
    MaskedSTFT --> ISTFT["Inverse STFT"]
    ISTFT --> Output["Separated Sources"]
    
    subgraph "Training"
        Loss["L1 Loss"] 
    end
    
    Output --> Loss
    GroundTruth["Ground Truth Sources"] --> Loss
```

The implemented U-Net contains:
- 12 total layers (6 encoder, 6 decoder)
- Skip connections between corresponding encoder and decoder layers
- Trained to output soft masks for each target source
- Loss function: L1-norm between masked input spectrograms and target spectrograms

Sources: [paper.md:52-54]()

### Training Process

- **Optimizer**: Adam optimizer
- **Training Data**: Deezer's internal datasets (including the Bean dataset)
- **Training Duration**: Approximately one week on a single GPU
- **Separation Method**: Either soft masking or multi-channel Wiener filtering

Sources: [paper.md:52-54]()

## Performance Benchmarks

Spleeter was benchmarked against other state-of-the-art music source separation systems, notably Open-Unmix and Demucs, using the standard musdb18 dataset.

### Comparison with Other Systems

```mermaid
graph LR
    subgraph "Source Separation Systems"
        Spleeter["Spleeter"]
        OpenUnmix["Open-Unmix"]
        Demucs["Demucs"]
    end
    
    subgraph "Performance Metrics"
        SDR["SDR (Signal to\nDistortion Ratio)"]
        Speed["Processing Speed"]
    end
    
    Spleeter -->|"Competitive"| SDR
    OpenUnmix -->|"Baseline"| SDR
    Demucs -->|"Slightly Better"| SDR
    
    Spleeter -->|"100x faster than\nreal-time (GPU)"| Speed
    OpenUnmix -->|"Slower"| Speed
    Demucs -->|"Slower"| Speed
```

Spleeter achieves competitive performance with state-of-the-art systems while offering significantly faster processing speed.

Sources: [paper.md:62-84](), [README.md:19]()

### Detailed Performance Metrics

The following table shows the performance of Spleeter compared to Open-Unmix and Demucs on the musdb18 benchmark for the 4-stems separation task (all values in dB, higher is better):

| Instrument | Metric | Spleeter (Mask) | Spleeter (MWF) | Open-Unmix | Demucs |
|------------|--------|----------------|----------------|------------|-------|
| Vocals | SDR | 6.55 | 6.86 | 6.32 | 7.05 |
| Vocals | SIR | 15.19 | 15.86 | 13.33 | 13.94 |
| Vocals | SAR | 6.44 | 6.99 | 6.52 | 7.00 |
| Vocals | ISR | 12.01 | 11.95 | 11.93 | 12.04 |
| Bass | SDR | 5.10 | 5.51 | 5.23 | 6.70 |
| Drums | SDR | 5.93 | 6.71 | 5.73 | 7.08 |
| Other | SDR | 4.24 | 4.55 | 4.02 | 4.47 |

Notable observations:
- Spleeter outperforms Open-Unmix on SDR for all instruments
- Demucs achieves slightly better SDR values but is computationally more demanding
- Multi-channel Wiener filtering (MWF) post-processing improves Spleeter's performance

Sources: [paper.md:66-83]()

### Computational Efficiency

Spleeter was designed with speed as a critical factor:

- Can process 100 seconds of stereo audio in less than 1 second on a GeForce RTX 2080 GPU
- Processed the entire musdb18 test dataset (3h27m of audio) in under 2 minutes
- Model loading time: approximately 15 seconds

This efficiency makes Spleeter particularly valuable for processing large music collections or for use in data preparation pipelines for other MIR tasks.

Sources: [paper.md:58-60](), [README.md:19]()

## Research Applications

Spleeter was created to facilitate various MIR research tasks by providing high-quality source separation as a preprocessing step.

```mermaid
flowchart TD
    Spleeter["Spleeter Source Separation"] --> VocalAnalysis["Vocal Analysis"]
    Spleeter --> Transcription["Music Transcription"]
    Spleeter --> Classification["Multi-label Classification"]
    Spleeter --> Other["Other MIR Tasks"]
    
    VocalAnalysis --> LyricsAlign["Audio/Lyrics Alignment"]
    VocalAnalysis --> LyricsTrans["Lyrics Transcription"]
    VocalAnalysis --> SingerID["Singer Identification"]
    VocalAnalysis --> MelodyExtract["Vocal Melody Extraction"]
    
    Transcription --> Chord["Chord Transcription"]
    Transcription --> Drums["Drums Transcription"]
    Transcription --> Bass["Bass Transcription"]
    Transcription --> Beat["Beat Tracking"]
    
    Classification --> Genre["Genre Classification"]
    Classification --> Mood["Mood Detection"]
    
    Other --> Cover["Cover Detection"]
    Other --> Remixing["Creative Remixing"]
    Other --> CustomEval["Custom Model Evaluation"]
```

Sources: [paper.md:36-42](), [README.md:10-17]()

### Potential Research Benefits

- **Data Scarcity Situations**: Isolated stems can help in scenarios with limited labeled data
- **Feature Engineering**: Specific features from isolated sources may improve performance in downstream tasks
- **Benchmarking**: Provides a common baseline for comparing new source separation models
- **Transfer Learning**: Pre-trained models can be fine-tuned for specific applications

Sources: [paper.md:38-40]()

## Research Context and Citation

Spleeter is part of a growing body of research on music source separation. The paper describing Spleeter was published in the Journal of Open Source Software (JOSS) in 2020.

### Citing Spleeter

If using Spleeter in research work, the authors request citation of:

```
@article{spleeter2020,
  doi = {10.21105/joss.02154},
  url = {https://doi.org/10.21105/joss.02154},
  year = {2020},
  publisher = {The Open Journal},
  volume = {5},
  number = {50},
  pages = {2154},
  author = {Romain Hennequin and Anis Khlif and Felix Voituret and Manuel Moussallam},
  title = {Spleeter: a fast and efficient music source separation tool with pre-trained models},
  journal = {Journal of Open Source Software},
  note = {Deezer Research}
}
```

Sources: [README.md:94-109]()

### Related Research

Spleeter builds upon several key papers in the field:
- U-Net architecture for singing voice separation (Jansson et al., 2017)
- Signal Separation Evaluation Campaign (SiSec) methodology
- The MUSDB18 dataset for music separation (Rafii et al., 2017)
- Deezer's previous work on singing voice separation and training data (Pretet et al., 2019)

Contemporaneous systems include:
- Open-Unmix (Stöter et al., 2019)
- Demucs (Défossez et al., 2019)

Sources: [paper.bib:3-145](), [paper.md:62-83]()

## Pre-trained Model Capabilities

Spleeter offers three different pre-trained models, each capable of separating music into a different number of stems:

| Model | Components | Notes |
|-------|------------|-------|
| 2 stems | Vocals, Accompaniment | Basic vocal isolation |
| 4 stems | Vocals, Drums, Bass, Other | Standard multi-instrument separation |
| 5 stems | Vocals, Drums, Bass, Piano, Other | First released model with piano separation |

The 2-stems and 4-stems models were rigorously evaluated on the musdb18 dataset and show state-of-the-art performance. The 5-stems model represents a novel contribution to the field, as it is the first published model capable of isolating the piano component.

Sources: [README.md:15-17](), [paper.md:46-51]()