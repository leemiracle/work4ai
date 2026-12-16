<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Audio Transcription CLI · fetched 2026-11-26 -->

# Audio Transcription CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/download_audio_samples.py](examples/audio-transcription-cli/download_audio_samples.py)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/pyproject.toml](examples/audio-transcription-cli/pyproject.toml)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/audio_playback.py](examples/audio-transcription-cli/src/audio_transcription_cli/audio_playback.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/audio_preprocessing.py](examples/audio-transcription-cli/src/audio_transcription_cli/audio_preprocessing.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/platform_utils.py](examples/audio-transcription-cli/src/audio_transcription_cli/platform_utils.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/raw_transcript_logger.py](examples/audio-transcription-cli/src/audio_transcription_cli/raw_transcript_logger.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py](examples/audio-transcription-cli/src/audio_transcription_cli/text_cleaner.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [examples/audio-transcription-cli/uv.lock](examples/audio-transcription-cli/uv.lock)
- [examples/browser-control/src/browser_control/evaluate.py](examples/browser-control/src/browser_control/evaluate.py)
- [examples/car-maker-identification/src/car_maker_identification/evaluate.py](examples/car-maker-identification/src/car_maker_identification/evaluate.py)
- [examples/voice-chat/src/voice_chat/audio_example.py](examples/voice-chat/src/voice_chat/audio_example.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This document describes the audio transcription CLI tool located in [examples/audio-transcription-cli/]() [examples/audio-transcription-cli/README.md:1-7](), which demonstrates real-time speech-to-text transcription using the LFM2.5-Audio-1.5B model with `llama.cpp` [examples/audio-transcription-cli/README.md:7-9](). The tool processes audio files locally without requiring internet connectivity or cloud services [examples/audio-transcription-cli/README.md:15-18]().

For information about other audio capabilities, see [Audio Models](#3.3). For general `llama.cpp` deployment patterns, see [llama.cpp Local Inference](#4.1). For other CLI tools, see [Invoice Parser](#6.1.1) and [Meeting Summarization](#6.1.3).

Sources: [examples/audio-transcription-cli/README.md:1-18]()

---

## Overview

The audio transcription CLI is a local-first command-line application that converts audio files to text using automatic speech recognition (ASR) [examples/audio-transcription-cli/README.md:7-16](). It leverages specialized `llama.cpp` builds with audio support to run the LFM2.5-Audio-1.5B model entirely on the user's machine [examples/audio-transcription-cli/README.md:7-16]().

**Key Characteristics:**
- **Zero network dependency**: All processing occurs locally on hardware [examples/audio-transcription-cli/README.md:73-75]().
- **Real-time capable**: Suitable for edge deployment on smartphones, self-driving cars, and smart home devices [examples/audio-transcription-cli/README.md:9-16]().
- **Platform support**: Supports `android-arm64`, `macos-arm64`, `ubuntu-arm64`, and `ubuntu-x64` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:19-19]().
- **Automatic Setup**: Downloads necessary model files and platform-specific binaries from Hugging Face via `ModelDownloader` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-126]().
- **Optional audio playback**: Can play audio while transcribing via `--play-audio` flag using background threads [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:87-90]().

Sources: [examples/audio-transcription-cli/README.md:7-78](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-126](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:87-90]()

---

## System Architecture

```mermaid
graph TB
    subgraph "User Space"
        AudioFile["AudioFile<br/>(.mp3 / .wav)"]
        CLI["transcribe CLI<br/>audio_transcription_cli.transcribe:cli"]
        Output["Text Output<br/>(Console)"]
    end
    
    subgraph "Python Application Layer"
        Config["Config<br/>audio_transcription_cli.config:Config"]
        LFM2AudioWrapper["LFM2AudioWrapper<br/>audio_transcription_cli.model_wrapper:LFM2AudioWrapper"]
        AudioChunker["AudioChunker<br/>audio_transcription_cli.audio_preprocessing:AudioChunker"]
        ModelDownloader["ModelDownloader<br/>audio_transcription_cli.model_downloader:ModelDownloader"]
    end
    
    subgraph "llama.cpp Runtime"
        LlamaAudioBin["llama-liquid-audio-cli<br/>(specialized runner)"]
        MainModel["LFM2.5-Audio-1.5B-Q8_0.gguf"]
        AudioEncoder["mmproj-LFM2.5-Audio-1.5B-Q8_0.gguf"]
        AudioDecoder["vocoder-LFM2.5-Audio-1.5B-Q8_0.gguf"]
        Tokenizer["tokenizer-LFM2.5-Audio-1.5B-Q8_0.gguf"]
    end
    
    AudioFile --> CLI
    CLI --> LFM2AudioWrapper
    LFM2AudioWrapper --> AudioChunker
    LFM2AudioWrapper --> ModelDownloader
    AudioChunker --> LlamaAudioBin
    ModelDownloader --> LlamaAudioBin
    
    LlamaAudioBin --> MainModel
    LlamaAudioBin --> AudioEncoder
    LlamaAudioBin --> AudioDecoder
    LlamaAudioBin --> Tokenizer
    
    LlamaAudioBin --> LFM2AudioWrapper
    LFM2AudioWrapper --> Output
```

**Diagram: Audio Transcription CLI Architecture**

The architecture consists of three layers:
1. **User Space**: Audio input and console text output handled by `audio_transcription_cli.transcribe:cli` [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:80-128]()
2. **Python Application Layer**: Orchestrates model execution, handles chunking via `AudioChunker` [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:8-10](), and manages settings via `Config` [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-75]()
3. **llama.cpp Runtime**: Specialized builds with four component artifacts (`-m`, `-mm`, `-mv`, `--tts-speaker-file`) for audio processing [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:128-152]()

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:8-10](), [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:10-75](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:128-152](), [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py:80-128]()

