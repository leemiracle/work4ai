<!-- source: DeepWiki mcp.deepwiki.com · repo jhj0517/Whisper-WebUI · page 1 Overview · fetched 2026-11-25 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [app.py](app.py)
- [requirements.txt](requirements.txt)

</details>



Whisper-WebUI is a Gradio-based web interface for OpenAI's Whisper automatic speech recognition (ASR) system. The application provides audio transcription, translation, and processing capabilities through a modular architecture that supports multiple Whisper implementations and optional audio processing stages.

The system is implemented in [app.py]() as the main orchestrator, coordinating between Gradio UI components and backend processing modules. All runtime parameters are configured via [configs/default_parameters.yaml]() and UI localization is handled through [configs/translation.yaml]().

## Key Features

**Multiple Whisper Implementations:**
- `openai/whisper` - Original implementation
- `faster-whisper` - Default, optimized with CTranslate2 (4-5x faster, 50% less VRAM)
- `insanely-fast-whisper` - Highly optimized variant

**Input Sources:**
- File uploads (audio/video formats via FFmpeg)
- YouTube URLs (via `pytubefix`)
- Microphone recording (Gradio `gr.Microphone`)

**Output Formats:**
- SRT (SubRip)
- WebVTT (Web Video Text Tracks)
- TXT (plain text, no timestamps)
- LRC (synchronized lyrics)

**Audio Processing Modules:**
- `SileroVAD` - Voice Activity Detection for noise filtering
- `MusicSeparator` - BGM separation using UVR models
- `Diarizer` - Speaker identification using pyannote models

