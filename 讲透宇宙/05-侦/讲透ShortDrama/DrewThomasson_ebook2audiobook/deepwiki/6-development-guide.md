<!-- source: DeepWiki mcp.deepwiki.com · repo DrewThomasson/ebook2audiobook · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VERSION.txt
- app.py
- components/sitecustomize.py
- ebook2audiobook.egg-info/requires.txt
- lib/__init__.py
- lib/classes/tts_manager.py
- lib/conf.py
- pyproject.toml
- requirements.txt
- setup.py

</details>



This guide provides technical resources for developers who want to contribute to, extend, or understand the ebook2audiobook codebase in depth. It documents the project structure, dependency management, CI/CD workflows, utility classes, and cleanup procedures. For end-user installation and usage instructions, refer to [Installation](#1.1) and [Quick Start Guide](#1.2). For architectural overviews of major subsystems, see [Core Architecture](#2).

## Overview

The ebook2audiobook project is designed with extensibility in mind. The codebase is organized into modular components with clear separation of concerns, making it straightforward to add new TTS engines, audio processors, or language support. The build system uses standard Python packaging tools (`setuptools`, `pyproject.toml`), and the CI/CD pipeline automates testing and deployment across multiple hardware platforms.

### Python Version Requirements

The application requires Python 3.10-3.12 as defined in [lib/conf.py:6-7]() and enforced by [app.py:44-56]():

| Constraint | Value |
|------------|-------|
| `min_python_version` | `(3, 10)` |
| `max_python_version` | `(3, 12)` |
| Validation Function | `check_python_version()` in [app.py:44-56]() |
| Virtual Environment Check | `check_virtual_env()` in [app.py:27-42]() |

The entry point validates the Python version on startup and requires execution within the `python_env` virtual environment (or Docker with `FULL_DOCKER` mode).

Sources: [lib/conf.py:6-7](), [app.py:27-56](), [pyproject.toml:59]()

## Project Structure and Dependencies

### Directory Structure

The codebase is organized into functional directories with clear ownership:

```mermaid
graph TB
    root["ebook2audiobook/"]
    
    subgraph "Application Entry"
        app["app.py<br/>Main entry point<br/>Argument parsing"]
        scripts["ebook2audiobook.sh<br/>ebook2audiobook.cmd<br/>Platform launchers"]
    end
    
    subgraph "Core Library (lib/)"
        conf["conf.py<br/>System configuration<br/>Environment variables"]
        conf_lang["conf_lang.py<br/>Language mappings<br/>Punctuation rules"]
        conf_models["conf_models.py<br/>TTS engine configs<br/>Model parameters"]
        core["core.py<br/>Convert functions<br/>Ebook processing"]
        gradio["gradio.py<br/>Web interface<br/>UI components"]
    end
    
    subgraph "Classes (lib/classes/)"
        tts_mgr["tts_manager.py<br/>TTSManager facade"]
        tts_reg["tts_registry.py<br/>TTSRegistry factory"]
        tts_engines["tts_engines/<br/>XTTSv2, BARK, VITS<br/>FAIRSEQ, TACOTRON2, YOURTTS"]
        tts_utils["tts_utils.py<br/>TTSUtils base class<br/>GPU management"]
        voice_ext["voice_extractor.py<br/>VoiceExtractor<br/>Demucs separation"]
        device_inst["device_installer.py<br/>DeviceInstaller<br/>Hardware detection"]
        preset_loader["preset_loader.py<br/>PresetLoader<br/>Dynamic loading"]
    end
    
    subgraph "Runtime Directories"
        models["models/<br/>TTS model cache<br/>HuggingFace downloads"]
        voices["voices/<br/>Voice samples<br/>User uploads"]
        tmp["tmp/<br/>Temporary files<br/>Processing data"]
        audiobooks["audiobooks/<br/>Output files<br/>M4B/MP3/WAV"]
        python_env["python_env/<br/>Virtual environment<br/>Isolated packages"]
    end
    
    subgraph "Build and Config"
        setup["setup.py<br/>setuptools config<br/>Package build"]
        pyproject["pyproject.toml<br/>Project metadata<br/>Dependencies"]
        requirements["requirements.txt<br/>40+ packages<br/>Pinned versions"]
        version["VERSION.txt<br/>Version tracking"]
    end
    
    subgraph "Components"
        sitecustomize["components/sitecustomize.py<br/>Environment hook<br/>Transformers patch"]
    end
    
    root --> app
    root --> scripts
    root --> "Core Library (lib/)"
    root --> "Classes (lib/classes/)"
    root --> "Runtime Directories"
    root --> "Build and Config"
    root --> "Components"
    
    "Core Library (lib/)" --> core
    "Core Library (lib/)" --> conf
    "Core Library (lib/)" --> conf_lang
    "Core Library (lib/)" --> conf_models
    "Core Library (lib/)" --> gradio
    
    "Classes (lib/classes/)" --> tts_mgr
    "Classes (lib/classes/)" --> tts_reg
    "Classes (lib/classes/)" --> tts_engines
    "Classes (lib/classes/)" --> tts_utils
    "Classes (lib/classes/)" --> voice_ext
    "Classes (lib/classes/)" --> device_inst
    "Classes (lib/classes/)" --> preset_loader
    
    "Runtime Directories" --> models
    "Runtime Directories" --> voices
    "Runtime Directories" --> tmp
    "Runtime Directories" --> audiobooks
    "Runtime Directories" --> python_env
    
    "Build and Config" --> setup
    "Build and Config" --> pyproject
    "Build and Config" --> requirements
    "Build and Config" --> version
    
    "Components" --> sitecustomize
```

### Key Module Responsibilities

| Module | Classes/Functions | Purpose |
|--------|------------------|---------|
| `app.py` | `main()`, `init_multiprocessing()`, `check_virtual_env()`, `check_python_version()` | Entry point, argument parsing, environment validation, mode routing |
| `lib/conf.py` | Configuration constants | System-wide settings, environment variables, directory paths, hardware mappings |
| `lib/conf_lang.py` | Language mappings | 40+ language codes, punctuation rules, abbreviations, special character handling |
| `lib/conf_models.py` | `TTS_ENGINES`, `default_engine_settings` | TTS engine registry, model parameters, fine-tuned preset paths |
| `lib/core.py` | `convert_ebook()`, `convert_ebook_batch()` | EPUB conversion, chapter extraction, sentence splitting, audio assembly |
| `lib/gradio.py` | `build_interface()` | Gradio UI construction, file upload handlers, progress tracking |
| `lib/classes/tts_manager.py` | `TTSManager` | Facade for TTS engines, sentence-to-audio conversion, VTT subtitle generation |
| `lib/classes/tts_registry.py` | `TTSRegistry` | Factory pattern for engine instantiation, engine registration |
| `lib/classes/tts_utils.py` | `TTSUtils` | Base class for all engines, GPU policy, memory management, audio utilities |
| `lib/classes/voice_extractor.py` | `VoiceExtractor` | Voice file processing, Demucs separation, audio normalization |
| `lib/classes/device_installer.py` | `DeviceInstaller` | Hardware detection, PyTorch variant installation, VRAM detection |
| `lib/classes/preset_loader.py` | `PresetLoader` | Thread-safe preset caching, dynamic model loading |

Sources: [app.py:1-354](), [lib/conf.py:1-189](), [lib/__init__.py:1-58]()

### Dependency Management

The project uses three files for dependency management:

**Version Control**

The version is stored in [VERSION.txt:1]() and read by both [setup.py:10-12]() and [pyproject.toml:8]() via dynamic loading. Current version: **26.1.14**.

**Packaging Configuration**

[pyproject.toml:1-68]() defines the project metadata:

```toml
[build-system]
name = "ebook2audiobook"
requires = ["setuptools >= 64"]

[project]
name = "ebook2audiobook"
description = "Convert eBooks to audiobooks with chapters and metadata"
requires-python = ">3.9,<3.13"
```

[setup.py:1-54]() implements the build process with a custom `PostInstallCommand` that downloads the `unidic` dictionary for Japanese language support:

```python
class PostInstallCommand(install):
    def run(self):
        install.run(self)
        try:
            subprocess.run([sys.executable, 'python -m', 'unidic', 'download'], check=True)
        except Exception:
            print("unidic download failed during installation...")
```

**Python Dependencies**

[requirements.txt:1-37]() specifies 40+ Python packages with version constraints:

| Category | Packages | Purpose |
|----------|----------|---------|
| **Core ML** | `torch<=2.7.1`, `torchaudio<=2.7.1`, `torchvggish` | PyTorch framework, audio processing |
| **TTS Engines** | `coqui-tts[languages]==0.27.2`, `demucs` | Speech synthesis, vocal separation |
| **NLP** | `stanza==1.10.1`, `num2words`, `unidecode`, `langdetect` | Text processing, tokenization, language detection |
| **Language-Specific** | `nagisa`, `unidic`, `jieba`, `pycantonese`, `pypinyin`, `pythainlp`, `hangul-romanize`, `soynlp`, `indic-nlp-library` | Japanese, Chinese, Thai, Korean, Hindi text processing |
| **eBook Processing** | `ebooklib`, `pymupdf`, `pymupdf-layout`, `pytesseract`, `beautifulsoup4` | EPUB parsing, PDF extraction, OCR |
| **Web Interface** | `gradio==5.49.1`, `fastapi` | UI framework, API server |
| **Audio Processing** | `pydub`, `mutagen`, `phonemizer-fork` | Audio manipulation, metadata, phoneme conversion |
| **ML Infrastructure** | `pyannote-audio==3.4.0`, `argostranslate==1.10.0`, `hf_xet` | Voice activity detection, translation, HuggingFace integration |
| **Utilities** | `tqdm`, `packaging`, `regex`, `docker`, `iso639-lang`, `PyOpenGL` | Progress bars, version parsing, container management |

**Special Dependencies**

- `num2words` is installed from Git: `num2words @ git+https://github.com/savoirfairelinux/num2words.git`
- Language-specific packages are automatically loaded based on the selected `language` parameter

Sources: [requirements.txt:1-37](), [setup.py:1-54](), [pyproject.toml:1-68](), [VERSION.txt:1]()

### Environment Initialization Hook

[components/sitecustomize.py:1-88]() is a global environment hook that patches `transformers.check_torch_load_is_safe` to prevent load warnings during model initialization. It uses an import hook to lazily apply the patch only when the `transformers` library is loaded:

```python
class TransformersHook:
    def find_spec(self, fullname, path, target=None):
        if not fullname.startswith("transformers"):
            return None
        # ...wrap loader to patch after import
```

The hook is build-safe and automatically disabled during PyTorch compilation by checking environment variables like `TORCH_BUILD`, `PYTORCH_BUILD`, or `DISABLE_SITECUSTOMIZE`.

Sources: [components/sitecustomize.py:1-88]()

## Core Application Architecture

The application uses a modular design that separates concerns between different components:

```mermaid
flowchart TD
    app["app.py (Main Entry Point)"]
    functions["lib/functions.py"]
    tts_manager["TTSManager"]
    voice_extractor["VoiceExtractor"]
    
    app -->|"Initializes"| session["SessionContext"]
    app -->|"Calls"| functions
    functions -->|"Uses"| tts_manager
    functions -->|"Uses"| voice_extractor
    
    subgraph "Main Processing Flow"
        direction TB
        ebook["Ebook Input"]
        calibre["Convert to EPUB (Calibre)"]
        extract["Extract Content"]
        chapters["Extract Chapters & TOC"]
        sentences["Split into Sentences"]
        tts["Convert Text to Audio"]
        combine["Combine Audio Chunks"]
        audiobook["Final Audiobook"]
        
        ebook --> calibre
        calibre --> extract
        extract --> chapters
        chapters --> sentences
        sentences --> tts
        tts --> combine
        combine --> audiobook
    end
    
    functions -->|"Controls"| "Main Processing Flow"
    tts_manager -->|"Handles"| tts
```

Sources: [app.py:116-295](), [lib/functions.py:110-716](), [lib/classes/tts_manager.py:85-387]()

## Session Management

The application maintains state using a SessionContext that stores all relevant information for a conversion process:

```mermaid
classDiagram
    class SessionContext {
        manager: Manager
        sessions: Dict
        cancellation_events: Dict
        get_session(id): Dict
    }
    
    class Session {
        id: String
        script_mode: String
        device: String
        language: String
        tts_engine: String
        voice: String
        ebook: String
        chapters: List
        progress: Number
        cancellation_requested: Boolean
        ...
    }
    
    SessionContext "1" --> "*" Session : manages
```

The session object contains all necessary parameters for the conversion process, such as language, TTS engine, voice, input/output paths, and progress information.

Sources: [lib/functions.py:111-180]()

## TTS Engine Integration

The TTS engine integration is managed by the `TTSManager` class, which provides a unified interface to different TTS engines:

```mermaid
classDiagram
    class TTSManager {
        session: Session
        params: Dict
        model_path: String
        _build()
        convert_sentence_to_audio()
        _normalize_audio()
        _detect_gender()
    }
    
    class TTS_Engine {
        <<interface>>
        load()
        tts()
    }
    
    class XTTSv2 {
        get_conditioning_latents()
        inference()
    }
    
    class Bark {
        tts()
    }
    
    class VITS {
        tts_to_file()
    }
    
    class Fairseq {
        tts_to_file()
    }
    
    class YourTTS {
        tts()
    }
    
    TTSManager --> TTS_Engine : uses
    XTTSv2 ..|> TTS_Engine
    Bark ..|> TTS_Engine
    VITS ..|> TTS_Engine
    Fairseq ..|> TTS_Engine
    YourTTS ..|> TTS_Engine
```

The `TTSManager` class handles:
- Loading the appropriate TTS engine
- Managing voice cloning
- Converting text to audio
- Audio normalization and processing

Sources: [lib/classes/tts_manager.py:85-389](), [lib/models.py:4-251]()

## Voice Processing

Voice processing is handled by the `VoiceExtractor` class, which extracts clean vocals from audio files for use in voice cloning:

```mermaid
flowchart TD
    init["Initialize VoiceExtractor"]
    validate["Validate File Format"]
    convert["Convert to WAV"]
    detect["Detect Background Noise"]
    extract["Extract Voice with Demucs"]
    trim["Trim and Clean Audio"]
    normalize["Normalize Audio"]
    output["Output Voice Files"]
    
    init --> validate
    validate --> convert
    convert --> detect
    detect -->|"Noise Detected"| extract
    detect -->|"Clean Voice"| trim
    extract --> trim
    trim --> normalize
    normalize --> output
```

The voice processing pipeline includes:
1. Converting input to WAV format
2. Detecting background noise
3. Extracting vocals using Demucs (if needed)
4. Trimming silence and selecting the best vocal segment
5. Normalizing audio for consistent quality
6. Outputting processed files at different sample rates

Sources: [lib/classes/voice_extractor.py:16-300](), [tools/normalize_wav_file.py:1-32]()

## Adding New Features

### Extending TTS Engines

To add support for a new TTS engine:

1. Define the engine constant in `lib/models.py`
2. Add the engine configuration to the `models` dictionary
3. Implement engine support in `TTSManager._build()` method
4. Implement conversion logic in `TTSManager.convert_sentence_to_audio()`

### Adding Language Support

To add support for a new language:

1. Add the language code to the appropriate TTS engine in `lib/lang.py`
2. Add language-specific processing in `lib/functions.py` if needed

## Building and Packaging

The project uses setuptools for packaging. Configuration is in `pyproject.toml` and `setup.py`.

```mermaid
flowchart TD
    project["Project Files"]
    build["Build Process"]
    dist["Distribution Package"]
    install["Installation"]
    
    project --> build
    build -->|"python setup.py build"| dist
    dist -->|"pip install ."| install
```

### Version Control

The version number is stored in `VERSION.txt` and used by both `setup.py` and the application.

Sources: [pyproject.toml:1-64](), [setup.py:1-54](), [VERSION.txt:1]()

## Testing

Testing should be performed for:

1. Core functionality
2. TTS engine integrations
3. Language support
4. Voice processing
5. User interfaces

Currently, the project uses manual testing. Developers should test their changes thoroughly before submitting pull requests.

## Deployment Options

### Local Development

For local development, use:
```bash
python app.py
```

### Docker Deployment

The project supports Docker deployment with both CPU and GPU modes. See the [Docker Deployment](#5.2) page for details.

### Packaging for Distribution

```bash
python setup.py sdist bdist_wheel
```

Sources: [app.py:282-291](), [setup.py:20-54]()

## Contributing Guidelines

When contributing to the project:

1. Follow the existing code style
2. Document your changes thoroughly
3. Test your changes across different platforms and configurations
4. Keep dependencies minimal and well-justified

---

