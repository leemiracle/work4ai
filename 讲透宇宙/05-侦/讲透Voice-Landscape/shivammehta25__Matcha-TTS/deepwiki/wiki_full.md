# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/VERSION](matcha/VERSION)

</details>



Matcha-TTS is a fast, non-autoregressive neural text-to-speech (TTS) system that uses conditional flow matching (CFM) to speed up ODE-based speech synthesis. This overview introduces the core concepts, architecture, and capabilities of Matcha-TTS. For installation instructions, see [Installation](#1.1), and for getting started quickly, refer to the [Quick Start Guide](#1.2).

## What is Matcha-TTS?

Matcha-TTS is a text-to-speech system developed to provide high-quality speech synthesis with fast inference speeds. It was introduced in a paper accepted to ICASSP 2024. The system leverages conditional flow matching (similar to rectified flows) to efficiently generate natural-sounding speech without the sequential generation limitations of autoregressive models.

Key features of Matcha-TTS include:

- **Probabilistic approach**: Enables varied outputs rather than deterministic generation
- **Compact memory footprint**: Designed for efficient resource utilization
- **High-quality synthesis**: Produces natural-sounding speech
- **Fast inference**: Significantly faster than traditional autoregressive TTS systems
- **Multi-speaker support**: Can handle multiple speakers in a single model
- **ONNX export**: Supports optimization for deployment environments

Sources: [README.md:20-29]()

## System Architecture

Matcha-TTS follows a modular architecture with several key components working together to transform text into speech.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    Text["Input Text"] --> TextProc["Text Processing"]
    TextProc --> |"Phonemes"| Encoder["Text Encoder (matcha.models.components.text_encoder)"]
    Encoder --> |"Encoded Features"| DurPred["Duration Predictor"]
    Encoder --> |"μx"| Align["Alignment Generation"]
    DurPred --> |"logw"| Align
    Align --> |"Aligned Features (μy)"| CFM["Conditional Flow Matching (matcha.models.components.flow_matching)"]
    CFM --> |"Mel Spectrogram"| Vocoder["HiFiGAN Vocoder"]
    Vocoder --> |"Audio Waveform"| Audio["Audio Output"]
    
    SpeakerID["Speaker ID (optional)"] -.-> Encoder
    SpeakerID -.-> CFM
    Temperature["Temperature Parameter"] --> CFM
    Steps["ODE Solver Steps (n_timesteps)"] --> CFM
    SpeakingRate["Speaking Rate"] --> DurPred
```

Sources: [README.md:22-28](), [matcha/models/matcha_tts.py](), [matcha/models/components/text_encoder.py](), [matcha/models/components/flow_matching.py]()

### Code Components and System Mapping

```mermaid
classDiagram
    class MatchaTTS {
        +TextEncoder encoder
        +CFM decoder
        +Embedding spk_emb
        +synthesise()
        +forward()
    }
    
    class TextEncoder {
        +Encoder text_encoder
        +DurationPredictor duration_predictor
        +forward()
    }
    
    class CFM {
        +Decoder estimator
        +forward()
        +compute_loss()
        +solve_euler()
    }
    
    class TextProcessor {
        +text_to_sequence()
        +cleaned_text_to_sequence()
    }
    
    class HiFiGAN {
        +Generator
        +forward()
    }
    
    class UserInterfaces {
        +CLI
        +GradioApp
        +Notebook
    }
    
    UserInterfaces --> MatchaTTS: "uses"
    MatchaTTS --> TextProcessor: "uses"
    MatchaTTS --> TextEncoder: "contains"
    MatchaTTS --> CFM: "contains"
    MatchaTTS --> HiFiGAN: "uses"
    TextEncoder --> DurationPredictor: "contains"
```

Sources: [matcha/models/matcha_tts.py](), [matcha/models/components/text_encoder.py](), [matcha/models/components/flow_matching.py]()

## Core Components

### Text Processing

The text processing component converts raw text input into phonemes (sound units) that the model can process. It handles text cleaning, normalization, and phoneme conversion.

Sources: [matcha/text/cleaners.py](), [matcha/text/symbols.py]()

### Text Encoder

The Text Encoder transforms phoneme sequences into latent representations and predicts the duration of each phoneme. It consists of:

1. An encoder that processes phonemes into latent representations
2. A duration predictor that estimates how long each phoneme should be when spoken

Sources: [matcha/models/components/text_encoder.py]()

### Conditional Flow Matching (CFM)

The core innovation in Matcha-TTS, the Conditional Flow Matching component:

- Uses the aligned features from the Text Encoder
- Implements a continuous normalizing flow approach
- Efficiently generates mel spectrograms through an ODE solver (Euler method)
- Controlled by temperature and step count parameters

This approach enables non-autoregressive generation, allowing the entire sequence to be generated in parallel rather than sequentially.

Sources: [matcha/models/components/flow_matching.py]()

### Vocoder

The HiFiGAN vocoder converts mel spectrograms (frequency representations) into waveforms (audio signals). It consists of:

- A Generator that transforms mel spectrograms into audio
- Optional denoising process for cleaner output

Sources: [matcha/hifigan/models.py]()

## User Interfaces

Matcha-TTS provides multiple ways to interact with the system:

| Interface | Description | Primary Usage |
|-----------|-------------|---------------|
| Command Line Interface | Simple text-to-speech generation via terminal | Quick synthesis and batch processing |
| Gradio Web UI | Interactive web interface with parameter controls | Experimentation and demonstration |
| Jupyter Notebook | Programmatic interface for Python integration | Development and custom applications |
| ONNX Export | Optimized model format for deployment | Production environments |

Sources: [matcha/cli.py](), [matcha/app.py](), [README.md:62-76]()

## Synthesis Parameters

Matcha-TTS allows controlling various aspects of the generated speech:

| Parameter | Description | Default | Effect |
|-----------|-------------|---------|--------|
| Temperature | Controls variation in output | 0.667 | Higher values increase variability |
| Speaking Rate | Controls speech speed | 1.0 | Higher values speed up speech |
| n_timesteps | Number of ODE solver steps | 10 | More steps increase quality but slow synthesis |
| Speaker ID | (Multi-speaker models only) | 0 | Selects voice identity |

Sources: [README.md:97-115]()

## Training and Customization

Matcha-TTS can be trained on custom datasets, with support for:

- Single-speaker datasets (LJSpeech)
- Multi-speaker datasets (VCTK)
- Memory-optimized configurations
- Extraction of phoneme alignments for improved quality

For detailed information on training, see [Training](#4).

Sources: [README.md:117-290]()

## ONNX Support

Matcha-TTS supports exporting to ONNX format for optimized deployment:

- Export the entire TTS pipeline including the vocoder
- Run inference with CPU or GPU acceleration
- Control synthesis parameters during inference

For more information on ONNX export and inference, see [ONNX Export and Inference](#3.3).

Sources: [README.md:191-253]()

## Technical Foundation

Matcha-TTS is built with modern deep learning frameworks:

- PyTorch 2.0+
- PyTorch Lightning 2.0+
- Hydra 1.3 for configuration
- Supports Python 3.10

Sources: [README.md:7-10]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/experiment/ljspeech_from_durations.yaml](configs/experiment/ljspeech_from_durations.yaml)
- [matcha/utils/rich_utils.py](matcha/utils/rich_utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing Matcha-TTS, a fast text-to-speech system that uses conditional flow matching. For information about using Matcha-TTS after installation, see the [Quick Start Guide](#1.2).

## System Requirements

Matcha-TTS requires:
- Python 3.9 or higher (Python 3.10 recommended)
- PyTorch 2.0 or higher
- CUDA-compatible GPU (optional, but recommended for faster training and inference)

Sources: [setup.py:52](), [requirements.txt:2-4]()

## Installation Methods

```mermaid
flowchart TD
    Start["Start Installation"] --> Method{"Choose Installation Method"}
    Method -->|"Quick & Easy"| PyPI["Install via PyPI"]
    Method -->|"Latest Code"| Source["Install from Source"]
    
    PyPI --> CreateEnv1["Create Environment (Optional)"]
    Source --> CreateEnv2["Create Environment (Optional)"]
    
    CreateEnv1 --> InstallPip["pip install matcha-tts"]
    CreateEnv2 --> CloneRepo["Clone Repository"]
    CloneRepo --> InstallDev["pip install -e ."]
    
    InstallPip --> Verify["Verify Installation"]
    InstallDev --> Verify
    
    Verify --> End["Installation Complete"]
```

### Setting Up a Virtual Environment (Optional)

It's recommended to install Matcha-TTS in a virtual environment to avoid conflicts with other packages:

```bash
# Using conda
conda create -n matcha-tts python=3.10 -y
conda activate matcha-tts

# Or using venv
python -m venv matcha-tts-env
source matcha-tts-env/bin/activate  # On Windows, use: matcha-tts-env\Scripts\activate
```

Sources: [README.md:43-46]()

### Option 1: Install via PyPI (Recommended)

The simplest way to install Matcha-TTS is using pip:

```bash
pip install matcha-tts
```

### Option 2: Install from Source

To install the latest development version from the GitHub repository:

```bash
pip install git+https://github.com/shivammehta25/Matcha-TTS.git
```

Or clone the repository and install it in development mode:

```bash
git clone https://github.com/shivammehta25/Matcha-TTS.git
cd Matcha-TTS
pip install -e .
```

Sources: [README.md:50-60]()

## Package Components and Architecture

When you install Matcha-TTS, you get the following components:

```mermaid
graph TD
    subgraph "Command-Line Tools"
        CLI["matcha-tts"]
        App["matcha-tts-app"]
        DataStats["matcha-data-stats"]
        GetDurations["matcha-tts-get-durations"]
    end
    
    subgraph "Core Components"
        MatchaTTS["MatchaTTS Class"]
        TextEncoder["TextEncoder Class"]
        CFM["CFM (Conditional Flow Matching)"]
        HiFiGAN["HiFiGAN Vocoder"]
        TextProcessor["Text Processor"]
    end
    
    CLI --> MatchaTTS
    App --> MatchaTTS
    DataStats --> Training["Training Pipeline"]
    GetDurations --> Training
    
    MatchaTTS --> TextEncoder
    MatchaTTS --> CFM
    MatchaTTS --> TextProcessor
    MatchaTTS --> Speaker["Speaker Embedding (optional)"]
    
    CLI --> HiFiGAN
    App --> HiFiGAN
    
    CFM --> Decoder["Decoder (U-Net architecture)"]
    TextEncoder --> Encoder["Encoder Transformer"]
    TextEncoder --> DurationPredictor["Duration Predictor"]
```

The command-line tools, defined as entry points in setup.py, provide different ways to interact with the system:

| Command | Purpose | Main Module |
|---------|---------|-------------|
| `matcha-tts` | Command-line interface for TTS synthesis | matcha/cli.py |
| `matcha-tts-app` | Web interface using Gradio | matcha/app.py |
| `matcha-data-stats` | Generate statistics for dataset preparation | matcha/utils/generate_data_statistics.py |
| `matcha-tts-get-durations` | Extract phoneme alignments from models | matcha/utils/get_durations_from_trained_model.py |

Sources: [setup.py:43-50]()

## Package Structure

The installed Matcha-TTS package has the following structure:

```mermaid
graph TD
    subgraph "matcha-tts Package Structure"
        Models["matcha/models/"]
        Text["matcha/text/"]
        Utils["matcha/utils/"]
        HiFiGAN["matcha/hifigan/"]
        Data["matcha/data/"]
        ONNX["matcha/onnx/"]
        Interfaces["CLI and Web Interfaces"]
    end
    
    Models -->|"Main Model"| MatchaTTS["matcha_tts.py"]
    Models -->|"Base Class"| BaseLM["baselightningmodule.py"]
    Models -->|"Components"| Components["components/"]
    
    Components --> TextEnc["text_encoder.py"]
    Components --> Dec["decoder.py"]
    Components --> Flow["flow_matching.py"]
    Components --> Trans["transformer.py"]
    
    Text --> TextInit["__init__.py"]
    Text --> Cleaners["cleaners.py"]
    Text --> Symbols["symbols.py"]
    
    Utils --> MonoAlign["monotonic_align/"]
    Utils --> Audio["audio.py"]
    Utils --> ModelUtils["model.py"]
    Utils --> RichUtils["rich_utils.py"]
    Utils --> DataStats["generate_data_statistics.py"]
    Utils --> GetDur["get_durations_from_trained_model.py"]
    
    HiFiGAN --> HifiModels["models.py"]
    HiFiGAN --> MelDS["meldataset.py"]
    
    Data --> TextMel["text_mel_datamodule.py"]
    
    ONNX --> Export["export.py"]
    ONNX --> Infer["infer.py"]
    
    Interfaces --> CLI["cli.py"]
    Interfaces --> App["app.py"]
```

Sources: [setup.py:41]()

## Dependencies

Matcha-TTS requires several Python packages which are automatically installed during the installation process:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch | >=2.0.0 | Deep learning framework |
| lightning | >=2.0.0 | Training framework |
| hydra-core | ==1.3.2 | Configuration management |
| phonemizer | - | Text-to-phoneme conversion |
| librosa | - | Audio processing |
| torchaudio | - | Audio processing in PyTorch |
| gradio | ==3.43.2 | Web interface |
| Cython | - | Used for monotonic alignment search |
| diffusers | - | Conditional flow matching components |
| numpy, einops | - | Numerical processing utilities |

Sources: [requirements.txt:1-44]()

## Verifying the Installation

To verify that Matcha-TTS has been installed correctly, run:

```bash
matcha-tts --text "Hello, world!"
```

This command will download the required models automatically on first run and generate speech from the provided text. You should see output similar to:

```
Downloading: "https://drive.google.com/uc?id=..." to /home/user/.cache/matcha-tts/matcha_ljspeech.pt
100%|██████████| 85.5M/85.5M [00:02<00:00, 33.8MB/s]
Downloading: "https://drive.google.com/uc?id=..." to /home/user/.cache/matcha-tts/hifigan_ljspeech.pt
100%|██████████| 13.5M/13.5M [00:00<00:00, 42.6MB/s]
Synthesis complete. Audio saved to output_0.wav
```

Sources: [README.md:66-67]()

## ONNX Support (Optional)

Matcha-TTS supports exporting models to ONNX format for optimized inference in production environments.

### Installing ONNX Dependencies

```bash
pip install onnx
pip install onnxruntime         # for CPU inference
pip install onnxruntime-gpu     # for GPU inference (optional)
```

Note: For ONNX export, torch>=2.1.0 is required because the `scaled_product_attention` operator is not exportable in older versions. Install the pre-release version if needed:

```bash
pip install --pre torch>=2.1.0
```

### Using ONNX Export and Inference

To export a model to ONNX format:

```bash
python -m matcha.onnx.export matcha.ckpt model.onnx --n-timesteps 5
```

To run inference with the exported ONNX model:

```bash
python -m matcha.onnx.infer model.onnx --text "Hello, world!" --output-dir ./outputs
```

Sources: [README.md:191-253]()

## Troubleshooting

Common installation issues:

1. **PyTorch Installation Failures**: If you encounter issues with PyTorch installation, consider installing it separately following the instructions on the [PyTorch website](https://pytorch.org/get-started/locally/).

2. **Phonemizer Dependencies**: The phonemizer package may require additional system dependencies. On Linux, you might need to install espeak:

   ```bash
   sudo apt-get install espeak
   ```

3. **Cython Build Errors**: If you encounter errors related to Cython during installation from source, ensure you have a C compiler installed on your system:
   - Windows: Install Visual C++ Build Tools
   - macOS: Install Xcode Command Line Tools (`xcode-select --install`)
   - Linux: Install GCC (`sudo apt-get install build-essential`)

4. **CUDA Compatibility**: If you're using a GPU, ensure that the PyTorch version is compatible with your CUDA version.

5. **Model Download Issues**: If models fail to download automatically, you can manually download them from [the Google Drive folder](https://drive.google.com/drive/folders/17C_gYgEHOxI5ZypcfE_k1piKCtyR0isJ?usp=sharing) mentioned in the README and place them in the `~/.cache/matcha-tts/` directory.

6. **ONNX Export Errors**: If you encounter errors during ONNX export, ensure you're using torch>=2.1.0, as mentioned in the ONNX Support section.

## Next Steps

After installation, you can:

- Try the CLI with `matcha-tts --text "Your text here"`
- Launch the web UI with `matcha-tts-app`
- Open the provided Jupyter notebook with `jupyter notebook synthesis.ipynb`

For more information on basic usage, see the [Quick Start Guide](#1.2).

Sources: [README.md:31-33](), [README.md:62-75]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/app.py](matcha/app.py)
- [matcha/cli.py](matcha/cli.py)

</details>



This guide provides step-by-step instructions to get started with Matcha-TTS, a fast non-autoregressive text-to-speech system built on conditional flow matching. You'll learn how to install the system and use it through different interfaces for speech synthesis.

For detailed information about the system architecture, see [System Architecture](#2), and for training your own models, see [Training](#4).

## Installation

Matcha-TTS can be installed via pip or from source.

### Using pip (recommended)

```bash
# Create optional virtual environment
conda create -n matcha-tts python=3.10 -y
conda activate matcha-tts

# Install Matcha-TTS
pip install matcha-tts
```

### From source

```bash
pip install git+https://github.com/shivammehta25/Matcha-TTS.git
cd Matcha-TTS
pip install -e .
```

Sources: [README.md:41-60]()

## Available Interfaces

Matcha-TTS provides three main interfaces for text-to-speech synthesis: CLI, Gradio web app, and Jupyter notebook.

```mermaid
flowchart TD
    User["User"] --> CLI["Command Line Interface
    matcha-tts"]
    User --> WebApp["Web Interface
    matcha-tts-app"]
    User --> Notebook["Jupyter Notebook
    synthesis.ipynb"]
    
    CLI --> model["MatchaTTS Model"]
    WebApp --> model
    Notebook --> model
    
    model --> audio["Audio Output"]
```

Sources: [README.md:62-75](), [matcha/cli.py:208-417](), [matcha/app.py:149-353]()

## Using the Command Line Interface

The command line interface (CLI) provides the simplest way to generate speech from text.

### Basic Usage

To synthesize speech from a text input:

```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking."
```

This command will:
1. Download the necessary models automatically (if not already downloaded)
2. Process the input text
3. Generate a mel spectrogram
4. Convert it to audio using a vocoder
5. Save the output to the current directory

### CLI Arguments

The most commonly used CLI arguments are:

| Argument | Description | Default |
|----------|-------------|---------|
| `--text` | Text to synthesize | None |
| `--file` | Text file to synthesize | None |
| `--model` | Model to use | `matcha_ljspeech` |
| `--speaking_rate` | Speaking rate (higher = slower) | 0.95 (LJSpeech), 0.85 (VCTK) |
| `--temperature` | Sampling temperature | 0.667 |
| `--steps` | Number of ODE solver steps | 10 |
| `--spk` | Speaker ID (for multi-speaker models) | 0 (VCTK) |
| `--output_folder` | Output folder for saving results | Current directory |

```mermaid
flowchart LR
    start["Start CLI"] --> parseArgs["Parse Arguments"]
    parseArgs --> validateArgs["Validate Arguments"]
    validateArgs --> downloadModels["Download Models
    (if needed)"]
    downloadModels --> loadModel["Load MatchaTTS Model"]
    loadModel --> loadVocoder["Load HiFiGAN Vocoder"]
    loadVocoder --> processText["Process Text Input"]
    processText --> synthesize["Synthesize Speech
    model.synthesise()"]
    synthesize --> generateWaveform["Generate Waveform
    vocoder + denoiser"]
    generateWaveform --> saveOutput["Save Audio & Spectrogram"]
    
    subgraph "Synthesis Parameters"
        temperature["temperature"]
        speakingRate["length_scale"]
        steps["n_timesteps"]
        spk["speaker_id"]
    end
    
    temperature --> synthesize
    speakingRate --> synthesize
    steps --> synthesize
    spk --> synthesize
```

Sources: [matcha/cli.py:208-419](), [README.md:77-116]()

### Examples

#### Modifying the speaking rate:

```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --speaking_rate 1.2
```

Higher values result in slower speech. Values below 1.0 speed up the speech.

#### Changing the temperature (voice variability):

```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --temperature 0.8
```

Higher temperature values introduce more variability in the synthesized speech.

#### Specifying ODE solver steps:

```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --steps 20
```

More steps can improve quality but increase synthesis time.

#### Using multi-speaker model:

```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --model matcha_vctk --spk 16
```

This uses the VCTK model with speaker ID 16 (valid range: 0-107).

#### Processing a file:

```bash
matcha-tts --file input.txt
```

#### Batch processing:

```bash
matcha-tts --file input.txt --batched --batch_size 16
```

Sources: [README.md:77-116](), [matcha/cli.py:208-419]()

## Using the Gradio Web Interface

Matcha-TTS provides a user-friendly web interface using Gradio.

### Starting the Web Interface

```bash
matcha-tts-app
```

This will start a local web server and open a browser window with the interface.

### Web Interface Features

The interface provides:

1. Model selection (LJSpeech single-speaker or VCTK multi-speaker)
2. Text input field
3. Speaker ID selector (for multi-speaker models)
4. Parameter adjustment sliders:
   - Number of ODE steps
   - Length scale (speaking rate)
   - Sampling temperature
5. Phonetized text display
6. Generated mel spectrogram visualization
7. Audio playback
8. Pre-cached examples

```mermaid
flowchart TD
    start["Start Gradio App
    matcha-tts-app"] --> initModels["Initialize Models"]
    
    initModels --> interface["Load Web Interface"]
    interface --> modelSel["Select Model Type"]
    
    modelSel --> LJ["Single Speaker
    matcha_ljspeech"]
    modelSel --> VCTK["Multi Speaker
    matcha_vctk"]
    
    LJ --> textIn["Enter Text"]
    VCTK --> textIn
    VCTK --> speaker["Select Speaker ID"]
    
    textIn --> params["Set Parameters"]
    speaker --> synth["Synthesize Button"]
    params --> synth
    
    synth --> process["Process Text"]
    process --> phonemes["Display Phonemes"]
    process --> synthesis["Synthesize Speech
    model.synthesise()"]
    
    synthesis --> audio["Audio Output"]
    synthesis --> mel["Mel Spectrogram"]
```

Sources: [matcha/app.py:149-353]()

## Speech Synthesis Pipeline

Understanding the pipeline will help you optimize your results:

```mermaid
flowchart LR
    text["Input Text"] --> clean["Text Cleaning"]
    clean --> phones["Phoneme Conversion"]
    phones --> encode["Text Encoding"]
    
    encode --> duration["Duration Prediction"]
    encode --> features["Feature Extraction"]
    
    duration --> align["Alignment Path"]
    features --> align
    
    speakerId["Speaker ID
    (optional)"] -.-> encode
    speakerId -.-> cfm
    
    align --> cfm["Conditional Flow Matching
    (ODE Solver)"]
    temperature["Temperature
    Parameter"] --> cfm
    steps["Number of Steps
    Parameter"] --> cfm
    
    cfm --> mel["Mel Spectrogram"]
    mel --> vocoder["HiFiGAN Vocoder"]
    vocoder --> denoise["Denoiser"]
    denoise --> audio["Audio Waveform"]
```

Sources: [README.md:20-29](), [matcha/cli.py:107-123](), [matcha/app.py:108-122]()

## Using a Custom Trained Model

If you've trained your own Matcha-TTS model, you can use it with the CLI:

```bash
matcha-tts --text "Hello, this is a custom model." --checkpoint_path path/to/model.ckpt
```

By default, the universal HiFiGAN vocoder is used with custom models. For LJSpeech-based custom models, you may want to use:

```bash
matcha-tts --text "Hello, this is a custom model." --checkpoint_path path/to/model.ckpt --vocoder hifigan_T2_v1
```

Sources: [matcha/cli.py:148-155](), [README.md:186-189]()

## ONNX Support for Deployment

For faster inference, especially in production environments, you can export your models to ONNX format.

### Exporting to ONNX

```bash
pip install onnx
python -m matcha.onnx.export matcha.ckpt model.onnx --n-timesteps 5
```

### Inference with ONNX

```bash
pip install onnxruntime  # or onnxruntime-gpu for GPU inference
python -m matcha.onnx.infer model.onnx --text "Hello world" --output-dir ./outputs
```

You can use additional parameters such as `--temperature`, `--speaking_rate`, and `--spk`.

Sources: [README.md:191-253]()

## Troubleshooting

### Common Issues

1. **CUDA/GPU issues**: If you encounter GPU-related errors, try running with the CPU option:
   ```bash
   matcha-tts --text "Test" --cpu
   ```

2. **Model download issues**: If automatic model download fails, you can manually download them from the [repository](https://github.com/shivammehta25/Matcha-TTS-checkpoints/releases/tag/v1.0) and place them in the user data directory (printed in error messages).

3. **Quality issues**: Try increasing the number of ODE steps (e.g., `--steps 50`) for better quality at the cost of inference speed.

4. **Speaker ID errors**: For the VCTK model, ensure the speaker ID is between 0 and 107.

Sources: [matcha/cli.py:171-184](), [matcha/cli.py:188-204]()

## Next Steps

- To understand how Matcha-TTS works internally, refer to [System Architecture](#2)
- To train models with your own data, see [Training](#4)
- For more advanced customization, check [Development Guide](#5)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/models/components/decoder.py](matcha/models/components/decoder.py)
- [matcha/models/components/flow_matching.py](matcha/models/components/flow_matching.py)
- [matcha/models/components/text_encoder.py](matcha/models/components/text_encoder.py)
- [matcha/models/matcha_tts.py](matcha/models/matcha_tts.py)

</details>



This document provides a comprehensive overview of the core architecture of Matcha-TTS. It describes the main components, their interactions, and the data flow through the system. For installation instructions, see [Installation](#1.1), and for usage information, see [Quick Start Guide](#1.2).

Matcha-TTS is a non-autoregressive text-to-speech (TTS) system that uses conditional flow matching to generate high-quality speech efficiently. The architecture follows a modular design consisting of several specialized components working together to transform text input into audio output.

## System Overview

```mermaid
flowchart TB
    subgraph "User Interface Layer"
        CLI["CLI (matcha/cli.py)"]
        App["Gradio App (matcha/app.py)"]
    end
    
    subgraph "Core TTS Pipeline" 
        MatchaTTS["MatchaTTS Class
        (matcha/models/matcha_tts.py)"]
        TextEnc["TextEncoder
        (text_encoder.py)"]
        CFM["Conditional Flow Matching
        (flow_matching.py)"]
        Decoder["Decoder/UNet
        (decoder.py)"]
    end
    
    subgraph "External Components"
        Vocoder["HiFiGAN Vocoder"]
        TextProcess["Text Processing
        (matcha/text)"]
    end
    
    CLI --> MatchaTTS
    App --> MatchaTTS
    
    MatchaTTS --> TextEnc
    MatchaTTS --> CFM
    TextProcess --> MatchaTTS
    
    TextEnc -- "Encoded text (mu_x)" --> MatchaTTS
    TextEnc -- "Duration predictions (logw)" --> MatchaTTS
    
    MatchaTTS -- "Aligned features (mu_y)" --> CFM
    CFM -- "Controls" --> Decoder
    Decoder -- "Mel spectrogram" --> MatchaTTS
    
    MatchaTTS -- "Mel spectrogram" --> Vocoder
    Vocoder -- "Audio waveform" --> Output["Audio Output"]
```

Sources: [matcha/models/matcha_tts.py:23-152](), [README.md:22-31]()

The diagram above shows the high-level architecture of Matcha-TTS. The system is organized into three main layers:

1. **User Interface Layer**: Provides interfaces for interacting with Matcha-TTS (CLI, Gradio web app)
2. **Core TTS Pipeline**: Contains the main components for text-to-speech conversion
3. **External Components**: Includes the vocoder and text processing utilities

At the center of the architecture is the `MatchaTTS` class, which orchestrates the entire text-to-speech process by coordinating the text encoder, conditional flow matching module, and decoder components.

## Core Components

### MatchaTTS Class

The `MatchaTTS` class serves as the central orchestrator of the TTS system. It inherits from `BaseLightningClass` and integrates the encoder, decoder, and conditional flow matching components.

```mermaid
classDiagram
    class BaseLightningClass {
        +update_data_statistics()
        +configure_optimizers()
        +training_step()
        +validation_step()
    }
    
    class MatchaTTS {
        +TextEncoder encoder
        +CFM decoder
        +Embedding spk_emb
        +n_vocab
        +n_spks
        +spk_emb_dim
        +n_feats
        +mel_mean
        +mel_std
        +synthesise(x, x_lengths, n_timesteps, temperature, spks, length_scale)
        +forward(x, x_lengths, y, y_lengths, spks, out_size, cond, durations)
    }
    
    BaseLightningClass <|-- MatchaTTS
```

Sources: [matcha/models/matcha_tts.py:23-74]()

The `MatchaTTS` class has two main methods:

1. **synthesise()**: Used during inference to generate mel-spectrograms from text input
2. **forward()**: Used during training to compute loss values

The `synthesise()` method performs the following steps:
- Processes text input through the encoder to get encoded text features (`mu_x`) and log-scaled durations (`logw`)
- Generates an alignment path based on the predicted durations
- Aligns the encoded text features to get `mu_y`
- Uses the decoder with conditional flow matching to generate the final mel-spectrogram

Sources: [matcha/models/matcha_tts.py:76-151]()

### Text Processing and Encoder

The text encoder component handles text processing, phoneme conversion, and duration prediction. It is implemented in the `TextEncoder` class.

```mermaid
flowchart TB
    subgraph "TextEncoder Component"
        Input["Text Input"] --> Embedding["Phoneme Embedding"]
        Embedding --> PrNet["PreNet (optional)"]
        PrNet --> TEnc["Transformer Encoder"]
        
        SpeakerEmb["Speaker Embedding (optional)"] -.-> TEnc
        
        TEnc --> ProjM["Projection (mu_x)"]
        TEnc --> ProjW["DurationPredictor (logw)"]
        
        ProjM --> MuX["Encoded Text (mu_x)"]
        ProjW --> LogW["Log Durations (logw)"]
    end
    
    MuX --> Align["Alignment Generation"]
    LogW --> Align
    
    Align --> MuY["Aligned Features (mu_y)"]
```

Sources: [matcha/models/components/text_encoder.py:328-410]()

The `TextEncoder` class handles:
- Converting text to phoneme embeddings
- Processing embeddings through a transformer-based encoder
- Generating encoded text representations (`mu_x`)
- Predicting logarithmic durations for each phoneme (`logw`)

Key components within the text encoder include:
- **Encoder**: A transformer-based architecture with self-attention layers
- **DurationPredictor**: A convolutional network that predicts the log duration of each phoneme

The output of the text encoder is used by the main `MatchaTTS` class to create an alignment path between the text and the audio, which guides the mel-spectrogram generation.

Sources: [matcha/models/components/text_encoder.py:70-94](), [matcha/models/components/text_encoder.py:276-325]()

### Conditional Flow Matching and Decoder

The Conditional Flow Matching (CFM) component is the core of Matcha-TTS's non-autoregressive generation capability. It controls how noise is transformed into a mel-spectrogram using the aligned text features as a condition.

```mermaid
flowchart TB
    subgraph "CFM Component"
        MuY["Aligned Features (mu_y)"] --> CFM["Conditional Flow Matching"]
        Random["Random Noise (z)"] --> CFM
        
        SpeakerEmb["Speaker Embedding (optional)"] -.-> CFM
        NTimesteps["Number of Timesteps"] --> CFM
        Temperature["Temperature Parameter"] --> CFM
        
        CFM --> Decoder["UNet Decoder"]
        Decoder --> MelSpec["Mel Spectrogram"]
    end
```

Sources: [matcha/models/components/flow_matching.py:121-133]()

The CFM component:
- Takes random noise and gradually transforms it into a mel-spectrogram
- Uses the aligned text features (`mu_y`) as a condition to guide the generation
- Implements an Euler solver for the ODE that defines the flow

The `Decoder` inside the CFM component has a U-Net-like architecture with:
- **Down blocks**: Process and downsample the input
- **Mid blocks**: Process at the lowest resolution
- **Up blocks**: Upsample and process with skip connections from down blocks

Sources: [matcha/models/components/decoder.py:200-443]()

```mermaid
flowchart TB
    subgraph "Decoder Architecture"
        Input["Input (y, mu_y, mask)"] --> TimeEmb["Time Embedding"]
        TimeEmb --> DownBlocks["Down Blocks (Resnet + Transformer)"]
        DownBlocks --> MidBlocks["Mid Blocks (Resnet + Transformer)"]
        MidBlocks --> UpBlocks["Up Blocks (Resnet + Transformer)"]
        
        DownBlocks -. "Skip Connections" .-> UpBlocks
        
        UpBlocks --> FinalBlock["Final Blocks"]
        FinalBlock --> Output["Output Mel Spectrogram"]
    end
```

Sources: [matcha/models/components/decoder.py:200-444]()

Each block in the decoder contains:
- A ResNet block that processes the signal with convolutional layers
- Transformer/Conformer blocks that apply self-attention mechanisms
- Upsampling or downsampling layers to change resolution

The decoder is the computational workhorse of the system, transforming the aligned features and noise into a coherent mel-spectrogram under the guidance of the CFM algorithm.

## Data Flow Through the System

The following diagram illustrates the complete data flow through Matcha-TTS during the synthesis process:

```mermaid
sequenceDiagram
    participant UI as User Interface
    participant MTTS as MatchaTTS
    participant TE as TextEncoder
    participant CFM as CFM/Decoder
    participant VC as Vocoder
    
    UI->>MTTS: text, n_timesteps, temperature, speaker_id
    MTTS->>TE: text, text_lengths, speaker_embedding
    TE->>TE: Embed phonemes
    TE->>TE: Process through encoder
    TE->>MTTS: mu_x (encoded text), logw (log durations)
    
    MTTS->>MTTS: Convert logw to durations
    MTTS->>MTTS: Generate alignment path
    MTTS->>MTTS: Align mu_x to get mu_y
    
    MTTS->>CFM: mu_y, mask, n_timesteps, temperature, speaker_embedding
    CFM->>CFM: Generate random noise z
    CFM->>CFM: Set up time span for ODE solver
    
    loop For each time step
        CFM->>CFM: Apply estimator network
        CFM->>CFM: Update solution with Euler step
    end
    
    CFM->>MTTS: Generated mel spectrogram
    MTTS->>VC: Denormalized mel spectrogram
    VC->>UI: Audio waveform
```

Sources: [matcha/models/matcha_tts.py:76-151](), [matcha/models/components/flow_matching.py:32-85]()

The synthesis process in Matcha-TTS follows these steps:

1. **Text Processing**:
   - Input text is converted to phoneme IDs
   - Phonemes are embedded into vectors
   - Text encoder processes these embeddings to produce encoded text (`mu_x`) and log durations (`logw`)

2. **Alignment**:
   - Predicted log durations are converted to actual durations
   - An alignment path is generated to map the text to the audio timeline
   - Encoded text features are aligned using this path to produce `mu_y`

3. **Mel Spectrogram Generation**:
   - Random noise is generated as a starting point
   - The CFM module iteratively transforms this noise into a mel spectrogram
   - This is done using an Euler ODE solver with a specified number of steps

4. **Audio Generation**:
   - The generated mel spectrogram is denormalized
   - A HiFiGAN vocoder converts the mel spectrogram into audio waveforms

## Training Process

While this document focuses on the inference architecture, it's worth noting that Matcha-TTS is trained using a combination of losses:

1. **Duration Loss**: Ensures accurate timing prediction
2. **Prior Loss**: Aligns the encoder outputs with mel-spectrograms
3. **Flow Matching Loss**: Trains the CFM to transform noise into mel-spectrograms

During training, the system uses Monotonic Alignment Search (MAS) to find the most likely alignment between text and audio, which provides supervision for the duration predictor.

Sources: [matcha/models/matcha_tts.py:153-245]()

## Integration with External Components

Matcha-TTS integrates with several external components:

1. **Vocoder**: Typically HiFiGAN, which converts mel-spectrograms to audio waveforms
2. **ONNX Export**: The system can be exported to ONNX format for optimized inference
3. **User Interfaces**: CLI and Gradio web interface expose the system to users

The modular design allows components to be improved or replaced independently. For example, the vocoder can be swapped with different implementations or the decoder architecture can be modified without affecting other parts of the system.

## Conclusion

Matcha-TTS's architecture combines several state-of-the-art techniques to create a fast, high-quality text-to-speech system:

- Transformer-based text encoding with duration prediction
- Conditional flow matching for non-autoregressive mel-spectrogram generation
- U-Net-style decoder with transformer/conformer blocks
- HiFiGAN vocoder for high-fidelity audio synthesis

The system's modular design and separation of concerns allow for flexibility in development and deployment while maintaining high performance and quality.

For more detailed information on specific components, see:
- [Text Processing](#2.1)
- [Encoder](#2.2)
- [Conditional Flow Matching](#2.3)
- [Vocoder](#2.4)

---

# Page: Text Processing

# Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [configs/experiment/hifi_dataset_piper_phonemizer.yaml](configs/experiment/hifi_dataset_piper_phonemizer.yaml)
- [matcha/text/__init__.py](matcha/text/__init__.py)
- [matcha/text/cleaners.py](matcha/text/cleaners.py)

</details>



This document describes the text processing pipeline in Matcha-TTS, which is responsible for transforming raw input text into phoneme sequences that can be processed by the encoder component. For information about how these phoneme sequences are encoded into latent representations, see [Encoder](#2.2).

## Overview

The text processing system converts raw text input into numerical sequences representing phonemes that the model understands. This critical first step in the speech synthesis pipeline ensures consistent and linguistically accurate input for the encoder.

```mermaid
flowchart LR
    InputText["Input Text"] --> TextCleaning["Text Cleaning"]
    TextCleaning --> Phonemization["Phonemization"]
    Phonemization --> SymbolToID["Symbol to ID Conversion"]
    SymbolToID --> PhonemeSequence["Phoneme Sequence"]
    
    subgraph "Text Processing Pipeline"
        TextCleaning
        Phonemization
        SymbolToID
    end
```

Sources: [matcha/text/__init__.py:1-57](), [matcha/text/cleaners.py:1-145]()

## Text Cleaning Functions

Matcha-TTS offers several text cleaning options, each designed for different use cases:

| Cleaner | Purpose | Processing Steps |
|---------|---------|-----------------|
| `basic_cleaners` | Simple normalization | Lowercase, collapse whitespace |
| `transliteration_cleaners` | Non-English text | Convert to ASCII, lowercase, collapse whitespace |
| `english_cleaners2` | English text (default) | Convert to ASCII, lowercase, expand abbreviations, convert to phonemes |

The system also provides several utility functions for text normalization:

- `lowercase`: Converts text to lowercase
- `collapse_whitespace`: Replaces multiple whitespace characters with a single space
- `convert_to_ascii`: Transliterates Unicode characters to ASCII
- `expand_abbreviations`: Expands common abbreviations (e.g., "Mr." to "mister")
- `remove_brackets`: Removes brackets ([], (), {}) from text

Sources: [matcha/text/cleaners.py:68-114]()

## Phonemization Process

For English text, Matcha-TTS uses the `english_cleaners2` function, which converts text to phonemes using the espeak backend via the phonemizer library.

```mermaid
flowchart TD
    Text["Raw Text"] --> NormalizeText["Normalize Text
    (ASCII conversion, 
    lowercase, 
    expand abbreviations)"]
    
    NormalizeText --> Phonemizer["Phonemizer
    (espeak backend)"]
    
    Phonemizer --> Cleanup["Post-process
    (remove brackets,
    collapse whitespace)"]
    
    Cleanup --> Phonemes["Phonetic Transcription"]
    
    class Phonemizer key
```

The phonemizer is initialized once globally with specific settings to improve performance:

```
global_phonemizer = phonemizer.backend.EspeakBackend(
    language="en-us",
    preserve_punctuation=True,
    with_stress=True,
    language_switch="remove-flags"
)
```

This configuration:
- Uses American English pronunciation
- Preserves punctuation marks in the output
- Includes stress markers in the phonetic transcription
- Removes language switch markers

Sources: [matcha/text/cleaners.py:26-33](), [matcha/text/cleaners.py:105-114]()

## IPA Simplification

An optional `ipa_simplifier` function is available to normalize certain International Phonetic Alphabet (IPA) symbols for consistency:

| Original | Simplified |
|----------|------------|
| ɐ | ə |
| ˈə | ə |
| ʤ | dʒ |
| ʧ | tʃ |
| ᵻ | ɪ |

Sources: [matcha/text/cleaners.py:117-128]()

## Symbol to ID Conversion

After text cleaning and phonemization, each symbol (phoneme) is converted to a numerical ID based on a predefined mapping:

```mermaid
flowchart LR
    Phonemes["Phonemes
    (e.g., 'h ə l oʊ')"] --> SymbolMapping["Symbol to ID Mapping"]
    SymbolMapping --> IDSequence["ID Sequence
    (e.g., [12, 45, 23, 67])"]
    
    subgraph "Symbol Conversion Process"
        SymbolMapping
    end
```

The conversion process involves:

1. Loading the symbol set from `matcha/text/symbols.py`
2. Creating mappings between symbols and their corresponding IDs
3. Converting each symbol in the cleaned/phonemized text to its ID
4. Returning the sequence of numerical IDs

The system also provides:
- `text_to_sequence`: Converts raw text to ID sequences by applying cleaners first
- `cleaned_text_to_sequence`: Converts already cleaned text to ID sequences
- `sequence_to_text`: Converts ID sequences back to text

Sources: [matcha/text/__init__.py:14-57]()

## Integration with Model

The text processing pipeline integrates with the rest of the Matcha-TTS system as follows:

```mermaid
flowchart LR
    Text["Input Text"] --> TextProc["Text Processing"]
    TextProc --> Encoder["Text Encoder"]
    
    subgraph "text_to_sequence()"
        CleanText["_clean_text()"] --> ConvertToIDs["Symbol to ID Conversion"]
    end
    
    TextProc --> CleanText
    ConvertToIDs --> Encoder
```

The processed phoneme sequences are passed to the encoder component, which transforms them into latent representations and predicts their durations. This forms the foundation for the subsequent alignment and mel spectrogram generation phases.

Sources: [matcha/text/__init__.py:14-28]()

## Available Cleaner Options

When configuring Matcha-TTS, you can select the appropriate cleaner function based on your needs:

| Cleaner Name | Best For | Notes |
|--------------|----------|-------|
| `english_cleaners2` | English text | Most comprehensive; includes phonemization |
| `basic_cleaners` | Custom symbol sets | When you want to handle specific characters |
| `transliteration_cleaners` | Non-English text | When you need ASCII conversion |

There is also a commented-out implementation of an alternative phonemizer using `piper_phonemize`, which can be enabled if needed by installing the required dependency.

Sources: [matcha/text/cleaners.py:131-144](), [configs/experiment/hifi_dataset_piper_phonemizer.yaml:1-15]()

---

# Page: Encoder

# Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [matcha/models/components/text_encoder.py](matcha/models/components/text_encoder.py)
- [matcha/models/matcha_tts.py](matcha/models/matcha_tts.py)

</details>



The Encoder component in Matcha-TTS is responsible for transforming input phonemes into latent representations and predicting durations for each phoneme. This document details the architecture and functionality of the encoder, which serves as a critical bridge between text processing and the generation of mel spectrograms. For information about how the encoder's outputs are used in subsequent stages, see [Conditional Flow Matching](#2.3).

## Overview

The encoder in Matcha-TTS transforms phoneme sequences into encoded representations that capture linguistic features needed for speech synthesis. It consists of two main outputs:

1. **Latent representation (`mu_x`)**: A set of features that represent the phonetic content
2. **Duration prediction (`logw`)**: Log-scaled durations that determine how long each phoneme should be when spoken

These outputs are essential for the alignment process that maps text to audio in non-autoregressive TTS systems.

Sources: [matcha/models/components/text_encoder.py:328-410]()

## Architecture

The encoder architecture follows a transformer-based design with enhancements for text-to-speech applications.

```mermaid
flowchart TD
    Input["Phoneme Sequence"] --> Embedding["Phoneme Embedding"]
    Embedding --> Prenet["Optional Prenet"]
    
    SpeakerID["Speaker ID (optional)"] --> SpeakerEmb["Speaker Embedding"]
    SpeakerEmb --> Concat["Concatenation"]
    
    Prenet --> Concat
    Concat --> TransformerEnc["Transformer Encoder"]
    
    TransformerEnc --> MuProj["mu Projection"]
    TransformerEnc --> DurProj["Duration Prediction"]
    
    MuProj --> MuOutput["mu_x (Latent Features)"]
    DurProj --> LogwOutput["logw (Log Durations)"]
```

Sources: [matcha/models/components/text_encoder.py:328-410]()

## TextEncoder Class

The `TextEncoder` class is the main entry point for the encoder functionality. It performs the following steps:

1. Embeds input phoneme IDs into dense vectors
2. Optionally processes through a prenet (a series of convolutional layers)
3. Processes the embeddings through a transformer encoder
4. Projects the encoder output to obtain feature representations (`mu`)
5. Predicts log durations (`logw`) for each phoneme

### Initialization

The `TextEncoder` is initialized with the following parameters:

| Parameter | Description |
|-----------|-------------|
| `encoder_type` | Type of encoder to use |
| `encoder_params` | Parameters for the encoder (n_feats, n_channels, etc.) |
| `duration_predictor_params` | Parameters for the duration predictor |
| `n_vocab` | Size of the phoneme vocabulary |
| `n_spks` | Number of speakers (for multi-speaker models) |
| `spk_emb_dim` | Dimension of speaker embeddings |

Sources: [matcha/models/components/text_encoder.py:329-347]()

### Forward Pass

The forward pass of the TextEncoder takes:
- `x`: Phoneme sequence tensor
- `x_lengths`: Lengths of each sequence in the batch
- `spks` (optional): Speaker embeddings for multi-speaker models

And returns:
- `mu`: The encoded latent representation
- `logw`: Predicted log durations
- `x_mask`: Mask tensor for variable-length processing

```mermaid
sequenceDiagram
    participant Input as "Input Phoneme IDs"
    participant Embed as "TextEncoder.emb"
    participant Prenet as "TextEncoder.prenet"
    participant Encoder as "TextEncoder.encoder"
    participant ProjM as "TextEncoder.proj_m"
    participant ProjW as "TextEncoder.proj_w"
    participant Output as "Output (mu, logw, x_mask)"
    
    Input->>Embed: Phoneme IDs to embeddings
    Embed->>Prenet: Process embeddings
    Note over Prenet: Optional processing through ConvReluNorm
    Prenet->>Encoder: Process through transformer encoder
    Encoder->>ProjM: Project to features (mu)
    Encoder->>ProjW: Project to log durations (logw)
    ProjM->>Output: Return mu
    ProjW->>Output: Return logw
```

Sources: [matcha/models/components/text_encoder.py:378-410]()

## Encoder Components

### Transformer Encoder

The `Encoder` class implements a transformer encoder with self-attention layers. Each layer consists of:

1. Multi-head self-attention
2. Layer normalization
3. Feed-forward network
4. Another layer normalization

```mermaid
flowchart LR
    Input["Input"] --> Att["MultiHeadAttention"]
    Att --> Add1["Add & Norm"]
    Add1 --> FFN["Feed Forward Network"]
    FFN --> Add2["Add & Norm"]
    Add2 --> Output["Output"]
```

Sources: [matcha/models/components/text_encoder.py:276-326]()

### Multi-Head Attention

The `MultiHeadAttention` class implements the attention mechanism with rotary positional embeddings (RoPE). This approach encodes position information directly into the key and query transformations, which helps maintain relative position information between tokens.

Key components:
- Query, key, and value projections
- Rotary positional embeddings
- Attention calculation with optional proximal bias

Sources: [matcha/models/components/text_encoder.py:175-252]()

### Duration Predictor

The `DurationPredictor` predicts the log duration for each phoneme. It consists of:

1. Two convolutional layers with ReLU activations
2. Layer normalization
3. Dropout for regularization
4. Final projection to a single value (the log duration)

```mermaid
flowchart LR
    Input["Input"] --> Conv1["Conv1D"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Norm1["LayerNorm"]
    Norm1 --> Drop1["Dropout"]
    Drop1 --> Conv2["Conv1D"]
    Conv2 --> ReLU2["ReLU"]
    Norm2["LayerNorm"] --> Drop2["Dropout"]
    ReLU2 --> Norm2
    Drop2 --> Proj["Projection to 1D"]
    Proj --> Output["logw (Log Durations)"]
```

Sources: [matcha/models/components/text_encoder.py:70-94]()

## Integration with Matcha-TTS

The encoder is integrated into the Matcha-TTS system as follows:

1. The `MatchaTTS` class initializes a `TextEncoder` instance
2. During synthesis, the encoder produces `mu_x` and `logw`
3. These outputs are used to generate an alignment path
4. The alignment path maps encoder outputs to the mel-spectrogram time dimension
5. The aligned features feed into the Conditional Flow Matching (CFM) model

```mermaid
flowchart TD
    subgraph "TextEncoder"
        PhonemeEmbed["Phoneme Embedding"]
        TextEnc["Transformer Encoder"]
        DurPred["Duration Predictor"]
    end
    
    subgraph "MatchaTTS"
        XInput["Phoneme IDs"] --> PhonemeEmbed
        PhonemeEmbed --> TextEnc
        TextEnc --> Mu["mu_x (Features)"]
        TextEnc --> DurPred
        DurPred --> Logw["logw (Log Durations)"]
        
        Logw --> Durations["exp(logw) * x_mask"]
        Durations --> Alignment["Generate Alignment Path"]
        Mu --> Alignment
        
        Alignment --> AlignedFeatures["Aligned Features (mu_y)"]
        AlignedFeatures --> CFM["Conditional Flow Matching"]
    end
```

Sources: [matcha/models/matcha_tts.py:55-62](), [matcha/models/matcha_tts.py:118-135]()

## Key Features

1. **Transformer-based architecture** for efficient parallel processing
2. **Rotary positional embeddings** for better handling of positional information
3. **Duration prediction** integrated into the encoder
4. **Multi-speaker support** through speaker embeddings
5. **Variable-length processing** with masking

Sources: [matcha/models/components/text_encoder.py:97-173](), [matcha/models/components/text_encoder.py:328-410]()

## Usage in Synthesis

During speech synthesis, the encoder's outputs drive the subsequent processes:

1. The `mu_x` tensor represents the phonetic content
2. The `logw` prediction is converted to absolute durations (`w_ceil`)
3. These durations determine how long each phoneme should be in the final audio
4. An alignment path maps encoded text features to the time dimension
5. The aligned features (`mu_y`) become the input to the CFM decoder

Sources: [matcha/models/matcha_tts.py:76-151]()

---

# Page: Conditional Flow Matching

# Conditional Flow Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [matcha/models/components/decoder.py](matcha/models/components/decoder.py)
- [matcha/models/components/flow_matching.py](matcha/models/components/flow_matching.py)
- [matcha/models/components/transformer.py](matcha/models/components/transformer.py)
- [matcha/models/matcha_tts.py](matcha/models/matcha_tts.py)

</details>



Conditional Flow Matching (CFM) is a core component of the Matcha-TTS system that generates mel spectrograms from aligned features. It sits between the Text Encoder and Vocoder components, serving as the primary mechanism for transforming encoded text representations into audio-ready mel spectrograms using a probability flow-based approach. This page explains the implementation, architecture, and behavior of the CFM component in Matcha-TTS.

## Overview

Matcha-TTS uses Conditional Flow Matching to transform aligned encoder features (μy) into high-quality mel spectrograms. Unlike autoregressive models that generate outputs sequentially, CFM enables parallel generation by solving an ordinary differential equation (ODE) that transforms random noise into a structured mel spectrogram conditioned on the text encoding.

```mermaid
flowchart LR
    subgraph "Input"
        MuY["Aligned Features (μy)"]
        Mask["Output Mask"]
        SpeakerEmb["Speaker Embedding (optional)"]
    end

    subgraph "CFM Component"
        NoiseGen["Random Noise\nGeneration"]
        Solver["ODE Solver\n(Euler Method)"]
        Estimator["Neural Network\nEstimator (Decoder)"]
    end

    subgraph "Output"
        MelSpec["Mel Spectrogram"]
    end

    MuY --> Estimator
    Mask --> Estimator
    SpeakerEmb -.-> Estimator
    NoiseGen --> Solver
    Estimator --> Solver
    Solver --> MelSpec

    style MuY fill:#f4f4f4,stroke:#333
    style MelSpec fill:#f4f4f4,stroke:#333
```

Sources: [matcha/models/components/flow_matching.py:32-53](), [matcha/models/matcha_tts.py:138]()

## Architecture

The CFM component in Matcha-TTS consists of two main classes:
1. **BASECFM**: Abstract base class that implements the core flow matching logic
2. **CFM**: Concrete implementation that uses a UNet-like Decoder as the estimator network

```mermaid
classDiagram
    class BASECFM {
        +n_feats: int
        +n_spks: int
        +spk_emb_dim: int
        +solver: string
        +sigma_min: float
        +estimator: NeuralNetwork
        +forward(mu, mask, n_timesteps, temperature, spks, cond)
        +solve_euler(x, t_span, mu, mask, spks, cond)
        +compute_loss(x1, mask, mu, spks, cond)
    }
    
    class CFM {
        +estimator: Decoder
    }
    
    class Decoder {
        +time_embeddings: SinusoidalPosEmb
        +time_mlp: TimestepEmbedding
        +down_blocks: ModuleList
        +mid_blocks: ModuleList
        +up_blocks: ModuleList
        +final_block: Block1D
        +final_proj: Conv1d
        +forward(x, mask, mu, t, spks, cond)
    }
    
    BASECFM <|-- CFM
    CFM *-- Decoder
```

Sources: [matcha/models/components/flow_matching.py:12-133](), [matcha/models/components/decoder.py:200-443]()

### Decoder Architecture

The estimator used in CFM is a Decoder with a UNet-like architecture that features:

1. Time embedding using sinusoidal positional embeddings
2. A sequence of down blocks that reduce the temporal resolution
3. Middle blocks that process the compressed representation
4. Up blocks that restore the temporal resolution through skip connections
5. Final convolution layers to produce the output

The architecture allows for different block types (transformer or conformer) and configurable parameters.

```mermaid
flowchart TD
    Input["Input:\nNoise + Aligned Features + Speaker Embedding"]
    TimeEmb["Time Embedding"]
    DownBlocks["Down Blocks:\nResNet + Transformer/Conformer + Downsample"]
    MidBlocks["Mid Blocks:\nResNet + Transformer/Conformer"]
    UpBlocks["Up Blocks:\nResNet + Transformer/Conformer + Upsample\n(with skip connections)"]
    FinalBlock["Final Block:\nConvolution Layers"]
    Output["Output:\nMel Spectrogram"]

    Input --> TimeEmb
    Input --> DownBlocks
    TimeEmb --> DownBlocks
    DownBlocks -->|"Features"| MidBlocks
    DownBlocks -->|"Skip Connections"| UpBlocks
    MidBlocks --> UpBlocks
    UpBlocks --> FinalBlock
    FinalBlock --> Output
```

Sources: [matcha/models/components/decoder.py:200-317](), [matcha/models/components/decoder.py:363-443]()

## Flow Matching Process

### Inference (Generation)

During inference, the CFM component transforms random noise into a mel spectrogram through the following steps:

1. Generate random Gaussian noise with the same shape as the target mel spectrogram
2. Set up a time span from 0 to 1, divided into `n_timesteps` steps
3. Use an Euler solver to iteratively refine the noise into a structured mel spectrogram
4. At each step, the decoder estimates the direction and magnitude of change
5. Return the final refined mel spectrogram

```mermaid
sequenceDiagram
    participant Input as "Input (μy, mask, spks)"
    participant CFM as "CFM Component"
    participant Noise as "Random Noise Generator"
    participant Solver as "Euler ODE Solver"
    participant Estimator as "Neural Network Estimator"
    participant Output as "Output (Mel Spectrogram)"
    
    Input ->> CFM: Provide aligned features
    CFM ->> Noise: Generate random noise z
    Noise ->> CFM: Return noise
    CFM ->> Solver: Initiate solver with z
    
    loop For each timestep
        Solver ->> Estimator: Current state x, time t, and μy
        Estimator ->> Solver: Compute vector field (dphi_dt)
        Solver ->> Solver: Update x = x + dt * dphi_dt
    end
    
    Solver ->> CFM: Return final state
    CFM ->> Output: Return generated mel spectrogram
```

Sources: [matcha/models/components/flow_matching.py:32-53](), [matcha/models/components/flow_matching.py:55-85]()

The key parameters for the generation process are:

| Parameter | Description |
|-----------|-------------|
| `n_timesteps` | Number of steps for the ODE solver (higher values give better quality but slower generation) |
| `temperature` | Controls the variance of the initial noise (higher values give more diversity but potentially less quality) |
| `sigma_min` | Minimum noise level used in training (default: 1e-4) |

### Training

During training, the CFM component is trained using a conditional flow matching loss that:

1. Samples a random time `t` between 0 and 1
2. Interpolates between random noise and the target using `t`
3. Computes the target velocity field `u`
4. Uses the estimator to predict the velocity field
5. Computes mean squared error between predicted and target velocity fields

This approach trains the estimator to learn the vector field that solves the ODE connecting noise to the target mel spectrogram.

Sources: [matcha/models/components/flow_matching.py:87-118](), [matcha/models/matcha_tts.py:236-245]()

## Integration with Matcha-TTS

In the Matcha-TTS system, the CFM component is integrated into the overall pipeline as follows:

1. The encoder processes phonemes and predicts durations
2. Durations are used to align encoded features to create `μy`
3. CFM takes `μy` and generates a refined mel spectrogram
4. The vocoder converts the mel spectrogram to audio

During training, three losses are computed:
1. Duration loss: Loss between predicted and extracted durations
2. Prior loss: Loss between encoder outputs and target mel spectrogram
3. Flow matching loss: Loss for the CFM component

```mermaid
flowchart LR
    subgraph "Encoder"
        Phonemes["Phonemes"] --> TextEncoder["Text Encoder"]
        TextEncoder --> MuX["Encoded Text (μx)"]
        TextEncoder --> DurPredictor["Duration Predictor"]
        DurPredictor --> Durations["Log Durations"]
    end
    
    subgraph "Alignment"
        MuX --> AlignProc["Alignment Process"]
        Durations --> AlignProc
        AlignProc --> MuY["Aligned Features (μy)"]
    end
    
    subgraph "CFM"
        MuY --> CFMComponent["Conditional Flow Matching"]
        CFMComponent --> MelSpec["Mel Spectrogram"]
    end
    
    subgraph "Vocoder"
        MelSpec --> HiFiGAN["HiFiGAN Vocoder"]
        HiFiGAN --> Audio["Audio Waveform"]
    end
    
    style MelSpec fill:#f4f4f4,stroke:#333
    style Audio fill:#f4f4f4,stroke:#333
```

Sources: [matcha/models/matcha_tts.py:76-151](), [matcha/models/matcha_tts.py:153-245]()

## Technical Implementation Details

### Estimator Network

The estimator network in CFM is a UNet-like architecture that processes:
- Target-shape noise
- Aligned encoder features (μy)
- Speaker embeddings (for multi-speaker models)
- Time embeddings (to indicate the current diffusion step)

The decoder uses skip connections to preserve spatial information during downsampling and upsampling, similar to traditional UNet architectures. It can use either Transformer or Conformer blocks as the core building blocks.

Sources: [matcha/models/components/decoder.py:200-443](), [matcha/models/components/flow_matching.py:122-132]()

### ODE Solver

The ODE solver used in CFM is a simple Euler method that:
1. Starts with random noise
2. Iteratively updates the state using the estimated vector field
3. Returns the final state after a fixed number of steps

The solver implements the equation:
```
x_new = x + dt * dphi_dt
```

Where:
- `x` is the current state
- `dt` is the time step size
- `dphi_dt` is the estimated vector field from the neural network

Sources: [matcha/models/components/flow_matching.py:55-85]()

## Usage Examples

During inference, the CFM component is used in the `synthesise` method of the `MatchaTTS` class:

```python
decoder_outputs = self.decoder(mu_y, y_mask, n_timesteps, temperature, spks)
```

This generates a mel spectrogram that is then denormalized and can be passed to the vocoder to produce the final audio.

Sources: [matcha/models/matcha_tts.py:138](), [matcha/models/matcha_tts.py:76-151]()

During training, the CFM component computes a loss that is combined with the duration and prior losses:

```python
diff_loss, _ = self.decoder.compute_loss(x1=y, mask=y_mask, mu=mu_y, spks=spks, cond=cond)
```

Sources: [matcha/models/matcha_tts.py:236-245]()

## Conclusion

Conditional Flow Matching is a critical component of the Matcha-TTS system that enables non-autoregressive, high-quality mel spectrogram generation. By using a flow-based approach with an ODE solver, CFM can efficiently transform noise into structured mel spectrograms conditioned on encoded text representations. The UNet-like architecture of the estimator, combined with the Euler solver, provides a balance between generation quality and speed.

---

# Page: Vocoder

# Vocoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [matcha/hifigan/meldataset.py](matcha/hifigan/meldataset.py)
- [matcha/hifigan/models.py](matcha/hifigan/models.py)
- [matcha/utils/audio.py](matcha/utils/audio.py)

</details>



The Vocoder is the final component in the Matcha-TTS pipeline, responsible for converting mel spectrograms produced by the Conditional Flow Matching (CFM) Decoder into audio waveforms. This document explains the vocoder implementation in Matcha-TTS, which uses a HiFiGAN model, its architecture, and how it interfaces with the rest of the system. For information about the Decoder that produces the mel spectrograms, see [Conditional Flow Matching](#2.3).

## Overview

In the Matcha-TTS pipeline, the vocoder acts as the bridge between the intermediate mel spectrogram representation and the final audio output. The system employs HiFiGAN, a state-of-the-art neural vocoder known for its efficiency and high-quality audio synthesis.

```mermaid
flowchart LR
    subgraph "Matcha-TTS Pipeline"
        Text["Input Text"] --> Phonemes["Phonemes"]
        Phonemes --> Encoder["Text Encoder"]
        Encoder --> Aligner["Duration & Alignment"]
        Aligner --> Decoder["Decoder/CFM"]
        Decoder --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["HiFiGAN Vocoder"]
        Vocoder --> Audio["Audio Waveform"]
    end
    
    style MelSpec fill:#f9f,stroke:#333
    style Audio fill:#f9f,stroke:#333
    style Vocoder stroke:#333,stroke-width:3px
```

Sources: [matcha/hifigan/models.py]()

## HiFiGAN Architecture

The HiFiGAN vocoder used in Matcha-TTS is implemented as a generator network that transforms mel spectrograms into raw waveforms through a series of upsampling layers and residual blocks.

```mermaid
flowchart TD
    MelSpec["Mel Spectrogram Input"] --> ConvPre["Conv Pre (7×1)"]
    ConvPre --> Upsample1["Upsample Block 1"]
    Upsample1 --> Upsample2["Upsample Block 2"]
    Upsample2 --> Upsample3["Upsample Block 3"]
    
    subgraph "Upsample Block 1"
        Up1["Transposed Conv"] --> LeakyReLU1["LeakyReLU"]
        LeakyReLU1 --> ResBlocks1["ResBlocks"]
    end
    
    subgraph "Upsample Block 2"
        Up2["Transposed Conv"] --> LeakyReLU2["LeakyReLU"]
        LeakyReLU2 --> ResBlocks2["ResBlocks"]
    end
    
    subgraph "Upsample Block 3"
        Up3["Transposed Conv"] --> LeakyReLU3["LeakyReLU"]
        LeakyReLU3 --> ResBlocks3["ResBlocks"]
    end
    
    subgraph "ResBlocks Structure"
        Input["Block Input"] --> LR1["LeakyReLU"]
        LR1 --> Dil1["Dilated Conv 1"]
        Dil1 --> LR2["LeakyReLU"]
        LR2 --> Dil2["Dilated Conv 2"]
        Dil2 --> Add["Add (Residual)"]
        Input --> Add
    end
    
    Upsample3 --> FinalLR["LeakyReLU"]
    FinalLR --> ConvPost["Conv Post (7×1)"]
    ConvPost --> Tanh["Tanh Activation"]
    Tanh --> Waveform["Audio Waveform Output"]
```

Sources: [matcha/hifigan/models.py:148-207]()

### Key Components

#### Generator

The `Generator` class is the core of the HiFiGAN vocoder. It processes mel spectrograms through the following sequence:

1. **Initial Convolution**: A weight-normalized 1D convolutional layer that processes the input mel spectrogram.
   ```
   self.conv_pre = weight_norm(Conv1d(80, h.upsample_initial_channel, 7, 1, padding=3))
   ```

2. **Upsampling Layers**: A series of transposed convolutions that progressively increase the temporal resolution.
   ```
   self.ups = nn.ModuleList()
   for i, (u, k) in enumerate(zip(h.upsample_rates, h.upsample_kernel_sizes)):
       self.ups.append(
           weight_norm(
               ConvTranspose1d(
                   h.upsample_initial_channel // (2**i),
                   h.upsample_initial_channel // (2 ** (i + 1)),
                   k, u, padding=(k - u) // 2,
               )
           )
       )
   ```

3. **Residual Blocks**: Multiple residual blocks with dilated convolutions that enhance the model's capacity.
   ```
   self.resblocks = nn.ModuleList()
   for i in range(len(self.ups)):
       ch = h.upsample_initial_channel // (2 ** (i + 1))
       for _, (k, d) in enumerate(zip(h.resblock_kernel_sizes, h.resblock_dilation_sizes)):
           self.resblocks.append(resblock(h, ch, k, d))
   ```

4. **Final Convolution**: A weight-normalized 1D convolutional layer that produces the final waveform.
   ```
   self.conv_post = weight_norm(Conv1d(ch, 1, 7, 1, padding=3))
   ```

Sources: [matcha/hifigan/models.py:148-207]()

#### Residual Blocks

The HiFiGAN model uses two types of residual blocks:

1. **ResBlock1**: Contains three pairs of dilated convolutions, each followed by a standard convolution.
   ```
   self.convs1 = nn.ModuleList([
       weight_norm(Conv1d(channels, channels, kernel_size, 1, dilation=dilation[0], padding=get_padding(kernel_size, dilation[0]))),
       weight_norm(Conv1d(channels, channels, kernel_size, 1, dilation=dilation[1], padding=get_padding(kernel_size, dilation[1]))),
       weight_norm(Conv1d(channels, channels, kernel_size, 1, dilation=dilation[2], padding=get_padding(kernel_size, dilation[2]))),
   ])
   ```

2. **ResBlock2**: A simpler version with only two dilated convolutions.
   ```
   self.convs = nn.ModuleList([
       weight_norm(Conv1d(channels, channels, kernel_size, 1, dilation=dilation[0], padding=get_padding(kernel_size, dilation[0]))),
       weight_norm(Conv1d(channels, channels, kernel_size, 1, dilation=dilation[1], padding=get_padding(kernel_size, dilation[1]))),
   ])
   ```

Sources: [matcha/hifigan/models.py:14-145]()

### Forward Pass

The forward pass of the Generator performs the following operations:

1. Process the input mel spectrogram through the initial convolution.
2. For each upsampling layer:
   - Apply a LeakyReLU activation
   - Upsample the features
   - Process through the corresponding residual blocks
3. Apply a final LeakyReLU followed by the post-processing convolution
4. Apply a tanh activation to produce the final waveform

```python
def forward(self, x):
    x = self.conv_pre(x)
    for i in range(self.num_upsamples):
        x = F.leaky_relu(x, LRELU_SLOPE)
        x = self.ups[i](x)
        xs = None
        for j in range(self.num_kernels):
            if xs is None:
                xs = self.resblocks[i * self.num_kernels + j](x)
            else:
                xs += self.resblocks[i * self.num_kernels + j](x)
        x = xs / self.num_kernels
    x = F.leaky_relu(x)
    x = self.conv_post(x)
    x = torch.tanh(x)
    return x
```

Sources: [matcha/hifigan/models.py:181-197]()

## Mel Spectrogram Processing

Before a mel spectrogram can be processed by the vocoder, it needs to be correctly formatted. The Matcha-TTS codebase includes utilities for working with mel spectrograms:

```mermaid
flowchart LR
    Audio["Audio Waveform"] --> Padding["Padding"]
    Padding --> STFT["Short-Time Fourier Transform"]
    STFT --> MagnitudeSpec["Magnitude Spectrogram"]
    MagnitudeSpec --> MelFilter["Mel Filterbank"]
    MelFilter --> LogScale["Log Scale (Normalization)"]
    LogScale --> MelSpec["Mel Spectrogram"]
    
    MelSpec --> HiFiGAN["HiFiGAN Vocoder"]
    HiFiGAN --> OutputAudio["Output Audio Waveform"]
```

Sources: [matcha/utils/audio.py:45-82]()

The `mel_spectrogram` function handles the conversion of audio to mel spectrograms. Key parameters include:

| Parameter | Description |
|-----------|-------------|
| `n_fft` | FFT window size |
| `num_mels` | Number of mel bands |
| `sampling_rate` | Audio sampling rate |
| `hop_size` | Hop length between frames |
| `win_size` | Window size for STFT |
| `fmin` | Minimum frequency for mel bands |
| `fmax` | Maximum frequency for mel bands |

Sources: [matcha/utils/audio.py:45-82]()

## Integration with Matcha-TTS

The vocoder is integrated into the Matcha-TTS pipeline as the final component. After the CFM Decoder generates a mel spectrogram, the vocoder converts it to an audio waveform:

```mermaid
classDiagram
    class MatchaTTS {
        +TextEncoder encoder
        +CFM decoder
        +synthesise()
        +forward()
    }
    
    class HiFiGAN {
        +Generator generator
        +forward()
    }
    
    class Generator {
        +Conv1d conv_pre
        +ModuleList ups
        +ModuleList resblocks
        +Conv1d conv_post
        +forward()
        +remove_weight_norm()
    }
    
    MatchaTTS ..> HiFiGAN : uses
    HiFiGAN *-- Generator
    
    note for HiFiGAN "Converts mel spectrograms to audio waveforms"
```

Sources: [matcha/hifigan/models.py:148-207]()

### Usage Flow

1. The CFM Decoder outputs a mel spectrogram
2. The mel spectrogram is passed to the HiFiGAN vocoder
3. The vocoder's Generator processes the mel spectrogram
4. The vocoder outputs the final audio waveform

## Training vs. Inference

During training, the HiFiGAN model uses discriminators to improve the quality of the generated audio:

- `MultiPeriodDiscriminator`: Analyzes the audio at different periodic patterns
- `MultiScaleDiscriminator`: Analyzes the audio at different scales

During inference, only the Generator is used, making the process more efficient.

Sources: [matcha/hifigan/models.py:209-368]()

## Summary

The HiFiGAN vocoder is a critical component of Matcha-TTS that transforms the mel spectrograms produced by the CFM Decoder into high-quality audio waveforms. Its architecture, based on transposed convolutions and residual blocks, allows it to efficiently generate natural-sounding speech. The vocoder operates independently from the rest of the system, making it a modular component that could potentially be replaced with other vocoders if needed.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/app.py](matcha/app.py)
- [matcha/cli.py](matcha/cli.py)

</details>



This document provides detailed information about the user interfaces available in Matcha-TTS. These interfaces allow users to interact with the Matcha-TTS system for speech synthesis without needing to understand the internal details of the core components. For information about the underlying architecture, see [System Architecture](#2).

## Overview of Available Interfaces

Matcha-TTS offers multiple ways to interact with the system:

1. **Command Line Interface (CLI)** - For direct text-to-speech synthesis from the terminal
2. **Gradio Web Interface** - For interactive speech synthesis through a browser-based UI
3. **ONNX Export and Inference** - For optimized deployment and inference
4. **Jupyter Notebook** - For experimental and development usage

The following diagram shows how these interfaces relate to the core Matcha-TTS system:

```mermaid
flowchart TD
    User["User"]
    
    subgraph "User Interfaces"
        CLI["Command Line Interface\nmatcha-tts"]
        GradioApp["Gradio Web Interface\nmatcha-tts-app"]
        OnnxInfer["ONNX Inference\nmatcha.onnx.infer"]
        Notebook["Jupyter Notebook"]
    end
    
    subgraph "Core System"
        MModel["MatchaTTS Model"]
        TextProc["Text Processing"]
        Vocoder["HiFiGAN Vocoder"]
    end
    
    User --> CLI
    User --> GradioApp
    User --> OnnxInfer
    User --> Notebook
    
    CLI --> MModel
    GradioApp --> MModel
    OnnxInfer --> OnnxModel["ONNX Model"]
    Notebook --> MModel
    
    MModel --> TextProc
    MModel --> Vocoder
    OnnxModel --> TextProc
    OnnxModel --> Vocoder
```

Sources: [matcha/cli.py](), [matcha/app.py](), [README.md:62-75]()

## Command Line Interface

The Command Line Interface (CLI) provides a straightforward way to use Matcha-TTS from the terminal. It supports various options for controlling the synthesis process and handles both single utterances and batch processing.

### CLI Architecture

```mermaid
flowchart TD
    Start["CLI Entry\ncli()"] --> ParseArgs["Parse Arguments\nArgumentParser"]
    ParseArgs --> ValidArgs["Validate Arguments\nvalidate_args()"]
    ValidArgs --> LoadModels["Load Models\nload_matcha()\nload_vocoder()"]
    LoadModels --> ProcessText["Process Text\nprocess_text()"]
    
    ProcessText --> IsBatched{"Is Batched?"}
    IsBatched -- Yes --> BatchedSyn["Batched Synthesis\nbatched_synthesis()"]
    IsBatched -- No --> UnbatchedSyn["Unbatched Synthesis\nunbatched_synthesis()"]
    
    BatchedSyn --> SaveOutput["Save Output\nsave_to_folder()"]
    UnbatchedSyn --> SaveOutput
    
    subgraph "Data Flow"
        TextInput["Text Input"] --> Phonemes["Phoneme Conversion"]
        Phonemes --> MatchaTTS["MatchaTTS.synthesise()"]
        MatchaTTS --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["to_waveform()\nHiFiGAN Vocoder"]
        Vocoder --> AudioOutput["Audio Output (.wav)"]
    end
```

Sources: [matcha/cli.py:207-419]()

### Available CLI Commands and Options

The CLI provides the following main options:

| Option | Description | Default |
|--------|-------------|---------|
| `--model` | Model to use (`matcha_ljspeech` or `matcha_vctk`) | `matcha_ljspeech` |
| `--checkpoint_path` | Path to custom model checkpoint | None |
| `--vocoder` | Vocoder to use | Model-specific default |
| `--text` | Text to synthesize | None |
| `--file` | Text file to synthesize | None |
| `--spk` | Speaker ID (for multi-speaker models) | None |
| `--temperature` | Sampling temperature | 0.667 |
| `--speaking_rate` | Speaking rate (higher values = slower speech) | Model-specific default |
| `--steps` | Number of ODE steps | 10 |
| `--cpu` | Use CPU instead of GPU | False |
| `--denoiser_strength` | Strength of vocoder bias denoiser | 0.00025 |
| `--output_folder` | Output folder for generated files | Current directory |
| `--batched` | Enable batched inference | False |
| `--batch_size` | Batch size for batched inference | 32 |

Sources: [matcha/cli.py:209-266](), [README.md:77-115]()

### CLI Usage Examples

Basic text synthesis:
```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking."
```

Synthesis from a file:
```bash
matcha-tts --file input.txt
```

Batched synthesis from a file:
```bash
matcha-tts --file input.txt --batched
```

Adjusting synthesis parameters:
```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --speaking_rate 0.85 --temperature 0.5 --steps 20
```

Using a specific speaker ID (for multi-speaker models):
```bash
matcha-tts --model matcha_vctk --text "Hello, this is Matcha-TTS speaking." --spk 16
```

Using a custom model:
```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking." --checkpoint_path path/to/model.ckpt
```

Sources: [README.md:77-115](), [matcha/cli.py:207-419]()

## Gradio Web Interface

The Gradio web interface provides an interactive, browser-based UI for Matcha-TTS. It allows users to experiment with different settings and hear the results immediately.

### Gradio Interface Architecture

```mermaid
flowchart TD
    Start["App Entry\nmain()"] --> CreateBlocks["Create Gradio Blocks"]
    CreateBlocks --> LoadModels["Load Default Models\nload_matcha()\nload_vocoder()"]
    
    subgraph "UI Components"
        ModelSelect["Model Selector\nRadio Buttons"]
        TextInput["Text Input\nTextbox"]
        SpeakerSlider["Speaker ID\nSlider"]
        ParamControls["Parameter Controls\nODE Steps, Length Scale, Temperature"]
        SynthButton["Synthesize Button"]
        OutputAudio["Audio Output"]
        OutputMel["Mel Spectrogram\nImage"]
        PhonetisedText["Phonetised Text\nTextbox"]
        ExampleSection["Pre-cached Examples"]
    end
    
    subgraph "Event Handlers"
        ModelChange["Model Change\nload_model_ui()"]
        SynthClick["Synthesize Click\nprocess_text_gradio() → synthesise_mel()"]
        ExampleClick["Example Click\n*_example_cacher()"]
    end
    
    ModelSelect --> ModelChange
    SynthButton --> SynthClick
    ExampleSection --> ExampleClick
    
    ModelChange --> LoadModel["Load Selected Model"]
    SynthClick --> ProcessText["Process Text"]
    ProcessText --> Synthesis["Synthesize Speech"]
    ExampleClick --> LoadExample["Load Example"]
    
    Synthesis --> OutputAudio
    Synthesis --> OutputMel
    ProcessText --> PhonetisedText
```

Sources: [matcha/app.py:149-357]()

### Gradio Interface Features

The Gradio web interface offers:

1. **Model Selection**: Choose between single-speaker (LJSpeech) and multi-speaker (VCTK) models
2. **Text Input**: Enter any text to be synthesized
3. **Speaker Selection**: For multi-speaker models, select from 108 different speakers (IDs 0-107)
4. **Synthesis Parameters**:
   - Number of ODE steps (1-100, default: 10)
   - Length scale/Speaking rate (0.5-1.5, default: model-dependent)
   - Sampling temperature (0.0-2.0, default: 0.667)
5. **Visual Feedback**:
   - Phonetised text display
   - Mel spectrogram visualization
   - Audio playback
6. **Pre-cached Examples**: Quick access to example utterances with various settings

Sources: [matcha/app.py:166-332]()

### Launching the Gradio Interface

To launch the Gradio web interface:

```bash
matcha-tts-app
```

This will automatically download the required models if they're not already available and start the Gradio server. The interface will be accessible through a web browser.

Sources: [README.md:70-72](), [matcha/app.py:352-353]()

## ONNX Export and Inference

Matcha-TTS supports exporting trained models to ONNX format for optimized deployment and inference.

### ONNX Export and Inference Flow

```mermaid
flowchart TD
    Start["Trained Matcha-TTS Model"] --> ExportCommand["ONNX Export Command\nmatcha.onnx.export"]
    ExportCommand --> OnnxGraph["ONNX Model Graph"]
    
    OnnxGraph --> InferCommand["ONNX Inference Command\nmatcha.onnx.infer"]
    
    subgraph "Export Options"
        Timesteps["N Timesteps\nHyperparameter"]
        VocoderEmbed["Optional Vocoder Embedding"]
    end
    
    subgraph "Inference Options"
        TextInput["Text Input"]
        TempControl["Temperature"]
        SpeakingRate["Speaking Rate"]
        SpeakerID["Speaker ID"]
        GPUUsage["GPU Usage (--gpu)"]
        ExtVocoder["External Vocoder"]
    end
    
    Timesteps --> ExportCommand
    VocoderEmbed --> ExportCommand
    
    TextInput --> InferCommand
    TempControl --> InferCommand
    SpeakingRate --> InferCommand
    SpeakerID --> InferCommand
    GPUUsage --> InferCommand
    ExtVocoder --> InferCommand
    
    InferCommand --> Output["Output\n.wav Files or Mel Spectrograms"]
```

Sources: [README.md:191-254]()

### ONNX Export Process

To export a Matcha-TTS model to ONNX format:

1. Install ONNX:
   ```bash
   pip install onnx
   ```

2. Run the export command:
   ```bash
   python3 -m matcha.onnx.export matcha.ckpt model.onnx --n-timesteps 5
   ```

3. Optional: Include a vocoder in the exported graph for end-to-end synthesis:
   ```bash
   python3 -m matcha.onnx.export matcha.ckpt model.onnx --n-timesteps 5 --vocoder-name hifigan --vocoder-checkpoint path/to/vocoder.ckpt
   ```

Sources: [README.md:197-215]()

### ONNX Inference Process

To run inference using an exported ONNX model:

1. Install ONNX Runtime:
   ```bash
   pip install onnxruntime
   pip install onnxruntime-gpu  # for GPU inference
   ```

2. Run the inference command:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs
   ```

3. Control synthesis parameters:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs --temperature 0.4 --speaking_rate 0.9 --spk 0
   ```

4. Use GPU acceleration:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs --gpu
   ```

5. Use an external vocoder:
   ```bash
   python3 -m matcha.onnx.infer model.onnx --text "Hello, this is Matcha-TTS speaking." --output-dir ./outputs --vocoder hifigan.small.onnx
   ```

Sources: [README.md:217-253]()

## Jupyter Notebook Interface

Matcha-TTS also provides a Jupyter notebook (`synthesis.ipynb`) for interactive experimentation and development. The notebook interface offers a more flexible environment for testing and debugging the system.

While the specific details of the notebook are not provided in the given files, it's mentioned as an alternative way to interact with the system in the project's README.

Sources: [README.md:74-75]()

## Interface Implementation Details

### CLI Implementation

The CLI is implemented in `matcha/cli.py` and follows these key steps:

1. Parse and validate command line arguments
2. Set up the device (CPU/GPU)
3. Download or locate required models
4. Load the Matcha-TTS model and vocoder
5. Process the input text (convert to phonemes)
6. Synthesize speech (either in batched or unbatched mode)
7. Save the output files (mel spectrogram and audio)

The main processing happens in the functions:
- `cli()`: Entry point for the CLI
- `process_text()`: Converts text to phonemes
- `unbatched_synthesis()`: Processes one utterance at a time
- `batched_synthesis()`: Processes multiple utterances in batch mode
- `to_waveform()`: Converts mel spectrograms to audio using the vocoder

Sources: [matcha/cli.py:207-419]()

### Gradio Implementation

The Gradio web interface is implemented in `matcha/app.py` and uses the Gradio library to create an interactive UI. Key components include:

1. Model and vocoder loading functions that reuse functionality from the CLI
2. Event handlers for UI interactions:
   - `load_model_ui()`: Handles model selection changes
   - `process_text_gradio()`: Processes text input
   - `synthesise_mel()`: Generates mel spectrograms and audio
   - `*_example_cacher()`: Handles pre-cached examples

The interface is built using Gradio Blocks to create a structured layout with multiple sections.

Sources: [matcha/app.py:149-357]()

## Relationship to Core Components

All user interfaces interact with the same core components of Matcha-TTS:

1. **Text Processing**: Converts raw text to phoneme sequences using English cleaners
2. **MatchaTTS Model**: Processes phonemes to generate mel spectrograms
3. **HiFiGAN Vocoder**: Converts mel spectrograms to audio waveforms

The interfaces provide different ways to access these core components, but the underlying processing flow remains consistent across all interfaces.

```mermaid
flowchart LR
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        Gradio["Gradio Web Interface"]
        ONNX["ONNX Inference"]
        Notebook["Jupyter Notebook"]
    end
    
    subgraph "Text Processing"
        RawText["Raw Text"]
        Cleaners["text_to_sequence()\nenglish_cleaners2"]
        Phonemes["Phoneme Sequence"]
    end
    
    subgraph "MatchaTTS Model"
        TextEnc["Text Encoder"]
        DurPred["Duration Predictor"]
        CFM["Conditional Flow Matching"]
    end
    
    subgraph "Vocoder"
        HiFiGAN["HiFiGAN Generator"]
        Denoiser["Denoiser"]
    end
    
    CLI --> RawText
    Gradio --> RawText
    ONNX --> RawText
    Notebook --> RawText
    
    RawText --> Cleaners
    Cleaners --> Phonemes
    Phonemes --> TextEnc
    
    TextEnc --> DurPred
    TextEnc --> CFM
    DurPred --> CFM
    
    CFM --> MelSpec["Mel Spectrogram"]
    MelSpec --> HiFiGAN
    HiFiGAN --> Denoiser
    Denoiser --> Audio["Audio Waveform"]
```

Sources: [matcha/cli.py:37-132](), [matcha/app.py:100-122]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/cli.py](matcha/cli.py)

</details>



This document provides a comprehensive guide to the Matcha-TTS Command Line Interface (CLI), a powerful tool for synthesizing speech from text using the Matcha-TTS system. The CLI offers a flexible way to interact with Matcha-TTS without requiring any programming knowledge, making it accessible for both casual users and developers.

For information about other user interfaces such as the Gradio Web Interface, see [Gradio Web Interface](#3.2).

## Overview

The Matcha-TTS CLI provides command-line access to the core speech synthesis capabilities of Matcha-TTS. It allows users to:

- Synthesize speech from text or text files
- Select between different pre-trained models
- Use custom trained models
- Control synthesis parameters
- Perform batch synthesis for multiple utterances
- Save output as audio files and spectrograms

## CLI Architecture

The CLI is implemented as a Python module that connects user input with the Matcha-TTS synthesis engine.

```mermaid
flowchart TD
    User["User"] -->|"Command with arguments"| CLI["Command Line Interface\n(matcha-tts)"]
    CLI -->|"Parse & Validate"| ArgProcessor["Argument Processor"]
    ArgProcessor -->|"Process arguments"| ModelLoader["Model Loader"]
    
    ModelLoader -->|"Load models"| ModelManager["Model Manager"]
    ModelManager -->|"Download if needed"| PretrainedModels["Pretrained Models"]
    ModelManager -->|"Load from path"| CustomModel["Custom Model"]
    
    CLI -->|"Process input"| TextProcessor["Text Processor"]
    TextProcessor -->|"Convert to phonemes"| PhonemeSequence["Phoneme Sequence"]
    
    ModelManager -->|"Provide models"| SynthEngine["Synthesis Engine"]
    PhonemeSequence -->|"Feed sequence"| SynthEngine
    
    SynthEngine -->|"Generate"| MelSpec["Mel Spectrogram"]
    MelSpec -->|"Convert"| Vocoder["Vocoder"]
    Vocoder -->|"Generate"| Audio["Audio Output"]
    
    Audio -->|"Save to"| OutputFiles["Output Files"]
    MelSpec -->|"Save to"| OutputFiles
```

Sources: [matcha/cli.py:208-419]()

## Installation and Basic Usage

The CLI is automatically installed when you install the Matcha-TTS package:

```bash
pip install matcha-tts
```

Basic usage:

```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking."
```

This command will:
1. Download the default model if not already available
2. Process the input text
3. Generate a mel spectrogram
4. Convert it to audio using a vocoder
5. Save the output to the current directory

Sources: [README.md:41-67]()

## CLI Arguments

The CLI accepts various arguments to customize the synthesis process:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` | string | `matcha_ljspeech` | Model to use (choices: `matcha_ljspeech`, `matcha_vctk`) |
| `--checkpoint_path` | string | None | Path to a custom model checkpoint |
| `--vocoder` | string | None | Vocoder to use (default depends on model) |
| `--text` | string | None | Text to synthesize |
| `--file` | string | None | Text file to synthesize |
| `--spk` | integer | None | Speaker ID (for multi-speaker models) |
| `--temperature` | float | 0.667 | Sampling temperature |
| `--speaking_rate` | float | Model-dependent | Speaking rate (higher = slower) |
| `--steps` | integer | 10 | Number of ODE steps |
| `--cpu` | flag | False | Force CPU inference |
| `--denoiser_strength` | float | 0.00025 | Strength of vocoder bias denoiser |
| `--output_folder` | string | Current directory | Output folder path |
| `--batched` | flag | False | Enable batch synthesis |
| `--batch_size` | integer | 32 | Batch size for batched synthesis |

Sources: [matcha/cli.py:209-266]()

## Command Line Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli() function"
    participant ArgProcessor as "Argument Processor"
    participant Models as "Model Management"
    participant Synthesis as "Synthesis Process"
    participant Output as "Output Generation"
    
    User->>CLI: "matcha-tts --text 'Hello'"
    CLI->>ArgProcessor: Parse arguments
    ArgProcessor->>ArgProcessor: validate_args()
    ArgProcessor-->>CLI: Validated arguments
    
    CLI->>Models: assert_required_models_available()
    Models-->>CLI: Model paths
    
    CLI->>Models: load_matcha() 
    CLI->>Models: load_vocoder()
    Models-->>CLI: Loaded models
    
    CLI->>Synthesis: process_text()
    Synthesis-->>CLI: Processed text
    
    alt Batched Synthesis
        CLI->>Synthesis: batched_synthesis()
    else Unbatched Synthesis
        CLI->>Synthesis: unbatched_synthesis()
    end
    
    Synthesis->>Synthesis: model.synthesise()
    Synthesis->>Synthesis: to_waveform()
    
    Synthesis->>Output: save_to_folder()
    Output-->>User: Audio files and spectrograms
    
    Synthesis-->>CLI: RTF performance metrics
    CLI-->>User: Display RTF statistics
```

Sources: [matcha/cli.py:208-419](), [matcha/cli.py:316-357](), [matcha/cli.py:359-395]()

## Pre-trained Models

The CLI provides access to pre-trained models that are automatically downloaded when needed:

| Model | Type | Default Vocoder | Description |
|-------|------|-----------------|-------------|
| `matcha_ljspeech` | Single-speaker | `hifigan_T2_v1` | Trained on LJSpeech dataset |
| `matcha_vctk` | Multi-speaker | `hifigan_univ_v1` | Trained on VCTK dataset with 108 speakers (IDs 0-107) |

Sources: [matcha/cli.py:20-34]()

## Usage Examples

### Basic Synthesis

```bash
matcha-tts --text "Hello, this is Matcha-TTS speaking."
```

### Synthesis from File

```bash
matcha-tts --file input.txt
```

### Batch Synthesis from File

```bash
matcha-tts --file input_lines.txt --batched
```

### Using Custom Model

```bash
matcha-tts --text "Hello" --checkpoint_path path/to/model.ckpt
```

### Multi-speaker Synthesis

```bash
matcha-tts --text "Hello" --model matcha_vctk --spk 42
```

### Controlling Synthesis Parameters

```bash
matcha-tts --text "Hello" --temperature 0.5 --speaking_rate 1.2 --steps 15
```

Sources: [README.md:77-116]()

## Text Processing

The CLI processes input text through the following steps:

```mermaid
flowchart LR
    Input["Input Text"] -->|"process_text()"| Clean["Text Cleaning"]
    Clean -->|"text_to_sequence()"| Phoneme["Phoneme Conversion"]
    Phoneme -->|"intersperse()"| PhonemePad["Padded Phoneme Sequence"]
    PhonemePad -->|"Tensor conversion"| Tensor["PyTorch Tensor"]
    Tensor --> Synthesis["Synthesis Engine"]
```

The `process_text` function:
1. Takes input text
2. Converts it to a phoneme sequence using cleaners
3. Intersperses the sequence with padding tokens
4. Converts to a PyTorch tensor
5. Creates tensor lengths for batch processing
6. Prints the phonetized version for reference

Sources: [matcha/cli.py:48-59]()

## Synthesis Process

The synthesis process consists of two main phases:

1. **Mel Spectrogram Generation**:
   - Processed text is passed to the Matcha-TTS model
   - Model performs text encoding, duration prediction and alignment
   - Conditional flow matching generates the mel spectrogram
   - Real-time factor (RTF) is calculated

2. **Audio Generation**:
   - Mel spectrogram is passed to the vocoder
   - Vocoder (HiFiGAN) converts it to audio waveform
   - Optional denoising is applied
   - Combined RTF is calculated

Sources: [matcha/cli.py:359-395](), [matcha/cli.py:117-122]()

## Output Files

For each synthesized utterance, the CLI generates:

1. **Audio File**: WAV format (22050Hz sample rate, 24-bit PCM)
2. **Spectrogram Image**: PNG visualization of the mel spectrogram
3. **Spectrogram Data**: NumPy (.npy) file containing the spectrogram data

Output filenames follow the pattern:
- Single-speaker: `utterance_NNN.wav`
- Multi-speaker: `utterance_NNN_speaker_MMM.wav`

Where NNN is the utterance index and MMM is the speaker ID.

Sources: [matcha/cli.py:125-131]()

## Performance Metrics

The CLI reports synthesis speed using Real-Time Factor (RTF):

- **Matcha-TTS RTF**: Time taken to generate mel spectrogram relative to audio duration
- **Matcha-TTS + VOCODER RTF**: Total time including vocoder processing

Lower RTF values indicate faster processing. An RTF < 1.0 means synthesis is faster than real-time.

Sources: [matcha/cli.py:383-385](), [matcha/cli.py:392-394]()

## Batch Processing

For processing multiple utterances efficiently, the CLI supports batch processing:

```mermaid
flowchart TD
    Input["Text File"] -->|"get_texts()"| TextList["List of Text Strings"]
    TextList -->|"process_text()"| DatasetPrep["BatchedSynthesisDataset"]
    DatasetPrep -->|"DataLoader"| Batches["Batches of Text"]
    
    Batches -->|"For each batch"| BatchProc["Batch Processing"]
    BatchProc -->|"model.synthesise()"| MelSpecs["Batch of Mel Spectrograms"]
    MelSpecs -->|"to_waveform()"| AudioBatch["Batch of Audio Waveforms"]
    
    AudioBatch -->|"For each utterance"| SaveProc["Save Processing"]
    SaveProc -->|"save_to_folder()"| OutputFiles["Output Files"]
```

Batch processing:
1. Processes all texts upfront
2. Creates a PyTorch Dataset and DataLoader
3. Processes texts in batches (default: 32 samples)
4. Saves individual outputs with appropriate filenames

Sources: [matcha/cli.py:292-301](), [matcha/cli.py:316-357]()

## Error Handling and Validation

The CLI includes robust validation to catch common errors:

- Ensures either text or file input is provided
- Validates sampling temperature is non-negative
- Checks ODE steps count is positive
- For multi-speaker models, validates speaker ID is in range
- For custom models, provides appropriate warnings about vocoder selection
- Ensures speaking rate is positive
- Validates batch size when batched processing is enabled

Sources: [matcha/cli.py:134-160](), [matcha/cli.py:163-204]()

## Integration with Matcha-TTS Components

The CLI integrates with several core components of Matcha-TTS:

1. **Text Processing**: Uses the text-to-sequence functions from the text module
2. **Matcha-TTS Model**: Loads and uses the MatchaTTS model for synthesis
3. **HiFiGAN Vocoder**: Converts mel spectrograms to audio waveforms
4. **Denoiser**: Optional post-processing for audio quality improvement

The CLI serves as a high-level integration layer, orchestrating these components to provide a complete synthesis pipeline.

Sources: [matcha/cli.py:17-18](), [matcha/cli.py:110-114](), [matcha/cli.py:84-90]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/app.py](matcha/app.py)

</details>



This document describes the Gradio-based web interface for Matcha-TTS, which provides an interactive way to generate speech from text using the Matcha-TTS system. For information about using Matcha-TTS from the command line, see [Command Line Interface](#3.1).

## Overview

The Matcha-TTS Gradio web interface provides an accessible way to interact with the Matcha-TTS system through a browser. It offers controls for text input, speaker selection, and synthesis parameters, along with audio playback and visualization capabilities.

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        UI["Web UI Components"]
        ModelSelector["Model Selector"]
        TextInput["Text Input Box"]
        Params["Parameter Sliders"]
        SynthButton["Synthesize Button"]
        Outputs["Output Displays"]
    end

    subgraph "Backend Processing"
        TextProc["process_text_gradio()"]
        SynthMel["synthesise_mel()"]
        ModelLoader["load_model()"]
    end

    subgraph "Core Matcha-TTS"
        TTS["Matcha-TTS Model"]
        Vocoder["HiFiGAN Vocoder"]
    end

    UI --> ModelSelector
    UI --> TextInput
    UI --> Params
    UI --> SynthButton
    UI --> Outputs

    ModelSelector --> ModelLoader
    ModelLoader --> TTS
    ModelLoader --> Vocoder

    TextInput --> TextProc
    TextProc --> TTS

    Params --> SynthMel
    SynthMel --> TTS
    TTS --> SynthMel
    Vocoder --> SynthMel
    SynthMel --> Outputs
```

Sources: [matcha/app.py:167-353]()

## Architecture

The Gradio web interface is built around several key components that interact with the core Matcha-TTS system:

```mermaid
classDiagram
    class "GradioBlocks" {
        +Interface Components
        +Event Handlers
        +State Management
    }
    
    class "ModelManager" {
        +load_model()
        +load_model_ui()
        +CURRENTLY_LOADED_MODEL
    }
    
    class "TextProcessor" {
        +process_text_gradio()
    }
    
    class "Synthesizer" {
        +synthesise_mel()
        +multispeaker_example_cacher()
        +ljspeech_example_cacher()
    }
    
    class "MatchaTTS" {
        +synthesise()
    }
    
    class "HiFiGAN" {
        +forward()
    }
    
    GradioBlocks --> ModelManager: "Requests model loading"
    GradioBlocks --> TextProcessor: "Sends text for processing"
    GradioBlocks --> Synthesizer: "Requests synthesis"
    ModelManager --> MatchaTTS: "Loads model"
    ModelManager --> HiFiGAN: "Loads vocoder"
    TextProcessor --> MatchaTTS: "Prepares text for model"
    Synthesizer --> MatchaTTS: "Generates mel spectrogram"
    Synthesizer --> HiFiGAN: "Converts to audio"
```

Sources: [matcha/app.py:62-146]()

The interface uses Gradio's reactive programming model, where UI components are connected to backend functions through event handlers. The app maintains state for the currently loaded model and processed text, allowing for efficient switching between models and synthesis requests.

## Interface Components

The Gradio interface is organized into several sections:

1. **Description and Introduction**
   - Provides information about Matcha-TTS and links to resources
   - Shows the Matcha-TTS logo and demo video

2. **Model Selection**
   - Radio buttons to choose between single-speaker (LJSpeech) and multi-speaker (VCTK) models

3. **Text Input Section**
   - Text box for entering the text to synthesize
   - Speaker ID slider (visible only for multi-speaker models)

4. **Parameter Controls**
   - Number of ODE steps slider (controls synthesis quality and speed)
   - Length scale slider (controls speaking rate)
   - Temperature slider (controls variability in output)
   - Synthesize button

5. **Output Displays**
   - Phonetized text display
   - Mel spectrogram visualization
   - Audio player for the synthesized speech

6. **Example Presets**
   - Pre-defined examples for both single-speaker and multi-speaker models

Sources: [matcha/app.py:167-286](), [matcha/app.py:287-331]()

## Model Loading and Switching

The interface supports dynamic loading and switching between different Matcha-TTS models:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant ModelManager as "Model Manager"
    participant ModelStorage as "Model Storage"
    participant MatchaTTS as "Matcha-TTS Model"
    participant Vocoder as "HiFiGAN Vocoder"
    
    User->>UI: Select model type
    UI->>ModelManager: Call load_model_ui()
    
    alt Different from current model
        ModelManager->>ModelStorage: Check local model files
        alt Model not downloaded
            ModelManager->>ModelStorage: Download model files
        end
        ModelManager->>MatchaTTS: Load TTS model
        ModelManager->>Vocoder: Load vocoder model
        ModelManager->>ModelManager: Update CURRENTLY_LOADED_MODEL
    end
    
    ModelManager->>UI: Update UI components
    UI->>User: Show updated interface
```

Sources: [matcha/app.py:66-98](), [matcha/app.py:333-337]()

The system includes:

1. **Model Detection and Download**
   - Checks if required models are already downloaded
   - Automatically downloads missing models from predefined URLs

2. **Model Loading Functions**
   - `load_model()`: Core function to load a Matcha-TTS model and vocoder
   - `load_model_ui()`: Wrapper that handles UI updates when switching models

3. **Model Switching Logic**
   - Maintains `CURRENTLY_LOADED_MODEL` state to avoid unnecessary reloading
   - Updates UI components based on selected model (e.g., showing/hiding speaker controls)

The models are stored in a user data directory defined by `get_user_data_dir()` function, making them persistent between sessions.

## Text Processing and Synthesis

The text-to-speech synthesis process involves several steps:

```mermaid
flowchart LR
    subgraph "Text Processing"
        TextInput["Text Input"] --> ProcessText["process_text_gradio()"]
        ProcessText --> PhonesOutput["Phonetized Text"]
        ProcessText --> EncodedText["Encoded Text"]
        ProcessText --> TextLengths["Text Lengths"]
    end
    
    subgraph "Synthesis"
        EncodedText --> SynthMel["synthesise_mel()"]
        TextLengths --> SynthMel
        Params["Synthesis Parameters"] --> SynthMel
        SynthMel --> ModelSynth["model.synthesise()"]
        ModelSynth --> MelSpec["Mel Spectrogram"]
        MelSpec --> ToWaveform["to_waveform()"]
        ToWaveform --> Audio["Audio Waveform"]
    end
    
    subgraph "Output"
        PhonesOutput --> UIPhones["Display Phonetized Text"]
        MelSpec --> UIMel["Display Mel Spectrogram"]
        Audio --> UIAudio["Play Audio"]
    end
```

Sources: [matcha/app.py:101-122]()

1. **Text Processing**
   - The `process_text_gradio()` function converts text input to phoneme sequences
   - Returns phonetized text for display, encoded text tensors, and text lengths

2. **Mel Spectrogram Synthesis**
   - The `synthesise_mel()` function takes processed text and synthesis parameters
   - Calls the Matcha-TTS model's `synthesise()` method with appropriate parameters
   - Generates a mel spectrogram representing the audio characteristics

3. **Audio Generation**
   - Converts the mel spectrogram to an audio waveform using the HiFiGAN vocoder
   - Saves the audio to a temporary file for playback in the interface

4. **Parameter Controls**:
   - **n_timesteps**: Controls the number of steps in the ODE solver (higher = better quality but slower)
   - **temperature**: Controls the randomness in synthesis (higher = more varied outputs)
   - **length_scale**: Controls speaking rate (higher = slower speech)
   - **spk**: Speaker ID for multi-speaker models (0-107 for VCTK model)

## Example Caching

The interface includes pre-defined examples for both single-speaker and multi-speaker models:

```mermaid
flowchart TD
    subgraph "Example System"
        Examples["Example Definitions"] --> Cacher["Example Caching Functions"]
        Cacher --> CachedOutputs["Cached Outputs"]
    end
    
    subgraph "Caching Functions"
        MS["multispeaker_example_cacher()"]
        LJ["ljspeech_example_cacher()"]
    end
    
    Examples --> MS
    Examples --> LJ
    MS --> LoadMS["Load VCTK model if needed"]
    LJ --> LoadLJ["Load LJSpeech model if needed"]
    LoadMS --> Process["Process and synthesize"]
    LoadLJ --> Process
    Process --> CachedOutputs
```

Sources: [matcha/app.py:125-146](), [matcha/app.py:235-331]()

The example system includes:

1. **Example Definitions**
   - Pre-defined text and parameter combinations for demonstration
   - Separate sets for single-speaker and multi-speaker models

2. **Caching Functions**
   - `multispeaker_example_cacher()`: Handles VCTK model examples
   - `ljspeech_example_cacher()`: Handles LJSpeech model examples

3. **Model Switching Logic**
   - Examples can trigger model switching if needed
   - Ensures the correct model is loaded before synthesis

4. **Output Caching**
   - Gradio caches example outputs to avoid re-computing them

## Event Handling and UI Flow

The Gradio interface uses event handling to connect UI components with backend functions:

```mermaid
flowchart TD
    ModelRadio["Model Type Radio"] -->|"change()"| DisableButton["Disable Synthesize Button"]
    DisableButton -->|".then()"| LoadModel["load_model_ui()"]
    LoadModel --> UpdateUI["Update UI Components"]
    
    SynthButton["Synthesize Button"] -->|"click()"| ProcessText["process_text_gradio()"]
    ProcessText -->|".then()"| SynthesizeMel["synthesise_mel()"]
    SynthesizeMel --> UpdateOutputs["Update Output Displays"]
```

Sources: [matcha/app.py:333-351]()

Key event handling components:

1. **Model Selection**
   - The model radio button's `change()` event triggers `load_model_ui()`
   - This function loads the selected model and updates UI components

2. **Synthesis Process**
   - The synthesize button's `click()` event first triggers `process_text_gradio()`
   - After text processing completes, it calls `synthesise_mel()` to generate audio
   - Results are displayed in the output components

3. **Chained Events**
   - Gradio's `.then()` method allows chaining multiple functions
   - Ensures operations occur in the correct sequence

## Running the Gradio Interface

To launch the Matcha-TTS Gradio interface:

1. Install Matcha-TTS:
   ```
   pip install matcha-tts
   ```

2. Run the Gradio app:
   ```
   matcha-tts-app
   ```

3. The interface will open in your default web browser, or you can access it at the URL shown in the terminal.

On first run, the system will automatically download required model files (approximately 300MB total).

Sources: [README.md:62-73]()

## Technical Implementation Details

The Gradio interface is implemented in [matcha/app.py]() and provides several technical features:

1. **Inference Mode Optimization**
   - Uses PyTorch's `@torch.inference_mode()` decorator for efficient inference
   - Disables gradient computation for faster synthesis

2. **Temporary File Management**
   - Uses Python's `tempfile` module to create temporary WAV files for playback
   - Files are properly managed to prevent memory leaks

3. **Asynchronous Processing**
   - The interface uses Gradio's queue system (`demo.queue()`) to handle multiple requests
   - Prevents UI freezing during synthesis

4. **Cross-Device Compatibility**
   - Automatically detects and uses GPU if available
   - Falls back to CPU if no GPU is present

5. **Shared Interface Option**
   - The `launch(share=True)` option enables sharing the interface publicly
   - Useful for demonstrations and collaborative testing

Sources: [matcha/app.py:101-102](), [matcha/app.py:119-121](), [matcha/app.py:353]()

---

# Page: ONNX Export and Inference

# ONNX Export and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [matcha/onnx/__init__.py](matcha/onnx/__init__.py)
- [matcha/onnx/export.py](matcha/onnx/export.py)
- [matcha/onnx/infer.py](matcha/onnx/infer.py)
- [matcha/utils/model.py](matcha/utils/model.py)

</details>



This page documents how to export Matcha-TTS models to ONNX format and perform inference using these exported models. ONNX (Open Neural Network Exchange) is an open standard for machine learning interoperability that provides optimization benefits and simplified deployment across different platforms and environments.

## 1. Overview

ONNX support in Matcha-TTS enables:
- Exporting trained models to a platform-independent format
- Optimized inference with reduced dependencies
- Optional embedding of vocoders for end-to-end synthesis
- Cross-platform deployment with consistent performance

```mermaid
flowchart LR
    Model["Matcha-TTS PyTorch Model"] --> Export["Export to ONNX"]
    Vocoder["HiFiGAN Vocoder\n(Optional)"] --> Export
    Export --> ONNXModel["ONNX Model"]
    ONNXModel --> Inference["ONNX Inference"]
    ExternalVocoder["External Vocoder\n(Optional)"] --> Inference
    Inference --> Output["Audio Output"]
```

Sources: [README.md:191-252](), [matcha/onnx/export.py](), [matcha/onnx/infer.py]()

## 2. ONNX Export Process

The export process converts a trained Matcha-TTS checkpoint to an ONNX format model.

### 2.1 Export Command

```bash
python -m matcha.onnx.export matcha.ckpt model.onnx --n-timesteps 5
```

### 2.2 Export Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `checkpoint_path` | Path to the model checkpoint | (Required) |
| `output` | Path to output `.onnx` file | (Required) |
| `--n-timesteps` | Steps for reverse diffusion | 5 |
| `--vocoder-name` | Name of vocoder to embed | None |
| `--vocoder-checkpoint-path` | Path to vocoder checkpoint | None |
| `--opset` | ONNX opset version | 15 |

### 2.3 Export Architecture

```mermaid
graph TD
    LoadModel["load_matcha()\nLoads Matcha Model"] --> CheckSpeaker["Check multi-speaker\n(matcha.n_spks > 1)"]
    CheckSpeaker --> CreateForward["Create ONNX-compatible\nforward function"]
    
    LoadVocoder["load_vocoder()\n(Optional)"] --> CreateWrapper
    CreateForward --> CreateWrapper["get_exportable_module()\nCreates wrapper module"]
    
    CreateWrapper --> GetInputs["get_inputs()\nCreates dummy inputs"]
    GetInputs --> ConfigureDynamicAxes["Configure dynamic axes\nfor batch processing"]
    
    ConfigureDynamicAxes --> ExportONNX["model.to_onnx()\nExports model to ONNX"]
```

Sources: [matcha/onnx/export.py:20-178]()

## 3. ONNX Inference

After exporting the model to ONNX format, you can perform inference using the ONNX runtime.

### 3.1 Inference Command

```bash
python -m matcha.onnx.infer model.onnx --text "Hello world" --output-dir ./outputs
```

### 3.2 Inference Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | ONNX model path | (Required) |
| `--vocoder` | External vocoder model path | None |
| `--text` | Text to synthesize | None |
| `--file` | Text file to synthesize | None |
| `--spk` | Speaker ID for multi-speaker models | 0 |
| `--temperature` | Sampling temperature | 0.667 |
| `--speaking-rate` | Speaking rate (higher = slower) | 1.0 |
| `--gpu` | Use GPU for inference | False |
| `--output-dir` | Output directory | Current directory |

### 3.3 Inference Data Flow

```mermaid
flowchart LR
    Input["Input Text"] --> ProcessText["process_text()\nConverts text to phonemes"]
    ProcessText --> Phonemes["Phonemes Tensor (x)"]
    
    Phonemes --> PadSequence["pad_sequence()\nBatch preparation"]
    PadSequence --> ModelInputs["Model Inputs\n{x, x_lengths, scales, spks?}"]
    
    Temperature["temperature"] --> Scales["scales tensor"]
    SpeakingRate["speaking_rate"] --> Scales
    Scales --> ModelInputs
    
    SpeakerID["Speaker ID\n(for multi-speaker)"] --> ModelInputs
    
    ModelInputs --> ONNXSession["ort.InferenceSession.run()\nRuns inference"]
    
    subgraph "Output Processing"
        ONNXSession --> MelOutput["Mel-Spectrogram"]
        MelOutput --> WriteImages["plot_spectrogram_to_numpy()\nVisualizes mel"]
        MelOutput --> SaveMel["Save numpy arrays"]
        
        MelOutput --> ExternalVocoder["External Vocoder\n(if provided)"]
        ONNXSession --> DirectAudio["Direct Audio\n(if vocoder embedded)"]
        
        ExternalVocoder --> Audio["Audio Waveform"]
        DirectAudio --> Audio
        Audio --> SaveWav["soundfile.write()\nSaves audio"]
    end
```

Sources: [matcha/onnx/infer.py:14-164]()

## 4. Embedding a Vocoder

For end-to-end text-to-audio synthesis, you can embed a vocoder in the ONNX graph during export:

```bash
python -m matcha.onnx.export matcha.ckpt model.onnx \
    --vocoder-name hifigan \
    --vocoder-checkpoint-path hifigan.ckpt
```

When a vocoder is embedded, the ONNX model will directly output audio waveforms instead of mel-spectrograms during inference.

### 4.1 MatchaWithVocoder Architecture

```mermaid
classDiagram
    class MatchaWithVocoder {
        +matcha
        +vocoder
        +forward(x, x_lengths, scales, spks)
    }
    
    class Matcha {
        +forward(x, x_lengths, scales, spks)
    }
    
    class Vocoder {
        +forward(mel)
    }
    
    MatchaWithVocoder --> Matcha : contains
    MatchaWithVocoder --> Vocoder : contains
```

The `MatchaWithVocoder` class combines Matcha-TTS and the vocoder into a single module for export to ONNX.

Sources: [matcha/onnx/export.py:22-33]()

## 5. Using External Vocoder for Inference

If you exported only the Matcha-TTS model without an embedded vocoder, you can still use an external vocoder during inference:

```bash
python -m matcha.onnx.infer model.onnx \
    --text "Hello world" \
    --vocoder hifigan.onnx \
    --output-dir ./outputs
```

This approach allows for more flexibility, as you can swap different vocoders without re-exporting the Matcha-TTS model.

Sources: [matcha/onnx/infer.py:159-161]()

## 6. GPU Acceleration

To use GPU acceleration for ONNX inference, first install the `onnxruntime-gpu` package:

```bash
pip install onnxruntime-gpu
```

Then use the `--gpu` flag during inference:

```bash
python -m matcha.onnx.infer model.onnx --text "Hello world" --gpu
```

This selection of execution provider is handled in the code:

```mermaid
flowchart TD
    Start["Start Inference"] --> CheckGPU{"--gpu flag\nprovided?"}
    CheckGPU -- Yes --> GPUProvider["providers = ['GPUExecutionProvider']"]
    CheckGPU -- No --> CPUProvider["providers = ['CPUExecutionProvider']"]
    GPUProvider --> CreateSession["Create ort.InferenceSession\nwith selected provider"]
    CPUProvider --> CreateSession
```

Sources: [matcha/onnx/infer.py:121-125]()

## 7. Performance Metrics

During inference, performance metrics are reported, including:
- Inference time in seconds
- Generated audio duration in seconds
- Real-Time Factor (RTF), calculated as inference time ÷ audio duration

A lower RTF value indicates better performance (RTF < 1 means faster than real-time synthesis).

For models with an embedded vocoder, the RTF calculation includes both Matcha-TTS and vocoder processing time. When using an external vocoder, separate RTF values are provided for Matcha-TTS mel generation and vocoder audio synthesis.

Sources: [matcha/onnx/infer.py:53-63](), [matcha/onnx/infer.py:78-82]()

## 8. Limitations and Requirements

- For ONNX export, torch>=2.1.0 is required since the `scaled_product_attention` operator used in the transformer components is not exportable in older versions.
- The `n_timesteps` parameter is treated as a hyperparameter set during export, not as a model input that can be adjusted during inference.
- For multi-speaker models, speaker ID must be provided during inference (defaults to 0 if not specified).

Sources: [README.md:215-216]()

## 9. Common Use Cases

1. **Deployment-optimized single-speaker TTS**:
   ```bash
   # Export
   python -m matcha.onnx.export matcha.ckpt matcha_with_vocoder.onnx --vocoder-name hifigan --vocoder-checkpoint-path hifigan.ckpt
   # Inference
   python -m matcha.onnx.infer matcha_with_vocoder.onnx --text "Hello world" --output-dir ./outputs
   ```

2. **Multi-speaker TTS with flexibility to swap vocoders**:
   ```bash
   # Export just Matcha
   python -m matcha.onnx.export multi_speaker_matcha.ckpt matcha_only.onnx
   # Inference with external vocoder
   python -m matcha.onnx.infer matcha_only.onnx --text "Hello world" --vocoder hifigan.onnx --spk 2 --output-dir ./outputs
   ```

3. **Batch processing from a text file**:
   ```bash
   python -m matcha.onnx.infer model.onnx --file sentences.txt --output-dir ./batch_outputs
   ```

Sources: [README.md:193-252](), [matcha/onnx/infer.py:130-135]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/model/matcha.yaml](configs/model/matcha.yaml)
- [matcha/models/baselightningmodule.py](matcha/models/baselightningmodule.py)

</details>



This document provides a comprehensive guide on how to train your own Matcha-TTS models. Matcha-TTS uses PyTorch Lightning for training, along with Hydra for configuration management. This page will walk you through the entire training process, from data preparation to advanced training scenarios. For information about data preparation specifically, see [Data Preparation](#4.1).

## Training Overview

Training a Matcha-TTS model involves several key components working together: the dataset module, model architecture, training configuration, and the PyTorch Lightning trainer. The system follows a standardized workflow that makes it easy to experiment with different configurations and datasets.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        direction TB
        DataPrep["Data Preparation"]
        DataStats["Compute Data Statistics"]
        TrainConfig["Configure Training"]
        Train["Run Training"]
        Checkpoint["Save Checkpoints"]
        Eval["Evaluate Model"]
        
        DataPrep --> DataStats
        DataStats --> TrainConfig
        TrainConfig --> Train
        Train --> Checkpoint
        Checkpoint --> Eval
        Eval --> Train
    end
```

Sources: [README.md:117-190]()

## Prerequisites

Before training a Matcha-TTS model, ensure you have:

1. Installed Matcha-TTS from source
   ```bash
   git clone https://github.com/shivammehta25/Matcha-TTS.git
   cd Matcha-TTS
   pip install -e .
   ```

2. A compatible dataset (e.g., LJSpeech or VCTK)
3. Sufficient computational resources (GPU recommended)

## Training Configuration System

Matcha-TTS uses Hydra for configuration management, organizing settings in a hierarchical structure. This makes it easy to modify specific aspects of training without changing code.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        direction TB
        Root["experiment configs"]
        Model["model configs"]
        DataConfig["data configs"]
        OptConfig["optimizer configs"]
        EncoderConfig["encoder configs"]
        DecoderConfig["decoder configs"]
        CFMConfig["cfm configs"]
        SchedulerConfig["scheduler configs"]
        TrainerConfig["trainer configs"]
        
        Root --> Model
        Root --> DataConfig
        Root --> TrainerConfig
        Model --> EncoderConfig
        Model --> DecoderConfig
        Model --> CFMConfig
        Model --> OptConfig
        OptConfig --> SchedulerConfig
    end
```

Key configuration files include:
- `configs/experiment/` - Top-level experiment configurations
- `configs/model/` - Model architecture configurations
- `configs/data/` - Dataset configurations
- `configs/trainer/` - PyTorch Lightning trainer configurations

Sources: [configs/model/matcha.yaml:1-17]()

## Basic Training Workflow

### 1. Data Preparation

First, prepare your dataset and create file lists:

```bash
# Example for LJSpeech
# Download and extract LJSpeech to data/LJSpeech-1.1
# Prepare filelists in data/filelists/
```

Update your dataset configuration in `configs/data/ljspeech.yaml` to point to your file lists:

```yaml
train_filelist_path: data/filelists/ljs_audio_text_train_filelist.txt
valid_filelist_path: data/filelists/ljs_audio_text_val_filelist.txt
```

### 2. Compute Data Statistics

Compute normalization statistics for your dataset:

```bash
matcha-data-stats -i ljspeech.yaml
# Output: {'mel_mean': -5.53662231756592, 'mel_std': 2.1161014277038574}
```

Update these values in your dataset configuration file.

Sources: [README.md:143-157]()

### 3. Run Training

To start training, run one of the following commands:

```bash
# Using Make
make train-ljspeech

# Using Python directly
python matcha/train.py experiment=ljspeech
```

The training process is managed by PyTorch Lightning, which handles:
- Training and validation loops
- Checkpoint saving
- Logging metrics
- Visualization

Sources: [README.md:163-171](), [matcha/models/baselightningmodule.py:19-211]()

## Training Process Architecture

During training, data flows through the Matcha-TTS model as follows:

```mermaid
flowchart TD
    subgraph "Training Data Flow"
        direction LR
        Dataset["TextMelDataModule"] --> Batch["Batch Data"]
        Batch --> |"x, x_lengths"| Encoder["Text Encoder"]
        Batch --> |"y, y_lengths"| GroundTruth["Ground Truth Mels"]
        Batch --> |"spks"| SpeakerEmb["Speaker Embedding"]
        
        Encoder --> EncoderOut["Encoded Features"]
        Encoder --> DurPred["Duration Predictions"]
        
        EncoderOut --> |"Path Alignment"| CFM["Conditional Flow Matching"]
        GroundTruth --> CFM
        SpeakerEmb --> CFM
        
        DurPred --> |"dur_loss"| Losses["Loss Functions"]
        CFM --> |"diff_loss"| Losses
        CFM --> |"prior_loss"| Losses
        
        Losses --> TotalLoss["Total Loss"]
        TotalLoss --> Optimization["Optimizer Step"]
    end
```

The training process computes three main losses:
- Duration loss (`dur_loss`): Loss for duration prediction
- Diffusion loss (`diff_loss`): Main CFM loss for mel-spectrogram generation
- Prior loss (`prior_loss`): Ensures proper distribution of generated spectrograms

Sources: [matcha/models/baselightningmodule.py:56-74]()

## Advanced Training Scenarios

### Multi-GPU Training

To train with multiple GPUs:

```bash
python matcha/train.py experiment=ljspeech trainer.devices=[0,1]
```

This distributes training across specified GPUs, accelerating the process.

### Memory-Optimized Training

For machines with limited GPU memory:

```bash
python matcha/train.py experiment=ljspeech_min_memory
```

This configuration adjusts batch sizes and other parameters to reduce memory usage.

Sources: [README.md:173-183]()

### Training with Extracted Alignments

Matcha-TTS allows training with pre-extracted phoneme alignments:

1. Extract alignments from a trained model:
   ```bash
   python matcha/utils/get_durations_from_trained_model.py -i ljspeech.yaml -c matcha_ljspeech.ckpt
   # Or using the CLI command
   matcha-tts-get-durations -i ljspeech.yaml -c matcha_ljspeech.ckpt
   ```

2. Enable duration loading in your configuration:
   ```yaml
   # configs/data/ljspeech.yaml
   load_durations: True
   ```

3. Train using this configuration:
   ```bash
   python matcha/train.py experiment=ljspeech_from_durations
   ```

Sources: [README.md:270-289]()

## Monitoring and Visualization

During training, the following metrics are tracked:

| Metric Group | Metrics |
|--------------|---------|
| Loss         | Train loss, Validation loss |
| Sub-losses   | Duration loss, Prior loss, Diffusion loss |
| Gradient     | Gradient norms for different components |
| Visuals      | Generated spectrograms, Alignments |

PyTorch Lightning's logger (typically TensorBoard) captures these metrics, allowing you to monitor training progress.

```mermaid
flowchart TD
    subgraph "Training Monitoring"
        direction TB
        Train["Training Loop"] --> Logger["TensorBoard Logger"]
        Logger --> |"Log Metrics"| Metrics["Loss Metrics"]
        Logger --> |"Log Images"| Visuals["Spectrograms & Alignments"]
        
        Metrics --> |"Monitor"| User["User/Developer"]
        Visuals --> |"Inspect"| User
        User --> |"Adjust Parameters"| Train
    end
```

Sources: [matcha/models/baselightningmodule.py:79-210]()

## Model Components and Training

The training process involves several key model components:

```mermaid
classDiagram
    class MatchaTTS {
        +TextEncoder encoder
        +CFM decoder
        +Embedding spk_emb
        +forward()
        +synthesise()
    }
    
    class BaseLightningClass {
        +training_step()
        +validation_step()
        +configure_optimizers()
        +get_losses()
    }
    
    class TextEncoder {
        +Encoder text_encoder
        +DurationPredictor duration_predictor
        +forward()
    }
    
    class CFM {
        +Decoder estimator
        +forward()
        +compute_loss()
    }
    
    class TextMelDataModule {
        +setup()
        +train_dataloader()
        +val_dataloader()
    }
    
    BaseLightningClass <|-- MatchaTTS
    MatchaTTS "1" *-- "1" TextEncoder
    MatchaTTS "1" *-- "1" CFM
    BaseLightningClass ..> TextMelDataModule : uses
```

Each component plays a specific role during training:
- `BaseLightningClass`: Handles training/validation loops and optimization
- `MatchaTTS`: The main model that integrates encoder and decoder 
- `TextEncoder`: Encodes text and predicts durations
- `CFM`: Performs conditional flow matching to generate mel spectrograms
- `TextMelDataModule`: Loads and processes data for training

Sources: [matcha/models/baselightningmodule.py:19-211](), [configs/model/matcha.yaml:8-16]()

## After Training

Once training is complete, you can:

1. Synthesize speech using your custom-trained model:
   ```bash
   matcha-tts --text "Your text here" --checkpoint_path path/to/your/checkpoint.ckpt
   ```

2. Export your model to ONNX for faster inference:
   ```bash
   python -m matcha.onnx.export your_checkpoint.ckpt model.onnx --n-timesteps 5
   ```

For more information on ONNX export and inference, see [ONNX Export and Inference](#3.3).

Sources: [README.md:187-190](), [README.md:191-253]()

## Conclusion

Training a Matcha-TTS model involves preparing your data, computing statistics, configuring your experiment, and running the training process. The modular design using PyTorch Lightning and Hydra makes it easy to customize training for different datasets and requirements.

For more specific information about data preparation, see [Data Preparation](#4.1), and for configuration details, see [Configuration](#4.2).

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/data/hi-fi_en-US_female.yaml](configs/data/hi-fi_en-US_female.yaml)
- [configs/data/ljspeech.yaml](configs/data/ljspeech.yaml)
- [matcha/data/text_mel_datamodule.py](matcha/data/text_mel_datamodule.py)
- [matcha/utils/generate_data_statistics.py](matcha/utils/generate_data_statistics.py)
- [matcha/utils/get_durations_from_trained_model.py](matcha/utils/get_durations_from_trained_model.py)

</details>



This page explains how to prepare data for training and using Matcha-TTS. Data preparation involves organizing your audio and transcription data, computing dataset statistics for normalization, and extracting phoneme durations. These steps are essential for both training new models and fine-tuning existing ones.

For information about the actual training process, see [Training](#4).

## Dataset Structure

Matcha-TTS requires a specific organization of audio files and transcriptions. The dataset should be structured as follows:

```mermaid
graph TD
    DataRoot["Dataset Root Directory"] --> TrainFile["train.txt"]
    DataRoot --> ValFile["val.txt"]
    DataRoot --> AudioDir["Audio files (.wav)"]
    DataRoot --"optional"--> DurDir["durations/ directory"]
    DurDir --> NpyFiles["Duration files (.npy)"]
    DurDir --> JsonFiles["Phoneme durations (.json)"]
```

The train.txt and val.txt files contain entries with the following format:

**For single-speaker datasets:**
```
path/to/audio.wav|transcription text
```

**For multi-speaker datasets:**
```
path/to/audio.wav|speaker_id|transcription text
```

Sources: [configs/data/ljspeech.yaml](), [configs/data/hi-fi_en-US_female.yaml]()

## Data Preparation Workflow

The complete data preparation workflow involves several steps as illustrated below:

```mermaid
flowchart LR
    AudioText["Audio & Text Data"] --> OrgData["1. Organize Data"]
    OrgData --> CreateFiles["2. Create train.txt/val.txt"]
    CreateFiles --> ComputeStats["3. Compute Data Statistics"]
    ComputeStats --> ConfigUpdate["4. Update Data Config"]
    ConfigUpdate --> TrainModel["5. Train Initial Model"]
    TrainModel --> ExtractDur["6. Extract Phoneme Durations (Optional)"]
    ExtractDur --> TrainWithDur["7. Train with Pre-computed Durations"]
    
    style ComputeStats stroke:#333,stroke-width:2px
    style ExtractDur stroke:#333,stroke-width:2px
```

Steps 3 (Compute Data Statistics) and 6 (Extract Phoneme Durations) require special utilities provided by Matcha-TTS, which we'll cover in detail.

Sources: [matcha/data/text_mel_datamodule.py:17-22](), [matcha/data/text_mel_datamodule.py:126-228]()

## Computing Data Statistics

Data statistics (mean and standard deviation of mel spectrograms) are necessary for proper normalization during training and inference. Matcha-TTS provides a utility script to compute these statistics.

### How It Works

The utility analyzes all mel spectrograms in your dataset to compute the global mean and standard deviation values.

```mermaid
flowchart LR
    subgraph "generate_data_statistics.py"
        LoadData["Load DataModule"] --> ComputeTrain["Get Train DataLoader"]
        ComputeTrain --> Iterate["Iterate Through Batches"]
        Iterate --> Accumulate["Accumulate Statistics"]
        Accumulate --> CalcMeanStd["Calculate Mean & Std"]
        CalcMeanStd --> SaveJSON["Save to JSON"]
    end
    
    DataConfig["Data Config YAML"] --> LoadData
    SaveJSON --> UpdateConfig["Update Config with Statistics"]
```

### Usage

To generate statistics for your dataset, run:

```
python matcha/utils/generate_data_statistics.py -i your_dataset.yaml
```

Where `your_dataset.yaml` is your data configuration file in the `configs/data/` directory.

The script will:
1. Load the dataset configuration
2. Create a `TextMelDataModule` instance
3. Iterate through the training data
4. Compute mean and standard deviation of mel spectrograms
5. Save the results to a JSON file with the same name as your config

Example output format:
```json
{
  "mel_mean": -5.536622,
  "mel_std": 2.116101
}
```

These values should be added to your data configuration file under the `data_statistics` section.

Sources: [matcha/utils/generate_data_statistics.py:25-47](), [matcha/utils/generate_data_statistics.py:50-110]()

## Extracting Phoneme Durations

Pre-computed phoneme durations can improve training efficiency, especially for smaller datasets. Matcha-TTS provides a utility to extract these durations from a trained model.

### How It Works

The utility uses a trained Matcha-TTS model to predict phoneme durations for each sample in the dataset.

```mermaid
flowchart TD
    subgraph "get_durations_from_trained_model.py"
        LoadModel["Load Trained Model"] --> LoadData["Load DataModule"]
        LoadData --> Iterate["Iterate Through Samples"]
        Iterate --> Forward["Forward Pass Through Model"]
        Forward --> ExtractAttn["Extract Attention Maps"]
        ExtractAttn --> ComputeDur["Compute Durations"]
        ComputeDur --> SaveDur["Save Durations to Files"]
    end
    
    CheckpointPath["Checkpoint Path"] --> LoadModel
    DataConfig["Data Config"] --> LoadData
    SaveDur --> DurationsDir["durations/ Directory"]
```

### Usage

To extract phoneme durations, first train a model without durations, then run:

```
python matcha/utils/get_durations_from_trained_model.py -i your_dataset.yaml -c path_to_checkpoint
```

Where:
- `your_dataset.yaml` is your data configuration file
- `path_to_checkpoint` is the path to your trained model checkpoint

The script will:
1. Load the trained model
2. Process all samples in the dataset
3. Extract the duration information from the attention matrices
4. Save durations as `.npy` files (for training) and `.json` files (for inspection) in a `durations/` directory

Once durations are extracted, you can enable duration loading in your data configuration by setting `load_durations: true`.

Sources: [matcha/utils/get_durations_from_trained_model.py:31-41](), [matcha/utils/get_durations_from_trained_model.py:43-80](), [matcha/utils/get_durations_from_trained_model.py:82-195]()

## Data Loading Pipeline

Understanding how Matcha-TTS loads and processes data is important for troubleshooting and customization.

### Components and Data Flow

```mermaid
classDiagram
    TextMelDataModule --> TextMelDataset: creates
    TextMelDataModule --> TextMelBatchCollate: uses
    TextMelDataset --> parse_filelist: calls
    class TextMelDataModule {
        -trainset
        -validset
        +setup()
        +train_dataloader()
        +val_dataloader()
    }
    class TextMelDataset {
        -filepaths_and_text
        -cleaners
        -data_parameters
        +get_text()
        +get_mel()
        +get_durations()
        +get_datapoint()
        +__getitem__()
    }
    class TextMelBatchCollate {
        -n_spks
        +__call__()
    }
```

The data loading process follows these steps:

```mermaid
flowchart TD
    Start["Start DataModule"] --> Setup["setup()"]
    Setup --> CreateDatasets["Create TextMelDataset instances"]
    CreateDatasets --> TrainLoader["Create train_dataloader()"]
    CreateDatasets --> ValLoader["Create val_dataloader()"]
    
    subgraph "Dataset __getitem__ flow"
        GetItem["__getitem__()"] --> GetDatapoint["get_datapoint()"]
        GetDatapoint --> GetText["get_text()"]
        GetDatapoint --> GetMel["get_mel()"]
        GetDatapoint --> GetDur["get_durations() (if enabled)"]
    end
    
    subgraph "DataLoader batch processing"
        DataLoader["DataLoader"] --> Collate["TextMelBatchCollate.__call__()"]
        Collate --> Batch["Final Batch Dictionary"]
    end
    
    TrainLoader --> DataLoader
    ValLoader --> DataLoader
```

### Key Data Transformations

1. **Text Processing**:
   - Raw text → Cleaned text → Phoneme sequence → Tensor with optional blank tokens

2. **Audio Processing**:
   - WAV file → Audio tensor → Mel spectrogram → Normalized mel spectrogram

3. **Duration Processing** (if enabled):
   - Load pre-computed durations from `.npy` files in the `durations/` directory

4. **Batch Collation**:
   - Pad sequences to match the longest sample in the batch
   - Create a batch dictionary with tensors for model training

Sources: [matcha/data/text_mel_datamodule.py:23-115](), [matcha/data/text_mel_datamodule.py:126-228](), [matcha/data/text_mel_datamodule.py:231-274]()

## Data Configuration

A typical data configuration file looks like this:

```yaml
_target_: matcha.data.text_mel_datamodule.TextMelDataModule
name: ljspeech
train_filelist_path: data/LJSpeech-1.1/train.txt
valid_filelist_path: data/LJSpeech-1.1/val.txt
batch_size: 32
num_workers: 20
pin_memory: True
cleaners: [english_cleaners2]
add_blank: True
n_spks: 1
n_fft: 1024
n_feats: 80
sample_rate: 22050
hop_length: 256
win_length: 1024
f_min: 0
f_max: 8000
data_statistics:  # Computed statistics go here
  mel_mean: -5.536622
  mel_std: 2.116101
seed: ${seed}
load_durations: false
```

The key configuration parameters are:

| Parameter | Description |
|-----------|-------------|
| `name` | Dataset name for identification |
| `train_filelist_path` | Path to the train.txt file |
| `valid_filelist_path` | Path to the val.txt file |
| `cleaners` | Text cleaning functions to apply |
| `n_spks` | Number of speakers (1 for single-speaker) |
| `sample_rate` | Audio sample rate (Hz) |
| `n_feats` | Number of mel spectrogram features |
| `data_statistics` | Mean and standard deviation for normalization |
| `load_durations` | Whether to load pre-computed durations |

Sources: [configs/data/ljspeech.yaml:1-22](), [configs/data/hi-fi_en-US_female.yaml:1-14]()

## Best Practices

1. **Data Quality**:
   - Ensure audio files have consistent quality and format
   - Verify transcriptions for accuracy
   - Remove samples with background noise or other artifacts

2. **Dataset Split**:
   - Use approximately 95-5% train-validation split
   - Ensure validation set represents the full range of phonetic content

3. **Compute Resources**:
   - Increase `batch_size` for faster statistics computation
   - Adjust `num_workers` based on available CPU cores

4. **Durations Extraction**:
   - Use a well-trained model for extracting durations
   - Consider extracting durations when training with limited data

Sources: [matcha/utils/generate_data_statistics.py:61-67](), [matcha/utils/get_durations_from_trained_model.py:92-99]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/debug/default.yaml](configs/debug/default.yaml)
- [configs/debug/profiler.yaml](configs/debug/profiler.yaml)
- [configs/model/matcha.yaml](configs/model/matcha.yaml)

</details>



This page documents the configuration system used for training Matcha-TTS models. The configuration system allows you to customize model architecture, training parameters, data processing, and debugging options without modifying the codebase.

For information on preparing your data for training, see [Data Preparation](#4.1).

## Configuration System Overview

Matcha-TTS uses a hierarchical configuration system based on YAML files, powered by Hydra. This allows for:

- **Composition**: Configurations can be composed from multiple files
- **Inheritance**: Configurations can inherit and override settings from defaults
- **Interpolation**: Values can reference other parts of the configuration using the `${...}` syntax

### Configuration File Structure

```mermaid
graph TD
    Root["configs/"] --> Model["model/"]
    Root --> Data["data/"]
    Root --> Experiment["experiment/"]
    Root --> Debug["debug/"]
    
    Model --> ModelMain["matcha.yaml"]
    Model --> Encoder["encoder/default.yaml"]
    Model --> Decoder["decoder/default.yaml"]
    Model --> CFM["cfm/default.yaml"]
    Model --> Optimizer["optimizer/adam.yaml"]
    
    Data --> DataStats["data_statistics files"]
    
    Debug --> DebugDefault["default.yaml"]
    Debug --> Profiler["profiler.yaml"]
```

The diagram shows the organization of configuration files in the `configs/` directory, with subdirectories for different components of the system.

Sources: [configs/model/matcha.yaml](), [configs/debug/default.yaml](), [configs/debug/profiler.yaml]()

## Model Configuration

The model configuration defines the architecture and parameters of the Matcha-TTS model. The main file is `configs/model/matcha.yaml`, which specifies:

```yaml
defaults:
  - _self_
  - encoder: default.yaml
  - decoder: default.yaml
  - cfm: default.yaml
  - optimizer: adam.yaml

_target_: matcha.models.matcha_tts.MatchaTTS
n_vocab: 178
n_spks: ${data.n_spks}
spk_emb_dim: 64
n_feats: 80
data_statistics: ${data.data_statistics}
out_size: null # Must be divisible by 4
prior_loss: true
use_precomputed_durations: ${data.load_durations}
```

Key parameters include:
- `_target_`: The Python class to instantiate (`matcha.models.matcha_tts.MatchaTTS`)
- `n_vocab`: Vocabulary size for text encoder (178)
- `n_spks`: Number of speakers, referenced from data configuration
- `spk_emb_dim`: Speaker embedding dimension (64)
- `n_feats`: Number of acoustic features (80, typically mel spectrogram bins)
- `prior_loss`: Whether to use prior loss (true)
- `use_precomputed_durations`: Whether to use precomputed durations, referenced from data configuration

Source: [configs/model/matcha.yaml]()

## Debug Configuration

Debug configurations provide settings for debugging and profiling the training process.

### Default Debug Configuration

The default debug configuration (`configs/debug/default.yaml`) includes:

```yaml
task_name: "debug"

extras:
  ignore_warnings: False
  enforce_tags: False

hydra:
  job_logging:
    root:
      level: DEBUG

trainer:
  max_epochs: 1
  accelerator: cpu
  devices: 1
  detect_anomaly: true

data:
  num_workers: 0
  pin_memory: False
```

This configuration:
- Sets a specific task name for debug logs
- Enables detailed logging (DEBUG level)
- Limits training to 1 epoch
- Uses CPU instead of GPU for better debugger compatibility
- Enables anomaly detection to catch NaN or infinite values
- Disables multiprocessing for data loading

Source: [configs/debug/default.yaml]()

### Profiler Configuration

The profiler configuration extends the default debug configuration:

```yaml
# @package _global_

defaults:
  - default

trainer:
  max_epochs: 1
  profiler: "advanced"  # Options: "simple", "advanced", "pytorch"
  accelerator: gpu

  limit_train_batches: 0.02
```

This configuration:
- Enables advanced profiling to analyze execution time
- Uses GPU acceleration for realistic performance measurements
- Limits training to 2% of batches for quicker profiling runs

Source: [configs/debug/profiler.yaml]()

## Configuration Inheritance and Composition

Matcha-TTS configurations follow a hierarchical structure with inheritance, allowing complex configurations to be built from simpler ones.

```mermaid
flowchart TD
    MainConfig["Main Training Config"] --> ModelConfig["Model Config (matcha.yaml)"]
    ModelConfig --> EncoderConfig["Encoder Config (default.yaml)"]
    ModelConfig --> DecoderConfig["Decoder Config (default.yaml)"]
    ModelConfig --> CFMConfig["CFM Config (default.yaml)"]
    ModelConfig --> OptimizerConfig["Optimizer Config (adam.yaml)"]
    
    MainConfig --> DataConfig["Data Config"]
    
    DebugConfig["Debug Config"] --> DefaultDebug["Default Debug (default.yaml)"]
    DefaultDebug --> ProfilerDebug["Profiler Debug (profiler.yaml)"]
```

This diagram shows how configurations inherit and depend on each other. For example, the model configuration includes encoder, decoder, CFM, and optimizer configurations, while the profiler configuration inherits from the default debug configuration.

Sources: [configs/model/matcha.yaml](), [configs/debug/profiler.yaml]()

## Key Configuration Options for Training

### Model Architecture Options

| Option | Description | Example Value |
|--------|-------------|--------------|
| `n_vocab` | Vocabulary size for text encoder | 178 |
| `n_spks` | Number of speakers for multi-speaker models | `${data.n_spks}` |
| `spk_emb_dim` | Speaker embedding dimension | 64 |
| `n_feats` | Number of acoustic features | 80 |
| `out_size` | Output size (must be divisible by 4) | null |
| `prior_loss` | Whether to use prior loss | true |
| `use_precomputed_durations` | Whether to use precomputed durations | `${data.load_durations}` |

Source: [configs/model/matcha.yaml]()

### Training and Debug Options

| Option | Description | Example Value |
|--------|-------------|--------------|
| `trainer.max_epochs` | Maximum number of training epochs | 1 (debug) |
| `trainer.accelerator` | Hardware acceleration type | cpu/gpu |
| `trainer.devices` | Number of devices to use | 1 |
| `trainer.detect_anomaly` | Whether to detect NaN/inf values | true |
| `trainer.profiler` | Profiling type | "advanced" |
| `trainer.limit_train_batches` | Fraction of training batches to use | 0.02 |
| `data.num_workers` | Number of data loader workers | 0 (debug) |
| `data.pin_memory` | Whether to pin memory for GPU transfer | False (debug) |

Sources: [configs/debug/default.yaml](), [configs/debug/profiler.yaml]()

## Configuration Process

The following diagram illustrates how configurations are used during the training process:

```mermaid
sequenceDiagram
    participant User
    participant ConfigFiles as "Configuration Files"
    participant TrainScript as "Training Script (matcha/train.py)"
    participant MatchaTTS as "MatchaTTS Model"
    
    User->>ConfigFiles: Create/modify configuration files
    User->>TrainScript: Run with specified configurations
    TrainScript->>ConfigFiles: Load configurations
    ConfigFiles-->>TrainScript: Configuration object
    TrainScript->>MatchaTTS: Initialize with configuration
    TrainScript->>MatchaTTS: Train with configuration parameters
```

This sequence shows how users create or modify configuration files, specify them when running the training script, and how the script loads these configurations to initialize and train the model.

Sources: [configs/model/matcha.yaml](), [configs/debug/default.yaml](), [configs/debug/profiler.yaml]()

## Common Configuration Scenarios

### Single-Speaker vs. Multi-Speaker

For single-speaker models:
```yaml
n_spks: 1
spk_emb_dim: 0  # No speaker embedding needed
```

For multi-speaker models:
```yaml
n_spks: ${data.n_spks}  # Number of speakers in dataset
spk_emb_dim: 64  # Dimension of speaker embedding
```

Source: [configs/model/matcha.yaml]()

### Using Precomputed Durations

If you have precomputed durations:
```yaml
use_precomputed_durations: true
```

If you want to predict durations during training:
```yaml
use_precomputed_durations: false
```

Source: [configs/model/matcha.yaml]()

### Debug and Profiling

For standard debugging:
```yaml
# Use debug/default.yaml
trainer:
  max_epochs: 1
  accelerator: cpu
  detect_anomaly: true
```

For profiling execution time:
```yaml
# Use debug/profiler.yaml
trainer:
  max_epochs: 1
  profiler: "advanced"
  accelerator: gpu
  limit_train_batches: 0.02
```

Sources: [configs/debug/default.yaml](), [configs/debug/profiler.yaml]()

## Conclusion

The configuration system in Matcha-TTS provides a flexible way to customize model architecture, training parameters, and debugging options. By modifying the YAML files in the `configs/` directory, you can adapt the system to your specific requirements without changing the code.

For information on data preparation, see [Data Preparation](#4.1), and for information on the training process, see [Training](#4).

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [Makefile](Makefile)
- [configs/experiment/ljspeech_from_durations.yaml](configs/experiment/ljspeech_from_durations.yaml)
- [matcha/utils/rich_utils.py](matcha/utils/rich_utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides information for developers who want to modify, extend, or contribute to the Matcha-TTS system. It covers the development environment setup, codebase organization, development workflow, and extension points for customization.

For information about using Matcha-TTS as an end user, see the [User Interfaces](#3) guide. For details on training models, see the [Training](#4) documentation.

## Setting Up the Development Environment

### Prerequisites

- Python 3.9 or higher
- Git
- A virtual environment (recommended)

### Installation for Development

To set up a development environment for Matcha-TTS:

```bash
# Clone the repository
git clone https://github.com/shivammehta25/Matcha-TTS.git
cd Matcha-TTS

# Install in development mode
pip install -e .

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

This will install all dependencies listed in the requirements file and set up the package in development mode, allowing your changes to be immediately reflected without reinstalling.

Sources: [requirements.txt](), [setup.py]()

## Codebase Organization

The Matcha-TTS repository is organized as follows:

```mermaid
graph TD
    Root["Repository Root"] --> Matcha["matcha/"]
    Root --> Configs["configs/"]
    Root --> Setup["setup.py"]
    Root --> Makefile["Makefile"]
    Root --> Requirements["requirements.txt"]
    
    Matcha --> Models["models/ (TTS models)"]
    Matcha --> Text["text/ (text processing)"]
    Matcha --> Data["data/ (data handling)"]
    Matcha --> Utils["utils/ (utilities)"]
    Matcha --> HiFiGAN["hifigan/ (vocoder)"]
    Matcha --> ONNX["onnx/ (export & inference)"]
    Matcha --> CLI["cli.py (command line interface)"]
    Matcha --> App["app.py (Gradio web UI)"]
    Matcha --> Train["train.py (training script)"]
    
    Models --> MatchaTTS["matcha_tts.py (MatchaTTS class)"]
    Models --> BaseLM["baselightningmodule.py"]
    Models --> Components["components/"]
    
    Components --> TextEncoder["text_encoder.py (TextEncoder)"]
    Components --> Decoder["decoder.py (Decoder)"]
    Components --> CFM["flow_matching.py (CFM)"]
    Components --> Transformer["transformer.py"]
    
    Text --> Cleaners["cleaners.py (text normalization)"]
    Text --> Symbols["symbols.py (phoneme definitions)"]
    
    Utils --> Audio["audio.py"]
    Utils --> ModelUtils["model.py"]
    Utils --> RichUtils["rich_utils.py (config display)"]
    Utils --> MonoAlign["monotonic_align/ (duration alignment)"]
    Utils --> DataStats["generate_data_statistics.py"]
    Utils --> GetDur["get_durations_from_trained_model.py"]
    
    Configs --> ModelConfig["model/ (architecture configs)"]
    Configs --> DataConfig["data/ (dataset configs)"]
    Configs --> ExperimentConfig["experiment/ (training configs)"]
```

Sources: [setup.py](), [Makefile]()

## Development Workflow

The standard development workflow for contributing to Matcha-TTS is:

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["Install Dependencies"]
    Install --> Setup["Set Up Pre-commit"]
    Setup --> Develop["Make Code Changes"]
    
    Develop --> Test["Run Tests (make test)"]
    Test --> Format["Run Code Formatting (make format)"]
    Format --> PR["Create Pull Request"]
    
    subgraph "Optional Development Steps"
        Develop --> Train["Train Model (make train-ljspeech)"]
        Train --> Evaluate["Evaluate Model"]
        Evaluate --> Export["Export to ONNX"]
        
        Develop --> App["Run App (make start_app)"]
    end
    
    Test --> |"Failed"| Develop
    Format --> |"Issues"| Develop
```

The Makefile provides several useful commands for development:

| Command | Description |
|---------|-------------|
| `make help` | Show available commands |
| `make clean` | Clean autogenerated files |
| `make clean-logs` | Clean logs |
| `make format` | Run pre-commit hooks for code formatting |
| `make test` | Run non-slow tests |
| `make test-full` | Run all tests |
| `make train-ljspeech` | Train model with LJSpeech configuration |
| `make train-ljspeech-min` | Train with minimum memory configuration |
| `make start_app` | Start the Gradio web app |

Sources: [Makefile:1-42]()

## Code Style and Quality

Matcha-TTS uses several tools to maintain code quality:

1. **Pre-commit hooks**: Ensure code meets quality standards before committing
2. **pylint**: Static code analysis with custom rules defined in `.pylintrc`
3. **Pytest**: For unit and integration testing

The `.pylintrc` file specifies the project's coding standards, including:
- Maximum line length of 120 characters
- Snake case for functions and variables
- PascalCase for classes

For contributors, it's important to run `make format` before submitting changes to ensure your code follows the project's style guidelines.

Sources: [.pylintrc](), [Makefile:22-24]()

## Configuration System

Matcha-TTS uses Hydra for configuration management. The configuration files are located in the `configs/` directory and are organized into:

1. `configs/model/`: Model architecture configurations
2. `configs/data/`: Dataset configurations 
3. `configs/experiment/`: Training experiment configurations

Configuration files can be overridden or composed to create custom configurations. For example, to train the model with LJSpeech dataset using pre-extracted durations:

```bash
python matcha/train.py experiment=ljspeech_from_durations
```

The `rich_utils.py` module provides utilities for displaying and manipulating configurations, including the `print_config_tree` function that prints the configuration as a tree structure.

Sources: [configs/experiment/ljspeech_from_durations.yaml](), [matcha/utils/rich_utils.py:17-76]()

## Key Components and Extension Points

The following diagram shows the main components of Matcha-TTS and the primary extension points for developers:

```mermaid
graph TD
    Text["Input Text"] --> TextProc["Text Processing (matcha.text)"]
    TextProc --> Encoder["Text Encoder (matcha.models.components.text_encoder.TextEncoder)"]
    Encoder --> DurPred["Duration Predictor (matcha.models.components.text_encoder.DurationPredictor)"]
    Encoder --> Align["Alignment Generation (matcha.utils.monotonic_align)"]
    Align --> CFMDec["Conditional Flow Matching (matcha.models.components.flow_matching.CFM)"]
    CFMDec --> DecUNet["Decoder U-Net (matcha.models.components.decoder.Decoder)"]
    DecUNet --> Vocoder["HiFiGAN Vocoder (matcha.hifigan.models.Generator)"]
    Vocoder --> Audio["Audio Output"]
    
    subgraph "Extension Points"
        direction LR
        EP1["Customize Text Processing"] --> TextProc
        EP2["Modify Encoder Architecture"] --> Encoder
        EP3["Change Duration Prediction"] --> DurPred
        EP4["Tune Flow Matching Process"] --> CFMDec
        EP5["Customize Decoder U-Net"] --> DecUNet
        EP6["Replace Vocoder"] --> Vocoder
    end
```

Sources: [matcha/models/matcha_tts.py](), [matcha/models/components/text_encoder.py](), [matcha/models/components/flow_matching.py](), [matcha/models/components/decoder.py](), [matcha/hifigan/models.py]()

### 1. Customizing Text Processing

The text processing module (`matcha/text/`) handles text normalization and phoneme conversion. Key files for customization:

- `matcha/text/cleaners.py`: Text normalization functions
- `matcha/text/symbols.py`: Phoneme definitions

To add support for a new language or customize text normalization, modify these files to add your custom rules or phoneme sets.

### 2. Modifying the Encoder

The text encoder (`matcha/models/components/text_encoder.py`) converts phoneme sequences into latent representations. To modify the encoder architecture:

1. Edit the `TextEncoder` class to change the encoder layers or structure
2. Update the `DurationPredictor` class to improve duration prediction

### 3. Customizing Flow Matching

The Conditional Flow Matching (CFM) module (`matcha/models/components/flow_matching.py`) is central to Matcha-TTS's non-autoregressive generation. To customize:

1. Modify the `CFM` class to adjust the flow matching algorithm
2. Update the `solve_euler` method to change the ODE solver approach

### 4. Decoder U-Net Architecture

The decoder (`matcha/models/components/decoder.py`) uses a U-Net architecture to produce mel spectrograms. To customize:

1. Modify the `Decoder` class to change the network architecture
2. Adjust the down/mid/up blocks to change the feature extraction

### 5. Replacing the Vocoder

The HiFiGAN vocoder (`matcha/hifigan/models.py`) converts mel spectrograms to audio. To use a different vocoder:

1. Implement a new vocoder class with the same interface
2. Update the inference code in `matcha/cli.py` to use your vocoder

## Adding New Command-Line Tools

Matcha-TTS provides several command-line tools defined as entry points in `setup.py`:

```python
entry_points={
    "console_scripts": [
        "matcha-data-stats=matcha.utils.generate_data_statistics:main",
        "matcha-tts=matcha.cli:cli",
        "matcha-tts-app=matcha.app:main",
        "matcha-tts-get-durations=matcha.utils.get_durations_from_trained_model:main",
    ]
}
```

To add a new command-line tool:

1. Create a new Python module with a `main()` function
2. Add an entry point in `setup.py`
3. Reinstall the package (`pip install -e .`)

Sources: [setup.py:43-50]()

## Packaging and Distribution

To create a distributable package:

```bash
# Clean previous builds
make clean

# Build package
python setup.py bdist_wheel --plat-name=manylinux1_x86_64
python setup.py sdist

# Upload to PyPI (if you have permission)
python -m twine upload dist/* --verbose --skip-existing
```

The package includes the Cython extension for monotonic alignment, which is compiled during installation.

Sources: [setup.py:8-13](), [Makefile:16-20]()

## ONNX Export and Inference

For optimized deployment, Matcha-TTS supports exporting models to ONNX format:

```mermaid
flowchart LR
    Train["Train Model (matcha/train.py)"] --> SaveCheckpoint["Save Checkpoint (.ckpt)"]
    SaveCheckpoint --> OnnxExport["Export to ONNX (matcha.onnx.export)"]
    OnnxExport --> OnnxModel["ONNX Model (.onnx)"]
    OnnxModel --> Inference["ONNX Inference (matcha.onnx.infer)"]
    Inference --> Audio["Generated Audio"]
```

The ONNX export process handles:
1. Converting the PyTorch model to ONNX format
2. Optimizing the model for inference
3. Saving the model with appropriate inputs and outputs

This allows for faster inference and deployment on platforms that support ONNX Runtime.

Sources: [matcha/onnx/export.py](), [matcha/onnx/infer.py]()

## Testing Your Changes

Before submitting changes, run the test suite to ensure everything works correctly:

```bash
# Run basic tests (faster)
make test

# Run full test suite
make test-full
```

When implementing new features, it's recommended to add corresponding tests.

Sources: [Makefile:29-33]()