**Translation Services:**
- Speech-to-text translation (Whisper's built-in English translation)
- Text-to-text translation via `NLLBInference` (local NLLB models)
- Text-to-text translation via `DeepLAPI` (cloud-based DeepL API)

Sources: [README.md:1-35](), [app.py:1-48]()

## System Architecture

### Application Layer Architecture

The `App` class in [app.py:24-331]() serves as the main orchestrator. It initializes core components and constructs the Gradio interface with five tabs.

**Core Components Initialization:**

```mermaid
graph TB
    App["App class<br/>app.py:24-331"]
    
    App --> WhisperInf["self.whisper_inf<br/>WhisperFactory.create_whisper_inference()"]
    App --> NLLBInf["self.nllb_inf<br/>NLLBInference"]
    App --> DeepLAPI["self.deepl_api<br/>DeepLAPI"]
    App --> I18N["self.i18n<br/>load_yaml(I18N_YAML_PATH)"]
    App --> Params["self.default_params<br/>load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)"]
    
    WhisperInf --> MusicSep["music_separator<br/>MusicSeparator"]
    WhisperInf --> Diarizer["diarizer<br/>Diarizer"]
    WhisperInf --> Pipeline["BaseTranscriptionPipeline"]
```

Sources: [app.py:24-48]()

### Gradio Interface Structure

The Gradio interface is constructed in `App.launch()` with five tabs, each handling different functionality:

| Tab Name | Input Type | Handler Method | Output |
|----------|-----------|----------------|--------|
| File | `gr.Files` | `whisper_inf.transcribe_file()` | Subtitle files |
| Youtube | `gr.Textbox` (URL) | `whisper_inf.transcribe_youtube()` | Subtitle files |
| Mic | `gr.Microphone` | `whisper_inf.transcribe_mic()` | Subtitle files |
| T2T Translation | `gr.Files` (subtitles) | `deepl_api.translate_deepl()` or `nllb_inf.translate_file()` | Translated files |
| BGM Separation | `gr.Files` (audio) | `music_separator.separate_files()` | Instrumental/Vocals |

Sources: [app.py:104-304]()

### Component Dependency Graph

**Main Application Components and Their Dependencies:**

```mermaid
graph LR
    appPy["app.py"]
    
    appPy --> WhisperFactory["modules/whisper/whisper_factory.py<br/>WhisperFactory"]
    appPy --> NLLBInference["modules/translation/nllb_inference.py<br/>NLLBInference"]
    appPy --> DeepLAPI["modules/translation/deepl_api.py<br/>DeepLAPI"]
    
    WhisperFactory --> FasterWhisper["FasterWhisperInference"]
    WhisperFactory --> OriginalWhisper["WhisperInference"]
    WhisperFactory --> InsanelyFast["InsanelyFastWhisperInference"]
    
    FasterWhisper --> BasePipeline["BaseTranscriptionPipeline"]
    OriginalWhisper --> BasePipeline
    InsanelyFast --> BasePipeline
    
    BasePipeline --> SileroVAD["modules/vad/silero_vad.py<br/>SileroVAD"]
    BasePipeline --> MusicSeparator["modules/uvr/music_separator.py<br/>MusicSeparator"]
    BasePipeline --> Diarizer["modules/diarize/diarizer.py<br/>Diarizer"]
```

Sources: [app.py:1-22](), [app.py:29-42]()

## Modular Processing Pipeline

The transcription pipeline is implemented through `BaseTranscriptionPipeline` and its concrete implementations. The pipeline consists of optional pre-processing, core transcription, and optional post-processing stages.

### Pipeline Execution Flow

**Audio Processing Stages:**

```mermaid
flowchart TB
    Input["Audio Input<br/>(file/youtube/mic)"]
    
    Input --> BGMCheck{BGM Separation<br/>Enabled?}
    BGMCheck -->|Yes| BGMSep["MusicSeparator.separate()<br/>UVR models"]
    BGMCheck -->|No| VADCheck
    BGMSep --> VADCheck{VAD<br/>Enabled?}
    
    VADCheck -->|Yes| VAD["SileroVAD.transcribe()<br/>Detect speech segments"]
    VADCheck -->|No| Whisper
    VAD --> Whisper["Whisper Inference<br/>faster-whisper/openai/insanely-fast"]
    
    Whisper --> DiarCheck{Diarization<br/>Enabled?}
    DiarCheck -->|Yes| Diar["Diarizer.run()<br/>Assign speakers"]
    DiarCheck -->|No| Format
    Diar --> Format["Format Output<br/>SRT/WebVTT/TXT/LRC"]
    
    Format --> Save["Save to OUTPUT_DIR/outputs/"]
```

Sources: [app.py:49-96](), [README.md:36-37]()

### Input Processing Methods

The `App` class provides three input handlers that converge to the same pipeline:

**File Tab Handler:**
- Method: `whisper_inf.transcribe_file()`
- Input: `gr.Files` component accepting `MEDIA_EXTENSION` formats
- Optional: Input folder path for batch processing (Colab mode)
- Parameters: File format, timestamp flag, pipeline parameters

**Youtube Tab Handler:**
- Method: `whisper_inf.transcribe_youtube()`  
- Input: `gr.Textbox` for YouTube URL
- Uses: `get_ytmetas()` for thumbnail/title/description display
- Downloads audio using `pytubefix` library

**Mic Tab Handler:**
- Method: `whisper_inf.transcribe_mic()`
- Input: `gr.Microphone` component with `type="filepath"`
- Records audio directly in browser

Sources: [app.py:114-195]()

## Whisper Implementation Selection

The `WhisperFactory` class provides a factory pattern for instantiating different Whisper implementations. The implementation is selected via the `--whisper_type` command-line argument.

**Supported Implementations:**

| Implementation | Class Name | Model Directory | VRAM Usage | Speed | Default |
|----------------|-----------|-----------------|------------|-------|---------|
| faster-whisper | `FasterWhisperInference` | `models/faster-whisper/` | ~4755MB | 54s (large-v2) | ✓ |
| openai/whisper | `WhisperInference` | `models/Whisper/` | ~11325MB | 4m30s (large-v2) | |
| insanely-fast-whisper | `InsanelyFastWhisperInference` | `models/insanely-fast-whisper/` | Lower | Fastest | |

**Factory Method:**
```python
WhisperFactory.create_whisper_inference(
    whisper_type=args.whisper_type,  # WhisperImpl enum value
    whisper_model_dir=args.whisper_model_dir,
    faster_whisper_model_dir=args.faster_whisper_model_dir,
    insanely_fast_whisper_model_dir=args.insanely_fast_whisper_model_dir,
    uvr_model_dir=args.uvr_model_dir,
    output_dir=args.output_dir
)
```

All implementations extend `BaseTranscriptionPipeline` and provide the same interface.

Sources: [app.py:29-35](), [app.py:334-336](), [README.md:12-15](), [README.md:103-117]()

## Configuration System

The application uses two YAML configuration files loaded during initialization:

**default_parameters.yaml** - Runtime parameters for all modules:
- `whisper` - Model size, language, file format, translation flag
- `vad` - Threshold, min/max speech duration, padding
- `diarization` - Device, number of speakers, HuggingFace token
- `bgm_separation` - UVR model size, device, segment size
- `translation` - DeepL API key, NLLB model size, languages

**translation.yaml** - UI localization strings for 14 languages:
- English, Korean, Chinese, Japanese, Turkish, Arabic, French, German, Spanish, Russian, Italian, Portuguese, Polish, Ukrainian

Configuration is loaded in `App.__init__()`:
```python
self.i18n = load_yaml(I18N_YAML_PATH)
self.default_params = load_yaml(DEFAULT_PARAMETERS_CONFIG_PATH)
```

Sources: [app.py:44-45](), [README.md:135-136]()

## Deployment Options

**Available Deployment Methods:**

| Method | Entry Point | Requirements | Use Case |
|--------|-------------|--------------|----------|
| Local | `install.sh`/`install.bat`<br/>`start-webui.sh`/`start-webui.bat` | Python 3.10-3.12, FFmpeg, CUDA | Development, personal use |
| Docker | `docker-compose.yaml` | Docker Desktop | Production, isolated environment |
| Colab | `notebook/whisper-webui.ipynb` | Google Account | No local installation |
| Pinokio | Pinokio GUI | Pinokio Software | User-friendly installation |

**Command-line Arguments:**
The application accepts various CLI arguments defined in [app.py:333-369](). Key arguments include:
- `--whisper_type` - Select Whisper implementation
- `--share` - Enable Gradio public URL
- `--server_name` / `--server_port` - Configure server
- `--colab` - Enable Colab-specific features
- `--api_open` - Enable REST API endpoints

**Model Storage Directories:**
All models are cached in the `models/` directory with subdirectories:
- `models/Whisper/` - OpenAI Whisper models
- `models/faster-whisper/` - Faster Whisper models
- `models/insanely-fast-whisper/` - Insanely Fast Whisper models
- `models/diarization/` - Pyannote diarization models
- `models/nllb/` - NLLB translation models
- `models/uvr/` - UVR BGM separation models

Sources: [README.md:39-100](), [app.py:333-369](), [app.py:7-9]()

## Conclusion

Whisper-WebUI provides a comprehensive, user-friendly interface for utilizing OpenAI's Whisper model with enhanced features. Its modular architecture allows for flexible deployment options and a customizable transcription pipeline to suit various use cases, from simple transcription to complex audio processing with multiple pre- and post-processing steps.

The core `App` class in [app.py:24-323]() serves as the central orchestrator for the entire application, connecting the Gradio interface with the underlying transcription, translation, and audio processing components.

---

