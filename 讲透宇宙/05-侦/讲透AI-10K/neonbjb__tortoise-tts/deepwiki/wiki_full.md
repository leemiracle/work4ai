# Page: Tortoise TTS Overview

# Tortoise TTS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tortoise_tts.ipynb](tortoise_tts.ipynb)
- [tortoise_v2_examples.html](tortoise_v2_examples.html)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Tortoise TTS, a text-to-speech system designed to generate highly realistic speech with multi-voice capabilities. It covers the system's architecture, key components, features, and general operation principles. For detailed installation instructions, see [Installation and Setup](#2), for usage information see [Command-line Interfaces](#3) and [API Reference](#4).

## Introduction

Tortoise TTS is an advanced text-to-speech system built with two primary design goals:

1. Strong multi-voice capabilities that can clone voices from minimal reference audio
2. Highly realistic prosody and intonation that captures natural speech patterns

The system was developed by James Betker and is named "Tortoise" as a humorous reference to its initially slow processing speed, though it has since been optimized significantly. The system is implemented as a three-stage pipeline combining autoregressive modeling, diffusion-based refinement, and neural vocoding.

Sources: [README.md:3-8](), [README.md:28-34]()

## System Architecture

### Core Pipeline

Tortoise TTS follows a three-stage generation pipeline that transforms text into human-like speech:

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        Text["Input Text"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> TokenIDs["Token IDs"]
    end

    subgraph "Voice Conditioning Pipeline"
        VoiceSamples["Reference Voice\nSamples"] --> AudioProc["Audio Processing"]
        AudioProc --> CondEncoder["ConditioningEncoder"]
        CondEncoder --> CondLatents["Conditioning\nLatents"]
    end

    subgraph "Generation Pipeline"
        TokenIDs --> ARModel["UnifiedVoice\n(Autoregressive Model)"]
        CondLatents --> ARModel
        ARModel --> MelCodes["Mel Codes"]
        
        MelCodes --> DiffModel["DiffusionTts\n(Diffusion Decoder)"]
        CondLatents --> DiffModel
        DiffModel --> MelSpec["Mel Spectrogram"]
        
        MelSpec --> Vocoder["HiFiGAN\n(Vocoder)"]
        Vocoder --> Audio["Audio Waveform"]
    end

    CVVP["CVVP Model\n(Quality Selection)"] --> |"Optional\nRefinement"| MelCodes
```

**Diagram: Tortoise TTS Core Pipeline**

The pipeline consists of three main stages:

1. **Autoregressive Model (UnifiedVoice)**: Transforms tokenized text into mel spectrogram codes, conditioned on voice characteristics
2. **Diffusion Decoder (DiffusionTts)**: Refines these codes into high-quality mel spectrograms through a diffusion process
3. **Vocoder (HiFiGAN)**: Converts the mel spectrograms into audio waveforms

Sources: [README.md:30-32]()

### Component Relationships

```mermaid
flowchart TD
    User[("User")] --> |"text input"| CLI["Command Line Interfaces"]
    User --> |"programmatic access"| API["TextToSpeech API"]
    
    CLI --> |"do_tts.py"| SingleText["Single Text Processing"]
    CLI --> |"read.py"| LongText["Long Text Processing"]
    CLI --> |"read_fast.py"| FastText["Optimized Long Text"]
    
    API --> |"loads"| ARModel["UnifiedVoice Model"]
    API --> |"loads"| DiffModel["DiffusionTts Model"]
    API --> |"loads"| Vocoder["HiFiGAN Vocoder"]
    
    VoiceData["Voice Samples"] --> |"conditioning"| API
    
    ARModel --> |"mel codes"| DiffModel
    DiffModel --> |"mel spectrogram"| Vocoder
    Vocoder --> Audio["Audio Output"]
    
    API --> Tokenizer["VoiceBpeTokenizer"]
    API --> AudioUtils["Audio Processing Utilities"]
    API --> Alignment["Audio-Text Alignment"]
    API --> CVVP["CVVP Model"]
```

**Diagram: Tortoise TTS Component Relationships**

Sources: [README.md:175-181]()

## Key Components

### TextToSpeech API

The `TextToSpeech` class serves as the primary interface for programmatic interaction with the system. It handles loading and orchestrating all model components, processing text and voice inputs, and generating speech outputs.

```python
# Example API usage
reference_clips = [utils.audio.load_audio(p, 22050) for p in clips_paths]
tts = api.TextToSpeech()
pcm_audio = tts.tts_with_preset("your text here", voice_samples=reference_clips, preset='fast')
```

The API supports various optimization options:
- DeepSpeed integration for model parallelism
- KV caching for faster inference
- Half-precision computation for reduced memory usage

Sources: [README.md:175-212]()

### Autoregressive Model (UnifiedVoice)

The autoregressive model is a GPT-like architecture that generates mel spectrogram codes from tokenized text, conditioned on voice characteristics. This model is responsible for capturing the prosody, intonation, and timing of speech.

### Diffusion Decoder (DiffusionTts)

The diffusion decoder refines the autoregressive outputs into high-quality mel spectrograms through a denoising diffusion process. This component helps improve the naturalness and quality of the generated speech.

### HiFiGAN Vocoder

The HiFiGAN vocoder converts mel spectrograms into audio waveforms, producing the final speech output. It's optimized for high-fidelity audio generation.

### Voice Conditioning System

The voice conditioning system is a key feature of Tortoise TTS, enabling it to clone voices from reference audio samples. It extracts voice characteristics from reference audio and uses them to condition the generation process.

```mermaid
flowchart LR
    subgraph "Voice Conditioning System"
        RefAudio["Reference Audio"] --> AudioProcess["Audio\nPreprocessing"]
        AudioProcess --> FeatureExtract["Feature\nExtraction"]
        FeatureExtract --> CondEncoder["ConditioningEncoder"]
        CondEncoder --> Latents["Voice Conditioning\nLatents"]
        
        Latents --> ARModel["UnifiedVoice\nModel"]
        Latents --> DiffModel["DiffusionTts\nModel"]
    end

    subgraph "Available Voices"
        Included["Built-in Voices:\nangie, daniel, deniro,\nemma, freeman, geralt, etc."]
        Custom["Custom Voice Samples:\n.wav files"]
    end

    Included --> RefAudio
    Custom --> RefAudio
```

**Diagram: Voice Conditioning System**

Sources: [tortoise_v2_examples.html:75-76]()

## Features and Capabilities

### Multi-Voice Generation

Tortoise TTS can generate speech in multiple voices, either using built-in voice samples or custom voice recordings provided by the user. The system comes with several pre-packaged voices and can clone new voices from just a few seconds of reference audio.

### Voice Quality Control with CVVP

The CVVP (Contrastive Voice-Voice Prediction) model helps in selecting high-quality samples from the multiple candidates generated by the system, improving the overall output quality.

### Long-form Text Reading

Tortoise TTS supports reading long-form text through the `read.py` and optimized `read_fast.py` scripts, which break text into sentences, process them individually, and then combine them into a cohesive audio file.

```
python tortoise/read.py --textfile <your text to be read> --voice random
```

This will process the text file sentence by sentence and combine the outputs into a final audio file.

Sources: [README.md:158-171]()

### Emotional Prompting

Tortoise TTS supports "prompt-engineering" for emotional inflection, allowing users to influence the tone and prosody of generated speech by embedding emotional cues in the text prompt.

Example: Prepending "[I am so angry,]" to a text will result in the rest of the text being spoken with an angry tone.

Sources: [tortoise_v2_examples.html:115-126]()

## Performance Optimization

Tortoise TTS provides several mechanisms to balance quality and speed:

```mermaid
flowchart TD
    subgraph "Quality-Speed Tradeoff"
        Quality["Higher Quality"] <--> Speed["Faster Speed"]
    end
    
    subgraph "Generation Presets"
        UltraFast["ultra_fast:\nFastest, Lowest Quality"]
        Fast["fast:\nFaster, Lower Quality"]
        Standard["standard:\nBalanced Quality/Speed"]
        HighQuality["high_quality:\nHighest Quality, Slowest"]
    end
    
    subgraph "Optimization Techniques"
        DeepSpeed["DeepSpeed:\nModel Parallelism"]
        KVCache["KV Cache:\nFaster Inference"]
        HalfPrecision["Half Precision:\nReduced Memory"]
    end
    
    UltraFast --> |"prioritizes"| Speed
    Fast --> |"leans toward"| Speed
    Standard --> |"balances"| Quality
    Standard --> |"balances"| Speed
    HighQuality --> |"prioritizes"| Quality
    
    DeepSpeed --> |"accelerates"| Speed
    KVCache --> |"accelerates"| Speed
    HalfPrecision --> |"reduces"| Memory["Memory Usage"]
```

**Diagram: Performance Optimization Options**

The API provides options to enable these optimizations:

```python
# Using all optimization techniques
tts = api.TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
pcm_audio = tts.tts_with_preset("your text here", voice_samples=reference_clips, preset='fast')
```

Sources: [README.md:208-212]()

## Integration Methods

Tortoise TTS can be integrated into applications through several methods:

1. **Command-line Interfaces**:
   - `do_tts.py` for single-phrase generation
   - `read.py` for long-form text
   - `read_fast.py` for optimized long-form reading
   - `socket_server.py` for socket-based streaming

2. **Python API**:
   - Standard API via `api.TextToSpeech`
   - Optimized API with various performance options
   - Streaming capabilities

3. **Deployment Options**:
   - Direct Python integration
   - Docker containerization
   - Pip package installation

Sources: [README.md:17-26](), [README.md:81-97](), [README.md:137-157]()

## System Requirements

Tortoise TTS requires:
- NVIDIA GPU (for reasonable performance)
- Python 3.9+
- PyTorch with CUDA support
- Various dependencies including transformers, numba, and inflect

It can also be run on Apple Silicon (M1/M2) with some limitations (DeepSpeed is disabled).

Sources: [README.md:46-47](), [README.md:112-134]()

## Conclusion

Tortoise TTS represents a sophisticated approach to text-to-speech synthesis, with its three-stage pipeline combining autoregressive modeling, diffusion techniques, and neural vocoding. Its unique strengths lie in voice cloning capabilities and natural prosody, making it suitable for applications requiring high-quality, customizable speech synthesis.

The system balances quality with performance through various optimization techniques and presets, allowing users to adjust the quality-speed tradeoff according to their needs.

---

# Page: Installation and Setup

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

# Page: Command-line Interfaces

# Command-line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/tortoise_tts.py](scripts/tortoise_tts.py)
- [tortoise/data/layman.txt](tortoise/data/layman.txt)
- [tortoise/do_tts.py](tortoise/do_tts.py)
- [tortoise/models/transformer.py](tortoise/models/transformer.py)
- [tortoise/read.py](tortoise/read.py)
- [tortoise/utils/text.py](tortoise/utils/text.py)

</details>



This page documents the command-line interfaces (CLIs) available in Tortoise TTS. These tools provide different ways to generate speech from text, ranging from single phrases to long-form documents, with various options for performance optimization and voice customization. For programmatic access to Tortoise TTS, see [API Reference](#4).

## Overview of CLI Tools

Tortoise TTS provides several command-line tools designed for different use cases:

```mermaid
graph TD
    User["User"] --> |"Single phrase or sentence"| DoTTS["do_tts.py"]
    User --> |"Long text documents"| Read["read.py"]
    User --> |"Long text (optimized)"| ReadFast["read_fast.py"]
    User --> |"Network streaming"| SocketServer["socket_server.py"]

    DoTTS --> TTS["TextToSpeech API"]
    Read --> TTS
    ReadFast --> |"Uses optimizations"| TTS
    SocketServer --> TTS
    
    TTS --> AudioOut["Audio Output (.wav)"]
```

Sources: [README.md:137-169](). [tortoise/do_tts.py:1-52](), [tortoise/read.py:1-102]()

## Single Phrase Generation (do_tts.py)

The `do_tts.py` script is designed for generating speech from a single phrase or short text. It's the simplest entry point to Tortoise TTS.

### Basic Usage

```bash
python tortoise/do_tts.py --text "Your text here" --voice voice_name --preset fast
```

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--text` | Text to speak | Example text |
| `--voice` | Voice to use for generation | "random" |
| `--preset` | Voice quality preset | "fast" |
| `--output_path` | Directory for output files | "results/" |
| `--candidates` | Number of output candidates | 3 |
| `--seed` | Random seed for reproducibility | None |
| `--use_deepspeed` | Use DeepSpeed for acceleration | False |
| `--kv_cache` | Use KV cache for faster inference | True |
| `--half` | Use half precision | True |
| `--cvvp_amount` | CVVP model influence amount | 0.0 |

### Example

```bash
python tortoise/do_tts.py --text "Hello, this is Tortoise TTS!" --voice random --preset fast --output_path my_results/
```

This command will generate speech using a random voice with the "fast" quality preset and save the output to the "my_results/" directory.

Sources: [tortoise/do_tts.py:10-52](), [README.md:137-142]()

## Long-form Text Reading

Tortoise provides two scripts for handling longer texts:

1. `read.py` - Standard long-form text processing
2. `read_fast.py` - Optimized version for faster processing

These scripts break text into manageable chunks, process them sequentially, and combine the results.

```mermaid
graph TD
    Input["Text Input"] --> TextProcessor["Text Processor\n(split_and_recombine_text)"]
    TextProcessor --> Chunks["Text Chunks"]
    
    VoiceInput["Voice Selection"] --> VoiceLoader["Voice Loader\n(load_voices)"]
    VoiceLoader --> VoiceSamples["Voice Samples/Latents"]
    
    Chunks --> |"Process each chunk"| TTS["TextToSpeech API"]
    VoiceSamples --> TTS
    
    TTS --> AudioClips["Audio Segments"]
    AudioClips --> Combiner["Audio Combiner\n(torch.cat)"]
    Combiner --> FinalAudio["Final Audio\n(combined.wav)"]
    
    AudioClips --> |"Save individual segments"| SavedSegments["Individual .wav Files"]
```

Sources: [tortoise/read.py:1-102](), [tortoise/utils/text.py:1-74]()

### read.py Usage

```bash
python tortoise/read.py --textfile your_text_file.txt --voice voice_name --preset standard
```

### Key Parameters for read.py

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--textfile` | File containing text to read | Sample text |
| `--voice` | Voice to use | "pat" |
| `--preset` | Voice quality preset | "standard" |
| `--output_path` | Directory for outputs | "results/longform/" |
| `--output_name` | Output filename | "combined.wav" |
| `--regenerate` | Clip numbers to regenerate | None |
| `--candidates` | Output candidates per voice | 1 |
| `--use_deepspeed` | Use DeepSpeed | False |
| `--kv_cache` | Use KV cache | True |
| `--half` | Use half precision | True |

### Text Processing

The `read.py` and `read_fast.py` scripts use the `split_and_recombine_text` function to intelligently break text into manageable chunks while preserving sentence integrity:

1. Text is split at natural sentence boundaries (periods, question marks, exclamation points)
2. Quoted text is kept together when possible
3. Chunks are balanced to avoid being too short or too long
4. The `|` character can be used as an explicit split marker

### Example

```bash
python tortoise/read.py --textfile story.txt --voice emma --preset standard --output_path my_long_readings/
```

This command will convert the text in "story.txt" to speech using the "emma" voice with standard quality, breaking it into appropriate chunks and saving both individual segments and a combined audio file to "my_long_readings/".

Sources: [tortoise/read.py:13-102](), [tortoise/utils/text.py:4-73](), [README.md:158-171]()

## Performance Optimization Options

Tortoise TTS command-line interfaces provide several options for optimizing performance:

### Optimization Flags

| Flag | Purpose | Impact |
|------|---------|--------|
| `--use_deepspeed` | Enables DeepSpeed integration | Accelerates processing on supported hardware |
| `--kv_cache` | Enables key-value caching | Significantly speeds up autoregressive generation |
| `--half` | Uses half-precision (float16) | Reduces memory usage and increases speed |

### Quality Presets

| Preset | Quality | Speed | Use Case |
|--------|---------|-------|----------|
| `ultra_fast` | Lowest | Fastest | Quick drafts, streaming |
| `fast` | Lower | Fast | General use, decent quality |
| `standard` | Medium | Medium | Balanced quality/speed |
| `high_quality` | Highest | Slowest | Production-quality outputs |

```mermaid
graph LR
    subgraph "TTS Processing Pipeline"
        direction LR
        Text["Text Input"] --> AR["Autoregressive Model"]
        AR --> |"Mel Codes"| Diff["Diffusion Model"]
        Diff --> |"Mel Spectrogram"| Voc["HiFiGAN Vocoder"]
        Voc --> Audio["Audio Output"]
    end
    
    subgraph "Optimization Techniques"
        DS["--use_deepspeed"] --> |"Accelerates"| AR
        KV["--kv_cache"] --> |"Accelerates"| AR
        Half["--half"] --> |"Reduces memory usage in"| AR
        Half --> |"Reduces memory usage in"| Diff
        
        Preset["Quality Preset"] --> |"Controls iterations in"| Diff
        Preset --> |"Controls samples in"| AR
    end
```

Sources: [tortoise/do_tts.py:16-18](), [tortoise/read.py:27-29](), [README.md:183-212]()

## Voice Options

Tortoise TTS provides flexible voice selection options across all command-line interfaces:

### Voice Selection Syntax

| Syntax | Example | Description |
|--------|---------|-------------|
| Single voice | `--voice emma` | Uses a specific voice from the voices/ directory |
| Random voice | `--voice random` | Selects a random voice from available options |
| Voice combination | `--voice emma&pat` | Combines characteristics of two voices |
| Multiple voices | `--voice emma,pat` | Generates separate outputs for each voice |

When using multiple voices with comma separation, each voice will generate a separate output file. When using the `&` operator, voices are blended to create a hybrid voice.

Sources: [tortoise/do_tts.py:13-14](), [tortoise/read.py:15-16](), [README.md:140-141]()

## Socket Streaming

The `socket_server.py` script provides a socket server implementation for streaming TTS:

```bash
python tortoise/socket_server.py
```

This starts a socket server that listens on port 5000 for TTS requests, enabling network-based integration with other applications.

Sources: [README.md:144-146]()

## Command-Line Interfaces and System Architecture

The following diagram illustrates how the command-line interfaces connect to the underlying Tortoise TTS system:

```mermaid
graph TD
    subgraph "Command-line Interfaces"
        DoTTS["do_tts.py"]
        Read["read.py"]
        ReadFast["read_fast.py"]
        SocketServer["socket_server.py"]
    end
    
    subgraph "API Layer"
        API["TextToSpeech class"]
        TtsWithPreset["tts_with_preset method"]
    end
    
    subgraph "Core Models"
        AR["UnifiedVoice Model\n(Autoregressive)"]
        Diffusion["DiffusionTts Model"]
        Vocoder["HiFiGAN Vocoder"]
    end
    
    subgraph "Processing Utilities"
        TextProc["Text Processing\n(split_and_recombine_text)"]
        VoiceLoader["Voice Loading\n(load_voices)"]
        AudioUtils["Audio Processing"]
    end
    
    DoTTS --> API
    Read --> API
    ReadFast --> API
    SocketServer --> API
    
    API --> TtsWithPreset
    TtsWithPreset --> TextProc
    TtsWithPreset --> VoiceLoader
    
    TtsWithPreset --> AR
    AR --> |"Mel Codes"| Diffusion
    Diffusion --> |"Mel Spectrogram"| Vocoder
    Vocoder --> |"Audio Waveform"| AudioUtils
    
    AudioUtils --> |".wav files"| Output["Audio Output"]
```

Sources: [tortoise/do_tts.py:30-47](), [tortoise/read.py:32-90](), [README.md:137-171]()

## Advanced Usage Examples

### Generating Multiple Candidates

```bash
python tortoise/do_tts.py --text "Hello world" --voice random --candidates 5
```
This generates 5 different renditions of the same text with the same voice, allowing you to select the best one.

### Regenerating Specific Segments in Long-form

```bash
python tortoise/read.py --textfile book.txt --voice pat --regenerate 3,7,12
```
This regenerates only segments 3, 7, and 12 of a previously processed text, useful for fixing problematic segments.

### Using a Custom Voice

```bash
python tortoise/do_tts.py --text "Custom voice example" --voice my_custom_voice
```
This uses a custom voice from the voices/ directory (which should contain audio samples of the voice).

Sources: [tortoise/do_tts.py:22-24](), [tortoise/read.py:21-22]()

---

# Page: Single Phrase Generation (do_tts.py)

# Single Phrase Generation (do_tts.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tortoise/do_tts.py](tortoise/do_tts.py)

</details>



## Purpose and Scope

The `do_tts.py` script provides a command-line interface for generating speech from a single text phrase using Tortoise TTS. It's designed for quick, one-off text-to-speech generation tasks rather than processing long documents or books. For long-form text processing, see [Long-form Text Reading (read.py)](#3.2) instead.

This document covers how to use the script, its parameters, and the underlying workflow that converts text into high-quality speech with voice cloning capabilities.

## Basic Usage

The most basic usage of `do_tts.py` requires just a text input and optionally a voice selection:

```bash
python tortoise/do_tts.py --text "Hello, world!" --voice random
```

Sources: [tortoise/do_tts.py:10-14](). [README.md:138-142]()

## Command-line Parameters

`do_tts.py` accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--text` | string | *Sample text* | Text to be converted to speech |
| `--voice` | string | "random" | Voice selection (specific voice name, "random", or combined voices) |
| `--preset` | string | "fast" | Generation quality preset (ultra_fast, fast, standard, high_quality) |
| `--use_deepspeed` | bool | False | Whether to use DeepSpeed for acceleration |
| `--kv_cache` | bool | True | Enables KV caching for faster inference |
| `--half` | bool | True | Use float16 precision for reduced memory usage |
| `--output_path` | string | "results/" | Directory where output files will be saved |
| `--model_dir` | string | MODELS_DIR | Directory containing model checkpoints |
| `--candidates` | int | 3 | Number of output candidates to generate per voice |
| `--seed` | int | None | Random seed for reproducible generation |
| `--produce_debug_state` | bool | True | Whether to save debug state information |
| `--cvvp_amount` | float | 0.0 | How much the CVVP model influences output (may reduce multi-speaker issues) |

Sources: [tortoise/do_tts.py:11-26]()

## System Workflow

### Single Phrase TTS Pipeline

```mermaid
graph TD
    A["Command Line Arguments"] --> B["TextToSpeech API"]
    C["Voice Selection"] --> D["load_voices()"]
    D --> E["Voice Samples & Conditioning Latents"]
    
    B --> F["tts_with_preset()"]
    E --> F
    F --> G["Audio Generation Pipeline"]
    
    G --> H{"Multiple Candidates?"}
    H -->|"Yes"| I["Save Multiple WAV Files"]
    H -->|"No"| J["Save Single WAV File"]
    
    F --> K["Debug State"]
    K --> L["Save Debug Information"]
    
    subgraph "Audio Generation Pipeline"
    M["Autoregressive Model"] --> N["Diffusion Model"] --> O["HiFiGAN Vocoder"]
    end
```

Sources: [tortoise/do_tts.py:30-51]()

### Script Components and Code Entities

```mermaid
graph TD
    A["do_tts.py"] --> B["TextToSpeech Class"]
    B --> C["tts_with_preset() Method"]
    
    D["Voice Input"] --> E["load_voices() Function"]
    E --> F["voice_samples"]
    E --> G["conditioning_latents"]
    
    F --> C
    G --> C
    
    C --> H["Audio Generation"]
    H --> I["torchaudio.save()"]
    
    C --> J["Debug State"]
    J --> K["torch.save()"]
    
    subgraph "API Components"
    B
    C
    end
    
    subgraph "Voice Loading"
    E
    F
    G
    end
    
    subgraph "Output Operations"
    I
    K
    end
```

Sources: [tortoise/do_tts.py:31-51](), [README.md:174-196]()

## Voice Selection

The `--voice` parameter accepts several formats:

1. **Single voice**: `--voice "pat"` - Uses a specific voice from the voices directory
2. **Random voice**: `--voice "random"` - Selects a random voice
3. **Combined voices**: `--voice "pat&serwon"` - Combines characteristics of multiple voices using the `&` separator
4. **Multiple separate voices**: `--voice "pat,tom,jenny"` - Generates separate outputs for each voice using comma separation

When voices are specified, the script loads the corresponding audio samples using the `load_voices()` function, which then produces conditioning latents used to guide the voice generation.

Sources: [tortoise/do_tts.py:33-39](), [README.md:138-142]()

## Generation Process

The script follows these steps to generate speech:

1. Create a `TextToSpeech` instance with specified optimization parameters
2. Parse and process the requested voice(s)
3. For each voice selection:
   - Load voice samples and generate conditioning latents
   - Call `tts_with_preset()` to generate speech audio
   - Save the resulting audio file(s) to the output directory
   - Optionally save debug state information

The core generation happens in the `tts_with_preset()` method, which orchestrates the three main components of Tortoise TTS:

1. **Autoregressive Model**: Converts text to mel codes
2. **Diffusion Decoder**: Refines the mel codes into high-quality spectrograms
3. **HiFiGAN Vocoder**: Converts spectrograms to audio waveforms

Sources: [tortoise/do_tts.py:30-51](), [README.md:174-196]()

## Generation Presets

The `--preset` parameter controls the speed-quality tradeoff. Available presets are:

| Preset | Description |
|--------|-------------|
| `ultra_fast` | Lowest quality, fastest generation |
| `fast` | Lower quality, faster generation |
| `standard` | Balanced quality and speed |
| `high_quality` | Highest quality, slower generation |

Sources: [README.md:196-212]()

## Optimization Options

`do_tts.py` provides several optimization parameters to improve performance:

- **DeepSpeed**: Enables model parallelization for faster processing
- **KV Cache**: Caches key-value pairs from the transformer to avoid redundant computations
- **Half Precision**: Uses float16 instead of float32, reducing memory usage by approximately 50%

For maximum performance, all three can be enabled simultaneously:

```bash
python tortoise/do_tts.py --text "Hello world" --use_deepspeed True --kv_cache True --half True
```

Note that DeepSpeed is automatically disabled on macOS with MPS (Apple Silicon).

Sources: [tortoise/do_tts.py:16-18](), [README.md:196-212](), [README.md:112-135]()

## Output Files

The script generates two types of output files:

1. **Audio files**: WAV files saved to the specified output path (default: "results/")
   - Naming format: `{voice}_{voice_index}_{candidate_index}.wav` for multiple candidates
   - Naming format: `{voice}_{voice_index}.wav` for single outputs
   - All files are saved at 24kHz sample rate

2. **Debug state files**: If `--produce_debug_state` is enabled
   - Saved to the "debug_states" directory
   - Format: `do_tts_debug_{voice}.pth`
   - Contains internal model state for debugging or reproducibility

Sources: [tortoise/do_tts.py:44-51]()

## Example Commands

**Basic usage with default parameters:**
```bash
python tortoise/do_tts.py --text "The expressiveness of autoregressive transformers is literally nuts! I absolutely adore them."
```

**Using a specific voice with higher quality:**
```bash
python tortoise/do_tts.py --text "Hello, I am a cloned voice." --voice "tom" --preset high_quality
```

**Combining voices:**
```bash
python tortoise/do_tts.py --text "This voice is a mixture of two different speakers." --voice "jenny&pat"
```

**Generating multiple candidate samples:**
```bash
python tortoise/do_tts.py --text "Let me say this multiple ways." --candidates 5 --output_path my_samples/
```

**Using performance optimizations:**
```bash
python tortoise/do_tts.py --text "This will generate faster." --use_deepspeed True --kv_cache True --half True
```

Sources: [tortoise/do_tts.py:10-51](), [README.md:138-142]()

## Relationship to Other Components

Single phrase generation via `do_tts.py` is one of several interfaces to the Tortoise TTS system. It uses the same underlying API as the other interfaces but is optimized for generating individual phrases or sentences.

```mermaid
graph TD
    subgraph "Command Line Interfaces"
        A["do_tts.py\n(Single Phrase)"]
        B["read.py\n(Long-form Text)"]
        C["read_fast.py\n(Optimized Long-form)"]
    end
    
    subgraph "API Layer"
        D["TextToSpeech Class"]
        E["tts_with_preset() Method"]
    end
    
    subgraph "Core Models"
        F["Autoregressive Model\n(UnifiedVoice)"]
        G["Diffusion Decoder\n(DiffusionTts)"]
        H["Vocoder\n(HiFiGAN)"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F --> G --> H
```

Sources: [README.md:137-169]()

---

# Page: Long-form Text Reading (read.py)

# Long-form Text Reading (read.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tortoise/data/layman.txt](tortoise/data/layman.txt)
- [tortoise/read.py](tortoise/read.py)
- [tortoise/utils/text.py](tortoise/utils/text.py)

</details>



## Purpose and Scope

This document covers the long-form text reading functionality in Tortoise TTS, which is implemented in the `read.py` script. This script enables users to convert large bodies of text into natural-sounding speech while maintaining proper phrasing and intonation across sentence boundaries. For a faster but potentially lower quality alternative, see [Optimized Long-form Reading (read_fast.py)](#3.3). For single phrases or short passages, see [Single Phrase Generation (do_tts.py)](#3.1).

Sources: [README.md:158-168](), [tortoise/read.py:1-102]()

## Overview

The `read.py` script processes long-form text by breaking it into manageable segments, generating speech for each segment individually, and then combining these segments into a cohesive audio file. This approach allows Tortoise to maintain high quality while handling text of arbitrary length.

```mermaid
flowchart TD
    subgraph "read.py workflow"
        A["Text File"] --> B["Text Splitting"]
        B --> C["Segmented Text"]
        C --> |"Process each segment"| D["TTS Generation"]
        D --> E["Individual Audio Clips"]
        E --> F["Combined Audio File"]
    end

    subgraph "Generation Details"
        D --> D1["Autoregressive Model"]
        D1 --> D2["Diffusion Model"]
        D2 --> D3["Vocoder"]
    end

    subgraph "Voice Selection"
        V1["Single Voice"] --> D
        V2["Combined Voices"] --> |"&"| D
        V3["Multiple Voices"] --> |"Generate separate outputs"| D
    end
```

Sources: [tortoise/read.py:13-102]()

## Execution Flow

The script follows this process to generate long-form audio:

1. Parse command-line arguments
2. Initialize the TTS engine with appropriate settings
3. Read the input text file
4. Split text into coherent segments
5. For each voice specified:
   a. Load voice samples and conditioning latents
   b. Process each text segment
   c. Save individual audio clips
   d. Combine clips into a final output file

```mermaid
sequenceDiagram
    participant User
    participant read.py as "read.py"
    participant TextToSpeech as "TextToSpeech API"
    participant TextUtils as "Text Utilities"
    participant VoiceLoader as "Voice Loader"
    
    User->>read.py: Execute with arguments
    read.py->>TextToSpeech: Initialize TTS engine
    read.py->>read.py: Read text file
    read.py->>TextUtils: Split text into segments
    
    loop For each voice
        read.py->>VoiceLoader: Load voice samples
        VoiceLoader-->>read.py: Return voice samples/latents
        
        loop For each text segment
            read.py->>TextToSpeech: Generate audio for segment
            TextToSpeech-->>read.py: Return audio data
            read.py->>read.py: Save segment audio file
        end
        
        read.py->>read.py: Combine audio segments
        read.py->>read.py: Save combined audio file
    end
```

Sources: [tortoise/read.py:13-86]()

## Text Splitting Logic

The system employs a sophisticated text splitting algorithm to ensure that the generated speech maintains natural flow and prosody. This algorithm, implemented in `split_and_recombine_text`, divides text at logical boundaries such as sentence endings, while respecting things like quotations.

```mermaid
flowchart TD
    A["Input Text"] --> B["Normalize Text"]
    B --> C["Process Character by Character"]
    C --> D{"Reached max_length?"}
    D -->|"Yes"| E{"Have sentence boundary?"}
    D -->|"No"| F{"At sentence boundary?"}
    
    E -->|"Yes"| G["Split at last boundary"]
    E -->|"No"| H["Split at word boundary"]
    
    F -->|"Yes"| I["Mark as potential split point"]
    F -->|"No"| C
    
    I --> J{"Reached desired_length?"}
    J -->|"Yes"| K["Commit split"]
    J -->|"No"| C
    
    G --> K
    H --> K
    
    K --> L["Continue with next chunk"]
    L --> C
    
    C --> M["Final text segments"]
```

Sources: [tortoise/utils/text.py:4-73]()

## Command-Line Usage

To use `read.py`, run the following command:

```
python tortoise/read.py --textfile <path_to_text_file> --voice <voice_name> [options]
```

### Required Arguments

- `--textfile`: Path to the file containing text to be read
- `--voice`: Voice to use for generation (see Voice Selection section)

### Optional Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--output_path` | Directory to store outputs | 'results/longform/' |
| `--output_name` | Filename for combined output | 'combined.wav' |
| `--preset` | Voice generation preset | 'standard' |
| `--regenerate` | Comma-separated list of clip numbers to regenerate | None |
| `--candidates` | Number of output candidates per voice | 1 |
| `--model_dir` | Directory for model checkpoints | MODELS_DIR |
| `--seed` | Random seed for reproducibility | None (time-based) |
| `--produce_debug_state` | Whether to save debug state | True |
| `--use_deepspeed` | Use DeepSpeed for acceleration | False |
| `--kv_cache` | Use KV caching for faster inference | True |
| `--half` | Use half-precision (float16) for faster inference | True |

Sources: [tortoise/read.py:13-31]()

## Voice Selection

The `--voice` parameter supports several formats:

1. Single voice: `--voice pat`
2. Combined voices: `--voice pat&slt` (joined with `&`)
3. Multiple separate voices: `--voice pat,slt` (comma-separated)

When using combined voices, the system will blend characteristics from both voices. When using multiple separate voices, the system will generate separate outputs for each voice.

```mermaid
flowchart TD
    A["Voice Selection"] --> B{"Contains '&'?"}
    B -->|"Yes"| C["Split by '&'"]
    B -->|"No"| D["Single Voice"]
    
    C --> E["Load multiple voices"]
    D --> F["Load single voice"]
    
    E --> G["Create combined voice conditioning"]
    F --> H["Create single voice conditioning"]
    
    A --> I{"Contains ','?"}
    I -->|"Yes"| J["Split by ','"]
    J --> K["Process each voice separately"]
    K --> L["Multiple output directories"]
```

Sources: [tortoise/read.py:55-64]()

## Process Flow Detail

Here's a detailed breakdown of how `read.py` processes text and generates audio:

1. **Text splitting**: The input text is split into manageable segments using either:
   - Manual split points marked with the `|` character
   - Automatic splitting via `split_and_recombine_text()` which respects sentence boundaries

2. **Voice loading**: For each voice specified:
   - Voice samples are loaded
   - Conditioning latents are generated

3. **Audio generation**: For each text segment:
   - If regeneration is requested, only specified segments are processed
   - TTS is performed using the specified preset
   - Individual audio clips are saved

4. **Audio combining**: All generated segments are concatenated into a final audio file

5. **Multiple candidates**: If requested, multiple variations of each segment are generated

Sources: [tortoise/read.py:65-101]()

## Example Use Cases

### Basic Usage

Generate speech for a text file using the 'pat' voice:

```
python tortoise/read.py --textfile my_story.txt --voice pat
```

### Using Multiple Voices

Generate separate readings using two different voices:

```
python tortoise/read.py --textfile my_story.txt --voice pat,slt
```

### Regenerating Specific Sections

If some segments sound unsatisfactory, regenerate only those specific parts:

```
python tortoise/read.py --textfile my_story.txt --voice pat --regenerate 2,5,8
```

### Generating Multiple Candidates

Create multiple versions of each segment to select the best one manually:

```
python tortoise/read.py --textfile my_story.txt --voice pat --candidates 3
```

Sources: [README.md:158-168](), [tortoise/read.py:13-102]()

## Performance Optimization

The script supports several optimization techniques:

1. **DeepSpeed**: Enables model parallelism for faster inference
   - Enable with `--use_deepspeed True`
   - Not available on Apple Silicon (automatically disabled)

2. **KV Cache**: Significantly speeds up autoregressive model inference
   - Enabled by default (`--kv_cache True`)
   - Strongly recommended for long-form generation

3. **Half-precision (FP16)**: Reduces memory usage and improves speed
   - Enabled by default (`--half True`)
   - May slightly reduce audio quality

```mermaid
flowchart TD
    A["Performance Options"] --> B["DeepSpeed"]
    A --> C["KV Cache"]
    A --> D["Half Precision"]
    
    B --> E["Model Parallelism"]
    C --> F["Faster Autoregressive Inference"]
    D --> G["Reduced Memory Usage"]
    
    E --> H["Speedup on Multi-GPU Systems"]
    F --> I["Significant Speedup for Long Text"]
    G --> J["Fits Larger Batches in Memory"]
    
    H --> K["Overall Performance"]
    I --> K
    J --> K
```

Sources: [tortoise/read.py:27-29](), [README.md:182-212]()

## Debug State

When `--produce_debug_state` is enabled (default), the script saves a debug state file containing:
- Random seed
- Input text segments
- Voice samples
- Conditioning latents

This state can be used to reproduce issues or regenerate exactly the same audio in the future.

Sources: [tortoise/read.py:87-90]()

## Implementation Details

### Text Splitting

The `split_and_recombine_text` function in `utils/text.py` is responsible for dividing text into segments. It:

1. Normalizes text (removes extra whitespace, converts quotes)
2. Processes the text character by character
3. Identifies sentence boundaries (punctuation marks followed by spaces)
4. Respects quotation marks (doesn't split inside quotes)
5. Forces splits at maximum length if necessary
6. Returns an array of text segments

The function takes two parameters:
- `desired_length`: Target length for each segment (default: 200 characters)
- `max_length`: Maximum length before forcing a split (default: 300 characters)

Sources: [tortoise/utils/text.py:4-73]()

## Related Components

The `read.py` script relies on several key components:

1. **TextToSpeech API**: Core API for text-to-speech generation
2. **Voice Loading Utilities**: Functions to load and process voice samples
3. **Text Utilities**: Functions for text normalization and splitting
4. **Audio Utilities**: Functions for audio loading and processing

These components work together to provide a seamless experience for generating long-form speech from text.

Sources: [tortoise/read.py:8-10]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tortoise/api.py](tortoise/api.py)
- [tortoise/api_fast.py](tortoise/api_fast.py)
- [tortoise/models/hifigan_decoder.py](tortoise/models/hifigan_decoder.py)
- [tortoise/models/stream_generator.py](tortoise/models/stream_generator.py)
- [tortoise/read_fast.py](tortoise/read_fast.py)

</details>



This document provides a comprehensive reference for the programmatic interfaces of the Tortoise Text-to-Speech (TTS) system. It covers the standard API, optimized API, streaming capabilities, and configuration options for developers integrating Tortoise TTS into their applications.

For information about using Tortoise via command-line tools, see [Command-line Interfaces](#3). For details about the underlying system architecture, see [System Architecture](#6).

## API Architecture Overview

Tortoise TTS provides several API interfaces to accommodate different requirements, from high-quality speech generation to real-time streaming:

```mermaid
graph TD
    subgraph "API Interfaces"
        StandardAPI["TextToSpeech (api.py)"]
        FastAPI["TextToSpeech (api_fast.py)"]
        StreamAPI["tts_stream Method"]
    end
    
    subgraph "Generation Pipeline"
        Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> AR["UnifiedVoice<br>(Autoregressive Model)"]
        Voice["Voice Samples"] --> Conditioning["Conditioning Encoder"]
        Conditioning --> AR
        AR --> Diffusion["DiffusionTts"]
        Diffusion --> Vocoder["UnivNetGenerator/HifiganGenerator"]
        Vocoder --> Audio["Audio Output"]
    end
    
    StandardAPI --> |"Full Pipeline"| Generation
    FastAPI --> |"Optimized Pipeline"| Generation
    StreamAPI --> |"Real-time Generation"| Generation
    
    subgraph "Generation"
        ArGen["Autoregressive Generation"]
        DiffGen["Diffusion Generation"]
        VocoderGen["Vocoder Generation"]
        ArGen --> DiffGen --> VocoderGen
    end
```

Sources: [tortoise/api.py:174-610]()), [tortoise/api_fast.py:173-516]())

## Standard API (api.py)

The primary entry point to Tortoise TTS is the `TextToSpeech` class in `api.py`, which implements the full three-stage generation pipeline.

### Initialization

```python
TextToSpeech(
    autoregressive_batch_size=None,
    models_dir=MODELS_DIR,
    enable_redaction=True, 
    kv_cache=False, 
    use_deepspeed=False, 
    half=False, 
    device=None, 
    tokenizer_vocab_file=None, 
    tokenizer_basic=False
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `autoregressive_batch_size` | `int` | Number of samples per batch. Auto-selected based on available memory if `None`. |
| `models_dir` | `str` | Directory containing model weights. Default is `~/.cache/tortoise/models`. |
| `enable_redaction` | `bool` | When `True`, text in brackets is redacted from speech but still processed. |
| `kv_cache` | `bool` | Whether to use key-value caching for faster inference. |
| `use_deepspeed` | `bool` | Whether to use DeepSpeed for model parallelism and acceleration. |
| `half` | `bool` | Whether to use half-precision (float16) for inference. |
| `device` | `str` | Device to use (`'cuda'`, `'cpu'`, `'mps'`). Auto-selected if `None`. |
| `tokenizer_vocab_file` | `str` | Path to custom tokenizer vocabulary file. |
| `tokenizer_basic` | `bool` | Whether to use basic text cleaning instead of default cleaners. |

Sources: [tortoise/api.py:179-211]()), [tortoise/api.py:211-244]())

### Main Methods

#### tts_with_preset

```python
tts_with_preset(text, preset='fast', **kwargs)
```

Generates speech using predefined parameter combinations for quality/speed tradeoffs.

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Text to convert to speech. |
| `preset` | `str` | One of: `'ultra_fast'`, `'fast'`, `'standard'`, `'high_quality'`. |
| `**kwargs` | `dict` | Additional parameters that override preset settings. |

**Returns:** Audio as a PyTorch tensor (shape [1, S] where S is sample length).

Sources: [tortoise/api.py:311-332]())

#### tts

```python
tts(
    text, 
    voice_samples=None, 
    conditioning_latents=None, 
    k=1, 
    verbose=True, 
    use_deterministic_seed=None, 
    return_deterministic_state=False,
    # autoregressive parameters
    num_autoregressive_samples=512, 
    temperature=.8, 
    length_penalty=1, 
    repetition_penalty=2.0, 
    top_p=.8, 
    max_mel_tokens=500,
    # CVVP parameters
    cvvp_amount=.0,
    # diffusion parameters
    diffusion_iterations=100, 
    cond_free=True, 
    cond_free_k=2, 
    diffusion_temperature=1.0,
    **hf_generate_kwargs
)
```

Full method with fine-grained control over the generation process.

**Basic Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | `str` | Text to be spoken. |
| `voice_samples` | `List[Tensor]` | Reference audio clips for voice cloning. |
| `conditioning_latents` | `Tuple` | Precomputed voice characteristics (alternative to `voice_samples`). |
| `k` | `int` | Number of candidate outputs to generate (best one returned). |
| `verbose` | `bool` | Whether to print progress messages. |
| `use_deterministic_seed` | `int` | Seed for reproducible results. |
| `return_deterministic_state` | `bool` | Whether to return state for reproducibility. |

**Autoregressive Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_autoregressive_samples` | `int` | Number of samples to generate from autoregressive model. |
| `temperature` | `float` | Controls randomness (higher = more diverse). |
| `length_penalty` | `float` | Higher values produce more terse outputs. |
| `repetition_penalty` | `float` | Prevents repeating words/sounds. |
| `top_p` | `float` | Controls diversity via nucleus sampling (0-1). |
| `max_mel_tokens` | `int` | Maximum output length (each unit is 1/20 second). |

**CVVP Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cvvp_amount` | `float` | Influence of CVVP model in candidate selection (0-1). |

**Diffusion Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `diffusion_iterations` | `int` | Number of refinement steps. More = higher quality but slower. |
| `cond_free` | `bool` | Whether to use conditioning-free diffusion for better realism. |
| `cond_free_k` | `float` | Balance between conditioned and unconditioned signals. |
| `diffusion_temperature` | `float` | Controls noise variance in diffusion process. |

**Returns:** Audio as a PyTorch tensor with shape `[1, S]` for single output or `[k, 1, S]` for multiple outputs.

Sources: [tortoise/api.py:334-597]())

#### get_conditioning_latents

```python
get_conditioning_latents(voice_samples, return_mels=False)
```

Transforms voice samples into conditioning latents that encode voice characteristics.

| Parameter | Type | Description |
|-----------|------|-------------|
| `voice_samples` | `List[Tensor]` | List of reference voice clips (22.05kHz audio tensors). |
| `return_mels` | `bool` | Whether to also return mel spectrograms. |

**Returns:** A tuple of conditioning latents for the autoregressive and diffusion models.

Sources: [tortoise/api.py:258-299]())

#### get_random_conditioning_latents

```python
get_random_conditioning_latents()
```

Generates random voice conditioning when no reference samples are provided.

**Returns:** A tuple of random conditioning latents.

Sources: [tortoise/api.py:301-309]())

### Generation Presets

Tortoise provides predefined parameter combinations for different quality/speed tradeoffs:

| Preset | Description | AR Samples | Diffusion Iterations | Conditioning Free |
|--------|-------------|------------|----------------------|-------------------|
| `ultra_fast` | Fastest generation, lowest quality | 16 | 30 | False |
| `fast` | Good balance of speed and quality | 96 | 80 | True |
| `standard` | High quality, moderate speed | 256 | 200 | True |
| `high_quality` | Highest quality, slowest speed | 256 | 400 | True |

Sources: [tortoise/api.py:324-328]())

## Optimized API (api_fast.py)

The optimized API provides a faster implementation that uses a HiFiGAN vocoder instead of the diffusion model.

```mermaid
graph LR
    Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
    VoiceSamples["Voice Samples"] --> Encoder["Conditioning Encoder"]
    Tokenizer --> AR["UnifiedVoice"]
    Encoder --> AR
    AR --> HiFiGAN["HifiganGenerator"]
    HiFiGAN --> Audio["Audio Output"]
```

Sources: [tortoise/api_fast.py:173-227]())

### Initialization

The constructor has the same parameters as the standard API.

### Main Methods

#### tts_with_preset

```python
tts_with_preset(text, preset='fast', **kwargs)
```

Similar to the standard API, but returns a generator that yields audio frames.

Sources: [tortoise/api_fast.py:261-283]())

#### tts

```python
tts(
    text, 
    voice_samples=None, 
    k=1, 
    verbose=True, 
    use_deterministic_seed=None,
    # autoregressive parameters
    num_autoregressive_samples=512, 
    temperature=.8, 
    length_penalty=1, 
    repetition_penalty=2.0, 
    top_p=.8, 
    max_mel_tokens=500,
    # CVVP parameters
    cvvp_amount=.0,
    **hf_generate_kwargs
)
```

Streamlined version that skips the diffusion step for faster generation.

Sources: [tortoise/api_fast.py:421-503]())

## Streaming API

The streaming API enables real-time audio generation.

```mermaid
graph TD
    subgraph "Streaming Pipeline"
        Input["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> Generator["Stream Generator"]
        Voice["Voice Samples"] --> Conditioning["Conditioning Encoder"]
        Conditioning --> Generator
        Generator --> |"Chunk by Chunk"| HiFiGAN["HifiganGenerator"]
        HiFiGAN --> |"Audio Stream"| Output["Audio Chunks"]
    end
    
    subgraph "Stream Generator Components"
        AR["Autoregressive Model"] 
        StreamLogic["Stream Logic<br>(models/stream_generator.py)"]
        ChunkMgmt["Chunk Management"]
        
        AR --> StreamLogic --> ChunkMgmt
    end
```

Sources: [tortoise/api_fast.py:311-420](), [tortoise/models/stream_generator.py:721-1001]())

### tts_stream Method

```python
tts_stream(
    text, 
    voice_samples=None, 
    conditioning_latents=None, 
    k=1, 
    verbose=True, 
    use_deterministic_seed=None, 
    return_deterministic_state=False, 
    overlap_wav_len=1024, 
    stream_chunk_size=40,
    # autoregressive parameters
    num_autoregressive_samples=512, 
    temperature=.8, 
    length_penalty=1, 
    repetition_penalty=2.0, 
    top_p=.8, 
    max_mel_tokens=500,
    # CVVP parameters
    cvvp_amount=.0,
    # diffusion parameters
    diffusion_iterations=100, 
    cond_free=True, 
    cond_free_k=2, 
    diffusion_temperature=1.0,
    **hf_generate_kwargs
)
```

Streams audio chunks as they're generated for real-time playback.

Additional parameters specific to streaming:

| Parameter | Type | Description |
|-----------|------|-------------|
| `overlap_wav_len` | `int` | Length of audio overlap between chunks for smooth transitions. |
| `stream_chunk_size` | `int` | Size of chunks to generate at a time. |

**Returns:** A generator that yields audio chunks as they're produced.

Sources: [tortoise/api_fast.py:311-420]())

## Common Usage Patterns

### Basic Usage

```python
from tortoise.api import TextToSpeech

# Initialize with default settings
tts = TextToSpeech()

# Generate speech with a preset
audio = tts.tts_with_preset("Hello, world!", preset='fast')
```

### Voice Cloning

```python
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio

# Load reference voice samples
voice_samples = [
    load_audio("sample1.wav", 22050),
    load_audio("sample2.wav", 22050)
]

# Generate speech with the cloned voice
tts = TextToSpeech()
audio = tts.tts("This is my cloned voice.", voice_samples=voice_samples)
```

### Optimized Performance

```python
from tortoise.api import TextToSpeech

# Initialize with performance optimizations
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)

# Generate speech (much faster)
audio = tts.tts_with_preset("This is generated quickly.", preset='fast')
```

### Streaming Generation

```python
from tortoise.api_fast import TextToSpeech

# Initialize the optimized API
tts = TextToSpeech()

# Stream audio chunks
for audio_chunk in tts.tts_stream("This is streaming audio."):
    # Process each chunk (e.g., play it in real-time)
    process_audio_chunk(audio_chunk)
```

Sources: [tortoise/README.md:173-211]())

## Performance Optimization

Tortoise TTS provides several performance optimization options:

```mermaid
graph TD
    subgraph "Optimization Techniques"
        DS["DeepSpeed Integration"] -->|"Model Parallelism"| Performance["Performance Improvement"]
        KV["KV Cache"] -->|"Reduced Computation"| Performance
        FP16["Half Precision (float16)"] -->|"Reduced Memory Usage"| Performance
        Batching["Batch Processing"] -->|"Pipeline Efficiency"| Performance
    end
    
    subgraph "Memory Requirements"
        UltraFast["ultra_fast preset<br>~4GB VRAM"]
        Fast["fast preset<br>~8GB VRAM"]
        Standard["standard preset<br>~10GB VRAM"]
        HighQuality["high_quality preset<br>~12GB+ VRAM"]
    end
    
    Performance -->|"Enables Lower Hardware Requirements"| MemReduction["Memory Reduction"]
    MemReduction --> UltraFast
```

| Technique | Effect | Usage |
|-----------|--------|-------|
| DeepSpeed | Enables model parallelism for faster inference | `use_deepspeed=True` |
| KV Caching | Caches key-value pairs in transformer | `kv_cache=True` |
| Half-Precision | Runs model in float16 | `half=True` |

Combined optimization can significantly reduce memory usage and improve speed:

```python
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
```

Sources: [tortoise/api.py:147-172](), [tortoise/README.md:188-196]())

## Model Loading and Management

Tortoise automatically downloads model weights to `~/.cache/tortoise/models` by default, which can be customized:

```python
tts = TextToSpeech(models_dir="/path/to/models")
```

The following models are loaded:
- `autoregressive.pth`: Autoregressive model for initial token generation
- `diffusion_decoder.pth`: Diffusion model for spectrogram refinement
- `vocoder.pth`: UnivNet vocoder for converting spectrograms to audio
- `clvp2.pth`: CLVP model for candidate scoring
- `cvvp.pth`: CVVP model (loaded only when needed)
- `classifier.pth`: Used for audio classification
- `rlg_auto.pth` and `rlg_diffuser.pth`: Random latent generators for voice generation without samples

Sources: [tortoise/api.py:29-40](), [tortoise/api.py:211-244]())

---

# Page: Standard API

# Standard API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tortoise/api.py](tortoise/api.py)

</details>



The Standard API is the primary interface for using Tortoise TTS programmatically. This document covers the main `TextToSpeech` class defined in `tortoise/api.py`, which serves as the core entry point for generating speech from text with Tortoise TTS. For information about the optimized version of the API, see [Optimized API](#4.2), and for streaming capabilities, see [Streaming TTS](#4.3).

## Class Overview

The `TextToSpeech` class encapsulates all functionality needed to convert text to speech, including loading and managing the underlying models, processing text input, and generating audio output.

```mermaid
classDiagram
    class TextToSpeech {
        +autoregressive: UnifiedVoice
        +diffusion: DiffusionTts
        +clvp: CLVP
        +cvvp: CVVP
        +vocoder: UnivNetGenerator
        +tokenizer: VoiceBpeTokenizer
        +autoregressive_batch_size: int
        +enable_redaction: bool
        +device: torch.device
        +half: bool
        +__init__(autoregressive_batch_size, models_dir, enable_redaction, kv_cache, use_deepspeed, half, device)
        +temporary_cuda(model)
        +load_cvvp()
        +get_conditioning_latents(voice_samples, return_mels)
        +get_random_conditioning_latents()
        +tts_with_preset(text, preset, **kwargs)
        +tts(text, voice_samples, conditioning_latents, k, verbose, ...)
        +deterministic_state(seed)
    }
```

Sources: [tortoise/api.py:174-597]()

## Core Models

The `TextToSpeech` class loads and manages several neural network models that work together to produce high-quality speech:

```mermaid
graph TD
    subgraph "TextToSpeech API Models"
        AR["autoregressive (UnifiedVoice)"] -->|"generates mel codes"| DM
        DM["diffusion (DiffusionTts)"] -->|"generates spectrogram"| VOC
        VOC["vocoder (UnivNetGenerator)"] -->|"generates waveform"| AUDIO["Audio Output"]
        
        CLVP["clvp (CLVP)"] -->|"selects best candidates"| AR
        CVVP["cvvp (CVVP)"] -.->|"optional voice matching"| AR
        
        TOK["tokenizer (VoiceBpeTokenizer)"] -->|"processes text"| AR
    end
```

Sources: [tortoise/api.py:217-244]()

## Initialization

When initializing the `TextToSpeech` class, several important parameters can be configured:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `autoregressive_batch_size` | int | auto-detected | Number of samples to generate per batch |
| `models_dir` | str | `~/.cache/tortoise/models` | Directory where model weights are stored |
| `enable_redaction` | bool | `True` | When true, text enclosed in brackets is redacted |
| `kv_cache` | bool | `False` | Enables key-value caching for faster inference |
| `use_deepspeed` | bool | `False` | Enables DeepSpeed for optimization |
| `half` | bool | `False` | Uses half-precision for reduced memory usage |
| `device` | str | auto-detected | Device to use when running the model |

Sources: [tortoise/api.py:179-204]()

## Generation Pipeline

The speech generation process in Tortoise TTS follows a multi-stage pipeline:

```mermaid
graph TD
    TEXT["Text Input"] -->|"tokenize"| TOKENS["Text Tokens"]
    
    subgraph "Voice Conditioning"
        VOICE["Voice Samples"] -->|"format_conditioning"| VCOND["Voice MEL Features"]
        VCOND --> AUTOLAT["Autoregressive Latent"]
        VOICE -->|"resample & convert"| DIFFLAT["Diffusion Latent"]
        AUTOLAT --> CONDS["Conditioning Latents"]
        DIFFLAT --> CONDS
    end
    
    subgraph "Generation Process"
        TOKENS --> AR["Autoregressive Model"]
        CONDS --> AR
        AR -->|"generate multiple samples"| CODES["MEL Code Samples"]
        CODES --> SELECT["CLVP/CVVP Selection"]
        SELECT -->|"select top k"| BEST["Best Code Samples"]
        BEST --> DIFF["Diffusion Model"]
        CONDS --> DIFF
        DIFF -->|"transform to spectrogram"| MEL["MEL Spectrogram"]
        MEL --> VOCODER["Vocoder"]
        VOCODER -->|"convert to waveform"| WAV["Audio Output"]
    end
```

Sources: [tortoise/api.py:334-597]()

## Core Methods

### tts_with_preset

The `tts_with_preset` method provides a convenient way to generate speech with predefined parameter sets:

```python
def tts_with_preset(self, text, preset='fast', **kwargs)
```

Available presets:

| Preset | Description | AutoReg Samples | Diffusion Iterations |
|--------|-------------|-----------------|----------------------|
| `'ultra_fast'` | Fastest generation, lower quality | 16 | 30 |
| `'fast'` | Good balance for mass inference | 96 | 80 |
| `'standard'` | Very good quality | 256 | 200 |
| `'high_quality'` | Best quality, but slower | 256 | 400 |

Sources: [tortoise/api.py:311-332]()

### tts

The `tts` method is the core function for text-to-speech generation:

```python
def tts(self, text, voice_samples=None, conditioning_latents=None, k=1, verbose=True, ...)
```

This method accepts numerous parameters grouped into categories:

#### Basic Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `text` | str | Text to be spoken |
| `voice_samples` | list | List of 2+ reference clips for voice cloning |
| `conditioning_latents` | tuple | Can be provided instead of voice_samples |
| `k` | int | Number of returned clips (best ones selected) |
| `verbose` | bool | Whether to print progress messages |

#### Autoregressive Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_autoregressive_samples` | int | 512 | Number of samples from autoregressive model |
| `temperature` | float | 0.8 | Softmax temperature |
| `length_penalty` | float | 1.0 | Penalty for longer outputs |
| `repetition_penalty` | float | 2.0 | Prevents repetition |
| `top_p` | float | 0.8 | Nucleus sampling parameter |
| `max_mel_tokens` | int | 500 | Maximum output length |

#### Diffusion Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `diffusion_iterations` | int | 100 | Number of diffusion steps |
| `cond_free` | bool | True | Whether to use conditioning-free diffusion |
| `cond_free_k` | float | 2.0 | Conditioning-free strength parameter |
| `diffusion_temperature` | float | 1.0 | Controls noise variance |

Sources: [tortoise/api.py:334-387]()

### get_conditioning_latents

This method extracts voice characteristics from reference audio samples:

```python
def get_conditioning_latents(self, voice_samples, return_mels=False)
```

It processes the provided voice samples through the autoregressive and diffusion models to create conditioning latents that capture the voice's characteristics.

Sources: [tortoise/api.py:258-299]()

## Voice Cloning Process

Tortoise TTS's voice cloning capability works by extracting conditioning latents from reference audio:

```mermaid
graph TD
    VS["Voice Samples"] -->|"format_conditioning"| AC["Auto Conditioning"]
    VS -->|"resample to 24kHz"| RS["Resampled Samples"]
    RS -->|"wav_to_univnet_mel"| MEL["MEL Spectrograms"]
    
    AC -->|"autoregressive.get_conditioning"| AL["Autoregressive Latent"]
    MEL -->|"diffusion.get_conditioning"| DL["Diffusion Latent"]
    
    AL --> CL["Conditioning Latents Tuple"]
    DL --> CL
```

Sources: [tortoise/api.py:258-299]()

## Usage Examples

### Basic Usage with Preset

```python
from tortoise.api import TextToSpeech

# Initialize TTS system
tts = TextToSpeech()

# Generate speech with preset
speech = tts.tts_with_preset("Hello world, this is Tortoise TTS!", preset="standard")

# Save output
from scipy.io.wavfile import write as write_wav
write_wav("output.wav", 24000, speech.cpu().numpy())
```

### Voice Cloning Example

```python
import torchaudio
from tortoise.api import TextToSpeech

# Initialize TTS system
tts = TextToSpeech()

# Load voice samples (at least 2 recommended)
voice_samples = []
for sample_path in ["sample1.wav", "sample2.wav"]:
    wave, sr = torchaudio.load(sample_path)
    if sr != 22050:
        wave = torchaudio.functional.resample(wave, sr, 22050)
    voice_samples.append(wave)

# Generate speech with cloned voice
speech = tts.tts("This is speech in the style of the reference voice.", voice_samples=voice_samples)

# Save output
from scipy.io.wavfile import write as write_wav
write_wav("cloned_voice.wav", 24000, speech.cpu().numpy())
```

### Advanced Configuration

```python
from tortoise.api import TextToSpeech

# Initialize with custom configuration
tts = TextToSpeech(
    autoregressive_batch_size=8,  # Adjust based on GPU memory
    half=True,                    # Use half precision
    enable_redaction=False        # Disable redaction
)

# Generate speech with custom parameters
speech = tts.tts(
    "Customize generation parameters for specific needs.",
    num_autoregressive_samples=256,
    temperature=0.6,
    diffusion_iterations=150,
    cond_free_k=1.5
)
```

## Key Implementation Details

### Model Loading

The models are loaded lazily when needed and moved between CPU and GPU as required using the `temporary_cuda` context manager. This helps manage GPU memory efficiently.

Sources: [tortoise/api.py:245-249]()

### Deterministic Generation

For reproducible results, you can set a deterministic seed:

```python
speech, state = tts.tts("This will be reproducible.", return_deterministic_state=True)
# Later, reproduce exactly the same audio:
speech = tts.tts("This will be reproducible.", use_deterministic_seed=state[0])
```

Sources: [tortoise/api.py:598-609]()

### Redaction

When `enable_redaction` is True (default), text enclosed in brackets is automatically redacted from the spoken output but still rendered by the model. This can be useful for prompt engineering.

Sources: [tortoise/api.py:583-586]()

## Performance Considerations

- The `autoregressive_batch_size` parameter significantly affects memory usage and generation speed. The API attempts to pick a suitable default based on GPU memory.
- Using `half=True` reduces memory usage but may slightly reduce quality.
- Enabling `kv_cache=True` speeds up inference by caching key-value pairs in the transformer.
- For very long text, consider breaking it into smaller segments to avoid out-of-memory errors.

Sources: [tortoise/api.py:148-172]()

---

# Page: Optimized API

# Optimized API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tortoise/api_fast.py](tortoise/api_fast.py)
- [tortoise/models/hifigan_decoder.py](tortoise/models/hifigan_decoder.py)
- [tortoise/models/stream_generator.py](tortoise/models/stream_generator.py)
- [tortoise/read_fast.py](tortoise/read_fast.py)

</details>



## Introduction

The Optimized API provides a high-performance implementation of the Tortoise TTS system, allowing for faster inference while preserving voice quality. This document covers the implementation details, configuration options, and usage patterns for the optimized TextToSpeech API located in `api_fast.py`. The optimized API leverages various acceleration techniques including KV caching, DeepSpeed integration, and half-precision computation to significantly reduce inference time.

For information about the standard non-optimized API, see [Standard API](#4.1).

Sources: [tortoise/api_fast.py:173-195]()

## Optimization Features

The Optimized API implements three primary performance acceleration techniques:

1. **KV Caching**: Caches key-value pairs in the transformer attention mechanism to avoid redundant computation during autoregressive generation.
2. **DeepSpeed Integration**: Utilizes Microsoft's DeepSpeed library for model parallelism and optimization.
3. **Half-precision Inference**: Uses FP16 (half-precision floating point) to reduce memory consumption and increase computation speed.

```mermaid
flowchart LR
    subgraph "Optimization Techniques"
        KV["KV Cache"] --> |"Speeds up<br>autoregressive<br>inference"| Performance
        DS["DeepSpeed"] --> |"Enables model<br>parallelism"| Performance
        HP["Half Precision<br>(FP16)"] --> |"Reduces memory<br>requirements"| Performance
    end
    
    subgraph "Memory Usage"
        Performance --> |"Reduces"| VRAM["VRAM Consumption"]
        Performance --> |"Improves"| Speed["Inference Speed"]
    end
    
    User --> |"Configures"| API["TextToSpeech API"]
    API --> |"Enables"| KV
    API --> |"Enables"| DS
    API --> |"Enables"| HP
```

Sources: [tortoise/api_fast.py:173-195](), [tortoise/read_fast.py:25-27]()

## API Initialization

To use the Optimized API, you need to initialize the `TextToSpeech` class with the desired optimization parameters:

```python
from tortoise.api_fast import TextToSpeech

# Initialize with all optimizations enabled
tts = TextToSpeech(
    autoregressive_batch_size=None,  # Auto-selects based on GPU memory
    enable_redaction=True,           # Redact text in brackets
    kv_cache=True,                   # Enable KV caching
    use_deepspeed=True,              # Enable DeepSpeed
    half=True                        # Enable half-precision
)
```

The API automatically selects appropriate batch sizes based on available GPU memory using the `pick_best_batch_size_for_gpu()` function.

Sources: [tortoise/api_fast.py:147-171](), [tortoise/api_fast.py:173-195]()

## Generation Presets

The Optimized API provides predefined generation presets that balance quality and speed. These presets configure the number of autoregressive samples and diffusion iterations to achieve different performance targets:

| Preset | Description | Autoregressive Samples | Diffusion Iterations | Use Case |
|--------|-------------|------------------------|----------------------|----------|
| `ultra_fast` | Fastest inference with lowest quality | 1 | 10 | Testing, draft generation |
| `fast` | Good balance of speed and quality | 32 | 50 | Batch processing, faster generation |
| `standard` | Very good quality with moderate speed | 256 | 200 | Production use, good quality |
| `high_quality` | Best quality with slowest speed | 256 | 400 | When quality is paramount |

To use a preset:

```python
# Generate speech using the fast preset
audio = tts.tts_with_preset(
    "Your text to synthesize goes here.",
    preset="fast",
    voice_samples=voice_samples
)
```

Sources: [tortoise/api_fast.py:261-283]()

## TTS Implementation

The API provides several TTS methods:

1. `tts_with_preset`: Uses predefined presets for common quality/speed tradeoffs
2. `tts`: The core TTS implementation with full parameter control 
3. `tts_stream`: A streaming implementation for real-time audio generation

### Core Generation Pipeline

```mermaid
flowchart TD
    subgraph "TTS Generation Pipeline"
        Text["Input Text"] --> Tokenize["Tokenize Text"]
        Tokenize --> AR["Autoregressive Model<br>(Generate mel codes)"]
        Voice["Voice Samples"] --> Cond["Extract Voice<br>Conditioning"]
        Cond --> AR
        AR --> Vocoder["HiFiGAN Vocoder"]
        Vocoder --> Audio["Output Audio<br>Waveform"]
    end
    
    subgraph "Optimization Points"
        KV["KV Cache"] --> |"Optimizes"| AR
        DP["DeepSpeed"] --> |"Accelerates"| AR
        HP["Half Precision"] --> |"Reduces memory<br>in both models"| AR
        HP --> |"Reduces memory"| Vocoder
    end
```

Sources: [tortoise/api_fast.py:421-503](), [tortoise/models/hifigan_decoder.py:159-293]()

## Streaming Generation

One key feature of the Optimized API is support for real-time streaming audio generation using the `tts_stream` method. This allows audio to be generated and played incrementally, reducing perceived latency for users.

### How Streaming Works

The streaming implementation leverages a modified version of HuggingFace's generation utilities to produce audio chunks that can be played while the rest of the audio is still being generated:

```mermaid
flowchart LR
    subgraph "Streaming Generation"
        Text["Input Text"] --> AR["Autoregressive<br>Generation"]
        AR -->|"Generate<br>incrementally"| Codes["Mel Codes"]
        Codes -->|"Process<br>in chunks"| HiFi["HiFiGAN<br>Vocoder"]
        HiFi -->|"Yield audio<br>chunks"| Audio["Audio Chunks"]
        Audio -->|"Play while<br>generating"| User["User"]
    end
    
    subgraph "Chunk Handling"
        Chunk1["First Chunk"] -->|"Generate"| Play1["Play"]
        Play1 -->|"While playing"| Chunk2["Next Chunk"]
        Chunk2 -->|"Generate"| Play2["Play"]
        Play2 -->|"While playing"| ChunkN["..."]
    end
```

The streaming process:
1. Generates mel codes through the autoregressive model
2. Processes them in chunks (default size: 40)
3. Handles chunk overlaps to ensure smooth transitions
4. Yields audio chunks as they're ready

Sources: [tortoise/api_fast.py:284-309](), [tortoise/api_fast.py:311-420](), [tortoise/models/stream_generator.py:722-1000]()

## Voice Conditioning

The Optimized API uses the same voice conditioning system as the standard API, allowing it to clone voices from reference audio:

```mermaid
flowchart TD
    subgraph "Voice Conditioning System"
        Voice["Voice Samples"] --> Format["Format Conditioning<br>Audio"]
        Format --> Extract["Extract Conditioning<br>Latents"]
        Extract --> Latents["Voice Conditioning<br>Latents"]
        Latents --> |"Conditions"| AR["Autoregressive<br>Generation"]
    end
    
    subgraph "Alternative: Random Voice"
        Random["Random Latent<br>Generator"] --> |"If no voice<br>provided"| RLatents["Random Voice<br>Latents"]
        RLatents --> |"Conditions"| AR
    end
```

Voice conditioning functions:
- `get_conditioning_latents`: Extracts voice characteristics from reference audio samples
- `get_random_conditioning_latents`: Generates random voice characteristics when no reference is provided

Sources: [tortoise/api_fast.py:230-259]()

## Command-Line Integration

The Optimized API is used by the `read_fast.py` script, which provides a command-line interface for generating speech from text files:

```mermaid
flowchart LR
    subgraph "read_fast.py CLI"
        TextFile["Text File"] --> |"Load"| Text["Text Content"]
        Text --> |"Split into<br>chunks"| Chunks["Text Chunks"]
        VoiceDir["Voice Directory"] --> |"Load"| Voices["Voice Samples"]
        
        Chunks --> |"Process<br>each chunk"| TTS["TextToSpeech API"]
        Voices --> |"Voice<br>conditioning"| TTS
        
        OptArgs["Optimization Arguments<br>--use_deepspeed<br>--kv_cache<br>--half"] --> |"Configure"| TTS
        
        TTS --> |"Generate"| AudioChunks["Audio Chunks"]
        AudioChunks --> |"Concatenate"| FinalAudio["Final Audio"]
    end
```

To use the optimized API via command line:

```bash
python tortoise/read_fast.py \
    --textfile your_text.txt \
    --voice lj \
    --preset fast \
    --use_deepspeed True \
    --kv_cache True \
    --half True
```

Sources: [tortoise/read_fast.py:13-77]()

## Performance Considerations

### GPU Memory Requirements

The Optimized API attempts to select an optimal batch size based on available GPU memory:

| Available GPU Memory | Recommended Batch Size |
|----------------------|------------------------|
| > 14GB               | 16                     |
| > 10GB               | 8                      |
| > 7GB                | 4                      |
| < 7GB                | 1                      |

### Optimization Tradeoffs

Each optimization has specific tradeoffs:

1. **KV Caching**:
   - Pros: Significantly faster inference for autoregressive generation
   - Cons: Uses additional memory to store cached key-values

2. **DeepSpeed**:
   - Pros: Enables better parallelism and optimization
   - Cons: Additional dependency, may not be compatible with all devices (e.g., not available on MPS/Apple Silicon)

3. **Half-precision**:
   - Pros: Reduces memory consumption, potentially faster on GPUs with good FP16 support
   - Cons: Potentially reduced numerical precision

Sources: [tortoise/api_fast.py:147-171]()

## Example Usage

### Basic TTS with Optimization

```python
from tortoise.api_fast import TextToSpeech
from tortoise.utils.audio import load_audio

# Initialize with optimizations
tts = TextToSpeech(kv_cache=True, use_deepspeed=True, half=True)

# Load voice samples
voice_sample = load_audio("path/to/voice.wav", 24000)
voice_samples = [voice_sample]

# Generate speech with the fast preset
audio = tts.tts_with_preset(
    "This is an example of the optimized Tortoise TTS API.",
    voice_samples=voice_samples,
    preset="fast"
)

# Save the audio
import torchaudio
torchaudio.save("output.wav", audio.cpu(), 24000)
```

### Streaming TTS Example

```python
from tortoise.api_fast import TextToSpeech
from tortoise.utils.audio import load_audio
import sounddevice as sd

# Initialize
tts = TextToSpeech(kv_cache=True, half=True)

# Load voice samples
voice_samples = [load_audio("path/to/voice.wav", 24000)]

# Stream generation
stream_output = tts.tts_stream(
    "This is a streaming example of the optimized Tortoise TTS API.",
    voice_samples=voice_samples,
    stream_chunk_size=20  # Smaller chunks for lower latency
)

# Process stream chunks as they're generated
for audio_chunk in stream_output:
    # Play chunk or process it (in a real application)
    sd.play(audio_chunk.cpu().numpy(), 24000)
    sd.wait()
```

Sources: [tortoise/api_fast.py:311-420](), [tortoise/api_fast.py:421-503]()

## Relation to Other System Components

The Optimized API fits into the broader Tortoise TTS architecture as follows:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line<br>Interfaces"]
        Python["Python API<br>Interfaces"]
    end
    
    subgraph "API Layer"
        Standard["Standard API<br>(api.py)"] 
        Optimized["Optimized API<br>(api_fast.py)"]
        Stream["Streaming API<br>(tts_stream)"]
    end
    
    subgraph "Core Models"
        AR["Autoregressive Model<br>(UnifiedVoice)"]
        Vocoder["HiFiGAN Vocoder"]
    end
    
    subgraph "Support Components"
        Tokenizer["VoiceBpeTokenizer"]
        Format["Audio Formatting"]
    end
    
    CLI --> |"read_fast.py"| Optimized
    CLI --> |"read.py"| Standard
    Python --> Standard
    Python --> Optimized
    
    Optimized --> AR
    Optimized --> Vocoder
    Optimized --> Stream
    
    Optimized --> Tokenizer
    Optimized --> Format
```

Sources: [tortoise/api_fast.py:173-195](), [tortoise/models/hifigan_decoder.py:159-293]()

## Conclusion

The Optimized API provides a high-performance alternative to the standard Tortoise TTS API, implementing various acceleration techniques that make inference significantly faster. By leveraging KV caching, DeepSpeed, and half-precision computation, it enables more efficient voice generation while preserving most of the quality. The API also offers preset configurations for different quality-speed tradeoffs and supports streaming generation for real-time applications.

For applications requiring the lowest possible latency or handling large volumes of text, the Optimized API is the recommended interface to the Tortoise TTS system.

---

# Page: Streaming TTS

# Streaming TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)
- [tortoise/api_fast.py](tortoise/api_fast.py)
- [tortoise/models/hifigan_decoder.py](tortoise/models/hifigan_decoder.py)
- [tortoise/models/stream_generator.py](tortoise/models/stream_generator.py)
- [tortoise/read_fast.py](tortoise/read_fast.py)
- [tortoise/tts_stream.py](tortoise/tts_stream.py)

</details>



## Purpose and Scope

This document details Tortoise TTS's streaming capabilities, which allow for real-time audio generation and playback before the full speech synthesis is complete. Streaming TTS is particularly useful for generating long audio content where you want to begin playback before the entire audio is synthesized, creating a more responsive user experience and reducing perceived latency.

For information about the standard non-streaming API, see [Standard API](#4.1). For optimized inference, see [Optimized API](#4.2).

## Overview of Streaming TTS

Streaming TTS in Tortoise enables chunk-by-chunk generation and processing of audio, allowing each segment to be played as soon as it's ready rather than waiting for the entire audio clip to be generated. This creates a more interactive experience similar to human conversation or audio streaming services.

```mermaid
flowchart LR
    subgraph "Input Processing"
        Text["Input Text"] --> TextTokenizer["Tokenizer"]
        Voice["Voice Samples"] --> VoiceProcessor["Voice Processor"]
    end
    
    subgraph "Generation Pipeline"
        TextTokenizer --> ARModel["Autoregressive Model"]
        VoiceProcessor --> ARModel
        ARModel --> |"Mel Codes (chunks)"| HiFiGAN["HiFiGAN Vocoder"]
        HiFiGAN --> |"Audio Chunks"| AudioQueue["Audio Queue"]
    end
    
    subgraph "Playback"
        AudioQueue --> |"Concurrent Process"| AudioPlayback["Audio Playback"]
    end
    
    style Input fill:none,stroke:black
    style Generation fill:none,stroke:black
    style Playback fill:none,stroke:black
```

Sources: [tortoise/api_fast.py:311-420](), [tortoise/tts_stream.py:12-85]()

## Streaming TTS Architecture

Tortoise's streaming TTS implementation consists of three main components:

1. **Text processing and autoregressive generation**: Converts text to mel codes incrementally
2. **Audio synthesis**: Transforms mel codes to audio chunks with the HiFiGAN vocoder
3. **Chunk management**: Handles audio chunks with proper overlap and cross-fading

```mermaid
sequenceDiagram
    participant User as "User"
    participant TTS as "TextToSpeech"
    participant AR as "Autoregressive Model"
    participant HiFi as "HiFiGAN Vocoder"
    participant Player as "Audio Player"
    
    User->>TTS: tts_stream(text, voice_samples)
    activate TTS
    
    TTS->>AR: Tokenize text & initialize
    
    loop For each text segment
        AR->>AR: Generate mel codes incrementally
        AR->>HiFi: Send latent chunk
        HiFi->>TTS: Generate audio chunk
        TTS->>TTS: Process chunk crossfade/overlap
        TTS-->>User: yield audio chunk
        User->>Player: Queue chunk for playback
        Player->>Player: Play audio
    end
    
    deactivate TTS
```

Sources: [tortoise/api_fast.py:311-420](), [tortoise/models/stream_generator.py:722-1000]()

### Stream Generation Support

The streaming functionality is powered by a customized version of the Hugging Face Transformers `GenerationMixin` class. This extension adds support for incremental token generation using a new `sample_stream` method and introduces a `do_stream` configuration parameter.

```mermaid
classDiagram
    class GenerationMixin {
        +generate()
        +sample()
    }
    
    class NewGenerationMixin {
        +generate()
        +sample()
        +sample_stream()
    }
    
    class PreTrainedModel {
        +generate()
        +sample()
    }
    
    class StreamGenerationConfig {
        +do_stream: bool
    }
    
    GenerationMixin <|-- NewGenerationMixin
    PreTrainedModel -- NewGenerationMixin : patched with
    StreamGenerationConfig -- NewGenerationMixin : uses
```

Sources: [tortoise/models/stream_generator.py:37-42](), [tortoise/models/stream_generator.py:1003-1006]()

### Chunk Processing

A key component of streaming TTS is the chunk handling mechanism, which ensures smooth transitions between audio segments. This is achieved through:

1. Proper segment sizing for efficient processing
2. Overlap between chunks to avoid audible discontinuities
3. Cross-fading of overlapping regions

```mermaid
flowchart TB
    subgraph "Chunk Handling Process"
        direction LR
        Chunk1["Previous Chunk"] --> |"overlap"| Crossfade["Crossfade Region"]
        Chunk2["Current Chunk"] --> |"overlap"| Crossfade
        Crossfade --> BlendedChunk["Blended Output Chunk"]
        
        subgraph "Cross-fade Calculation"
            direction TB
            Prev["Previous Segment"] --> |"fadeout"| Mix["Mix"]
            Curr["Current Segment"] --> |"fadein"| Mix
            Mix --> Output["Smooth Transition"]
        end
    end
```

Sources: [tortoise/api_fast.py:285-308]()

## Using Streaming TTS

### Basic Usage

To use streaming TTS, you call the `tts_stream` method of the `TextToSpeech` class, which returns a generator that yields audio chunks as they are produced.

```python
# Initialize the TTS engine
tts = TextToSpeech()

# Load voice samples (or use random voice with conditioning_latents=None)
voice_samples = load_voices(["voice_name"])

# Create a generator for streaming audio chunks
audio_generator = tts.tts_stream("Text to be spoken", voice_samples=voice_samples)

# Process each audio chunk as it becomes available
for audio_chunk in audio_generator:
    # Do something with the audio chunk (play, save, process, etc.)
    play_audio(audio_chunk)
```

Sources: [tortoise/api_fast.py:311-320](), [tortoise/tts_stream.py:80-83]()

### Using with Audio Playback

A common pattern is to set up a queue and a separate thread for audio playback:

```python
import queue
import threading
import sounddevice as sd

# Create an audio queue
audio_queue = queue.Queue()

# Define playback function
def play_audio(audio_queue):
    while True:
        chunk = audio_queue.get()
        if chunk is None:  # End signal
            break
        sd.play(chunk.cpu().numpy(), samplerate=24000)
        sd.wait()

# Start playback thread
playback_thread = threading.Thread(target=play_audio, args=(audio_queue,))
playback_thread.start()

# Generate and enqueue audio chunks
for wav_chunk in tts.tts_stream(text, voice_samples=voice_samples):
    audio_queue.put(wav_chunk)

# Signal end of audio
audio_queue.put(None)
playback_thread.join()
```

Sources: [tortoise/tts_stream.py:14-20](), [tortoise/tts_stream.py:60-85]()

## API Reference

### tts_stream Method

The `tts_stream` method is the main entry point for streaming TTS:

```python
def tts_stream(self, text, voice_samples=None, conditioning_latents=None, k=1, 
               verbose=True, use_deterministic_seed=None,
               return_deterministic_state=False, overlap_wav_len=1024, 
               stream_chunk_size=40,
               # autoregressive generation parameters
               num_autoregressive_samples=512, temperature=.8, length_penalty=1, 
               repetition_penalty=2.0, top_p=.8, max_mel_tokens=500,
               # CVVP parameters
               cvvp_amount=.0,
               # diffusion generation parameters
               diffusion_iterations=100, cond_free=True, cond_free_k=2, 
               diffusion_temperature=1.0,
               **hf_generate_kwargs):
    # implementation details...
```

Key parameters specific to streaming:

| Parameter | Type | Description |
|-----------|------|-------------|
| `overlap_wav_len` | int | Length of the overlap region between consecutive audio chunks for smooth transitions (default: 1024) |
| `stream_chunk_size` | int | Number of tokens to generate before yielding a chunk (default: 40) |

Other parameters are similar to those in the standard `tts` method.

Sources: [tortoise/api_fast.py:311-356]()

### Presets for Streaming

You can use the `tts_with_preset` method with streaming as well, which provides convenient quality/speed tradeoffs:

```python
# Use a preset with streaming
for audio_chunk in tts.tts_with_preset(text, preset='fast'):
    # Process each chunk
    process_audio(audio_chunk)
```

Available presets:

| Preset | Description | AR Samples | Diffusion Iterations |
|--------|-------------|------------|----------------------|
| `ultra_fast` | Fastest generation, lowest quality | 1 | 10 |
| `fast` | Good speed/quality balance | 32 | 50 |
| `standard` | High quality, moderate speed | 256 | 200 |
| `high_quality` | Best quality, slowest | 256 | 400 |

Sources: [tortoise/api_fast.py:261-283](), [tortoise/api_fast.py:274-278]()

## Implementation Details

### Stream Generator

Tortoise uses a customized version of the Hugging Face Transformers generation pipeline to enable streaming. The key addition is the `sample_stream` method which yields tokens and latent representations incrementally instead of returning the complete sequence at the end:

```mermaid
flowchart TD
    subgraph "Standard Generation"
        Text1["Input Text"] --> Process1["Complete Processing"]
        Process1 --> FullAudio["Complete Audio"]
    end
    
    subgraph "Streaming Generation"
        Text2["Input Text"] --> Token1["Generate Token 1"]
        Token1 --> |"yield"| AudioChunk1["Audio Chunk 1"]
        Token1 --> Token2["Generate Token 2"]
        Token2 --> |"yield"| AudioChunk2["Audio Chunk 2"]
        Token2 --> Token3["Generate Token 3"]
        Token3 --> |"yield"| AudioChunk3["Audio Chunk 3"]
        Token3 --> TokenN["..."]
    end
```

Sources: [tortoise/models/stream_generator.py:722-1000](), [tortoise/api_fast.py:394-420]()

### Handling Audio Chunks

The `handle_chunks` method manages the transitions between audio chunks:

```mermaid
flowchart LR
    subgraph "Audio Chunk Processing"
        wav_gen["New Audio"]
        wav_gen_prev["Previous Audio"]
        wav_overlap["Overlap Buffer"]
        
        wav_gen --> Extract["Extract Main Chunk"]
        Extract --> wav_chunk["Current Chunk"]
        
        wav_gen_prev --> |"position alignment"| Position["Position Calculation"]
        Position --> wav_chunk
        
        wav_overlap --> |"apply crossfade"| Crossfade["Apply Crossfade"]
        Crossfade --> wav_chunk
        
        wav_gen --> |"extract new overlap"| NewOverlap["New Overlap Buffer"]
        
        wav_chunk --> |"output"| Output["Final Chunk"]
        wav_gen --> |"store"| NewPrev["New Previous Audio"]
        NewOverlap --> |"store"| NextOverlap["Next Overlap Buffer"]
    end
```

Sources: [tortoise/api_fast.py:285-308]()

## Performance Considerations

### Memory Usage

Streaming TTS can help reduce peak memory usage compared to generating an entire long audio clip at once, as only a portion of the audio needs to be in memory at any given time.

### Latency and Responsiveness

While streaming improves perceived responsiveness, there is still initial latency before the first chunk is available. This depends on:

1. Size of the first buffer (controlled by `first_buffer`, default: 60)
2. Processing speed of your hardware
3. Model parameters like temperature and sampling settings

### Quality vs. Speed Tradeoffs

The same quality/speed tradeoffs that apply to regular TTS also apply to streaming:

| Consideration | Impact on Streaming |
|---------------|---------------------|
| Higher `stream_chunk_size` | Larger buffers, less frequent updates, potentially smoother audio |
| Lower `stream_chunk_size` | More frequent updates, potentially more responsive but may stutter |
| Higher `overlap_wav_len` | Smoother transitions, higher computational overhead |
| Using `half=True` | Reduced memory usage, faster processing with slight quality loss |
| Using `kv_cache=True` | Significantly faster generation, especially for long texts |

Sources: [tortoise/api_fast.py:394-420](), [tortoise/tts_stream.py:36-37]()

## Example Implementation: tts_stream.py

The `tts_stream.py` script provides a complete example of using streaming TTS with real-time playback:

```mermaid
flowchart TD
    subgraph "Main Thread"
        Text["Load Text"] --> Split["Split Text into Chunks"]
        Split --> Voice["Load Voice Samples"]
        Voice --> Generate["Generate Audio Stream"]
        Generate --> |"audio chunks"| Queue["Audio Queue"]
    end
    
    subgraph "Playback Thread"
        Queue --> |"dequeue"| Process["Process Audio Chunk"]
        Process --> Play["Play Audio"]
        Play --> |"loop"| Queue
    end
```

Key components:
1. Text loading and preprocessing
2. Voice sample loading
3. Queue setup for audio chunks
4. Separate thread for audio playback
5. Generation loop that produces and enqueues chunks

Sources: [tortoise/tts_stream.py:12-85]()

## Integration with Other Components

Streaming TTS relies on the same underlying models as regular TTS but uses them in an incremental fashion:

```mermaid
flowchart LR
    subgraph "TextToSpeech Class"
        TTS["TextToSpeech"]
        TTS --> tts["tts()"]
        TTS --> tts_stream["tts_stream()"]
        TTS --> tts_with_preset["tts_with_preset()"]
    end
    
    subgraph "Core Models"
        AR["Autoregressive Model"]
        HiFi["HiFiGAN Vocoder"]
    end
    
    tts --> AR
    tts_stream --> AR
    tts_with_preset --> |"calls"| tts
    tts_with_preset --> |"calls"| tts_stream
    
    AR --> HiFi
    
    subgraph "Stream Support"
        SG["stream_generator.py"]
        SG --> |"extends"| AR
    end
```

Sources: [tortoise/api_fast.py:173-504](), [tortoise/models/stream_generator.py:1003-1006]()

## Conclusion

Streaming TTS in Tortoise provides a powerful way to generate audio incrementally, enabling real-time applications and improved user experiences for long-form content. By understanding the architecture and API options, you can tailor the streaming behavior to your specific needs, balancing quality, responsiveness, and resource usage.

---

# Page: Voice System

# Voice System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/finetuned/lj/1.mp3](examples/finetuned/lj/1.mp3)
- [examples/finetuned/lj/2.mp3](examples/finetuned/lj/2.mp3)
- [examples/finetuned/lj/3.mp3](examples/finetuned/lj/3.mp3)
- [examples/finetuned/lj/4.mp3](examples/finetuned/lj/4.mp3)
- [tortoise/utils/audio.py](tortoise/utils/audio.py)

</details>



This document explains the voice system in Tortoise TTS, a core feature that enables the platform's multi-voice capabilities. It covers how voices are represented, stored, and used, as well as how to create custom voices and manipulate existing ones. For information about the high-level architecture, see [Tortoise TTS Overview](#1), and for details on the underlying autoregressive model, see [Autoregressive Model](#6.1).

## Voice System Overview

The Voice System is what allows Tortoise TTS to generate speech that mimics the characteristics of specified voices without requiring separate models for each voice. This is accomplished through voice conditioning, where reference audio samples are processed to extract voice characteristics that then guide the speech generation process.

```mermaid
graph TD
    subgraph "Voice System Components"
        VoiceInput["Voice Input"] --> |"can be"| BuiltIn["Built-in Voice"]
        VoiceInput --> |"can be"| CustomVoice["Custom Voice"]
        VoiceInput --> |"can be"| RandomVoice["Random Voice"]
        
        BuiltIn --> VoiceDir["Voice Directory"]
        CustomVoice --> AudioSamples["Audio Samples"]
        
        VoiceDir --> |"contains"| WavFiles["WAV Files"]
        VoiceDir --> |"contains"| Mp3Files["MP3 Files"]
        VoiceDir --> |"may contain"| PthFile["PTH File (cached latents)"]
        
        WavFiles --> VoiceProcess["Voice Processing"]
        Mp3Files --> VoiceProcess
        AudioSamples --> VoiceProcess
        PthFile --> |"skips processing"| CondLatents["Conditioning Latents"]
        
        VoiceProcess --> CondLatents
        RandomVoice --> |"generates"| RandomLatents["Random Latents"]
        
        CondLatents --> TTSPipeline["TTS Pipeline"]
        RandomLatents --> TTSPipeline
    end
```

Sources: [tortoise/utils/audio.py:89-148](). [README.md:1-39]().

## Voice Storage and Organization

Voices in Tortoise TTS are organized in a directory structure under the built-in voices directory. Each voice is represented by a subdirectory containing one or more WAV, MP3, or PTH files.

```mermaid
graph TD
    VoicesDir["BUILTIN_VOICES_DIR"] --> |"contains"| Voice1["voice1/"]
    VoicesDir --> |"contains"| Voice2["voice2/"]
    VoicesDir --> |"can contain"| CustomVoice["custom_voice/"]
    
    Voice1 --> |"contains"| AudioFile1["sample1.wav"]
    Voice1 --> |"contains"| AudioFile2["sample2.mp3"]
    Voice1 --> |"may contain"| LatentFile["voice1.pth"]
    
    CustomVoice --> |"contains"| CustomFile1["sample1.wav"]
    CustomVoice --> |"contains"| CustomFile2["sample2.mp3"]
    
    subgraph "Code Representation"
        GetVoices["get_voices()"] --> VoiceDict["Dictionary {voice_name: file_paths}"]
        LoadVoice["load_voice(voice_name)"] --> |"returns"| ReturnValue["(audio_samples, latents)"]
    end
```

Sources: [tortoise/utils/audio.py:13-13](), [tortoise/utils/audio.py:89-98]().

## Voice Representation and Processing

Voices in Tortoise TTS are represented internally as conditioning latents that capture the unique characteristics of a voice. These latents are used to guide both the autoregressive model and the diffusion model during speech generation.

```mermaid
graph LR
    subgraph "Voice Processing Pipeline"
        AudioInput["Audio Files"] --> LoadAudio["load_audio()"]
        LoadAudio --> AudioTensor["Audio Tensor"]
        AudioTensor --> AudioProcessing["Audio Processing"]
        AudioProcessing --> ConditioningEncoder["ConditioningEncoder"]
        ConditioningEncoder --> ConditioningLatents["Conditioning Latents"]
        
        ConditioningLatents --> |"conditions"| ARModel["UnifiedVoice Model"]
        ConditioningLatents --> |"conditions"| DiffModel["DiffusionTts Model"]
        
        Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> TokenIDs["Token IDs"]
        TokenIDs --> ARModel
        ARModel --> MelCodes["Mel Codes"]
        MelCodes --> DiffModel
        DiffModel --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["HiFiGAN Vocoder"]
        Vocoder --> Audio["Audio Output"]
    end
```

Sources: [tortoise/utils/audio.py:16-56](), [tortoise/utils/audio.py:104-124]().

## Using Voices

### Built-in Voices

Tortoise TTS comes with several built-in voices stored in the `voices` directory. To use a built-in voice:

```python
# Via Command Line
python tortoise/do_tts.py --text "Hello world" --voice <voice_name> --preset fast

# Via API
from tortoise.api import TextToSpeech
tts = TextToSpeech()
pcm_audio = tts.tts_with_preset("Hello world", voice="<voice_name>", preset="fast")
```

### Random Voice

You can generate speech with random voice characteristics by specifying "random" as the voice:

```python
# Via Command Line
python tortoise/do_tts.py --text "Hello world" --voice random --preset fast

# Via API
from tortoise.api import TextToSpeech
tts = TextToSpeech()
pcm_audio = tts.tts_with_preset("Hello world", voice="random", preset="fast")
```

### Custom Voices

You can create custom voices by providing audio samples of the target voice.

#### Using Raw Audio Samples

```python
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio

# Load voice samples
voice_samples = [
    load_audio("path/to/sample1.wav", 22050),
    load_audio("path/to/sample2.wav", 22050)
]

# Initialize TTS
tts = TextToSpeech()

# Generate speech with the custom voice
pcm_audio = tts.tts_with_preset("Hello world", voice_samples=voice_samples, preset="fast")
```

#### Creating a Custom Voice Directory

To create a reusable custom voice, create a directory under your voices directory with WAV or MP3 files:

```
tortoise/voices/my_custom_voice/
    sample1.wav
    sample2.mp3
```

Then use it like a built-in voice:

```python
pcm_audio = tts.tts_with_preset("Hello world", voice="my_custom_voice", preset="fast")
```

The first time a voice is used, a `.pth` file may be created in the voice directory to cache the processed voice data for faster loading in the future.

Sources: [README.md:137-146](), [tortoise/utils/audio.py:104-124]().

## Voice Manipulation

### Combining Multiple Voices

Tortoise TTS allows combining multiple voices to create a blended voice:

```python
# Using voice names
pcm_audio = tts.tts_with_preset("Hello world", voice=["voice1", "voice2"], preset="fast")

# Using raw samples
from tortoise.utils.audio import load_voices
voice_clips, _ = load_voices(["voice1", "voice2"])
pcm_audio = tts.tts_with_preset("Hello world", voice_samples=voice_clips, preset="fast")
```

Note that you can only combine voices of the same type (either all raw audio samples or all latent PTH files).

Sources: [tortoise/utils/audio.py:127-148]().

## Voice System API

The Voice System provides several key functions for working with voices:

| Function | Description |
|----------|-------------|
| `get_voices(extra_voice_dirs=[])` | Lists available voices in the built-in and extra directories |
| `load_audio(audiopath, sampling_rate)` | Loads an audio file and returns a tensor |
| `load_voice(voice, extra_voice_dirs=[])` | Loads a voice by name, returning either audio samples or latents |
| `load_voices(voices, extra_voice_dirs=[])` | Loads and optionally combines multiple voices |
| `save_pth(conds, save_path)` | Saves conditioning data to a PTH file |

### Voice Loading Process

```mermaid
graph TD
    VoiceName["Voice Name"] --> LoadVoice["load_voice()"]
    LoadVoice --> CheckRandom{"Is 'random'?"}
    CheckRandom -- "Yes" --> ReturnNull["Return None, None"]
    CheckRandom -- "No" --> GetVoices["get_voices()"]
    GetVoices --> FindVoice["Find voice paths"]
    FindVoice --> CheckPTH{"Is single .pth file?"}
    CheckPTH -- "Yes" --> LoadPTH["Load PTH file"]
    LoadPTH --> ReturnLatents["Return None, latents"]
    CheckPTH -- "No" --> LoadAudioFiles["Load audio files"]
    LoadAudioFiles --> CreatePTH{"Need to create PTH?"}
    CreatePTH -- "Yes" --> SaveLatents["Save audio as PTH"]
    SaveLatents --> ReturnSamples["Return samples, None"]
    CreatePTH -- "No" --> ReturnSamples
```

Sources: [tortoise/utils/audio.py:89-148](), [tortoise/utils/audio.py:29-56]().

## Technical Details

### Audio Loading

Voice audio samples are loaded using the `load_audio` function, which handles both WAV and MP3 formats. The function:

1. Loads the audio file
2. Converts it to a mono channel if necessary
3. Resamples it to the target sampling rate (usually 22050 Hz)
4. Normalizes the amplitude

```python
# Example of loading voice samples
from tortoise.utils.audio import load_audio
samples = load_audio("path/to/voice_sample.wav", 22050)
```

### Voice Latent Generation

The actual conditioning latents are generated through a two-step process:

1. Audio processing: The raw audio is processed to extract relevant features
2. Conditioning encoding: These features are encoded into latent vectors that capture the voice characteristics

The conditioning latents are then used to guide both the autoregressive model and the diffusion model to generate speech that mimics the target voice.

Sources: [tortoise/utils/audio.py:16-56]().

## Example: Complete Voice Usage Flow

```python
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio, load_voice, load_voices

# Initialize TTS
tts = TextToSpeech()

# 1. Using a built-in voice
pcm_audio = tts.tts_with_preset("Using a built-in voice", voice="random", preset="fast")

# 2. Using a custom voice from audio samples
voice_samples = [
    load_audio("path/to/sample1.wav", 22050),
    load_audio("path/to/sample2.wav", 22050)
]
pcm_audio = tts.tts_with_preset("Using custom voice samples", voice_samples=voice_samples, preset="fast")

# 3. Loading a voice by name
voice_clips, voice_latents = load_voice("my_custom_voice")
if voice_clips is not None:
    pcm_audio = tts.tts_with_preset("Using loaded voice clips", voice_samples=voice_clips, preset="fast")
elif voice_latents is not None:
    # The API handles latents internally
    pcm_audio = tts.tts_with_preset("Using loaded voice latents", voice="my_custom_voice", preset="fast")

# 4. Combining multiple voices
voice_clips, voice_latents = load_voices(["voice1", "voice2"])
if voice_clips is not None:
    pcm_audio = tts.tts_with_preset("Using combined voices", voice_samples=voice_clips, preset="fast")
```

Sources: [README.md:177-211](), [tortoise/utils/audio.py:89-148]().

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tortoise/api.py](tortoise/api.py)
- [tortoise/get_conditioning_latents.py](tortoise/get_conditioning_latents.py)
- [tortoise/models/autoregressive.py](tortoise/models/autoregressive.py)
- [tortoise/models/diffusion_decoder.py](tortoise/models/diffusion_decoder.py)
- [tortoise/models/random_latent_generator.py](tortoise/models/random_latent_generator.py)
- [tortoise/utils/diffusion.py](tortoise/utils/diffusion.py)
- [tortoise/utils/wav2vec_alignment.py](tortoise/utils/wav2vec_alignment.py)

</details>



This document provides a comprehensive overview of the Tortoise TTS system architecture, detailing the core components and their interactions. For usage information, see [Tortoise TTS Overview](#1), and for specific APIs, see [API Reference](#4).

Tortoise TTS employs a multi-stage pipeline architecture that transforms text into high-quality, natural-sounding speech with the ability to clone voices from short audio samples. The system achieves this through a sophisticated combination of autoregressive modeling, diffusion-based decoding, and vocoding.

## Core Components Overview

```mermaid
graph TD
    subgraph "Primary Pipeline"
        Text["Text Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> ARModel["Autoregressive Model<br>(UnifiedVoice)"]
        ARModel --> DiffModel["Diffusion Model<br>(DiffusionTts)"]
        DiffModel --> Vocoder["Vocoder<br>(UnivNetGenerator)"]
        Vocoder --> Audio["Audio Output"]
    end

    subgraph "Conditioning System"
        VoiceSamples["Voice Samples"] --> CondEnc["Conditioning Encoder"]
        CondEnc --> CondLatents["Conditioning Latents"]
        CondLatents --> ARModel
        CondLatents --> DiffModel
    end

    subgraph "Selection & Refinement"
        ARModel --> |"Multiple Samples"| CLVP["CLVP/CVVP<br>Selection Models"]
        CLVP --> |"Best Candidate"| DiffModel
    end
```

Sources: [tortoise/api.py:174-597](), [tortoise/models/autoregressive.py:293-565](), [tortoise/models/diffusion_decoder.py:134-322]()

## System Components in Detail

### TextToSpeech Class

The `TextToSpeech` class serves as the primary entry point and orchestrator for the entire TTS pipeline. It manages the loading of models, processing of inputs, and coordination of the generation process.

```mermaid
classDiagram
    class TextToSpeech {
        +autoregressive: UnifiedVoice
        +diffusion: DiffusionTts
        +vocoder: UnivNetGenerator
        +clvp: CLVP
        +cvvp: CVVP
        +tokenizer: VoiceBpeTokenizer
        +get_conditioning_latents()
        +tts()
        +tts_with_preset()
    }
```

Sources: [tortoise/api.py:174-259](), [tortoise/api.py:334-597]()

### Model Architecture

The three primary models work in sequence to generate high-quality speech:

```mermaid
graph LR
    subgraph "1. Autoregressive Model (UnifiedVoice)"
        AR1["Text + Voice Conditioning"] --> AR2["Transformer Architecture"] 
        AR2 --> AR3["Discrete Mel Codes"]
    end
    
    subgraph "2. Diffusion Model (DiffusionTts)"
        Diff1["Mel Codes + Conditioning"] --> Diff2["Diffusion Process"] 
        Diff2 --> Diff3["Mel Spectrogram"]
    end
    
    subgraph "3. Vocoder (UnivNetGenerator)"
        Voc1["Mel Spectrogram"] --> Voc2["Neural Vocoder"] 
        Voc2 --> Voc3["Audio Waveform"]
    end
    
    AR3 --> Diff1
    Diff3 --> Voc1
```

Sources: [tortoise/api.py:334-373](), [tortoise/models/autoregressive.py:293-397](), [tortoise/models/diffusion_decoder.py:134-202]()

#### Autoregressive Model (UnifiedVoice)

The autoregressive model is a transformer-based architecture that generates discrete mel-spectrogram tokens from text input, conditioned on voice characteristics:

```mermaid
graph TD
    subgraph "UnifiedVoice"
        Text["Text Tokens"] --> Embed["Text Embedding"]
        Voice["Voice Conditioning"] --> CondEmbed["Conditioning Embedding"]
        
        Embed --> Transformer["GPT-2 Transformer<br>(30 layers)"]
        CondEmbed --> Transformer
        
        Transformer --> MelCodes["Mel Code Sequence"]
    end
```

Key features:
- GPT-2 based architecture with specialized adaptations for speech
- KV-cache support for faster inference
- DeepSpeed integration for model parallelism
- Support for both discrete token and latent conditioning

Sources: [tortoise/models/autoregressive.py:293-408](), [tortoise/models/autoregressive.py:534-563]()

#### Diffusion Model (DiffusionTts)

The diffusion model refines the discrete mel codes into a continuous mel spectrogram through an iterative denoising process:

```mermaid
graph TD
    subgraph "DiffusionTts"
        MelCodes["Mel Codes"] --> CodeEmbed["Code Embedding"]
        VoiceCond["Voice Conditioning"] --> LatentCond["Latent Conditioning"]
        
        CodeEmbed --> Integration["Conditioning Integration"]
        LatentCond --> Integration
        
        Integration --> DiffLayers["Diffusion Layers"]
        DiffLayers --> |"Iterative Denoising"| MelSpec["Mel Spectrogram"]
    end
```

Key features:
- Gaussian diffusion process with customizable diffusion steps
- Conditioning-free guidance for improved quality
- Specialized attention blocks for handling sequential data
- Support for both token-based and latent conditioning

Sources: [tortoise/models/diffusion_decoder.py:134-230](), [tortoise/models/diffusion_decoder.py:262-322](), [tortoise/utils/diffusion.py:175-250]()

#### Vocoder (UnivNetGenerator)

The vocoder converts mel spectrograms into waveforms:

```mermaid
graph LR
    MelSpec["Mel Spectrogram"] --> Vocoder["UnivNetGenerator"]
    Vocoder --> Waveform["Audio Waveform"]
```

Sources: [tortoise/api.py:559-560]()

### Voice Conditioning System

One of Tortoise's key features is its ability to clone voices from short audio samples through a sophisticated conditioning system:

```mermaid
graph TD
    subgraph "Voice Conditioning Pipeline"
        Voice["Voice Samples"] --> Format["Format Conditioning"]
        Format --> AutoCond["Autoregressive Conditioning"]
        Format --> DiffCond["Diffusion Conditioning"]
        
        AutoCond --> AutoLatent["AR Conditioning Latent"]
        DiffCond --> DiffLatent["Diffusion Conditioning Latent"]
    end
```

Key aspects:
- Separate conditioning pathways for the autoregressive and diffusion models
- Support for multiple reference samples for more robust voice cloning
- Option for random latent generation when no voice sample is provided

Sources: [tortoise/api.py:258-299](), [tortoise/api.py:301-309](), [tortoise/models/autoregressive.py:444-452](), [tortoise/models/diffusion_decoder.py:222-230]()

### Text Processing and Audio Alignment

Tortoise includes components for text processing and audio-text alignment:

```mermaid
graph TD
    subgraph "Text Processing"
        Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> Tokens["Token IDs"]
    end
    
    subgraph "Audio-Text Alignment"
        Audio["Audio"] --> Wav2Vec["Wav2VecAlignment"]
        Text2["Text"] --> Wav2Vec
        Wav2Vec --> AlignmentPoints["Alignment Points"]
        AlignmentPoints --> Redaction["Text Redaction"]
    end
```

Sources: [tortoise/api.py:583-587](), [tortoise/utils/wav2vec_alignment.py:48-150]()

## Execution Flow

The typical execution flow for generating speech follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant TTS as TextToSpeech
    participant ARModel as UnifiedVoice
    participant DiffModel as DiffusionTts
    participant CLVP
    participant Vocoder
    
    User->>TTS: tts(text, voice_samples)
    TTS->>TTS: get_conditioning_latents(voice_samples)
    TTS->>TTS: tokenize(text)
    
    TTS->>ARModel: inference_speech(conditioning, tokens)
    ARModel-->>TTS: multiple candidate mel code sequences
    
    TTS->>CLVP: evaluate candidates
    CLVP-->>TTS: ranking of candidates
    
    TTS->>TTS: select best candidates
    TTS->>ARModel: get latent representation
    ARModel-->>TTS: latent for best candidate
    
    TTS->>DiffModel: do_spectrogram_diffusion(latent, conditioning)
    DiffModel-->>TTS: mel spectrogram
    
    TTS->>Vocoder: inference(mel)
    Vocoder-->>TTS: audio waveform
    
    TTS->>User: return audio
```

Sources: [tortoise/api.py:334-597]()

## Generation Presets

Tortoise offers several presets that balance speed and quality:

| Preset | Autoregressive Samples | Diffusion Iterations | Description |
|--------|------------------------|----------------------|-------------|
| ultra_fast | 16 | 30 | Fastest generation, lowest quality |
| fast | 96 | 80 | Good speed-quality balance |
| standard | 256 | 200 | High-quality results |
| high_quality | 256 | 400 | Highest quality, slowest speed |

Sources: [tortoise/api.py:311-332]()

## Performance Optimization Features

Tortoise includes several performance optimization techniques:

```mermaid
graph TD
    subgraph "Optimization Techniques"
        API["TextToSpeech API"] --> KVCache["KV-Cache<br>Optimization"]
        API --> DeepSpeed["DeepSpeed<br>Integration"]
        API --> BatchSize["Optimized<br>Batch Size"]
        API --> HalfPrecision["Half Precision<br>Computation"]
    end
```

Key optimizations:
- KV-cache for faster autoregressive inference
- DeepSpeed integration for model parallelism
- Half-precision (FP16) computation support
- Automatic batch size selection based on available GPU memory

Sources: [tortoise/api.py:148-172](), [tortoise/api.py:179-181](), [tortoise/models/autoregressive.py:358-394]()

## System Implementation Details

### Memory Management

The system employs strategies to manage memory efficiently:

```mermaid
graph LR
    subgraph "Memory Management"
        TTS["TextToSpeech"] --> TempCUDA["temporary_cuda Context"]
        TempCUDA --> LoadOnDemand["Load Models On Demand"]
        TempCUDA --> CPUOffload["CPU Offloading"]
    end
```

Sources: [tortoise/api.py:245-249](), [tortoise/api.py:412-414]()

### Conditioning-Free Generation

The diffusion model supports conditioning-free guidance for improved quality:

```mermaid
graph TD
    DiffModel["DiffusionTts"] --> CF{"Use<br>Conditioning-Free?"}
    CF -->|"Yes"| CFG["Generate with and without conditioning"]
    CF -->|"No"| Normal["Standard generation"]
    CFG --> Blend["Blend outputs with conditioning_free_k"]
    Normal --> Output["Output"]
    Blend --> Output
```

Sources: [tortoise/models/diffusion_decoder.py:262-293](), [tortoise/utils/diffusion.py:382-383]()

## Extended Functionality

### Redaction System

Tortoise includes a redaction system that can remove specified parts of the generated speech:

```mermaid
graph TD
    Text["Text with [redacted parts]"] --> Align["Wav2VecAlignment"]
    Audio["Generated Audio"] --> Align
    Align --> Segments["Identify Segment Boundaries"]
    Segments --> Filter["Filter Out Redacted Segments"]
    Filter --> RedactedAudio["Redacted Audio"]
```

Sources: [tortoise/api.py:583-587](), [tortoise/utils/wav2vec_alignment.py:125-150]()

### Voice Latent System

The system allows for extraction and reuse of voice conditioning latents:

```mermaid
graph TD
    VoiceSamples["Voice Samples"] --> GetLatents["get_conditioning_latents()"]
    GetLatents --> Save["Save Latents"]
    Save --> Reuse["Reuse for Generation"]
    
    RandomLatent["get_random_conditioning_latents()"] --> Reuse
```

Sources: [tortoise/api.py:258-299](), [tortoise/api.py:301-309](), [tortoise/get_conditioning_latents.py:8-29]()

## System Integration Points

Tortoise provides multiple interfaces for integration:

```mermaid
graph TD
    subgraph "Integration Interfaces"
        API["TextToSpeech API"] --> TTS["tts()"]
        API --> TTSPreset["tts_with_preset()"]
        API --> GetCond["get_conditioning_latents()"]
    end
    
    subgraph "Command Line Tools"
        CMD["Command Line"] --> DoTTS["do_tts.py"]
        CMD --> Read["read.py"]
        CMD --> ReadFast["read_fast.py"]
    end
    
    DoTTS --> API
    Read --> API
    ReadFast --> API
```

Sources: [tortoise/api.py:311-332](), [tortoise/api.py:334-597](), [tortoise/api.py:258-299]()

## Data Flow Through System

This diagram illustrates the complete data flow through the Tortoise TTS system:

```mermaid
graph TD
    Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
    VoiceSamples["Voice Samples"] --> CondEncoder["Conditioning Encoder"]
    
    Tokenizer --> |"Tokens"| Autoregressive["UnifiedVoice<br>(Autoregressive Model)"]
    CondEncoder --> |"Voice Latents"| Autoregressive
    
    Autoregressive --> |"Multiple<br>Candidates"| CLVP["CLVP/CVVP<br>Selection"]
    CLVP --> |"Best<br>Candidate"| Latent["Latent Representation"]
    
    Latent --> Diffusion["DiffusionTts"]
    CondEncoder --> |"Voice Latents"| Diffusion
    
    Diffusion --> |"Mel Spectrogram"| Vocoder["UnivNetGenerator"]
    Vocoder --> |"Waveform"| Audio["Audio Output"]
    
    Audio --> |"Optional"| Redaction["Wav2VecAlignment<br>Redaction"]
    Redaction --> FinalAudio["Final Audio"]
```

Sources: [tortoise/api.py:334-597]()

---

# Page: Autoregressive Model

# Autoregressive Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tortoise/api.py](tortoise/api.py)
- [tortoise/get_conditioning_latents.py](tortoise/get_conditioning_latents.py)
- [tortoise/models/autoregressive.py](tortoise/models/autoregressive.py)

</details>



This document explains the Autoregressive Model component in Tortoise TTS, which is the first stage in the text-to-speech generation pipeline. It is responsible for transforming text tokens into mel spectrogram codes while incorporating voice characteristics. For information about the next stage in the pipeline, see [Diffusion Decoder](#6.2).

## Overview

The Autoregressive Model in Tortoise TTS is a GPT-like transformer that serves as the first critical component in the text-to-speech generation process. It takes tokenized text and voice conditioning information as inputs and generates discrete mel-spectrogram codes that represent the speech content and style. These codes are then passed to the diffusion decoder for further refinement.

```mermaid
graph LR
    subgraph "Tortoise TTS Pipeline"
        direction LR
        Text["Text Input"] --> Tokenizer["VoiceBpeTokenizer"]
        Tokenizer --> AR["Autoregressive Model\n(UnifiedVoice)"]
        VoiceSamples["Voice Samples"] --> CondEncoder["Conditioning Encoder"]
        CondEncoder --> AR
        AR --> MelCodes["Mel Codes"]
        MelCodes --> Diffusion["Diffusion Decoder"]
        Diffusion --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["HiFiGAN Vocoder"]
        Vocoder --> Audio["Audio Output"]
    end
    
    classDef current fill:#f9f9f9,stroke:#333,stroke-width:2px
    class AR current
```

Sources: [tortoise/api.py:13-14](), [tortoise/api.py:214-224](), [tortoise/models/autoregressive.py:293-582]()

## Model Architecture

The Autoregressive Model in Tortoise TTS is implemented through the `UnifiedVoice` class. It utilizes a GPT-2 style transformer architecture with additional components for handling audio conditioning and token embedding.

```mermaid
graph TD
    subgraph "UnifiedVoice Model Architecture"
        direction TD
        
        TextInput["Text Tokens"] --> TextEmb["Text Embedding"]
        TextEmb --> PosEmb["Text Positional Embedding"]
        
        VoiceInput["Voice Samples"] --> CondEnc["ConditioningEncoder"]
        CondEnc --> CondLatent["Conditioning Latent"]
        
        TextEmb --> Concat["Concatenated Embeddings"]
        PosEmb --> Concat
        CondLatent --> Concat
        
        Concat --> GPT["GPT Transformer"]
        GPT --> FinalNorm["Final LayerNorm"]
        FinalNorm --> MelHead["Mel Head\n(Linear Layer)"]
        MelHead --> MelTokens["Mel Spectrogram Tokens"]
    end
```

Sources: [tortoise/models/autoregressive.py:293-347](), [tortoise/models/autoregressive.py:454-512]()

### Key Components

The Autoregressive Model consists of several important components:

1. **Transformer Core**: A GPT-2 style transformer that processes the combined embeddings of text and voice conditioning.

2. **Conditioning Encoder**: Processes reference voice samples to extract voice characteristics.

3. **Embedding Layers**:
   - Text Embedding: Converts text tokens to embeddings
   - Mel Embedding: Converts mel tokens to embeddings during training and inference
   - Positional Embeddings: Adds position information to the embeddings

4. **Output Heads**:
   - Text Head: Used during training for text prediction
   - Mel Head: Generates the mel tokens that represent speech

| Component | Class | Purpose |
|-----------|-------|---------|
| Transformer Core | HF's GPT2Model | Processes sequential data with attention |
| Conditioning Encoder | `ConditioningEncoder` | Extracts voice characteristics from MEL spectrograms |
| Text Embedding | `nn.Embedding` | Converts text tokens to vector representations |
| Positional Embeddings | `LearnedPositionEmbeddings` | Adds positional information to embeddings |
| Output Heads | Linear layers | Project hidden states to token probabilities |

Sources: [tortoise/models/autoregressive.py:204-229](), [tortoise/models/autoregressive.py:231-243](), [tortoise/models/autoregressive.py:294-347]()

## Voice Conditioning System

One of the key features of Tortoise's Autoregressive Model is its ability to clone voices from reference samples. This is achieved through the conditioning system:

```mermaid
graph LR
    subgraph "Voice Conditioning Process"
        VoiceSample["Voice Samples"] --> Format["format_conditioning()"]
        Format --> MelSpec["MEL Spectrogram"]
        MelSpec --> CondEncoder["ConditioningEncoder"]
        CondEncoder --> AttentionBlocks["Attention Blocks"]
        AttentionBlocks --> CondLatent["Conditioning Latent"]
        CondLatent --> Autoregressive["Autoregressive Model"]
    end
```

The conditioning process involves:

1. Converting voice samples to mel spectrograms
2. Processing these spectrograms through the `ConditioningEncoder`
3. Using the resulting latent vectors to condition the autoregressive generation

The `get_conditioning_latents` method in the `TextToSpeech` class handles this process by:
- Processing voice samples into the appropriate format
- Extracting conditioning latents from both the autoregressive model and diffusion model
- Returning these latents for use in the generation process

Sources: [tortoise/api.py:258-299](), [tortoise/models/autoregressive.py:204-229](), [tortoise/models/autoregressive.py:444-452](), [tortoise/get_conditioning_latents.py:1-31]()

## Inference Process

During inference, the Autoregressive Model generates mel tokens using a standard autoregressive decoding process:

```mermaid
flowchart TD
    subgraph "Autoregressive Inference Process"
        Start["Start"] --> PrepInputs["Prepare Text Inputs\nand Conditioning"]
        PrepInputs --> ComputeEmb["Compute Text Embeddings\nand Conditioning Embeddings"]
        ComputeEmb --> InitGen["Initialize Generation\nwith START_MEL_TOKEN"]
        InitGen --> Loop["Autoregressive Generation Loop"]
        Loop --> |"Each Step"| PredNext["Predict Next Token"]
        PredNext --> |"Apply Sampling"| Select["Select Token\n(temperature, top_p, etc.)"]
        Select --> |"Not Stop Token"| PredNext
        Select --> |"Stop Token"| End["End Generation"]
        End --> FixOutput["Fix Autoregressive Output\n(Special Token Handling)"]
    end
```

The key method for inference is `inference_speech`, which:
1. Prepares text inputs and conditioning
2. Uses the HuggingFace generate API to autoregressively generate mel tokens
3. Applies various sampling strategies (temperature, top-p, etc.)
4. Stops generation when the stop token is produced or max length is reached

After generation, the `fix_autoregressive_output` function handles special token manipulation to ensure the output is properly formatted for the diffusion stage.

Sources: [tortoise/models/autoregressive.py:535-563](), [tortoise/api.py:334-597](), [tortoise/api.py:87-114]()

## Model Implementation Details

The Autoregressive Model is implemented as the `UnifiedVoice` class, with several supporting classes:

```mermaid
classDiagram
    class UnifiedVoice {
        +number_text_tokens
        +start_text_token
        +stop_text_token
        +number_mel_codes
        +start_mel_token
        +stop_mel_token
        +max_mel_tokens
        +max_text_tokens
        +mel_length_compression
        +forward()
        +inference_speech()
        +get_conditioning()
    }
    
    class ConditioningEncoder {
        +init
        +attn
        +forward()
    }
    
    class GPT2InferenceModel {
        +transformer
        +text_pos_embedding
        +embeddings
        +lm_head
        +forward()
        +prepare_inputs_for_generation()
    }
    
    class LearnedPositionEmbeddings {
        +emb
        +forward()
        +get_fixed_embedding()
    }
    
    UnifiedVoice --> ConditioningEncoder
    UnifiedVoice --> GPT2InferenceModel : creates
    UnifiedVoice --> LearnedPositionEmbeddings
```

Key implementation features:

1. **Unified Architecture**: The model can handle both text-to-mel and mel-to-text tasks, making it versatile for various applications.

2. **Optimized Inference**: The model supports:
   - DeepSpeed integration for faster inference
   - KV caching to speed up autoregressive generation
   - Half-precision computation to reduce memory usage

3. **Token Management**: Special tokens (START/STOP) are used to control the generation process and properly format the output.

Sources: [tortoise/models/autoregressive.py:293-347](), [tortoise/models/autoregressive.py:358-394](), [tortoise/models/autoregressive.py:35-201]()

## Integration with Tortoise TTS

The Autoregressive Model is used within the `TextToSpeech` class through the following process:

```mermaid
flowchart TD
    subgraph "TextToSpeech Class Integration"
        TTS["TextToSpeech.tts()"] --> LoadAR["Load Autoregressive Model"]
        LoadAR --> GetCond["Get Conditioning Latents"]
        GetCond --> GenSamples["Generate Multiple Autoregressive Samples"]
        GenSamples --> Evaluate["Evaluate Samples with CLVP/CVVP"]
        Evaluate --> SelectBest["Select Best Samples"]
        SelectBest --> Process["Process Selected Samples\nthrough Diffusion & Vocoder"]
    end
```

Key integration points:

1. The model is loaded during `TextToSpeech` initialization
2. The `tts` method generates multiple candidate outputs using the autoregressive model
3. The best candidates are selected using CLVP/CVVP models
4. The selected candidates are then processed through the diffusion model and vocoder

The generation process can be controlled through various parameters in the `tts` method, including:
- `num_autoregressive_samples`: Number of samples to generate
- `temperature`: Controls randomness in generation
- `top_p`: Controls diversity through nucleus sampling
- `repetition_penalty`: Prevents repetitive outputs
- `length_penalty`: Affects the length of generated speech

Sources: [tortoise/api.py:175-245](), [tortoise/api.py:334-597]()

## Performance Considerations

The Autoregressive Model is computationally intensive due to its transformer architecture. Several optimizations are available to balance quality and speed:

| Preset | Autoregressive Samples | Quality | Speed |
|--------|------------------------|---------|-------|
| ultra_fast | 16 | Lowest | Fastest |
| fast | 96 | Lower | Faster |
| standard | 256 | Good | Balanced |
| high_quality | 256 | Highest | Slowest |

Additional performance features:
- KV caching for faster autoregressive generation
- DeepSpeed integration for model parallelism 
- Half-precision (FP16) support to reduce memory usage

Sources: [tortoise/api.py:311-332](), [tortoise/api.py:358-394]()

## Summary

The Autoregressive Model is a critical component in Tortoise TTS that:
1. Converts text into mel spectrogram codes
2. Incorporates voice characteristics from reference samples
3. Generates diverse outputs that are then refined by the diffusion model
4. Supports various generation parameters to control quality and style

Understanding this component is essential for working with the Tortoise TTS system, as it forms the foundation of the speech generation process, determining both content and speaking style before refinement by later stages.

---

# Page: Diffusion Decoder

# Diffusion Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tortoise/api.py](tortoise/api.py)
- [tortoise/models/diffusion_decoder.py](tortoise/models/diffusion_decoder.py)
- [tortoise/models/random_latent_generator.py](tortoise/models/random_latent_generator.py)
- [tortoise/utils/diffusion.py](tortoise/utils/diffusion.py)
- [tortoise/utils/wav2vec_alignment.py](tortoise/utils/wav2vec_alignment.py)

</details>



The Diffusion Decoder is a critical component in the Tortoise TTS pipeline that converts discrete mel codes generated by the Autoregressive Model into high-quality mel spectrograms. This page documents the architecture, functionality, and integration of the diffusion decoder within the Tortoise TTS system. For information about the Autoregressive Model that generates input to this component, see [Autoregressive Model](#6.1).

## Overview

The Diffusion Decoder employs a denoising diffusion probabilistic model (DDPM) to transform autoregressive outputs into smooth, high-quality mel spectrograms. It serves as the middle component in Tortoise's three-stage pipeline:

```mermaid
flowchart LR
    subgraph "Tortoise TTS Pipeline"
        Text["Text Input"] --> AR["Autoregressive Model"]
        AR -->|"Mel Codes"| DD["Diffusion Decoder"]
        DD -->|"Mel Spectrogram"| VO["HiFiGAN Vocoder"]
        VO --> Audio["Audio Output"]
        
        Voice["Voice Samples"] -->|"Conditioning"| DD
    end
```

Sources: [tortoise/api.py:115-130](), [tortoise/models/diffusion_decoder.py:134-323]()

## Architecture

The Diffusion Decoder, implemented as the `DiffusionTts` class, is a neural network designed to handle both discrete tokens and continuous latent representations.

```mermaid
classDiagram
    class DiffusionTts {
        +inp_block: Conv1d
        +time_embed: Sequential
        +code_embedding: Embedding
        +code_converter: Sequential
        +latent_conditioner: Sequential
        +contextual_embedder: Sequential
        +unconditioned_embedding: Parameter
        +conditioning_timestep_integrator: TimestepEmbedSequential
        +layers: ModuleList
        +out: Sequential
        +forward(x, timesteps, aligned_conditioning, conditioning_latent)
        +get_conditioning(conditioning_input)
        +timestep_independent(aligned_conditioning, conditioning_latent, expected_seq_len)
    }
```

Sources: [tortoise/models/diffusion_decoder.py:134-148](), [tortoise/models/diffusion_decoder.py:161-210]()

### Model Components

The diffusion decoder consists of several key components:

1. **Input Processing**:
   - `inp_block`: Convolutional layer that processes input mel spectrogram frames
   - `time_embed`: Embedding network for diffusion timesteps

2. **Conditioning Mechanisms**:
   - `code_embedding` and `code_converter`: Process discrete tokens from the autoregressive model
   - `latent_conditioner`: Processes continuous latent representations
   - `contextual_embedder`: Processes voice conditioning samples

3. **Diffusion Blocks**:
   - `conditioning_timestep_integrator`: Integrates conditioning with timestep information
   - `layers`: Series of diffusion layers combining residual blocks and attention mechanisms
   - `out`: Final output layers that produce the mel spectrogram

Sources: [tortoise/models/diffusion_decoder.py:161-210]()

### Diffusion Layers

The individual diffusion layers combine residual connections with attention mechanisms:

```mermaid
flowchart TD
    subgraph "DiffusionLayer"
        Input["Input"] --> ResBlock["ResBlock"]
        ResBlock --> Attention["AttentionBlock"]
        Attention --> Output["Output"]
        TimeEmb["Time Embedding"] --> ResBlock
    end
```

Sources: [tortoise/models/diffusion_decoder.py:123-131](), [tortoise/models/diffusion_decoder.py:60-120]()

## Diffusion Process

The diffusion process implemented in Tortoise follows the denoising diffusion probabilistic model approach, where noise is gradually removed from a random starting point to produce a clean output.

### Process Overview

```mermaid
flowchart LR
    subgraph "Diffusion Process"
        Noise["Random Noise"] --> Step1["Diffusion Step 1"]
        Step1 --> Step2["Diffusion Step 2"]
        Step2 --> StepN["..."]
        StepN --> FinalStep["Final Step"]
        FinalStep --> MelSpec["Clean Mel Spectrogram"]
        
        Cond["Conditioning"] --> Step1
        Cond --> Step2
        Cond --> StepN
        Cond --> FinalStep
    end
```

Sources: [tortoise/utils/diffusion.py:534-577](), [tortoise/api.py:117-130]()

### Diffusion Parameters

The diffusion process is configured through several key parameters:

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `diffusion_iterations` | Number of diffusion steps | 100-400 | More steps = higher quality but slower generation |
| `cond_free` | Whether to use conditioning-free diffusion | True | Improves audio quality when enabled |
| `cond_free_k` | Conditioning-free strength | 2.0 | Higher values increase the effect |
| `diffusion_temperature` | Variance of noise | 1.0 | Lower values produce smoother outputs |

Sources: [tortoise/api.py:331-342](), [tortoise/api.py:370-379]()

## Integration in the TTS Pipeline

The diffusion decoder is integrated into the Tortoise TTS pipeline through the `do_spectrogram_diffusion` function, which handles the entire diffusion process.

### Workflow

```mermaid
flowchart TD
    subgraph "Diffusion Decoder Integration"
        AROutput["Autoregressive Output"] --> FixOutput["Fix Autoregressive Output"]
        FixOutput --> ExtractLatent["Extract Hidden Layers"]
        ExtractLatent --> PrecomputeEmbed["Precompute Embeddings"]
        PrecomputeEmbed --> DiffusionLoop["Run Diffusion Loop"]
        DiffusionLoop --> MelSpec["Mel Spectrogram"]
        
        VoiceCond["Voice Conditioning"] --> GetCond["Get Conditioning Latents"]
        GetCond --> PrecomputeEmbed
    end
```

Sources: [tortoise/api.py:117-130](), [tortoise/api.py:547-559]()

### Key Functions

1. **`do_spectrogram_diffusion`**:
   - Takes latent codes and conditioning latents
   - Computes timestep-independent embeddings
   - Runs the diffusion process
   - Returns a denormalized mel spectrogram

2. **`get_conditioning_latents`**:
   - Processes voice samples into conditioning latents
   - Generates both autoregressive and diffusion conditioning

3. **`load_discrete_vocoder_diffuser`**:
   - Creates a configured `SpacedDiffusion` instance
   - Sets up the desired diffusion timesteps and conditioning parameters

Sources: [tortoise/api.py:64-70](), [tortoise/api.py:117-130](), [tortoise/api.py:258-299]()

## Implementation Details

### Forward Method

The `forward` method of the `DiffusionTts` class is the main entry point for processing:

```python
def forward(self, x, timesteps, aligned_conditioning=None, conditioning_latent=None, 
            precomputed_aligned_embeddings=None, conditioning_free=False, return_code_pred=False)
```

This method:
1. Takes a noisy spectrogram `x` and current timestep
2. Processes conditioning information (voice characteristics)
3. Applies the diffusion model to predict the less noisy version
4. Returns the cleaned output

Sources: [tortoise/models/diffusion_decoder.py:262-322]()

### Timestep Independent Processing

A crucial optimization is the separation of timestep-dependent and independent processing:

```python
def timestep_independent(self, aligned_conditioning, conditioning_latent, expected_seq_len, return_code_pred)
```

This method:
1. Processes conditioning information that doesn't depend on the diffusion timestep
2. Can be computed once and reused for all diffusion steps
3. Significantly improves performance during inference

Sources: [tortoise/models/diffusion_decoder.py:232-260]()

## Conditioning Mechanisms

The diffusion decoder supports different types of conditioning:

1. **Voice Conditioning**:
   - Uses reference audio samples to control voice characteristics
   - Processed through the `contextual_embedder`
   - Applied as scale and shift parameters to the diffusion process

2. **Conditioning-Free Generation**:
   - Uses a special "unconditioned" embedding when conditioning is disabled
   - Creates a blend of conditioned and unconditioned outputs
   - Improves overall quality through "classifier-free guidance"

Sources: [tortoise/models/diffusion_decoder.py:193-194](), [tortoise/models/diffusion_decoder.py:245-252](), [tortoise/utils/diffusion.py:200-210]()

## Performance Optimizations

The diffusion decoder includes several optimizations for balancing quality and speed:

1. **Timestep Spacing**: Uses `SpacedDiffusion` to skip certain diffusion steps
2. **Precomputed Embeddings**: Separates timestep-dependent and independent computations
3. **Layer Skipping**: Random layer dropping during training to improve robustness
4. **Half Precision**: Optional FP16 computation for faster inference

Sources: [tortoise/utils/diffusion.py:1093-1150](), [tortoise/models/diffusion_decoder.py:232-260](), [tortoise/models/diffusion_decoder.py:301-302]()

## Quality Control Parameters

Tortoise TTS provides several presets for controlling the diffusion decoder's behavior:

| Preset | Diffusion Iterations | Purpose |
|--------|----------------------|---------|
| `ultra_fast` | 30 | Fastest generation with acceptable quality |
| `fast` | 80 | Good balance of speed and quality |
| `standard` | 200 | High quality results |
| `high_quality` | 400 | Maximum quality, slowest generation |

Sources: [tortoise/api.py:323-328]()

## Technical Implementation

The implementation consists of two main components:

1. **DiffusionTts Model** (`tortoise/models/diffusion_decoder.py`): The neural network that predicts denoised outputs
2. **Diffusion Process** (`tortoise/utils/diffusion.py`): The algorithm that controls the iterative denoising process

Together, they create a powerful mechanism for generating high-quality mel spectrograms from discrete codes while maintaining voice characteristics from reference samples.

Sources: [tortoise/models/diffusion_decoder.py:134-323](), [tortoise/utils/diffusion.py:175-1250]()

---

# Page: Text Processing Pipeline

# Text Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tortoise/data/riding_hood.txt](tortoise/data/riding_hood.txt)
- [tortoise/data/seal_copypasta.txt](tortoise/data/seal_copypasta.txt)
- [tortoise/data/tokenizer.json](tortoise/data/tokenizer.json)
- [tortoise/models/arch_util.py](tortoise/models/arch_util.py)
- [tortoise/utils/tokenizer.py](tortoise/utils/tokenizer.py)

</details>



This document describes the text processing pipeline in Tortoise TTS, which transforms raw text input into tokens that the autoregressive model can process. The pipeline handles text normalization, cleaning, and tokenization, which are essential preprocessing steps before text can be converted to speech. For information about the audio processing components, see [Audio Processing Pipeline](#6.4).

## Overview

The text processing pipeline converts natural language text into a numerical representation that can be processed by neural networks. The pipeline ensures consistent text handling, normalizes various text formats, and optimizes the input for the TTS models.

```mermaid
graph TD
    subgraph "Text Processing Pipeline"
        A["Raw Text Input"] --> B["Text Cleaning"]
        B --> C["Text Normalization"]
        C --> D["Tokenization"]
        D --> E["Token IDs"]
    end
    
    subgraph "Text Cleaning"
        B1["ASCII Conversion"] --> B2["Lowercase"]
        B2 --> B3["Abbreviation Expansion"]
        B3 --> B4["Number Expansion"]
        B4 --> B5["Whitespace Normalization"]
    end
    
    E --> F["Autoregressive Model"]
```

Sources: [tortoise/utils/tokenizer.py:1-194](), [tortoise/data/tokenizer.json:1-1]()

## Components of the Pipeline

### VoiceBpeTokenizer

The central component of Tortoise's text processing is the `VoiceBpeTokenizer` class, which handles both text cleaning and tokenization.

```mermaid
classDiagram
    class VoiceBpeTokenizer {
        +tokenizer: Tokenizer
        +preprocess_text: function
        +encode(txt): list
        +decode(seq): str
    }
    
    VoiceBpeTokenizer --> "HuggingFace Tokenizer" : uses
    VoiceBpeTokenizer --> "Text Cleaners" : uses for preprocessing
```

Sources: [tortoise/utils/tokenizer.py:172-194]()

The `VoiceBpeTokenizer` uses a Byte Pair Encoding (BPE) tokenizer from the Hugging Face tokenizers library, which is initialized from a pre-trained vocabulary file. The class provides two main methods:

1. `encode(txt)`: Converts a string to a list of token IDs
2. `decode(seq)`: Converts token IDs back to a string

### Text Cleaning Functions

Text cleaning is handled by a series of specialized functions that transform text into a normalized format:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `convert_to_ascii` | Transliterates non-ASCII characters to ASCII equivalents | Uses `unidecode` package |
| `lowercase` | Converts text to lowercase | Simple Python lowercase function |
| `expand_numbers` | Converts numbers to their word form | Uses `inflect` package to spell out numbers |
| `expand_abbreviations` | Expands common abbreviations | Uses regex to replace patterns |
| `collapse_whitespace` | Normalizes all whitespace | Replaces multiple spaces with a single space |

Sources: [tortoise/utils/tokenizer.py:38-150]()

### Text Cleaning Pipelines

The tokenizer offers three different cleaning pipelines that can be selected based on the input requirements:

```mermaid
graph TD
    subgraph "Text Cleaning Pipelines"
        A["Input Text"] --> B{"Pipeline Selection"}
        B -->|"English Text"| C["english_cleaners()"]
        B -->|"Non-English Text"| D["transliteration_cleaners()"]
        B -->|"Basic Cleaning Only"| E["basic_cleaners()"]
        
        C -->|"Full Pipeline"| F["ASCII + Lowercase + Numbers + Abbreviations + Whitespace"]
        D -->|"Transliteration"| G["ASCII + Lowercase + Whitespace"]
        E -->|"Minimal"| H["Lowercase + Whitespace"]
    end
```

Sources: [tortoise/utils/tokenizer.py:127-150]()

1. **english_cleaners**: The default and most comprehensive pipeline for English text.
   - Converts to ASCII
   - Lowercases text
   - Expands numbers into words
   - Expands abbreviations
   - Normalizes whitespace

2. **transliteration_cleaners**: For non-English text that needs to be converted to ASCII.
   - Converts to ASCII
   - Lowercases text
   - Normalizes whitespace

3. **basic_cleaners**: Minimal processing for already normalized text.
   - Lowercases text
   - Normalizes whitespace

## Special Token Handling

The tokenizer handles several special tokens that have specific meanings in the system:

| Token | ID | Function |
|-------|-----|----------|
| `[STOP]` | 0 | Indicates the end of a sequence |
| `[UNK]` | 1 | Represents unknown tokens not in vocabulary |
| `[SPACE]` | 2 | Represents space characters (replaces regular spaces) |

During the encoding process, spaces are replaced with the `[SPACE]` token to ensure proper handling and to allow for precise control over spacing in the generated speech.

Sources: [tortoise/utils/tokenizer.py:183-194](), [tortoise/data/tokenizer.json:1-1]()

## Number Processing

A significant portion of the text preprocessing involves handling numbers. The system converts numerical expressions into their spoken form to ensure correct pronunciation:

```mermaid
graph TD
    A["Numerical Input"] --> B{"Number Type"}
    B -->|"Comma-separated"| C["Remove Commas"]
    B -->|"Decimal"| D["Convert to 'point'"]
    B -->|"Currency"| E["Expand as words"]
    B -->|"Ordinal"| F["Convert to words"]
    B -->|"Regular number"| G["Convert to words"]
    
    C --> H["Final Text"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [tortoise/utils/tokenizer.py:44-108]()

Examples of number processing:
- "123" → "one hundred twenty three"
- "3.14" → "three point one four"
- "$5.25" → "five dollars, twenty five cents"
- "3rd" → "third"

## Integration with the TTS System

The text processing pipeline is a prerequisite for the autoregressive model, which requires tokenized text to generate mel spectrogram codes:

```mermaid
graph LR
    subgraph "Text Processing Pipeline"
        A["Raw Text"] --> B["Text Cleaning"]
        B --> C["Tokenization"]
        C --> D["Token IDs"]
    end
    
    subgraph "TTS System"
        D --> E["Autoregressive Model"]
        E --> F["Mel Codes"]
        F --> G["Diffusion Decoder"]
        G --> H["Vocoder"]
        H --> I["Audio Output"]
    end
    
    subgraph "Voice Conditioning"
        J["Voice Samples"] --> K["Conditioning Encoder"]
        K --> E
    end
```

Sources: [tortoise/utils/tokenizer.py:172-194]()

## Tokenization Process in Detail

The tokenization process in Tortoise TTS involves these detailed steps:

1. **Text Preprocessing**: The input text is first processed through the selected cleaning pipeline.
2. **Space Replacement**: Regular spaces are replaced with the special `[SPACE]` token.
3. **BPE Tokenization**: The text is tokenized using the Byte Pair Encoding algorithm.
4. **Token ID Conversion**: Each token is converted to its corresponding ID from the vocabulary.

When decoding, the process is reversed:
1. Token IDs are converted back to tokens
2. `[SPACE]` tokens are converted back to regular spaces
3. Special tokens like `[STOP]` and `[UNK]` are removed

Sources: [tortoise/utils/tokenizer.py:182-193]()

## Implementation Details

### Tokenizer Initialization

The `VoiceBpeTokenizer` is initialized with an optional vocabulary file path and a flag to determine which cleaner to use:

```python
def __init__(self, vocab_file=None, use_basic_cleaners=False):
    self.tokenizer = Tokenizer.from_file(
      DEFAULT_VOCAB_FILE if vocab_file is None else vocab_file
    )
    if use_basic_cleaners:
        self.preprocess_text = basic_cleaners
    else:
        self.preprocess_text = english_cleaners
```

The default vocabulary file is located at `tortoise/data/tokenizer.json`.

Sources: [tortoise/utils/tokenizer.py:172-180](), [tortoise/utils/tokenizer.py:169]()

### Encoding and Decoding Methods

The encoding process converts text to token IDs:

```python
def encode(self, txt):
    txt = self.preprocess_text(txt)
    txt = txt.replace(' ', '[SPACE]')
    return self.tokenizer.encode(txt).ids
```

The decoding process converts token IDs back to text:

```python
def decode(self, seq):
    if isinstance(seq, torch.Tensor):
        seq = seq.cpu().numpy()
    txt = self.tokenizer.decode(seq, skip_special_tokens=False).replace(' ', '')
    txt = txt.replace('[SPACE]', ' ')
    txt = txt.replace('[STOP]', '')
    txt = txt.replace('[UNK]', '')
    return txt
```

Sources: [tortoise/utils/tokenizer.py:182-194]()

## Sample Text Processing

To illustrate the text processing pipeline, here's how a sample text would be processed:

Input: "Hello, I'm speaking at 3:30 PM on the 2nd floor."

1. **ASCII Conversion**: "Hello, I'm speaking at 3:30 PM on the 2nd floor."
2. **Lowercase**: "hello, i'm speaking at 3:30 pm on the 2nd floor."
3. **Number Expansion**: "hello, i'm speaking at three thirty pm on the second floor."
4. **Abbreviation Expansion**: (No abbreviations to expand)
5. **Whitespace Normalization**: "hello, i'm speaking at three thirty pm on the second floor."
6. **Space Replacement**: "hello,[SPACE]i'm[SPACE]speaking[SPACE]at[SPACE]three[SPACE]thirty[SPACE]pm[SPACE]on[SPACE]the[SPACE]second[SPACE]floor."
7. **Tokenization**: Converts to token IDs based on the BPE model

Sources: [tortoise/utils/tokenizer.py:142-150](), [tortoise/data/tokenizer.json:1-1]()

## Conclusion

The text processing pipeline in Tortoise TTS is a critical component that ensures text is properly normalized and tokenized before being processed by the neural models. The comprehensive cleaning functions and tokenization process help maintain consistent high-quality speech generation regardless of the input text format.

---

# Page: Audio Processing Pipeline

# Audio Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tortoise/models/diffusion_decoder.py](tortoise/models/diffusion_decoder.py)
- [tortoise/models/random_latent_generator.py](tortoise/models/random_latent_generator.py)
- [tortoise/utils/audio.py](tortoise/utils/audio.py)
- [tortoise/utils/diffusion.py](tortoise/utils/diffusion.py)
- [tortoise/utils/wav2vec_alignment.py](tortoise/utils/wav2vec_alignment.py)

</details>



This document details the audio processing components of Tortoise TTS, which handle loading, processing, and generation of audio. The pipeline handles various operations including loading audio files, processing voice samples for conditioning, converting between audio waves and spectral representations, and aligning audio with text.

For information about the diffusion model that generates mel spectrograms, see [Diffusion Decoder](#6.2). For text processing, see [Text Processing Pipeline](#6.3).

## Overview

The Audio Processing Pipeline is a crucial component of Tortoise TTS, responsible for processing audio data throughout the speech synthesis workflow. It provides utilities for handling audio inputs (voice samples), preparing intermediate representations (mel spectrograms), and facilitating the final audio generation.

```mermaid
flowchart TD
    subgraph "Audio Processing Pipeline"
        AudioLoading["Audio Loading\n& Preprocessing"]
        MelProcessing["Mel Spectrogram\nProcessing"]
        AudioAlignment["Audio-Text\nAlignment"]
        VoiceProcessing["Voice Sample\nProcessing"]
    end

    Input["Input Audio Files\n(Voice Samples)"] --> AudioLoading
    AudioLoading --> VoiceProcessing
    AudioLoading --> MelProcessing
    VoiceProcessing --> ConditioningLatent["Conditioning Latents"]
    Text["Text Input"] --> AudioAlignment
    AudioOutput["Generated Audio"] --> AudioAlignment
    MelProcessing <--> AR["Autoregressive Model"]
    MelProcessing <--> Diffusion["Diffusion Model"]
    MelProcessing --> Vocoder["HiFiGAN Vocoder"]
    Vocoder --> AudioOutput

    classDef pipeline fill:#f9f9f9,stroke:#333,stroke-width:1px
    class "Audio Processing Pipeline" pipeline
```

Sources: [tortoise/utils/audio.py:1-205](), [tortoise/utils/wav2vec_alignment.py:1-151]()

## Core Audio Processing Components

### Audio Loading and Preprocessing

The audio loading component handles various audio formats and ensures audio is properly normalized and formatted for the model.

```mermaid
flowchart LR
    AudioFile["Audio File\n(.wav or .mp3)"] --> LoadAudio["load_audio()"]
    LoadAudio --> Resampling["Resampling\n(to 22.05kHz)"]
    Resampling --> ChannelProcessing["Channel Normalization\n(mono conversion)"]
    ChannelProcessing --> Clipping["Amplitude Clipping\n(-1 to 1)"]
    Clipping --> ProcessedAudio["Processed Audio Tensor"]
```

Sources: [tortoise/utils/audio.py:16-56]()

The audio loading process includes:

1. **Format Detection**: Supports WAV and MP3 formats
2. **Resampling**: Converts audio to the target sample rate (typically 22.05kHz)
3. **Channel Normalization**: Converts stereo to mono when necessary
4. **Amplitude Normalization**: Ensures audio values are within expected range (-1 to 1)

Key functions:
- `load_wav_to_torch`: Loads WAV files with proper normalization
- `load_audio`: General-purpose function that handles different formats and performs preprocessing

```python
# Example usage of the audio loading functions
audio = load_audio('path/to/audio.wav', sampling_rate=22050)
```

Sources: [tortoise/utils/audio.py:16-56]()

### Mel Spectrogram Processing

Tortoise TTS uses mel spectrograms as an intermediate representation for audio. The pipeline includes utilities for converting between audio waveforms and mel spectrograms.

```mermaid
flowchart LR
    AudioWaveform["Audio Waveform"] --> STFT["Short-Time Fourier Transform\n(STFT)"]
    STFT --> Magnitudes["Magnitude Spectrum"]
    Magnitudes --> MelFilterbank["Mel Filterbank\nApplication"]
    MelFilterbank --> DynamicRange["Dynamic Range\nCompression"]
    DynamicRange --> NormalizedMel["Normalized\nMel Spectrogram"]
    
    NormalizedMel --> |"Diffusion Process"| GeneratedMel["Generated\nMel Spectrogram"]
    GeneratedMel --> |"HiFiGAN Vocoder"| GeneratedAudio["Generated Audio"]
```

Sources: [tortoise/utils/audio.py:62-191]()

Key components:
- `TacotronSTFT`: Class that implements the spectral transformation
- Normalization functions: `normalize_tacotron_mel` and `denormalize_tacotron_mel`
- Dynamic range processing: `dynamic_range_compression` and `dynamic_range_decompression`
- Utility for vocoder input: `wav_to_univnet_mel`

Mel spectrogram normalization constants:
```python
TACOTRON_MEL_MAX = 2.3143386840820312
TACOTRON_MEL_MIN = -11.512925148010254
```

Sources: [tortoise/utils/audio.py:59-204]()

### Audio-Text Alignment

The alignment system uses wav2vec2 to align audio with text, which is crucial for proper timing in speech synthesis.

```mermaid
flowchart TD
    Audio["Audio Input"] --> FeatureExtraction["Wav2Vec2\nFeature Extraction"]
    Text["Expected Text"] --> TokenProcessing["Text Tokenization"]
    
    FeatureExtraction --> Logits["Wav2Vec2 Logits"]
    Logits --> PredictedText["Predicted Text"]
    
    PredictedText --> StringAlignment["max_alignment()\nString Alignment"]
    TokenProcessing --> StringAlignment
    
    StringAlignment --> AlignmentCalculation["Calculate Time\nAlignments"]
    AlignmentCalculation --> TimePoints["Timestamped\nAlignment Points"]
    
    subgraph "Redaction Process"
        RedactionText["Text with [redaction]"] --> SplitText["Split at Brackets"]
        SplitText --> NonRedactedIntervals["Non-redacted Intervals"]
        NonRedactedIntervals --> AudioSplicing["Audio Splicing"]
        TimePoints --> AudioSplicing
        AudioSplicing --> RedactedAudio["Redacted Audio"]
    end
```

Sources: [tortoise/utils/wav2vec_alignment.py:1-151]()

Key components:
- `Wav2VecAlignment`: Class that handles the alignment process
- `max_alignment`: Function for aligning strings with potential mismatches
- Text redaction functionality to remove specified portions of audio

The alignment process:
1. Uses wav2vec2 model to convert audio to text
2. Aligns the expected text with the predicted text
3. Maps each character to a time position in the audio
4. Provides utilities for redacting portions of audio based on text markers

Sources: [tortoise/utils/wav2vec_alignment.py:10-150]()

### Voice Processing

The voice processing component handles voice samples used for conditioning the model to clone specific voices.

```mermaid
flowchart LR
    VoiceDirectory["Voice Directory"] --> GetVoices["get_voices()"]
    GetVoices --> VoicePaths["Voice Sample Paths"]
    
    VoicePaths --> LoadVoice["load_voice()"]
    LoadVoice --> |"Raw Audio"| AudioConditions["Audio Conditioning\nSamples"]
    LoadVoice --> |"Precomputed"| LatentConditions["Latent Conditioning\nVectors"]
    
    AudioConditions --> LoadVoices["load_voices()"]
    LatentConditions --> LoadVoices
    
    LoadVoices --> |"Multiple Voices"| VoiceAveraging["Voice Averaging"]
    LoadVoices --> FinalConditions["Final Voice\nConditioning Data"]
```

Sources: [tortoise/utils/audio.py:89-148]()

Key functions:
- `get_voices`: Lists available voice samples in specified directories
- `load_voice`: Loads a single voice, either as audio samples or precomputed latents
- `load_voices`: Handles loading multiple voices and combining them if needed
- `save_pth`: Saves precomputed voice conditions for faster loading

The voice processor supports:
- Using raw audio files (WAV, MP3) as voice samples
- Precomputed conditioning vectors (PTH files) for efficiency
- Combining multiple voice samples
- Random voice generation (when 'random' is specified)

Sources: [tortoise/utils/audio.py:89-148]()

## Integration with the TTS Pipeline

The Audio Processing Pipeline integrates with the broader TTS system through several key interfaces:

```mermaid
flowchart TD
    subgraph "TTS System"
        TextInput["Text Input"] --> TextProcessing["Text Processing"]
        VoiceInput["Voice Input"] --> AudioProcessing["Audio Processing Pipeline"]
        
        TextProcessing --> ARModel["UnifiedVoice\n(Autoregressive Model)"]
        AudioProcessing --> |"Voice Conditioning"| ARModel
        
        ARModel --> |"Mel Codes"| DiffModel["DiffusionTts\n(Diffusion Model)"]
        AudioProcessing --> |"Mel Processing"| DiffModel
        
        DiffModel --> |"Mel Spectrogram"| Vocoder["HiFiGAN Vocoder"]
        AudioProcessing --> |"Audio Generation"| Vocoder
        
        Vocoder --> FinalAudio["Final Audio Output"]
    end
    
    subgraph "Audio Processing Components"
        AudioLoader["load_audio()"] --> AudioProcessing
        TacotronSTFT["TacotronSTFT"] --> AudioProcessing
        Wav2VecAlign["Wav2VecAlignment"] --> AudioProcessing
        VoiceLoader["load_voices()"] --> AudioProcessing
    end
```

Sources: [tortoise/utils/audio.py:1-205](), [tortoise/utils/wav2vec_alignment.py:1-151](), [tortoise/models/diffusion_decoder.py:134-323]()

The pipeline serves multiple functions in the TTS system:

1. **Voice Conditioning**: Processes voice samples to extract conditioning information for the autoregressive model
2. **Mel Spectrogram Conversion**: Converts between audio waveforms and mel spectrograms for various stages
3. **Audio-Text Alignment**: Ensures the generated speech matches the timing of the input text
4. **Final Audio Processing**: Handles post-processing of the generated audio

## Technical Implementation Details

### Audio Utility Classes

#### TacotronSTFT

The `TacotronSTFT` class handles conversion between audio waveforms and mel spectrograms:

```python
class TacotronSTFT(torch.nn.Module):
    def __init__(self, filter_length=1024, hop_length=256, win_length=1024,
                 n_mel_channels=80, sampling_rate=22050, mel_fmin=0.0,
                 mel_fmax=8000.0):
        # Initialize STFT and mel filterbank
        
    def spectral_normalize(self, magnitudes):
        # Apply dynamic range compression
        
    def spectral_de_normalize(self, magnitudes):
        # Reverse dynamic range compression
        
    def mel_spectrogram(self, y):
        # Convert audio to mel spectrogram
```

Key parameters:
- `filter_length`: FFT size
- `hop_length`: Frame shift
- `win_length`: Window size
- `n_mel_channels`: Number of mel bands
- `sampling_rate`: Target sample rate
- `mel_fmin`/`mel_fmax`: Minimum and maximum frequencies for mel scale

Sources: [tortoise/utils/audio.py:151-191]()

#### Wav2VecAlignment

The `Wav2VecAlignment` class provides text-audio alignment using the wav2vec2 model:

```python
class Wav2VecAlignment:
    def __init__(self, device='cuda'):
        # Load wav2vec2 models
        
    def align(self, audio, expected_text, audio_sample_rate=24000):
        # Align audio with text and return time points
        
    def redact(self, audio, expected_text, audio_sample_rate=24000):
        # Redact portions of audio based on text markers
```

The alignment process:
1. Converts audio to text using wav2vec2
2. Aligns expected text with predicted text
3. Maps text characters to time positions
4. Generates time points for each character

Sources: [tortoise/utils/wav2vec_alignment.py:48-150]()

### Key Function Implementations

#### Audio Loading

The `load_audio` function handles loading and preprocessing audio from different sources:

```python
def load_audio(audiopath, sampling_rate):
    # Determine file format and load accordingly
    # Handle channel conversion (stereo to mono)
    # Resample to target sampling rate
    # Normalize and clip audio values
    # Return tensor with shape [1, samples]
```

Sources: [tortoise/utils/audio.py:29-56]()

#### Voice Loading

The voice loading system provides utilities for handling voice samples:

```python
def get_voices(extra_voice_dirs=[]):
    # Find voice samples in specified directories
    
def load_voice(voice, extra_voice_dirs=[]):
    # Load a single voice (audio or latent)
    
def load_voices(voices, extra_voice_dirs=[]):
    # Load multiple voices and combine if needed
```

The system supports:
- Audio files (WAV, MP3) as voice samples
- Precomputed voice vectors (PTH files)
- Random voice generation
- Voice combination (averaging)

Sources: [tortoise/utils/audio.py:89-148]()

## Conclusion

The Audio Processing Pipeline in Tortoise TTS provides a comprehensive set of utilities for handling audio throughout the speech synthesis process. It supports loading and preprocessing audio files, converting between waveform and spectral representations, aligning text with audio, and processing voice samples for conditioning.

This pipeline is tightly integrated with the broader TTS system, working alongside the text processing pipeline, autoregressive model, diffusion model, and vocoder to enable high-quality, voice-cloned speech synthesis.

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tortoise/api.py](tortoise/api.py)
- [tortoise/api_fast.py](tortoise/api_fast.py)
- [tortoise/models/hifigan_decoder.py](tortoise/models/hifigan_decoder.py)
- [tortoise/models/stream_generator.py](tortoise/models/stream_generator.py)
- [tortoise/read_fast.py](tortoise/read_fast.py)

</details>



This page documents the performance optimization techniques available in Tortoise TTS and how to use them effectively. While Tortoise was initially known for being computationally intensive, various optimizations have significantly improved its speed. For information about the system architecture, see [System Architecture](#6).

## Overview

Tortoise TTS combines autoregressive modeling and diffusion, both traditionally computationally intensive techniques. Without optimization, generation can be slow. However, several optimization methods have been implemented that enable:

- Real-time factors (RTF) of 0.25-0.3 on modest hardware (4GB VRAM)
- Latency under 500ms with streaming capabilities
- Flexible quality-vs-speed tradeoffs

```mermaid
graph TD
    Input["Text Input"] --> TextToSpeech["TextToSpeech Class"]
    Voice["Voice Samples"] --> TextToSpeech
    
    TextToSpeech --> OptimizationTechniques["Optimization Techniques"]
    TextToSpeech --> QualitySettings["Quality Settings"]
    
    OptimizationTechniques --> DeepSpeed["DeepSpeed"]
    OptimizationTechniques --> KVCache["KV Cache"]
    OptimizationTechniques --> HalfPrecision["Half Precision (float16)"]
    OptimizationTechniques --> BatchSize["Batch Size"]
    
    QualitySettings --> Presets["Generation Presets"]
    Presets --> UltraFast["ultra_fast"]
    Presets --> Fast["fast"]
    Presets --> Standard["standard"] 
    Presets --> HighQuality["high_quality"]
    
    TextToSpeech --> Audio["Generated Audio"]
```

Sources: [tortoise/api.py:172-388](). [README.md:30-35]()

## Core Optimization Techniques

Tortoise offers several optimization techniques that can be used independently or combined for maximum performance:

### DeepSpeed Integration

DeepSpeed is a deep learning optimization library that improves inference speed through model parallelism.

```python
# Enable DeepSpeed optimization
tts = TextToSpeech(use_deepspeed=True)
```

DeepSpeed accelerates the autoregressive model, which is one of the main bottlenecks in the generation pipeline.

### KV Cache

Key-Value (KV) caching stores previously computed key and value tensors in transformer models to avoid redundant computation during autoregressive generation.

```python
# Enable KV caching
tts = TextToSpeech(kv_cache=True)
```

This optimization significantly speeds up autoregressive generation by reusing computations from previous steps.

### Half-Precision Computation

Half-precision (float16) computation reduces memory usage and can speed up operations, especially on hardware with native float16 support.

```python
# Enable half-precision computation
tts = TextToSpeech(half=True)
```

This reduces memory usage and can provide performance benefits on modern GPUs.

### Combined Optimizations

These optimizations can be combined for maximum effect:

```python
# Enable all optimizations
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
```

Sources: [tortoise/api.py:179-182](), [README.md:208-212]()

## Hardware-Aware Batch Size Selection

Tortoise automatically selects an appropriate batch size based on available GPU memory:

```mermaid
graph TD
    Start["Initialize TextToSpeech"] --> CheckHardware["Check Available Memory"]
    
    CheckHardware --> GPUCheck{"Is GPU Available?"}
    GPUCheck -->|Yes| CheckGPUMem["Check GPU Memory"]
    GPUCheck -->|No| CheckMPS{"Is MPS Available?"}
    
    CheckMPS -->|Yes| CheckRAM["Check System RAM"]
    CheckMPS -->|No| UseBatchSize1["Use Batch Size 1"]
    
    CheckGPUMem -->|>14GB| UseBatchSize16["Use Batch Size 16"]
    CheckGPUMem -->|>10GB| UseBatchSize8["Use Batch Size 8"]
    CheckGPUMem -->|>7GB| UseBatchSize4["Use Batch Size 4"]
    CheckGPUMem -->|≤7GB| UseBatchSize1
    
    CheckRAM -->|>14GB| UseBatchSize16
    CheckRAM -->|>10GB| UseBatchSize8
    CheckRAM -->|>7GB| UseBatchSize4
    CheckRAM -->|≤7GB| UseBatchSize1
```

The automatic selection is implemented in the `pick_best_batch_size_for_gpu()` function and used when initializing the `TextToSpeech` class without explicitly providing a batch size:

```python
# Automatic batch size selection
tts = TextToSpeech()  # Will select based on available memory

# Manual batch size override
tts = TextToSpeech(autoregressive_batch_size=4)
```

Sources: [tortoise/api.py:147-172](), [tortoise/api.py:195-196]()

## Quality-Speed Presets

Tortoise offers predefined presets that balance quality and speed:

| Preset | Autoregressive Samples | Diffusion Iterations | Conditioning Free | Quality | Speed |
|--------|------------------------|----------------------|-------------------|---------|-------|
| `ultra_fast` | 16 | 30 | False | Lowest | Fastest |
| `fast` | 96 | 80 | True | Medium | Fast |
| `standard` | 256 | 200 | True | High | Medium |
| `high_quality` | 256 | 400 | True | Highest | Slowest |

```mermaid
graph LR
    subgraph "Performance vs Quality"
        UltraFast["ultra_fast"] -->|"lowest quality<br>fastest speed"| Fast["fast"]
        Fast -->|"lower quality<br>faster speed"| Standard["standard"]
        Standard -->|"higher quality<br>slower speed"| HighQuality["high_quality"]
    end
```

These presets primarily adjust two parameters:
- `num_autoregressive_samples`: Controls how many candidate outputs are generated by the autoregressive model
- `diffusion_iterations`: Controls how many iterations the diffusion model performs

To use a preset:

```python
# Generate speech using the fast preset
audio = tts.tts_with_preset("Hello world", preset='fast')
```

Sources: [tortoise/api.py:311-332]()

## Optimization Impact on Model Pipeline

Each optimization technique affects different parts of the Tortoise TTS pipeline:

```mermaid
graph TD
    Text["Text Input"] --> Tokenizer["Tokenizer"]
    Tokenizer --> AutoregressiveModel["Autoregressive Model<br>(UnifiedVoice)"]
    Voice["Voice Samples"] --> Conditioning["Conditioning Encoder"]
    Conditioning --> AutoregressiveModel
    
    subgraph "Optimizations"
        DeepSpeed["DeepSpeed"] -->|"accelerates"| AutoregressiveModel
        KVCache["KV Cache"] -->|"accelerates"| AutoregressiveModel
        HalfPrecision["Half Precision"] -->|"reduces memory<br>for all models"| AllModels
    end
    
    AutoregressiveModel --> MelCodes["Mel Codes"]
    MelCodes --> DiffusionModel["Diffusion Model<br>(DiffusionTts)"]
    DiffusionModel --> MelSpec["Mel Spectrogram"]
    MelSpec --> Vocoder["Vocoder (HifiGAN)"]
    Vocoder --> Audio["Audio Output"]
    
    Presets["Generation Presets"] -->|"controls"| ARSamples["Autoregressive Samples"]
    Presets -->|"controls"| DiffusionIters["Diffusion Iterations"]
    
    ARSamples -->|"affects"| AutoregressiveModel
    DiffusionIters -->|"affects"| DiffusionModel
    
    AllModels["All Models"]
```

- **DeepSpeed** primarily accelerates the autoregressive model
- **KV Cache** speeds up the autoregressive model by caching previous computations
- **Half Precision** reduces memory usage across all models
- **Presets** control the number of samples and iterations for the autoregressive and diffusion models

Sources: [tortoise/api.py:215-223](), [tortoise/api.py:411-426]()

## Streaming for Low Latency

For applications requiring low latency, Tortoise provides a streaming API that can deliver initial audio with latencies under 500ms:

```python
# Generate streaming audio
for audio_chunk in tts.tts_stream("Hello world", voice_samples=voice_samples):
    # Process each chunk as it becomes available
    play_audio(audio_chunk)
```

The streaming implementation works by:
1. Processing text in chunks
2. Generating outputs progressively
3. Applying cross-fading between chunks to ensure smooth transitions

Sources: [tortoise/api_fast.py:311-420](), [tortoise/models/stream_generator.py:722-1001]()

## Platform-Specific Considerations

### Apple Silicon (M1/M2)

On Apple Silicon:
- DeepSpeed is not supported and will be disabled
- You need to install the nightly version of PyTorch
- You may need to set `PYTORCH_ENABLE_MPS_FALLBACK=1` for certain operations

```python
# Apple Silicon setup - DeepSpeed will be automatically disabled
tts = TextToSpeech(kv_cache=True, half=True)  # DeepSpeed flag ignored
```

### Windows

On Windows, using conda for installation is recommended to avoid dependency issues:

```bash
conda create --name tortoise python=3.9 numba inflect
conda activate tortoise
conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia
```

Sources: [README.md:112-135](), [README.md:48-50]()

## Advanced Usage Examples

### Combining All Optimizations

For maximum speed:

```python
# Initialize with all optimizations
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)

# Use the fastest preset
audio = tts.tts_with_preset("Hello world", preset='ultra_fast')
```

### Overriding Preset Parameters

You can override specific parameters of presets for fine-tuned control:

```python
# Use the fast preset but with fewer diffusion iterations
audio = tts.tts_with_preset("Hello world", preset='fast', diffusion_iterations=50)
```

### Measuring Performance

The Real-Time Factor (RTF) is the ratio of generation time to audio duration. An RTF of 1 means real-time generation, while an RTF of 0.5 means generation is twice as fast as real-time.

```python
import time

start_time = time()
audio = tts.tts_with_preset("Hello world", preset='fast')
end_time = time()

# Calculate RTF
duration = audio.shape[1] / 24000  # Audio duration in seconds
rtf = (end_time - start_time) / duration
print(f"RTF: {rtf}")
```

Sources: [tortoise/read_fast.py:68-74](), [README.md:34]()

## Optimization Implementation Details

The optimization techniques are integrated at different levels in the codebase:

1. **DeepSpeed Integration**: The autoregressive model (UnifiedVoice) is configured with DeepSpeed during initialization.

2. **KV Cache**: The autoregressive model is configured to use KV cache during forward passes, storing previous key-value projections.

3. **Half Precision**: PyTorch's automatic mixed precision (`torch.autocast`) is used to enable float16 operations where applicable:

```python
with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=self.half):
    # Model forward pass
```

4. **Batch Processing**: Operations are batched to minimize overhead, with the batch size automatically determined based on available memory.

Sources: [tortoise/api.py:413-414](), [tortoise/api.py:481-483]()

## Troubleshooting Performance Issues

If you encounter performance issues:

1. **Memory Errors**: 
   - Reduce batch size
   - Enable half-precision
   - Use a faster preset

2. **Slow Generation**:
   - Enable all optimizations (DeepSpeed, KV Cache, Half Precision)
   - Use the `ultra_fast` or `fast` preset
   - For long-form text, use `read_fast.py` instead of `read.py`

3. **Quality Issues with Optimizations**:
   - Increase the number of autoregressive samples
   - Increase diffusion iterations
   - Enable conditioning-free diffusion

Sources: [README.md:151-156](), [tortoise/api.py:324-332]()

## Conclusion

Tortoise TTS offers flexible optimization options that can significantly improve inference speed without severely compromising quality. By using DeepSpeed, KV caching, half-precision computation, and the appropriate presets, you can achieve real-time performance even on modest hardware.

For most use cases, the recommended starting point is:
```python
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
audio = tts.tts_with_preset("Your text here", preset='fast')
```

This configuration provides a good balance between quality and performance for most applications.

---

# Page: Examples and Use Cases

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/finetuned/lj/1.mp3](examples/finetuned/lj/1.mp3)
- [examples/finetuned/lj/2.mp3](examples/finetuned/lj/2.mp3)
- [examples/finetuned/lj/3.mp3](examples/finetuned/lj/3.mp3)
- [examples/finetuned/lj/4.mp3](examples/finetuned/lj/4.mp3)
- [tortoise_tts.ipynb](tortoise_tts.ipynb)
- [tortoise_v2_examples.html](tortoise_v2_examples.html)

</details>



This page demonstrates practical examples and real-world applications of Tortoise TTS. It provides concrete code samples, command-line usage patterns, and application scenarios to help users understand how to effectively implement and utilize the system for various text-to-speech tasks.

For information about installation and setup, see [Installation and Setup](#2). For detailed API documentation, refer to [API Reference](#4).

## Usage Patterns and Workflows

Below is a diagram illustrating the typical usage patterns for Tortoise TTS:

```mermaid
graph TD
    TextInput["Text Input"] --> CLI["Command-line Interface"]
    TextInput --> PYAPI["Python API"]
    CLI --> DoTTS["do_tts.py"]
    CLI --> Read["read.py"]
    CLI --> ReadFast["read_fast.py"]
    PYAPI --> TTS["TextToSpeech class"]
    DoTTS --> TTS
    Read --> TTS
    ReadFast --> TTS
    TTS --> Voice["Voice Selection"]
    TTS --> Preset["Quality Preset"]
    Voice --> BuiltIn["Built-in Voice"]
    Voice --> Custom["Custom Voice"]
    BuiltIn --> Generate["Generate Speech"]
    Custom --> Generate
    Preset --> Generate
    Generate --> Audio["Audio Output"]
```

Sources: README.md, tortoise_tts.ipynb

## Command-line Interface Examples

### Single Phrase Generation

The simplest way to use Tortoise TTS is through the `do_tts.py` script for short phrases:

```bash
python tortoise/do_tts.py --text "I'm going to speak this" --voice random --preset fast
```

This will generate a spoken audio file for the provided text using a randomly selected voice and the "fast" quality preset.

### Long-form Text Reading

For reading larger text documents like articles or book chapters:

```bash
python tortoise/read.py --textfile <your text to be read> --voice random
```

This script breaks up the document into sentences, processes them separately, and then combines them into a complete audio file.

### Optimized Long-form Reading

For faster processing of long texts:

```bash
python tortoise/read_fast.py --textfile <your text to be read> --voice random
```

The `read_fast.py` script provides significant performance improvements over `read.py` for longer documents.

Sources: README.md:137-168

## Python API Examples

### Basic API Usage

```python
# Import necessary modules
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio, load_voice

# Initialize the TTS system
tts = TextToSpeech()

# Generate speech with a built-in voice
voice_samples = load_voice('geralt')
pcm_audio = tts.tts_with_preset("Time flies like an arrow; fruit flies like a banana.", 
                                voice_samples=voice_samples, 
                                preset='fast')
```

### Optimized API Usage

```python
# Using DeepSpeed for acceleration
tts = TextToSpeech(use_deepspeed=True)

# Using KV cache for faster inference
tts = TextToSpeech(kv_cache=True)

# Using half-precision for reduced memory usage
tts = TextToSpeech(half=True)

# Combining all optimizations
tts = TextToSpeech(use_deepspeed=True, kv_cache=True, half=True)
pcm_audio = tts.tts_with_preset("Your text here", voice_samples=voice_samples, preset='fast')
```

### Streaming TTS

For applications requiring real-time or progressive audio output:

```python
# Set up socket server for streaming
python tortoise/socket_server.py
```

This listens on port 5000 and can provide audio with < 500ms latency.

Sources: README.md:174-212, tortoise_tts.ipynb:93-107

## Internal Pipeline and Process Flow

The following diagram shows the technical components involved in Tortoise's TTS generation process:

```mermaid
graph TD
    TextInput["Text Input"] --> VoiceBpeTokenizer["VoiceBpeTokenizer"]
    VoiceBpeTokenizer --> TokenIDs["Token IDs"]
    TokenIDs --> UnifiedVoice["UnifiedVoice Model"]
    
    VoiceSamples["Voice Samples"] --> AudioUtils["utils.audio.load_audio()"]
    AudioUtils --> ConditioningEncoder["ConditioningEncoder"]
    ConditioningEncoder --> VoiceLatents["Voice Latents"]
    
    VoiceLatents --> UnifiedVoice
    
    UnifiedVoice --> MelCodes["Mel Codes"]
    MelCodes --> DiffusionTts["DiffusionTts Model"]
    VoiceLatents --> DiffusionTts
    DiffusionTts --> MelSpec["Mel Spectrogram"]
    
    MelSpec --> HifiGAN["HifiGAN Vocoder"]
    HifiGAN --> PCMAudio["PCM Audio"]
    
    CVVP["CVVP Model"] --> MelCodes
```

This diagram illustrates how Tortoise processes text input through tokenization, autoregressive modeling, diffusion decoding, and vocoding to produce the final audio output.

Sources: tortoise_tts.ipynb, README.md:31-34

## Performance Optimization Techniques

Below is a diagram illustrating the various optimization techniques available in Tortoise:

```mermaid
graph TD
    TTS["TextToSpeech Initialization"] --> Standard["Standard Configuration"]
    TTS --> Optimized["Optimized Configuration"]
    Optimized --> DeepSpeed["use_deepspeed=True"]
    Optimized --> KVCache["kv_cache=True"]
    Optimized --> HalfPrecision["half=True"]
    Standard --> HighQuality["High Quality / Slower"]
    Optimized --> LowerQuality["Lower Quality / Faster"]
    HighQuality --> TtsWithPreset["tts_with_preset()"]
    LowerQuality --> TtsWithPreset
    TtsWithPreset --> Audio["Audio Output"]
```

Tortoise offers several optimization strategies:

| Optimization | Description | Performance Impact |
|--------------|-------------|-------------------|
| DeepSpeed | Accelerates computations using model parallelism | 2x faster inference |
| KV Cache | Caches key-value pairs in transformer to avoid recomputation | Significant speed-up for repeated text |
| Half Precision | Uses FP16 instead of FP32 for calculations | Reduced memory usage, faster compute |

### Quality Presets

Tortoise provides quality presets that balance generation speed and output quality:

| Preset | Quality | Speed | Use Case |
|--------|---------|-------|----------|
| ultra_fast | Lowest | Fastest | Quick prototyping, real-time applications |
| fast | Lower | Faster | Most general use cases |
| standard | Medium | Medium | Balance of quality and speed |
| high_quality | Highest | Slowest | Final production output |

Sources: README.md:34, tortoise_tts.ipynb:129-130

## Voice Customization Examples

One of Tortoise's key features is its ability to clone voices from reference audio samples:

```python
from tortoise.api import TextToSpeech
from tortoise.utils.audio import load_audio

# Load your own voice samples (must be 22050Hz WAV files)
custom_voice_samples = [
    load_audio("path/to/sample1.wav", 22050),
    load_audio("path/to/sample2.wav", 22050),
    load_audio("path/to/sample3.wav", 22050)
]

# Initialize the TTS system
tts = TextToSpeech()

# Generate speech with your custom voice
pcm_audio = tts.tts_with_preset(
    "This is spoken in a custom voice that sounds like me!", 
    voice_samples=custom_voice_samples,
    preset='standard'
)
```

Tortoise comes with several built-in voices including:
- angie, daniel, deniro, emma, freeman
- geralt, halle, jlaw, lj, myself
- pat, snakes, tom, train_atkins
- train_dotrice, train_kennard, weaver, william

Sources: tortoise_tts.ipynb:144-150, README.md:5-7

## Real-World Applications

Below is a diagram showing common applications of Tortoise TTS:

```mermaid
graph TD
    TortoiseTTS["Tortoise TTS"] --> ContentCreation["Content Creation"]
    TortoiseTTS --> Accessibility["Accessibility"]
    TortoiseTTS --> Interactive["Interactive Systems"]
    TortoiseTTS --> Entertainment["Entertainment"]
    
    ContentCreation --> Audiobooks["Audiobooks"]
    ContentCreation --> Podcasts["Podcasts"]
    ContentCreation --> VideoNarration["Video Narration"]
    
    Accessibility --> ScreenReaders["Screen Readers"]
    Accessibility --> DocumentConversion["Document Conversion"]
    
    Interactive --> VirtualAssistants["Virtual Assistants"]
    Interactive --> CustomerService["Customer Service"]
    
    Entertainment --> Games["Games"]
    Entertainment --> Animation["Animation"]
    Entertainment --> ArtInstallations["Art Installations"]
```

### Audiobook Creation

```bash
python tortoise/read.py --textfile my_novel.txt --voice train_dotrice --output_path ./my_audiobook.wav
```

### Virtual Assistant Integration

```python
from tortoise.api import TextToSpeech

tts = TextToSpeech(use_deepspeed=True, kv_cache=True)
voice_samples = load_voice('pat')

response_text = "I've scheduled your meeting for tomorrow at 3 PM."
speech = tts.tts_with_preset(response_text, voice_samples=voice_samples, preset='fast')
play_audio(speech)  # Function to play audio in your application
```

### Content Accessibility

```python
# Convert an article to speech
with open('article.txt', 'r') as f:
    article_text = f.read()

tts = TextToSpeech(half=True)
voice_samples = load_voice('lj')
audio = tts.tts_with_preset(article_text, voice_samples=voice_samples, preset='high_quality')
```

Sources: README.md:1-7, tortoise_v2_examples.html:12-86

## Audio Quality Comparisons

Tortoise stands out for its quality compared to other TTS systems:

| System | Naturalness | Voice Variety | Emotional Range | Inference Speed |
|--------|-------------|--------------|----------------|-----------------|
| Tortoise TTS | Very High | Extensive | Strong | Slow to Medium |
| Tacotron2+WaveGlow | Medium | Limited | Limited | Fast |
| Traditional TTS | Low | Very Limited | Minimal | Very Fast |

The strength of Tortoise lies in its multi-voice capabilities and realistic prosody/intonation, though this comes at the cost of slower generation speed.

Sources: tortoise_v2_examples.html:36-68, README.md:29-34

## Docker Deployment Example

For containerized deployment:

```bash
git clone https://github.com/neonbjb/tortoise-tts.git
cd tortoise-tts

docker build . -t tts

docker run --gpus all \
    -e TORTOISE_MODELS_DIR=/models \
    -v /mnt/user/data/tortoise_tts/models:/models \
    -v /mnt/user/data/tortoise_tts/results:/results \
    -v /mnt/user/data/.cache/huggingface:/root/.cache/huggingface \
    -v /root:/work \
    -it tts
```

This provides an interactive terminal in an environment ready for TTS generation.

Example usage within Docker:

```bash
cd app
conda activate tortoise
time python tortoise/do_tts.py \
    --output_path /results \
    --preset ultra_fast \
    --voice geralt \
    --text "Time flies like an arrow; fruit flies like a banana."
```

Sources: README.md:80-110

## API Architecture and Integration Points

The following diagram shows the architecture of Tortoise's API and how different components interact:

```mermaid
graph TD
    Client["Client Application"] --> CLUI["Command Line Interfaces"]
    Client --> API["api.TextToSpeech"]
    Client --> StreamAPI["api.tts_stream()"]
    
    CLUI --> DoTTS["do_tts.py"]
    CLUI --> Read["read.py"]
    CLUI --> ReadFast["read_fast.py"]
    
    DoTTS --> API
    Read --> API
    ReadFast --> API
    
    API --> OptimizationSettings["Optimization Settings"]
    OptimizationSettings --> DeepSpeed["use_deepspeed"]
    OptimizationSettings --> KVCache["kv_cache"]
    OptimizationSettings --> HalfPrecision["half"]
    
    API --> ModelLoader["load_model()"]
    ModelLoader --> ARModel["autoregressive.get_model()"]
    ModelLoader --> DiffModel["diffusion_decoder.get_model()"]
    ModelLoader --> VocoderModel["vocoder.get_model()"]
    
    API --> TTSWithPreset["tts_with_preset()"]
    TTSWithPreset --> Presets["Generation Presets"]
    Presets --> UltraFast["ultra_fast"]
    Presets --> Fast["fast"]
    Presets --> Standard["standard"]
    Presets --> HighQuality["high_quality"]
    
    TTSWithPreset --> TTSGen["tts()"]
    StreamAPI --> TTSGen
    
    TTSGen --> ARGen["autoregressive_generate()"]
    ARGen --> DiffGen["diffusion_generate()"]
    DiffGen --> VocodGen["vocoder_generate()"]
```

This diagram shows how client applications can interact with Tortoise TTS through either the command-line interfaces or directly via the Python API. It also illustrates the internal flow of data through the various models and generation functions.

Sources: README.md:174-212, tortoise_tts.ipynb:93-107

## Platform-Specific Examples

### Apple Silicon Support

For macOS 13+ with M1/M2 chips:

```bash
pip3 install --pre torch torchvision torchaudio --index-url https://download.pytorch.org/whl/nightly/cpu
```

Usage note:
```bash
PYTORCH_ENABLE_MPS_FALLBACK=1 python tortoise/do_tts.py --text "Running on Apple Silicon." --voice random --preset fast
```

Note that DeepSpeed is not supported on Apple Silicon, so the `--use_deepspeed` flag is ignored on these platforms.

Sources: README.md:112-136

## Practical Tips and Best Practices

1. **Voice Selection**: For best results, choose voice samples that are clear, have minimal background noise, and are at least 5-10 seconds in length.

2. **Preset Selection**:
   - Use `ultra_fast` for quick tests and prototyping
   - Use `fast` for most general use cases
   - Use `standard` when quality matters more than speed
   - Use `high_quality` for final production output

3. **Performance Optimization**:
   - Enable DeepSpeed when available for ~2x faster inference
   - Use KV cache to speed up generation of similar texts
   - Use half-precision to reduce memory usage without significant quality loss
   - For long documents, use `read_fast.py` instead of `read.py`

4. **Batch Processing**: When processing multiple text segments, batch them to avoid repeatedly loading models.

5. **Hardware Requirements**: For reasonable performance, an NVIDIA GPU is strongly recommended. CPU-only inference will be extremely slow.

Sources: README.md:43-46, README.md:208-212, tortoise_tts.ipynb:9-13

## Conclusion

Tortoise TTS provides a flexible and high-quality system for text-to-speech generation with exceptional multi-voice capabilities and realistic prosody. While it may not be the fastest TTS system available, its quality and voice customization features make it well-suited for applications where speech naturalness is paramount.

By using the examples, optimization techniques, and best practices outlined in this document, users can effectively implement Tortoise TTS in a wide range of applications from content creation to accessibility and interactive systems.

Sources: README.md:1-7, tortoise_v2_examples.html:12-29

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/finetuned/lj/1.mp3](examples/finetuned/lj/1.mp3)
- [examples/finetuned/lj/2.mp3](examples/finetuned/lj/2.mp3)
- [examples/finetuned/lj/3.mp3](examples/finetuned/lj/3.mp3)
- [examples/finetuned/lj/4.mp3](examples/finetuned/lj/4.mp3)
- [tortoise/models/classifier.py](tortoise/models/classifier.py)
- [tortoise/models/cvvp.py](tortoise/models/cvvp.py)
- [tortoise/models/xtransformers.py](tortoise/models/xtransformers.py)

</details>



This page covers advanced technical aspects of Tortoise TTS including CVVP modeling, voice conditioning, classifier models, and transformer architectures. These topics are intended for developers who want to understand the internal workings of Tortoise at a deeper level or who wish to extend its capabilities. For general performance optimization techniques, see [Performance Optimization](#7).

## Contrastive Voice-Voice Prediction (CVVP)

The CVVP model is a critical component that helps Tortoise determine the quality of synthesized speech by measuring similarity between generated audio and reference voice samples.

### CVVP Architecture and Operation

CVVP uses a contrastive learning approach to create a latent space where similar voices are positioned close together. The model architecture consists of dual encoding pathways:

```mermaid
graph TD
    subgraph "CVVP Architecture"
        MelCond["Reference Mel\nSpectrogram"] --> CEmb["Conditioning\nEmbedding"]
        CEmb --> CTrans["Conditioning\nTransformer"]
        CTrans --> CLat["Conditioning\nLatents"]

        MelInp["Generated Mel\nSpectrogram/Codes"] --> SEmb["Speech\nEmbedding"]
        SEmb --> STrans["Speech\nTransformer"]
        STrans --> SLat["Speech\nLatents"]

        CLat --> Norm1["L2 Normalization"]
        SLat --> Norm2["L2 Normalization"]
        
        Norm1 --> Sim["Cosine Similarity"]
        Norm2 --> Sim
        
        Sim --> Score["Similarity Score"]
    end
```

The CVVP model works by:
1. Encoding reference voice samples into a conditioning latent
2. Encoding generated or target speech into a speech latent
3. Comparing these latents with cosine similarity to determine voice similarity

During inference, CVVP can be used to select the highest quality outputs from multiple candidates.

Sources: [tortoise/models/cvvp.py:64-136](tortoise/models/cvvp.py:64-136)

### CollapsingTransformer in CVVP

A key component in CVVP is the `CollapsingTransformer`, which converts sequential data into fixed-length embeddings:

```mermaid
graph LR
    subgraph "CollapsingTransformer"
        Input["Input Sequence\n(B, L, D)"] --> Transformer["Continuous\nTransformer"]
        Transformer --> Permute["Permute\n(B, D, L)"]
        Permute --> PreCombiner["Pre-Combiner\n(Conv1d + AttentionBlock)"]
        PreCombiner --> PermBack["Permute Back\n(B, L, D)"]
        PermBack --> Mask["Optional\nMasking (Training)"] 
        Mask --> MaskedMean["Masked Mean"]
        MaskedMean --> Output["Fixed-Size\nEmbedding (B, D)"]
    end
```

This architecture enables CVVP to handle variable-length audio inputs and reduce them to fixed-dimension latent vectors for comparison.

Sources: [tortoise/models/cvvp.py:19-51](tortoise/models/cvvp.py:19-51)

## Advanced Voice Conditioning

Tortoise uses sophisticated techniques to condition generated speech on reference voice samples.

### Voice Conditioning Flow

```mermaid
graph TD
    subgraph "Voice Conditioning System"
        VoiceSamples["Voice Samples"] --> AudioProc["Audio\nPreprocessing"]
        AudioProc --> CondEncoder["Conditioning\nEncoder"]
        CondEncoder --> CondLatents["Conditioning\nLatents"]
        
        CondLatents --> ARModel["Autoregressive\nModel (UnifiedVoice)"]
        CondLatents --> DiffModel["Diffusion\nDecoder"]
        
        Text["Text Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> ARModel
        
        ARModel --> MelCodes["Mel Codes"]
        MelCodes --> DiffModel
        DiffModel --> MelSpec["Mel Spectrogram"]
        MelSpec --> Vocoder["Vocoder"]
        Vocoder --> Audio["Audio Output"]
        
        CVVP["CVVP Model"] -- "Candidate\nSelection" --> MelCodes
    end
```

The voice conditioning system leverages the conditioning latents at multiple stages of the generation pipeline, influencing both the autoregressive model and the diffusion decoder to maintain consistent voice characteristics.

Sources: [tortoise/models/cvvp.py](tortoise/models/cvvp.py)

## Transformer Architectures in Tortoise

Tortoise utilizes advanced transformer architectures throughout its system, with several specialized implementations.

### Encoder-Decoder Architecture

```mermaid
graph TD
    subgraph "Transformer Components"
        Input["Input\nEmbeddings"] --> PosEmb["Positional\nEmbeddings"]
        PosEmb --> Encoder["Encoder"]
        
        subgraph "Encoder Block"
            SAN["Self-Attention"] --> FF1["Feed Forward"]
        end
        
        Encoder --> Decoder["Decoder"]
        
        subgraph "Decoder Block"
            SAN2["Self-Attention"] --> CAN["Cross-Attention"]
            CAN --> FF2["Feed Forward"]
        end
        
        Decoder --> Output["Output\nProjection"]
    end
```

### Advanced Attention Mechanisms

Tortoise implements several specialized attention mechanisms:

1. **Rotary Positional Embedding (RoPE)**: Encodes position information directly in the key/query vectors
2. **Relative Positional Bias**: Adds learned bias terms based on the relative position of tokens
3. **Alibi Positional Bias**: Provides position information through attention bias terms

These mechanisms help the model handle sequence information more effectively than standard positional embeddings.

Sources: [tortoise/models/xtransformers.py:264-286](tortoise/models/xtransformers.py:264-286), [tortoise/models/xtransformers.py:146-186](tortoise/models/xtransformers.py:146-186), [tortoise/models/xtransformers.py:189-226](tortoise/models/xtransformers.py:189-226)

### Specialized Transformer Components

Tortoise implements several advanced architectural components:

1. **GRU Gating**: Alternative to residual connections for more controlled information flow
2. **Scale Norm and RMS Norm**: Alternative normalization techniques with better properties for deep transformers
3. **GLU Variants**: Gated variants of feed-forward networks for more expressivity

Sources: [tortoise/models/xtransformers.py:429-474](tortoise/models/xtransformers.py:429-474), [tortoise/models/xtransformers.py:323-363](tortoise/models/xtransformers.py:323-363)

## Audio Classification Models

Tortoise includes audio classification capabilities used for various internal tasks.

### AudioMiniEncoder Architecture

```mermaid
graph TD
    subgraph "AudioMiniEncoder"
        Input["Input\nSpectrogram"] --> InitConv["Initial Conv1d"]
        InitConv --> ResBlocks["ResBlock\nStack"]
        ResBlocks --> Downsample["Downsample\nx Depth"]
        Downsample --> Norm["Normalization"]
        Norm --> SiLU["SiLU Activation"]
        SiLU --> FinalConv["Final Conv1d"]
        FinalConv --> AttBlocks["Attention\nBlocks"]
        AttBlocks --> Output["Output\nEmbedding"]
    end
```

The `AudioMiniEncoder` serves as a backbone for audio classification tasks in Tortoise. It consists of:
1. Initial convolutional layer
2. Stack of ResBlocks with progressive downsampling
3. Normalization and activation layers
4. Final attention blocks for global context

Sources: [tortoise/models/classifier.py:78-120](tortoise/models/classifier.py:78-120)

### Classifier Head for Audio Signals

Tortoise includes a classifier head that can be attached to the AudioMiniEncoder:

```mermaid
graph LR
    subgraph "AudioMiniEncoderWithClassifierHead"
        Audio["Audio\nInput"] --> Encoder["AudioMiniEncoder"]
        Encoder --> Embedding["Audio\nEmbedding"]
        Embedding --> Linear["Linear\nClassifier Head"]
        Linear --> Logits["Class\nLogits"]
        
        Labels["Optional\nLabels"] --> Loss["Cross Entropy\nLoss"]
        Logits --> Loss
    end
```

This classifier includes a specialized handling for zero labels, distributing probability mass across classes to compensate for dataset noise.

Sources: [tortoise/models/classifier.py:123-148](tortoise/models/classifier.py:123-148)

## ResBlock Architecture in Detail

Tortoise uses ResBlocks as a key building block in many of its model components:

```mermaid
graph TD
    subgraph "ResBlock Architecture"
        Input["Input"] --> InLayers["In Layers\n(Norm + SiLU + Conv)"]
        InLayers --> OutLayers["Out Layers\n(Norm + SiLU + Dropout + Conv)"]
        OutLayers --> AddSkip["Add Skip\nConnection"]
        Input --> SkipConn["Skip Connection\n(Identity or Conv)"]
        SkipConn --> AddSkip
        AddSkip --> Output["Output"]
        
        Updown["Optional\nUp/Downsampling"] -- "Modifies path" --> InLayers
        Updown -- "Modifies path" --> Input
    end
```

The ResBlock allows for flexible design with options for:
- Input/output channel count adjustment
- Up or downsampling
- Kernel size customization
- Various normalization techniques

Sources: [tortoise/models/classifier.py:7-75](tortoise/models/classifier.py:7-75)

## Advanced Training and Inference Techniques

### CVVP Training Process

The CVVP model is trained using a contrastive learning approach:

```mermaid
graph TD
    subgraph "CVVP Training"
        Batch["Batch of Voice\nSamples"] --> CondEmbs["Conditioning\nEmbeddings"]
        Batch --> SpeechEmbs["Speech\nEmbeddings"]
        
        CondEmbs --> SimMatrix["Similarity\nMatrix"]
        SpeechEmbs --> SimMatrix
        
        SimMatrix --> Labels["Identity Matrix\n(Target Labels)"]
        
        SimMatrix --> Loss1["Row-wise\nCross Entropy"]
        SimMatrix --> Loss2["Column-wise\nCross Entropy"]
        
        Loss1 --> AvgLoss["Average\nLoss"]
        Loss2 --> AvgLoss
        
        AvgLoss --> Backprop["Backpropagation"]
    end
```

During training, CVVP learns to:
1. Maximize similarity for matching voice sample pairs (diagonal elements)
2. Minimize similarity for non-matching pairs (off-diagonal elements)
3. Create a discriminative latent space for voice characteristics

Sources: [tortoise/models/cvvp.py:105-134](tortoise/models/cvvp.py:105-134)

### CVVP Inference and Sample Selection

During inference, CVVP is used to evaluate and select the best outputs:

```mermaid
graph LR
    subgraph "CVVP Inference"
        RefMel["Reference\nMel"] --> CondEmbed["Conditioning\nEmbedding"]
        
        Cand1["Candidate 1"] --> SpeechEmb1["Speech\nEmbedding 1"]
        Cand2["Candidate 2"] --> SpeechEmb2["Speech\nEmbedding 2"]
        CandN["Candidate N"] --> SpeechEmbN["Speech\nEmbedding N"]
        
        CondEmbed --> Sim1["Similarity 1"]
        CondEmbed --> Sim2["Similarity 2"]
        CondEmbed --> SimN["Similarity N"]
        
        SpeechEmb1 --> Sim1
        SpeechEmb2 --> Sim2
        SpeechEmbN --> SimN
        
        Sim1 --> Rank["Ranking"]
        Sim2 --> Rank
        SimN --> Rank
        
        Rank --> Best["Best\nCandidate"]
    end
```

This process allows Tortoise to generate multiple candidate outputs and select the one that best matches the reference voice characteristics.

Sources: [tortoise/models/cvvp.py:105-126](tortoise/models/cvvp.py:105-126)

## Advanced Configuration Options

Tortoise provides several advanced configuration options for both training and inference:

| Parameter | Description | Component | Impact |
|-----------|-------------|-----------|--------|
| `cond_mask_percentage` | Percentage of conditioning features to mask during training | CVVP | Increases robustness to partial information |
| `speech_mask_percentage` | Percentage of speech features to mask during training | CVVP | Makes model more robust to audio variations |
| `latent_multiplier` | Scaling factor for latent dimension | CVVP | Controls capacity of voice representation |
| `rotary_emb_dim` | Dimension for rotary positional embeddings | Transformers | Affects model's ability to capture positional information |
| `alibi_pos_bias` | Whether to use ALiBi positional bias | Transformers | Alternative position encoding method |
| `use_rmsnorm` | Whether to use RMSNorm instead of LayerNorm | Transformers | Can improve training stability |
| `glu` | Whether to use GLU variants in feed-forward networks | Transformers | Can increase model expressivity |

These options allow for fine-grained control over model behavior and can be adjusted based on specific use cases and requirements.

Sources: [tortoise/models/cvvp.py:64-79](tortoise/models/cvvp.py:64-79), [tortoise/models/xtransformers.py:732-866](tortoise/models/xtransformers.py:732-866)

## Integration with Core Tortoise Pipeline

The advanced components described in this page integrate with the core Tortoise pipeline as follows:

```mermaid
graph TD
    subgraph "Integration with Core Pipeline"
        Text["Text Input"] --> Tokenizer["Tokenizer"]
        Tokenizer --> ARModel["Autoregressive\nModel"]
        
        Voice["Voice\nSamples"] --> CondEncoder["Conditioning\nEncoder"]
        CondEncoder --> Condition["Voice\nConditioning"]
        
        Condition --> ARModel
        ARModel --> Candidates["Multiple\nCandidate\nOutputs"]
        
        Condition --> CVVP["CVVP Model"]
        Candidates --> CVVP
        CVVP --> Selected["Selected\nBest Output"]
        
        Selected --> DiffModel["Diffusion\nModel"]
        Condition --> DiffModel
        DiffModel --> MelSpec["Mel\nSpectrogram"]
        
        MelSpec --> Vocoder["Vocoder"]
        Vocoder --> Audio["Final Audio"]
    end
```

This integration allows Tortoise to leverage its advanced components to produce high-quality, voice-matched speech synthesis.

Sources: [tortoise/models/cvvp.py](tortoise/models/cvvp.py)

## Extending Tortoise with Advanced Features

Developers looking to extend Tortoise with advanced features should consider these integration points:

1. **Custom Voice Conditioning**: Modify the conditioning encoder or how conditioning is applied in the generation pipeline
2. **Enhanced CVVP Models**: Create more sophisticated voice matching algorithms by extending the CVVP architecture
3. **Transformer Optimizations**: Implement specialized attention mechanisms or positional encoding schemes
4. **Custom Classifiers**: Develop specialized audio classifiers for specific voice characteristics

Understanding these advanced topics provides the foundation necessary for extending Tortoise's capabilities beyond its default configuration.

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides guidelines for contributing to the Tortoise TTS project. It covers setting up a development environment, understanding the project structure, coding standards, testing procedures, and the process for submitting contributions. This guide is intended for developers who want to contribute code, documentation, bug reports, or other improvements to the Tortoise TTS codebase.

For a high-level overview of Tortoise TTS, see [Tortoise TTS Overview](#1).

## Getting Started

### Setting Up Development Environment

To contribute to Tortoise TTS, you'll need to set up a local development environment. Follow these steps:

1. **Fork the repository**: Create your own fork of the [Tortoise TTS repository](https://github.com/neonbjb/tortoise-tts).

2. **Clone your fork**:
   ```bash
   git clone https://github.com/your-username/tortoise-tts.git
   cd tortoise-tts
   ```

3. **Set up a development environment**:

   For most developers, using conda is recommended, especially on Windows:
   ```bash
   conda create --name tortoise python=3.9 numba inflect
   conda activate tortoise
   conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia
   conda install transformers=4.29.2
   python setup.py develop
   ```

   The `develop` mode installs the package in a way that allows you to modify the code without reinstalling.

4. **Set up pre-commit hooks** (recommended):
   ```bash
   pip install pre-commit
   pre-commit install
   ```

### Development Workflow Diagram

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E -->|"Tests Pass"| F["Commit Changes"]
    E -->|"Tests Fail"| D
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I -->|"Changes Requested"| D
    I -->|"Approved"| J["Merge to Main"]
```

Sources: README.md

## Project Structure

Tortoise TTS is organized into several key modules. Understanding this structure will help you locate areas where you can contribute effectively.

### Core Components Diagram

```mermaid
graph TD
    subgraph "TortoiseAPI" 
        A["api.py - TextToSpeech Class"]
        B["api_fast.py - Optimized API"]
        C["tts_stream.py - Streaming API"]
    end

    subgraph "Models"
        D["autoregressive.py - UnifiedVoice Model"]
        E["diffusion_decoder.py - DiffusionTts"]
        F["vocoder.py - HiFiGAN Vocoder"]
    end

    subgraph "Utils"
        G["audio.py - Audio Processing"]
        H["text.py - Text Processing"]
        I["tokenizer.py - VoiceBpeTokenizer"]
    end

    subgraph "CLI"
        J["do_tts.py - Single Text Generation"]
        K["read.py - Long Text Processing"]
        L["read_fast.py - Optimized Reading"]
        M["socket_server.py - Streaming Server"]
    end

    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> D
    B --> E
    B --> F
    
    C --> A
    
    J --> A
    K --> A
    L --> B
    M --> C
```

Sources: README.md

### Key Areas for Contribution

1. **Core Models**: Improvements to the autoregressive model, diffusion decoder, or vocoder
2. **Optimization**: Performance enhancements through DeepSpeed, KV caching, or other techniques
3. **API and Interfaces**: Enhancements to the API or command-line tools
4. **Documentation**: Improvements to code comments, README, or other documentation
5. **Testing**: Adding or improving tests

## Coding Standards and Guidelines

### Code Style

Tortoise TTS follows standard Python coding practices:

1. **PEP 8**: Follow the [PEP 8](https://peps.python.org/pep-0008/) style guide for Python code.
2. **Docstrings**: Use docstrings for all public functions, classes, and methods. Include parameter descriptions and return types.
   ```python
   def function_name(param1, param2):
       """
       Brief description of function.
       
       Args:
           param1: Description of param1
           param2: Description of param2
           
       Returns:
           Description of return value
       """
       # Function code here
   ```
3. **Type Hints**: Use type hints where possible to improve code readability and enable better IDE support.

### Pull Request Process

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant R as "Repository"
    participant M as "Maintainer"
    
    C->>C: Fork Repository
    C->>C: Create Feature Branch
    C->>C: Make Changes
    C->>C: Run Tests
    C->>C: Commit Changes
    C->>R: Push and Open PR
    R->>M: Notify of New PR
    M->>R: Review Code
    alt Changes Requested
        R->>C: Request Changes
        C->>C: Make Requested Changes
        C->>R: Update PR
    else Approved
        M->>R: Approve and Merge
        R->>C: Notify of Merge
    end
```

Sources: README.md

## Contributing Code

### Best Practices

1. **Keep changes focused**: Make pull requests focused on a single issue or feature.
2. **Write meaningful commit messages**: Use clear, descriptive commit messages that explain what changes were made and why.
3. **Add tests**: Include tests for new features or bug fixes.
4. **Update documentation**: Ensure documentation is updated to reflect your changes.

### Submitting a Pull Request

1. **Create a branch**: Create a branch in your fork for your contribution.
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**: Implement your changes, following the coding standards outlined above.

3. **Test your changes**: Ensure all tests pass and add new tests if needed.

4. **Commit your changes**: Use clear commit messages.
   ```bash
   git commit -m "Add feature: description of your feature"
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Create a pull request**: Use the GitHub interface to create a pull request from your branch to the main repository.

7. **Describe your changes**: In the pull request description, explain:
   - What changes you've made
   - Why you've made them
   - How they've been tested
   - Any issues they address (reference issue numbers with #)

## Testing

### Running Tests

Tortoise TTS uses standard Python testing practices. To run tests:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_specific_file.py

# Run with coverage report
pytest --cov=tortoise
```

### Writing Tests

When adding new features, include tests that verify:

1. The feature works as expected
2. Edge cases are handled properly
3. Error conditions are handled gracefully

Place test files in the `tests/` directory, following the existing structure.

## Contributing Documentation

Documentation improvements are highly valued contributions. Areas for documentation include:

1. **Code comments**: Improve docstrings and inline comments
2. **README and guides**: Enhance installation instructions, usage examples, or troubleshooting tips
3. **Wiki pages**: Add or improve wiki documentation

## Optimization Contributions

For performance optimization contributions, include benchmarks that demonstrate improvements:

```
Before optimization:
- Time: X seconds
- Memory: Y MB

After optimization:
- Time: X' seconds
- Memory: Y' MB
```

### Optimization Workflow

```mermaid
graph TD
    A["Identify Performance Bottleneck"] --> B["Profile Code"]
    B --> C["Implement Optimization"]
    C --> D["Benchmark Results"]
    D --> E["Document Improvements"]
    E --> F["Submit Pull Request"]
```

Sources: README.md

## Model Improvement Contributions

When contributing improvements to the core models (autoregressive model, diffusion decoder, vocoder), include:

1. **Theoretical basis**: Explain the theoretical foundation for your changes
2. **Quality metrics**: Provide objective metrics showing improvement
3. **Audio samples**: If possible, include links to before/after audio samples

### Model Architecture Contribution Areas

```mermaid
graph TD
    subgraph "Contribution Areas"
        A["Autoregressive Model"]
        B["Diffusion Decoder"]
        C["HiFiGAN Vocoder"]
        D["Voice Conditioning"]
        E["Text Processing"]
    end
    
    A -->|"Improves"| F["Text to Mel Code Generation"]
    B -->|"Improves"| G["Mel Code to Spectrogram"]
    C -->|"Improves"| H["Spectrogram to Waveform"]
    D -->|"Enhances"| I["Voice Cloning Quality"]
    E -->|"Enhances"| J["Text Comprehension"]
```

Sources: README.md

## Community Guidelines

### Communication

- **Be respectful**: Treat all community members with respect.
- **Be constructive**: Provide constructive feedback on issues and pull requests.
- **Be patient**: Maintainers are often volunteers and may not respond immediately.

### Issue Reporting

When reporting an issue:

1. **Check existing issues**: Ensure the issue hasn't already been reported.
2. **Provide details**: Include:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details (OS, Python version, dependencies)
   - Screenshots or logs if applicable

Use this template for bug reports:

```
## Description
[Clear description of the issue]

## Steps to Reproduce
1. [First step]
2. [Second step]
3. [and so on...]

## Expected Behavior
[What you expected to happen]

## Actual Behavior
[What actually happened]

## Environment
- OS: [e.g. Windows 10, Ubuntu 20.04]
- Python version: [e.g. 3.9.7]
- Tortoise TTS version: [e.g. git commit hash]
- GPU: [e.g. NVIDIA RTX 3080]
```

## License Compliance

Tortoise TTS is licensed under the Apache 2.0 license. All contributions must comply with this license. By submitting a pull request, you agree to license your contributions under the same license.

## Acknowledgments

As noted in the README, Tortoise TTS builds upon the work of many other open-source projects and researchers. When contributing, please respect the work of others and provide proper attribution when using external code or ideas.

Sources: README.md, LICENSE