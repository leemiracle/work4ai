<!-- source: DeepWiki mcp.deepwiki.com · repo deezer/spleeter · page 1 Overview · fetched 2026-12-09 -->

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