---

## Core Components

### LFM2.5-Audio-1.5B Model Files

The audio transcription CLI uses LFM2.5-Audio-1.5B, a multimodal model supporting ASR and TTS capabilities [examples/audio-transcription-cli/README.md:7-9](). The model is distributed in GGUF format with four separate files managed by the `ModelDownloader` class [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:24-31]():

| Role | Filename Prefix | Purpose |
|------|-----------------|---------|
| `model` | (none) | Main language model backbone (`LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:27-27]() |
| `mmproj` | `mmproj-` | Multimodal audio projection encoder (`mmproj-LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:28-28]() |
| `vocoder` | `vocoder-` | Vocoder model for audio generation/decoding (`vocoder-LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:29-29]() |
| `tokenizer` | `tokenizer-` | Speaker and text tokenizer file (`tokenizer-LFM2.5-Audio-1.5B-{quant}.gguf`) [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:30-30]() |

**Quantization Variants**: The `ModelDownloader` supports `Q4_0` (~1.1 GB), `Q8_0` (~1.8 GB, default), and `F16` (~3.3 GB) total sizes across the four GGUF files [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:19-24]().

### llama.cpp Audio Support

The CLI relies on specialized `llama.cpp` builds (`llama-liquid-audio`) that implement audio operators required by LFM2.5-Audio-1.5B [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:21-23](). 

**Binary Name**: `llama-liquid-audio-cli` located under `runners/{platform}/llama-liquid-audio-{platform}/` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:41-54]()

**Platform Detection**: The utility `get_platform_info()` detects the system and architecture (e.g., `macos-arm64`, `ubuntu-x64`) to download and invoke the correct compiled binary [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:37-39]()

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:15-83](), [examples/audio-transcription-cli/src/audio_transcription_cli/config.py:19-24]()

---

## Installation and Setup

### Prerequisites

The audio transcription CLI requires:
- **uv**: Python package and dependency manager [examples/audio-transcription-cli/README.md:29-29]()
- **Python >= 3.12**: Specified in project configuration [examples/audio-transcription-cli/pyproject.toml:9-9]()
- **Supported platform**: `android-arm64`, `macos-arm64`, `ubuntu-arm64`, or `ubuntu-x64` [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:19-19]()

### Installation Steps

```bash
# 1. Clone repository
git clone https://github.com/Liquid4All/cookbook.git
cd cookbook/examples/audio-transcription-cli

# 2. Download audio samples
uv run download_audio_samples.py

# 3. Run transcription
uv run transcribe --audio './audio-samples/barackobamafederalplaza.mp3' --play-audio
```

Sources: [examples/audio-transcription-cli/README.md:21-57](), [examples/audio-transcription-cli/pyproject.toml:9-17]()

---

## Implementation Details

### Model Wrapper and Execution

The `LFM2AudioWrapper` class manages interaction with the `llama-liquid-audio-cli` binary. It constructs command line arguments via `ModelDownloader.get_model_command()` and executes the subprocess with a 30-second timeout [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:52-63]().

```mermaid
sequenceDiagram
    participant CLI as Transcribe CLI (transcribe.py)
    participant Wrapper as LFM2AudioWrapper (model_wrapper.py)
    participant Downloader as ModelDownloader (model_downloader.py)
    participant Bin as llama-liquid-audio-cli
    
    CLI->>Wrapper: transcribe_audio_file(path)
    Wrapper->>Downloader: get_model_command(path)
    Downloader-->>Wrapper: command argument list
    Wrapper->>Bin: subprocess.run(cmd, capture_output=True)
    Bin-->>Wrapper: stdout (bytes)
    Wrapper->>Wrapper: _parse_output(stdout)
    Wrapper->>Wrapper: _clean_transcription(text)
    Wrapper-->>CLI: Final Clean Transcription Text
```

**Diagram: Inference Execution Flow**

The wrapper parses raw stdout bytes, checks for the `GENERATED_TEXT_MARKER` (`=== GENERATED TEXT ===`), strips out loading messages or performance counters, and cleans artifacts like `Perform ASR.`, `<s>`, or `[INST]` tags [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:17-182]().

Sources: [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py:12-183](), [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py:128-152]()

---

## llama.cpp CLI Patterns

The specialized `llama-liquid-audio-cli` binary can also be invoked directly via shell scripts as provided in [examples/audio-transcription-cli/examples.sh]() [examples/audio-transcription-cli/README.md:96-108]().

### ASR Pattern
```sh
./llama-liquid-audio-cli \
    -m $CKPT/LFM2.5-Audio-1.5B-Q8_0.gguf \
    -mm $CKPT/mmproj-LFM2.5-Audio-1.5B-Q8_0.gguf \
    -mv $CKPT/vocoder-LFM2.5-Audio-1.5B-Q8_0.gguf \
    --tts-speaker-file $CKPT/tokenizer-LFM2.5-Audio-1.5B-Q8_0.gguf \
    -sys "Perform ASR." \
    --audio $INPUT_WAV
```

Sources: [examples/audio-transcription-cli/examples.sh:40-47]()

---

## Community and Support

For issues, questions, or contributions related to the audio transcription CLI:
- **Discord**: [Liquid AI Discord Community](https://discord.com/invite/liquid-ai) [examples/audio-transcription-cli/README.md:3-3]()
- **Documentation**: [Liquid AI Documentation](https://docs.liquid.ai/lfm)

Sources: [examples/audio-transcription-cli/README.md:3-3]()

---

