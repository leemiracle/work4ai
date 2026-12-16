# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_manager.py
- lib/conf.py

</details>



ebook2audiobook is a comprehensive system for converting electronic books into audiobooks using multiple Text-to-Speech (TTS) engines. The system processes 20+ ebook formats, supports 1158 languages, offers voice cloning capabilities, and runs on diverse hardware platforms including CPU, CUDA, ROCm, XPU, MPS, and Jetson devices.

## Purpose and Scope

This page provides a high-level technical overview of the ebook2audiobook system architecture, explaining the major subsystems, data flow, and execution model. It serves as an entry point to understand how the system transforms text into natural-sounding audiobooks with chapter markers, metadata, and optional voice customization.

For detailed installation procedures across platforms, see [Installation (1.1)](#1.1).  
For a practical getting-started tutorial, see [Quick Start Guide (1.2)](#1.2).  
For deep technical details on specific subsystems, see [Core Architecture (2)](#2).

## System Capabilities

The system provides the following capabilities:

| Category | Features |
|----------|----------|
| **Input Formats** | `.epub`, `.mobi`, `.azw3`, `.fb2`, `.lrf`, `.rb`, `.snb`, `.tcr`, `.pdf`, `.txt`, `.rtf`, `.doc`, `.docx`, `.html`, `.odt`, `.azw`, `.tiff`, `.tif`, `.png`, `.jpg`, `.jpeg`, `.bmp` |
| **Output Formats** | `m4b`, `m4a`, `mp4`, `webm`, `mov`, `mp3`, `flac`, `wav`, `ogg`, `aac` (mono or stereo) |
| **TTS Engines** | XTTSv2 (17 languages), BARK (13 languages), VITS (34 languages), FAIRSEQ (1100+ languages), TACOTRON2 (7 languages), YOURTTS (3 languages) |
| **Voice Options** | Voice cloning from audio samples, 52 built-in XTTSv2 voices, 140 BARK speakers, fine-tuned custom models |
| **Hardware Support** | CPU, CUDA (NVIDIA), ROCm (AMD), XPU (Intel), MPS (Apple Silicon), Jetson (ARM64 + Tegra) |
| **Deployment** | Native installation (Windows/macOS/Linux), Docker containers, HuggingFace Spaces |
| **Processing** | Chapter detection, metadata preservation, subtitle generation (VTT), OCR for image-based PDFs |

Sources:
- [README.md:105-113]()
- [lib/conf.py:172-189]()
- [lib/conf_models.py:1-50]()

## High-Level Architecture

The ebook2audiobook system comprises six major subsystems that work together to convert ebooks into audiobooks:

```mermaid
graph TB
    subgraph UI["User Interfaces"]
        CLI[ebook2audiobook.sh/.cmd]
        GUI["Gradio Web UI<br/>Port 7860"]
        Docker["Docker Images<br/>CPU/CUDA/ROCm/XPU/Jetson"]
    end
    
    subgraph Core["Application Core"]
        AppPy["app.py<br/>Entry Point<br/>Argument Parsing"]
        Session["SessionContext<br/>SessionTracker<br/>State Management"]
        CoreLib["lib.core<br/>convert_ebook()<br/>convert_ebook_batch()"]
    end
    
    subgraph TTS["TTS Engine System"]
        TTSMgr["TTSManager<br/>Engine Facade"]
        Registry["TTSRegistry<br/>Factory Pattern"]
        Engines["6 TTS Engines<br/>XTTSv2|BARK|VITS<br/>FAIRSEQ|TACOTRON2|YOURTTS"]
    end
    
    subgraph Audio["Audio Processing"]
        VoiceExt["VoiceExtractor<br/>Demucs Separation<br/>Normalization"]
        AudioProc["Audio Pipeline<br/>FFmpeg Filters<br/>Metadata Injection"]
    end
    
    subgraph Config["Configuration"]
        ConfPy["lib.conf<br/>System Settings"]
        ConfModels["lib.conf_models<br/>Engine Definitions"]
        ConfLang["lib.conf_lang<br/>Language Mappings"]
        DevInst["DeviceInstaller<br/>Hardware Detection<br/>PyTorch Setup"]
    end
    
    subgraph Storage["Storage & I/O"]
        Input["Input Files<br/>ebooks/ directory"]
        Models["Model Cache<br/>models/ directory"]
        Output["Output Files<br/>audiobooks/ directory"]
    end
    
    CLI --> AppPy
    GUI --> AppPy
    Docker --> AppPy
    
    AppPy --> Session
    AppPy --> CoreLib
    Session --> CoreLib
    
    CoreLib --> TTSMgr
    CoreLib --> VoiceExt
    
    TTSMgr --> Registry
    Registry --> Engines
    
    VoiceExt --> AudioProc
    AudioProc --> Output
    
    ConfPy --> DevInst
    ConfModels --> Registry
    ConfLang --> CoreLib
    
    Input --> CoreLib
    Engines --> Models
    CoreLib --> Output
```

**Major System Components**

The architecture separates concerns into distinct layers:

1. **User Interfaces** - Three entry points: shell scripts (`ebook2audiobook.sh`/`.cmd`), Gradio web UI on port 7860, and Docker containers for different hardware platforms.

2. **Application Core** - `app.py` serves as the main entry point, handling argument parsing and mode selection. `SessionContext` and `SessionTracker` manage conversion state with multiprocessing safety. `lib.core` contains the core conversion logic in `convert_ebook()` and `convert_ebook_batch()`.

3. **TTS Engine System** - `TTSManager` provides a facade for all TTS engines, delegating to `TTSRegistry` which implements the Factory pattern. Six engines are supported with different language capabilities.

4. **Audio Processing** - `VoiceExtractor` processes voice samples using Demucs for background separation and normalization. The audio pipeline uses FFmpeg for filtering, format conversion, and metadata injection.

5. **Configuration & Dependencies** - `lib.conf` defines system settings, `lib.conf_models` specifies engine configurations, `lib.conf_lang` maps language codes. `DeviceInstaller` detects hardware and installs appropriate PyTorch variants.

6. **Storage** - Input files are read from `ebooks/`, models cached in `models/`, and audiobooks written to `audiobooks/` (location varies by interface mode).

Sources:
- [app.py:1-354]()
- [lib/core.py:1-50]()
- [lib/classes/tts_manager.py:1-26]()
- [lib/classes/tts_registry.py:1-20]()
- [lib/classes/voice_extractor.py:1-50]()
- [lib/conf.py:1-189]()
- [lib/conf_models.py:1-50]()
- [lib/conf_lang.py:1-50]()

## User Interfaces

The system provides three interface options, all converging on the same application core:

```mermaid
graph LR
    subgraph Entry["Entry Points"]
        ShScript["ebook2audiobook.sh<br/>Linux/macOS Bash"]
        CmdScript["ebook2audiobook.cmd<br/>Windows Batch"]
        DirectPy["python app.py<br/>Cross-platform"]
    end
    
    subgraph Modes["Execution Modes"]
        GUI["GUI Mode<br/>Gradio Interface<br/>Port 7860"]
        Headless["Headless Mode<br/>CLI Arguments<br/>Batch Processing"]
    end
    
    subgraph Deploy["Deployment"]
        Native["Native<br/>DeviceInstaller<br/>Miniforge3"]
        Docker["Docker<br/>Pre-built Images<br/>6 Hardware Variants"]
    end
    
    ShScript --> GUI
    ShScript --> Headless
    CmdScript --> GUI
    CmdScript --> Headless
    DirectPy --> GUI
    DirectPy --> Headless
    
    GUI --> Native
    GUI --> Docker
    Headless --> Native
    Headless --> Docker
```

**User Interface Entry Points and Modes**

### Command-Line Interface (Headless Mode)

Headless mode processes ebooks without a GUI, using command-line arguments:

```bash
# Single ebook conversion
./ebook2audiobook.sh --headless --ebook /path/to/book.epub --language eng --voice /path/to/voice.wav

# Batch directory processing
./ebook2audiobook.sh --headless --ebooks_dir /path/to/ebooks/ --language eng
```

Arguments are parsed in `app.py:84-204`, validated at `app.py:242-314`, and passed to `lib.core.convert_ebook()` or `lib.core.convert_ebook_batch()`.

### Web Interface (GUI Mode)

GUI mode launches a Gradio interface on `localhost:7860` for interactive conversions. The interface is built in `lib.gradio.build_interface()` and includes:
- File upload components for ebooks and voice samples
- Dropdown menus for language, engine, and voice selection
- Parameter sliders for fine-tuning TTS output
- Progress tracking and audiobook preview
- Session restoration for interrupted conversions

### Docker Deployment

Docker images are pre-built for six hardware configurations:
- `ebook2audiobook:cpu` - CPU-only (amd64/arm64)
- `ebook2audiobook:cu128` - CUDA 12.8 (amd64)
- `ebook2audiobook:rocm61` - ROCm 6.1 (amd64)
- `ebook2audiobook:xpu` - Intel XPU (amd64)
- `ebook2audiobook:jetson61` - Jetson JetPack 6.1 (arm64)

All modes support both GUI and headless operation via volume mounts.

Sources:
- [app.py:82-354]()
- [ebook2audiobook.sh:1-100]()
- [ebook2audiobook.cmd:1-100]()
- [README.md:375-426]()

## Application Execution Flow

The system follows a well-defined execution sequence from invocation to audiobook generation:

```mermaid
sequenceDiagram
    participant User
    participant Entry as "Entry Point<br/>(sh/cmd/app.py)"
    participant Device as "DeviceInstaller"
    participant App as "app.py:main()"
    participant Session as "SessionContext"
    participant Core as "lib.core"
    participant TTS as "TTSManager"
    participant Audio as "Audio Pipeline"
    
    User->>Entry: "Execute with args"
    Entry->>Entry: "Parse arguments<br/>Validate environment"
    
    alt Native Mode
        Entry->>Device: "detect_device()"
        Device->>Device: "Install PyTorch<br/>for detected hardware"
        Device-->>Entry: "Hardware ready"
    end
    
    Entry->>App: "Launch application"
    
    alt GUI Mode
        App->>App: "build_interface()<br/>Launch on :7860"
        User->>App: "Upload ebook<br/>Configure settings"
    else Headless Mode
        App->>App: "Load CLI args"
    end
    
    App->>Session: "Create SessionContext<br/>with UUID"
    Session-->>App: "Session state ready"
    
    App->>Core: "convert_ebook(args)"
    
    Core->>Core: "Convert to EPUB<br/>Extract chapters<br/>Parse sentences"
    
    loop For each sentence
        Core->>TTS: "convert_sentence2audio()"
        TTS->>TTS: "Load engine<br/>Generate speech"
        TTS->>Audio: "Process audio<br/>Apply FFmpeg filters"
        Audio-->>Core: "Audio segment"
    end
    
    Core->>TTS: "create_sentences2vtt()"
    TTS-->>Core: "Subtitle file"
    
    Core->>Audio: "Combine segments<br/>Add metadata<br/>Create chapters"
    Audio-->>Core: "Final audiobook"
    
    Core-->>App: "Success with path"
    App-->>User: "Download/complete"
```

**Execution Sequence from Launch to Completion**

The execution flow has several key decision points:

1. **Entry Point Selection** - User chooses shell script, direct Python, or Docker
2. **Mode Branching** - Native mode triggers hardware detection and PyTorch installation; Docker mode skips this
3. **Interface Branching** - GUI mode launches Gradio server; headless mode processes immediately
4. **Processing Loop** - Each sentence is converted to audio sequentially with progress tracking
5. **Assembly** - Audio segments are combined with metadata and chapter markers

For native installations, `DeviceInstaller.detect_device()` runs at startup to identify CUDA, ROCm, XPU, MPS, or Jetson hardware and installs the corresponding PyTorch build from `lib.conf.torch_matrix`.

Sources:
- [app.py:82-354]()
- [lib/classes/device_installer.py:1-100]()
- [lib/core.py:1-50]()
- [lib/classes/tts_manager.py:1-26]()

## Data Processing Pipeline

The conversion process transforms input documents through five distinct stages:

```mermaid
graph LR
    subgraph Input["Input Processing"]
        Upload["Upload ebook<br/>PDF/EPUB/MOBI/TXT"]
        Validate["Validate format<br/>Check file size"]
        Convert["calibre ebook-convert<br/>to EPUB"]
    end
    
    subgraph Extract["Content Extraction"]
        Parse["ebooklib.epub<br/>Parse EPUB"]
        Chapters["Extract chapters<br/>TOC structure"]
        Filter["HTML cleaning<br/>Remove noise"]
        Sentences["Sentence splitting<br/>Optional Stanza NLP"]
    end
    
    subgraph Voice["Voice Processing"]
        VoiceUpload["Upload voice file<br/>WAV/MP3/M4A"]
        VoiceConvert["pydub convert<br/>to 24kHz WAV"]
        BGDetect["BackgroundDetector<br/>VAD analysis"]
        Demucs["demucs separate<br/>Vocal isolation"]
        Trim["pydub trim<br/>Silence removal"]
    end
    
    subgraph TTS["TTS Synthesis"]
        ModelLoad["TTSRegistry.get()<br/>Load engine"]
        SentenceLoop["For each sentence<br/>convert_sentence2audio()"]
        EngineInfer["Engine inference<br/>Text to audio"]
        FFmpegFilter["FFmpeg filters<br/>Normalize/compress"]
    end
    
    subgraph Assembly["Final Assembly"]
        Concat["Concatenate segments<br/>Chapter boundaries"]
        VTT["Generate VTT<br/>Subtitle timing"]
        Metadata["Inject metadata<br/>Cover/title/author"]
        Format["Convert format<br/>M4B/MP3/WAV"]
    end
    
    Upload --> Validate
    Validate --> Convert
    Convert --> Parse
    Parse --> Chapters
    Chapters --> Filter
    Filter --> Sentences
    
    VoiceUpload --> VoiceConvert
    VoiceConvert --> BGDetect
    BGDetect -->|"Background detected"| Demucs
    BGDetect -->|"Clean audio"| Trim
    Demucs --> Trim
    
    Sentences --> ModelLoad
    Trim --> SentenceLoop
    ModelLoad --> SentenceLoop
    SentenceLoop --> EngineInfer
    EngineInfer --> FFmpegFilter
    
    FFmpegFilter --> Concat
    Sentences --> VTT
    VTT --> Metadata
    Concat --> Metadata
    Metadata --> Format
```

**Complete Data Processing Pipeline**

### Input Processing Stage

The input stage handles format conversion and validation:
- `calibre` command-line tool converts all formats to EPUB via `ebook-convert`
- OCR is applied to image-based PDFs using `tesseract`
- `ebooklib` parses EPUB structure, extracting metadata and cover images
- Chapter detection uses TOC navigation or falls back to heuristics

### Content Extraction Stage

Text extraction and normalization:
- HTML is cleaned using `BeautifulSoup4` to remove styling and scripts
- Text normalization replaces special characters, numbers, and punctuation using `lib.conf_lang` mappings
- Sentence splitting uses regex patterns or optional Stanza NLP for complex languages
- Abbreviations, math symbols, and phonemes are converted to speakable text

### Voice Processing Stage

Voice cloning pipeline (optional):
- `pydub` converts voice files to 24kHz WAV format
- `BackgroundDetector` uses VAD (Voice Activity Detection) to identify background noise
- `demucs` model separates vocals from background if noise is detected
- `pydub` trims silence from beginning and end
- Audio is normalized to consistent volume levels

### TTS Synthesis Stage

The sentence-by-sentence synthesis loop:
- `TTSRegistry` instantiates the selected engine (XTTSv2, BARK, VITS, etc.)
- Engine loads model files from `models/` cache or downloads from HuggingFace
- Each sentence is converted to audio with engine-specific parameters
- `FFmpeg` applies filters: compression, normalization, noise reduction
- Audio segments are cached to disk in `default_audio_proc_format` (FLAC)

### Assembly Stage

Final audiobook construction:
- Audio segments are concatenated respecting chapter boundaries
- VTT subtitle file is generated with sentence timing for accessibility
- Metadata (title, author, cover image) is injected using `ffmpeg` or `mutagen`
- Final conversion to requested output format (M4B, MP3, etc.)
- Chapter markers are embedded in M4B files

Sources:
- [lib/core.py:100-200]()
- [lib/classes/voice_extractor.py:1-133]()
- [lib/classes/tts_manager.py:1-26]()
- [lib/conf.py:172-189]()

## TTS Engine Architecture

The system implements a plugin-based TTS engine architecture using the Factory and Facade patterns:

```mermaid
graph TB
    subgraph Config["Configuration Layer"]
        TTS_ENGINES["lib.conf_models<br/>TTS_ENGINES mapping<br/>default_engine_settings"]
        PresetLoader["PresetLoader<br/>Fine-tuned models<br/>Thread-safe cache"]
    end
    
    subgraph Management["Engine Management"]
        TTSRegistry["TTSRegistry<br/>ENGINES dict<br/>Factory pattern"]
        TTSManager["TTSManager<br/>Facade interface<br/>convert_sentence2audio()"]
        TTSUtils["TTSUtils<br/>Base class<br/>GPU policy<br/>Memory management"]
    end
    
    subgraph Engines["Engine Implementations"]
        XTTS["XTTSv2Engine<br/>17 languages<br/>52 voices<br/>Voice cloning"]
        BARK["BARKEngine<br/>13 languages<br/>140 speakers<br/>High realism"]
        VITS["VITSEngine<br/>34 languages<br/>Multi-speaker"]
        FAIRSEQ["FAIRSEQEngine<br/>1100+ languages<br/>MMS model"]
        TACO["TACOTRON2Engine<br/>7 languages<br/>+Voice conversion"]
        YOUR["YOURTTSEngine<br/>3 languages<br/>Lightweight"]
    end
    
    subgraph Support["Supporting Systems"]
        VC["Voice Conversion<br/>freevc24<br/>knnvc<br/>openvoice_v1/v2"]
        AudioUtil["Audio Utilities<br/>detect_gender<br/>trim_audio<br/>pitch_shift"]
    end
    
    TTS_ENGINES --> TTSRegistry
    PresetLoader --> TTSManager
    
    TTSRegistry --> XTTS
    TTSRegistry --> BARK
    TTSRegistry --> VITS
    TTSRegistry --> FAIRSEQ
    TTSRegistry --> TACO
    TTSRegistry --> YOUR
    
    TTSManager --> TTSRegistry
    
    TTSUtils --> XTTS
    TTSUtils --> BARK
    TTSUtils --> VITS
    TTSUtils --> FAIRSEQ
    TTSUtils --> TACO
    TTSUtils --> YOUR
    
    TACO --> VC
    FAIRSEQ --> VC
    
    XTTS --> AudioUtil
    BARK --> AudioUtil
```

**TTS Engine Plugin Architecture**

### Engine Registry and Factory

`TTSRegistry` maintains a dictionary mapping engine names to implementation classes:
- Engines register themselves via `TTSRegistry.ENGINES[name] = EngineClass`
- `TTSManager.__init__(session)` retrieves the engine from `session['tts_engine']`
- Factory instantiation: `engine_cls = TTSRegistry.ENGINES[engine_name]`

### Supported Engines

| Engine | Languages | Voices | Features | Voice Conversion |
|--------|-----------|--------|----------|------------------|
| **XTTSv2** | 17 | 52 built-in + cloning | Multi-lingual, zero-shot cloning | No |
| **BARK** | 13 | 140 speakers | Non-verbal sounds, prosody | No |
| **VITS** | 34 | Multi-speaker | Fast inference, good quality | Optional |
| **FAIRSEQ** | 1100+ | Single | MMS model, low-resource | Yes |
| **TACOTRON2** | 7 | Single | Classic architecture | Yes |
| **YOURTTS** | 3 | 4 voices | Lightweight, fast | No |

Engines that require voice conversion (FAIRSEQ, TACOTRON2) use a two-step process where base TTS output is passed through a voice conversion model (freevc24, knnvc, openvoice_v1/v2) to match the target voice.

### Common Base Class

`TTSUtils` provides shared functionality:
- GPU memory management and device placement
- VRAM detection and model offloading
- Audio trimming and normalization utilities
- Gender detection for voice samples
- Tensor type conversions

All engines inherit from `TTSUtils` and implement the `convert(sentence_number, sentence)` method.

Sources:
- [lib/classes/tts_registry.py:1-20]()
- [lib/classes/tts_manager.py:1-26]()
- [lib/classes/tts_utils.py:1-100]()
- [lib/conf_models.py:1-100]()

## Deployment Architecture

The system supports two primary deployment modes with multiple hardware variants:

```mermaid
graph TB
    subgraph Platform["Platform Entry Points"]
        ShScript["ebook2audiobook.sh<br/>Linux/macOS Bash"]
        CmdScript["ebook2audiobook.cmd<br/>Windows Batch"]
        DirectPy["python app.py<br/>Direct execution"]
    end
    
    subgraph Setup["Environment Setup"]
        CheckEnv{"Environment<br/>exists?"}
        NativeSetup["Native Setup"]
        DockerSetup["Docker Setup"]
    end
    
    subgraph Native["Native Installation"]
        PkgMgr["Package Managers<br/>brew/apt/scoop"]
        SysDeps["System Dependencies<br/>calibre/ffmpeg/espeak/tesseract"]
        Conda["Miniforge3<br/>Python 3.10-3.12<br/>python_env/"]
    end
    
    subgraph Hardware["Hardware Detection"]
        DeviceDetect["DeviceInstaller<br/>detect_device()"]
        HWCheck{"Hardware<br/>Type?"}
        CUDAPy["CUDA PyTorch<br/>cu118-cu128"]
        ROCmPy["ROCm PyTorch<br/>rocm5.5-6.4"]
        XPUPy["XPU PyTorch<br/>Intel GPU"]
        MPSPy["MPS PyTorch<br/>Apple Silicon"]
        JetsonPy["Jetson PyTorch<br/>ARM64+Tegra"]
        CPUPy["CPU PyTorch<br/>Fallback"]
    end
    
    subgraph Docker["Docker Images"]
        DockerBuild["docker build<br/>Multi-stage<br/>Dockerfile"]
        CPUImage["ebook2audiobook:cpu<br/>amd64/arm64"]
        CUDAImage["ebook2audiobook:cu128<br/>amd64 only<br/>CUDA 12.8"]
        ROCmImage["ebook2audiobook:rocm61<br/>amd64 only<br/>ROCm 6.1"]
        XPUImage["ebook2audiobook:xpu<br/>amd64 only<br/>Intel GPU"]
        JetsonImage["ebook2audiobook:jetson61<br/>arm64 only<br/>JetPack 6.1"]
    end
    
    subgraph Runtime["Application Runtime"]
        AppMain["app.py:main()<br/>SessionContext<br/>Core logic"]
    end
    
    ShScript --> CheckEnv
    CmdScript --> CheckEnv
    DirectPy --> CheckEnv
    
    CheckEnv -->|"No python_env/"| NativeSetup
    CheckEnv -->|"--script_mode=FULL_DOCKER"| DockerSetup
    
    NativeSetup --> PkgMgr
    PkgMgr --> SysDeps
    SysDeps --> Conda
    Conda --> DeviceDetect
    
    DeviceDetect --> HWCheck
    HWCheck --> CUDAPy
    HWCheck --> ROCmPy
    HWCheck --> XPUPy
    HWCheck --> MPSPy
    HWCheck --> JetsonPy
    HWCheck --> CPUPy
    
    DockerSetup --> DockerBuild
    DockerBuild --> CPUImage
    DockerBuild --> CUDAImage
    DockerBuild --> ROCmImage
    DockerBuild --> XPUImage
    DockerBuild --> JetsonImage
    
    CUDAPy --> AppMain
    ROCmPy --> AppMain
    XPUPy --> AppMain
    MPSPy --> AppMain
    JetsonPy --> AppMain
    CPUPy --> AppMain
    CPUImage --> AppMain
    CUDAImage --> AppMain
    ROCmImage --> AppMain
    XPUImage --> AppMain
    JetsonImage --> AppMain
```

**Deployment Modes and Hardware Support**

### Native Installation

Native mode installs dependencies directly on the host OS:

1. **Package Manager Installation** - Uses Homebrew (macOS), apt/dnf/pacman (Linux), or Scoop (Windows) to install system dependencies
2. **System Dependencies** - Installs `calibre`, `ffmpeg`, `espeak-ng`, `tesseract`, `nodejs`, `sox`
3. **Python Environment** - Creates isolated environment in `python_env/` using Miniforge3 (Python 3.10-3.12)
4. **Hardware Detection** - `DeviceInstaller.detect_device()` identifies GPU type and version
5. **PyTorch Installation** - Installs appropriate PyTorch build from `lib.conf.torch_matrix` URLs

Supported hardware configurations:
- **CUDA**: NVIDIA GPUs with CUDA 11.8 to 12.8
- **ROCm**: AMD GPUs with ROCm 5.5 to 6.4
- **XPU**: Intel discrete GPUs (Arc, Flex)
- **MPS**: Apple Silicon M1/M2/M3 with Metal Performance Shaders
- **Jetson**: NVIDIA Jetson devices (Orin, Xavier) with JetPack 6.0-6.1
- **CPU**: Fallback for systems without GPU

### Docker Deployment

Docker mode uses pre-built images with all dependencies:

- Images are built via multi-stage Dockerfile targeting specific hardware
- `docker build --build-arg DEVICE_TAG=cu128` selects hardware variant
- Volume mounts: `/app/ebooks`, `/app/audiobooks`, `/app/models`, `/app/voices`
- Environment variables: `GRADIO_DEBUG`, `HF_HOME`, `TORCH_HOME`
- Docker Compose supports `DEVICE_TAG` environment variable

Sources:
- [ebook2audiobook.sh:1-150]()
- [ebook2audiobook.cmd:1-150]()
- [lib/classes/device_installer.py:1-200]()
- [lib/conf.py:75-129]()
- [Dockerfile:1-100]()

## Session Management and State

The system uses a multiprocessing-safe session architecture to support concurrent conversions:

```mermaid
graph TB
    subgraph Lifecycle["Session Lifecycle"]
        Request["User Request<br/>Web or CLI"]
        Create["SessionContext<br/>UUID generation"]
        Track["SessionTracker<br/>start_session()<br/>Mark active"]
        State["DictProxy<br/>Multiprocessing-safe<br/>Shared memory"]
    end
    
    subgraph StateContents["Session State"]
        Meta["Metadata<br/>session_id<br/>status: ready/converting<br/>cancellation_requested"]
        Config["Configuration<br/>language<br/>tts_engine<br/>device<br/>output_format"]
        Paths["Paths<br/>process_dir<br/>custom_model_dir<br/>voice_dir<br/>audiobooks_dir"]
        Data["Uploaded Data<br/>ebook file<br/>voice file<br/>custom_model"]
        Params["Engine Parameters<br/>temperature<br/>speed<br/>num_beams"]
    end
    
    subgraph Workers["Concurrent Workers"]
        Worker1["Worker Process 1<br/>convert_ebook()"]
        Worker2["Worker Process 2<br/>convert_ebook()"]
        ProgressQ["Progress Queues<br/>multiprocessing.Queue"]
    end
    
    subgraph Operations["Session Operations"]
        Get["get_session()<br/>Retrieve state"]
        Update["Update state<br/>Thread-safe writes"]
        Progress["Report progress<br/>Queue messages"]
        Cancel["Cancel request<br/>Set flag"]
        End["end_session()<br/>Cleanup resources"]
    end
    
    Request --> Create
    Create --> Track
    Track --> State
    
    State --> Meta
    State --> Config
    State --> Paths
    State --> Data
    State --> Params
    
    State --> Worker1
    State --> Worker2
    
    Worker1 --> Get
    Worker2 --> Get
    
    Get --> Update
    Update --> Progress
    
    Progress --> ProgressQ
    
    Request --> Cancel
    Cancel --> State
    
    Worker1 --> End
    Worker2 --> End
    End --> Track
```

**Session Management Architecture**

### SessionContext and SessionTracker

`SessionContext` creates a unique session identifier (UUID) for each conversion, storing state in a `multiprocessing.Manager().dict()` proxy object that allows safe concurrent access across processes.

`SessionTracker` maintains a set of active sessions to prevent duplicate conversions and track resource usage.

### State Contents

Each session state contains:
- **Metadata**: `session_id`, `status` (ready/converting/complete), `is_gui_process`, `cancellation_requested`
- **Configuration**: `language`, `tts_engine`, `device`, `output_format`, `output_channel`
- **Paths**: `process_dir`, `custom_model_dir`, `voice_dir`, `audiobooks_dir`
- **Uploaded Data**: `ebook`, `voice`, `custom_model` file paths
- **Engine Parameters**: TTS-specific settings (temperature, speed, etc.)

### Progress Reporting

Progress updates are sent via `multiprocessing.Queue` objects:
- Each sentence completion triggers a queue message
- GUI mode polls the queue to update progress bars
- Headless mode prints progress to console
- Format: `{'type': 'progress', 'current': 5, 'total': 100, 'message': 'Processing...'}`

### Cancellation Support

Users can cancel running conversions:
- GUI: Click [X] on the ebook upload component
- System sets `session['cancellation_requested'] = True`
- Worker processes poll this flag between sentences
- Cleanup occurs via `end_session()` removing temporary files

Sources:
- [lib/core.py:1-100]()
- [lib/session.py:1-150]()
- [app.py:238-240]()

## Configuration System

The system uses a three-tier configuration architecture:

### Configuration Files

| File | Purpose | Key Contents |
|------|---------|--------------|
| `lib/conf.py` | System-wide settings | Device mappings, paths, environment variables, PyTorch matrix, interface settings |
| `lib/conf_models.py` | TTS engine definitions | `TTS_ENGINES` mapping, `default_engine_settings`, fine-tuned model presets |
| `lib/conf_lang.py` | Language support | `language_mapping` (1158 languages), punctuation rules, phoneme mappings |

### Environment Variables

The system sets 40+ environment variables at startup in `lib/conf.py:22-59`:

```python
os.environ['COQUI_TOS_AGREED'] = '1'
os.environ['HUGGINGFACE_HUB_CACHE'] = tts_dir
os.environ['TORCH_HOME'] = tts_dir
os.environ['CALIBRE_TEMP_DIR'] = tmp_dir
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:128,garbage_collection_threshold:0.6'
```

These control model caching, memory allocation, and library behavior.

### Default Settings

Key defaults defined in `lib/conf.py`:
- `default_device = 'cpu'` - Hardware selection
- `default_output_format = 'm4b'` - Audiobook format
- `default_output_channel = 'mono'` - Audio channel configuration
- `default_audio_proc_format = 'flac'` - Intermediate processing format
- `interface_port = 7860` - Gradio web interface port
- `interface_concurrency_limit = 1` - Simultaneous conversions allowed

TTS engine defaults in `lib/conf_models.py`:
- `default_tts_engine` - Selected based on language
- `default_engine_settings` - Per-engine parameters (temperature, speed, etc.)
- `default_fine_tuned` - Path to fine-tuned model presets

### User Customization

Users can override defaults via:
1. **Command-line arguments** - `--device CUDA`, `--output_format mp3`, etc.
2. **GUI dropdowns** - Interactive selection in web interface
3. **Session restoration** - `--session UUID` reuses previous settings
4. **Environment variables** - `GRADIO_DEBUG=1`, `DEVICE_TAG=cu128`

Sources:
- [lib/conf.py:1-189]()
- [lib/conf_models.py:1-100]()
- [lib/conf_lang.py:1-150]()

## Conclusion

ebook2audiobook is a comprehensive system for converting ebooks to audiobooks, offering flexibility in TTS engines, language support, and deployment options. Its modular architecture allows for easy extension and customization, while providing a user-friendly interface for both technical and non-technical users.

The system leverages modern TTS technology to produce natural-sounding audiobooks with proper chapter structure and metadata, making it a valuable tool for accessibility, learning, and convenience.

Sources:
- [README.md:108-126]() - Features
- [README.md:1-7]() - Introduction

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.egg-info/requires.txt
- ebook2audiobook.sh
- lib/classes/device_installer.py
- podman-compose.yml
- pyproject.toml
- requirements.txt
- setup.py

</details>



This page provides detailed instructions for installing ebook2audiobook on your system. It covers native installation on Windows, macOS, and Linux, as well as Docker-based deployment. Hardware detection and device-specific package installation are also documented.

For information about running the application after installation, see [Quick Start Guide](#1.2). For Docker deployment configuration and orchestration, see [Docker Deployment](#5.3). For hardware-specific optimization details, see [Hardware Detection and Device Support](#5.1).

---

## System Requirements

The following minimum and recommended specifications apply to all installation methods:

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| RAM | 2 GB | 8 GB |
| VRAM | 1 GB | 4 GB |
| Python | 3.10 | 3.12 |
| Storage | 10 GB | 50 GB (for model cache) |

**Supported Hardware Platforms:**

| Platform | Native | Docker | Notes |
|----------|--------|--------|-------|
| CPU (Intel, AMD, ARM) | ✓ | ✓ | Slow TTS performance |
| NVIDIA CUDA | ✓ | ✓ | CUDA 11.8 - 12.8 |
| AMD ROCm | ✓ | ✓ | ROCm 6.0 - 6.2 |
| Intel XPU | ✓ | ✓ | oneAPI required |
| Apple Silicon (MPS) | ✓ | ✗ | Metal acceleration |
| NVIDIA Jetson | ✓ | ✓ | JetPack 6.0+ |

**Sources:** [README.md:127-135](), [lib/classes/device_installer.py:19-21]()

---

## Installation Flow Overview

```mermaid
flowchart TD
    Start["User starts installation"]
    ChooseMethod{"Installation method?"}
    
    Start --> ChooseMethod
    
    ChooseMethod -->|"Native"| DetectOS{"Detect OS"}
    ChooseMethod -->|"Docker"| DockerPath["Docker installation path"]
    
    DetectOS -->|"Linux/macOS"| ShScript["Execute ebook2audiobook.sh"]
    DetectOS -->|"Windows"| CmdScript["Execute ebook2audiobook.cmd"]
    
    ShScript --> CheckProgs1["check_required_programs()"]
    CmdScript --> CheckProgs2["check_required_programs()"]
    
    CheckProgs1 --> MissingProgs1{"Programs missing?"}
    CheckProgs2 --> MissingProgs2{"Programs missing?"}
    
    MissingProgs1 -->|"Yes"| InstallPkgMgr1["Install package manager<br/>(Homebrew/apt/dnf/pacman)"]
    MissingProgs2 -->|"Yes"| InstallScoop["Install Scoop"]
    
    InstallPkgMgr1 --> InstallSysDeps1["install_programs()<br/>calibre, ffmpeg, espeak-ng,<br/>tesseract, sox, nodejs, rust"]
    InstallScoop --> InstallSysDeps2["install_programs()<br/>Same dependencies"]
    
    MissingProgs1 -->|"No"| CheckConda1["check_conda()"]
    MissingProgs2 -->|"No"| CheckConda2["check_conda()"]
    
    InstallSysDeps1 --> CheckConda1
    InstallSysDeps2 --> CheckConda2
    
    CheckConda1 --> CondaMissing1{"Miniforge3 exists?"}
    CheckConda2 --> CondaMissing2{"Miniforge3 exists?"}
    
    CondaMissing1 -->|"No"| InstallMiniforge1["Download & install Miniforge3<br/>to ~/Miniforge3"]
    CondaMissing2 -->|"No"| InstallMiniforge2["Download & install Miniforge3<br/>to %USERPROFILE%\Miniforge3"]
    
    CondaMissing1 -->|"Yes"| CreateVenv1["conda create python_env"]
    CondaMissing2 -->|"Yes"| CreateVenv2["conda create python_env"]
    InstallMiniforge1 --> CreateVenv1
    InstallMiniforge2 --> CreateVenv2
    
    CreateVenv1 --> InstallPyPkgs1["install_python_packages()<br/>40+ packages from requirements.txt"]
    CreateVenv2 --> InstallPyPkgs2["install_python_packages()<br/>Same packages"]
    
    InstallPyPkgs1 --> DetectHW1["DeviceInstaller.detect_device()"]
    InstallPyPkgs2 --> DetectHW2["DeviceInstaller.detect_device()"]
    
    DetectHW1 --> InstallPyTorch1["install_device_packages()<br/>PyTorch for detected hardware"]
    DetectHW2 --> InstallPyTorch2["install_device_packages()<br/>PyTorch for detected hardware"]
    
    InstallPyTorch1 --> Sitecustomize1["check_sitecustomized()<br/>Copy sitecustomize.py hook"]
    InstallPyTorch2 --> Sitecustomize2["check_sitecustomized()<br/>Copy sitecustomize.py hook"]
    
    Sitecustomize1 --> Complete1["Installation complete<br/>Ready to run"]
    Sitecustomize2 --> Complete2["Installation complete<br/>Ready to run"]
    
    DockerPath --> DockerBuild["Execute with --script_mode build_docker"]
    DockerBuild --> DockerDetectHW["detect_device() for tag selection"]
    DockerDetectHW --> DockerBuildImg["docker build with Dockerfile<br/>Install all dependencies in container"]
    DockerBuildImg --> DockerComplete["Docker image ready<br/>ebook2audiobook:TAG"]
```

**Sources:** [ebook2audiobook.sh:364-546](), [ebook2audiobook.cmd:236-438](), [Dockerfile:1-120]()

---

## Native Installation

### Prerequisites Installation by Platform

The system requires several external programs that must be installed before Python dependencies. The launcher scripts automatically detect and install missing programs using platform-specific package managers.

**Required System Programs:**

| Program | Purpose | Windows Package | Linux/macOS Package |
|---------|---------|-----------------|---------------------|
| `calibre` | eBook format conversion | `calibre-normal` | `calibre` |
| `ffmpeg` | Audio processing | `ffmpeg` | `ffmpeg` |
| `espeak-ng` | Phonemization | `espeak-ng` | `espeak-ng` |
| `tesseract` | OCR for image-based PDFs | `tesseract` | `tesseract-ocr` |
| `sox` | Audio utilities | `sox` | `sox` |
| `nodejs` | JavaScript runtime | `nodejs` | `nodejs` |
| `rust` | Compiler for native deps | `rustup` | `rust` / `rustc` |

**Sources:** [ebook2audiobook.sh:46](), [ebook2audiobook.cmd:59]()

---

### Linux and macOS Installation

The installation process is handled by the `ebook2audiobook.sh` script, which performs detection, installation, and environment setup.

**Installation Steps:**

```mermaid
sequenceDiagram
    participant User
    participant Script as ebook2audiobook.sh
    participant PkgMgr as Package Manager
    participant Miniforge as Miniforge3
    participant DeviceInst as DeviceInstaller
    
    User->>Script: Execute ./ebook2audiobook.sh
    Script->>Script: Parse arguments<br/>Set SCRIPT_MODE=native
    
    alt macOS and not zsh
        Script->>Script: Switch to zsh<br/>exec env zsh "$0" "$@"
    end
    
    Script->>Script: check_required_programs(HOST_PROGRAMS)
    
    alt Programs missing
        Script->>PkgMgr: Detect package manager<br/>(brew/apt/dnf/pacman/zypper)
        
        alt macOS without Homebrew
            Script->>PkgMgr: Install Homebrew<br/>curl $BREW_INSTALLER_URL
            PkgMgr-->>Script: Homebrew installed
        end
        
        Script->>PkgMgr: install_programs()<br/>Install each missing program
        
        alt Special: calibre
            PkgMgr->>PkgMgr: wget $CALIBRE_INSTALLER_URL<br/>Execute installer
        end
        
        alt Special: rust
            PkgMgr->>PkgMgr: curl $RUST_INSTALLER_URL<br/>sh -s -- -y
        end
        
        alt Special: tesseract
            PkgMgr->>PkgMgr: Install tesseract-ocr<br/>Detect OS language
            PkgMgr->>PkgMgr: Install tesseract-ocr-$ISO3_LANG
        end
        
        PkgMgr-->>Script: All programs installed
    end
    
    Script->>Script: check_conda()
    
    alt Miniforge3 not found
        Script->>Miniforge: Download installer<br/>$MINIFORGE_MACOSX_INSTALLER_URL<br/>or $MINIFORGE_LINUX_INSTALLER_URL
        Script->>Miniforge: bash installer.sh -b -u -p $CONDA_HOME
        Miniforge-->>Script: Miniforge3 installed at ~/Miniforge3
        Script->>Script: Update .zshrc/.bashrc<br/>Add conda to PATH
    end
    
    alt python_env not exists
        Script->>Miniforge: conda create --prefix ./python_env<br/>python=$PYTHON_VERSION
        Script->>Miniforge: conda activate ./python_env
        Script->>Script: install_python_packages()<br/>Iterate requirements.txt
        Script->>Script: pip install each package<br/>40+ packages
        Script->>Script: python -m unidic download
    end
    
    Script->>DeviceInst: source conda.sh<br/>conda activate ./python_env<br/>python check_device_info(native)
    DeviceInst->>DeviceInst: detect_device()<br/>Check hardware<br/>Parse toolkit versions
    DeviceInst-->>Script: JSON device_info string
    
    Script->>DeviceInst: python install_device_packages(device_info)
    DeviceInst->>DeviceInst: Parse JSON<br/>Build PyTorch wheel URL<br/>pip install PyTorch + variants
    DeviceInst-->>Script: Exit code 0
    
    Script->>Script: check_sitecustomized()<br/>Copy sitecustomize.py to site-packages
    
    Script->>Script: check_desktop_app()<br/>Create .app bundle (macOS)<br/>or .desktop entry (Linux)
    
    Script->>User: Launch python app.py
```

**Key Script Functions:**

- **`check_required_programs()`** [ebook2audiobook.sh:364-388](): Iterates over `HOST_PROGRAMS` array and checks if each binary exists using `command -v`. Returns array of missing programs.

- **`install_programs()`** [ebook2audiobook.sh:390-546](): Detects package manager (`brew` on macOS, `apt-get`/`dnf`/`pacman`/`zypper`/`emerge`/`apk` on Linux) and installs missing programs. Special handling for `calibre` (direct installer), `rust` (rustup), and `tesseract` (includes language pack).

- **`check_conda()`** [ebook2audiobook.sh:548-635](): Checks if `conda` command exists and if `$CONDA_HOME/etc/profile.d/conda.sh` exists. If not, downloads and installs Miniforge3. Creates isolated Python environment at `./python_env` if missing. Calls `install_python_packages()`.

- **`install_python_packages()`** [ebook2audiobook.sh:645-671](): Purges pip cache, upgrades pip/setuptools/wheel, installs `llvmlite` and `numba` as binary wheels, then iterates through `requirements.txt` installing each package. Downloads unidic data.

- **`check_sitecustomized()`** [ebook2audiobook.sh:698-711](): Copies `components/sitecustomize.py` to the Python environment's `site-packages` directory. This hook file customizes Python's import behavior for the application.

**Environment Variables Set:**

[ebook2audiobook.sh:23-34]() sets critical environment variables:

```bash
SCRIPT_DIR="$(cd "$(dirname "$script_path")" && pwd -P)"
PYTHONUTF8="1"
PYTHONIOENCODING="utf-8"
TTS_CACHE="$SCRIPT_DIR/models"
TESSDATA_PREFIX="$SCRIPT_DIR/models/tessdata"
TMPDIR="$SCRIPT_DIR/tmp"
CONDA_HOME="$HOME/Miniforge3"
CONDA_BIN_PATH="$CONDA_HOME/bin"
CONDA_ENV="$CONDA_HOME/etc/profile.d/conda.sh"
PATH="$CONDA_BIN_PATH:${PATH-}"
APP_VERSION=$(<"$SCRIPT_DIR/VERSION.txt")
```

**Sources:** [ebook2audiobook.sh:1-835](), [README.md:146-177]()

---

### Windows Installation

Windows installation is handled by `ebook2audiobook.cmd`, which uses PowerShell for advanced operations and Scoop as the package manager.

**Installation Steps:**

```mermaid
sequenceDiagram
    participant User
    participant Script as ebook2audiobook.cmd
    participant PS as PowerShell
    participant Scoop
    participant Miniforge as Miniforge3
    participant DeviceInst as DeviceInstaller
    
    User->>Script: Execute ebook2audiobook.cmd
    Script->>Script: chcp 65001 (UTF-8)<br/>Set PS_EXE (pwsh or powershell)
    Script->>PS: Check Constrained Language Mode
    
    alt Constrained Mode Detected
        PS-->>Script: exit 99
        Script->>User: ERROR: Not supported
    end
    
    Script->>Script: Enable ANSI VT mode<br/>reg add VirtualTerminalLevel
    Script->>Script: parse_args<br/>Set SCRIPT_MODE=native
    
    Script->>Script: check_scoop()
    
    alt Scoop not found
        Script->>PS: Set-ExecutionPolicy RemoteSigned
        Script->>PS: iwr get.scoop.sh | iex
        PS->>Scoop: Install Scoop to ~\scoop
        Scoop-->>Script: Scoop installed
        Script->>Scoop: scoop install git
        Script->>Scoop: scoop bucket add muggle
        Script->>Scoop: scoop bucket add extras
        Script->>Scoop: scoop bucket add versions
        Script->>Script: Append to .installed log
        Script->>Script: Restart script in new cmd
    end
    
    Script->>Script: check_required_programs()
    
    alt Programs missing
        Script->>Scoop: scoop install cmake rustup python312<br/>calibre-normal ffmpeg nodejs<br/>espeak-ng sox tesseract
        
        alt Special: tesseract
            Script->>Script: Detect OS language (OS_LANG)
            Script->>Script: call get_iso3_lang(OS_LANG)<br/>Returns ISO3_LANG
            Script->>PS: Invoke-WebRequest<br/>tessdata_best/%ISO3_LANG%.traineddata
            PS-->>Script: Language pack installed
        end
        
        Scoop-->>Script: All programs installed
    end
    
    Script->>Script: check_conda()
    
    alt Miniforge3 not found
        Script->>PS: Invoke-WebRequest $CONDA_URL<br/>Download Miniforge3-Windows-x86_64.exe
        Script->>Script: start /wait installer.exe<br/>/JustMe /RegisterPython=0 /S
        Script-->>Script: Miniforge3 installed
        Script->>Script: conda config --set auto_activate false
        Script->>Script: Append to .installed log
        Script->>Script: Restart script
    end
    
    alt CONDA_DEFAULT_ENV or VIRTUAL_ENV set
        Script->>User: ERROR: Virtual env detected<br/>Must exit all venvs first
    end
    
    alt python_env not exists
        Script->>Miniforge: conda create --prefix ./python_env<br/>python=%PYTHON_VERSION%
        Script->>Miniforge: conda activate ./python_env
        Script->>Script: install_python_packages()<br/>Iterate requirements.txt
        Script->>Script: pip install each package
        Script->>Script: python -m unidic download
    end
    
    Script->>Script: conda activate ./python_env
    Script->>DeviceInst: python check_device_info(native)
    DeviceInst->>DeviceInst: detect_device()<br/>Check hardware
    DeviceInst-->>Script: JSON device_info string
    
    Script->>DeviceInst: python install_device_packages(device_info)
    DeviceInst->>DeviceInst: Parse JSON<br/>Build PyTorch wheel URL<br/>pip install PyTorch
    DeviceInst-->>Script: Exit code 0
    
    Script->>Script: check_sitecustomized()<br/>Copy sitecustomize.py to site-packages
    
    Script->>Script: build_gui()<br/>Create Start Menu entry<br/>Create Desktop shortcut<br/>Add to Uninstall registry
    
    Script->>User: Launch python app.py
```

**Key Script Functions:**

- **`check_scoop()`** [ebook2audiobook.cmd:236-248](): Checks if `scoop` command exists using `where.exe`. If not found, sets `OK_SCOOP=1` to trigger installation.

- **`install_programs()`** [ebook2audiobook.cmd:269-386](): 
  - Installs Scoop if `OK_SCOOP=1` by executing PowerShell commands to download and run the Scoop installer script.
  - Adds `muggle`, `extras`, and `versions` buckets to Scoop for broader package availability.
  - Installs Miniforge3 if `OK_CONDA=1` by downloading the Windows installer and executing it with silent flags.
  - For each missing program, executes `scoop install {program}`.
  - Special case for `tesseract`: downloads language pack `.traineddata` file for detected system language.

- **`check_conda()`** [ebook2audiobook.cmd:388-438](): Checks for existing Conda/virtual environments and errors if detected. Creates `./python_env` using conda if it doesn't exist. Calls `install_python_packages()`.

- **`install_python_packages()`** [ebook2audiobook.cmd:448-468](): Purges pip cache, upgrades pip/setuptools/wheel, installs packages from `requirements.txt`, downloads unidic data.

- **`build_gui()`** [ebook2audiobook.cmd:182-206](): Creates Windows shortcuts using PowerShell `WScript.Shell`. Creates Start Menu folder `%APPDATA%\Microsoft\Windows\Start Menu\Programs\ebook2audiobook\` and Desktop shortcut. Registers application in Windows Uninstall registry at `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\ebook2audiobook`. Launches a minimized PowerShell window that monitors for the Gradio server to start on port 7860 and opens the default browser.

**Environment Variables Set:**

[ebook2audiobook.cmd:36-80]() sets environment variables:

```batch
SCRIPT_DIR=%~dp0
PYTHONUTF8=1
PYTHONIOENCODING=utf-8
TMP=%SCRIPT_DIR%\tmp
TEMP=%SCRIPT_DIR%\tmp
ESPEAK_DATA_PATH=%USERPROFILE%\scoop\apps\espeak-ng\current\eSpeak NG\espeak-ng-data
SCOOP_HOME=%USERPROFILE%\scoop
CONDA_HOME=%USERPROFILE%\Miniforge3
CONDA_ENV=%CONDA_HOME%\condabin\conda.bat
TESSDATA_PREFIX=%SCRIPT_DIR%\models\tessdata
PATH=%SCOOP_SHIMS%;%SCOOP_APPS%;%CONDA_PATH%;%NODE_PATH%;%PATH%
```

**Sources:** [ebook2audiobook.cmd:1-687](), [README.md:164-177]()

---

## Hardware Detection and PyTorch Installation

After system dependencies and Python packages are installed, the `DeviceInstaller` class detects available hardware and installs the appropriate PyTorch variant.

**Hardware Detection Logic:**

```mermaid
flowchart TD
    Start["DeviceInstaller.detect_device()"]
    
    Start --> CheckForced{"DEVICE_TAG env var set?"}
    
    CheckForced -->|"Yes"| ParseTag["Parse tag<br/>(cu/rocm/jetson/xpu/mps/cpu)"]
    ParseTag --> ForcedReturn["Return (name, tag, 'Hardware forced')"]
    
    CheckForced -->|"No"| CheckArch{"Check architecture"}
    
    CheckArch --> JetsonCheck{"ARM64 + tegra detected?"}
    JetsonCheck -->|"Yes"| ReadTegra["Read /etc/nv_tegra_release"]
    ReadTegra --> ParseJetPack["jetpack_version()<br/>Parse L4T version"]
    ParseJetPack --> JetPackVer{"JetPack version?"}
    
    JetPackVer -->|"< 6.0"| UnsupportedJP["Return ('unsupported', msg)"]
    JetPackVer -->|"6.0.x"| Jetson60["Return ('jetson', 'jetson60', msg)"]
    JetPackVer -->|"6.1.x"| Jetson61["Return ('jetson', 'jetson61', msg)"]
    
    JetsonCheck -->|"No"| CheckROCm["has_working_rocm() && has_amd_gpu_pci()"]
    CheckROCm -->|"Yes"| ReadROCmVer["Read /opt/rocm/.info/version<br/>or %ROCM_PATH%\version"]
    ReadROCmVer --> ParseROCm["lib_version_parse()<br/>Extract version"]
    ParseROCm --> CompareROCm["toolkit_version_compare()<br/>Check against rocm_version_range"]
    CompareROCm --> ROCmResult{"Version in range?"}
    
    ROCmResult -->|"Too old"| TooOldROCm["Return msg: 'Please upgrade'"]
    ROCmResult -->|"Too new"| TooNewROCm["Return msg: 'Falling back to CPU'"]
    ROCmResult -->|"Valid"| ROCmOK["Set devices['ROCM']['found']=True<br/>Return ('rocm', 'rocm{major}{minor}', msg)"]
    
    CheckROCm -->|"No"| CheckCUDA["has_working_cuda() && has_nvidia_gpu_pci()"]
    CheckCUDA -->|"Yes"| ReadCUDARuntime["Try ctypes.CDLL('libcudart.so')<br/>or cudart64_*.dll"]
    ReadCUDARuntime --> GetCUDAVer["cudaRuntimeGetVersion()<br/>cudaGetDeviceCount()"]
    GetCUDAVer --> HasDevices{"Device count > 0?"}
    
    HasDevices -->|"No"| NoDevices["Return msg: 'Runtime present but no devices'"]
    HasDevices -->|"Yes"| ParseCUDA["Extract major.minor<br/>e.g. 12.8"]
    ParseCUDA --> CompareCUDA["toolkit_version_compare()<br/>Check against cuda_version_range"]
    CompareCUDA --> CUDAResult{"Version in range?"}
    
    CUDAResult -->|"Too old"| TooOldCUDA["Return msg: 'Please upgrade'"]
    CUDAResult -->|"Too new"| TooNewCUDA["Return msg: 'Falling back to CPU'"]
    CUDAResult -->|"Valid"| CUDAOK["Set devices['CUDA']['found']=True<br/>Return ('cuda', 'cu{major}{minor}', msg)"]
    
    CheckCUDA -->|"No"| CheckXPU["has_working_xpu() && has_intel_gpu_pci()"]
    CheckXPU -->|"Yes"| ReadXPUVer["Read /opt/intel/oneapi/version.txt<br/>or %ONEAPI_ROOT%\version.txt"]
    ReadXPUVer --> ParseXPU["lib_version_parse()"]
    ParseXPU --> CompareXPU["toolkit_version_compare()<br/>Check against xpu_version_range"]
    CompareXPU --> XPUOK["Return ('xpu', 'xpu', msg)"]
    
    CheckXPU -->|"No"| CheckMPS["sys.platform == 'darwin' && torch.backends.mps.is_available()"]
    CheckMPS -->|"Yes"| MPSOK["Return ('mps', 'mps', msg)"]
    
    CheckMPS -->|"No"| FallbackCPU["Return ('cpu', 'cpu', 'No accelerator detected')"]
```

**Hardware Check Functions:**

The detection logic uses multiple helper functions to probe hardware:

- **`has_cmd(cmd)`**: Checks if command exists using `shutil.which()` [lib/classes/device_installer.py:61-62]()

- **`try_cmd(cmd)`**: Executes shell command and returns output [lib/classes/device_installer.py:64-73]()

- **`has_nvidia_gpu_pci()`** [lib/classes/device_installer.py:246-286](): 
  - On Linux: Reads `/sys/bus/pci/devices/*/vendor` for `0x10de` (NVIDIA) and `/sys/bus/pci/devices/*/class` for VGA/3D. Falls back to `lspci -nn`.
  - On Windows: Checks `nvidia-smi`, `wmic`, or PowerShell `Get-PnpDevice` for `ven_10de`.
  - On macOS: Always returns False (NVIDIA not supported).

- **`has_working_cuda()`** [lib/classes/device_installer.py:297-307](): Executes `nvidia-smi -L` and checks output contains "gpu" without errors.

- **`has_amd_gpu_pci()`** [lib/classes/device_installer.py:185-223](): Similar to NVIDIA check but for vendor IDs `0x1002`/`0x1022` (AMD).

- **`has_working_rocm()`** [lib/classes/device_installer.py:225-244](): Checks `/dev/kfd` exists, `rocminfo` command exists, and its output contains "agent" and "gpu" without errors. ROCm only supported on Linux.

- **`has_intel_gpu_pci()`** [lib/classes/device_installer.py:309-347](): Checks for vendor ID `0x8086` (Intel).

- **`has_working_xpu()`** [lib/classes/device_installer.py:349-376](): 
  - On Linux: Checks `/dev/dri/renderD128` exists, `sycl-ls` shows Level Zero GPU, or `clinfo` shows Intel GPU.
  - On Windows: Checks `sycl-ls` output contains "gpu".

**Version Parsing:**

- **`lib_version_parse(text)`** [lib/classes/device_installer.py:75-136](): Uses regex to extract version numbers from toolkit info files or JSON output. Handles CUDA version.json, ROCm version files, and oneAPI version.txt.

- **`toolkit_version_compare(version_str, version_range)`** [lib/classes/device_installer.py:138-154](): Compares detected version against min/max tuples defined in configuration. Returns -1 (too old), 0 (valid), 1 (too new).

**PyTorch Installation:**

After detection, `install_device_packages(device_info)` [lib/classes/device_installer.py:686-696]() constructs the appropriate PyTorch wheel URL and installs it:

```python
def install_device_packages(self, data:str)->int:
    device_info = json.loads(data)
    # Build wheel URL based on:
    # - device_info["name"] (cuda/rocm/xpu/jetson/mps/cpu)
    # - device_info["os"] (win/macosx_11_0/manylinux_2_28)
    # - device_info["arch"] (x86_64/aarch64)
    # - device_info["pyvenv"] (Python version tuple)
    # - device_info["tag"] (cu128/rocm61/etc.)
    
    # Constructs URLs like:
    # https://download.pytorch.org/whl/cu128/torch-2.7.1%2Bcu128-cp312-cp312-linux_x86_64.whl
    
    # Installs torch, torchaudio, torchvision
    # Plus device-specific packages (intel-extension-for-pytorch for XPU, etc.)
```

**Device-Specific Package Tables:**

The `devices` dictionary in [lib/conf.py]() defines supported hardware:

| Device Key | Tags | Version Range | Extra Packages |
|------------|------|---------------|----------------|
| `CUDA` | cu118, cu121, cu124, cu128 | 11.8 - 12.8 | None |
| `ROCM` | rocm55, rocm60, rocm61, rocm62, rocm64 | 6.0 - 6.2 | None |
| `XPU` | xpu | oneAPI 2024+ | intel-extension-for-pytorch |
| `JETSON` | jetson60, jetson61 | JetPack 6.0+ | None (ARM PyTorch) |
| `MPS` | mps | macOS only | None (built into PyTorch) |
| `CPU` | cpu | Any | None |

**Sources:** [lib/classes/device_installer.py:59-708](), [ebook2audiobook.sh:673-696](), [ebook2audiobook.cmd:470-498]()

---

## Docker Installation

Docker installation bypasses native system setup by encapsulating all dependencies in a container image. The image is built using the same launcher scripts in `build_docker` mode.

**Docker Build Process:**

```mermaid
flowchart LR
    Start["User executes build command"]
    
    Start --> ParseArgs["Parse --script_mode build_docker<br/>--docker_device cu128"]
    
    ParseArgs --> CheckDocker["check_docker()<br/>Verify docker command exists"]
    
    CheckDocker --> DetectDevice["check_device_info('build_docker')<br/>Returns JSON device_info"]
    
    DetectDevice --> SetTag["Extract TAG from device_info<br/>e.g. cu128, rocm61, cpu"]
    
    SetTag --> CheckImage{"Docker image<br/>ebook2audiobook:TAG<br/>already exists?"}
    
    CheckImage -->|"Yes"| Abort["Abort: Delete existing image first"]
    CheckImage -->|"No"| BuildImage["build_docker_image(device_info)"]
    
    BuildImage --> DockerCompose{"docker compose<br/>available?"}
    
    DockerCompose -->|"Yes"| ComposeB["docker compose build<br/>--no-cache<br/>--build-arg DEVICE_TAG=TAG<br/>--build-arg DOCKER_DEVICE_STR=device_info"]
    
    DockerCompose -->|"No"| DockerB["docker build<br/>--no-cache<br/>-t ebook2audiobook:TAG<br/>--build-arg DEVICE_TAG=TAG"]
    
    ComposeB --> ImageReady["Docker image built<br/>ebook2audiobook:TAG"]
    DockerB --> ImageReady
    
    ImageReady --> ShowCmds["Display run commands:<br/>GUI: docker run -p 7860:7860<br/>Headless: docker run -v volumes<br/>Compose: DEVICE_TAG=TAG docker compose up"]
```

**Dockerfile Stages:**

The [Dockerfile:1-120]() follows this structure:

1. **Base Image** [Dockerfile:1-2](): `python:${PYTHON_VERSION}-slim-bookworm` (Debian-based)

2. **Build Args** [Dockerfile:6-12](): Receives `DEVICE_TAG`, `DOCKER_DEVICE_STR`, `DOCKER_PROGRAMS_STR`, `CALIBRE_INSTALLER_URL`, `ISO3_LANG`

3. **System Dependencies** [Dockerfile:32-45](): Installs build tools, system libraries, and programs from `DOCKER_PROGRAMS_STR` array

4. **Optional Rust** [Dockerfile:50-54](): Conditionally installs Rust toolchain if `INSTALL_RUST=1`

5. **Calibre Installation** [Dockerfile:59-62](): Downloads and executes Calibre installer script

6. **Library Symlinks** [Dockerfile:67-73](): Creates compatibility symlinks for Calibre libraries (Debian vs. generic paths)

7. **Python Upgrade** [Dockerfile:75](): Upgrades pip, setuptools, wheel

8. **Volume Definitions** [Dockerfile:77-82](): Declares volumes for `/app/audiobooks`, `/app/voices`, `/app/models`, `/app/tmp`, `/app/ebooks`

9. **Copy Application** [Dockerfile:84-87](): Copies `ebook2audiobook.sh` and entire source tree to `/app`

10. **Build Dependencies** [Dockerfile:92](): Executes `./ebook2audiobook.sh --script_mode build_docker --docker_device "${DOCKER_DEVICE_STR}"` which:
    - Calls `install_python_packages()` to install all packages from requirements.txt
    - Calls `install_device_packages()` with the JSON device info to install PyTorch
    - Calls `check_sitecustomized()` to copy the sitecustomize.py hook

11. **Cleanup** [Dockerfile:97-115](): Removes unnecessary files, build tools, caches to reduce image size

12. **Entrypoint** [Dockerfile:119-120](): Sets entrypoint to `python3 -u app.py` with default CMD `["--script_mode", "full_docker"]`

**Build Commands:**

**Linux/macOS:**
```bash
./ebook2audiobook.sh --script_mode build_docker
# Detects hardware, builds appropriate image automatically
# Resulting image: ebook2audiobook:cu128 (or detected tag)
```

**Windows:**
```batch
ebook2audiobook.cmd --script_mode build_docker
# Same automatic detection
```

**Docker Compose:**

The [docker-compose.yml:1-37]() configuration defines:

- Image name: `ebook2audiobook:${DEVICE_TAG:-cu128}` (defaults to CUDA 12.8)
- Build args: `APP_VERSION`, `DEVICE_TAG` passed through
- Ports: 7860:7860
- GPU passthrough: `deploy.resources.reservations.devices` with `driver: nvidia`
- Volumes: Bind mounts current directory to `/app:rw`
- Environment: `NVIDIA_VISIBLE_DEVICES=all`, `NVIDIA_DRIVER_CAPABILITIES=compute,utility`

**Running Docker:**

```bash
# GUI mode
docker run --gpus all --rm -it -p 7860:7860 ebook2audiobook:cu128

# Headless mode
docker run --gpus all --rm -it \
  -v "/path/to/ebooks:/app/ebooks" \
  -v "/path/to/output:/app/audiobooks" \
  -p 7860:7860 ebook2audiobook:cu128 \
  --headless --ebook "/app/ebooks/book.epub"

# Docker Compose
DEVICE_TAG=cu128 docker compose up -d
```

**Hardware-Specific Docker Options:**

[ebook2audiobook.sh:722-730]() and [ebook2audiobook.cmd:534-550]() set device options:

| Tag | Docker Options | Python Version |
|-----|----------------|----------------|
| `cpu` | None | 3.12 |
| `cu*` | `--gpus all` | 3.12 |
| `rocm*` | `--device=/dev/kfd --device=/dev/dri` | 3.12 |
| `jetson*` | `--runtime nvidia --gpus all` | 3.10 |
| `xpu` | `--device=/dev/dri` | 3.12 |

**Sources:** [Dockerfile:1-120](), [docker-compose.yml:1-37](), [podman-compose.yml:1-36](), [ebook2audiobook.sh:713-772](), [ebook2audiobook.cmd:529-586]()

---

## Installation Verification

After installation completes, verify the setup by checking installed components:

**Check Python Environment:**

```bash
# Linux/macOS
source ~/Miniforge3/etc/profile.d/conda.sh
conda activate ./python_env
python --version  # Should show 3.10, 3.11, or 3.12
pip list | grep torch  # Verify PyTorch installed

# Windows
call %USERPROFILE%\Miniforge3\condabin\conda.bat activate .\python_env
python --version
pip list | findstr torch
```

**Check System Dependencies:**

```bash
# Linux/macOS
which calibre ffmpeg espeak-ng tesseract sox node

# Windows
where calibre ffmpeg espeak-ng tesseract sox node
```

**Check Hardware Detection:**

```bash
# Linux/macOS
./ebook2audiobook.sh --help
# Look for device detection output

# Windows
ebook2audiobook.cmd --help
```

**Test Minimal Conversion:**

```bash
# Create a test text file
echo "This is a test." > test.txt

# Convert it (should complete in seconds on GPU)
./ebook2audiobook.sh --headless --ebook test.txt --language eng

# Or Windows
ebook2audiobook.cmd --headless --ebook test.txt --language eng

# Check output
ls audiobooks/
# Should contain test.m4b or test.mp3
```

**Check Docker Installation:**

```bash
docker images | grep ebook2audiobook
# Should show ebook2audiobook:TAG

docker run --rm ebook2audiobook:TAG --version
# Should print version number

# Test Docker run
docker run --rm -it -p 7860:7860 ebook2audiobook:TAG
# Should start Gradio server, accessible at http://localhost:7860/
```

**Sources:** [README.md:183-231](), [ebook2audiobook.sh:776-829](), [ebook2audiobook.cmd:608-687]()

---

## Python Dependencies

The application requires 40+ Python packages installed from [requirements.txt:1-37]() and [pyproject.toml:19-57]():

**Core Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | ≤2.7.1 | Deep learning framework |
| `torchaudio` | ≤2.7.1 | Audio processing for PyTorch |
| `coqui-tts[languages]` | 0.27.2 | Text-to-speech engines |
| `gradio` | 5.49.1 | Web UI framework |
| `ebooklib` | Latest | EPUB parsing |
| `beautifulsoup4` | Latest | HTML parsing |
| `pymupdf` | Latest | PDF processing |
| `pytesseract` | Latest | OCR wrapper |
| `demucs` | Latest | Audio source separation |
| `pyannote-audio` | ≤3.4.0 | Voice activity detection |
| `stanza` | 1.10.1 | NLP text processing |
| `num2words` | Git HEAD | Number-to-word conversion |

**Language-Specific NLP:**

| Package | Languages Supported |
|---------|---------------------|
| `nagisa` | Japanese |
| `jieba` | Chinese (Simplified) |
| `pycantonese` | Cantonese |
| `pypinyin` | Chinese Pinyin |
| `pythainlp` | Thai |
| `hangul-romanize` | Korean |
| `indic-nlp-library` | Indian languages |
| `soynlp` | Korean |

**Installation Order:**

The `install_python_packages()` function follows this order:

1. Purge pip cache [ebook2audiobook.sh:647]()
2. Upgrade pip, setuptools, wheel [ebook2audiobook.sh:648]()
3. Install `llvmlite` and `numba` as binary wheels only [ebook2audiobook.sh:649]() (avoid compilation)
4. Iterate through requirements.txt, installing each package [ebook2audiobook.sh:660-666]()
5. Download unidic dictionary data [ebook2audiobook.sh:668]()

**Sources:** [requirements.txt:1-37](), [pyproject.toml:19-57](), [setup.py:17-38]()

---

## Troubleshooting Installation

**Common Issues:**

| Issue | Platform | Solution |
|-------|----------|----------|
| "Constrained Language Mode" | Windows | Corporate PowerShell lockdown. Use Docker instead. [ebook2audiobook.cmd:14-19]() |
| "Virtual environment detected" | All | Exit conda/venv before running script: `conda deactivate` |
| Scoop install fails | Windows | Ensure no antivirus blocking. Run as user (not admin). |
| Homebrew install fails | macOS | Check network. Homebrew requires Xcode Command Line Tools. |
| Calibre not found after install | Linux | Calibre installs to `/opt/calibre/ebook-convert`, may need PATH update. |
| PyTorch CUDA mismatch | All | Check CUDA version with `nvidia-smi`. Install matching PyTorch wheel. |
| ROCm not detected | Linux | Ensure `/dev/kfd` accessible: `ls -la /dev/kfd` |
| Import errors after install | All | Reinstall with `pip install --force-reinstall --no-cache-dir -r requirements.txt` |
| Docker build fails | All | Clear build cache: `docker system prune -a`, then rebuild. |
| Miniforge3 conflicts | All | Remove existing conda: `rm -rf ~/Miniforge3` (or `%USERPROFILE%\Miniforge3`) |

**Log Files:**

Installation logs are appended to `.installed` in the script directory [ebook2audiobook.sh:55](), [ebook2audiobook.cmd:78](). Each installed component is logged for uninstallation tracking.

**Manual Cleanup:**

If installation fails partway, manually clean:

```bash
# Remove Python environment
rm -rf ./python_env

# Remove conda (Linux/macOS)
rm -rf ~/Miniforge3
sed -i '/Miniforge3/d' ~/.bashrc ~/.zshrc

# Remove conda (Windows)
rmdir /s /q %USERPROFILE%\Miniforge3

# Remove Scoop (Windows)
scoop uninstall scoop

# Remove Docker images
docker rmi ebook2audiobook:TAG
```

**Force Reinstall:**

To force a fresh installation, delete the `.installed` log and rerun:

```bash
rm .installed
./ebook2audiobook.sh  # Or ebook2audiobook.cmd
```

**Sources:** [ebook2audiobook.sh:138-141](), [ebook2audiobook.cmd:101-103]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_engines/common/preset_loader.py
- lib/classes/tts_manager.py
- lib/conf.py
- lib/gradio.py

</details>



This guide provides step-by-step instructions for converting your first ebook to an audiobook using ebook2audiobook. It covers both the web-based GUI (Gradio interface) and command-line (headless) workflows with practical examples for common use cases.

**Prerequisites**: This guide assumes you have already completed installation. For installation instructions, see [Installation](#1.1). For detailed information about all configuration options and system architecture, see [Core Architecture](#2).

---

## Starting the Application

The application can be launched in two modes: **GUI mode** (web interface) or **Headless mode** (command-line).

### Launching the GUI

The web interface runs on port 7860 and provides an interactive dashboard for conversions.

**Platform-Specific Launch Commands:**

| Platform | Command | Alternative |
|----------|---------|-------------|
| **Linux/macOS** | `./ebook2audiobook.sh` | `python app.py` |
| **Windows** | `ebook2audiobook.cmd` | Double-click `ebook2audiobook.cmd` |
| **macOS GUI** | Double-click `Mac Ebook2Audiobook Launcher.command` | - |

After launching, the terminal displays:
```
v26.1.14 native mode
Open the browser at: http://localhost:7860/
```

Open this URL in your browser to access the web interface.

**Public Sharing**: To generate a public shareable link, add the `--share` flag:
```bash
./ebook2audiobook.sh --share    # Linux/macOS
ebook2audiobook.cmd --share     # Windows
```

Sources: [README.md:145-182](), [app.py:82-350]()

---

## GUI Workflow

The Gradio web interface provides a visual workflow organized into sections on the Dashboard tab.

```mermaid
graph TB
    Start["User Opens Browser<br/>localhost:7860"] --> Dashboard["Dashboard Tab<br/>gr_tab_main"]
    
    Dashboard --> Import["1. Import Section<br/>gr_ebook_file"]
    Import --> UploadFile["Upload ebook file<br/>or select directory mode"]
    
    UploadFile --> Language["2. Language Section<br/>gr_language"]
    Language --> SelectLang["Select language<br/>from dropdown"]
    
    SelectLang --> Voice["3. Voice Section<br/>gr_voice_file / gr_voice_list"]
    Voice --> VoiceChoice{"Voice<br/>customization?"}
    
    VoiceChoice -->|"Use built-in"| SelectVoice["Select from<br/>gr_voice_list dropdown"]
    VoiceChoice -->|"Clone voice"| UploadVoice["Upload audio file<br/>to gr_voice_file"]
    VoiceChoice -->|"Default"| Processor["4. Processor Section<br/>gr_device"]
    
    SelectVoice --> Processor
    UploadVoice --> VoiceExtractor["VoiceExtractor<br/>processes upload"]
    VoiceExtractor --> Processor
    
    Processor --> SelectDevice["Select hardware:<br/>CPU, CUDA, ROCm, XPU, MPS"]
    
    SelectDevice --> TTS["5. TTS Engine Section<br/>gr_tts_engine_list"]
    TTS --> SelectEngine["Select engine:<br/>XTTSv2, BARK, VITS, etc."]
    
    SelectEngine --> Models["6. Models Section<br/>gr_fine_tuned_list"]
    Models --> ModelChoice{"Custom<br/>model?"}
    
    ModelChoice -->|"Use preset"| SelectPreset["Select from<br/>gr_fine_tuned_list"]
    ModelChoice -->|"Upload ZIP"| UploadZIP["Upload to<br/>gr_custom_model_file"]
    ModelChoice -->|"Default"| Output["7. Output Section<br/>gr_output_format_list"]
    
    SelectPreset --> Output
    UploadZIP --> Output
    
    Output --> OutputSettings["Configure:<br/>Format (m4b, mp3, etc.)<br/>Channel (mono/stereo)<br/>Split file settings"]
    
    OutputSettings --> Convert["Click Convert Button<br/>gr_convert_btn"]
    
    Convert --> Progress["Monitor Progress<br/>gr_progress shows:<br/>- Current sentence<br/>- Total sentences<br/>- Status messages"]
    
    Progress --> Complete["Conversion Complete"]
    Complete --> Download["Download from<br/>gr_audiobook_list<br/>or play in<br/>gr_audiobook_player"]
    
    style Import fill:#e1f5ff
    style Voice fill:#fff3e0
    style TTS fill:#f3e5f5
    style Convert fill:#e1ffe1
```

**Diagram: GUI Conversion Workflow - Maps user actions to Gradio component IDs**

### Step-by-Step GUI Conversion

#### 1. Import Your Ebook

- **Component**: `gr_ebook_file` (file uploader)
- **Supported formats**: `.epub`, `.pdf`, `.mobi`, `.txt`, `.azw3`, `.fb2`, and 15+ other formats
- **Mode selection**: Use `gr_ebook_mode` dropdown to switch between:
  - `single` - Upload one file
  - `directory` - Select an entire directory for batch processing

**Optional**: Enable `gr_chapters_preview` checkbox to see chapter structure before conversion.

#### 2. Select Language

- **Component**: `gr_language` dropdown
- **Default**: English (`eng`)
- Lists 1158 supported languages with native names
- Uses ISO-639 language codes (2 or 3 letters)

#### 3. Configure Voice (Optional)

Three voice options available in the `gr_voice_file` / `gr_voice_list` section:

| Method | Component | Description |
|--------|-----------|-------------|
| **Default Voice** | None | Uses engine's built-in default voice |
| **Built-in Speakers** | `gr_voice_list` | Select from 52-140 pre-configured voices (engine-dependent) |
| **Voice Cloning** | `gr_voice_file` | Upload your own audio file (.mp3, .wav, etc.) |

When uploading a voice file:
- The `VoiceExtractor` class automatically processes it
- Background music is detected and removed using Demucs if present
- Audio is normalized to 24kHz WAV format
- Preview using the play button (`gr_voice_play`)

#### 4. Select Processor

- **Component**: `gr_device` dropdown
- **Options**: CPU, CUDA (NVIDIA), ROCm (AMD), XPU (Intel), MPS (Apple Silicon), JETSON
- **Default**: CPU (automatically detected if GPU unavailable)
- GPU acceleration dramatically improves speed (near real-time vs. 10x slower on CPU)

#### 5. Choose TTS Engine

- **Component**: `gr_tts_engine_list` dropdown
- **Available engines**:
  - **XTTSv2** - 17 languages, 52 voices, voice cloning, custom models
  - **BARK** - 13 languages, 140 speakers, high realism
  - **VITS** - 34 languages, multi-lingual, fast inference
  - **FAIRSEQ** - 1100+ languages, MMS model
  - **TACOTRON2** - 7 languages, single speaker + voice conversion
  - **YOURTTS** - 3 languages, lightweight

Engine selection automatically filters compatible voices in `gr_voice_list`.

#### 6. Select Model (Optional)

**Fine-Tuned Presets** (`gr_fine_tuned_list`):
- Pre-trained models optimized for specific voices/languages
- Loaded dynamically via `load_engine_presets()` function

**Custom Models** (`gr_custom_model_file`):
- Upload a `.zip` file containing model files
- For XTTSv2: must include `config.json`, `model.pth`, `vocab.json`, `ref.wav`
- Maximum 10 custom models stored in session

#### 7. Configure Output

**Format** (`gr_output_format_list`):
- Supported: `m4b`, `m4a`, `mp3`, `flac`, `wav`, `ogg`, `aac`, `webm`
- Default: `m4b` (audiobook format with chapter markers)

**Channel** (`gr_output_channel_list`):
- `mono` (default) - Smaller file size
- `stereo` - Higher quality

**Split File** (`gr_output_split` checkbox):
- Enable to split long audiobooks into multiple files
- Configure hours per part via `gr_output_split_hours` dropdown (1-12 hours)

#### 8. Start Conversion

Click the **Convert** button (`gr_convert_btn`). The interface:
- Creates a `SessionContext` with unique UUID
- Displays progress in `gr_progress` text box
- Shows current sentence number and total sentences
- Updates `gr_session` with session ID for resumption

**To Cancel**: Click the ❌ button on the ebook upload component (`gr_ebook_file`).

#### 9. Download Your Audiobook

Upon completion:
- Audiobook appears in `gr_audiobook_list` dropdown
- Preview using `gr_audiobook_player` audio player
- Download button appears for each file
- Files saved to `audiobooks/gui/gradio/` directory

Sources: [lib/gradio.py:4-1160](), [README.md:32-40](), [app.py:315-350]()

---

## CLI Workflow (Headless Mode)

The command-line interface enables automated conversions without the web GUI, ideal for scripting and batch processing.

```mermaid
graph LR
    subgraph "Entry Points"
        ShellScript["ebook2audiobook.sh<br/>or .cmd"]
        DirectPython["python app.py"]
    end
    
    subgraph "Argument Parsing"
        ArgParser["argparse.ArgumentParser<br/>in app.py:main()"]
        ValidateArgs["Validate:<br/>--ebook XOR --ebooks_dir<br/>--headless required"]
    end
    
    subgraph "Session Setup"
        CreateSession["SessionContext()<br/>creates unique UUID"]
        ConfigSession["Session state:<br/>- language<br/>- tts_engine<br/>- device<br/>- output_format<br/>- voice<br/>- custom_model"]
    end
    
    subgraph "Conversion"
        SingleFile["convert_ebook(args)<br/>in lib.core"]
        BatchFiles["convert_ebook_batch(args)<br/>in lib.core"]
    end
    
    subgraph "Output"
        ResultDir["audiobooks/cli/"]
        ReturnCode["Exit code:<br/>0 = success<br/>1 = failure"]
    end
    
    ShellScript --> ArgParser
    DirectPython --> ArgParser
    
    ArgParser --> ValidateArgs
    ValidateArgs --> CreateSession
    CreateSession --> ConfigSession
    
    ConfigSession --> SingleFile
    ConfigSession --> BatchFiles
    
    SingleFile --> ResultDir
    BatchFiles --> ResultDir
    
    ResultDir --> ReturnCode
    
    style ArgParser fill:#e1f5ff
    style CreateSession fill:#fff3e0
    style SingleFile fill:#f3e5f5
    style ResultDir fill:#e1ffe1
```

**Diagram: CLI Execution Flow - Shows code entities from argument parsing to output**

### Basic Single File Conversion

**Minimal command** (uses defaults):
```bash
# Linux/macOS
./ebook2audiobook.sh --headless --ebook /path/to/book.epub

# Windows
ebook2audiobook.cmd --headless --ebook C:\path\to\book.epub

# Direct Python (all platforms)
python app.py --headless --ebook /path/to/book.epub
```

This uses:
- Default language: English (`eng`)
- Default engine: XTTSv2 (or language-appropriate default)
- Default voice: Built-in engine default
- Default device: CPU
- Default format: M4B mono

**With language specification**:
```bash
./ebook2audiobook.sh --headless --ebook book.epub --language spa  # Spanish
./ebook2audiobook.sh --headless --ebook book.epub --language fra  # French
./ebook2audiobook.sh --headless --ebook book.epub --language deu  # German
```

Sources: [README.md:183-231](), [app.py:242-314]()

### Voice Cloning in CLI

```bash
./ebook2audiobook.sh --headless \
  --ebook /path/to/book.epub \
  --language eng \
  --voice /path/to/voice_sample.mp3
```

The `--voice` parameter:
- Accepts any audio format (`.mp3`, `.wav`, `.m4a`, etc.)
- Automatically processed by `VoiceExtractor` class
- Path is converted to absolute path by [app.py:274-276]()

### Batch Directory Conversion

```bash
./ebook2audiobook.sh --headless \
  --ebooks_dir /path/to/ebooks_folder \
  --language eng \
  --voice /path/to/voice.mp3
```

**Behavior**:
- Processes all supported ebook formats in directory
- File list built by [app.py:291-294]()
- Calls `convert_ebook_batch(args)` function
- Each file inherits the same voice, language, and engine settings
- Output saved to `audiobooks/cli/` by default

**Mutual exclusivity**: Cannot use both `--ebook` and `--ebooks_dir` simultaneously (validated at [app.py:269-272]()).

### Custom Model in CLI

```bash
./ebook2audiobook.sh --headless \
  --ebook book.epub \
  --language eng \
  --custom_model /path/to/model.zip
```

The ZIP file must contain engine-specific files:
- **XTTSv2**: `config.json`, `model.pth`, `vocab.json`, `ref.wav`
- **BARK**: `config.json`, `pytorch_model.bin`
- See `lib/models.py` for complete file requirements per engine

Path validation occurs at [app.py:277-279]().

### Advanced CLI Parameters

**Device Selection**:
```bash
--device CUDA      # NVIDIA GPU
--device ROCM      # AMD GPU
--device XPU       # Intel GPU
--device MPS       # Apple Silicon
--device CPU       # CPU fallback
```

**TTS Engine Selection**:
```bash
--tts_engine XTTSv2
--tts_engine BARK
--tts_engine VITS
--tts_engine FAIRSEQ
--tts_engine TACOTRON2
--tts_engine YOURTTS
```

**Output Configuration**:
```bash
--output_format mp3
--output_channel stereo
--output_dir /custom/output/path
```

**XTTSv2-Specific Parameters**:
```bash
--temperature 0.75          # Creativity (0.05-5.0)
--repetition_penalty 2.0    # Reduce repetition (1.0-5.0)
--top_k 50                  # Sampling diversity (10-100)
--top_p 0.85                # Cumulative probability (0.1-1.0)
--speed 1.0                 # Speech speed (0.5-3.0)
```

**BARK-Specific Parameters**:
```bash
--text_temp 0.7            # Text creativity (0.0-1.0)
--waveform_temp 0.7        # Audio creativity (0.0-1.0)
```

**View all parameters**:
```bash
./ebook2audiobook.sh --help
```

Sources: [app.py:139-198](), [README.md:232-366]()

---

## Common Use Cases

### Use Case 1: Quick Conversion with Defaults

**Scenario**: Convert a single EPUB using defaults.

```bash
python app.py --headless --ebook mybook.epub
```

**What happens**:
1. Language detected as English (`eng`)
2. XTTSv2 engine selected automatically
3. Default voice used
4. CPU processing
5. Output: `audiobooks/cli/mybook.m4b` (mono)

### Use Case 2: Voice Cloning with GPU Acceleration

**Scenario**: Clone a voice and use NVIDIA GPU for speed.

```bash
./ebook2audiobook.sh --headless \
  --ebook scifi_novel.epub \
  --language eng \
  --voice my_voice_sample.wav \
  --device CUDA \
  --tts_engine XTTSv2
```

**What happens**:
1. `VoiceExtractor` processes `my_voice_sample.wav`
2. XTTSv2 loads on CUDA device
3. Each sentence synthesized using cloned voice
4. Near real-time processing on GPU

### Use Case 3: Batch Processing with Custom Settings

**Scenario**: Convert all books in a folder to MP3 stereo.

```bash
ebook2audiobook.cmd --headless \
  --ebooks_dir C:\MyBooks \
  --language eng \
  --output_format mp3 \
  --output_channel stereo \
  --device CUDA
```

**What happens**:
1. All `.epub`, `.pdf`, `.mobi`, etc. files found in `C:\MyBooks`
2. Each converted sequentially with same settings
3. Output: `C:\ebook2audiobook\audiobooks\cli\book1.mp3`, `book2.mp3`, etc.

### Use Case 4: Multi-Language Book with Fine-Tuned Model

**Scenario**: Spanish audiobook using a fine-tuned model.

**GUI Method**:
1. Upload ebook in `gr_ebook_file`
2. Select "Spanish - Español" in `gr_language`
3. Select fine-tuned model from `gr_fine_tuned_list`
4. Choose VITS engine in `gr_tts_engine_list` (optimal for Spanish)
5. Select `mp3` format
6. Click Convert

**CLI Method**:
```bash
./ebook2audiobook.sh --headless \
  --ebook libro.epub \
  --language spa \
  --tts_engine VITS \
  --fine_tuned "spanish_model_name" \
  --output_format mp3
```

### Use Case 5: Split Long Audiobook

**Scenario**: 20-hour audiobook split into 6-hour parts.

**GUI Method**:
1. Upload ebook
2. Enable `gr_output_split` checkbox
3. Select "6" from `gr_output_split_hours` dropdown
4. Click Convert
5. Results: `book_part1.m4b` (6h), `book_part2.m4b` (6h), `book_part3.m4b` (6h), `book_part4.m4b` (2h)

### Use Case 6: Session Resumption After Interruption

**Scenario**: Conversion crashed at 60% completion.

**GUI Method**:
1. Note the session UUID from `gr_session` textbox (e.g., `ba800d22-ee51-11ef-ac34-d4ae52cfd9ce`)
2. Relaunch application
3. Session automatically detected and restored
4. Progress continues from interruption point

**CLI Method**:
```bash
# Original conversion
./ebook2audiobook.sh --headless --ebook book.epub --session my_session_id

# After interruption, rerun with same session ID
./ebook2audiobook.sh --headless --ebook book.epub --session my_session_id
```

Sources: [README.md:183-231](), [app.py:242-314]()

---

## Understanding Output

### File Locations

| Mode | Output Directory | Configured By |
|------|-----------------|---------------|
| **GUI** | `audiobooks/gui/gradio/` | `audiobooks_gradio_dir` in [lib/conf.py:164]() |
| **CLI** | `audiobooks/cli/` | `audiobooks_cli_dir` in [lib/conf.py:166]() or `--output_dir` parameter |
| **Host (Docker)** | `audiobooks/gui/host/` | `audiobooks_host_dir` in [lib/conf.py:165]() |

### Output Files

Each conversion produces:

1. **Main Audiobook File**
   - Format: Specified in `gr_output_format_list` or `--output_format`
   - Filename: `{ebook_title}.{format}` (e.g., `MyBook.m4b`)
   - Contains: Complete narration with chapter markers

2. **Subtitle File (VTT)**
   - Filename: `{ebook_title}.vtt`
   - Contains: Timestamp-synchronized text for each sentence
   - Generated by `create_sentences2vtt()` method in TTS engines

3. **Metadata**
   - Embedded in audiobook file (if format supports it)
   - Includes: Title, author, cover art, chapter markers
   - M4B format fully supports all metadata

### File Format Comparison

| Format | Chapter Support | Metadata Support | File Size | Compatibility |
|--------|----------------|------------------|-----------|---------------|
| **M4B** | ✅ Full | ✅ Full | Medium | Apple ecosystem, most players |
| **M4A** | ✅ Full | ✅ Full | Medium | Apple ecosystem |
| **MP3** | ⚠️ ID3 tags | ⚠️ Limited | Small | Universal |
| **FLAC** | ❌ No | ⚠️ Limited | Large | Audiophiles, lossless |
| **WAV** | ❌ No | ❌ No | Very Large | Universal, uncompressed |
| **OGG** | ⚠️ Limited | ⚠️ Limited | Small | Open source players |

### Progress Monitoring

**GUI Mode**:
- Real-time updates in `gr_progress` textbox
- Format: `"Converting sentence X of Y: {sentence_text}"`
- Multiprocessing-safe via `Queue` objects

**CLI Mode**:
- Terminal output shows:
  ```
  Processing: book.epub
  Language: eng
  Engine: XTTSv2
  Converting sentence 1 of 450: Once upon a time...
  Converting sentence 2 of 450: In a land far away...
  ...
  Conversion complete: /path/to/audiobooks/cli/book.m4b
  ```

**Exit Codes**:
- `0` - Success
- `1` - Failure (error message printed to stderr)

Sources: [lib/conf.py:163-166](), [lib/gradio.py:620-650]()

---

## Session Management

### Session Context

Each conversion creates a `SessionContext` object that manages:

```mermaid
graph TB
    SessionContext["SessionContext<br/>(lib.core)"]
    
    SessionContext --> Meta["Metadata<br/>- session_id (UUID)<br/>- status: ready/converting<br/>- is_gui_process<br/>- cancellation_requested"]
    
    SessionContext --> Config["Configuration<br/>- language<br/>- tts_engine<br/>- device<br/>- output_format<br/>- output_channel"]
    
    SessionContext --> Paths["File Paths<br/>- process_dir (tmp/session_id)<br/>- custom_model_dir<br/>- voice_dir<br/>- audiobooks_dir"]
    
    SessionContext --> Data["Conversion Data<br/>- ebook file path<br/>- extracted chapters<br/>- sentence list<br/>- voice file<br/>- custom_model file"]
    
    SessionContext --> Params["Engine Parameters<br/>- temperature<br/>- speed<br/>- num_beams<br/>- repetition_penalty<br/>- etc."]
    
    style SessionContext fill:#fff3e0
```

**Diagram: Session State Structure - Shows components of SessionContext**

### Session Persistence

**Automatic Session Management**:
- GUI: Session ID displayed in `gr_session` textbox
- CLI: Session ID printed at start (or specify with `--session` parameter)
- Session directory: `tmp/{session_id}/`
- Contains: Intermediate files, extracted chapters, generated audio segments

**Session Resumption**:
1. After crash/interruption, reuse same session ID
2. Application detects existing session directory
3. Skips already-converted sentences (checks for existing audio files)
4. Continues from interruption point

**Session Cleanup**:
- Temporary files retained for 7 days ([lib/conf.py:11]())
- Shared interface sessions: 3 days ([lib/conf.py:150]())
- Manual cleanup: Delete `tmp/{session_id}/` directory

**Concurrent Sessions**:
- Multiple sessions supported in GUI (up to `interface_concurrency_limit`)
- Default: 1 concurrent conversion ([lib/conf.py:151]())
- Each session isolated via `multiprocessing.Manager().dict()`

Sources: [app.py:238-240](), [lib/conf.py:9-11](), [lib/conf.py:150-151]()

---

## Troubleshooting Quick Tips

| Issue | Solution |
|-------|----------|
| Port 7860 already in use | Another instance running. Close it or use different port via code modification. |
| GPU not detected | Verify installation with `--device CPU` first. See [GPU ISSUES wiki](https://github.com/DrewThomasson/ebook2audiobook/wiki/GPU-ISSUES). |
| Slow conversion on CPU | Expected. CPU is 10x slower than GPU. Consider using lighter engines like VITS or FAIRSEQ. |
| Truncated audio | Language-specific sentence splitting issue. Please report with language code and sample text. |
| Out of memory | Reduce `interface_concurrency_limit` to 1 or use smaller model/engine. |
| Cannot upload voice file | Check file format (must be in `voice_formats` list) and size (max 6GB). |
| Session not resuming | Ensure exact same `--session` parameter. Check `tmp/` directory exists. |

**For detailed troubleshooting and hardware-specific issues**, see [Hardware Detection and Device Support](#5.1).

Sources: [README.md:471-482](), [lib/conf.py:64]()

---

## Next Steps

After completing your first conversion:

- **Explore voice customization**: Learn about [Voice Cloning and Extraction](#4.1) and [Built-in Voice Library](#4.3)
- **Use fine-tuned models**: See [Fine-Tuned Models and Custom Models](#4.2)
- **Understand the architecture**: Read [Core Architecture](#2) for system internals
- **Batch processing**: Review [Command-Line Interface](#3.1) for automation
- **Deploy with Docker**: See [Docker Deployment](#5.3) for containerized environments

Sources: [README.md:1-498]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_engines/bark.py
- lib/classes/tts_engines/common/audio.py
- lib/classes/tts_engines/common/utils.py
- lib/classes/tts_engines/fairseq.py
- lib/classes/tts_engines/tacotron.py
- lib/classes/tts_engines/vits.py
- lib/classes/tts_engines/xtts.py
- lib/classes/tts_engines/yourtts.py
- lib/classes/tts_manager.py
- lib/conf.py
- lib/core.py

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of ebook2audiobook's internal architecture, describing the major subsystems, their relationships, and data flow patterns. It serves as a reference for developers who need to understand how the system converts electronic books into audiobooks through text-to-speech synthesis.

For information about how users launch and interact with the system, see [Application Entry Points and Execution Modes](#2.1). For details about individual TTS engines, see [Text-to-Speech Engines](#2.4). For the complete conversion pipeline from ebook to audio, see [eBook Processing Pipeline](#2.5) and [Audio Generation and Processing](#2.6).

---

## Architectural Overview

The ebook2audiobook system follows a layered architecture with clear separation of concerns. The architecture consists of six major subsystems organized into three primary layers:

```mermaid
graph TB
    subgraph "Entry Layer"
        CLI["ebook2audiobook.sh/cmd<br/>Shell Scripts"]
        GUI["Gradio Interface<br/>lib.gradio.build_interface()"]
        Docker["Docker Containers<br/>Multi-platform"]
    end
    
    subgraph "Application Layer"
        AppPy["app.py<br/>main()<br/>Argument Parser"]
        SessionCtx["SessionContext<br/>lib/core.py:96-216<br/>Multiprocessing DictProxy"]
        SessionTracker["SessionTracker<br/>lib/core.py:79-94<br/>Thread-safe State"]
        Core["lib.core module<br/>convert_ebook()<br/>convert_ebook_batch()<br/>EPUB processing"]
    end
    
    subgraph "TTS Layer"
        TTSMgr["TTSManager<br/>lib/classes/tts_manager.py:6-26<br/>Facade Pattern"]
        TTSReg["TTSRegistry<br/>lib/classes/tts_registry.py<br/>Factory Pattern"]
        TTSUtils["TTSUtils<br/>lib/classes/tts_engines/common/utils.py:18-498<br/>Base Class"]
        Engines["Engine Implementations<br/>XTTSv2 • Bark • Vits<br/>Fairseq • Tacotron2 • YourTTS"]
    end
    
    subgraph "Processing Layer"
        VoiceExt["VoiceExtractor<br/>lib/classes/voice_extractor.py<br/>Audio Preprocessing"]
        AudioProc["Audio Processing<br/>FFmpeg • torchaudio<br/>normalize_audio()<br/>trim_audio()"]
    end
    
    subgraph "Configuration Layer"
        Conf["lib/conf.py<br/>Global Constants<br/>Environment Variables"]
        ConfLang["lib/conf_lang.py<br/>Language Mappings<br/>Punctuation Rules"]
        ConfModels["lib/conf_models.py<br/>TTS_ENGINES<br/>default_engine_settings"]
    end
    
    CLI --> AppPy
    GUI --> AppPy
    Docker --> AppPy
    
    AppPy --> SessionCtx
    AppPy --> SessionTracker
    AppPy --> Core
    AppPy --> Conf
    
    Core --> SessionCtx
    Core --> TTSMgr
    Core --> VoiceExt
    
    TTSMgr --> TTSReg
    TTSMgr --> Engines
    
    Engines --> TTSUtils
    VoiceExt --> AudioProc
    
    TTSReg --> ConfModels
    TTSUtils --> Conf
    
    style AppPy fill:#f0f0f0
    style TTSMgr fill:#f0f0f0
    style SessionCtx fill:#f0f0f0
    style Core fill:#f0f0f0
```

**Sources:** [app.py:1-354](), [lib/core.py:1-6000](), [lib/classes/tts_manager.py:1-26](), [lib/conf.py:1-189](), [lib/conf_models.py:1-300]()

---

## Application Layer Components

### Main Entry Point

The `main()` function in [app.py:82-351]() serves as the unified entry point for all execution modes. It performs the following responsibilities:

| Responsibility | Implementation |
|---------------|----------------|
| Argument parsing | `argparse.ArgumentParser` with 27 options [app.py:84-198]() |
| Environment validation | `check_virtual_env()` [app.py:27-42]() and `check_python_version()` [app.py:44-56]() |
| Mode selection | Branching on `args['headless']` [app.py:242-314]() |
| Hardware detection | `DeviceInstaller` in native mode [app.py:228-236]() |
| Session initialization | `SessionContext()` and `SessionTracker()` [app.py:237-240]() |

**Sources:** [app.py:82-351]()

### Session Management System

The session management system provides multiprocessing-safe state tracking through two classes:

#### SessionContext

[lib/core.py:96-216]() implements a shared memory architecture using Python's `multiprocessing.Manager`:

```mermaid
graph LR
    subgraph "SessionContext Structure"
        Manager["multiprocessing.Manager<br/>lib/core.py:98"]
        Sessions["self.sessions<br/>DictProxy[str, DictProxy]<br/>lib/core.py:99"]
        CancelEvents["self.cancellation_events<br/>dict[str, Event]<br/>lib/core.py:100"]
        ProgressQueues["self.progress_queues<br/>dict[str, Queue]<br/>lib/core.py:101"]
    end
    
    Manager --> Sessions
    Manager --> CancelEvents
    Manager --> ProgressQueues
    
    Sessions --> SessionState["Session State Dict<br/>123 keys<br/>lib/core.py:124-203"]
    
    SessionState --> Metadata["Metadata:<br/>id, status, device<br/>tts_engine, language"]
    SessionState --> Paths["Paths:<br/>process_dir<br/>audiobooks_dir<br/>chapters_dir<br/>sentences_dir"]
    SessionState --> Params["TTS Params:<br/>xtts_temperature<br/>xtts_num_beams<br/>bark_text_temp"]
    SessionState --> Data["Data:<br/>ebook, chapters<br/>voice, custom_model<br/>metadata, cover"]
```

**Sources:** [lib/core.py:96-216]()

Each session state is stored as a nested `DictProxy` structure created by `_recursive_proxy()` [lib/core.py:103-121](), which recursively converts Python dicts and lists into shared memory proxies that can be safely accessed from multiple processes.

#### SessionTracker

[lib/core.py:79-94]() provides thread-safe session lifecycle management:

```python
# Key methods (conceptual, not actual code)
start_session(session_id: str) -> bool    # lib/core.py:83-89
end_session(session_id: str, socket_hash: str) -> None  # lib/core.py:91-94
```

The tracker uses a threading lock to ensure atomic state transitions during concurrent access from GUI and worker processes.

**Sources:** [lib/core.py:79-94]()

For more details on session management patterns, see [Session Management](#2.3).

---

## TTS Engine System Architecture

The TTS system implements a plugin architecture using the Facade and Factory patterns to abstract six different speech synthesis engines.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Client Code"
        CoreConvert["lib.core.convert_ebook()<br/>lib/core.py:3500-4000"]
    end
    
    subgraph "Facade Layer"
        TTSManager["TTSManager<br/>lib/classes/tts_manager.py:6-26"]
    end
    
    subgraph "Registry Layer"
        TTSRegistry["TTSRegistry<br/>lib/classes/tts_registry.py<br/>ENGINES dict"]
    end
    
    subgraph "Base Class Layer"
        TTSUtils["TTSUtils<br/>lib/classes/tts_engines/common/utils.py:18-498"]
    end
    
    subgraph "Engine Implementations"
        XTTSv2["XTTSv2<br/>lib/classes/tts_engines/xtts.py:4-183<br/>17 languages, 52 voices"]
        Bark["Bark<br/>lib/classes/tts_engines/bark.py:4-260<br/>13 languages, 140 speakers"]
        Vits["Vits<br/>lib/classes/tts_engines/vits.py:4-233<br/>34 languages"]
        Fairseq["Fairseq<br/>lib/classes/tts_engines/fairseq.py:4-221<br/>1100+ languages"]
        Tacotron["Tacotron2<br/>lib/classes/tts_engines/tacotron.py:4-249<br/>7 languages"]
        YourTTS["YourTTS<br/>lib/classes/tts_engines/yourtts.py:4-149<br/>3 languages"]
    end
    
    CoreConvert --> TTSManager
    TTSManager --> TTSRegistry
    TTSRegistry --> XTTSv2
    TTSRegistry --> Bark
    TTSRegistry --> Vits
    TTSRegistry --> Fairseq
    TTSRegistry --> Tacotron
    TTSRegistry --> YourTTS
    
    TTSUtils --> XTTSv2
    TTSUtils --> Bark
    TTSUtils --> Vits
    TTSUtils --> Fairseq
    TTSUtils --> Tacotron
    TTSUtils --> YourTTS
```

**Sources:** [lib/classes/tts_manager.py:1-26](), [lib/classes/tts_engines/xtts.py:4-183](), [lib/classes/tts_engines/bark.py:4-260](), [lib/classes/tts_engines/vits.py:4-233](), [lib/classes/tts_engines/fairseq.py:4-221](), [lib/classes/tts_engines/tacotron.py:4-249](), [lib/classes/tts_engines/yourtts.py:4-149]()

### TTSManager Facade

[lib/classes/tts_manager.py:6-26]() provides a simplified interface:

```python
class TTSManager:
    def __init__(self, session: Any) -> None:
        # Retrieves engine class from TTSRegistry.ENGINES dict
        # Instantiates the engine with session
        
    def convert_sentence2audio(self, sentence_number: int, sentence: str) -> bool:
        # Delegates to self.engine.convert()
        
    def create_sentences2vtt(self, all_sentences: list) -> bool:
        # Delegates to self.engine.create_vtt()
```

**Sources:** [lib/classes/tts_manager.py:6-26]()

### TTSUtils Base Class

[lib/classes/tts_engines/common/utils.py:18-498]() provides shared functionality for all engines:

| Method | Purpose | Line Range |
|--------|---------|------------|
| `_cleanup_memory()` | GPU memory management | [utils.py:20-25]() |
| `_apply_gpu_policy()` | Device-specific optimizations (CUDA/ROCm/MPS/XPU) | [utils.py:56-161]() |
| `_load_api()` | Load TTS models via Coqui API | [utils.py:163-180]() |
| `_load_checkpoint()` | Load XTTS checkpoints directly | [utils.py:182-222]() |
| `_convert_sml()` | Parse Speech Markup Language (pause, voice) | [utils.py:411-441]() |
| `_build_vtt_file()` | Generate WebVTT subtitles | [utils.py:448-498]() |
| `_check_xtts_builtin_speakers()` | Convert builtin voices to target language | [utils.py:240-357]() |

**Sources:** [lib/classes/tts_engines/common/utils.py:18-498]()

For comprehensive information about individual engines and their capabilities, see [Text-to-Speech Engines](#2.4).

---

## Configuration System

The configuration system spans three modules that define global constants, language-specific data, and TTS model settings:

### Configuration Module Structure

| Module | Purpose | Key Exports |
|--------|---------|-------------|
| `lib/conf.py` | Global settings, paths, environment variables | `devices`, `default_device`, `models_dir`, `interface_port`, `torch_matrix` |
| `lib/conf_lang.py` | Language mappings, punctuation rules, localization | `language_mapping`, `punctuation_list`, `chapter_word_mapping` |
| `lib/conf_models.py` | TTS engine definitions, model parameters | `TTS_ENGINES`, `default_engine_settings`, `loaded_tts` |

**Sources:** [lib/conf.py:1-189](), [lib/conf_lang.py:1-500](), [lib/conf_models.py:1-300]()

### TTS_ENGINES Registry

[lib/conf_models.py:15-24]() defines the mapping from engine names to internal identifiers:

```python
TTS_ENGINES = {
    'XTTSv2': 'xtts',
    'BARK': 'bark',
    'VITS': 'vits',
    'FAIRSEQ': 'fairseq',
    'TACOTRON2': 'tacotron',
    'YOURTTS': 'yourtts'
}
```

### default_engine_settings

[lib/conf_models.py:80-250]() contains comprehensive configuration for each engine, including:

- HuggingFace repository paths
- Model file names (config.json, model.pth, vocab.json)
- Language support mappings
- Voice/speaker lists
- Default synthesis parameters (temperature, speed, etc.)
- Sample rates

**Sources:** [lib/conf_models.py:15-250]()

For detailed configuration options and their effects, see [Configuration System](#2.2).

---

## Data Flow Through the System

The following diagram illustrates the complete data transformation pipeline from input ebook to final audiobook:

```mermaid
graph TB
    subgraph "Input Stage"
        UserFile["User Upload<br/>EPUB/PDF/TXT/Image<br/>20+ formats"]
        ValidateFormat["Format Validation<br/>lib/core.py:524-676<br/>convert2epub()"]
        CalibratConvert["ebook-convert<br/>Calibre Tool<br/>EPUB v3 output"]
    end
    
    subgraph "Parsing Stage"
        EPUBParse["EPUB Parsing<br/>lib/core.py:728-819<br/>get_chapters()<br/>ebooklib.epub"]
        ExtractDocs["Extract Documents<br/>spine items<br/>ITEM_DOCUMENT"]
        FilterHTML["HTML Processing<br/>lib/core.py:821-1150<br/>filter_chapter()<br/>BeautifulSoup"]
        NLPProc["NLP Processing<br/>Optional Stanza<br/>num2words<br/>normalize_text()"]
    end
    
    subgraph "Sentence Extraction"
        SentenceList["Sentence List<br/>List[str]<br/>SML markup"]
        ChaptersJSON["chapters JSON<br/>Nested structure<br/>save_json_chapters()"]
    end
    
    subgraph "Voice Preparation"
        VoiceUpload["Voice File Upload<br/>MP3/WAV/M4A<br/>voice_formats"]
        VoiceExtract["VoiceExtractor<br/>lib/classes/voice_extractor.py<br/>normalize_audio()<br/>Background detection"]
        DemucsCheck["Demucs Separation<br/>Conditional<br/>htdemucs model"]
        VoiceReady["Processed Voice<br/>24kHz WAV<br/>session['voice']"]
    end
    
    subgraph "Model Loading"
        ModelSelect["Model Selection<br/>session['fine_tuned']<br/>session['custom_model']"]
        ModelCache["Model Cache<br/>TORCH_HOME<br/>HF_HOME"]
        VRAMCheck["VRAM Detection<br/>VRAMDetector<br/>GPU Policy"]
        EngineLoad["Engine Load<br/>_load_api()<br/>_load_checkpoint()"]
    end
    
    subgraph "TTS Synthesis"
        TTSLoop["TTS Loop<br/>lib/core.py:3800-4200<br/>convert_sentence2audio()"]
        EngineInfer["Engine Inference<br/>engine.convert()<br/>torch.autocast"]
        AudioFilter["Audio Filters<br/>trim_audio()<br/>silence insertion"]
        SaveSegment["Save Segment<br/>sentences_dir<br/>FLAC format"]
    end
    
    subgraph "Assembly Stage"
        CombineSegs["Combine Segments<br/>lib/core.py:4300-4500<br/>combine_audio_files()"]
        GenVTT["Generate VTT<br/>_build_vtt_file()<br/>Timestamp sync"]
        AddMetadata["Add Metadata<br/>FFmpeg<br/>Cover art, chapters"]
        FormatConvert["Format Conversion<br/>M4B/MP3/WAV<br/>Channel selection"]
        FinalAudiobook["Final Audiobook<br/>audiobooks_dir<br/>Ready for download"]
    end
    
    UserFile --> ValidateFormat
    ValidateFormat --> CalibratConvert
    CalibratConvert --> EPUBParse
    
    EPUBParse --> ExtractDocs
    ExtractDocs --> FilterHTML
    FilterHTML --> NLPProc
    NLPProc --> SentenceList
    SentenceList --> ChaptersJSON
    
    VoiceUpload --> VoiceExtract
    VoiceExtract --> DemucsCheck
    DemucsCheck --> VoiceReady
    
    ModelSelect --> ModelCache
    ModelCache --> VRAMCheck
    VRAMCheck --> EngineLoad
    
    ChaptersJSON --> TTSLoop
    VoiceReady --> TTSLoop
    EngineLoad --> TTSLoop
    
    TTSLoop --> EngineInfer
    EngineInfer --> AudioFilter
    AudioFilter --> SaveSegment
    
    SaveSegment --> CombineSegs
    SentenceList --> GenVTT
    GenVTT --> CombineSegs
    CombineSegs --> AddMetadata
    AddMetadata --> FormatConvert
    FormatConvert --> FinalAudiobook
```

**Sources:** [lib/core.py:524-676](), [lib/core.py:728-819](), [lib/core.py:821-1150](), [lib/core.py:3800-4500](), [lib/classes/voice_extractor.py:1-300](), [lib/classes/vram_detector.py:1-100]()

---

## Key Component Interactions

The following sequence diagram shows how the major components interact during a typical conversion:

```mermaid
sequenceDiagram
    participant User
    participant app_py as "app.py<br/>main()"
    participant SessionCtx as "SessionContext<br/>lib/core.py:96"
    participant Core as "lib.core module<br/>convert_ebook()"
    participant TTSMgr as "TTSManager<br/>tts_manager.py:6"
    participant Engine as "TTS Engine<br/>e.g. XTTSv2"
    participant Audio as "Audio Processing<br/>normalize_audio()"
    
    User->>app_py: Launch with args
    app_py->>app_py: Parse arguments<br/>Validate environment
    
    alt Native Mode
        app_py->>app_py: DeviceInstaller<br/>detect_device()<br/>install PyTorch
    end
    
    app_py->>SessionCtx: Create session<br/>set_session(uuid)
    SessionCtx-->>app_py: DictProxy state
    
    app_py->>Core: convert_ebook(args)
    
    Core->>Core: convert2epub()<br/>lib/core.py:524
    Core->>Core: get_chapters()<br/>lib/core.py:728
    Core->>Core: filter_chapter()<br/>lib/core.py:821
    
    Core->>SessionCtx: Update session state<br/>chapters, sentences
    
    loop For each sentence
        Core->>TTSMgr: convert_sentence2audio()<br/>sentence_number, text
        TTSMgr->>Engine: engine.convert()
        
        Engine->>Engine: _apply_gpu_policy()<br/>Set device, dtype
        Engine->>Engine: _set_voice()<br/>Load latents
        Engine->>Engine: engine.inference()<br/>torch.autocast
        
        Engine->>Audio: trim_audio()<br/>silence removal
        Audio-->>Engine: Processed tensor
        
        Engine->>Engine: torchaudio.save()<br/>sentences_dir
        Engine-->>TTSMgr: Success
        TTSMgr-->>Core: True
        
        Core->>SessionCtx: Update progress<br/>progress_queue
    end
    
    Core->>TTSMgr: create_sentences2vtt()<br/>all_sentences
    TTSMgr->>Engine: engine.create_vtt()
    Engine->>Engine: _build_vtt_file()<br/>Timestamp calculation
    Engine-->>Core: VTT file path
    
    Core->>Core: combine_audio_files()<br/>FFmpeg concatenation
    Core->>Core: add_metadata()<br/>Cover, chapters
    
    Core-->>app_py: Success, output path
    app_py-->>User: Download audiobook
```

**Sources:** [app.py:237-314](), [lib/core.py:3500-4500](), [lib/classes/tts_manager.py:6-26](), [lib/classes/tts_engines/xtts.py:63-176](), [lib/classes/tts_engines/common/utils.py:411-498]()

---

## Memory Management and Caching

The system implements multiple levels of caching to optimize performance:

### loaded_tts Cache

[lib/conf_models.py:277]() defines a global dictionary that stores loaded TTS models:

```python
loaded_tts: Dict[str, Any] = {}
```

This cache is checked before loading any model [lib/classes/tts_engines/common/utils.py:167-169]() to avoid repeated downloads and initializations. The cache key is typically the model path or a unique identifier like `"xtts-internal"`.

### Model Loading Strategy

The `_load_api()` and `_load_checkpoint()` methods [lib/classes/tts_engines/common/utils.py:163-222]() implement intelligent caching:

1. Check if model exists in `loaded_tts` cache
2. If not cached, load model from HuggingFace or local path
3. Check available VRAM using `VRAMDetector` [utils.py:171-172]()
4. Calculate size of already loaded models [utils.py:173]()
5. Only add to cache if VRAM is sufficient [utils.py:174-175]()

### GPU Memory Management

The `_cleanup_memory()` method [lib/classes/tts_engines/common/utils.py:20-25]() is called strategically to free GPU memory:

```python
def _cleanup_memory(self) -> None:
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
        torch.cuda.synchronize()
```

This is invoked before loading new models [lib/classes/tts_engines/xtts.py:35]() and after processing audio segments [lib/classes/tts_engines/xtts.py:162]().

**Sources:** [lib/conf_models.py:277](), [lib/classes/tts_engines/common/utils.py:20-25](), [lib/classes/tts_engines/common/utils.py:163-222](), [lib/classes/vram_detector.py:1-100]()

---

## Error Handling and Exception Flow

The system uses a custom `DependencyError` exception class [lib/core.py:65-77]() that automatically prints tracebacks when raised. This is used throughout the codebase for dependency-related failures.

### Common Error Patterns

| Error Type | Location | Handling |
|------------|----------|----------|
| Missing dependencies | [lib/core.py:250-268]() `check_programs()` | Print error, return False |
| Invalid file format | [lib/core.py:524-675]() `convert2epub()` | Log error, return False |
| OCR failures | [lib/core.py:405-501]() `ocr2xhtml()` | Download tessdata, retry |
| TTS engine failures | Engine `convert()` methods | Raise ValueError, caught by core |
| VRAM exhaustion | [lib/classes/tts_engines/common/utils.py:171-175]() | Skip caching, continue on CPU |

### Session Cancellation

The system supports graceful cancellation through the `session['cancellation_requested']` flag [lib/core.py:135](), which is checked at key points:

- Before starting EPUB conversion [lib/core.py:527-529]()
- Before extracting chapters [lib/core.py:743-745]()
- During sentence processing loops

**Sources:** [lib/core.py:65-77](), [lib/core.py:250-268](), [lib/core.py:524-675](), [lib/core.py:405-501]()

---

## Multiprocessing Architecture

The system uses Python's `multiprocessing` module to enable concurrent conversion sessions and isolate heavy TTS workloads:

### Process Initialization

[app.py:10-25]() sets the multiprocessing start method based on the platform:

- macOS/Linux: `"fork"` for faster process creation
- Windows: `"spawn"` (required by Windows)

### Shared Memory Communication

The `SessionContext` uses `multiprocessing.Manager()` [lib/core.py:98]() to create shared memory structures:

- `DictProxy` for session state [lib/core.py:99]()
- `Queue` for progress updates [lib/core.py:204]()
- `Event` for cancellation signals [lib/core.py:100]()

This architecture allows the GUI process to monitor conversion progress in real-time while the worker process performs CPU/GPU-intensive TTS synthesis.

**Sources:** [app.py:10-25](), [lib/core.py:96-216]()

---

## Summary

The ebook2audiobook core architecture implements a modular, layered design that separates concerns across six major subsystems. The application layer manages session state and orchestrates conversions, the TTS layer abstracts multiple speech synthesis engines through a plugin architecture, and the processing layer handles audio manipulation. Configuration is centralized in three modules, and the system uses multiprocessing with shared memory for concurrent operation and progress tracking.

Key architectural patterns include:
- **Facade Pattern**: `TTSManager` simplifies TTS engine access
- **Factory Pattern**: `TTSRegistry` instantiates engines dynamically
- **Template Method**: `TTSUtils` defines common engine operations
- **Shared Memory**: `DictProxy` enables safe multiprocess state access
- **Caching**: `loaded_tts` dict reduces model reload overhead

For implementation details of specific subsystems, refer to the child pages [2.1](#2.1) through [2.6](#2.6).

---

# Page: Application Entry Points and Execution Modes

# Application Entry Points and Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- VERSION.txt
- app.py
- components/sitecustomize.py
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.sh
- lib/__init__.py
- lib/classes/device_installer.py
- lib/classes/tts_manager.py
- lib/conf.py
- podman-compose.yml

</details>



## Purpose and Scope

This document describes how the ebook2audiobook application is launched and the various execution modes it supports. It covers the three platform-specific entry point scripts, the main Python entry point (`app.py`), the distinction between Native and Docker execution modes, and the GUI versus Headless user interface modes. For information about deployment options and Docker image building, see [Deployment Options](#5). For details on the web interface implementation, see [Web Interface (Gradio)](#3.2).

---

## Entry Point Architecture

The application supports three types of entry points, all of which converge on `app.py` as the central Python entry point:

| Entry Point Type | Platform | Files | Primary Function |
|------------------|----------|-------|------------------|
| **Shell Script** | Linux/macOS | `ebook2audiobook.sh` | Environment setup, dependency installation, Python environment activation |
| **Batch Script** | Windows | `ebook2audiobook.cmd` | Environment setup, dependency installation via Scoop, Python environment activation |
| **Direct Python** | Cross-platform | `app.py` | Application logic, argument parsing, mode dispatch |
| **Docker Container** | Cross-platform | `Dockerfile`, `docker-compose.yml` | Pre-configured environment with all dependencies |

**Entry Point Selection Diagram**

```mermaid
graph TB
    User["User Launch Intent"]
    
    Platform{Platform?}
    User --> Platform
    
    Linux["Linux/macOS"]
    Windows["Windows"]
    Docker["Docker Host"]
    
    Platform --> Linux
    Platform --> Windows
    Platform --> Docker
    
    ShScript["ebook2audiobook.sh<br/>Lines 1-836"]
    CmdScript["ebook2audiobook.cmd<br/>Lines 1-697"]
    DockerBuild["docker build / compose<br/>Dockerfile Lines 1-120"]
    
    Linux --> ShScript
    Windows --> CmdScript
    Docker --> DockerBuild
    
    EnvSetup["Environment Setup<br/>- Install dependencies<br/>- Create python_env<br/>- Activate conda"]
    
    ShScript --> EnvSetup
    CmdScript --> EnvSetup
    
    AppPy["app.py:main()<br/>Lines 82-351"]
    
    EnvSetup --> AppPy
    DockerBuild --> AppPy
    
    DirectPython["Direct Python Execution<br/>python app.py"]
    
    DirectPython -.->|"Advanced users only"| AppPy
    
    style AppPy fill:#fff3cd
    style EnvSetup fill:#d1ecf1
```

Sources: [app.py:1-355](), [ebook2audiobook.sh:1-836](), [ebook2audiobook.cmd:1-697](), [Dockerfile:1-120]()

---

## Execution Modes: Script Mode

The application operates in one of two **script modes**, controlled by the `--script_mode` parameter or inferred from the execution context:

### NATIVE Mode

**Definition**: The application runs directly on the host operating system with dependencies managed by platform-specific tools.

**Characteristics**:
- Uses Miniforge3 for Python environment isolation
- Detects hardware via `DeviceInstaller` and installs appropriate PyTorch variant
- Manages system dependencies (ffmpeg, calibre, etc.) via package managers
- Creates a `python_env` directory for isolated Python packages
- Script mode value: `"native"`

**Code Reference**: [lib/conf.py:66]()

```python
NATIVE = 'native'
```

### FULL_DOCKER Mode

**Definition**: The application runs inside a Docker container with all dependencies pre-installed.

**Characteristics**:
- No dependency installation at runtime (all pre-baked in image)
- Hardware-specific images (cpu, cu118, cu128, rocm61, xpu, jetson61, etc.)
- Skips `DeviceInstaller` hardware detection and package installation
- Script mode value: `"full_docker"`

**Code Reference**: [lib/conf.py:67]()

```python
FULL_DOCKER = 'full_docker'
```

### Mode Detection and Assignment

```mermaid
graph TB
    Start["Application Launch"]
    
    CheckArg{Has --script_mode<br/>argument?}
    Start --> CheckArg
    
    UseArg["Use argument value<br/>app.py:221"]
    CheckArg -->|Yes| UseArg
    
    DefaultNative["Default to NATIVE<br/>app.py:221"]
    CheckArg -->|No| DefaultNative
    
    DockerEntry["Dockerfile ENTRYPOINT<br/>Dockerfile:119-120"]
    
    DockerEntry --> ForceDocker["Force script_mode='full_docker'"]
    
    ValidateMode{Valid mode?}
    UseArg --> ValidateMode
    DefaultNative --> ValidateMode
    ForceDocker --> ValidateMode
    
    ValidMode["Proceed with mode"]
    InvalidMode["Error: Invalid script_mode"]
    
    ValidateMode -->|Valid| ValidMode
    ValidateMode -->|Invalid| InvalidMode
    
    NativePath["NATIVE Path<br/>- Hardware detection<br/>- Install PyTorch<br/>app.py:228-236"]
    
    DockerPath["FULL_DOCKER Path<br/>- Skip hardware setup<br/>- Use pre-installed packages<br/>app.py:237"]
    
    ValidMode -->|NATIVE| NativePath
    ValidMode -->|full_docker| DockerPath
    
    CoreInit["Initialize Core<br/>lib.core:238-240"]
    
    NativePath --> CoreInit
    DockerPath --> CoreInit
```

Sources: [app.py:221-240](), [lib/conf.py:66-67](), [Dockerfile:119-120]()

---

## User Interface Modes: GUI vs Headless

Independent of the script mode, the application supports two **user interface modes**:

### GUI Mode (Gradio)

**Activation**: Default behavior when no `--headless` argument is provided.

**Characteristics**:
- Launches a Gradio web interface on `0.0.0.0:7860` (configurable via [lib/conf.py:148-149]())
- Supports file uploads, parameter configuration, and audiobook playback
- Allows session restoration and concurrent conversions (if enabled)
- Optionally creates desktop shortcuts via `mac_app()` or `linux_app()` functions
- Can enable public sharing with `--share` argument

**Code References**:
- Interface launch: [app.py:316-350]()
- Interface builder: [lib/gradio.py]() (imported at line 322)
- Port configuration: [lib/conf.py:149]()

### Headless Mode (CLI)

**Activation**: Specified with `--headless` argument.

**Characteristics**:
- Non-interactive command-line operation
- Requires `--ebook` (single file) or `--ebooks_dir` (batch processing)
- All parameters must be specified as command-line arguments
- No web server launched
- Exits after conversion completes or fails

**Argument Requirements**:
```
Required (one of):
  --ebook <path>        Single ebook file
  --ebooks_dir <path>   Directory of ebooks

Required:
  --language <code>     Language code (default from conf_lang.py)

Optional:
  --voice <path>        Voice cloning audio file
  --device <device>     cpu, cuda, mps, rocm, xpu, jetson
  --tts_engine <name>   XTTSv2, BARK, VITS, FAIRSEQ, TACOTRON2, YOURTTS
  --custom_model <zip>  Custom model ZIP file
  --output_format <fmt> m4b, mp3, wav, etc.
  --output_channel <ch> mono or stereo
  --output_dir <path>   Output directory
  ... (engine-specific parameters)
```

**Code Reference**: [app.py:242-314]()

### Mode Selection Flow

```mermaid
graph TB
    ArgParse["Argument Parsing<br/>app.py:206"]
    
    CheckHeadless{Has --headless<br/>flag?}
    ArgParse --> CheckHeadless
    
    HeadlessMode["Headless Mode<br/>app.py:242-314"]
    GUIMode["GUI Mode<br/>app.py:316-350"]
    
    CheckHeadless -->|Yes| HeadlessMode
    CheckHeadless -->|No| GUIMode
    
    ValidateArgs{Valid arguments<br/>for mode?}
    
    HeadlessMode --> ValidateArgs
    GUIMode --> ValidateArgs
    
    HeadlessCheck["Headless Validation<br/>- ebook OR ebooks_dir required<br/>- Cannot have both<br/>- All params from CLI<br/>app.py:269-314"]
    
    GUICheck["GUI Validation<br/>- Only --share allowed<br/>- No other arguments<br/>app.py:318-350"]
    
    ValidateArgs -->|Headless| HeadlessCheck
    ValidateArgs -->|GUI| GUICheck
    
    ErrorExit["Error: Invalid args<br/>sys.exit(1)"]
    
    HeadlessCheck -->|Invalid| ErrorExit
    GUICheck -->|Invalid| ErrorExit
    
    HeadlessExec["Execute Conversion<br/>- convert_ebook()<br/>- convert_ebook_batch()<br/>app.py:295-310"]
    
    GUIExec["Launch Gradio<br/>build_interface()<br/>app.launch()<br/>app.py:322-334"]
    
    HeadlessCheck -->|Valid| HeadlessExec
    GUICheck -->|Valid| GUIExec
    
    ExitCode["Return exit code"]
    KeepRunning["Keep server running"]
    
    HeadlessExec --> ExitCode
    GUIExec --> KeepRunning
```

Sources: [app.py:206-350](), [lib/conf.py:148-151]()

---

## Application Entry Flow

The complete flow from user invocation to application execution varies by entry point but converges on `app.py:main()`:

**Complete Entry Flow Diagram**

```mermaid
sequenceDiagram
    participant User
    participant ShellScript as "Shell Script<br/>(.sh/.cmd)"
    participant EnvMgr as "Environment Manager<br/>(Scoop/Homebrew/Conda)"
    participant AppPy as "app.py:main()"
    participant DeviceInst as "DeviceInstaller"
    participant Core as "lib.core"
    participant Gradio as "Gradio Interface"
    
    User->>ShellScript: Execute ebook2audiobook.sh
    
    Note over ShellScript: Parse arguments<br/>lines 70-90
    
    ShellScript->>ShellScript: Check virtual env<br/>lines 801-821
    
    alt Virtual env detected
        ShellScript->>User: Error: Deactivate venv
    end
    
    ShellScript->>EnvMgr: check_required_programs()<br/>lines 364-388
    
    alt Programs missing
        ShellScript->>EnvMgr: install_programs()<br/>lines 390-546
        EnvMgr->>EnvMgr: Install via brew/apt/pacman
        EnvMgr->>EnvMgr: Install Miniforge3 if needed<br/>lines 548-635
    end
    
    ShellScript->>EnvMgr: conda activate python_env<br/>line 825
    
    alt NATIVE mode
        ShellScript->>ShellScript: check_desktop_app()<br/>lines 323-333
        alt Has display and not headless
            ShellScript->>ShellScript: mac_app() or linux_app()<br/>lines 219-321
            Note over ShellScript: Create desktop shortcuts
        end
    end
    
    ShellScript->>AppPy: python app.py --script_mode native [args]<br/>line 828
    
    AppPy->>AppPy: init_multiprocessing()<br/>lines 10-25
    AppPy->>AppPy: Parse arguments<br/>lines 84-206
    
    AppPy->>AppPy: check_virtual_env(script_mode)<br/>lines 27-42
    AppPy->>AppPy: check_python_version()<br/>lines 44-56
    
    alt GUI mode
        AppPy->>AppPy: is_port_in_use(7860)?<br/>lines 58-60, 216-219
        alt Port in use
            AppPy->>User: Error: Port already in use
        end
    end
    
    alt NATIVE mode
        AppPy->>DeviceInst: DeviceInstaller()<br/>lines 229-230
        DeviceInst->>DeviceInst: check_device_info()<br/>line 232
        DeviceInst->>DeviceInst: install_device_packages()<br/>line 233
        DeviceInst-->>AppPy: Installation result
        
        alt Install failed
            AppPy->>User: Error: Could not install device packages
        end
    end
    
    AppPy->>Core: Initialize SessionContext<br/>lines 238-240
    
    alt Headless mode
        AppPy->>AppPy: Validate ebook/ebooks_dir<br/>lines 269-314
        
        alt Batch processing
            AppPy->>Core: convert_ebook_batch(args)<br/>line 295
        else Single file
            AppPy->>Core: convert_ebook(args)<br/>line 306
        end
        
        Core-->>AppPy: Result (passed/failed)
        AppPy->>User: Exit with status code
    else GUI mode
        AppPy->>Gradio: build_interface(args)<br/>line 322
        Gradio->>Gradio: app.queue().launch()<br/>lines 325-334
        Note over Gradio: Server running on 0.0.0.0:7860
        Gradio-->>User: Open browser to GUI
    end
```

Sources: [ebook2audiobook.sh:1-836](), [app.py:1-355](), [lib/classes/device_installer.py:1-782]()

---

## app.py: Main Entry Point

The `app.py` file serves as the unified Python entry point for all launch methods. Its `main()` function orchestrates argument parsing, environment validation, and mode-specific initialization.

### Key Functions in app.py

#### init_multiprocessing()

**Purpose**: Configure the multiprocessing start method based on platform.

**Code**: [app.py:10-25]()

**Logic**:
- macOS/Linux: Use `"fork"` for faster process creation
- Windows: Use `"spawn"` (required by Windows)
- Handles `RuntimeError` if method already set

```python
# Simplified logic
if sys.platform.startswith("darwin") or sys.platform.startswith("linux"):
    multiprocessing.set_start_method("fork")
else:
    multiprocessing.set_start_method("spawn")
```

#### check_virtual_env()

**Purpose**: Validate that the application is running in the correct `python_env` virtual environment.

**Code**: [app.py:27-42]()

**Validation Checks**:
1. Environment name must be `'python_env'`, OR
2. Script mode is `FULL_DOCKER`, OR
3. Python version is within supported range (3.10-3.12)

**Returns**: `True` if valid, `False` with error message otherwise

#### check_python_version()

**Purpose**: Ensure the Python version is within the supported range.

**Code**: [app.py:44-56]()

**Supported Range**: Defined in [lib/conf.py:6-7]()
```python
min_python_version = (3,10)
max_python_version = (3,12)
```

#### is_port_in_use()

**Purpose**: Check if the Gradio server port (7860) is already in use.

**Code**: [app.py:58-60]()

**Reason**: Prevents launching multiple GUI instances on the same port

#### main()

**Purpose**: Primary entry point that orchestrates the entire application lifecycle.

**Code**: [app.py:82-351]()

**Structure**:
```mermaid
graph TB
    Main["main()"]
    
    Parser["ArgumentParser Setup<br/>lines 84-206"]
    Main --> Parser
    
    Validation["Environment Validation<br/>lines 208-219"]
    Parser --> Validation
    
    ModeAssign["Script Mode Assignment<br/>line 221"]
    Validation --> ModeAssign
    
    ScriptModeBranch{script_mode?}
    ModeAssign --> ScriptModeBranch
    
    NativeInit["NATIVE Initialization<br/>DeviceInstaller<br/>lines 228-236"]
    
    DockerSkip["FULL_DOCKER Skip<br/>Use pre-installed<br/>line 237"]
    
    ScriptModeBranch -->|NATIVE| NativeInit
    ScriptModeBranch -->|full_docker| DockerSkip
    
    CoreInit["Core Initialization<br/>SessionContext<br/>lines 238-240"]
    
    NativeInit --> CoreInit
    DockerSkip --> CoreInit
    
    UIModeBranch{--headless?}
    CoreInit --> UIModeBranch
    
    HeadlessExec["Headless Execution<br/>lines 242-314"]
    GUIExec["GUI Execution<br/>lines 316-350"]
    
    UIModeBranch -->|Yes| HeadlessExec
    UIModeBranch -->|No| GUIExec
```

Sources: [app.py:82-351](), [lib/conf.py:6-7]()

---

## Argument Parsing System

The application uses Python's `argparse` module to define and parse command-line arguments with extensive validation.

### Argument Groups

Arguments are organized into logical groups for documentation purposes:

| Group Name | Purpose | Arguments |
|------------|---------|-----------|
| **All Modes** | Universal options | `--session` |
| **GUI Only** | Gradio-specific | `--share` |
| **Headless Required** | Core CLI parameters | `--headless`, `--ebook`, `--ebooks_dir`, `--language` |
| **Headless Optional** | Additional CLI parameters | `--voice`, `--device`, `--tts_engine`, `--custom_model`, `--fine_tuned`, `--output_format`, `--output_channel`, `--output_dir`, `--version` |
| **Engine-Specific** | TTS engine parameters | `--temperature`, `--num_beams`, `--speed`, `--text_temp`, `--waveform_temp`, etc. |
| **Hidden** | Internal use | `--script_mode`, `--workflow` |

**Code**: [app.py:139-198]()

### Argument Parsing Flow

```mermaid
graph TB
    Start["sys.argv"]
    
    Prevalidate["Prevalidate Arguments<br/>lines 200-204"]
    Start --> Prevalidate
    
    CheckUnknown{Unknown option?}
    Prevalidate --> CheckUnknown
    
    ErrorUnknown["Error: Unrecognized option<br/>sys.exit(1)"]
    CheckUnknown -->|Yes| ErrorUnknown
    
    Parse["parser.parse_args()<br/>line 206"]
    CheckUnknown -->|No| Parse
    
    ArgsDict["args = vars(parsed)<br/>Dictionary of arguments"]
    Parse --> ArgsDict
    
    EnvValidation["Environment Validation<br/>check_virtual_env()<br/>check_python_version()<br/>lines 208-213"]
    ArgsDict --> EnvValidation
    
    PortCheck["Port Availability Check<br/>GUI mode only<br/>lines 216-219"]
    EnvValidation --> PortCheck
    
    ModeSetup["Mode-Specific Setup"]
    PortCheck --> ModeSetup
    
    HeadlessTransform["Headless Argument Transformation<br/>lines 242-267"]
    GUIConstraints["GUI Argument Constraints<br/>lines 318-350"]
    
    ModeSetup -->|Headless| HeadlessTransform
    ModeSetup -->|GUI| GUIConstraints
    
    Execute["Execute Application"]
    
    HeadlessTransform --> Execute
    GUIConstraints --> Execute
```

Sources: [app.py:84-267]()

### Headless Mode Argument Transformation

In headless mode, several transformations occur before execution:

**Transformation Table**:

| CLI Argument | Internal Key | Transformation |
|--------------|-------------|----------------|
| `--temperature` | `xtts_temperature` | Prefixed with engine name |
| `--num_beams` | `xtts_num_beams` | Prefixed with engine name |
| `--text_temp` | `bark_text_temp` | Prefixed with engine name |
| `--device` | `device` | Mapped to `devices[UPPER]['proc']` |
| `--tts_engine` | `tts_engine` | Resolved to engine ID from `TTS_ENGINES` |
| `--voice` | `voice` | Converted to absolute path |
| `--custom_model` | `custom_model` | Converted to absolute path |
| `--ebooks_dir` | `ebooks_dir` | Converted to absolute path + file list |

**Code**: [app.py:246-294]()

**Example Transformation**:
```python
# Input CLI args
--temperature 0.8 --tts_engine XTTSv2

# After transformation
args['xtts_temperature'] = 0.8
args['tts_engine'] = 'coqui_xtts'  # from TTS_ENGINES mapping
```

Sources: [app.py:246-294](), [lib/conf_models.py:TTS_ENGINES]()

---

## Environment Validation

Before executing the main application logic, several validation checks ensure the environment is correctly configured:

### Validation Sequence

```mermaid
graph TB
    Start["Environment Validation Start"]
    
    VirtualEnvCheck["check_virtual_env(script_mode)<br/>app.py:27-42"]
    Start --> VirtualEnvCheck
    
    VenvValid{Valid?}
    VirtualEnvCheck --> VenvValid
    
    ErrorVenv["Error: Wrong virtual environment<br/>Exit with instructions"]
    VenvValid -->|No| ErrorVenv
    
    PythonVersionCheck["check_python_version()<br/>app.py:44-56"]
    VenvValid -->|Yes| PythonVersionCheck
    
    VersionValid{Version in<br/>3.10-3.12?}
    PythonVersionCheck --> VersionValid
    
    ErrorVersion["Error: Incompatible Python version<br/>Exit with reinstall instructions"]
    VersionValid -->|No| ErrorVersion
    
    ModeCheck{Execution Mode?}
    VersionValid -->|Yes| ModeCheck
    
    GUIChecks["GUI-Specific Checks"]
    HeadlessChecks["Headless-Specific Checks"]
    
    ModeCheck -->|GUI| GUIChecks
    ModeCheck -->|Headless| HeadlessChecks
    
    PortCheck["is_port_in_use(7860)<br/>app.py:58-60, 216-219"]
    GUIChecks --> PortCheck
    
    PortAvail{Port available?}
    PortCheck --> PortAvail
    
    ErrorPort["Error: Port 7860 in use<br/>GUI may already be running"]
    PortAvail -->|No| ErrorPort
    
    ArgConstraints["Argument Constraints Check<br/>app.py:318-350"]
    PortAvail -->|Yes| ArgConstraints
    
    ArgValid{Only --share<br/>allowed?}
    ArgConstraints --> ArgValid
    
    ErrorGUIArgs["Error: Invalid arguments for GUI mode"]
    ArgValid -->|No| ErrorGUIArgs
    
    EbookCheck["Ebook/Directory Validation<br/>app.py:269-314"]
    HeadlessChecks --> EbookCheck
    
    EbookValid{ebook XOR<br/>ebooks_dir?}
    EbookCheck --> EbookValid
    
    ErrorEbook["Error: Must specify exactly one:<br/>--ebook OR --ebooks_dir"]
    EbookValid -->|No| ErrorEbook
    
    PathCheck["Path Existence Check<br/>app.py:274-310"]
    EbookValid -->|Yes| PathCheck
    
    PathValid{Paths exist?}
    PathCheck --> PathValid
    
    ErrorPath["Error: File or directory not found"]
    PathValid -->|No| ErrorPath
    
    ProceedGUI["Proceed to GUI Launch"]
    ProceedHeadless["Proceed to Conversion"]
    
    ArgValid -->|Yes| ProceedGUI
    PathValid -->|Yes| ProceedHeadless
```

Sources: [app.py:27-60, 208-314](), [lib/conf.py:6-7]()

### Virtual Environment Validation Details

The virtual environment check ensures isolation from conflicting system packages:

**Valid Scenarios**:
1. Running inside `python_env` directory (created by shell scripts)
2. Running in Docker with `script_mode='full_docker'`
3. Python version 3.10-3.12 (fallback for advanced users)

**Invalid Scenario**:
- Running in a different conda environment or virtualenv

**Error Output** (when invalid):
```
***********
Wrong launch! ebook2audiobook must run in its own virtual environment!
NOTE: If you are running a Docker so you are probably using an old version of ebook2audiobook.
To solve this issue go to download the new version at https://github.com/DrewThomasson/ebook2audiobook
If the directory python_env does not exist in the ebook2audiobook root directory,
run your command with "./ebook2audiobook.sh" for Linux and Mac or "ebook2audiobook.cmd" for Windows
to install it all automatically.
<install_info>
***********
```

**Code**: [app.py:27-42]()

Sources: [app.py:27-42](), [lib/conf_lang.py:install_info]()

---

## Mode-Specific Initialization

After validation, initialization diverges based on the execution mode:

### NATIVE Mode Initialization

**Sequence**:
```mermaid
graph TB
    NativeStart["NATIVE Mode Detected<br/>app.py:228"]
    
    DeviceInstCreate["Create DeviceInstaller<br/>line 230"]
    NativeStart --> DeviceInstCreate
    
    InstallPyPkgs["install_python_packages()<br/>line 231"]
    DeviceInstCreate --> InstallPyPkgs
    
    PkgResult{Success?}
    InstallPyPkgs --> PkgResult
    
    ErrorPkgs["Error: Package installation failed<br/>sys.exit(1)"]
    PkgResult -->|No| ErrorPkgs
    
    CheckDevice["check_device_info(script_mode)<br/>line 232"]
    PkgResult -->|Yes| CheckDevice
    
    DeviceInfoStr["device_info_str<br/>JSON string with:<br/>- name<br/>- os<br/>- arch<br/>- pyvenv<br/>- tag"]
    CheckDevice --> DeviceInfoStr
    
    InstallDevice["install_device_packages(device_info_str)<br/>line 233"]
    DeviceInfoStr --> InstallDevice
    
    InstallResult{Exit code?}
    InstallDevice --> InstallResult
    
    ErrorDevice["Error: Device package installation failed<br/>sys.exit(1)"]
    InstallResult -->|1| ErrorDevice
    
    ProceedCore["Proceed to Core Initialization<br/>lines 238-240"]
    InstallResult -->|0| ProceedCore
```

**Hardware Detection**: The `DeviceInstaller.check_device_info()` method detects:
- CUDA version (if NVIDIA GPU present)
- ROCm version (if AMD GPU present)
- XPU support (if Intel GPU present)
- Jetson version (if NVIDIA Jetson device)
- MPS support (if Apple Silicon)
- Fallback to CPU

**Package Installation**: Based on detected hardware, installs:
- PyTorch with appropriate backend (CUDA, ROCm, XPU, MPS, CPU)
- Hardware-specific dependencies
- Version-matched packages for the detected runtime

Sources: [app.py:228-236](), [lib/classes/device_installer.py:22-34]()

### FULL_DOCKER Mode Initialization

**Sequence**:
```mermaid
graph TB
    DockerStart["FULL_DOCKER Mode Detected<br/>app.py:221, 237"]
    
    SkipHardware["Skip DeviceInstaller<br/>Hardware pre-configured in image"]
    DockerStart --> SkipHardware
    
    SkipPackages["Skip install_device_packages()<br/>PyTorch pre-installed in image"]
    SkipHardware --> SkipPackages
    
    ProceedCore["Proceed to Core Initialization<br/>lines 238-240"]
    SkipPackages --> ProceedCore
    
    Note["NOTE: Hardware selection done at<br/>docker build time via DEVICE_TAG"]
```

**Rationale**: Docker images are built with hardware-specific PyTorch versions pre-installed, eliminating the need for runtime detection and installation.

**Build-Time Configuration**: Hardware selection occurs via:
- `DEVICE_TAG` environment variable
- Build argument in Dockerfile: `ARG DEVICE_TAG=cu128`
- Results in image tags like `ebook2audiobook:cu128`, `ebook2audiobook:rocm61`, etc.

Sources: [app.py:221, 237](), [Dockerfile:7-8](), [docker-compose.yml:3, 9]()

### Core Initialization (All Modes)

After mode-specific setup, both paths converge on core initialization:

```python
# Code from app.py:238-240
import lib.core as c
c.context = c.SessionContext() if c.context is None else c.context
c.context_tracker = c.SessionTracker() if c.context_tracker is None else c.context_tracker
c.active_sessions = set() if c.active_sessions is None else c.active_sessions
```

**Purpose**: Initialize global session management infrastructure:
- `SessionContext`: Multiprocessing-safe state storage
- `SessionTracker`: Tracks active conversion sessions
- `active_sessions`: Set of current session IDs

For details on session management, see [Session Management](#2.3).

Sources: [app.py:238-240]()

---

## Execution Mode Summary

**Comparison Table**:

| Aspect | NATIVE Mode | FULL_DOCKER Mode |
|--------|-------------|------------------|
| **Entry Point** | Shell script → app.py | Docker ENTRYPOINT → app.py |
| **Dependency Mgmt** | Runtime via package managers | Pre-built in image |
| **Python Env** | `python_env` via Miniforge3 | System Python in container |
| **Hardware Detection** | Runtime via `DeviceInstaller` | Build-time via `DEVICE_TAG` |
| **PyTorch Installation** | Runtime based on detection | Build-time in Dockerfile |
| **Validation** | Virtual env + Python version | Python version only |
| **Shortcut Creation** | Yes (desktop app) | No |

**User Interface Mode Comparison**:

| Aspect | GUI Mode | Headless Mode |
|--------|----------|---------------|
| **Trigger** | Default (no `--headless`) | `--headless` flag |
| **Interface** | Gradio web UI on port 7860 | Command-line only |
| **Input Method** | File upload + form | CLI arguments |
| **Output Method** | Download + playback | Written to `--output_dir` |
| **Interaction** | Interactive | Non-interactive |
| **Multi-File** | Via upload or directory tab | `--ebooks_dir` batch mode |
| **Progress Display** | Real-time web UI | Console output |
| **Port Check** | Required | Skipped |

Sources: [app.py:82-351](), [lib/conf.py:66-67, 148-149](), [ebook2audiobook.sh:1-836](), [ebook2audiobook.cmd:1-697](), [Dockerfile:1-120]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_engines/common/headers.py
- lib/classes/tts_manager.py
- lib/conf.py
- lib/conf_lang.py
- lib/conf_models.py

</details>



## Purpose and Scope

This document describes the three-tier configuration system that manages all settings, defaults, and environment setup for ebook2audiobook. The configuration system provides centralized management of system paths, environment variables, hardware settings, TTS engine parameters, language-specific rules, and interface options. 

For information about how configuration values are used during application execution, see [Application Entry Points and Execution Modes](#2.1). For details on how TTS engine settings are applied during synthesis, see [Text-to-Speech Engines](#2.4). For hardware-specific configuration and device detection, see [Hardware Detection and Device Support](#5.1).

---

## Three-Tier Configuration Architecture

The configuration system is organized into three specialized modules, each responsible for a distinct domain:

```mermaid
graph TB
    subgraph "Configuration Tier 1: Core System"
        ConfPy["lib/conf.py<br/>System Configuration"]
        
        ConfPyContent["• Global paths<br/>• Environment variables<br/>• Python version constraints<br/>• Hardware device mappings<br/>• Interface settings<br/>• File format support"]
    end
    
    subgraph "Configuration Tier 2: TTS Models"
        ConfModels["lib/conf_models.py<br/>Model Configuration"]
        
        ConfModelsContent["• TTS engine registry<br/>• Engine-specific parameters<br/>• Voice conversion models<br/>• Built-in speaker lists<br/>• SML patterns<br/>• Model file requirements"]
    end
    
    subgraph "Configuration Tier 3: Language Rules"
        ConfLang["lib/conf_lang.py<br/>Language Configuration"]
        
        ConfLangContent["• Language code mappings<br/>• Punctuation rules<br/>• Special character handling<br/>• Abbreviation expansion<br/>• Number-to-text rules<br/>• Chapter word patterns"]
    end
    
    subgraph "Runtime Application"
        AppPy["app.py<br/>Entry Point"]
        Core["lib/core<br/>Conversion Logic"]
        TTSManager["TTSManager<br/>Engine Facade"]
        Gradio["Gradio Interface<br/>Web UI"]
    end
    
    ConfPy --> ConfPyContent
    ConfModels --> ConfModelsContent
    ConfLang --> ConfLangContent
    
    ConfPy --> AppPy
    ConfModels --> AppPy
    ConfLang --> AppPy
    
    ConfPy --> Core
    ConfModels --> TTSManager
    ConfLang --> Core
    
    ConfPy --> Gradio
    ConfModels --> Gradio
```

**Sources:** [lib/__init__.py:1-57](), [app.py:3-5](), [lib/conf.py:1-189](), [lib/conf_models.py:1-180]()

---

## Core System Configuration (lib/conf.py)

The [lib/conf.py]() module serves as the foundation of the configuration system, defining system-wide settings, directory paths, environment variables, and hardware mappings.

### Directory Structure and Paths

```python
# Key directory paths defined in lib/conf.py
tmp_dir = os.path.abspath('tmp')                    # Temporary files
models_dir = os.path.abspath('models')              # ML models cache
ebooks_dir = os.path.abspath('ebooks')              # Input ebooks
voices_dir = os.path.abspath('voices')              # Voice samples
tts_dir = os.path.join(models_dir, 'tts')          # TTS model cache
components_dir = os.path.abspath('components')      # System components
python_env_dir = os.path.abspath('python_env')      # Virtual environment

# Output directories (by interface type)
audiobooks_gradio_dir = 'audiobooks/gui/gradio'    # Web UI output
audiobooks_host_dir = 'audiobooks/gui/host'        # Host-exposed output
audiobooks_cli_dir = 'audiobooks/cli'              # CLI output
```

These paths are used throughout the application to locate resources and store outputs. The system automatically creates missing directories during initialization.

**Sources:** [lib/conf.py:9-18](), [lib/conf.py:141-142](), [lib/conf.py:163-167]()

### Python Version Requirements

```python
min_python_version = (3, 10)
max_python_version = (3, 12)
```

The system enforces Python version constraints to ensure compatibility with all dependencies, particularly PyTorch and deep learning frameworks. Version validation occurs in [app.py:44-56]() via `check_python_version()`.

**Sources:** [lib/conf.py:6-7](), [app.py:44-56]()

### Execution Mode Constants

```python
NATIVE = 'native'           # Direct installation on host OS
FULL_DOCKER = 'full_docker' # Docker containerized execution
```

These constants distinguish between native and containerized execution, affecting virtual environment validation and dependency installation logic in [app.py:27-42]().

**Sources:** [lib/conf.py:66-67](), [app.py:27-42]()

---

## Environment Variables Setup

The configuration system establishes over 30 environment variables to control behavior of external libraries, frameworks, and the Python runtime. This setup occurs during module import, before any other code executes.

```mermaid
graph LR
    subgraph "Import Phase"
        Import["import lib.conf"]
    end
    
    subgraph "Environment Configuration Groups"
        Python["Python Runtime<br/>PYTHONUTF8=1<br/>PYTHONIOENCODING=utf-8"]
        
        Calibre["Calibre eBook Tools<br/>CALIBRE_NO_NATIVE_FILEDIALOGS<br/>CALIBRE_TEMP_DIR<br/>CALIBRE_CACHE_DIRECTORY"]
        
        HuggingFace["HuggingFace/TTS Cache<br/>HUGGINGFACE_HUB_CACHE<br/>HF_HOME<br/>BARK_CACHE_DIR<br/>TTS_CACHE<br/>TORCH_HOME"]
        
        CUDA["CUDA Configuration<br/>PYTORCH_NO_CUDA_MEMORY_CACHING<br/>PYTORCH_CUDA_ALLOC_CONF<br/>CUDA_DEVICE_ORDER<br/>CUDA_LAUNCH_BLOCKING"]
        
        Misc["Other Libraries<br/>TESSDATA_PREFIX<br/>STANZA_RESOURCES_DIR<br/>ARGOS_TRANSLATE_PACKAGE_PATH<br/>COQUI_TOS_AGREED"]
    end
    
    Import --> Python
    Import --> Calibre
    Import --> HuggingFace
    Import --> CUDA
    Import --> Misc
```

### Key Environment Variable Categories

| Category | Variables | Purpose |
|----------|-----------|---------|
| **Python Encoding** | `PYTHONUTF8`, `PYTHONIOENCODING` | Force UTF-8 encoding globally |
| **File System** | `TMPDIR`, `CALIBRE_TEMP_DIR` | Redirect temporary files to `tmp_dir` |
| **ML Model Cache** | `TORCH_HOME`, `HF_HOME`, `TTS_CACHE`, `BARK_CACHE_DIR` | Centralize model downloads to `models_dir/tts` |
| **CUDA Memory** | `PYTORCH_NO_CUDA_MEMORY_CACHING`, `PYTORCH_CUDA_ALLOC_CONF` | Configure GPU memory allocation strategy |
| **Library Behavior** | `COQUI_TOS_AGREED`, `CALIBRE_NO_NATIVE_FILEDIALOGS` | Skip interactive prompts |
| **Debug Control** | `GRADIO_DEBUG`, `DO_NOT_TRACK` | Disable telemetry and verbose logging |

### CUDA Memory Configuration

The system applies specific CUDA environment variables to optimize GPU memory usage:

```python
# CUDA-specific settings from lib/conf.py:49-54
os.environ['PYTORCH_NO_CUDA_MEMORY_CACHING'] = '1'
os.environ['TORCH_CUDA_ENABLE_CUDA_GRAPH'] = '0'
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:128,garbage_collection_threshold:0.6,expandable_segments:True'
os.environ['CUDA_DEVICE_ORDER'] = 'PCI_BUS_ID'
os.environ['CUDA_LAUNCH_BLOCKING'] = '1'
os.environ['CUDA_CACHE_MAXSIZE'] = '2147483648'
```

These settings:
- Disable CUDA memory caching to prevent OOM errors
- Enable garbage collection at 60% usage
- Allow memory segments to expand dynamically
- Set consistent GPU ordering by PCI bus ID

**Sources:** [lib/conf.py:22-59]()

---

## Hardware Device Configuration

The system defines a comprehensive mapping of supported hardware accelerators and their PyTorch installation requirements.

### Device Registry

```python
devices = {
    "CPU": {"proc": "cpu", "found": True},
    "CUDA": {"proc": "cuda", "found": False},
    "MPS": {"proc": "mps", "found": False},
    "ROCM": {"proc": "rocm", "found": False},
    "XPU": {"proc": "xpu", "found": False},
    "JETSON": {"proc": "jetson", "found": False},
}

default_device = devices['CPU']['proc']
```

The `"found"` field is updated at runtime by `DeviceInstaller` during hardware detection. See [Hardware Detection and Device Support](#5.1) for detection logic.

**Sources:** [lib/conf.py:75-85]()

### PyTorch Installation Matrix

The `torch_matrix` dictionary maps hardware identifiers to PyTorch wheel download URLs and version constraints:

```python
torch_matrix = {
    # CUDA variants
    "cu118": {"url": "https://download.pytorch.org/whl"},
    "cu121": {"url": "https://download.pytorch.org/whl"},
    "cu124": {"url": "https://download.pytorch.org/whl"},
    "cu126": {"url": "https://download.pytorch.org/whl"},
    "cu128": {"url": "https://download.pytorch.org/whl"},
    
    # ROCm variants (AMD GPU)
    "rocm5.5": {"url": "https://download.pytorch.org/whl"},
    "rocm6.0": {"url": "https://download.pytorch.org/whl"},
    "rocm6.1": {"url": "https://download.pytorch.org/whl"},
    "rocm6.2": {"url": "https://download.pytorch.org/whl"},
    "rocm6.4": {"url": "https://download.pytorch.org/whl"},
    
    # Other accelerators
    "mps": {"url": "https://download.pytorch.org/whl"},
    "xpu": {"url": "https://download.pytorch.org/whl"},
    
    # Jetson (ARM64)
    "jetson60": {"url": "https://www.e-blokos.com/whl/jetson"},
    "jetson61": {"url": "https://www.e-blokos.com/whl/jetson"}
}
```

### Hardware Version Constraints

Version ranges ensure compatibility with available PyTorch builds:

| Hardware | Min Version | Max Version | Config Variable |
|----------|-------------|-------------|-----------------|
| CUDA | 11.8 | 12.8 | `cuda_version_range` |
| ROCm | 5.5 | 6.4 | `rocm_version_range` |
| Jetson | 6.0 | 6.2 | `jetson_version_range` |
| MPS | 0.0 | 0.0 | `mps_version_range` (no version check) |
| XPU | 0.0 | 0.0 | `xpu_version_range` (no version check) |

**Sources:** [lib/conf.py:92-136]()

---

## TTS Engine Configuration (lib/conf_models.py)

The [lib/conf_models.py]() module defines the registry of TTS engines, their parameters, supported languages, and built-in voices.

### Engine Registry Mapping

```python
TTS_ENGINES = {
    "XTTSv2": "xtts", 
    "BARK": "bark", 
    "VITS": "vits", 
    "FAIRSEQ": "fairseq", 
    "TACOTRON2": "tacotron", 
    "YOURTTS": "yourtts"
}

default_tts_engine = TTS_ENGINES['XTTSv2']  # "xtts"
```

The keys (e.g., `"XTTSv2"`) are user-facing display names, while values (e.g., `"xtts"`) are internal engine identifiers used by `TTSRegistry` in [lib/classes/tts_registry.py]() to locate engine implementations.

**Sources:** [lib/conf_models.py:7-14](), [lib/conf_models.py:46]()

### Default Engine Settings Structure

The `default_engine_settings` dictionary provides comprehensive configuration for each TTS engine:

```python
default_engine_settings = {
    TTS_ENGINES['XTTSv2']: {
        "repo": "coqui/XTTS-v2",                    # HuggingFace repository
        "languages": {"ara": "ar", "eng": "en", ...}, # Supported languages (ISO 639-3 → engine code)
        "samplerate": 24000,                         # Output audio sample rate
        "temperature": 0.75,                         # Generation temperature
        "length_penalty": 1.0,                       # Sequence length control
        "num_beams": 1,                             # Beam search width
        "repetition_penalty": 2.0,                  # Anti-repetition factor
        "top_k": 40,                                # Top-k sampling
        "top_p": 0.95,                              # Nucleus sampling
        "speed": 1.0,                               # Playback speed multiplier
        "enable_text_splitting": False,             # Internal sentence splitting
        "files": ['config.json', 'model.pth', 'vocab.json', 'ref.wav'],  # Required model files
        "voices": {...},                            # Built-in speaker dictionary
        "rating": {"VRAM": 4, "CPU": 2, "RAM": 4, "Realism": 5}  # Resource usage rating
    },
    # ... similar entries for BARK, VITS, FAIRSEQ, TACOTRON2, YOURTTS
}
```

### Engine Parameters by Category

```mermaid
graph TB
    subgraph "XTTSv2 Parameters"
        XTTSCore["Core Settings<br/>temperature=0.75<br/>speed=1.0<br/>samplerate=24000"]
        
        XTTSGen["Generation Control<br/>length_penalty=1.0<br/>num_beams=1<br/>repetition_penalty=2.0"]
        
        XTTSSample["Sampling Strategy<br/>top_k=40<br/>top_p=0.95"]
        
        XTTSLang["Language Support<br/>17 languages<br/>52 built-in voices"]
    end
    
    subgraph "BARK Parameters"
        BARKCore["Core Settings<br/>text_temp=0.22<br/>waveform_temp=0.44<br/>samplerate=24000"]
        
        BARKLang["Language Support<br/>13 languages<br/>140 speakers<br/>(10 per language)"]
    end
    
    subgraph "VITS Parameters"
        VITSCore["Core Settings<br/>samplerate=22050"]
        
        VITSLang["Language Support<br/>34 languages<br/>No built-in voices<br/>(requires voice cloning)"]
    end
    
    subgraph "FAIRSEQ Parameters"
        FAIRSEQCore["Core Settings<br/>samplerate=16000"]
        
        FAIRSEQLang["Language Support<br/>1100+ languages<br/>No built-in voices<br/>(requires voice conversion)"]
    end
```

### Language Code Mapping

Each engine uses a different language code format. The configuration provides mappings from ISO 639-3 codes to engine-specific codes:

| ISO 639-3 | XTTSv2 | BARK | VITS | FAIRSEQ | TACOTRON2 |
|-----------|--------|------|------|---------|-----------|
| `eng` | `en` | `en` | `en` | `en` | `en` |
| `deu` | `de` | `de` | `de` | `de` | `de` |
| `fra` | `fr` | `fr` | `fr` | `fr` | `fr` |
| `jpn` | `ja` | `ja` | - | - | `ja` |
| `kor` | `ko` | `ko` | - | `ko` | - |
| `zho` | `zh-cn` | `zh-cn` | - | - | `zh-CN` |

The application uses ISO 639-3 codes internally (from [lib/conf_lang.py]()) and translates them to engine codes during TTS synthesis.

**Sources:** [lib/conf_models.py:55-180]()

### Built-in Voice Registry

XTTSv2 provides 52 built-in voices with gender-balanced representation:

```python
"voices": {
    # Female voices
    "ClaribelDervla": "Claribel Dervla",
    "DaisyStudious": "Daisy Studious",
    "GracieWise": "Gracie Wise",
    # ... 24 more female voices
    
    # Male voices
    "AndrewChipper": "Andrew Chipper",
    "BadrOdhiambo": "Badr Odhiambo",
    "DionisioSchuyler": "Dionisio Schuyler",
    # ... 24 more male voices
}
```

BARK provides 140 speakers organized by language (10 speakers per language):

```python
"voices": {
    "en_speaker_0": "Speaker 0",
    "en_speaker_1": "Speaker 1",
    # ... 8 more English speakers
    
    "de_speaker_0": "Speaker 0",
    # ... 10 German speakers
    
    # Similar patterns for es, fr, hi, it, ja, ko, pl, pt, ru, tr, zh
}
```

**Sources:** [lib/conf_models.py:73-94](), [lib/conf_models.py:104-149]()

### Voice Conversion Models

Some engines (FAIRSEQ, TACOTRON2, VITS) require a two-step process: generate speech with a generic voice, then apply voice conversion to match the target voice. The system supports four voice conversion models:

```python
TTS_VOICE_CONVERSION = {
    "freevc24": {"path": "voice_conversion_models/multilingual/vctk/freevc24", "samplerate": 24000},
    "knnvc": {"path": "voice_conversion_models/multilingual/multi-dataset/knnvc", "samplerate": 16000},
    "openvoice_v1": {"path": "voice_conversion_models/multilingual/multi-dataset/openvoice_v1", "samplerate": 22050},
    "openvoice_v2": {"path": "voice_conversion_models/multilingual/multi-dataset/openvoice_v2", "samplerate": 22050}
}

default_vc_model = TTS_VOICE_CONVERSION['knnvc']['path']
```

**Sources:** [lib/conf_models.py:16-21](), [lib/conf_models.py:48]()

### Speech Markup Language (SML) Patterns

The system supports custom markup tags in text to control synthesis:

```python
TTS_SML = {
    "break": {
        "match": re.compile(r'(?:‡|\[)break(?:‡|\])'),
        "close_match": None,
        "token": "‡break‡"
    },
    "pause": {
        "match": re.compile(r'(?:‡|\[)pause(?::(\d+(?:\.\d+)?))?(?:‡|\])'),
        "close_match": None,
        "token": "‡pause‡"
    },
    "voice": {
        "match": re.compile(r'(?:‡|\[)voice:([^\]‡]+)(?:‡|\])'),
        "close_match": re.compile(r'(?:‡|\[)/voice(?:‡|\])'),
        "token": "‡voice‡"
    },
    "###": {
        "match": re.compile(r'###'),
        "close_match": None,
        "token": "###"
    }
}
```

Markup examples:
- `‡break‡` or `[break]` - Sentence break
- `‡pause:1.5‡` or `[pause:1.5]` - 1.5 second pause
- `‡voice:AnnmarieNele‡ text ‡/voice‡` - Switch voice for specific text
- `###` - Insert 1.4 seconds of silence

**Sources:** [lib/conf_models.py:23-44]()

---

## Language Configuration (lib/conf_lang.py)

The [lib/conf_lang.py]() module defines language-specific processing rules, including text normalization, punctuation handling, and number expansion. While the file is not included in the provided sources, we can infer its structure from the imports in [lib/__init__.py:14-21]().

### Language Configuration Components

Based on the `__all__` exports in [lib/__init__.py](), the language configuration includes:

| Component | Purpose |
|-----------|---------|
| `language_mapping` | ISO 639-3 language codes to full names |
| `default_language_code` | Default language when not specified |
| `abbreviations_mapping` | Common abbreviations to full words |
| `chapter_word_mapping` | "Chapter" word in various languages |
| `punctuation_list` | List of punctuation characters |
| `punctuation_split_hard` | Sentence-ending punctuation (. ! ?) |
| `punctuation_split_soft` | Clause-separating punctuation (, ; :) |
| `specialchars_mapping` | Special character replacements |
| `chars_remove` | Characters to remove from text |
| `roman_numbers_tuples` | Roman numeral to integer conversion |
| `emojis_list` | Emoji characters to remove/replace |
| `language_math_phonemes` | Math symbol pronunciation by language |
| `language_clock` | Time format pronunciation by language |
| `year_to_decades_languages` | Year-to-decade expansion rules |

**Sources:** [lib/__init__.py:14-21](), [app.py:4]()

---

## Interface Configuration

The system provides configurable parameters for the Gradio web interface and file upload limits.

### Gradio Server Settings

```python
interface_host = '0.0.0.0'                  # Listen on all interfaces
interface_port = 7860                        # Default web UI port
interface_shared_tmp_expire = 3              # Days until shared links expire
interface_concurrency_limit = 1              # Max parallel conversions (1 = sequential)
```

The `interface_concurrency_limit` setting prevents multiple users from overwhelming the system with parallel TTS synthesis, which is GPU-intensive. Setting it to `None` allows unlimited concurrency.

### UI Component Visibility

```python
interface_component_options = {
    "gr_tab_xtts_params": True,         # Show XTTS parameters tab
    "gr_tab_bark_params": True,          # Show BARK parameters tab
    "gr_group_voice_file": True,         # Show voice upload section
    "gr_group_custom_model": True        # Show custom model upload section
}
```

These flags control which Gradio components are visible in the web interface. Set to `False` to simplify the UI by hiding advanced options.

### File Upload Limits

```python
max_upload_size = '6GB'                  # Maximum file upload size
max_custom_model = 100                   # Maximum custom TTS models
max_custom_voices = 1000                 # Maximum voice samples
```

**Sources:** [lib/conf.py:63-64](), [lib/conf.py:146-158](), [lib/conf_models.py:52-53]()

---

## Supported File Formats

The configuration defines comprehensive lists of supported input and output formats.

### eBook Input Formats

```python
ebook_formats = [
    ".epub", ".mobi", ".azw3", ".fb2", ".lrf", ".rb", ".snb", ".tcr", ".pdf",
    ".txt", ".rtf", ".doc", ".docx", ".html", ".odt", ".azw", 
    ".tiff", ".tif", ".png", ".jpg", ".jpeg", ".bmp"
]
```

Image formats (`.tiff`, `.png`, `.jpg`, `.bmp`) are processed via OCR using Tesseract.

### Voice Sample Formats

```python
voice_formats = [
    ".mp4", ".m4b", ".m4a", ".mp3", ".wav", ".aac", ".flac", ".alac", 
    ".ogg", ".aiff", ".aif", ".wma", ".dsd", ".opus", 
    ".pcmu", ".pcma", ".gsm"
]
```

### Audio Output Formats

```python
output_formats = [
    "aac", "flac", "mp3", "m4b", "m4a", "mp4", "mov", 
    "ogg", "wav", "webm"
]

default_output_format = 'm4b'              # M4B supports chapters and metadata
default_output_channel = 'mono'            # 'mono' or 'stereo'
default_output_split = False               # Split long audiobooks
default_output_split_hours = '6'           # Split at 6-hour intervals
```

The M4B format is preferred because it natively supports chapter markers and metadata embedding, creating a true audiobook experience.

**Sources:** [lib/conf.py:171-189]()

---

## Configuration Flow to Runtime

This diagram shows how configuration values flow from the three config modules through argument parsing to the session state and finally to the TTS engines.

```mermaid
sequenceDiagram
    participant User
    participant AppPy as "app.py"
    participant ConfPy as "lib/conf.py"
    participant ConfModels as "lib/conf_models.py"
    participant ConfLang as "lib/conf_lang.py"
    participant ArgParser as "argparse.ArgumentParser"
    participant Session as "SessionContext"
    participant TTSManager as "TTSManager"
    participant Engine as "TTS Engine"
    
    User->>AppPy: Launch with CLI args
    
    Note over ConfPy,ConfLang: Configuration loaded on import
    AppPy->>ConfPy: Import configuration
    ConfPy-->>AppPy: devices, paths, defaults
    
    AppPy->>ConfModels: Import TTS config
    ConfModels-->>AppPy: TTS_ENGINES, default_engine_settings
    
    AppPy->>ConfLang: Import language config
    ConfLang-->>AppPy: default_language_code, mappings
    
    AppPy->>ArgParser: Create parser with defaults
    Note over ArgParser: Default values from conf modules
    
    ArgParser->>ArgParser: Parse CLI arguments
    ArgParser-->>AppPy: args dict
    
    AppPy->>AppPy: Override defaults with CLI args
    Note over AppPy: Lines 247-267
    
    AppPy->>Session: Create session with args
    Session-->>AppPy: Session state
    
    AppPy->>TTSManager: Initialize with session
    TTSManager->>ConfModels: Read engine settings
    ConfModels-->>TTSManager: default_engine_settings[engine]
    
    TTSManager->>Engine: Load with parameters
    Note over Engine: Apply temperature, speed, etc.
    
    Engine-->>User: Generate audio
```

### Configuration Precedence

Configuration values follow this precedence order (highest to lowest):

1. **Command-line arguments** - Explicit user-provided values via `--option value`
2. **Session restoration** - Values from resumed session (via `--session` flag)
3. **Default engine settings** - Engine-specific defaults from `default_engine_settings`
4. **System defaults** - Global defaults from `lib/conf.py`

Example from [app.py:247-267]():

```python
# System default from lib/conf.py
args['device'] = default_device  # 'cpu'

# Override with CLI argument if provided
if args['device']:
    args['device'] = devices.get(args['device'].upper(), {}).get('proc') or devices['CPU']['proc']

# Engine-specific defaults applied
args['xtts_temperature'] = args['temperature'] or default_engine_settings[TTS_ENGINES['XTTSv2']]['temperature']
```

**Sources:** [app.py:3-5](), [app.py:139-196](), [app.py:247-267](), [lib/classes/tts_manager.py:8-20]()

---

## Configuration in Argument Parsing

The argument parser in [app.py]() uses configuration values extensively to provide defaults and validate choices.

### Default Value Assignment

```python
parser.add_argument('--device', 
    type=str, 
    default=default_device,                          # From lib/conf.py
    choices=list(devices.keys()),                    # From lib/conf.py
    help=f'Processor unit type'
)

parser.add_argument('--tts_engine',
    type=str,
    default=None,                                    # Engine selected by language
    choices=tts_engine_list_keys+tts_engine_list_values,  # From lib/conf_models.py
    help=f'Preferred TTS engine'
)

parser.add_argument('--temperature',
    type=float,
    default=default_engine_settings[TTS_ENGINES['XTTSv2']]['temperature'],  # 0.75
    help='Temperature for the model'
)
```

### Engine Parameter Mapping

For engine-specific parameters, the system reads parameter names from `default_engine_settings` and creates corresponding CLI arguments:

```python
# Lines 261-267 in app.py
engine_setting_keys = {engine: list(settings.keys()) for engine, settings in default_engine_settings.items()}
valid_model_keys = engine_setting_keys.get(args['tts_engine'], [])
renamed_args = {}
for key in valid_model_keys:
    if key in args:
        renamed_args[f"{args['tts_engine']}_{key}"] = args.pop(key)
args.update(renamed_args)
```

This dynamically prefixes parameter names with the engine identifier (e.g., `temperature` becomes `xtts_temperature`) to avoid conflicts when multiple engines have parameters with the same name.

**Sources:** [app.py:139-196](), [app.py:247-267]()

---

## Audio Processing Configuration

The system defines default settings for audio processing operations performed during voice extraction and audiobook assembly.

```python
default_audio_proc_samplerate = 24000           # Target sample rate for processing
default_audio_proc_format = 'flac'              # Internal format during processing
```

The `default_audio_proc_format` is used for:
- Temporary audio files during sentence synthesis
- Voice sample conversion before TTS
- Audio segment concatenation

FLAC is chosen as the default because it provides lossless compression, reducing disk I/O without quality loss. The 24kHz sample rate matches most TTS engines' output.

**Sources:** [lib/conf.py:184-185]()

---

## Configuration Module Exports

The [lib/__init__.py]() file explicitly exports all configuration symbols, making them available via `from lib.conf import *` throughout the codebase:

```python
from .conf import (
    FULL_DOCKER, NATIVE, audiobooks_cli_dir, audiobooks_gradio_dir,
    devices, default_device, ebook_formats, models_dir, prog_version, 
    # ... 30+ more exports
)

from .conf_lang import (
    abbreviations_mapping, chapter_word_mapping, default_language_code,
    language_mapping, punctuation_list, specialchars_mapping,
    # ... 15+ more exports
)

from .conf_models import (
    TTS_ENGINES, TTS_VOICE_CONVERSION, default_fine_tuned, 
    default_engine_settings, default_vc_model, xtts_builtin_speakers_list,
    # ... 10+ more exports
)
```

This centralized export pattern ensures consistent access to configuration values across all modules.

**Sources:** [lib/__init__.py:1-57]()

---

## Summary

The three-tier configuration system provides:

1. **lib/conf.py** - System-wide settings: paths, environment variables, hardware mappings, interface configuration
2. **lib/conf_models.py** - TTS engine registry, parameters, voices, and model requirements
3. **lib/conf_lang.py** - Language-specific rules for text processing

Configuration values flow through argument parsing into session state, where they control TTS synthesis, audio processing, and output formatting. The system enforces defaults while allowing user overrides via CLI arguments or the Gradio interface.

**Sources:** [lib/conf.py:1-189](), [lib/conf_models.py:1-180](), [lib/__init__.py:1-57](), [app.py:3-5](), [app.py:139-267]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_engines/bark.py
- lib/classes/tts_engines/common/audio.py
- lib/classes/tts_engines/common/utils.py
- lib/classes/tts_engines/fairseq.py
- lib/classes/tts_engines/tacotron.py
- lib/classes/tts_engines/vits.py
- lib/classes/tts_engines/xtts.py
- lib/classes/tts_engines/yourtts.py
- lib/classes/tts_manager.py
- lib/conf.py
- lib/core.py

</details>



## Purpose and Scope

This document explains the session management system in ebook2audiobook, which provides multiprocessing-safe state tracking, progress reporting, and cancellation handling for conversion operations. The session system enables concurrent audiobook conversions while maintaining isolated state for each operation.

For information about the overall application architecture and entry points, see [Application Entry Points and Execution Modes](#2.1). For configuration values stored in sessions, see [Configuration System](#2.2).

---

## Session Architecture Overview

The session management system consists of two primary classes that work together to provide thread-safe and process-safe state management:

```mermaid
graph TB
    subgraph "Session Management Layer"
        Context["SessionContext<br/>(lib/core.py:96-216)"]
        Tracker["SessionTracker<br/>(lib/core.py:79-94)"]
        Manager["multiprocessing.Manager<br/>Shared Memory Orchestrator"]
    end
    
    subgraph "Session Storage"
        Sessions["sessions<br/>DictProxy[str, DictProxy]<br/>UUID → State"]
        ProgQueues["progress_queues<br/>dict[str, Queue]<br/>UUID → Queue"]
        CancelEvents["cancellation_events<br/>dict[str, Event]<br/>UUID → Event"]
    end
    
    subgraph "Session State Contents"
        MetaData["Metadata<br/>id, status, device<br/>tts_engine, language"]
        FilePaths["File Paths<br/>ebook, voice<br/>custom_model<br/>process_dir"]
        EngineParams["Engine Parameters<br/>temperature, speed<br/>num_beams, top_k"]
        ProcessData["Process Data<br/>chapters, sentences<br/>duration, metadata"]
    end
    
    subgraph "Consumer Processes"
        Worker1["Worker Process 1<br/>convert_ebook()"]
        Worker2["Worker Process 2<br/>convert_ebook()"]
        GUIProcess["Gradio Interface<br/>Progress Monitors"]
    end
    
    Context -->|manages| Manager
    Manager -->|creates| Sessions
    Context -->|owns| ProgQueues
    Context -->|owns| CancelEvents
    
    Sessions -->|contains| MetaData
    Sessions -->|contains| FilePaths
    Sessions -->|contains| EngineParams
    Sessions -->|contains| ProcessData
    
    Tracker -->|validates| Sessions
    Tracker -->|prevents duplicates| Sessions
    
    Worker1 -->|reads/writes| Sessions
    Worker1 -->|reports to| ProgQueues
    Worker2 -->|reads/writes| Sessions
    Worker2 -->|reports to| ProgQueues
    GUIProcess -->|monitors| ProgQueues
    GUIProcess -->|sets flags in| Sessions
```

**Sources:** [lib/core.py:57-205]()

---

## SessionContext Class

The `SessionContext` class is the primary manager for all session state. It uses Python's `multiprocessing.Manager` to create shared memory structures accessible across process boundaries.

### Initialization

[lib/core.py:96-101]()

The `SessionContext` initializes three key data structures:

| Structure | Type | Purpose |
|-----------|------|---------|
| `sessions` | `DictProxy[str, DictProxy]` | Maps session UUIDs to their state dictionaries |
| `cancellation_events` | `dict[str, Event]` | Maps session IDs to multiprocessing Event objects (unused in current implementation) |
| `progress_queues` | `dict[str, Queue]` | Maps session IDs to multiprocessing Queue objects for progress reporting |

### Recursive Proxy Conversion

[lib/core.py:103-121]()

The `_recursive_proxy` method converts nested Python dictionaries and lists into multiprocessing-safe proxy objects. This is critical because standard Python objects are not shareable across process boundaries:

```mermaid
graph LR
    Input["Python dict/list<br/>(not shared)"]
    Proxy["_recursive_proxy()<br/>(lib/core.py:103)"]
    DictProx["manager.dict()<br/>(shareable)"]
    ListProx["manager.list()<br/>(shareable)"]
    Primitives["str, int, float, bool<br/>(passed through)"]
    
    Input --> Proxy
    Proxy -->|dict| DictProx
    Proxy -->|list| ListProx
    Proxy -->|primitives| Primitives
    
    DictProx -->|"recursive call<br/>for nested values"| Proxy
    ListProx -->|"recursive call<br/>for nested items"| Proxy
```

**Sources:** [lib/core.py:103-121]()

### Session Creation

The `set_session` method creates a new session with a complete state dictionary:

[lib/core.py:123-205]()

This method performs three operations:
1. Creates a fully-populated state dictionary with default values
2. Recursively converts it to proxy objects via `_recursive_proxy`
3. Creates a corresponding `multiprocessing.Queue` for progress reporting

### Session Retrieval

[lib/core.py:207-210]()

The `get_session` method retrieves a session by UUID, returning `False` if not found. This simple interface is used extensively throughout the codebase.

### Session Lookup by Hash

[lib/core.py:212-216]()

The `find_id_by_hash` method allows finding a session ID by searching for a socket hash within session data. This supports session restoration in the web interface.

**Sources:** [lib/core.py:96-216]()

---

## SessionTracker Class

The `SessionTracker` provides thread-safe session lifecycle management with duplicate prevention:

```mermaid
sequenceDiagram
    participant User as User Request
    participant Tracker as SessionTracker
    participant Context as SessionContext
    participant Session as Session State
    
    User->>Tracker: start_session(session_id)
    Tracker->>Tracker: Acquire lock
    Tracker->>Context: get_session(session_id)
    Context-->>Tracker: Return session DictProxy
    
    alt Session status is None
        Tracker->>Session: Set status='ready'
        Tracker-->>User: Return True (started)
    else Session already active
        Tracker-->>User: Return False (duplicate)
    end
    
    Tracker->>Tracker: Release lock
    
    Note over User,Session: Conversion Process Runs...
    
    User->>Tracker: end_session(session_id, socket_hash)
    Tracker->>Tracker: Acquire lock
    Tracker->>Context: Remove session from sessions dict
    Tracker->>Tracker: Remove socket_hash from active_sessions
    Tracker->>Tracker: Release lock
```

### Methods

| Method | Purpose | Thread-Safe |
|--------|---------|-------------|
| `start_session` [lib/core.py:83-89]() | Validates and marks a session as active | Yes (threading.Lock) |
| `end_session` [lib/core.py:91-94]() | Removes session state and cleans up tracking | Yes (threading.Lock) |

The `start_session` method only allows activation if `session['status']` is `None`, preventing duplicate conversions. The `end_session` method performs cleanup by removing both the session state and its socket hash from active tracking.

**Sources:** [lib/core.py:79-94]()

---

## Session State Structure

Each session contains a comprehensive state dictionary with the following categories:

### Complete Session Schema

```mermaid
graph TB
    subgraph "Session State Dictionary"
        direction TB
        
        subgraph "System Configuration"
            ScriptMode["script_mode: str<br/>(NATIVE/FULL_DOCKER)"]
            Device["device: str<br/>(cpu/cuda/rocm/xpu/mps)"]
            FreeVRAM["free_vram_gb: float<br/>(detected available)"]
        end
        
        subgraph "Session Identity"
            ID["id: str (UUID)"]
            TabID["tab_id: str|None"]
            ProcessID["process_id: int|None"]
            Status["status: str|None<br/>(ready/converting)"]
        end
        
        subgraph "Control Flags"
            IsGUI["is_gui_process: bool"]
            CancelReq["cancellation_requested: bool"]
            Ticker["ticker: int"]
        end
        
        subgraph "TTS Configuration"
            Engine["tts_engine: str"]
            FineTuned["fine_tuned: str"]
            Language["language: str (ISO 639-3)"]
            LanguageISO1["language_iso1: str"]
        end
        
        subgraph "File Paths"
            Ebook["ebook: str (input file)"]
            EbookList["ebook_list: list|None"]
            Voice["voice: str|None"]
            CustomModel["custom_model: str|None"]
            ProcessDir["process_dir: str"]
            AudiobooksDir["audiobooks_dir: str"]
        end
        
        subgraph "Engine Parameters"
            XTTSTemp["xtts_temperature: float"]
            XTTSSpeed["xtts_speed: float"]
            XTTSBeams["xtts_num_beams: int"]
            BarkTextTemp["bark_text_temp: float"]
            BarkWaveTemp["bark_waveform_temp: float"]
        end
        
        subgraph "Output Configuration"
            OutputFormat["output_format: str"]
            OutputChannel["output_channel: str"]
            OutputSplit["output_split: bool"]
            OutputSplitHours["output_split_hours: str"]
        end
        
        subgraph "Content Data"
            Chapters["chapters: list"]
            Metadata["metadata: dict"]
            Cover["cover: str|None"]
            Duration["duration: float"]
        end
        
        subgraph "Cache References"
            ModelCache["model_cache: str|None"]
            ModelZSCache["model_zs_cache: str|None"]
            StanzaCache["stanza_cache: str|None"]
        end
    end
```

### Session Fields by Category

| Category | Fields | Type | Default Value |
|----------|--------|------|---------------|
| **Identity** | `id` | str | Generated UUID |
| | `tab_id` | str\|None | None |
| | `process_id` | int\|None | None |
| | `status` | str\|None | None |
| **Mode** | `script_mode` | str | NATIVE |
| | `is_gui_process` | bool | False |
| **Hardware** | `device` | str | default_device |
| | `free_vram_gb` | float | 0 |
| **TTS** | `tts_engine` | str | default_tts_engine |
| | `fine_tuned` | str | default_fine_tuned |
| | `language` | str | default_language_code |
| | `language_iso1` | str\|None | None |
| **Files** | `ebook` | str\|None | None |
| | `ebook_list` | list\|None | None |
| | `ebook_mode` | str | "single" |
| | `voice` | str\|None | None |
| | `custom_model` | str\|None | None |
| | `audiobook` | str\|None | None |
| **Paths** | `process_dir` | str\|None | None |
| | `audiobooks_dir` | str\|None | None |
| | `chapters_dir` | str\|None | None |
| | `sentences_dir` | str\|None | None |
| | `voice_dir` | str\|None | None |
| | `custom_model_dir` | str\|None | None |
| | `epub_path` | str\|None | None |
| **Control** | `cancellation_requested` | bool | False |
| | `ticker` | int | 0 |
| | `event` | str\|None | None |
| | `progress_queue` | Queue\|None | None |
| **Engine Params** | `xtts_temperature` | float | config default |
| | `xtts_length_penalty` | float | config default |
| | `xtts_num_beams` | int | config default |
| | `xtts_repetition_penalty` | float | config default |
| | `xtts_top_k` | int | config default |
| | `xtts_top_p` | float | config default |
| | `xtts_speed` | float | config default |
| | `xtts_enable_text_splitting` | bool | config default |
| | `bark_text_temp` | float | config default |
| | `bark_waveform_temp` | float | config default |
| **Output** | `output_format` | str | default_output_format |
| | `output_channel` | str | default_output_channel |
| | `output_split` | bool | default_output_split |
| | `output_split_hours` | str | default_output_split_hours |
| | `final_name` | str\|None | None |
| **Content** | `chapters` | list | [] |
| | `metadata` | dict | Full metadata schema |
| | `cover` | str\|None | None |
| | `chapters_preview` | bool | default_chapters_preview |
| **Cache** | `model_cache` | str\|None | None |
| | `model_zs_cache` | str\|None | None |
| | `stanza_cache` | str\|None | None |
| **Playback** | `duration` | float | 0 |
| | `playback_time` | float | 0 |
| | `playback_volume` | float | 0 |

**Sources:** [lib/core.py:123-203]()

---

## Session Lifecycle

The following diagram illustrates the complete lifecycle of a session from creation to cleanup:

```mermaid
stateDiagram-v2
    [*] --> Created: SessionContext.set_session()
    
    Created --> Ready: SessionTracker.start_session()
    Created --> [*]: Duplicate/Invalid
    
    Ready --> Converting: Status set to 'converting'
    
    Converting --> Cancelled: cancellation_requested=True
    Converting --> Failed: Error occurred
    Converting --> Completed: Success
    
    Cancelled --> Cleanup
    Failed --> Cleanup
    Completed --> Cleanup
    
    Cleanup --> [*]: SessionTracker.end_session()
    
    note right of Created
        Session DictProxy initialized
        Progress Queue created
        All defaults populated
    end note
    
    note right of Ready
        status: 'ready'
        Validated by SessionTracker
        No duplicate running
    end note
    
    note right of Converting
        status: 'converting'
        Worker process active
        Progress reported via Queue
    end note
    
    note right of Cleanup
        sessions.pop(session_id)
        active_sessions.discard()
        Queue cleanup
    end note
```

### Lifecycle Code Mapping

| State | Code Location | Key Operations |
|-------|---------------|----------------|
| **Created** | [lib/core.py:123-205]() | `set_session()` initializes full state |
| **Ready** | [lib/core.py:83-89]() | `start_session()` validates and sets status |
| **Converting** | [lib/core.py:2124-2400]() | `convert_ebook()` main conversion loop |
| **Cancelled** | [lib/core.py:527-530]() | Checked via `session['cancellation_requested']` |
| **Cleanup** | [lib/core.py:91-94]() | `end_session()` removes all session data |

**Sources:** [lib/core.py:79-216](), [lib/core.py:2124-2400]()

---

## Multiprocessing-Safe State Management

The session system leverages Python's `multiprocessing.Manager` to enable safe concurrent access to session state:

### DictProxy Architecture

```mermaid
graph TB
    subgraph "Main Process"
        MainCode["Application Code<br/>(app.py, lib/gradio.py)"]
        Manager["multiprocessing.Manager<br/>(lib/core.py:98)"]
    end
    
    subgraph "Shared Memory Space"
        DictProxy["DictProxy<br/>Synchronized Dictionary"]
        NestedProxy["Nested DictProxy<br/>(via _recursive_proxy)"]
        ListProxy["ListProxy<br/>Synchronized List"]
    end
    
    subgraph "Worker Process 1"
        Worker1Code["convert_ebook()<br/>Process 1"]
        Worker1Session["Local session reference"]
    end
    
    subgraph "Worker Process 2"
        Worker2Code["convert_ebook()<br/>Process 2"]
        Worker2Session["Local session reference"]
    end
    
    MainCode -->|creates| Manager
    Manager -->|instantiates| DictProxy
    DictProxy -->|contains| NestedProxy
    DictProxy -->|contains| ListProxy
    
    Worker1Code -->|"get_session(id1)"| DictProxy
    DictProxy -->|returns proxy| Worker1Session
    Worker1Session -->|"session['status'] = 'converting'"| DictProxy
    
    Worker2Code -->|"get_session(id2)"| DictProxy
    DictProxy -->|returns proxy| Worker2Session
    Worker2Session -->|"session['chapters'].append(...)"| NestedProxy
```

### Thread Safety Mechanisms

The session system employs multiple layers of thread safety:

| Mechanism | Location | Purpose |
|-----------|----------|---------|
| `multiprocessing.Manager` | [lib/core.py:98]() | Provides process-safe shared memory |
| `DictProxy` | [lib/core.py:99]() | Synchronized dictionary access |
| `threading.Lock` | [lib/core.py:81]() | Thread-safe session tracking operations |
| Recursive proxying | [lib/core.py:103-121]() | Ensures nested structures are also synchronized |

### Access Pattern

All session access follows this pattern:

```python
# 1. Retrieve session proxy
session = context.get_session(session_id)

# 2. Access or modify state (automatically synchronized)
session['status'] = 'converting'
session['chapters'].append(new_chapter)

# 3. No explicit save needed - changes are immediate
```

This works because `DictProxy` and `ListProxy` objects synchronize all read/write operations through the manager.

### JSON Serialization

[lib/core.py:218-224]()

For cases where proxy objects need to be serialized (e.g., for logging or API responses), the `JSONDictProxyEncoder` class converts proxy objects back to standard Python types:

```python
json.dumps(session, cls=JSONDictProxyEncoder)
```

**Sources:** [lib/core.py:96-121](), [lib/core.py:218-224]()

---

## Progress Tracking

Each session has an associated `multiprocessing.Queue` for real-time progress reporting:

### Progress Queue System

```mermaid
sequenceDiagram
    participant Worker as Worker Process<br/>(convert_ebook)
    participant Queue as progress_queue<br/>(multiprocessing.Queue)
    participant GUI as Gradio Interface<br/>(Progress Monitor)
    
    Note over Worker: Session starts
    Worker->>Queue: Create queue<br/>context.progress_queues[session_id]
    
    loop For each sentence
        Worker->>Worker: Generate audio
        Worker->>Queue: queue.put((sentence_idx, progress_pct))
        GUI->>Queue: queue.get_nowait()
        Queue-->>GUI: (sentence_idx, progress_pct)
        GUI->>GUI: Update progress bar
    end
    
    Note over Worker: Conversion complete
    Worker->>Queue: Final progress (100%)
    Worker->>Worker: end_session() cleanup
```

### Progress Event Structure

[lib/core.py:61-62]()

Progress events are tuples with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `sentence_index` | int | Current sentence number being processed |
| `progress_percentage` | float | Overall completion percentage (0.0-1.0) |

### Progress Queue Creation

[lib/core.py:204]()

When a session is created via `set_session`, a corresponding `multiprocessing.Queue` is automatically created and stored in `self.progress_queues[session_id]`. This queue is used by worker processes to report progress without blocking.

### Progress Reporting Code Pattern

Throughout the conversion pipeline, progress is reported like this:

```python
# In worker process
if session['is_gui_process'] and session_id in context.progress_queues:
    progress_queue = context.progress_queues[session_id]
    progress_queue.put((current_sentence, current_sentence / total_sentences))
```

The GUI then polls this queue asynchronously to update the user interface without blocking the conversion.

**Sources:** [lib/core.py:61-62](), [lib/core.py:204]()

---

## Cancellation Mechanism

The session system supports graceful cancellation through a polling-based flag system:

### Cancellation Flow

```mermaid
graph TB
    User["User Interface<br/>(Gradio Cancel Button)"]
    Session["Session State<br/>session['cancellation_requested']"]
    Worker["Worker Process<br/>(convert_ebook loop)"]
    
    User -->|"Sets flag to True"| Session
    Worker -->|"Periodically checks"| Session
    
    Session -->|"Flag is True"| CheckPoint1["Check 1: convert2epub<br/>(lib/core.py:527)"]
    Session -->|"Flag is True"| CheckPoint2["Check 2: get_chapters<br/>(lib/core.py:743)"]
    Session -->|"Flag is True"| CheckPoint3["Check 3: filter_chapter<br/>(lib/core.py:892)"]
    Session -->|"Flag is True"| CheckPoint4["Check 4: main loop<br/>(lib/core.py:2197)"]
    
    CheckPoint1 -->|"Return False"| Exit1["Early exit"]
    CheckPoint2 -->|"Return []"| Exit2["Early exit"]
    CheckPoint3 -->|"Return None"| Exit3["Early exit"]
    CheckPoint4 -->|"Break loop"| Exit4["Clean shutdown"]
    
    Exit1 --> Cleanup["Session cleanup"]
    Exit2 --> Cleanup
    Exit3 --> Cleanup
    Exit4 --> Cleanup
```

### Cancellation Check Points

The conversion pipeline checks for cancellation at strategic points:

| Location | Code Reference | Action on Cancel |
|----------|----------------|------------------|
| EPUB conversion | [lib/core.py:527-530]() | Returns `False`, stops conversion |
| Chapter extraction | [lib/core.py:743-746]() | Returns `[]`, aborts chapter processing |
| Chapter filtering | [lib/core.py:892-895]() | Returns `None`, skips chapter |
| Main conversion loop | [lib/core.py:2197-2199]() | Breaks loop, begins cleanup |
| Cover extraction | [lib/core.py:701-704]() | Returns `False`, skips cover |

### Setting Cancellation Flag

Cancellation is initiated by setting the flag in the session state:

```python
# From GUI or API
session = context.get_session(session_id)
session['cancellation_requested'] = True
```

### Polling Pattern

Workers poll the flag at strategic checkpoints:

```python
if session['cancellation_requested']:
    msg = 'Cancel requested'
    print(msg)
    return False  # or [] or None depending on context
```

This polling approach avoids the complexity of signal handling across process boundaries and provides predictable cleanup points.

**Sources:** [lib/core.py:527-530](), [lib/core.py:743-746](), [lib/core.py:892-895](), [lib/core.py:2197-2199]()

---

## Session Access Patterns

### Global Context Pattern

The session system uses global context variables initialized at application startup:

[lib/core.py:57-59](), [app.py:238-240]()

```python
# Global module variables
context = None          # SessionContext instance
context_tracker = None  # SessionTracker instance
active_sessions = None  # Set of active socket hashes

# Initialized in app.py main()
c.context = c.SessionContext() if c.context is None else c.context
c.context_tracker = c.SessionTracker() if c.context_tracker is None else c.context_tracker
c.active_sessions = set() if c.active_sessions is None else c.active_sessions
```

This pattern allows session access from anywhere in the codebase via:

```python
from lib import core as c
session = c.context.get_session(session_id)
```

### Session Passing to TTS Engines

[lib/classes/tts_manager.py:8-10]()

TTS engines receive the session object in their constructor and store it as an instance variable:

```python
class TTSManager:
    def __init__(self, session: Any) -> None:
        self.session = session
        engine_name = session.get("tts_engine")
        # ...
```

This allows engines to access configuration and report progress:

```python
# In engine implementation
device = self.session['device']
language = self.session['language']
if self.session['cancellation_requested']:
    return False
```

### Session Access in Conversion Pipeline

The main conversion functions receive `session_id` as a parameter and retrieve the full session state:

```python
def convert_ebook(args: dict) -> tuple[str, bool]:
    session_id = args['session']
    session = context.get_session(session_id)
    # Use session throughout conversion
```

This pattern maintains separation between session identity (UUID string) and session state (DictProxy object).

**Sources:** [lib/core.py:57-59](), [app.py:238-240](), [lib/classes/tts_manager.py:8-10]()

---

## Summary

The session management system provides:

1. **Multiprocessing-safe state storage** via `DictProxy` and `Manager`
2. **Thread-safe session lifecycle management** via `SessionTracker` with locking
3. **Real-time progress reporting** via dedicated `multiprocessing.Queue` per session
4. **Graceful cancellation** through polling a shared flag at strategic checkpoints
5. **Complete state isolation** allowing concurrent conversions without interference

This architecture enables the system to handle multiple simultaneous conversions in both GUI and CLI modes while maintaining clean separation of concerns and predictable cleanup semantics.

**Sources:** [lib/core.py:57-216](), [app.py:238-240](), [lib/classes/tts_manager.py:8-10]()

---

# Page: Text-to-Speech Engines

# Text-to-Speech Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_engines/bark.py
- lib/classes/tts_engines/common/audio.py
- lib/classes/tts_engines/common/headers.py
- lib/classes/tts_engines/common/utils.py
- lib/classes/tts_engines/fairseq.py
- lib/classes/tts_engines/tacotron.py
- lib/classes/tts_engines/vits.py
- lib/classes/tts_engines/xtts.py
- lib/classes/tts_engines/yourtts.py
- lib/classes/tts_manager.py
- lib/conf.py
- lib/conf_lang.py
- lib/conf_models.py
- lib/core.py

</details>



This page documents the Text-to-Speech (TTS) engines supported by ebook2audiobook, explaining their capabilities, configurations, and integration within the system. These engines are responsible for converting the processed text from ebooks into natural-sounding speech, forming the core of the audiobook generation process.

For information about how ebooks are processed before TTS conversion, see [eBook Processing Pipeline](#2.2). For details on how the generated audio is processed afterward, see [Audio Generation and Processing](#2.3).

## Supported TTS Engines

The ebook2audiobook system supports five different TTS engines, each with distinct characteristics, language support, and voice capabilities:

| Engine | Description | Sample Rate | Languages | Voice Cloning | Strengths |
|--------|-------------|-------------|-----------|---------------|-----------|
| XTTSv2 (default) | Coqui XTTS version 2 | 24000 Hz | Multilingual | Yes (zero-shot) | High quality, extensive voice customization |
| Bark | Suno Bark | 24000 Hz | Multilingual | Limited | Creative speech styles, expressive |
| VITS | VITS-based models | 22050 Hz | Language-specific | With voice conversion | Good for many languages |
| Fairseq | Facebook's Fairseq | 16000 Hz | 1100+ languages | With voice conversion | Massive language support |
| YourTTS | Coqui YourTTS | 16000 Hz | Multilingual | Yes | Adaptable voice styles |

The system uses XTTSv2 as the default engine due to its balance of quality, speed, and voice customization capabilities.

Sources: lib/models.py:4-9, lib/models.py:10-11, lib/models.py:20-24

### Engine Selection Flow

The following diagram illustrates how the system selects and initializes the appropriate TTS engine based on user preferences and language requirements:

```mermaid
flowchart TD
    start["User Configuration"] --> engineSelect{"Engine Selected?"}
    engineSelect -->|"Yes"| checkEngine["Check Engine Compatibility"]
    engineSelect -->|"No"| languageCheck{"Check Language"}
    
    languageCheck -->|"English/Common"| defaultXTTS["Select XTTSv2"]
    languageCheck -->|"Specialized"| selectVITS["Select VITS/Bark"]
    languageCheck -->|"Rare Language"| selectFairseq["Select Fairseq"]
    
    checkEngine --> modelCheck{"Custom Model?"}
    defaultXTTS --> modelCheck
    selectVITS --> modelCheck
    selectFairseq --> modelCheck
    
    modelCheck -->|"Yes"| loadCustom["Load Custom Model"]
    modelCheck -->|"No"| fineTunedCheck{"Fine-tuned Model?"}
    
    fineTunedCheck -->|"Yes"| loadFineTuned["Load Fine-tuned Model"]
    fineTunedCheck -->|"No"| loadDefault["Load Default Model"]
    
    loadCustom --> voiceCheck
    loadFineTuned --> voiceCheck
    loadDefault --> voiceCheck
    
    voiceCheck{"Voice Cloning?"}
    voiceCheck -->|"Yes"| processVoice["Process Voice Sample"]
    voiceCheck -->|"No"| useDefault["Use Default Voice"]
    
    processVoice --> initEngine["Initialize TTS Engine"]
    useDefault --> initEngine
    
    initEngine --> end["Ready for Conversion"]
```

Sources: lib/classes/tts_manager.py:85-266, lib/functions.py:384-429

## TTSManager Architecture

The TTS engines are managed by the `TTSManager` class, which handles model loading, text-to-speech conversion, and audio processing. This class serves as an abstraction layer that provides a unified interface for all supported engines.

```mermaid
classDiagram
    class TTSManager {
        +__init__(session, is_gui_process)
        -_build()
        -_wav_to_npz(wav_path, npz_path)
        -_detect_gender(voice_path)
        -_is_tts_active(tts)
        -_unload_tts()
        -_tensor_type(audio_data)
        -_trim_end(audio_data, sample_rate)
        -_normalize_audio(input_file, output_file)
        +convert_sentence_to_audio()
    }
    
    TTSManager --> TTS_API: Uses for XTTSv2/YourTTS
    TTSManager --> Xtts: Uses for custom models
    TTSManager --> loaded_tts: Manages TTS model cache
    
    class TTS_API {
        +tts()
        +tts_to_file()
    }
    
    class Xtts {
        +inference()
        +get_conditioning_latents()
    }
    
    class loaded_tts {
        Global cache of loaded models
    }
```

The `TTSManager` initializes and configures the appropriate TTS engine based on the session configuration, loads the required models, and handles the text-to-speech conversion process.

Sources: lib/classes/tts_manager.py:85-111, lib/classes/tts_manager.py:384-615

### Engine Loading Process

The `_build()` method of `TTSManager` is responsible for loading the appropriate TTS engine based on the session configuration:

```mermaid
flowchart TD
    build["_build()"] --> engCheck{tts_engine?}
    
    engCheck -->|"XTTSv2"| xttsCheck{"Custom Model?"}
    xttsCheck -->|"Yes"| loadXttsCustom["Load Custom Model"]
    xttsCheck -->|"No"| fineTunedCheck{"Fine-tuned?"}
    fineTunedCheck -->|"Yes"| loadXttsFineTuned["Load Fine-tuned Model"]
    fineTunedCheck -->|"No"| loadXttsInternal["Load Internal Model"]
    
    engCheck -->|"Bark"| loadBark["Load Bark Model"]
    engCheck -->|"VITS"| loadVits["Load VITS Model"]
    engCheck -->|"Fairseq"| loadFairseq["Load Fairseq Model"]
    engCheck -->|"YourTTS"| loadYourTTS["Load YourTTS Model"]
    
    loadXttsCustom --> cacheCheck
    loadXttsFineTuned --> cacheCheck
    loadXttsInternal --> cacheCheck
    loadBark --> cacheCheck
    loadVits --> cacheCheck
    loadFairseq --> cacheCheck
    loadYourTTS --> cacheCheck
    
    cacheCheck{"In loaded_tts\ncache?"}
    cacheCheck -->|"Yes"| getFromCache["Get from Cache"]
    cacheCheck -->|"No"| cacheFull{"Cache Full?"}
    
    cacheFull -->|"Yes"| unloadOne["Unload a Model"]
    cacheFull -->|"No"| loadNew["Load New Model"]
    unloadOne --> loadNew
    
    getFromCache --> setParams["Set TTS Parameters"]
    loadNew --> setParams
```

Sources: lib/classes/tts_manager.py:94-266

## Engine-Specific Details

### XTTSv2 (Default Engine)

XTTSv2 (Coqui XTTS version 2) is the default TTS engine used by ebook2audiobook. It provides high-quality speech synthesis with zero-shot voice cloning capabilities.

**Key features:**
- Multilingual support
- Zero-shot voice cloning
- Customizable speech parameters (temperature, length penalty, etc.)
- Built-in voice library

**Configuration parameters:**
- Temperature: Controls randomness (creativity) in generation (default: 0.75)
- Length penalty: Controls the length of generated speech (default: 1.0)
- Repetition penalty: Prevents repetition artifacts (default: 3.0)
- Top-k and top-p: Control sampling strategy (defaults: 50 and 0.85)
- Speed: Controls speech rate (default: 1.0)

Sources: lib/models.py:26-42, lib/classes/tts_manager.py:148-184

### Bark

Bark (by Suno) is an expressive TTS model that supports various speech styles and non-speech sounds.

**Key features:**
- Supports special markup for emotions, sounds, and speech styles
- Can generate music, laughter, sighs, and other non-speech audio
- Good for creating character voices

**Special markup supported:**
- `[laughter]`, `[laughs]`, `[sighs]`, `[music]`, `[gasps]`, `[clears throat]`
- `—` or `...` for hesitations
- `♪` for song lyrics
- `CAPITALIZATION` for emphasis
- `[MAN]` and `[WOMAN]` for gender bias

Sources: lib/classes/tts_manager.py:185-198, lib/classes/tts_manager.py:444-491

### VITS

VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) provides dedicated models for specific languages.

**Key features:**
- Language-specific models
- Good quality for supported languages
- Voice conversion capabilities

**Language support:**
- Dedicated models for Bulgarian, Catalan, Czech, Danish, German, English, Estonian, Spanish, French, Greek, Finnish, Hungarian, and more

Sources: lib/models.py:198-229, lib/classes/tts_manager.py:492-525

### Fairseq

Fairseq (by Facebook) provides the largest language coverage with over 1100 supported languages.

**Key features:**
- Massive language support
- Consistent quality across many languages
- Can be used with voice conversion

**Language support:**
- Over 1100 languages and dialects
- Ideal for rare or specialized languages

Sources: lib/models.py:230-243, lib/classes/tts_manager.py:230-250

### YourTTS

YourTTS (by Coqui) provides adaptable voice styles with good multilingual support.

**Key features:**
- Voice adaptation
- Cross-lingual voice transfer
- Good for expressive speech

Sources: lib/models.py:251-263, lib/classes/tts_manager.py:251-264

## Voice Customization and Cloning

All TTS engines in ebook2audiobook support some form of voice customization, with XTTSv2 offering the most advanced voice cloning capabilities.

### Voice Processing Pipeline

When using a custom voice sample, the system processes it through the following pipeline:

```mermaid
flowchart TD
    input["Voice Input File"] --> validate["Validate Format"]
    validate --> convert["Convert to WAV"]
    convert --> detectBkg["Detect Background"]
    detectBkg -->|"Background Detected"| extract["Extract Voice Track"]
    detectBkg -->|"Clean Voice"| trim["Trim and Clean"]
    extract --> trim
    trim --> normalize["Normalize Audio"]
    normalize --> output["Processed Voice File"]
    
    output --> ttsManager["TTSManager"]
    ttsManager --> getLatents["Get Conditioning Latents"]
    getLatents --> voiceClone["Clone Voice for TTS"]
```

Sources: lib/classes/voice_extractor.py:16-258, lib/classes/tts_manager.py:396-406

### Built-in Voices

The system includes a library of built-in voices, particularly for XTTSv2:

- Male voices: "Andrew Chipper", "Badr Odhiambo", "Dionisio Schuyler", and many more
- Female voices: "Claribel Dervla", "Daisy Studious", "Gracie Wise", and many more
- These voices can be used directly without voice cloning

Sources: lib/models.py:42-63

### Fine-tuned Models

The system supports fine-tuned TTS models for improved quality or specific voice characteristics:

- Pre-trained fine-tuned models: "AiExplained", "BobOdenkirk", "BobRoss", "DavidAttenborough", etc.
- Custom fine-tuned models: Users can upload their own fine-tuned models

Sources: lib/models.py:86-200

## Text Processing for TTS

Before text is sent to the TTS engines, it undergoes several preprocessing steps to ensure optimal speech synthesis:

1. **Normalization**: Replaces special characters, whitespace, and problematic punctuation
2. **Mathematical expressions**: Converts mathematical symbols and numbers to spoken form
3. **Abbreviation expansion**: Replaces abbreviations with their spoken form
4. **Sentence splitting**: Breaks text into manageable chunks for TTS processing

```mermaid
flowchart LR
    input["Raw Text"] --> normalize["normalize_text()"]
    normalize --> math["math2word()"]
    math --> split["get_sentences()"]
    split --> tts["TTS Engine"]
```

Sources: lib/functions.py:359-381, lib/functions.py:426-454, lib/functions.py:531-714

## Integration with Overall System

The TTS engines form a critical component of the ebook2audiobook conversion pipeline, bridging the gap between text extraction and audio processing:

```mermaid
flowchart TD
    epub["eBook Input"] --> calibre["Calibre Conversion"]
    calibre --> textExtract["Text Extraction"]
    textExtract --> chapters["Chapter Detection"]
    chapters --> sentences["Sentence Splitting"]
    
    sentences --> ttsManager["TTSManager"]
    
    language["Language Selection"] --> ttsManager
    engine["TTS Engine Selection"] --> ttsManager
    voice["Voice File/Selection"] --> ttsManager
    parameters["Engine Parameters"] --> ttsManager
    
    ttsManager --> audioSegments["Audio Segments"]
    audioSegments --> combineChapters["Combine into Chapters"]
    combineChapters --> finalAudio["Final Audiobook"]
```

Sources: lib/functions.py:783-809

## Performance Considerations

TTS engine performance varies significantly based on the selected engine, hardware, and configuration parameters:

- **XTTSv2**: Best performance on GPU; moderate on CPU
- **Bark**: Requires more computational resources; significantly faster on GPU
- **VITS**: Good CPU performance for supported languages
- **Fairseq**: Moderate performance across CPU and GPU
- **YourTTS**: Similar to XTTSv2 but may be slower for some configurations

For optimal performance when using GPU:
- Model loading is cached to avoid reloading models for each segment
- The system limits the number of models in memory based on `max_tts_in_memory` (default: 2)
- CUDA memory is cleared between large batches to prevent out-of-memory errors

Sources: lib/models.py:21, lib/classes/tts_manager.py:262-266, lib/functions.py:717-775

## Language Support and Configuration

Language support varies by engine:

- **XTTSv2**: Supports 16 languages including English, Spanish, French, German, etc.
- **Bark**: Supports 13 languages
- **VITS**: Has language-specific models for 29+ languages
- **Fairseq**: Supports 1100+ languages and dialects
- **YourTTS**: Similar to XTTSv2 language support

Language codes use ISO-639-3 format (e.g., "eng" for English) internally, but also support ISO-639-1 format (e.g., "en").

Sources: lib/lang.py:17-24

## Command-Line and Interface Integration

TTS engines can be configured through both the command-line interface and the web interface:

**Command-line parameters:**
```
--tts_engine {xtts,bark,vits,fairseq,yourtts}
--voice VOICE
--language LANGUAGE
--custom_model CUSTOM_MODEL
--fine_tuned FINE_TUNED
--temperature TEMPERATURE
--length_penalty LENGTH_PENALTY
--num_beams NUM_BEAMS
--repetition_penalty REPETITION_PENALTY
--top_k TOP_K
--top_p TOP_P
--speed SPEED
--enable_text_splitting
```

Sources: app.py:147-189

---

# Page: eBook Processing Pipeline

# eBook Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- lib/classes/tts_engines/bark.py
- lib/classes/tts_engines/common/audio.py
- lib/classes/tts_engines/common/utils.py
- lib/classes/tts_engines/fairseq.py
- lib/classes/tts_engines/tacotron.py
- lib/classes/tts_engines/vits.py
- lib/classes/tts_engines/xtts.py
- lib/classes/tts_engines/yourtts.py
- lib/core.py

</details>



## Purpose and Scope

This document details the complete pipeline that transforms an input eBook file into a clean list of sentences ready for text-to-speech synthesis. The pipeline handles format validation, conversion to EPUB, chapter extraction, HTML parsing, OCR for image-based content, and optional NLP processing. This is the first major stage in the audiobook generation workflow, occurring before TTS synthesis.

**Related pages:**
- For information about TTS synthesis and audio generation, see [Audio Generation and Processing](#2.6)
- For details about voice customization, see [Voice Customization](#4)
- For session management context, see [Session Management](#2.3)

---

## Pipeline Overview

The eBook processing pipeline consists of six major stages:

```mermaid
graph TB
    Input["Input File<br/>(EPUB/PDF/TXT/Image)"]
    Validate["Format Validation<br/>check_programs()<br/>file size check"]
    Convert["Format Conversion<br/>convert2epub()<br/>ebook-convert utility"]
    Parse["EPUB Parsing<br/>ebooklib.epub.read_epub()<br/>get_chapters()"]
    Filter["Content Filtering<br/>filter_chapter()<br/>BeautifulSoup HTML parsing"]
    NLP["NLP Processing<br/>Stanza (optional)<br/>num2words conversion"]
    Output["Sentence List<br/>Clean text + SML tokens"]
    
    Input --> Validate
    Validate --> Convert
    Convert --> Parse
    Parse --> Filter
    Filter --> NLP
    NLP --> Output
    
    OCR["OCR Processing<br/>ocr2xhtml()<br/>pytesseract"]
    Convert -.->|"if PDF/image"| OCR
    OCR -.-> Convert
```

**Sources:** [lib/core.py:524-1067]()

---

## Format Validation and Conversion

### Supported Formats

The system accepts 20+ input formats through the `convert2epub()` function, which delegates to Calibre's `ebook-convert` utility:

| Format Category | Extensions | Notes |
|----------------|------------|-------|
| **eBook Formats** | `.epub`, `.mobi`, `.azw3`, `.fb2`, `.lrf`, `.prc`, `.rb`, `.snb`, `.tcr`, `.cbr`, `.cbz` | Native eBook formats |
| **Document Formats** | `.pdf`, `.txt`, `.rtf`, `.doc`, `.docx`, `.html`, `.odt` | Common document formats |
| **Image Formats** | `.png`, `.jpg`, `.jpeg`, `.tif`, `.tiff`, `.bmp` | Processed via OCR |

**Sources:** [README.md:105-106](), [lib/core.py:545-548]()

### Conversion Process Flow

```mermaid
sequenceDiagram
    participant App as "convert2epub()"
    participant Check as "check_programs()"
    participant Special as "Special Handlers"
    participant OCR as "ocr2xhtml()"
    participant Calibre as "ebook-convert"
    participant FS as "File System"
    
    App->>Check: Verify ebook-convert exists
    Check-->>App: Utility available
    App->>App: Check file size > 0
    App->>App: Validate file extension
    
    alt Input is TXT
        App->>Special: Process TXT
        Special->>Special: Replace \n\n with [pause]
        Special->>FS: Write modified TXT
    else Input is PDF
        App->>Special: Extract PDF pages
        loop For each page
            Special->>Special: Try get_text('xhtml')
            alt Text extraction fails
                Special->>OCR: ocr2xhtml(page_img)
                OCR-->>Special: XHTML content
            end
        end
        Special->>FS: Write combined XHTML
    else Input is Image
        App->>Special: Process image file
        loop For each frame
            Special->>OCR: ocr2xhtml(frame)
            OCR-->>Special: XHTML content
        end
        Special->>FS: Write XHTML
    end
    
    App->>Calibre: Execute ebook-convert
    Note over Calibre: --epub-version=3<br/>--chapter-mark=pagebreak<br/>--page-breaks-before h1-h5
    Calibre->>FS: Write EPUB file
    Calibre-->>App: Success/Failure
```

**Sources:** [lib/core.py:524-675]()

### Special Format Handling

#### TXT Files

```python
# Converts multiple newlines into TTS pause markers
text = text.replace('\r\n', '\n')
text = re.sub(r'\n{2,}', '.[pause]', text)
```

**Sources:** [lib/core.py:549-555]()

#### PDF Files

The PDF handler uses `fitz` (PyMuPDF) to extract content page by page:

1. **Text Extraction:** Attempts `page.get_text('xhtml')` for text-based PDFs
2. **OCR Fallback:** If text extraction yields empty results, renders page at 300 DPI and calls `ocr2xhtml()`
3. **Metadata Extraction:** Extracts title and author from PDF metadata
4. **XHTML Assembly:** Combines all page XHTML into a single document

**Sources:** [lib/core.py:556-600]()

#### Image Files

Image files (including multi-page TIFF) are processed frame-by-frame:

```python
for i, frame in enumerate(ImageSequence.Iterator(img)):
    frame = frame.convert('RGB')
    xhtml_content = ocr2xhtml(frame, session['language'])
    xhtml_pages.append(xhtml_content)
```

**Sources:** [lib/core.py:601-631]()

### Calibre Integration

The `convert2epub()` function invokes Calibre's `ebook-convert` with specific flags to ensure consistent EPUB structure:

| Flag | Purpose |
|------|---------|
| `--input-encoding=utf-8` | Ensure UTF-8 encoding |
| `--output-profile=generic_eink` | Optimize for generic readers |
| `--epub-version=3` | Use EPUB 3 standard |
| `--flow-size=0` | Disable flow splitting |
| `--chapter-mark=pagebreak` | Mark chapters with page breaks |
| `--page-breaks-before` | Break before h1-h5 headings |
| `--disable-font-rescaling` | Preserve original font sizes |
| `--pretty-print` | Format output XML |
| `--smarten-punctuation` | Convert quotes/dashes |

**Sources:** [lib/core.py:634-646]()

---

## OCR Processing

### OCR Architecture

When the system encounters image-based content (image files or image-based PDF pages), it uses the `ocr2xhtml()` function to extract text:

```mermaid
graph TB
    subgraph "ocr2xhtml() Function"
        Input["PIL.Image object"]
        Tesseract["pytesseract.image_to_data()"]
        Check{Model<br/>exists?}
        Download["Download traineddata<br/>from GitHub"]
        Parse["Parse OCR DataFrame"]
        Merge["Merge text blocks"]
        Detect["Detect headings"]
        Format["Format as XHTML"]
        Output["XHTML string"]
    end
    
    Input --> Tesseract
    Tesseract --> Check
    Check -->|No| Download
    Download --> Tesseract
    Check -->|Yes| Parse
    Parse --> Merge
    Merge --> Detect
    Detect --> Format
    Format --> Output
    
    Env["TESSDATA_PREFIX<br/>environment variable"]
    GitHub["github.com/tesseract-ocr/<br/>tessdata_best"]
    
    Download -.-> GitHub
    Download -.-> Env
```

**Sources:** [lib/core.py:405-501]()

### Tesseract Model Management

The system automatically downloads missing Tesseract trained models:

```python
tessdata_dir = os.environ['TESSDATA_PREFIX']
url = f'https://github.com/tesseract-ocr/tessdata_best/raw/main/{lang}.traineddata'
dest_path = os.path.join(tessdata_dir, f'{lang}.traineddata')
response = requests.get(url, timeout=15)
if response.status_code == 200:
    with open(dest_path, 'wb') as f:
        f.write(response.content)
```

**Sources:** [lib/core.py:416-430]()

### Text Block Processing

OCR results are processed to improve readability:

1. **Block Separation:** Blank lines inserted between `block_num` changes
2. **Line Merging:** Incomplete sentences merged based on ending punctuation and capitalization
3. **Heading Detection:** Lines identified as headings based on:
   - ALL CAPS with ≤8 words
   - Title Case with ≤5 words
   - First line after blank with ≤10 words

**Sources:** [lib/core.py:443-495]()

---

## EPUB Parsing and Metadata Extraction

### EPUB Structure Access

The system uses `ebooklib` to parse EPUB files and extract structured content:

```mermaid
graph LR
    subgraph "EPUB File Structure"
        EPUB["EPUB Container"]
        Meta["Metadata<br/>(DC tags)"]
        Spine["Spine<br/>(reading order)"]
        TOC["Table of Contents"]
        Items["Document Items<br/>(XHTML files)"]
        Images["Image Items"]
    end
    
    subgraph "Extraction Functions"
        GetTitle["get_ebook_title()"]
        GetCover["get_cover()"]
        GetChapters["get_chapters()"]
    end
    
    EPUB --> Meta
    EPUB --> Spine
    EPUB --> TOC
    EPUB --> Items
    EPUB --> Images
    
    Meta --> GetTitle
    Images --> GetCover
    TOC --> GetChapters
    Spine --> GetChapters
    Items --> GetChapters
```

**Sources:** [lib/core.py:677-819]()

### Metadata Extraction

#### Title Extraction

The `get_ebook_title()` function uses a fallback strategy:

1. **DC Metadata:** `epubBook.get_metadata('DC','title')`
2. **XHTML Title:** `<head><title>` in first document
3. **Image Alt Text:** `<img alt="...">` attribute (if not "cover")

**Sources:** [lib/core.py:677-695]()

#### Cover Extraction

The `get_cover()` function searches for cover images:

1. **Cover Items:** Items with type `ITEM_COVER`
2. **Named Images:** Image items containing "cover" in filename or ID
3. **Format Conversion:** Converts RGBA/P images to RGB and saves as JPEG

**Sources:** [lib/core.py:697-726]()

### Spine and Reading Order

The EPUB spine defines the reading order of documents:

```python
# Get spine item IDs (reading order)
spine_ids = [item[0] for item in epubBook.spine]

# Filter only spine documents
all_docs = [
    item for item in epubBook.get_items_of_type(ebooklib.ITEM_DOCUMENT)
    if item.id in spine_ids
]
```

**Sources:** [lib/core.py:762-768]()

---

## Chapter Extraction and NLP Processing

### Chapter Processing Flow

```mermaid
sequenceDiagram
    participant GC as "get_chapters()"
    participant TOC as "TOC Extraction"
    participant Stanza as "Stanza NLP<br/>(optional)"
    participant Loop as "Document Loop"
    participant FC as "filter_chapter()"
    participant Output as "chapters list"
    
    GC->>TOC: Extract epubBook.toc
    TOC->>TOC: Normalize TOC titles
    TOC-->>GC: toc_list
    
    GC->>GC: Get spine document IDs
    GC->>GC: Filter ITEM_DOCUMENT items
    
    alt Language supports Stanza
        GC->>Stanza: Load stanza.Pipeline()
        Note over Stanza: processors='tokenize,ner,mwt'<br/>use_gpu based on device
        Stanza-->>GC: stanza_nlp object
    end
    
    GC->>GC: Check num2words compatibility
    
    loop For each document
        GC->>FC: filter_chapter(doc, stanza_nlp)
        FC->>FC: Parse HTML recursively
        FC->>FC: Normalize text
        FC->>FC: Split into sentences
        FC-->>GC: sentences_list
        GC->>Output: Append sentences_list
    end
    
    GC-->>Output: Return chapters
```

**Sources:** [lib/core.py:728-819]()

### Stanza NLP Integration

For supported languages, the system optionally loads Stanza for better sentence segmentation:

```python
if session['language'] in year_to_decades_languages:
    use_gpu = True if (
        (session['device'] == devices['CUDA']['proc'] and not devices['JETSON']['found']) or
        (session['device'] == devices['ROCM']['proc'] and devices['ROCM']['found']) or
        (session['device'] == devices['XPU']['proc'] and devices['XPU']['found'])
    ) else False
    
    stanza_nlp = stanza.Pipeline(
        session['language_iso1'], 
        processors='tokenize,ner,mwt', 
        use_gpu=use_gpu, 
        download_method=DownloadMethod.REUSE_RESOURCES,
        dir=os.getenv('STANZA_RESOURCES_DIR')
    )
```

**Stanza provides:**
- **Tokenization:** Better word boundary detection
- **Named Entity Recognition (NER):** Preserves proper nouns
- **Multi-Word Tokenization (MWT):** Handles contractions and compounds

**Sources:** [lib/core.py:776-802]()

---

## Content Filtering and HTML Parsing

### Recursive HTML Parser

The `filter_chapter()` function processes HTML content through a nested helper function `_tuple_row()`:

```mermaid
graph TB
    subgraph "_tuple_row() Recursive Parser"
        Start["Parse node"]
        CheckType{Node<br/>type?}
        NavStr["NavigableString"]
        Tag["Tag element"]
        
        CheckTag{Tag<br/>name?}
        Heading["Heading<br/>(h1-h6)"]
        Table["Table element"]
        ProcessTag["Processing tags<br/>(p, div, span, etc.)"]
        
        Yield["yield tuple<br/>(type, content)"]
        Recurse["Recurse into<br/>children"]
    end
    
    Start --> CheckType
    CheckType -->|NavigableString| NavStr
    CheckType -->|Tag| Tag
    
    NavStr --> Yield
    
    Tag --> CheckTag
    CheckTag --> Heading
    CheckTag --> Table
    CheckTag --> ProcessTag
    
    Heading --> Yield
    Table --> Yield
    ProcessTag --> Recurse
    Recurse --> Yield
```

**Sources:** [lib/core.py:823-867]()

### Tag Categories

The parser categorizes HTML tags into three groups:

| Category | Tags | Purpose |
|----------|------|---------|
| **Heading Tags** | `h1`, `h2`, `h3`, `h4`, `h5`, `h6` | Chapter/section titles |
| **Break Tags** | `p`, `div`, `li`, `td`, `th`, `blockquote`, `pre` | Insert breaks between blocks |
| **Processing Tags** | `p`, `div`, `span`, `a`, `em`, `strong`, `i`, `b`, `u`, `li`, `td`, `th`, `blockquote`, `pre` | Content to extract |

**Sources:** [lib/core.py:838-866]()

### Text Normalization

The `normalize_text()` function cleans and prepares text for TTS:

```mermaid
graph LR
    Input["Raw HTML text"]
    Strip["Strip whitespace"]
    Decode["HTML entity decode"]
    Unicode["Unicode normalization<br/>(NFKC)"]
    Clean["Remove control chars"]
    Regex["Language-specific<br/>regex patterns"]
    NoSpace["Remove zero-width<br/>characters"]
    Phonemize["Phonemizer<br/>(optional)"]
    Output["Normalized text"]
    
    Input --> Strip
    Strip --> Decode
    Decode --> Unicode
    Unicode --> Clean
    Clean --> Regex
    Regex --> NoSpace
    NoSpace --> Phonemize
    Phonemize --> Output
```

The function applies language-specific transformations:

- **Whitespace normalization:** Multiple spaces → single space
- **Special character handling:** Removes zero-width joiners/spaces
- **Language-specific patterns:** From `language_patterns` dictionary
- **Phonemizer integration:** For languages with complex orthography

**Sources:** [lib/core.py:1069-1286]()

---

## Sentence Extraction and SML Token Insertion

### Sentence Splitting Strategy

The system uses a multi-stage approach to split text into sentences:

```mermaid
graph TB
    subgraph "Sentence Splitting Logic"
        Input["Paragraph text"]
        
        CheckStanza{Stanza<br/>available?}
        StanzaSplit["Stanza sentence<br/>segmentation"]
        RegexSplit["Regex-based<br/>splitting"]
        
        CheckLang{Language<br/>type?}
        CJK["CJK splitter<br/>(Chinese, Japanese, Korean)"]
        Western["Western splitter<br/>(spaces between words)"]
        
        Num2Words["num2words<br/>conversion"]
        CleanPunc["Remove unsupported<br/>punctuation"]
        AddSML["Insert SML tokens<br/>(breaks, pauses)"]
        
        Output["Sentence list"]
    end
    
    Input --> CheckStanza
    CheckStanza -->|Yes| StanzaSplit
    CheckStanza -->|No| CheckLang
    
    CheckLang --> CJK
    CheckLang --> Western
    
    StanzaSplit --> Num2Words
    RegexSplit --> Num2Words
    CJK --> Num2Words
    Western --> Num2Words
    
    Num2Words --> CleanPunc
    CleanPunc --> AddSML
    AddSML --> Output
```

**Sources:** [lib/core.py:953-1045]()

### SML (Speech Markup Language) Tokens

The system inserts custom SML tokens to control TTS behavior:

| Token | Format | Purpose |
|-------|--------|---------|
| **Break** | `<BREAK>` | Short pause (0.3-0.6s) between sentences |
| **Pause** | `<PAUSE>` or `[pause]` or `###` | Longer pause (1.0-1.6s) |
| **Voice Switch** | `<VOICE path="/path/to/voice.wav">` | Change voice mid-text |

These tokens are later interpreted by the TTS engines during audio generation.

**Sources:** [lib/core.py:858-867](), [lib/classes/tts_engines/common/utils.py:411-441]()

### Number-to-Words Conversion

For compatible languages, numeric values are converted to words:

```python
if is_num2words_compat:
    for match in re.finditer(r'\d+', text):
        number_str = match.group()
        try:
            words = num2words(int(number_str), lang=session['language_iso1'])
            text = text.replace(number_str, words, 1)
        except Exception:
            pass  # Keep original number if conversion fails
```

**Supported languages:** 28 languages including English, Spanish, French, German, etc.

**Sources:** [lib/core.py:1012-1025]()

---

## Pipeline Data Flow Summary

```mermaid
graph TB
    subgraph "Input Stage"
        File["User uploads file"]
        Validate["Format validation"]
    end
    
    subgraph "Conversion Stage"
        Convert["convert2epub()"]
        OCR["ocr2xhtml()<br/>(if needed)"]
        Calibre["ebook-convert"]
    end
    
    subgraph "Parsing Stage"
        EPUBRead["epub.read_epub()"]
        GetMeta["Extract metadata"]
        GetChapters["get_chapters()"]
    end
    
    subgraph "Processing Stage"
        FilterLoop["Loop: filter_chapter()"]
        HTMLParse["_tuple_row()<br/>recursive parser"]
        Normalize["normalize_text()"]
        SentenceSplit["Sentence splitting"]
    end
    
    subgraph "Output Stage"
        Num2Words["num2words conversion"]
        SMLInsert["SML token insertion"]
        Final["Final sentence list"]
    end
    
    File --> Validate
    Validate --> Convert
    Convert --> OCR
    Convert --> Calibre
    OCR --> Calibre
    Calibre --> EPUBRead
    
    EPUBRead --> GetMeta
    EPUBRead --> GetChapters
    GetChapters --> FilterLoop
    FilterLoop --> HTMLParse
    HTMLParse --> Normalize
    Normalize --> SentenceSplit
    
    SentenceSplit --> Num2Words
    Num2Words --> SMLInsert
    SMLInsert --> Final
    
    Final -.-> TTS["TTS Synthesis<br/>(see page 2.6)"]
```

**Sources:** [lib/core.py:524-1067]()

---

## Key Functions Reference

| Function | Location | Purpose |
|----------|----------|---------|
| `prepare_dirs()` | [lib/core.py:226-248]() | Creates session directories |
| `check_programs()` | [lib/core.py:250-268]() | Validates external dependencies |
| `convert2epub()` | [lib/core.py:524-675]() | Converts input to EPUB format |
| `ocr2xhtml()` | [lib/core.py:405-501]() | Performs OCR on images |
| `get_ebook_title()` | [lib/core.py:677-695]() | Extracts book title |
| `get_cover()` | [lib/core.py:697-726]() | Extracts cover image |
| `get_chapters()` | [lib/core.py:728-819]() | Extracts all chapters |
| `filter_chapter()` | [lib/core.py:821-1067]() | Processes single chapter HTML |
| `normalize_text()` | [lib/core.py:1069-1286]() | Cleans and normalizes text |

**Sources:** [lib/core.py:1-1286]()

---

## Dependencies

The eBook processing pipeline relies on the following external libraries:

| Library | Purpose | Key Usage |
|---------|---------|-----------|
| **ebooklib** | EPUB parsing | Reading EPUB structure, metadata, content |
| **Calibre** | Format conversion | `ebook-convert` utility for format conversion |
| **pytesseract** | OCR | Text extraction from images |
| **fitz (PyMuPDF)** | PDF processing | PDF text extraction and rendering |
| **BeautifulSoup4** | HTML parsing | Parsing XHTML content from EPUB |
| **stanza** | NLP processing | Sentence segmentation, tokenization, NER |
| **num2words** | Number conversion | Converting digits to words |
| **Pillow (PIL)** | Image processing | Image loading and manipulation |

**Sources:** [lib/core.py:8-39](), [README.md:494-496]()

---

# Page: Audio Generation and Processing

# Audio Generation and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/classes/argos_translator.py
- lib/classes/background_detector.py
- lib/classes/redirect_console.py
- lib/classes/subprocess_pipe.py
- lib/classes/tts_engines/bark.py
- lib/classes/tts_engines/common/audio.py
- lib/classes/tts_engines/common/utils.py
- lib/classes/tts_engines/fairseq.py
- lib/classes/tts_engines/tacotron.py
- lib/classes/tts_engines/vits.py
- lib/classes/tts_engines/xtts.py
- lib/classes/tts_engines/yourtts.py
- lib/classes/voice_extractor.py
- lib/classes/vram_detector.py
- lib/core.py
- models/.gitkeep
- tools/normalize_wav_file.py
- tools/normalize_wav_folder.py

</details>



This page documents the complete audio generation and processing pipeline, from text-to-speech synthesis to final audiobook assembly. It covers the TTS synthesis loop, audio filtering with FFmpeg, voice conversion for certain engines, segment concatenation, VTT subtitle generation, and metadata injection.

For information about text extraction and sentence preparation, see [eBook Processing Pipeline](#2.5). For details on TTS engine architecture and selection, see [Text-to-Speech Engines](#2.4). For voice cloning and preparation, see [Voice Cloning and Extraction](#4.1).

---

## TTS Synthesis Loop

The core audio generation process operates as a sentence-by-sentence loop coordinated by `convert_sentence2audio()` in [lib/core.py](). Each sentence is passed to the selected TTS engine, which generates audio segments that are saved as individual WAV files in the `sentences_dir`.

**Synthesis Flow:**

```mermaid
graph TB
    Start["convert_sentence2audio()<br/>[lib/core.py:1840-1950]"]
    LoadEngine["Load TTS Engine<br/>TTSManager.convert()"]
    EngineConvert["Engine.convert()<br/>sentence_index, sentence"]
    
    subgraph "Per-Sentence Processing"
        SplitSML["Split on SML Patterns<br/>default_sml_pattern<br/>[xtts.py:68]"]
        LoopParts["For each part"]
        CheckSML{"Is SML<br/>Markup?"}
        ProcessSML["_convert_sml()<br/>Handle breaks/pauses/voice<br/>[utils.py:411-441]"]
        ProcessText["TTS Inference<br/>Generate audio_part"]
        ValidateAudio["is_audio_data_valid()<br/>[audio.py:110-122]"]
        TensorConv["_tensor_type()<br/>Convert to Tensor<br/>[utils.py:359-367]"]
        TrimAudio["trim_audio()<br/>Remove silence at edges<br/>[audio.py:36-57]"]
        AppendSegment["Append to<br/>audio_segments[]"]
        AddBreak["Add silence break<br/>0.3-0.6s random"]
    end
    
    ConcatSeg["torch.cat(audio_segments)<br/>[xtts.py:159]"]
    SaveFile["torchaudio.save()<br/>sentences_dir/N.wav"]
    
    Start --> LoadEngine
    LoadEngine --> EngineConvert
    EngineConvert --> SplitSML
    SplitSML --> LoopParts
    LoopParts --> CheckSML
    CheckSML -->|Yes| ProcessSML
    CheckSML -->|No| ProcessText
    ProcessSML --> LoopParts
    ProcessText --> ValidateAudio
    ValidateAudio --> TensorConv
    TensorConv --> TrimAudio
    TrimAudio --> AppendSegment
    AppendSegment --> AddBreak
    AddBreak --> LoopParts
    LoopParts -->|Done| ConcatSeg
    ConcatSeg --> SaveFile
```

**Sources:** [lib/core.py:1840-1950](), [lib/classes/tts_engines/xtts.py:63-176](), [lib/classes/tts_engines/common/utils.py:411-441](), [lib/classes/tts_engines/common/audio.py:36-122]()

### SML Markup Processing

The system supports custom Speech Markup Language (SML) tags embedded in text to control audio generation. These are processed by `_convert_sml()` before TTS inference.

| SML Tag | Pattern | Effect | Implementation |
|---------|---------|--------|----------------|
| `[break]` | Exact match | Insert 0.3-0.6s random silence | [utils.py:422-426]() |
| `[pause]` or `[pause=N]` | With optional duration | Insert N seconds silence (default 1.0-1.6s) | [utils.py:427-432]() |
| `[voice=/path/to/file.wav]` | Voice file path | Switch to different voice | [utils.py:433-440]() |

The SML pattern matching uses `default_sml_pattern` defined in configuration, and all SML tags are stripped from text before VTT subtitle generation.

**Sources:** [lib/classes/tts_engines/common/utils.py:411-441](), [lib/conf.py:TTS_SML]()

---

## Engine-Specific Audio Processing

Each TTS engine implements the `convert(sentence_index: int, sentence: str) -> bool` interface but with engine-specific processing requirements.

### XTTSv2 and YourTTS (Direct Inference)

These engines generate audio directly from text with voice embeddings:

```mermaid
graph LR
    Text["Input Text"]
    Voice["Voice Path or<br/>Built-in Speaker"]
    GetLatents["get_conditioning_latents()<br/>[xtts.py:93]"]
    Latents["gpt_cond_latent<br/>speaker_embedding"]
    Params["Fine-tuned Params<br/>temperature, speed,<br/>num_beams, etc."]
    Inference["engine.inference()<br/>or engine.tts()"]
    Audio["Audio Tensor"]
    
    Text --> Inference
    Voice --> GetLatents
    GetLatents --> Latents
    Latents --> Inference
    Params --> Inference
    Inference --> Audio
```

**Sources:** [lib/classes/tts_engines/xtts.py:63-176](), [lib/classes/tts_engines/yourtts.py:52-142]()

### TACOTRON2, FAIRSEQ, VITS (Two-Stage with Voice Conversion)

These engines require a two-stage process: base TTS synthesis followed by voice conversion when using custom voices:

```mermaid
graph TB
    Text["Input Text"]
    Stage1["Stage 1: Base TTS<br/>engine.tts_to_file()"]
    TmpWAV["tmp_in_wav"]
    
    subgraph "Gender Adaptation"
        DetectGender["detect_gender()<br/>Source vs Target<br/>[audio.py:10-34]"]
        CalcSemi["Calculate semitones<br/>±4 if mismatch"]
        PitchShift["sox pitch shift<br/>[tacotron.py:147-157]"]
    end
    
    Stage2["Stage 2: Voice Conversion<br/>engine_zs.voice_conversion()"]
    Resample["_resample_wav()<br/>Match VC samplerate<br/>[utils.py:377-394]"]
    AudioOut["Audio Tensor"]
    
    Text --> Stage1
    Stage1 --> TmpWAV
    TmpWAV --> DetectGender
    DetectGender --> CalcSemi
    CalcSemi --> PitchShift
    PitchShift --> Resample
    Resample --> Stage2
    Stage2 --> AudioOut
```

**Gender Detection:** The `detect_gender()` function uses FFT to analyze the dominant frequency in the 75-300 Hz range. Frequencies above 135 Hz indicate female voice, below indicates male. If genders mismatch between the built-in voice and custom voice, the pitch is shifted by ±4 semitones using SoX.

**Sources:** [lib/classes/tts_engines/tacotron.py:80-242](), [lib/classes/tts_engines/fairseq.py:55-214](), [lib/classes/tts_engines/vits.py:63-226](), [lib/classes/tts_engines/common/audio.py:10-34]()

### BARK (NPZ Voice File Generation)

BARK uses a unique `.pth` voice file format stored in engine-specific directories. When using custom voices, the system attempts to generate these files automatically.

**Sources:** [lib/classes/tts_engines/bark.py:125-253]()

---

## Audio Filtering Pipeline

All generated audio undergoes normalization using FFmpeg with a complex filter chain. This is implemented in `normalize_audio()` and used throughout voice extraction and final assembly.

### FFmpeg Filter Chain

```mermaid
graph LR
    Input["Input WAV"]
    Gate["agate<br/>threshold=-25dB<br/>ratio=1.4"]
    Denoise["afftdn<br/>nf=-70"]
    Compress["acompressor<br/>threshold=-20dB<br/>ratio=2"]
    Loudnorm["loudnorm<br/>I=-14:TP=-3<br/>LRA=7"]
    EQ1["equalizer<br/>f=150:g=1"]
    EQ2["equalizer<br/>f=250:g=-3"]
    EQ3["equalizer<br/>f=3000:g=2"]
    EQ4["equalizer<br/>f=5500:g=-4"]
    EQ5["equalizer<br/>f=9000:g=-2"]
    HP["highpass<br/>f=63Hz"]
    Output["Output WAV<br/>24kHz"]
    
    Input --> Gate
    Gate --> Denoise
    Denoise --> Compress
    Compress --> Loudnorm
    Loudnorm --> EQ1
    EQ1 --> EQ2
    EQ2 --> EQ3
    EQ3 --> EQ4
    EQ4 --> EQ5
    EQ5 --> HP
    HP --> Output
```

**Filter Breakdown:**

| Filter | Purpose | Parameters |
|--------|---------|------------|
| `agate` | Noise gate to remove background | threshold=-25dB, ratio=1.4, attack=10, release=250 |
| `afftdn` | FFT-based noise reduction | nf=-70 (noise floor) |
| `acompressor` | Dynamic range compression | threshold=-20dB, ratio=2, makeup=1dB |
| `loudnorm` | EBU R128 loudness normalization | I=-14 LUFS, TP=-3dB, LRA=7 |
| `equalizer` (5x) | Frequency shaping | Boost mids, cut muddy/harsh frequencies |
| `highpass` | Remove DC offset and rumble | 63Hz cutoff |

The entire filter chain is defined as a single `-filter_complex` string and executed via `SubprocessPipe` with progress tracking.

**Sources:** [lib/classes/tts_engines/common/audio.py:82-108](), [lib/classes/voice_extractor.py:228-280](), [lib/classes/subprocess_pipe.py:39-117]()

### SubprocessPipe Progress Tracking

`SubprocessPipe` wraps FFmpeg execution with real-time progress monitoring by parsing the `progress` output format:

```mermaid
graph TB
    Init["SubprocessPipe.__init__<br/>[subprocess_pipe.py:6-17]"]
    Popen["subprocess.Popen<br/>stderr=PIPE"]
    Parse["Parse stderr<br/>time_pattern:<br/>out_time_ms=(\\d+)"]
    CalcPercent["percent = (current_time /<br/>total_duration) * 100"]
    Emit["_emit_progress()<br/>Update GUI or stdout"]
    Complete["_on_complete()<br/>Return True/False"]
    
    Init --> Popen
    Popen --> Parse
    Parse --> CalcPercent
    CalcPercent --> Emit
    Emit --> Parse
    Parse -->|progress=end| Complete
```

**Sources:** [lib/classes/subprocess_pipe.py:1-126]()

---

## Voice Conversion for Cloning

Engines that don't natively support voice cloning (TACOTRON2, FAIRSEQ, VITS) use the `freevc24` zero-shot voice conversion model loaded by `_load_engine_zs()`.

### Voice Conversion Process

**Code Flow:**

1. **Load VC Engine:** `_load_engine_zs()` loads the `freevc24` model from `default_vc_model` [utils.py:224-238]()
2. **Gender Detection:** Compare source and target voices using FFT [audio.py:10-34]()
3. **Pitch Adjustment:** Apply SoX pitch shift if genders mismatch [tacotron.py:145-163]()
4. **Resample:** Both source and target are resampled to VC model's expected samplerate (16kHz typically) [utils.py:377-394]()
5. **Voice Conversion:** `engine_zs.voice_conversion(source_wav, target_wav)` [tacotron.py:170-175]()
6. **Return Tensor:** Audio tensor is returned for further processing

**Resampler Cache:** The `_get_resampler()` method maintains a cache of `torchaudio.transforms.Resample` objects keyed by `(orig_sr, target_sr)` to avoid recreating resamplers.

**Sources:** [lib/classes/tts_engines/common/utils.py:224-238,369-394](), [lib/classes/tts_engines/tacotron.py:80-242]()

---

## Segment Concatenation and Trimming

After TTS inference, each sentence part is processed into a PyTorch tensor and trimmed before being added to `audio_segments[]`.

### Trim Audio Function

```mermaid
graph TB
    Input["Audio Tensor<br/>(1D mono)"]
    Abs["audio_data.abs()"]
    Threshold["Find indices where<br/>abs > silence_threshold<br/>(default 0.003)"]
    Calc["start = first_index - buffer<br/>end = last_index + buffer<br/>(buffer = 0.005s)"]
    Slice["Return audio_data[start:end]"]
    
    Input --> Abs
    Abs --> Threshold
    Threshold --> Calc
    Calc --> Slice
```

**Trimming Parameters by Engine:**

| Engine | Silence Threshold | Buffer | Purpose |
|--------|------------------|--------|---------|
| XTTSv2 | 0.001 | 0.006s | Aggressive trimming for clear speech [xtts.py:80,142]() |
| BARK | 0.001 | 0.002s | Minimal buffer for character sound effects [bark.py:142,219]() |
| YourTTS | 0.001 | 0.002s | Standard trimming [yourtts.py:70,107]() |
| TACOTRON2 | 0.001 | 0.004s | Moderate trimming [tacotron.py:97,208]() |
| FAIRSEQ | 0.001 | 0.002s | Standard trimming [fairseq.py:72,180]() |
| VITS | 0.001 | 0.004s | Moderate trimming [vits.py:80,192]() |

After trimming, if the sentence part doesn't end with an alphanumeric character, a random silence break (0.3-0.6s) is appended.

**Sources:** [lib/classes/tts_engines/common/audio.py:36-57](), [lib/classes/tts_engines/xtts.py:140-147](), [lib/classes/tts_engines/bark.py:217-224]()

---

## VTT Subtitle Generation

After all sentences are synthesized, `_build_vtt_file()` generates WebVTT subtitles synchronized to the audio timeline.

### VTT Creation Process

```mermaid
graph TB
    Start["_build_vtt_file()<br/>[utils.py:448-498]"]
    GlobFiles["Glob sentences_dir/*.wav<br/>Sort by numeric stem"]
    Validate["Validate indices<br/>Check for missing files"]
    
    subgraph "For Each Audio File"
        GetDuration["get_audio_duration()<br/>[audio.py:59-80]"]
        CalcTime["start_time = total<br/>end_time = total + duration<br/>total += duration"]
        Format["_format_timestamp()<br/>HH:MM:SS.mmm<br/>[utils.py:443-446]"]
        StripSML["Strip SML from sentence<br/>default_sml_pattern.sub()"]
        CreateBlock["Create VTT block:<br/>start --> end<br/>text"]
    end
    
    WriteFile["Write WEBVTT header<br/>Write all blocks"]
    
    Start --> GlobFiles
    GlobFiles --> Validate
    Validate --> GetDuration
    GetDuration --> CalcTime
    CalcTime --> Format
    Format --> StripSML
    StripSML --> CreateBlock
    CreateBlock --> GetDuration
    GetDuration -->|Done| WriteFile
```

**VTT Format Example:**

```
WEBVTT

00:00:00.000 --> 00:00:03.245
This is the first sentence of the audiobook.

00:00:03.245 --> 00:00:07.891
This is the second sentence, synchronized to audio.
```

The system validates that:
1. Audio file count matches sentence count
2. All indices are sequential (no gaps)
3. Each audio file has a corresponding sentence

**Sources:** [lib/classes/tts_engines/common/utils.py:448-498](), [lib/classes/tts_engines/common/audio.py:59-80]()

---

## Chapter Assembly and Final Audiobook

The final audiobook is assembled by `combine_sentences_multiprocessing()` and related functions in [lib/core.py]().

### Assembly Pipeline

```mermaid
graph TB
    Start["combine_sentences_multiprocessing()<br/>[core.py:2100-2300]"]
    
    subgraph "Process Each Chapter"
        CombineChap["combine_chapters()<br/>Concatenate chapter WAVs"]
        FFmpegConcat["FFmpeg concat demuxer"]
        ChapterWAV["chapter_N.wav"]
    end
    
    subgraph "Create Final Audiobook"
        GetCover["Get cover image<br/>[core.py:697-726]"]
        PrepMeta["Prepare metadata<br/>title, author, etc."]
        FFmpegMerge["FFmpeg with metadata<br/>-i chapters -i cover<br/>-c copy -map 0 -map 1"]
        AddChapters["Add chapter markers<br/>FFMETADATAFILE"]
        OutputFormat["Output format:<br/>M4B/MP3/WAV"]
    end
    
    VTTGen["create_vtt()<br/>Generate subtitles"]
    
    Start --> CombineChap
    CombineChap --> FFmpegConcat
    FFmpegConcat --> ChapterWAV
    ChapterWAV --> GetCover
    GetCover --> PrepMeta
    PrepMeta --> FFmpegMerge
    FFmpegMerge --> AddChapters
    AddChapters --> OutputFormat
    OutputFormat --> VTTGen
```

### FFmpeg Metadata and Chapter Markers

The system creates an `FFMETADATAFILE` containing chapter information:

```ini
;FFMETADATA1
title=Book Title
artist=Author Name
album=Audiobook
date=2024

[CHAPTER]
TIMEBASE=1/1000
START=0
END=12345
title=Chapter 1

[CHAPTER]
TIMEBASE=1/1000
START=12345
END=45678
title=Chapter 2
```

This metadata is then embedded into the final M4B or MP3 file using FFmpeg's `-i metadata_file -map_metadata 1` options.

**Channel Conversion:** If `output_channel` is set to `stereo`, FFmpeg converts mono audio using the `-ac 2` flag. For mono output, `-ac 1` is used.

**Sources:** [lib/core.py:2100-2500]()

---

## Memory Management and GPU Optimization

Throughout audio processing, the system employs several memory management strategies:

### Memory Cleanup

```mermaid
graph LR
    GenAudio["Generate Audio<br/>Segment"]
    DelTensor["del tensor<br/>Explicit deletion"]
    Cleanup["_cleanup_memory()<br/>[utils.py:20-25]"]
    GC["gc.collect()"]
    CUDA["torch.cuda.empty_cache()<br/>ipc_collect()<br/>synchronize()"]
    
    GenAudio --> DelTensor
    DelTensor --> Cleanup
    Cleanup --> GC
    GC --> CUDA
```

**Key Functions:**

- `_cleanup_memory()`: Called before/after model loading and after each sentence [utils.py:20-25]()
- Explicit tensor deletion: `del audio_tensor` after processing [xtts.py:161]()
- Engine movement: `engine.to(device)` before inference, `engine.to('cpu')` after [xtts.py:114,135]()

### GPU Policy and Precision

The `_apply_gpu_policy()` method determines the optimal compute strategy based on available VRAM and hardware:

| VRAM Available | Device Type | Precision | TF32 | Benchmark |
|----------------|-------------|-----------|------|-----------|
| > 4 GB | CUDA (non-Jetson) | bfloat16 or float16 | Yes (Ampere+) | Yes |
| > 4 GB | CUDA (Jetson) | float16 | No | No |
| > 4 GB | ROCm | float16 | No | No |
| > 4 GB | XPU | bfloat16 | N/A | N/A |
| > 4 GB | MPS | bfloat16 or float16 | N/A | N/A |
| ≤ 4 GB | Any | float16 | No | No |
| Any | CPU | float32 | N/A | N/A |

**Quality Mode Effects:**
- `torch.set_float32_matmul_precision("high" vs "medium")`
- `torch.cuda.set_per_process_memory_fraction(0.95 vs 0.70)`
- `torch.backends.cudnn.benchmark = True` when quality mode enabled

**Sources:** [lib/classes/tts_engines/common/utils.py:56-161](), [lib/classes/vram_detector.py:49-206]()

---

## Audio Data Validation

All audio processing includes validation via `is_audio_data_valid()` to prevent propagation of empty or invalid audio:

```python
def is_audio_data_valid(audio_data: Any) -> bool:
    if audio_data is None:
        return False
    if isinstance(audio_data, torch.Tensor):
        return audio_data.numel() > 0
    if isinstance(audio_data, (list, tuple)):
        return len(audio_data) > 0
    if isinstance(audio_data, np.ndarray):
        return audio_data.size > 0
    return False
```

This check is performed after every TTS inference operation before further processing.

**Sources:** [lib/classes/tts_engines/common/audio.py:110-122](), [lib/classes/tts_engines/xtts.py:137]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_manager.py
- lib/conf.py

</details>



The ebook2audiobook system provides two primary user interfaces for converting ebooks to audiobooks: a **Command-Line Interface (CLI)** for automated and batch processing, and a **Web Interface** built with Gradio for interactive, visual operation. Both interfaces interact with the same core conversion pipeline but differ in their interaction patterns, input methods, and progress reporting mechanisms.

This page covers the architecture and usage of both interfaces. For information about the underlying conversion process, see [eBook Processing Pipeline](#2.5). For details on deployment and environment setup that affects interface availability, see [Deployment Options](#5).

## Interface Architecture and Mode Selection

The application entry point in `app.py` determines which interface to activate based on command-line arguments. The system supports three execution modes: **Native** (direct Python execution on host OS), **Full Docker** (containerized execution), and can operate in either **GUI** or **Headless** mode within those environments.

### Mode Selection Flow

```mermaid
flowchart TD
    Start["User Execution"]
    EntryCheck{"Entry Method"}
    
    Start --> EntryCheck
    
    EntryCheck -->|"ebook2audiobook.sh/cmd"| ShellScript["Platform Shell Script<br/>ebook2audiobook.sh (Linux/Mac)<br/>ebook2audiobook.cmd (Windows)"]
    EntryCheck -->|"python app.py"| DirectPython["Direct Python Execution<br/>app.py:main()"]
    EntryCheck -->|"docker run"| DockerExec["Docker Container<br/>Passes args to app.py"]
    
    ShellScript --> AppMain["app.py:main()<br/>line 82-354"]
    DirectPython --> AppMain
    DockerExec --> AppMain
    
    AppMain --> ParseArgs["argparse.ArgumentParser<br/>app.py:84-198"]
    
    ParseArgs --> CheckHeadless{"--headless flag?"}
    
    CheckHeadless -->|"No"| GUIMode["GUI Mode<br/>is_gui_process=True<br/>line 316"]
    CheckHeadless -->|"Yes"| HeadlessMode["Headless Mode<br/>is_gui_process=False<br/>line 243"]
    
    GUIMode --> CheckShare{"--share flag?"}
    CheckShare -->|"Yes"| PublicLink["Gradio Public Link<br/>share=True<br/>line 332"]
    CheckShare -->|"No"| LocalLink["Local Interface<br/>share=False<br/>localhost:7860"]
    
    PublicLink --> BuildGradio["lib.gradio.build_interface()<br/>line 322"]
    LocalLink --> BuildGradio
    
    BuildGradio --> LaunchGradio["app.queue().launch()<br/>line 325-334"]
    
    HeadlessMode --> CheckEbookArg{"Input Type"}
    
    CheckEbookArg -->|"--ebook path"| SingleFile["Single File Processing<br/>convert_ebook(args)<br/>line 306"]
    CheckEbookArg -->|"--ebooks_dir path"| BatchFiles["Batch Processing<br/>convert_ebook_batch(args)<br/>line 295"]
    
    SingleFile --> CoreConversion["lib.core Conversion Pipeline"]
    BatchFiles --> CoreConversion
    
    style AppMain fill:#fff3cd
    style BuildGradio fill:#d1ecf1
    style CoreConversion fill:#d4edda
```

**Sources:** [app.py:82-354](), [README.md:183-366]()

### Entry Point Resolution

The system provides three platform-specific entry points that all converge on `app.py:main()`:

| Entry Method | Platform | Script Location | Mode Support |
|-------------|----------|-----------------|--------------|
| Shell Script | Linux/macOS | `ebook2audiobook.sh` | Native: GUI + Headless |
| Batch Script | Windows | `ebook2audiobook.cmd` | Native: GUI + Headless |
| Direct Python | All | `python app.py` | Native: GUI + Headless |
| Docker | All | `docker run ... ebook2audiobook:*` | Docker: GUI + Headless |

The `--script_mode` argument (hidden from users) distinguishes between `NATIVE` and `FULL_DOCKER` execution contexts. In native mode, hardware detection and PyTorch installation occur automatically [app.py:228-236](). In Docker mode, the environment is pre-configured during image build.

**Port Conflict Detection:** Before launching the GUI, the system checks if port 7860 is already in use using `is_port_in_use()` [app.py:58-60](). If occupied, execution terminates with an error [app.py:216-219](), preventing multiple interface instances from conflicting.

**Sources:** [app.py:27-60](), [app.py:208-236](), [README.md:145-177]()

## Command-Line Interface (Headless Mode)

The headless CLI enables scriptable, non-interactive conversion of ebooks to audiobooks. It operates without a graphical interface and is designed for automation, batch processing, and server deployments.

### Activation and Core Arguments

Headless mode is activated by the `--headless` flag [app.py:157](). Once activated, the system requires either `--ebook` for single-file conversion or `--ebooks_dir` for batch processing, but not both [app.py:269-273]().

```mermaid
flowchart LR
    subgraph "Required Arguments"
        Headless["--headless<br/>Activates CLI mode"]
        EbookPath["--ebook PATH<br/>Single file input"]
        EbooksDir["--ebooks_dir PATH<br/>Batch directory input"]
    end
    
    subgraph "Optional Core Arguments"
        Language["--language CODE<br/>ISO-639-1/3 code<br/>default: eng"]
        Voice["--voice PATH<br/>Voice cloning file<br/>default: builtin"]
        Device["--device TYPE<br/>CPU|CUDA|MPS|ROCM|XPU<br/>default: CPU"]
        Engine["--tts_engine NAME<br/>XTTSv2|BARK|VITS|etc<br/>default: language-dependent"]
    end
    
    subgraph "Optional Model Arguments"
        CustomModel["--custom_model PATH<br/>Custom model ZIP"]
        FineTuned["--fine_tuned NAME<br/>Preset model name"]
    end
    
    subgraph "Optional Output Arguments"
        OutputFormat["--output_format EXT<br/>m4b|mp3|wav|etc<br/>default: m4b"]
        OutputChannel["--output_channel TYPE<br/>mono|stereo<br/>default: mono"]
        OutputDir["--output_dir PATH<br/>Output directory<br/>default: audiobooks/cli"]
    end
    
    Headless --> EbookPath
    Headless --> EbooksDir
    
    EbookPath --> Language
    EbooksDir --> Language
    
    Language --> Voice
    Voice --> Device
    Device --> Engine
    
    Engine --> CustomModel
    Engine --> FineTuned
    
    CustomModel --> OutputFormat
    FineTuned --> OutputFormat
    OutputFormat --> OutputChannel
    OutputChannel --> OutputDir
```

**Sources:** [app.py:156-196](), [README.md:232-314]()

### Argument Processing and Validation

When headless mode is activated, `app.py` performs extensive argument validation and transformation [app.py:242-314]():

1. **Mode Flags:** Sets `is_gui_process=False` and `chapters_preview=False` [app.py:243-244]()
2. **Path Resolution:** Converts relative paths to absolute paths for `--ebook`, `--voice`, `--custom_model`, and `--ebooks_dir` [app.py:274-289]()
3. **Device Mapping:** Translates device strings to internal processor names via `devices` dictionary [app.py:247]()
4. **Engine Resolution:** Maps engine names from both keys and values of `TTS_ENGINES` [app.py:248]()
5. **Output Directory:** Defaults to `audiobooks_cli_dir` if not specified [app.py:246]()
6. **Engine Parameters:** Renames engine-specific arguments (e.g., `--temperature` → `xtts_temperature`) [app.py:251-267]()

**Mutual Exclusion Enforcement:** The system prevents simultaneous use of `--ebook` and `--ebooks_dir` [app.py:269-273]():

```python
if args['ebook'] and args['ebooks_dir']:
    error = 'Error: You cannot specify both --ebook and --ebooks_dir in headless mode.'
    print(error)
    sys.exit(1)
```

**Sources:** [app.py:242-314]()

### Single File vs Batch Processing

#### Single File Processing

When `--ebook` is provided, the system validates the file path and invokes `convert_ebook()` [app.py:300-310]():

```mermaid
sequenceDiagram
    participant CLI as CLI Arguments
    participant Validate as Path Validation<br/>app.py:301-305
    participant Convert as convert_ebook()<br/>lib.core
    participant Output as Output Handler
    
    CLI->>Validate: --ebook "/path/file.epub"
    Validate->>Validate: os.path.abspath()
    Validate->>Validate: os.path.exists()
    
    alt File Not Found
        Validate->>CLI: Error: File does not exist<br/>sys.exit(1)
    end
    
    Validate->>Convert: convert_ebook(args)
    Convert->>Convert: Process ebook pipeline
    Convert->>Output: progress_status, passed
    
    alt Conversion Failed
        Output->>CLI: Error: Conversion failed<br/>sys.exit(1)
    else Success
        Output->>CLI: Exit 0
    end
```

**Sources:** [app.py:300-310]()

#### Batch Processing

When `--ebooks_dir` is provided, the system scans for all supported ebook formats and processes them sequentially [app.py:284-299]():

```python
args['ebook_list'] = []
for file in os.listdir(args['ebooks_dir']):
    if any(file.endswith(ext) for ext in ebook_formats):
        full_path = os.path.abspath(os.path.join(args['ebooks_dir'], file))
        args['ebook_list'].append(full_path)
progress_status, passed = c.convert_ebook_batch(args)
```

The `ebook_formats` list supports 23 file types [lib/conf.py:172-176]():
- Document formats: `.epub`, `.mobi`, `.azw3`, `.fb2`, `.pdf`, `.txt`, `.rtf`, `.doc`, `.docx`, `.html`, `.odt`
- Image formats: `.tiff`, `.tif`, `.png`, `.jpg`, `.jpeg`, `.bmp` (processed via OCR)
- Proprietary formats: `.lrf`, `.rb`, `.snb`, `.tcr`, `.azw`

**Sources:** [app.py:284-299](), [lib/conf.py:172-176]()

### Engine-Specific Parameters

The CLI exposes engine-specific tuning parameters that are validated and renamed based on the selected TTS engine:

#### XTTSv2 Parameters

| CLI Argument | Internal Name | Default | Description |
|-------------|---------------|---------|-------------|
| `--temperature` | `xtts_temperature` | 0.75 | Creativity level (higher = more varied) |
| `--length_penalty` | `xtts_length_penalty` | 1.0 | Decoder length penalty |
| `--num_beams` | `xtts_num_beams` | 1 | Beam search width |
| `--repetition_penalty` | `xtts_repetition_penalty` | 5.0 | Anti-repetition strength |
| `--top_k` | `xtts_top_k` | 50 | Top-K sampling |
| `--top_p` | `xtts_top_p` | 0.85 | Top-P (nucleus) sampling |
| `--speed` | `xtts_speed` | 1.0 | Speech speed multiplier |
| `--enable_text_splitting` | `xtts_enable_text_splitting` | False | TTS text splitting |

**Sources:** [app.py:175-191](), [lib/conf_models.py]()

#### BARK Parameters

| CLI Argument | Internal Name | Default | Description |
|-------------|---------------|---------|-------------|
| `--text_temp` | `bark_text_temp` | 0.7 | Text generation temperature |
| `--waveform_temp` | `bark_waveform_temp` | 0.7 | Waveform generation temperature |

**Sources:** [app.py:192-195]()

### Usage Examples from CLI

The README provides comprehensive usage examples [README.md:316-365]():

**Basic Single File Conversion:**
```bash
# Linux/macOS
./ebook2audiobook.sh --headless --ebook '/path/to/book.epub' --language eng

# Windows
ebook2audiobook.cmd --headless --ebook 'C:\path\to\book.epub' --language eng
```

**With Voice Cloning:**
```bash
./ebook2audiobook.sh --headless --ebook book.epub --voice my_voice.mp3 --language eng
```

**Batch Processing:**
```bash
./ebook2audiobook.sh --headless --ebooks_dir './my_ebooks' --language eng
```

**Docker Headless with Volume Mounts:**
```bash
docker run --gpus all --rm -it \
  -v "/host/ebooks:/app/ebooks" \
  -v "/host/output:/app/audiobooks" \
  ebook2audiobook:cu128 \
  --headless --ebook "/app/ebooks/book.pdf" --voice /app/ebooks/voice.mp3
```

**Sources:** [README.md:183-365](), [app.py:86-136]()

### Session Resumption in CLI

The `--session` argument allows resuming interrupted conversions or reusing custom models and voices [app.py:152-153]():

```bash
./ebook2audiobook.sh --headless --session "ba800d22-ee51-11ef-ac34-d4ae52cfd9ce" \
  --ebook book.epub --language eng
```

When a session UUID is provided, the system attempts to restore state from `SessionContext` (see [Session Management](#2.3) for details). This enables:
- Resuming after crashes or interruptions
- Reusing uploaded custom models without re-uploading
- Reusing processed voice files without re-processing

**Sources:** [app.py:152-153](), [app.py:222]()

## Web Interface (Gradio)

The Gradio web interface provides an interactive, visual environment for ebook-to-audiobook conversion. It runs on `localhost:7860` by default and offers real-time progress monitoring, file uploads, parameter configuration, and audiobook playback.

### Interface Launch and Configuration

When not in headless mode, `app.py` imports and launches the Gradio interface [app.py:315-350]():

```mermaid
flowchart TD
    GUIMode["GUI Mode Detection<br/>is_gui_process=True<br/>app.py:316"]
    
    ValidateArgs["Validate Arguments<br/>Only --share allowed<br/>app.py:318-321"]
    
    ImportGradio["Import lib.gradio<br/>build_interface(args)<br/>app.py:322"]
    
    BuildInterface["Build Gradio Components<br/>Returns gr.Blocks app<br/>app.py:323"]
    
    QueueConfig["Configure Queue<br/>concurrency_limit=1<br/>app.py:325-326"]
    
    LaunchConfig["Launch Configuration<br/>app.py:327-334"]
    
    ServerRun["Server Running<br/>http://0.0.0.0:7860"]
    
    GUIMode --> ValidateArgs
    ValidateArgs --> ImportGradio
    ImportGradio --> BuildInterface
    BuildInterface --> QueueConfig
    QueueConfig --> LaunchConfig
    
    LaunchConfig --> ServerParams["Server Parameters:<br/>host=0.0.0.0<br/>port=7860<br/>share=args['share']<br/>max_file_size=6GB"]
    
    ServerParams --> ServerRun
    
    style BuildInterface fill:#d1ecf1
    style ServerRun fill:#d4edda
```

**Launch Parameters** [app.py:327-334]():
- `debug`: Controlled by `GRADIO_DEBUG` environment variable (default: 0)
- `show_error`: Set to `debug_mode` from configuration (default: False)
- `favicon_path`: `'./favicon.ico'`
- `server_name`: `'0.0.0.0'` (all network interfaces)
- `server_port`: `7860`
- `share`: True if `--share` flag provided (generates public URL)
- `max_file_size`: `'6GB'` (configured via `max_upload_size`)

**Concurrency Control:** The interface queue is configured with `default_concurrency_limit=1` [app.py:326](), matching `interface_concurrency_limit` from configuration [lib/conf.py:151](). This prevents multiple simultaneous conversions that could exhaust system resources.

**Sources:** [app.py:315-334](), [lib/conf.py:148-151]()

### Interface Component Architecture

The Gradio interface is constructed by `lib.gradio.build_interface()`, which returns a `gr.Blocks` application. While the complete implementation is in `lib/gradio.py` (not fully provided), the README shows the interface structure [README.md:32-40]():

```mermaid
graph TB
    subgraph "Gradio Interface Components"
        UploadSection["File Upload Section<br/>Ebook upload<br/>Voice upload (optional)<br/>Custom model upload (optional)"]
        
        ConfigSection["Configuration Section<br/>Language selection<br/>TTS engine selection<br/>Device selection<br/>Output format/channel<br/>Engine-specific parameters"]
        
        ActionSection["Action Section<br/>Convert button<br/>Cancel button (X on upload)"]
        
        ProgressSection["Progress Display<br/>Real-time conversion status<br/>Sentence count/progress<br/>Status messages"]
        
        OutputSection["Output Section<br/>Audiobook player<br/>Download button<br/>VTT subtitle download"]
    end
    
    subgraph "Optional Parameter Tabs"
        XTTSParams["XTTS Parameters Tab<br/>temperature, speed<br/>num_beams, penalties"]
        BARKParams["BARK Parameters Tab<br/>text_temp<br/>waveform_temp"]
    end
    
    UploadSection --> ConfigSection
    ConfigSection --> ActionSection
    ActionSection --> ProgressSection
    ProgressSection --> OutputSection
    
    ConfigSection --> XTTSParams
    ConfigSection --> BARKParams
```

**Component Visibility:** Configuration [lib/conf.py:153-158]() controls which interface components are displayed:

```python
interface_component_options = {
    "gr_tab_xtts_params": True,
    "gr_tab_bark_params": True,
    "gr_group_voice_file": True,
    "gr_group_custom_model": True
}
```

These options can be modified to hide advanced parameter tabs for simplified user experiences.

**Sources:** [README.md:32-40](), [lib/conf.py:153-158]()

### File Upload and Validation

The interface accepts three types of file uploads:

1. **Ebook Upload** (required): Supports 23 formats defined in `ebook_formats` [lib/conf.py:172-176]()
2. **Voice Upload** (optional): Supports 16 audio formats defined in `voice_formats` [lib/conf.py:177-180]()
3. **Custom Model Upload** (optional): ZIP file containing model files (structure varies by engine)

**Maximum Upload Size:** Set to `6GB` via `max_upload_size` [lib/conf.py:64](), enforced in launch configuration [app.py:333]().

**Cancellation Mechanism:** Users can cancel running conversions by clicking the [X] button on the ebook upload component [README.md:368](). This sets the `cancellation_requested` flag in the session state, which is polled by the conversion loop.

**Sources:** [lib/conf.py:64,172-180](), [app.py:333](), [README.md:368]()

### Progress Monitoring and Real-Time Updates

The Gradio interface uses multiprocessing queues for real-time progress updates (see [Session Management](#2.3) for implementation details):

```mermaid
sequenceDiagram
    participant User as User Browser
    participant Gradio as Gradio Interface
    participant Core as Conversion Core<br/>lib.core
    participant Queue as Progress Queue<br/>multiprocessing.Queue
    participant Session as SessionContext
    
    User->>Gradio: Click Convert
    Gradio->>Session: Create session UUID
    Gradio->>Queue: Create progress queue
    Gradio->>Core: Start convert_ebook(args)
    
    activate Core
    
    Core->>Session: Update status: "converting"
    Core->>Queue: Enqueue: "Extracting chapters..."
    Queue->>Gradio: Yield progress update
    Gradio->>User: Display: "Extracting chapters..."
    
    loop For each sentence
        Core->>Queue: Enqueue: "Processing X/Y"
        Queue->>Gradio: Yield progress update
        Gradio->>User: Display: "Processing X/Y"
        
        Core->>Session: Check cancellation_requested
        alt Cancellation Requested
            Session-->>Core: cancellation_requested=True
            Core->>Queue: Enqueue: "Cancelled"
            Core->>Core: Clean up and exit
        end
    end
    
    Core->>Queue: Enqueue: "Assembling audiobook..."
    Queue->>Gradio: Yield progress update
    Gradio->>User: Display: "Assembling..."
    
    Core->>Session: Update status: "ready"
    Core->>Queue: Enqueue: Final audiobook path
    deactivate Core
    
    Queue->>Gradio: Final result
    Gradio->>User: Enable download/playback
```

**Progress Message Types:**
- Status updates: "Extracting chapters...", "Converting to EPUB...", "Processing sentences..."
- Sentence progress: "Processing sentence X of Y"
- Completion: Audiobook file path and VTT subtitle path
- Errors: Exception messages with traceback

**Sources:** [Session Management](#2.3), [lib/gradio.py]()

### Session Restoration

The interface supports session restoration, allowing users to reuse previous configurations, custom models, and voice files without re-uploading. This is particularly useful when:
- Re-running the same book with different parameters
- Testing multiple configurations on the same content
- Recovering from browser crashes or network disconnections

The session UUID is managed by `SessionContext` and `SessionTracker` (see [Session Management](#2.3)). Each session maintains:
- Uploaded ebook file
- Processed voice file (after extraction and normalization)
- Extracted custom model files
- User-selected parameters
- Conversion state and progress

**Sources:** [Session Management](#2.3)

### Public Sharing with --share Flag

When the `--share` flag is provided, Gradio creates a publicly accessible URL via Gradio's sharing infrastructure [app.py:332]():

```bash
# Linux/macOS
./ebook2audiobook.sh --share

# Windows
ebook2audiobook.cmd --share

# Direct Python
python app.py --share
```

This generates a temporary URL (e.g., `https://xxxxx.gradio.live`) that:
- Expires after a period of inactivity (controlled by `interface_shared_tmp_expire` = 3 days [lib/conf.py:150]())
- Routes through Gradio's proxy servers
- Allows remote access without port forwarding or VPN setup
- Suitable for demonstrations and remote assistance

**Security Warning:** Public links expose the interface to the internet. Consider authentication mechanisms if deploying production services.

**Sources:** [app.py:332](), [lib/conf.py:150](), [README.md:174-177]()

## Interface Comparison Matrix

| Feature | Command-Line Interface | Web Interface (Gradio) |
|---------|------------------------|------------------------|
| **Activation** | `--headless` flag | Default (no `--headless`) |
| **Input Method** | Command-line arguments | File upload + form fields |
| **Progress Visibility** | Terminal output | Real-time web UI updates |
| **Batch Processing** | Native via `--ebooks_dir` | Manual, one-at-a-time |
| **Session Management** | Optional via `--session` | Automatic per conversion |
| **Cancellation** | SIGINT (Ctrl+C) | UI button (X on upload) |
| **Output Location** | Configurable via `--output_dir` | Fixed: `audiobooks/gui/gradio` |
| **Automation** | Fully scriptable | Manual interaction required |
| **Remote Access** | SSH/Docker required | `--share` for public URL |
| **Concurrent Users** | Multiple processes | Single queue (limit=1) |
| **Parameter Validation** | Immediate on launch | Interactive, per-field |
| **Ideal Use Cases** | CI/CD, batch jobs, servers | Interactive testing, demos |

**Sources:** [app.py:242-350](), [lib/conf.py:148-166]()

## Integration with Core System

Both interfaces share the same underlying conversion infrastructure but differ in their interaction patterns with the core system:

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["Command-Line Interface<br/>Headless Mode<br/>app.py:242-314"]
        GUI["Web Interface<br/>Gradio Mode<br/>app.py:315-350"]
    end
    
    subgraph "Session Management Layer"
        SessionCreate["SessionContext Creation<br/>lib.core.SessionContext<br/>app.py:238"]
        SessionTracker["SessionTracker<br/>Prevent Duplicates<br/>app.py:239"]
    end
    
    subgraph "Core Conversion Functions"
        ConvertSingle["convert_ebook(args)<br/>Single file processing"]
        ConvertBatch["convert_ebook_batch(args)<br/>Batch processing"]
    end
    
    subgraph "Progress Reporting"
        ProgressQueue["multiprocessing.Queue<br/>GUI progress updates"]
        TerminalOut["Terminal Output<br/>CLI progress logs"]
    end
    
    subgraph "Output Management"
        CLIOutput["CLI Output Directory<br/>audiobooks/cli<br/>default_output_dir"]
        GUIOutput["GUI Output Directory<br/>audiobooks/gui/gradio<br/>fixed location"]
    end
    
    CLI --> SessionCreate
    GUI --> SessionCreate
    
    SessionCreate --> SessionTracker
    
    CLI --> ConvertSingle
    CLI --> ConvertBatch
    GUI --> ConvertSingle
    
    ConvertSingle --> ProgressQueue
    ConvertBatch --> ProgressQueue
    ConvertSingle --> TerminalOut
    ConvertBatch --> TerminalOut
    
    ProgressQueue --> GUI
    TerminalOut --> CLI
    
    ConvertSingle --> CLIOutput
    ConvertBatch --> CLIOutput
    ConvertSingle --> GUIOutput
    
    style SessionCreate fill:#fff3cd
    style ConvertSingle fill:#d4edda
    style ConvertBatch fill:#d4edda
```

**Key Integration Points:**

1. **Session Initialization** [app.py:238-240](): Both interfaces create or reuse `SessionContext` instances, which store all conversion parameters and state.

2. **Argument Transformation**: CLI arguments are transformed into the same dictionary structure used by GUI form submissions, enabling code reuse.

3. **Progress Reporting**: The conversion core writes to both `multiprocessing.Queue` (for GUI) and direct terminal output (for CLI), allowing simultaneous progress tracking in both modes.

4. **Output Directories**: CLI uses `audiobooks_cli_dir` [lib/conf.py:166]() while GUI uses `audiobooks_gradio_dir` [lib/conf.py:164](), preventing output conflicts between modes.

5. **Device Detection**: In Native mode, hardware detection occurs before either interface launches [app.py:228-236](), ensuring consistent device availability across modes.

**Sources:** [app.py:228-350](), [lib/conf.py:164-166]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_manager.py
- lib/conf.py

</details>



This document provides a complete reference guide for using the ebook2audiobook command-line interface (CLI). The CLI allows users to convert eBooks to audiobooks without requiring the graphical interface, which is particularly useful for batch processing, automation, or running on headless servers. For information about the web-based interface, see [Web Interface](#3.2).

## Overview

The command-line interface provides a powerful way to convert eBooks to audiobooks with full access to all conversion options available in the system. The CLI supports both individual file conversion and batch processing of multiple files.

```mermaid
flowchart TD
    subgraph "Entry Points"
        cmd["ebook2audiobook.cmd\n(Windows)"]
        sh["ebook2audiobook.sh\n(Linux/macOS)"]
    end

    subgraph "Core Processing"
        app["app.py"]
        parser["ArgumentParser"]
        converter["Conversion Functions"]
    end

    cmd --> app
    sh --> app
    app --> parser
    parser --> |"validates arguments"| converter
    converter --> |"processes ebook"| output["Audiobook Output"]
```

Sources: [app.py:120-146](). [ebook2audiobook.sh:22-41](). [ebook2audiobook.cmd:16-29]().

## Installation Requirements

Before using the CLI, ensure you have the necessary dependencies installed:

1. Python environment with required packages
2. Calibre for eBook processing
3. FFmpeg for audio processing
4. MeCab for certain languages (Japanese, etc.)

The launcher scripts (`ebook2audiobook.sh` and `ebook2audiobook.cmd`) automatically check and install required dependencies.

Sources: [ebook2audiobook.sh:118-173](). [ebook2audiobook.cmd:108-173]().

## Basic Usage

### Command Structure

The basic command structure follows this pattern:

```
./ebook2audiobook.sh --headless --ebook <path_to_ebook> [options]
```

or on Windows:

```
ebook2audiobook.cmd --headless --ebook <path_to_ebook> [options]
```

The `--headless` flag is required to run in CLI mode rather than launching the web interface.

### Single File Conversion

To convert a single eBook file:

```
./ebook2audiobook.sh --headless --ebook "/path/to/your/ebook.epub" --language eng
```

This command will convert the specified eBook using the default settings and English language.

### Batch Conversion

To convert multiple eBooks from a directory:

```
./ebook2audiobook.sh --headless --ebooks_dir "/path/to/ebooks_folder" --language eng
```

This will process all supported eBook files in the specified directory.

Sources: [app.py:233-283](). [README.md:176-185]().

## CLI Workflow

The following diagram illustrates the workflow when using the CLI:

```mermaid
sequenceDiagram
    participant User
    participant Launcher as "Launcher Script (sh/cmd)"
    participant App as "app.py"
    participant Parser as "ArgumentParser"
    participant Converter as "convert_ebook()/convert_ebook_batch()"
    participant TTSEngine as "TTSManager"
    
    User->>Launcher: Execute with arguments
    Launcher->>Launcher: Check environment
    Launcher->>Launcher: Install dependencies if needed
    Launcher->>App: Forward arguments
    App->>Parser: Parse arguments
    Parser->>App: Return parsed arguments
    App->>App: Validate arguments
    
    alt Single eBook
        App->>Converter: convert_ebook(args)
    else Multiple eBooks
        App->>Converter: convert_ebook_batch(args)
    end
    
    Converter->>TTSEngine: Process text with TTS
    TTSEngine->>Converter: Return audio segments
    Converter->>User: Output final audiobook
```

Sources: [app.py:213-283](). [lib/functions.py:775-972]().

## Command-Line Arguments

The CLI offers extensive customization options through command-line arguments. Arguments are grouped into several categories:

### Required Arguments for Headless Mode

| Argument | Description | Required |
|----------|-------------|----------|
| `--headless` | Run in CLI mode (no web interface) | Yes |
| `--ebook` or `--ebooks_dir` | Path to single eBook file OR directory of eBooks | Yes (one of these) |

### Basic Configuration Arguments

| Argument | Description | Default | 
|----------|-------------|---------|
| `--language` | Language code (ISO-639-3) | eng |
| `--voice` | Path to voice cloning file | None (uses default voice) |
| `--device` | Processing device (cpu, gpu, mps) | From config (falls back to CPU) |
| `--output_dir` | Path for output audiobooks | ./audiobooks/cli |
| `--output_format` | Audio format (m4b, mp3, etc.) | m4b |

### TTS Engine Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--tts_engine` | TTS engine (xtts, bark, vits, fairseq, yourtts) | xtts |
| `--fine_tuned` | Fine-tuned model name | internal |
| `--custom_model` | Path to custom model ZIP file | None |

### XTTS-Specific Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--temperature` | Model temperature | 0.75 |
| `--length_penalty` | Length penalty for decoder | 1.0 |
| `--repetition_penalty` | Repetition penalty | 3.0 |
| `--top_k` | Top-k sampling | 50 |
| `--top_p` | Top-p sampling | 0.85 |
| `--speed` | Speech speed factor | 1.0 |
| `--enable_text_splitting` | Enable text splitting | False |

### Session Management

| Argument | Description | Default |
|----------|-------------|---------|
| `--session` | Session ID to resume conversion | None (generates new) |

Sources: [app.py:147-191](). [lib/conf.py:21-69](). [lib/models.py:10-12]().

## Command-Line Arguments Structure

The following diagram shows the organization of command-line arguments by category:

```mermaid
graph TD
    subgraph "CLI Arguments"
        rootArgs["Command Arguments"]
    end
    
    subgraph "Mode Selection"
        mode["-h/--help\n--headless\n--share"]
    end
    
    subgraph "Input Selection"
        input["--ebook\n--ebooks_dir"]
    end
    
    subgraph "Basic Configuration"
        basic["--language\n--voice\n--device\n--output_dir\n--output_format"]
    end
    
    subgraph "TTS Engine Options"
        tts["--tts_engine\n--fine_tuned\n--custom_model"]
    end
    
    subgraph "XTTS Parameters"
        xtts["--temperature\n--length_penalty\n--num_beams\n--repetition_penalty\n--top_k\n--top_p\n--speed\n--enable_text_splitting"]
    end
    
    subgraph "Session Management"
        session["--session"]
    end
    
    rootArgs --> mode
    rootArgs --> input
    rootArgs --> basic
    rootArgs --> tts
    rootArgs --> xtts
    rootArgs --> session
```

Sources: [app.py:119-190](). [README.md:224-315]().

## Full Help Command Output

You can access the complete list of available arguments and their descriptions by running:

```
./ebook2audiobook.sh --help
```

or on Windows:

```
ebook2audiobook.cmd --help
```

This will display detailed information about each argument, including descriptions and default values.

Sources: [README.md:224-313]().

## Advanced Usage Examples

### Using Voice Cloning

To convert an eBook using voice cloning:

```
./ebook2audiobook.sh --headless --ebook "book.epub" --voice "your_voice.wav" --language eng
```

### Using Custom Models

To use a custom XTTS model:

```
./ebook2audiobook.sh --headless --ebook "book.epub" --custom_model "path/to/model.zip" --language eng
```

### Fine-Tuning XTTS Parameters

To adjust XTTS parameters for better quality:

```
./ebook2audiobook.sh --headless --ebook "book.epub" --temperature 0.8 --top_p 0.9 --speed 1.1
```

### Batch Processing with Custom Output Directory

To batch process eBooks with a specific output location:

```
./ebook2audiobook.sh --headless --ebooks_dir "path/to/books" --output_dir "path/to/output" --language eng
```

Sources: [README.md:194-205](). [app.py:233-283]().

## Implementation Details

The CLI functionality is implemented across several key components:

```mermaid
graph TD
    subgraph "CLI Entry Points"
        sh["ebook2audiobook.sh"]
        cmd["ebook2audiobook.cmd"]
    end
    
    subgraph "Core Application"
        app["app.py"]
        functions["lib/functions.py"]
        ttsManager["lib/classes/tts_manager.py"]
    end
    
    subgraph "Configuration"
        conf["lib/conf.py"]
        lang["lib/lang.py"]
        models["lib/models.py"]
    end
    
    sh --> |"launches"| app
    cmd --> |"launches"| app
    app --> |"imports"| functions
    app --> |"imports"| conf
    app --> |"imports"| lang
    functions --> |"uses"| ttsManager
    ttsManager --> |"references"| models
    
    classDef core fill:#ffffff,stroke:#333,stroke-width:1px;
    class app,functions,ttsManager core;
```

### Platform-Specific Script Handling

The launcher scripts (`ebook2audiobook.sh` and `ebook2audiobook.cmd`) handle platform-specific environment setup:

1. **Environment Checking**: Verifies Python version and ensures correct virtual environment
2. **Dependency Installation**: Installs required system packages and Python libraries
3. **Argument Forwarding**: Passes command-line arguments to the main Python application

Sources: [ebook2audiobook.sh:40-331](). [ebook2audiobook.cmd:16-237]().

### Argument Parsing Process

The `app.py` script uses Python's `argparse` module to define and validate command-line arguments:

1. Defines argument groups for different categories
2. Sets default values and choices for arguments
3. Validates argument combinations (e.g., can't use both `--ebook` and `--ebooks_dir`)
4. Forwards the parsed arguments to the appropriate conversion function

Sources: [app.py:118-191](). [app.py:233-283]().

## Troubleshooting

### Common Issues

1. **Missing Dependencies**: If you encounter errors about missing dependencies, run the launcher script without arguments to trigger automatic installation.

2. **Conflicting Arguments**: Ensure you're not providing conflicting arguments (e.g., both `--ebook` and `--ebooks_dir`).

3. **Path Issues**: Use absolute paths or properly quoted paths with spaces to avoid parsing errors.

4. **GPU Detection**: If GPU acceleration isn't working, verify that your GPU is compatible and properly set up.

### Checking Status and Logs

When running conversions, the CLI provides progress updates in the terminal. For detailed logs or debugging information, you can examine:

- Standard output in the terminal
- Temporary files in the `tmp` directory
- Session-specific files in the processing directory

Sources: [README.md:449-466](). [app.py:198-213](). [lib/functions.py:75-89]().

## Integration with Other Components

The CLI interfaces with other components of the ebook2audiobook system:

1. **Text-to-Speech Engines**: Connects to various TTS engines through the TTSManager class
2. **eBook Processing**: Uses Calibre and other tools to extract and process text
3. **Audio Processing**: Leverages FFmpeg and other audio tools for final audiobook creation

For more details on these components, see [Text-to-Speech Engines](#2.1), [eBook Processing Pipeline](#2.2), and [Audio Generation and Processing](#2.3).

Sources: [lib/classes/tts_manager.py:84-97](). [lib/functions.py:456-510](). [lib/functions.py:785-881]().

## Conclusion

The command-line interface provides a powerful and flexible way to convert eBooks to audiobooks, especially for advanced users, batch processing, or server environments. By understanding the available arguments and options, you can customize the conversion process to suit your specific needs.

Remember that all CLI commands must include the `--headless` flag to run in command-line mode rather than launching the web interface.

---

# Page: Web Interface (Gradio)

# Web Interface (Gradio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- VERSION.txt
- app.py
- components/sitecustomize.py
- lib/__init__.py
- lib/classes/tts_engines/common/preset_loader.py
- lib/classes/tts_manager.py
- lib/conf.py
- lib/gradio.py

</details>



## Purpose and Scope

This document describes the Gradio-based web interface for ebook2audiobook, which provides a user-friendly GUI for converting ebooks to audiobooks. The interface is accessible at `http://0.0.0.0:7860` by default and supports all TTS engines, voice customization options, and output formats available in the system.

For command-line usage without the web interface, see [Command-Line Interface](#3.1). For underlying session management, see [Session Management](#2.3). For deployment options including Docker and cloud hosting, see [Deployment Options](#5).

**Sources:** [app.py:315-350](), [lib/gradio.py:1-1800]()

---

## Interface Architecture

The Gradio interface is built using the `gradio` library and is constructed in [lib/gradio.py:4-1800](). The main entry point launches the interface from [app.py:322-334]() by calling `build_interface(args)` and then launching the returned `gr.Blocks` object with specific configuration.

### Component Hierarchy

```mermaid
graph TB
    BuildInterface["build_interface()"]
    GrBlocks["gr.Blocks<br/>Main Container"]
    
    subgraph "Main Interface"
        GrGroupMain["gr_group_main<br/>Primary Layout Container"]
        GrTabs["gr.Tabs<br/>Tab Container"]
        
        subgraph "Dashboard Tab"
            TabMain["gr_tab_main<br/>'Dashboard'"]
            Col1["gr_col_1<br/>Left Column<br/>Scale=3"]
            Col2["gr_col_2<br/>Right Column<br/>Scale=3"]
        end
        
        subgraph "Settings Tabs"
            TabXTTS["gr_tab_xtts_params<br/>'XTTSv2 Settings'"]
            TabBark["gr_tab_bark_params<br/>'Bark Settings'"]
        end
        
        subgraph "Status & Playback"
            GroupProgress["gr_group_progress<br/>Progress Display"]
            GroupAudiobook["gr_group_audiobook_list<br/>Player & Downloads"]
        end
        
        subgraph "Action Button"
            GroupConvert["gr_convert_btn<br/>Convert Button"]
        end
    end
    
    subgraph "Modal Systems"
        GrGroupBlocks["gr_group_blocks<br/>Confirmation Modal"]
        GrModal["gr_modal<br/>Custom HTML Modal"]
        GrGlassmask["gr_glassmask<br/>Loading Overlay"]
    end
    
    subgraph "Hidden State"
        GrRestoreSession["gr_restore_session<br/>Session Restoration"]
        GrSaveSession["gr_save_session<br/>Session Persistence"]
        GrStateUpdate["gr_state_update<br/>State Tracker"]
    end
    
    BuildInterface --> GrBlocks
    GrBlocks --> GrGroupMain
    GrGroupMain --> GrTabs
    GrTabs --> TabMain
    GrTabs --> TabXTTS
    GrTabs --> TabBark
    TabMain --> Col1
    TabMain --> Col2
    GrBlocks --> GroupProgress
    GrBlocks --> GroupAudiobook
    GrBlocks --> GroupConvert
    GrBlocks --> GrGroupBlocks
    GrBlocks --> GrModal
    GrBlocks --> GrGlassmask
    GrBlocks --> GrRestoreSession
    GrBlocks --> GrSaveSession
    GrBlocks --> GrStateUpdate
```

**Component Layout Flow**

The interface is organized into a three-tier hierarchy:
1. **Main Container** (`gr.Blocks`) - Root element with theme and CSS
2. **Primary Groups** - Dashboard tabs, settings tabs, and status displays
3. **Interactive Components** - File uploads, dropdowns, sliders, buttons

**Sources:** [lib/gradio.py:4-665](), [lib/gradio.py:32-38]()

---

## Main Dashboard Components

The dashboard tab contains two columns that organize all primary conversion parameters.

### Left Column Components

```mermaid
graph TB
    Col1["Column 1<br/>(Left Side)"]
    
    subgraph "Import Section"
        GrEbookFile["gr_ebook_file<br/>File Upload<br/>ebook_formats"]
        GrEbookMode["gr_ebook_mode<br/>Dropdown: File/Directory"]
        GrChaptersPreview["gr_chapters_preview<br/>Checkbox"]
    end
    
    subgraph "Language"
        GrLanguage["gr_language<br/>Dropdown<br/>language_options"]
    end
    
    subgraph "Voice Customization"
        GrVoiceFile["gr_voice_file<br/>File Upload<br/>voice_formats"]
        GrVoicePlayer["gr_voice_player_hidden<br/>Audio Player"]
        GrVoicePlay["gr_voice_play<br/>Play Button ▶"]
        GrVoiceList["gr_voice_list<br/>Voice Dropdown"]
        GrVoiceDel["gr_voice_del_btn<br/>Delete Button 🗑"]
    end
    
    subgraph "Device Selection"
        GrDevice["gr_device<br/>Dropdown<br/>CPU/CUDA/MPS/ROCm/XPU"]
    end
    
    Col1 --> GrEbookFile
    Col1 --> GrEbookMode
    Col1 --> GrChaptersPreview
    Col1 --> GrLanguage
    Col1 --> GrVoiceFile
    Col1 --> GrVoicePlayer
    Col1 --> GrVoicePlay
    Col1 --> GrVoiceList
    Col1 --> GrVoiceDel
    Col1 --> GrDevice
```

**Import Section** [lib/gradio.py:464-470]()
- `gr_ebook_file`: Accepts all formats in `ebook_formats` list (EPUB, PDF, TXT, images, etc.)
- `gr_ebook_mode`: Switches between single file and directory batch processing
- `gr_chapters_preview`: Enables/disables chapter preview during conversion

**Voice Customization** [lib/gradio.py:474-483]()
- `gr_voice_file`: Uploads audio files for voice cloning in formats from `voice_formats`
- `gr_voice_list`: Displays available voices (uploaded + built-in speakers)
- `gr_voice_play` and `gr_voice_player_hidden`: Plays voice sample previews
- `gr_voice_del_btn`: Deletes uploaded custom voices

**Sources:** [lib/gradio.py:463-486](), [lib/conf.py:172-180]()

### Right Column Components

```mermaid
graph TB
    Col2["Column 2<br/>(Right Side)"]
    
    subgraph "TTS Engine"
        GrTTSEngine["gr_tts_engine_list<br/>Engine Dropdown<br/>XTTSv2/BARK/VITS/etc."]
    end
    
    subgraph "Model Selection"
        GrFineTuned["gr_fine_tuned_list<br/>Preset Models Dropdown"]
        GrCustomModelFile["gr_custom_model_file<br/>ZIP Upload"]
        GrCustomModelList["gr_custom_model_list<br/>Custom Models Dropdown"]
        GrCustomModelDel["gr_custom_model_del_btn<br/>Delete Button 🗑"]
    end
    
    subgraph "Output Configuration"
        GrOutputFormat["gr_output_format_list<br/>Format: M4B/MP3/WAV/etc."]
        GrOutputChannel["gr_output_channel_list<br/>Channel: Mono/Stereo"]
        GrOutputSplit["gr_output_split<br/>Split Checkbox"]
        GrOutputSplitHours["gr_output_split_hours<br/>Hours per Part: 1-12"]
    end
    
    subgraph "Session Info"
        GrSession["gr_session<br/>UUID Display<br/>Read-only"]
    end
    
    Col2 --> GrTTSEngine
    Col2 --> GrFineTuned
    Col2 --> GrCustomModelFile
    Col2 --> GrCustomModelList
    Col2 --> GrCustomModelDel
    Col2 --> GrOutputFormat
    Col2 --> GrOutputChannel
    Col2 --> GrOutputSplit
    Col2 --> GrOutputSplitHours
    Col2 --> GrSession
```

**TTS Engine Selection** [lib/gradio.py:488-490]()
- Populated dynamically based on language compatibility from [lib/conf_models.py:TTS_ENGINES]()

**Model Configuration** [lib/gradio.py:491-501]()
- `gr_fine_tuned_list`: Pre-configured models loaded via `load_engine_presets()`
- `gr_custom_model_file`: Accepts `.zip` files containing custom model weights
- Custom model structure validated against requirements in model presets

**Output Settings** [lib/gradio.py:502-512]()
- `gr_output_format_list`: Supports formats from [lib/conf.py:181-183]()
- `gr_output_split`: Enables splitting long audiobooks into parts
- `gr_output_split_hours`: Controls duration of each split segment (1-12 hours)

**Sources:** [lib/gradio.py:487-515](), [lib/classes/tts_engines/common/preset_loader.py:8-25]()

---

## Advanced Settings Tabs

### XTTSv2 Parameters Tab

The XTTSv2 settings tab provides fine-grained control over the XTTS model inference parameters.

| Parameter | Component | Range | Default | Purpose |
|-----------|-----------|-------|---------|---------|
| Temperature | `gr_xtts_temperature` | 0.05 - 5.0 | 0.75 | Controls output randomness and creativity |
| Repetition Penalty | `gr_xtts_repetition_penalty` | 1.0 - 5.0 | 2.0 | Reduces phrase repetition |
| Top-k Sampling | `gr_xtts_top_k` | 10 - 100 | 50 | Limits token selection pool |
| Top-p Sampling | `gr_xtts_top_p` | 0.1 - 1.0 | 0.8 | Cumulative probability cutoff |
| Speed | `gr_xtts_speed` | 0.5 - 3.0 | 1.0 | Narration speed multiplier |

```mermaid
graph LR
    TabXTTS["gr_tab_xtts_params<br/>Tab Container"]
    
    SliderTemp["gr_xtts_temperature<br/>Slider: 0.05-5.0"]
    SliderRepPen["gr_xtts_repetition_penalty<br/>Slider: 1.0-5.0"]
    SliderTopK["gr_xtts_top_k<br/>Slider: 10-100"]
    SliderTopP["gr_xtts_top_p<br/>Slider: 0.1-1.0"]
    SliderSpeed["gr_xtts_speed<br/>Slider: 0.5-3.0"]
    
    TabXTTS --> SliderTemp
    TabXTTS --> SliderRepPen
    TabXTTS --> SliderTopK
    TabXTTS --> SliderTopP
    TabXTTS --> SliderSpeed
```

**Hidden Advanced Parameters** [lib/gradio.py:529-591]()
- `gr_xtts_length_penalty`: Visible=False, controls sequence length preference
- `gr_xtts_num_beams`: Visible=False, controls beam search width
- `gr_xtts_enable_text_splitting`: Visible=False, enables Coqui-TTS text splitting

**Sources:** [lib/gradio.py:517-591](), [lib/conf_models.py:default_engine_settings]()

### BARK Parameters Tab

The BARK engine uses temperature-based randomness controls for text and waveform generation.

| Parameter | Component | Range | Default | Purpose |
|-----------|-----------|-------|---------|---------|
| Text Temperature | `gr_bark_text_temp` | 0.0 - 1.0 | 0.7 | Text generation randomness |
| Waveform Temperature | `gr_bark_waveform_temp` | 0.0 - 1.0 | 0.7 | Audio synthesis randomness |

**Sources:** [lib/gradio.py:592-619]()

---

## Progress Monitoring and Status Display

The progress system provides real-time feedback during conversion using a combination of text display and progress bars.

```mermaid
graph TB
    GroupProgress["gr_group_progress<br/>Status Container"]
    
    GrProgress["gr_progress<br/>Textbox<br/>Read-only"]
    
    subgraph "Progress Update Flow"
        SessionState["SessionContext<br/>session['status']"]
        ProgressQueue["Progress Queue<br/>multiprocessing.Queue"]
        UpdateHandler["handle_convert_event()<br/>Polling Loop"]
        Display["UI Display Update"]
    end
    
    GroupProgress --> GrProgress
    
    SessionState --> ProgressQueue
    ProgressQueue --> UpdateHandler
    UpdateHandler --> Display
    Display --> GrProgress
```

**Progress Text Format** [lib/gradio.py:622]()

The `gr_progress` textbox displays status messages in the following format:
- **Idle:** "Ready to convert"
- **Processing:** "Converting sentence 42 of 1,523..."
- **Complete:** "✓ Conversion complete! Download your audiobook below."
- **Error:** "✗ Error: [error message]"

**Progress Polling Mechanism** [lib/gradio.py:1149-1222]()

The `handle_convert_event()` function implements a polling loop that:
1. Retrieves progress updates from the session's progress queue
2. Updates the UI every 0.5 seconds
3. Handles cancellation requests
4. Manages component enable/disable states
5. Triggers completion actions (audiobook list refresh, player update)

**Sources:** [lib/gradio.py:620-623](), [lib/gradio.py:1149-1222](), [lib/core.py:SessionContext]()

---

## Audiobook Player and Management

The audiobook playback system integrates audio player controls, subtitle synchronization, and file management.

```mermaid
graph TB
    GroupAudiobook["gr_group_audiobook_list<br/>Audiobook Container"]
    
    subgraph "Playback Components"
        GrAudiobookSentence["gr_audiobook_sentence<br/>Current Sentence Display<br/>Textbox (3 lines)"]
        GrAudiobookPlayer["gr_audiobook_player<br/>Audio Player<br/>HTML5 Audio"]
        GrAudiobookVTT["gr_audiobook_vtt<br/>VTT Subtitle Data<br/>Hidden Textbox"]
        GrPlaybackTime["gr_playback_time<br/>Current Timestamp<br/>Hidden Number"]
    end
    
    subgraph "File Management"
        GrAudiobookList["gr_audiobook_list<br/>Audiobook Dropdown"]
        GrAudiobookDownload["gr_audiobook_download_btn<br/>Download Button ↧"]
        GrAudiobookDel["gr_audiobook_del_btn<br/>Delete Button 🗑"]
        GrAudiobookFiles["gr_audiobook_files<br/>File Collection<br/>Hidden"]
    end
    
    GroupAudiobook --> GrAudiobookSentence
    GroupAudiobook --> GrAudiobookPlayer
    GroupAudiobook --> GrAudiobookVTT
    GroupAudiobook --> GrPlaybackTime
    GroupAudiobook --> GrAudiobookList
    GroupAudiobook --> GrAudiobookDownload
    GroupAudiobook --> GrAudiobookDel
    GroupAudiobook --> GrAudiobookFiles
```

### Subtitle Synchronization

The interface implements real-time subtitle display synchronized with audio playback:

**Subtitle Data Structure** [lib/gradio.py:626]()
- `gr_audiobook_vtt`: Stores WebVTT format subtitle data generated by TTS engines
- VTT format contains timestamp ranges and corresponding text for each sentence

**Synchronization Logic** [lib/gradio.py:1512-1541]()

```mermaid
sequenceDiagram
    participant Player as gr_audiobook_player
    participant Timer as gr_playback_time
    participant Handler as handle_audio_timeupdate()
    participant VTT as gr_audiobook_vtt
    participant Display as gr_audiobook_sentence
    
    Player->>Timer: Update current time (every 0.1s)
    Timer->>Handler: Trigger event
    Handler->>VTT: Parse VTT data
    Handler->>Handler: Find matching subtitle
    Handler->>Display: Update sentence text
    Note over Handler: Returns current sentence + emoji
```

The `handle_audio_timeupdate()` function:
1. Receives current playback time from the audio player
2. Parses the VTT subtitle file stored in `gr_audiobook_vtt`
3. Finds the subtitle entry matching the current timestamp
4. Updates `gr_audiobook_sentence` with the current sentence text
5. Appends a playback emoji (▶ or ⏸) based on player state

**File Management** [lib/gradio.py:1308-1386]()
- `handle_audiobook_selection()`: Loads selected audiobook into player
- `handle_audiobook_download()`: Prepares audiobook files for download
- `handle_audiobook_deletion()`: Removes audiobook files after confirmation

**Sources:** [lib/gradio.py:623-636](), [lib/gradio.py:1308-1541]()

---

## Session Restoration and State Management

The Gradio interface supports session restoration, allowing users to resume interrupted conversions or reuse custom models and voices.

```mermaid
graph TB
    subgraph "Session State Storage"
        GrRestoreSession["gr_restore_session<br/>JSON Component<br/>Input"]
        GrSaveSession["gr_save_session<br/>JSON Component<br/>Output"]
        GrStateUpdate["gr_state_update<br/>State Component<br/>Hash Tracker"]
    end
    
    subgraph "Session Context"
        SessionContext["SessionContext<br/>lib.core"]
        SessionDict["DictProxy<br/>session['session_id']<br/>session['status']<br/>session['voice']<br/>session['custom_model']<br/>etc."]
    end
    
    subgraph "Restoration Flow"
        LoadSession["handle_page_load()<br/>On UI Load"]
        RestoreState["restore_session_state()<br/>Rebuild UI"]
        UpdateComponents["Update All Components<br/>With Session Data"]
    end
    
    GrRestoreSession --> LoadSession
    LoadSession --> SessionContext
    SessionContext --> SessionDict
    SessionDict --> RestoreState
    RestoreState --> UpdateComponents
    UpdateComponents --> GrSaveSession
    
    GrStateUpdate -.->|Track Changes| GrSaveSession
```

### Session Restoration Mechanism

**Initialization** [lib/gradio.py:1685-1708]()

When the page loads:
1. `handle_page_load()` is triggered by `app.load()` event
2. If a session UUID is provided via `--session` argument, it loads the session from `SessionContext`
3. The function calls `restore_session_state()` to rebuild UI component values

**State Restoration** [lib/gradio.py:777-890]()

```python
def restore_session_state(session_id: str) -> tuple:
    # Retrieves session from SessionContext
    # Returns gr.update() objects for each component
    # Populates:
    # - gr_session with session UUID
    # - gr_language with language code
    # - gr_device with device type
    # - gr_tts_engine_list with engine name
    # - gr_voice_list with available voices
    # - gr_custom_model_list with custom models
    # - All parameter sliders with saved values
```

**Persistent State Tracking** [lib/gradio.py:662-664]()

The `gr_state_update` component maintains a hash of the current UI state to detect changes:
- Used by `handle_state_update()` [lib/gradio.py:1064-1074]() to save session data
- Compares current state hash with previous hash
- Triggers `gr_save_session` update when changes are detected

**Sources:** [lib/gradio.py:662-664](), [lib/gradio.py:777-890](), [lib/gradio.py:1685-1708](), [lib/core.py:SessionContext]()

---

## Confirmation System (confirm_blocks)

The interface implements a custom confirmation modal system for destructive actions (file deletion, conversion cancellation).

```mermaid
graph TB
    subgraph "Confirmation Components"
        GrModal["gr_modal<br/>HTML Modal Overlay"]
        GrGroupBlocks["gr_group_blocks<br/>Confirmation Dialog"]
        GrConfirmYes["gr_confirm_blocks_yes_btn<br/>Confirm Button"]
        GrConfirmNo["gr_confirm_blocks_no_btn<br/>Cancel Button"]
        GrConfirmField["gr_confirm_deletion_field_hidden<br/>Hidden Context"]
    end
    
    subgraph "Trigger Actions"
        DeleteVoice["Voice Deletion<br/>gr_voice_del_btn"]
        DeleteModel["Model Deletion<br/>gr_custom_model_del_btn"]
        DeleteAudiobook["Audiobook Deletion<br/>gr_audiobook_del_btn"]
        CancelConversion["Cancel Conversion<br/>During Processing"]
    end
    
    subgraph "Confirmation Flow"
        TriggerEvent["User Action<br/>Click Delete"]
        ShowModal["show_confirm_modal()<br/>Display Dialog"]
        UserResponse["User Choice<br/>Yes/No"]
        ExecuteAction["execute_confirmed_action()<br/>Perform Deletion"]
        HideModal["Hide Modal"]
    end
    
    DeleteVoice --> TriggerEvent
    DeleteModel --> TriggerEvent
    DeleteAudiobook --> TriggerEvent
    CancelConversion --> TriggerEvent
    
    TriggerEvent --> ShowModal
    ShowModal --> GrModal
    ShowModal --> GrGroupBlocks
    GrGroupBlocks --> GrConfirmYes
    GrGroupBlocks --> GrConfirmNo
    ShowModal --> GrConfirmField
    
    GrConfirmYes --> UserResponse
    GrConfirmNo --> UserResponse
    UserResponse --> ExecuteAction
    ExecuteAction --> HideModal
```

### Modal Implementation

**HTML Modal Structure** [lib/gradio.py:656-660]()

The `gr_modal` component renders a custom HTML modal using CSS classes:
- `.gr-modal`: Fixed overlay covering the entire viewport
- `.gr-modal-content`: Centered dialog box with confirmation text
- `.confirm-buttons`: Button container with Yes/No options

**Confirmation Workflow** [lib/gradio.py:1429-1482]()

1. **Trigger:** User clicks a delete button (voice, model, or audiobook)
2. **Display:** `show_confirm_modal()` is called with context (type, identifier)
3. **Context Storage:** `gr_confirm_deletion_field_hidden` stores deletion context as JSON
4. **User Response:** User clicks Yes or No button
5. **Action:** `handle_confirm_deletion_yes()` or `handle_confirm_deletion_no()` processes response
6. **Execution:** If Yes, calls appropriate deletion handler and refreshes UI
7. **Cleanup:** Modal is hidden and state is reset

**Session Event Flag** [lib/gradio.py:673-678]()

During confirmation, the session's `event` field is set to `'confirm_blocks'`, which:
- Disables all UI components to prevent concurrent actions
- Displays the modal overlay
- Prevents form submission during confirmation
- Is cleared when confirmation is complete

**Sources:** [lib/gradio.py:648-661](), [lib/gradio.py:1429-1482]()

---

## Event Handling and Interactivity

The Gradio interface uses a comprehensive event system to manage user interactions and component state updates.

### Primary Event Handlers

```mermaid
graph TB
    subgraph "File Upload Events"
        EbookUpload["gr_ebook_file.upload<br/>→ handle_ebook_upload()"]
        VoiceUpload["gr_voice_file.upload<br/>→ handle_voice_upload()"]
        ModelUpload["gr_custom_model_file.upload<br/>→ handle_custom_model_upload()"]
    end
    
    subgraph "Selection Events"
        LanguageChange["gr_language.change<br/>→ handle_language_selection()"]
        DeviceChange["gr_device.change<br/>→ handle_device_selection()"]
        EngineChange["gr_tts_engine_list.change<br/>→ handle_tts_engine_selection()"]
        VoiceChange["gr_voice_list.change<br/>→ handle_voice_selection()"]
        AudiobookChange["gr_audiobook_list.change<br/>→ handle_audiobook_selection()"]
    end
    
    subgraph "Action Events"
        ConvertClick["gr_convert_btn.click<br/>→ handle_convert_event()"]
        VoicePlay["gr_voice_play.click<br/>→ handle_voice_play()"]
        DownloadClick["gr_audiobook_download_btn.click<br/>→ handle_audiobook_download()"]
        DeleteClick["gr_audiobook_del_btn.click<br/>→ show_confirm_modal()"]
    end
    
    subgraph "Continuous Events"
        StateUpdate["gr_state_update.change<br/>→ handle_state_update()"]
        TimeUpdate["gr_playback_time.change<br/>→ handle_audio_timeupdate()"]
        PageLoad["app.load<br/>→ handle_page_load()"]
    end
```

### Component Dependency Map

The interface maintains complex dependencies between components. When one component changes, it may trigger updates in multiple other components.

| Trigger Component | Handler Function | Updated Components |
|-------------------|------------------|-------------------|
| `gr_ebook_file` | `handle_ebook_upload()` | `gr_session`, `gr_convert_btn` (enabled), `gr_progress` |
| `gr_language` | `handle_language_selection()` | `gr_tts_engine_list`, `gr_fine_tuned_list`, `gr_voice_list` |
| `gr_tts_engine_list` | `handle_tts_engine_selection()` | `gr_fine_tuned_list`, `gr_voice_list`, `gr_tab_xtts_params` (visible), `gr_tab_bark_params` (visible) |
| `gr_voice_file` | `handle_voice_upload()` | `gr_voice_list`, `gr_voice_play` (visible), `gr_voice_del_btn` (visible) |
| `gr_custom_model_file` | `handle_custom_model_upload()` | `gr_custom_model_list`, `gr_custom_model_del_btn` (visible) |
| `gr_convert_btn` | `handle_convert_event()` | `gr_progress`, `gr_audiobook_list`, `gr_audiobook_player`, all components (disabled) |
| `gr_output_split` | `handle_output_split()` | `gr_row_output_split_hours` (visible) |

**Component Disable/Enable Pattern** [lib/gradio.py:666-679]()

During conversion, the interface uses `disable_components()` and `enable_components()` to:
- Disable all input components when conversion starts
- Display progress updates without user interference
- Re-enable components when conversion completes or errors occur
- Maintain session context during the disabled state

**Sources:** [lib/gradio.py:666-1714](), [lib/gradio.py:1149-1222]()

---

## Styling and Custom CSS

The interface extensively customizes the default Gradio appearance using custom CSS injected into the `gr.Blocks` component.

### Theme Configuration

**Base Theme** [lib/gradio.py:32-38]()
```python
theme = gr.themes.Origin(
    primary_hue='green',
    secondary_hue='amber',
    neutral_hue='gray',
    radius_size='lg',
    font_mono=['JetBrains Mono', 'monospace', 'Consolas', 'Menlo', 'Liberation Mono']
)
```

### Key CSS Customizations

**Glass Mask Overlay** [lib/gradio.py:94-114]()

The `.gr-glass-mask` class creates a full-screen loading overlay:
- Position: Fixed, covering entire viewport (z-index: 9999)
- Background: Semi-transparent black (rgba(0,0,0,0.5))
- Display: Centered flex layout with loading message
- Animation: Fades out after 2 seconds via `.hide` class

**Component-Specific Styling**

| Element ID | CSS Purpose | Key Properties |
|------------|-------------|----------------|
| `#gr_ebook_file`, `#gr_voice_file`, `#gr_custom_model_file` | File upload appearance | Fixed height: 100px, centered content, custom button styling |
| `#gr_audiobook_player` | Audio player customization | Hides volume/settings controls, custom progress bar color |
| `#gr_progress` | Progress text display | Auto-scrolling, hidden scrollbar, orange progress bar |
| `#gr_session` | Session UUID display | Hidden scrollbar, read-only styling |
| `.small-btn`, `.small-btn-red` | Action buttons | Fixed size (60px), hover effects, active state |
| `.gr-group` | Group containers | Rounded corners, padded borders, background removal |

**Custom Scrollbar** [lib/gradio.py:41-66]()

Global scrollbar styling with:
- Width/Height: 6px
- Track: Transparent background
- Thumb: Amber color (#c09340), hover changes to orange (#ff8c00)
- Firefox compatibility via `scrollbar-width: thin`

**Modal Confirmation Styling** [lib/gradio.py:390-453]()

Custom modal dialog with:
- `.gr-modal`: Full-screen overlay (z-index: 9999)
- `.gr-modal-content`: Dark background (#333), orange border, centered layout
- `.confirm-buttons`: Flexbox button container
- `.button-green`/`.button-red`: Colored action buttons with hover states

**Sources:** [lib/gradio.py:32-454](), [lib/gradio.py:457]()

---

## Interface Launch Configuration

The Gradio interface is launched from [app.py:325-334]() with the following configuration:

```python
app.queue(
    default_concurrency_limit=interface_concurrency_limit  # Default: 1
).launch(
    debug=bool(int(os.environ.get('GRADIO_DEBUG', '0'))),
    show_error=debug_mode,  # Default: False
    favicon_path='./favicon.ico',
    server_name=interface_host,  # Default: '0.0.0.0'
    server_port=interface_port,  # Default: 7860
    share=args['share'],  # Optional public URL
    max_file_size=max_upload_size  # Default: '6GB'
)
```

**Configuration Details** [lib/conf.py:148-159]()

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `server_name` | `0.0.0.0` | Binds to all network interfaces |
| `server_port` | `7860` | Default port (checked for availability before launch) |
| `default_concurrency_limit` | `1` | Limits to 1 concurrent conversion (prevents resource contention) |
| `max_file_size` | `6GB` | Maximum upload size for ebooks, voices, and models |
| `share` | `False` (default) | Creates public Gradio.live URL when `--share` flag is used |

**Port Availability Check** [app.py:216-219]()

Before launching, the system verifies port 7860 is available using `is_port_in_use()` to prevent multiple instances.

**Sources:** [app.py:315-350](), [lib/conf.py:148-159]()

---

# Page: Voice Customization

# Voice Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/classes/argos_translator.py
- lib/classes/background_detector.py
- lib/classes/redirect_console.py
- lib/classes/subprocess_pipe.py
- lib/classes/tts_engines/common/headers.py
- lib/classes/voice_extractor.py
- lib/classes/vram_detector.py
- lib/conf_lang.py
- lib/conf_models.py

</details>



## Purpose and Scope

This document provides an overview of the three methods available for customizing voice output in ebook2audiobook: **voice cloning from audio samples**, **fine-tuned models**, and **built-in speaker selection**. It explains how these methods integrate with the TTS engine system and provides guidance on selecting the appropriate customization approach for different use cases.

For detailed implementation of the voice extraction pipeline, see [Voice Cloning and Extraction](#4.1). For information about using and uploading custom models, see [Fine-Tuned Models and Custom Models](#4.2). For a catalog of pre-configured voices, see [Built-in Voice Library](#4.3).

For TTS engine architecture and configuration, see [Text-to-Speech Engines](#2.4).

---

## Voice Customization Methods Overview

The system supports three distinct methods for customizing the voice characteristics of generated audiobooks:

| Method | Description | Engines Supporting | Setup Complexity | Quality |
|--------|-------------|-------------------|------------------|---------|
| **Voice Cloning** | Upload audio sample; system extracts voice characteristics | XTTSv2, BARK, YOURTTS | Medium (audio processing required) | High (with clean samples) |
| **Fine-Tuned Models** | Use pre-trained or custom TTS models optimized for specific voices/styles | All engines | Low to High (depends on source) | Highest (purpose-trained) |
| **Built-in Speakers** | Select from pre-configured voice personas included with each engine | XTTSv2 (52 voices), BARK (140 speakers), YOURTTS (4 voices) | None (ready to use) | Good to High |

### Voice Cloning from Audio Samples

Voice cloning allows users to upload an audio file containing a voice sample (10-30 seconds recommended). The `VoiceExtractor` class processes this sample through a pipeline that includes:

- Format validation and conversion to WAV
- Background noise detection using Voice Activity Detection (VAD)
- Optional vocal separation using Demucs (if background detected)
- Silence removal and audio trimming
- Normalization and spectral enhancement

The processed voice file is then used by compatible TTS engines to synthesize speech matching the original speaker's characteristics.

**Sources:** [lib/classes/voice_extractor.py:14-321]()

### Fine-Tuned Models

Fine-tuned models are TTS models that have been trained or fine-tuned on specific voices, languages, or speaking styles. The system supports:

- **Internal models**: Default models provided by each engine
- **Preset models**: Pre-configured models loaded via `PresetLoader`
- **Custom models**: User-uploaded model files packaged as ZIP archives

Each engine defines required files and model structure in `default_engine_settings`. For example, XTTSv2 requires `['config.json', 'model.pth', 'vocab.json', 'ref.wav']`.

**Sources:** [lib/conf_models.py:55-179]()

### Built-in Speaker Selection

Each TTS engine includes a library of pre-configured speaker voices that require no additional setup. These are defined in the `voices` dictionary within `default_engine_settings`:

- **XTTSv2**: 52 named voices (e.g., "Claribel Dervla", "Andrew Chipper")
- **BARK**: 140 language-specific speakers (e.g., "en_speaker_0" through "en_speaker_9" for English)
- **YOURTTS**: 4 voices ("Machinella-5", "ElectroMale-2", etc.)
- **VITS, FAIRSEQ, TACOTRON2**: No built-in voices (rely on voice cloning or fine-tuned models)

**Sources:** [lib/conf_models.py:73-94](), [lib/conf_models.py:104-149](), [lib/conf_models.py:177]()

---

## Voice Customization Architecture

### Integration with TTS Pipeline

```mermaid
graph TB
    UserInput["User Input<br/>(GUI/CLI)"]
    
    subgraph "Voice Configuration"
        VoiceMethod{"Voice Method<br/>Selection"}
        VoiceFile["Voice File Upload<br/>session['voice']"]
        ModelSelect["Fine-Tuned Model<br/>session['fine_tuned']"]
        SpeakerSelect["Built-in Speaker<br/>session['speaker']"]
    end
    
    subgraph "Voice Processing"
        VoiceExtractor["VoiceExtractor<br/>extract_voice()"]
        
        subgraph "Extraction Pipeline"
            ValidateFormat["_validate_format()<br/>Check audio format"]
            Convert2Wav["_convert2wav()<br/>FFmpeg conversion"]
            DetectBG["BackgroundDetector<br/>_detect_background()"]
            DemucsVoice["_demucs_voice()<br/>Vocal separation"]
            TrimClean["_trim_and_clean()<br/>Silence removal"]
            Normalize["normalize_audio()<br/>FFmpeg filters"]
        end
        
        ProcessedVoice["Processed Voice<br/>voice_dir/{name}.wav"]
    end
    
    subgraph "Model Management"
        PresetLoader["PresetLoader<br/>load_engine_presets()"]
        ModelCache["Model Cache<br/>tts_dir/models"]
        CustomModel["Custom Model ZIP<br/>Extraction & validation"]
    end
    
    subgraph "TTS Engines"
        TTSManager["TTSManager<br/>convert_sentence2audio()"]
        EngineImpl["Engine Implementation<br/>(XTTSv2/BARK/etc.)"]
    end
    
    UserInput --> VoiceMethod
    
    VoiceMethod -->|"Voice Cloning"| VoiceFile
    VoiceMethod -->|"Fine-Tuned"| ModelSelect
    VoiceMethod -->|"Built-in"| SpeakerSelect
    
    VoiceFile --> VoiceExtractor
    VoiceExtractor --> ValidateFormat
    ValidateFormat --> Convert2Wav
    Convert2Wav --> DetectBG
    DetectBG -->|"Background detected"| DemucsVoice
    DetectBG -->|"No background"| TrimClean
    DemucsVoice --> TrimClean
    TrimClean --> Normalize
    Normalize --> ProcessedVoice
    
    ModelSelect --> PresetLoader
    ModelSelect --> CustomModel
    PresetLoader --> ModelCache
    CustomModel --> ModelCache
    
    ProcessedVoice --> TTSManager
    SpeakerSelect --> TTSManager
    ModelCache --> TTSManager
    TTSManager --> EngineImpl
```

**Sources:** [lib/classes/voice_extractor.py:14-31](), [lib/classes/voice_extractor.py:282-321](), [lib/classes/tts_engines/common/preset_loader.py]() (referenced)

### Voice Method Code Mapping

```mermaid
graph LR
    subgraph "Voice Cloning Components"
        VE["VoiceExtractor<br/>voice_extractor.py"]
        BD["BackgroundDetector<br/>background_detector.py"]
        SP["SubprocessPipe<br/>subprocess_pipe.py"]
        
        VE_methods["Methods:<br/>extract_voice()<br/>_convert2wav()<br/>_demucs_voice()<br/>normalize_audio()"]
        
        VE --> VE_methods
        VE --> BD
        VE --> SP
    end
    
    subgraph "Model Management Components"
        PL["PresetLoader<br/>preset_loader.py"]
        CM["default_engine_settings<br/>conf_models.py:55-179"]
        
        PL_cache["Thread-safe cache<br/>@lru_cache"]
        
        PL --> PL_cache
        CM --> PL
    end
    
    subgraph "Built-in Voice Components"
        Voices["voices dict<br/>conf_models.py"]
        
        XTTS_voices["XTTSv2: 52 voices<br/>lines 73-94"]
        BARK_voices["BARK: 140 speakers<br/>lines 104-149"]
        YOURTTS_voices["YOURTTS: 4 voices<br/>line 177"]
        
        Voices --> XTTS_voices
        Voices --> BARK_voices
        Voices --> YOURTTS_voices
    end
    
    subgraph "Session State"
        Session["session dict<br/>(DictProxy)"]
        
        Keys["Keys:<br/>session['voice']<br/>session['fine_tuned']<br/>session['speaker']<br/>session['voice_dir']"]
        
        Session --> Keys
    end
    
    VE --> Session
    PL --> Session
    Voices --> Session
```

**Sources:** [lib/classes/voice_extractor.py:14-31](), [lib/classes/background_detector.py:11-66](), [lib/classes/subprocess_pipe.py:5-126](), [lib/conf_models.py:55-179]()

---

## Voice Selection Decision Flow

The system determines which voice customization method to use based on user input and engine capabilities:

```mermaid
flowchart TD
    Start["Start TTS<br/>Conversion"]
    
    CheckVoice{"session['voice']<br/>exists?"}
    CheckModel{"session['fine_tuned']<br/>!= 'internal'?"}
    CheckSpeaker{"session['speaker']<br/>provided?"}
    
    VoiceClone["Use Voice Cloning<br/>Load processed voice from<br/>session['voice_dir']"]
    LoadModel["Load Fine-Tuned Model<br/>from models_dir or<br/>custom_model_dir"]
    UseSpeaker["Use Built-in Speaker<br/>Load from engine's<br/>voices dict"]
    DefaultVoice["Use Engine Default<br/>Internal model +<br/>default speaker"]
    
    ExtractCheck{"Voice file<br/>processed?"}
    ExtractVoice["VoiceExtractor.<br/>extract_voice()"]
    
    ValidateModel{"Model files<br/>valid?"}
    LoadFromCache["Load from<br/>PresetLoader cache"]
    
    EngineSupport{"Engine supports<br/>voice cloning?"}
    Error["Error: Engine does not<br/>support voice cloning"]
    
    SynthesizeSpeech["TTSManager.<br/>convert_sentence2audio()<br/>with voice/model/speaker"]
    
    Start --> CheckVoice
    CheckVoice -->|Yes| ExtractCheck
    CheckVoice -->|No| CheckModel
    
    ExtractCheck -->|No| ExtractVoice
    ExtractCheck -->|Yes| EngineSupport
    ExtractVoice --> EngineSupport
    
    EngineSupport -->|Yes| VoiceClone
    EngineSupport -->|No| Error
    
    CheckModel -->|Yes| ValidateModel
    CheckModel -->|No| CheckSpeaker
    
    ValidateModel -->|Yes| LoadFromCache
    ValidateModel -->|No| LoadModel
    LoadFromCache --> LoadModel
    
    CheckSpeaker -->|Yes| UseSpeaker
    CheckSpeaker -->|No| DefaultVoice
    
    VoiceClone --> SynthesizeSpeech
    LoadModel --> SynthesizeSpeech
    UseSpeaker --> SynthesizeSpeech
    DefaultVoice --> SynthesizeSpeech
```

**Sources:** [lib/classes/voice_extractor.py:282-321](), [lib/classes/tts_engines/common/preset_loader.py]() (referenced), [lib/conf_models.py:55-179]()

---

## Engine-Specific Voice Capabilities

### Voice Method Support by Engine

| Engine | Voice Cloning | Fine-Tuned Models | Built-in Speakers | Sample Rate | Notes |
|--------|---------------|-------------------|-------------------|-------------|-------|
| **XTTSv2** | ✓ | ✓ | ✓ (52 voices) | 24000 Hz | Best voice cloning quality; requires 10-30s clean audio |
| **BARK** | ✓ | ✓ | ✓ (140 speakers) | 24000 Hz | Language-specific speakers; supports non-verbal sounds |
| **VITS** | ✓ (via VC) | ✓ | ✗ | 22050 Hz | Requires voice conversion post-processing |
| **FAIRSEQ** | ✓ (via VC) | ✓ | ✗ | 16000 Hz | 1100+ languages; uses voice conversion for cloning |
| **TACOTRON2** | ✓ (via VC) | ✓ | ✗ | 22050 Hz | Single-speaker models; voice conversion recommended |
| **YOURTTS** | ✓ | ✓ | ✓ (4 voices) | 16000 Hz | Limited language support (en, fr, pt) |

**Legend:** ✓ = Supported, ✗ = Not supported, VC = Voice Conversion required

**Sources:** [lib/conf_models.py:56-96](), [lib/conf_models.py:97-151](), [lib/conf_models.py:152-158](), [lib/conf_models.py:159-165](), [lib/conf_models.py:166-172](), [lib/conf_models.py:173-179]()

### Voice Conversion Requirements

Some engines require a two-step process for voice cloning:

1. **TTS Generation**: Generate speech using the engine's default voice
2. **Voice Conversion**: Apply voice characteristics from the sample using a voice conversion model

```mermaid
graph LR
    subgraph "Engines with Direct Voice Cloning"
        XTTS["XTTSv2"]
        BARK["BARK"]
        YOURTTS["YOURTTS"]
        
        DirectFlow["Voice Sample → TTS Engine → Output Audio"]
    end
    
    subgraph "Engines Requiring Voice Conversion"
        VITS["VITS"]
        FAIRSEQ["FAIRSEQ"]
        TACO["TACOTRON2"]
        
        VCFlow["Voice Sample → TTS Engine → Voice Converter → Output Audio"]
        
        VCModels["Voice Conversion Models<br/>TTS_VOICE_CONVERSION"]
        
        freevc24["freevc24<br/>24kHz, multilingual"]
        knnvc["knnvc<br/>16kHz, multi-dataset"]
        openvoice_v1["openvoice_v1<br/>22.05kHz"]
        openvoice_v2["openvoice_v2<br/>22.05kHz"]
        
        VCModels --> freevc24
        VCModels --> knnvc
        VCModels --> openvoice_v1
        VCModels --> openvoice_v2
        
        VCFlow --> VCModels
    end
```

**Sources:** [lib/conf_models.py:16-21](), [lib/conf_models.py:48]()

---

## Voice Requirements and Recommendations

### Voice Sample Requirements for Cloning

The `VoiceExtractor` class accepts the following audio formats:

**Supported Formats:** Defined in `voice_formats` configuration (typically includes WAV, MP3, FLAC, OGG, M4A, AAC, WMA, OPUS)

**Optimal Characteristics:**
- **Duration**: 10-30 seconds (minimum 12 seconds for most engines, 20 seconds for BARK)
- **Quality**: Clean recording with minimal background noise
- **Content**: Natural speech, preferably varied intonation
- **Format**: Any common audio format (automatically converted to WAV)
- **Channels**: Mono or stereo (automatically converted to mono)

**Sources:** [lib/classes/voice_extractor.py:32-38](), [lib/classes/voice_extractor.py:167-227](), [lib/conf.py]() (voice_formats reference)

### Sample Rate Compatibility

Each engine operates at a specific sample rate. The `VoiceExtractor` automatically resamples audio to match:

```python
# Sample rate determined from engine preset
models = load_engine_presets(session['tts_engine'])
self.samplerate = models[session['fine_tuned']]['samplerate']
```

During normalization, audio is resampled to the engine's required rate using FFmpeg.

**Sources:** [lib/classes/voice_extractor.py:29-30](), [lib/classes/voice_extractor.py:228-280]()

### VRAM and Processing Requirements

Voice customization affects memory requirements:

| Method | VRAM Impact | Processing Time | Notes |
|--------|-------------|-----------------|-------|
| **Voice Cloning** | Low (one-time extraction) | 30-90 seconds per voice | Uses Demucs if background detected (+2GB VRAM) |
| **Fine-Tuned Models** | Varies by model | Instant (loading only) | Larger models require more VRAM |
| **Built-in Speakers** | None | Instant | No additional memory overhead |

The `VRAMDetector` class monitors available memory to prevent out-of-memory errors during voice processing.

**Sources:** [lib/classes/voice_extractor.py:89-119](), [lib/classes/vram_detector.py:6-206]()

---

## Session State Management

Voice customization settings are stored in the session state:

```python
# Voice-related session keys
session['voice']              # Path to uploaded voice file
session['voice_dir']          # Directory for processed voices
session['fine_tuned']         # Selected fine-tuned model name
session['speaker']            # Selected built-in speaker name
session['custom_model']       # Path to custom model ZIP
session['custom_model_dir']   # Extracted custom model directory
session['tts_engine']         # Selected TTS engine
```

The session state is managed by `SessionContext` (see [Session Management](#2.3)) and persists across the conversion process, allowing voice settings to be accessed by all TTS operations.

**Sources:** [lib/classes/voice_extractor.py:15-31](), session state referenced throughout

---

## Next Steps

- For detailed voice extraction pipeline implementation, see [Voice Cloning and Extraction](#4.1)
- For custom model structure and upload process, see [Fine-Tuned Models and Custom Models](#4.2)
- For complete lists of available voices per engine, see [Built-in Voice Library](#4.3)
- For TTS engine configuration and parameters, see [Text-to-Speech Engines](#2.4)

---

# Page: Voice Cloning and Extraction

# Voice Cloning and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/classes/argos_translator.py
- lib/classes/background_detector.py
- lib/classes/redirect_console.py
- lib/classes/subprocess_pipe.py
- lib/classes/voice_extractor.py
- lib/classes/vram_detector.py
- models/.gitkeep
- tools/normalize_wav_file.py
- tools/normalize_wav_folder.py

</details>



This document describes the voice cloning and extraction system in ebook2audiobook, which processes audio samples to create clean voice profiles suitable for text-to-speech synthesis. The system converts uploaded voice files into normalized, background-free audio samples that TTS engines can use for voice cloning or reference.

For information about using pre-trained fine-tuned models or custom model uploads, see [Fine-Tuned Models and Custom Models](#4.2). For built-in speaker selection without custom audio, see [Built-in Voice Library](#4.3). For the overall TTS engine architecture, see [Text-to-Speech Engines](#2.4).

## Purpose and Scope

Voice extraction prepares user-uploaded audio files for TTS voice cloning by:
- Validating and converting audio formats to WAV
- Detecting and removing background noise/music
- Isolating vocal tracks from mixed audio sources
- Trimming silence and selecting optimal segments
- Normalizing audio levels and applying frequency equalization

The processed output is a clean, mono, 24kHz WAV file suitable for voice cloning with engines like XTTSv2, BARK, and VITS.

**Sources:** [lib/classes/voice_extractor.py:1-321]()

## Voice Extraction Pipeline

The voice extraction process follows a sequential pipeline with conditional branching based on background detection results:

```mermaid
flowchart TD
    Input["User uploads audio file<br/>(MP3, WAV, OGG, FLAC, etc.)"]
    Validate["VoiceExtractor._validate_format()<br/>Check file extension"]
    Convert["VoiceExtractor._convert2wav()<br/>FFmpeg: Convert to mono WAV"]
    Detect["BackgroundDetector.detect()<br/>VAD analysis"]
    Branch{"Background<br/>detected?"}
    Demucs["VoiceExtractor._demucs_voice()<br/>Demucs vocal separation"]
    Trim["VoiceExtractor._trim_and_clean()<br/>Remove silence, select best segment"]
    Normalize["VoiceExtractor.normalize_audio()<br/>FFmpeg filter chain"]
    Output["Processed voice file<br/>voice_name.wav @ 24kHz"]
    
    Input --> Validate
    Validate --> Convert
    Convert --> Detect
    Detect --> Branch
    Branch -->|"VAD ratio > 0.15"| Demucs
    Branch -->|"Clean voice"| Trim
    Demucs --> Trim
    Trim --> Normalize
    Normalize --> Output
    
    style Validate fill:#f9f9f9
    style Detect fill:#f9f9f9
    style Demucs fill:#f9f9f9
    style Trim fill:#f9f9f9
    style Normalize fill:#f9f9f9
```

**Sources:** [lib/classes/voice_extractor.py:282-321]()

## VoiceExtractor Class

The `VoiceExtractor` class orchestrates the entire voice extraction pipeline. It is instantiated with session context, the source voice file path, and a voice name identifier.

### Initialization

```mermaid
classDiagram
    class VoiceExtractor {
        +session: Any
        +voice_file: str
        +voice_name: str
        +output_dir: str
        +demucs_dir: str
        +voice_track: str
        +proc_voice_file: str
        +final_voice_file: str
        +samplerate: int
        +silence_threshold: int
        +is_gui_process: bool
        +progress_bar: gr.Progress
        +extract_voice() tuple~bool, str~
        -_validate_format() tuple~bool, str~
        -_convert2wav() tuple~bool, str~
        -_detect_background() tuple~bool, bool, str~
        -_demucs_voice() tuple~bool, str~
        -_remove_silences() AudioSegment
        -_trim_and_clean() tuple~bool, str~
        +normalize_audio() tuple~bool, str~
        -_get_audio_duration() float
    }
    
    class BackgroundDetector {
        +wav_file: str
        +device: torch.device
        +total_duration: float
        +detect() tuple~bool, dict~
        -_get_pipeline() VoiceActivityDetection
    }
    
    class SubprocessPipe {
        +cmd: list
        +is_gui_process: bool
        +total_duration: float
        +msg: str
        +process: subprocess.Popen
        -_run_process() bool
        -_emit_progress() None
    }
    
    VoiceExtractor --> BackgroundDetector : uses
    VoiceExtractor --> SubprocessPipe : uses
```

### Key Attributes

| Attribute | Purpose | Example Value |
|-----------|---------|---------------|
| `voice_file` | Path to uploaded audio file | `/tmp/session_xyz/voice_input.mp3` |
| `voice_name` | Base identifier for output files | `morgan_freeman` |
| `wav_file` | Intermediate WAV conversion | `morgan_freeman.wav` |
| `voice_track` | Demucs vocal output path | `htdemucs/morgan_freeman/vocals.wav` |
| `proc_voice_file` | Intermediate normalized file | `morgan_freeman_proc.wav` |
| `final_voice_file` | Final processed output | `morgan_freeman.wav` |
| `samplerate` | Target sample rate from preset | `24000` (Hz) |
| `silence_threshold` | dBFS threshold for silence | `-60` |

**Sources:** [lib/classes/voice_extractor.py:14-31]()

## Format Validation and Conversion

### Supported Voice Formats

The system validates uploaded files against supported audio formats defined in `lib/conf.py`:

```mermaid
graph LR
    Upload["User upload"] --> Validate["_validate_format()"]
    Validate --> Check{"Extension in<br/>voice_formats?"}
    Check -->|Yes| Convert["_convert2wav()"]
    Check -->|No| Error["Return error:<br/>Unsupported format"]
    Convert --> FFmpeg["ffmpeg -i input<br/>-ac 1<br/>output.wav"]
    FFmpeg --> WAV["Mono WAV file"]
```

The `voice_formats` list includes: `.mp3`, `.wav`, `.ogg`, `.flac`, `.m4a`, `.aac`, `.wma`, `.opus`, `.webm`, and more.

### Conversion Process

The `_convert2wav()` method uses FFmpeg with the following parameters:
- **Input:** Original uploaded file
- **Audio channels:** `-ac 1` (convert to mono)
- **Output:** Mono WAV file in `session['voice_dir']`

The conversion is monitored via `SubprocessPipe` for progress tracking and error handling.

**Sources:** [lib/classes/voice_extractor.py:32-68](), [lib/conf.py:1-100]()

## Background Detection with VAD

The `BackgroundDetector` class uses Voice Activity Detection (VAD) to determine if the audio contains background noise, music, or other non-speech content.

### Detection Architecture

```mermaid
flowchart LR
    WAV["Input WAV file"] --> Load["librosa.get_duration()"]
    Load --> Pipeline["VoiceActivityDetection<br/>pyannote.audio"]
    Pipeline --> Model["segformer_pyannote<br/>pretrained model"]
    Model --> Annotate["Segment annotation"]
    Annotate --> Calculate["Calculate<br/>non_speech_ratio"]
    Calculate --> Compare{"Ratio > 0.15?"}
    Compare -->|Yes| BGDetected["Background detected:<br/>True"]
    Compare -->|No| BGClean["Background detected:<br/>False"]
```

### VAD Pipeline Caching

The `BackgroundDetector._get_pipeline()` method implements thread-safe pipeline caching to avoid repeatedly loading the expensive VAD model:

| Step | Purpose |
|------|---------|
| Check cache | Fast path: return cached pipeline if exists |
| Acquire lock | Prevent race conditions during initialization |
| Double-check | Verify cache still empty after acquiring lock |
| Load model | `Model.from_pretrained(default_voice_detection_model)` |
| Configure | Set `min_duration_on=0.0`, `min_duration_off=0.0` |
| Cache | Store in `_PIPELINE_CACHE[device.type]` |

### Detection Output

The `detect()` method returns:
```python
(background_detected: bool, {
    "non_speech_ratio": float,
    "background_detected": bool
})
```

If `non_speech_ratio > 0.15` (default threshold), background is detected and Demucs separation will be applied.

**Sources:** [lib/classes/background_detector.py:1-66]()

## Vocal Separation with Demucs

When background audio is detected, the `_demucs_voice()` method uses Demucs (Deep Extractor for Music Sources) to isolate the vocal track.

### Demucs Execution

```mermaid
sequenceDiagram
    participant VE as VoiceExtractor
    participant SP as SubprocessPipe
    participant Demucs as demucs CLI
    participant FS as File System
    
    VE->>VE: Background detected
    VE->>Demucs: demucs --verbose<br/>--two-stems=vocals<br/>--out output_dir<br/>voice.wav
    Demucs->>SP: Progress updates via stdout
    SP->>VE: Track progress %
    Demucs->>FS: Write htdemucs/voice_name/vocals.wav
    FS->>VE: Return vocals path
    VE->>VE: Set voice_track = vocals.wav
```

### Demucs Command Structure

The command executed:
```bash
demucs --verbose --two-stems=vocals --out <output_dir> <wav_file>
```

**Output structure:**
```
output_dir/
└── htdemucs/
    └── <voice_name>/
        └── vocals.wav
```

The `--two-stems=vocals` option tells Demucs to separate only vocals from accompaniment, discarding the accompaniment track.

**Sources:** [lib/classes/voice_extractor.py:89-119]()

## Audio Trimming and Cleaning

After vocal extraction (or if no background was detected), the audio undergoes silence removal and intelligent segment selection.

### Silence Removal

The `_remove_silences()` method uses pydub to detect and remove silent segments:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `silence_threshold` | `-60` dBFS | Audio below this level is considered silence |
| `min_silence_len` | `200` ms | Minimum duration to qualify as silence |
| `keep_silence` | `300` ms | Padding to keep around non-silent chunks |

```mermaid
flowchart TD
    Audio["AudioSegment from vocals.wav"] --> Split["silence.split_on_silence()"]
    Split --> Chunks["List of non-silent chunks"]
    Chunks --> Loop["Concatenate chunks"]
    Loop --> Output["Cleaned AudioSegment"]
    Output --> Export["Export to vocals.wav"]
```

### Intelligent Segment Selection

The `_trim_and_clean()` method performs sophisticated analysis to select the best audio segment for voice cloning:

**Minimum duration requirements:**
- BARK engine: 20 seconds
- Other engines: 12 seconds

**Selection algorithm for longer audio:**

1. **Sliding window analysis:**
   - Window size: `min_required_duration`
   - Hop size: `window / 4`
   - Minimum dBFS: `silence_threshold + 10`

2. **Quality scoring:**
   - Convert audio chunk to samples
   - Compute FFT spectrum
   - Calculate spectral entropy: `-Σ(p * log₂(p))`
   - Higher entropy = more diverse frequencies = better voice sample

3. **Boundary refinement:**
   - Use `detect_nonsilent()` to find speech boundaries
   - Constrain selected window to actual speech segments

**Sources:** [lib/classes/voice_extractor.py:144-226]()

## Audio Normalization Pipeline

The `normalize_audio()` method applies a sophisticated FFmpeg filter chain to enhance voice quality and standardize audio characteristics.

### FFmpeg Filter Chain

```mermaid
graph LR
    Input["vocals.wav"] --> Gate["agate<br/>threshold=-25dB<br/>ratio=1.4"]
    Gate --> Denoise["afftdn<br/>nf=-70"]
    Denoise --> Compress["acompressor<br/>threshold=-20dB<br/>ratio=2"]
    Compress --> Loudnorm["loudnorm<br/>I=-14 TP=-3 LRA=7"]
    Loudnorm --> EQ1["equalizer f=150<br/>g=1dB"]
    EQ1 --> EQ2["equalizer f=250<br/>g=-3dB"]
    EQ2 --> EQ3["equalizer f=3000<br/>g=2dB"]
    EQ3 --> EQ4["equalizer f=5500<br/>g=-4dB"]
    EQ4 --> EQ5["equalizer f=9000<br/>g=-2dB"]
    EQ5 --> HPF["highpass f=63Hz"]
    HPF --> Resample["Resample<br/>-ar 24000"]
    Resample --> Output["voice_name.wav"]
```

### Filter Purposes

| Filter | Parameters | Purpose |
|--------|------------|---------|
| `agate` | `threshold=-25dB, ratio=1.4, attack=10, release=250` | Noise gate to suppress low-level noise |
| `afftdn` | `nf=-70` | FFT-based denoising with -70dB noise floor |
| `acompressor` | `threshold=-20dB, ratio=2, attack=80, release=200, makeup=1dB` | Dynamic range compression |
| `loudnorm` | `I=-14, TP=-3, LRA=7, linear=true` | EBU R128 loudness normalization |
| `equalizer f=150` | `t=q, w=2, g=1` | Low-mid boost for warmth |
| `equalizer f=250` | `t=q, w=2, g=-3` | Reduce muddiness |
| `equalizer f=3000` | `t=q, w=2, g=2` | Presence boost for clarity |
| `equalizer f=5500` | `t=q, w=2, g=-4` | Reduce harshness |
| `equalizer f=9000` | `t=q, w=2, g=-2` | Slight de-esser |
| `highpass` | `f=63` | Remove subsonic rumble |

### Resampling

The final step resamples audio to `default_audio_proc_samplerate` (24000 Hz by default), which is retrieved from the selected TTS engine's preset configuration.

**Sources:** [lib/classes/voice_extractor.py:228-280](), [lib/conf.py:1-100]()

## SubprocessPipe Integration

All external command execution (FFmpeg, Demucs) is handled through the `SubprocessPipe` class, which provides:

### Progress Tracking

```mermaid
sequenceDiagram
    participant VE as VoiceExtractor
    participant SP as SubprocessPipe
    participant Process as subprocess.Popen
    participant UI as Gradio Progress Bar
    
    VE->>SP: Execute command with duration
    SP->>Process: Start subprocess
    loop Monitor output
        Process->>SP: stderr/stdout line
        SP->>SP: Parse progress (time_pattern or tqdm_re)
        SP->>UI: Update progress bar
    end
    Process->>SP: Exit code
    SP->>VE: Return success/failure
```

### FFmpeg Progress Parsing

FFmpeg progress is parsed from stderr using regex pattern:
```python
time_pattern = re.compile(rb'out_time_ms=(\d+)')
percent = (current_time / total_duration) * 100
```

### Demucs Progress Parsing

Demucs uses tqdm for progress output:
```python
tqdm_re = re.compile(rb'(\d{1,3})%\|')
```

**Sources:** [lib/classes/subprocess_pipe.py:1-126]()

## Main Extraction Method

The `extract_voice()` method orchestrates the entire pipeline:

```mermaid
stateDiagram-v2
    [*] --> Validate
    Validate --> Convert: Valid format
    Validate --> Error: Invalid format
    Convert --> DetectBG: Conversion OK
    Convert --> Error: Conversion failed
    DetectBG --> CheckBG: Detection OK
    DetectBG --> Error: Detection failed
    CheckBG --> Demucs: Background detected
    CheckBG --> Trim: No background
    Demucs --> Trim: Separation OK
    Demucs --> Error: Separation failed
    Trim --> Normalize: Trimming OK
    Trim --> Error: Trimming failed
    Normalize --> Cleanup: Normalization OK
    Normalize --> Error: Normalization failed
    Cleanup --> [*]
    Error --> [*]
```

### Error Handling

Each step returns `(result: bool, msg: str)`:
- If `result == True`, proceed to next step
- If `result == False`, return error message immediately

### Progress Updates

When `is_gui_process == True`:
- Initialize `gr.Progress(track_tqdm=False)`
- Update progress bar after each step
- Display descriptive messages: "Converting to WAV...", "Detecting background...", etc.

### Cleanup

After completion or failure, the temporary Demucs directory is removed:
```python
shutil.rmtree(self.demucs_dir, ignore_errors=True)
```

**Sources:** [lib/classes/voice_extractor.py:282-321]()

## File Path Management

The VoiceExtractor uses several intermediate file paths during processing:

| File Path | Variable | Purpose |
|-----------|----------|---------|
| `<voice_dir>/<name>.wav` | `wav_file` | Initial WAV conversion output |
| `<voice_dir>/htdemucs/<name>/vocals.wav` | `voice_track` | Demucs vocal separation output |
| `<voice_dir>/<name>_proc.wav` | `proc_voice_file` | Intermediate normalized file |
| `<voice_dir>/<name>.wav` | `final_voice_file` | Final processed voice sample |

The `voice_dir` is obtained from `session['voice_dir']` and is unique per session.

**Sources:** [lib/classes/voice_extractor.py:20-24]()

## Integration with TTS Engines

The processed voice file is used by TTS engines that support voice cloning:

### Engine Compatibility

| Engine | Voice Cloning Support | Sample Rate | Notes |
|--------|----------------------|-------------|-------|
| XTTSv2 | Yes | 24000 Hz | Primary voice cloning engine |
| BARK | Yes | 24000 Hz | Requires 20+ seconds |
| VITS | Partial | Varies | May use voice conversion |
| YOURTTS | Yes | 24000 Hz | Lightweight cloning |
| FAIRSEQ | No | N/A | Uses built-in speakers |
| TACOTRON2 | No | N/A | Uses voice conversion instead |

### Sample Rate Selection

The target sample rate is determined by the selected TTS engine and fine-tuned model:

```python
models = load_engine_presets(session['tts_engine'])
self.samplerate = models[session['fine_tuned']]['samplerate']
```

This ensures the processed voice file matches the expected input format for the TTS model.

**Sources:** [lib/classes/voice_extractor.py:29-30](), [lib/classes/tts_engines/common/preset_loader.py:1-100]()

## Standalone Normalization Tools

The codebase includes standalone utilities for voice processing outside the main application:

### normalize_wav_file.py

Processes a single audio file with the same normalization pipeline:
```bash
python tools/normalize_wav_file.py <input_file> <output_file>
```

### normalize_wav_folder.py

Batch processes all WAV files in a directory:
```bash
python tools/normalize_wav_folder.py <folder_path>
```

Both tools use the same FFmpeg filter chain as `VoiceExtractor.normalize_audio()` and support optional Demucs separation (commented out by default).

**Sources:** [tools/normalize_wav_file.py:1-104](), [tools/normalize_wav_folder.py:1-106]()

---

# Page: Fine-Tuned Models and Custom Models

# Fine-Tuning Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/classes/tts_engines/bark.py
- lib/classes/tts_engines/common/audio.py
- lib/classes/tts_engines/common/headers.py
- lib/classes/tts_engines/common/preset_loader.py
- lib/classes/tts_engines/common/utils.py
- lib/classes/tts_engines/fairseq.py
- lib/classes/tts_engines/tacotron.py
- lib/classes/tts_engines/vits.py
- lib/classes/tts_engines/xtts.py
- lib/classes/tts_engines/yourtts.py
- lib/conf_lang.py
- lib/conf_models.py
- lib/core.py
- lib/gradio.py

</details>



This page documents how to use and create fine-tuned Text-to-Speech (TTS) models with ebook2audiobook. Fine-tuning allows you to customize TTS voice models for improved quality, naturalness, and voice characteristics that better match your desired narration style. For information about using existing voices without fine-tuning, see [Voice Cloning](#4.1).

## Overview of Fine-Tuning in ebook2audiobook

Fine-tuning extends the capabilities of the base TTS engines by training them on specific voice samples, resulting in more consistent and natural-sounding narration for your audiobooks.

```mermaid
flowchart TB
    subgraph "Fine-Tuning Process"
        audioData["Voice Sample Data"] --> preprocessing["Audio Preprocessing"]
        preprocessing --> training["Model Training"]
        baseTTS["Base TTS Model"] --> training
        training --> fineTuned["Fine-Tuned Model"]
    end

    subgraph "Usage in ebook2audiobook"
        fineTuned --> modelImport["Model Import"]
        modelImport --> conversion["Text-to-Speech Conversion"]
        ebook["eBook Text"] --> conversion
        conversion --> audiobook["Audiobook"]
    end
```

Sources: README.md:418-422, README_KR.md:418-431

## Why Fine-Tune TTS Models?

Standard TTS models provide generic voices that may not match your specific requirements. Fine-tuning offers several advantages:

| Benefit | Description |
|---------|-------------|
| Voice Consistency | More consistent speech patterns throughout longer texts |
| Personalization | Match the voice of a specific person or character |
| Accent Control | Better handling of specific accents or speaking styles |
| Improved Quality | More natural emotional inflection and prosody |
| Specialized Vocabulary | Better pronunciation of domain-specific terms |

Sources: README.md:90-93, README.md:432-442

## Supported Fine-Tuning Methods

Currently, the system primarily supports fine-tuning of XTTS (XTTSv2) models:

```mermaid
graph TD
    subgraph "ebook2audiobook TTS Engine Hierarchy"
        TTSEngines["TTS Engines"] --> XTTS["Coqui XTTSv2"]
        TTSEngines --> Bark["Bark"]
        TTSEngines --> VITS["VITS"]
        TTSEngines --> Fairseq["Fairseq"]
        TTSEngines --> YourTTS["YourTTS"]
    end
    
    subgraph "Fine-Tuning Support"
        XTTS --> |"Primary fine-tuning support"| XTTSFineTuning["XTTS Fine-Tuning"]
        XTTSFineTuning --> WebUI["XTTS-FineTune-WebUI"]
        WebUI --> HuggingFace["Hugging Face Space"]
        WebUI --> Kaggle["Kaggle Notebook"]
        WebUI --> Colab["Google Colab"]
    end
```

Sources: README.md:110-113, README.md:417-422, README_KR.md:420-422

## Using Fine-Tuned Models

You can use fine-tuned models with ebook2audiobook in both the web interface and command-line modes.

### Web Interface

In the Gradio web interface, you can upload a fine-tuned model in ZIP format through the dedicated model selection section.

### Command Line Usage

To use a fine-tuned model via the command line:

```bash
# Using a local fine-tuned model file
./ebook2audiobook.sh --headless --ebook <ebook_file_path> --fine_tuned <fine_tuned_model_path>

# Using a custom model ZIP
./ebook2audiobook.sh --headless --ebook <ebook_file_path> --custom_model <custom_model_zip_path>
```

The `--fine_tuned` parameter points to a fine-tuned model path on your system, while `--custom_model` can be used to load a custom model from a ZIP file containing all required model files.

Sources: README.md:163-177, README.md:238-242

## Fine-Tuned Model Structure

A proper fine-tuned model package for XTTS must include several essential files:

```mermaid
graph LR
    subgraph "XTTS Fine-Tuned Model Package"
        ZIP["model_name.zip"] --> config["config.json"]
        ZIP --> model["model.pth"]
        ZIP --> vocab["vocab.json"]
        ZIP --> ref["ref.wav"]
    end
```

The `ref.wav` file contains a reference voice sample that the model was fine-tuned on, which serves as a voice template.

Sources: README.md:164-177, README.md:426-431

## Fine-Tuned TTS Model Collection

The ebook2audiobook project maintains a collection of pre-made fine-tuned TTS models that you can use directly with your audiobook conversions.

```mermaid
graph TD
    subgraph "Fine-Tuned Model Repository Structure"
        repo["HuggingFace Repository"] --> models["Fine-Tuned Models"]
        models --> attenborough["David Attenborough"]
        models --> rainyDay["Rainy Day Voice"]
        models --> others["Other Voice Models"]
    end
    
    subgraph "Model Contents"
        model["Fine-Tuned Model"] --> zip["Finished_model_files.zip"]
        model --> refWav["ref.wav"]
        zip --> modelPth["model.pth"]
        zip --> configJson["config.json"]
        zip --> vocabJson["vocab.json"]
    end
```

The fine-tuned models are available at the [Hugging Face repository](https://huggingface.co/drewThomasson/fineTunedTTSModels/tree/main).

Sources: README.md:424-431, README_KR.md:428-431

## Creating Your Own Fine-Tuned Models

There are several ways to create your own fine-tuned XTTS models.

### Using xtts-finetune-webui

The system leverages the `xtts-finetune-webui` project for fine-tuning XTTS models through a user-friendly interface.

```mermaid
flowchart TB
    subgraph "Fine-Tuning Workflow"
        audioFiles["Voice Audio Files"] --> audioPrepare["Audio Preparation"]
        audioPrepare --> denoise["Denoising (Optional)"]
        denoise --> segment["Audio Segmentation"]
        segment --> training["Model Training"]
        training --> export["Export Fine-Tuned Model"]
    end
    
    subgraph "Platforms"
        huggingface["Hugging Face\nxtts-finetune-webui-gpu"] 
        kaggle["Kaggle\nxtts-finetune-webui"]
        colab["Google Colab\nxtts-finetune-webui"]
    end
    
    export --> zip["Finished_model_files.zip"]
    export --> refWav["ref.wav"]
```

Sources: README.md:417-422, README_KR.md:420-422

### Available Fine-Tuning Platforms

You can fine-tune your XTTS models using different platforms based on your requirements:

| Platform | Advantages | Use Case |
|----------|------------|----------|
| [Hugging Face Space](https://huggingface.co/spaces/drewThomasson/xtts-finetune-webui-gpu) | GPU available for rent, user-friendly interface | When you need dedicated GPU resources |
| [Kaggle](https://github.com/DrewThomasson/ebook2audiobook/blob/v25/Notebooks/finetune/xtts/kaggle-xtts-finetune-webui-gradio-gui.ipynb) | Free GPU allocation, persistent storage | For more complex fine-tuning tasks |
| [Google Colab](https://colab.research.google.com/github/DrewThomasson/ebook2audiobook/blob/v25/Notebooks/finetune/xtts/colab_xtts_finetune_webui.ipynb) | Accessible, good for quick tests | For initial experimentation |

Sources: README.md:418-422, README_KR.md:423-426

## Audio Data Preparation

High-quality training data is crucial for creating effective fine-tuned models.

### Denoising Training Data

The project offers a dedicated tool for denoising audio samples before fine-tuning:

```mermaid
flowchart LR
    subgraph "Audio Preprocessing Pipeline"
        rawAudio["Raw Audio\nRecordings"] --> denoising["DeepFilterNet2\nDenoising"]
        denoising --> normalization["Audio\nNormalization"]
        normalization --> segmentation["Audio\nSegmentation"]
        segmentation --> trainingData["Processed\nTraining Data"]
    end
```

You can access the DeepFilterNet2 denoising tool at the [dedicated Hugging Face Space](https://huggingface.co/spaces/drewThomasson/DeepFilterNet2_no_limit).

Sources: README.md:423-424, README_KR.md:425-426

## Integration with ebook2audiobook

The fine-tuned models integrate directly with the ebook2audiobook conversion pipeline.

```mermaid
graph TD
    subgraph "ebook2audiobook System"
        app["app.py"] --> TTSManager["TTSManager Class"]
        
        subgraph "Custom Model Integration"
            TTSManager --> customModelCheck["Check for\nCustom Model"]
            customModelCheck -->|"--custom_model"| loadCustom["Load Custom Model\nfrom ZIP"]
            customModelCheck -->|"--fine_tuned"| loadFineTuned["Load Fine-Tuned\nModel from Path"]
            loadCustom --> TTSEngine["TTS Engine"]
            loadFineTuned --> TTSEngine
        end
        
        TTSEngine --> audioGeneration["Audio Generation"]
        
        subgraph "Model Parameters"
            TTSEngine --> temperature["Temperature"]
            TTSEngine --> topK["Top-K Sampling"]
            TTSEngine --> topP["Top-P Sampling"]
            TTSEngine --> lengthPenalty["Length Penalty"]
            TTSEngine --> repetitionPenalty["Repetition Penalty"]
        end
    end
```

Sources: README.md:226-264, README.md:293-299

## Command Line Parameters for Fine-Tuned Models

When using fine-tuned models with the headless mode, several parameters allow you to control the behavior of the TTS engine:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--fine_tuned` | Path to the fine-tuned model | Built-in model |
| `--custom_model` | Path to a custom model ZIP file | None |
| `--temperature` | Controls randomness of audio generation | From config.json |
| `--length_penalty` | Penalty applied to the autoregressive decoder | From config.json |
| `--repetition_penalty` | Prevents repetition in the generated audio | From config.json |
| `--top_k` | Controls sampling diversity | From config.json |
| `--top_p` | Controls sampling diversity | 0.85 |
| `--speed` | Speed factor for speech generation | From config.json |

Sources: README.md:238-264

## Best Practices for Fine-Tuning

To achieve optimal results when fine-tuning your TTS models:

1. **Use high-quality recordings** - Ensure your voice samples are recorded in a quiet environment with minimal background noise
2. **Preprocess your audio data** - Use the denoising tools to clean your recordings
3. **Use sufficient training data** - More high-quality samples generally produce better results
4. **Maintain consistent recording conditions** - Use the same microphone and speaking style for all recordings
5. **Test with various hyperparameters** - Experiment with different learning rates and training epochs

Sources: README.md:423-424, README_KR.md:425-426

## Troubleshooting Fine-Tuned Models

If you encounter issues with fine-tuned models:

| Issue | Possible Solution |
|-------|------------------|
| Model not loading | Ensure the ZIP contains all required files (config.json, model.pth, vocab.json) |
| Poor voice quality | Try a different reference audio file (ref.wav) |
| Slow generation | Adjust top_k and top_p parameters for faster generation |
| Model crash | Check if your model is compatible with your current version of ebook2audiobook |

Sources: README.md:407-415, README.md:445-452

## Conclusion

Fine-tuning TTS models allows you to create personalized, high-quality voices for your audiobooks. The ebook2audiobook system provides multiple ways to both use existing fine-tuned models and create your own through its integration with xtts-finetune-webui.

Whether you choose to use the pre-made fine-tuned models from the collection or create your own custom voices, this capability significantly enhances the personalization of your generated audiobooks.

---

# Page: Built-in Voice Library

# Built-in Voice Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/classes/tts_engines/common/headers.py
- lib/conf_lang.py
- lib/conf_models.py
- models/.gitkeep
- tools/normalize_wav_file.py
- tools/normalize_wav_folder.py

</details>



This page documents the pre-packaged speaker voices available for each TTS engine in the ebook2audiobook system. Built-in voices allow users to generate audiobooks without providing custom voice samples or fine-tuned models. For information about using custom voice samples, see [Voice Cloning and Extraction](#4.1). For fine-tuned models, see [Fine-Tuned Models and Custom Models](#4.2).

---

## Overview of Built-in Voice Availability

The ebook2audiobook system includes three TTS engines with built-in voice libraries. The availability and characteristics vary significantly by engine:

| Engine | Built-in Voices | Languages | Voice Characteristics |
|--------|----------------|-----------|----------------------|
| **XTTSv2** | 52 | 17 | Named personas with gender variety |
| **BARK** | 140 | 13 | Numbered speakers (0-9) per language |
| **YOURTTS** | 4 | 3 | Gender-identified voices for English/Portuguese |
| **VITS** | 0 | 34 | Requires voice cloning or fine-tuned model |
| **FAIRSEQ** | 0 | 1100+ | Requires voice cloning or fine-tuned model |
| **TACOTRON2** | 0 | 7 | Requires voice cloning or fine-tuned model |

**Sources:** [lib/conf_models.py:56-179]()

---

## Voice Library Architecture

The built-in voice system uses a centralized configuration structure where each engine's voices are defined in `default_engine_settings`. The voices are stored as dictionaries mapping internal identifiers to human-readable display names.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfModels["lib/conf_models.py<br/>default_engine_settings"]
    end
    
    subgraph "XTTSv2 Voice Library"
        XTTS_Voices["52 Named Voices<br/>ClaribelDervla → 'Claribel Dervla'<br/>AndrewChipper → 'Andrew Chipper'<br/>..."]
        XTTS_Female["26 Female Voices<br/>Gracie, Tammie, Alison, etc."]
        XTTS_Male["26 Male Voices<br/>Andrew, Badr, Dionisio, etc."]
    end
    
    subgraph "BARK Voice Library"
        BARK_Voices["140 Speakers<br/>13 Languages × 10 Speakers"]
        BARK_EN["en_speaker_0 → 'Speaker 0'<br/>en_speaker_1 → 'Speaker 1'<br/>...<br/>en_speaker_9 → 'Speaker 9'"]
        BARK_DE["de_speaker_0 → 'Speaker 0'<br/>...<br/>de_speaker_9 → 'Speaker 9'"]
        BARK_ES["es_speaker_0 → 'Speaker 0'<br/>...<br/>es_speaker_9 → 'Speaker 9'"]
        BARK_Other["10 more languages<br/>fr, hi, it, ja, ko, pl, pt, ru, tr, zh"]
    end
    
    subgraph "YOURTTS Voice Library"
        YOURTTS_Voices["4 Gender-Identified Voices"]
        YOURTTS_EN["Machinella-5 → 'female-en-5'<br/>ElectroMale-2 → 'male-en-2'"]
        YOURTTS_PT["Machinella-4 → 'female-pt-4'<br/>ElectroMale-3 → 'male-pt-3'"]
    end
    
    ConfModels --> XTTS_Voices
    ConfModels --> BARK_Voices
    ConfModels --> YOURTTS_Voices
    
    XTTS_Voices --> XTTS_Female
    XTTS_Voices --> XTTS_Male
    
    BARK_Voices --> BARK_EN
    BARK_Voices --> BARK_DE
    BARK_Voices --> BARK_ES
    BARK_Voices --> BARK_Other
    
    YOURTTS_Voices --> YOURTTS_EN
    YOURTTS_Voices --> YOURTTS_PT
```

**Sources:** [lib/conf_models.py:55-180]()

---

## XTTSv2 Voice Library (52 Voices)

XTTSv2 provides 52 pre-trained speaker voices with distinctive persona names. These voices are multilingual and work across all 17 supported XTTSv2 languages (Arabic, Czech, German, English, French, Hindi, Hungarian, Italian, Japanese, Korean, Dutch, Polish, Portuguese, Russian, Spanish, Turkish, Chinese).

### Voice Organization

The voices follow a naming convention where the internal identifier is a concatenated CamelCase version of the display name:

```mermaid
graph LR
    subgraph "Female Voices - 26 Total"
        F1["ClaribelDervla<br/>'Claribel Dervla'"]
        F2["DaisyStudious<br/>'Daisy Studious'"]
        F3["GracieWise<br/>'Gracie Wise'"]
        F4["TammieEma<br/>'Tammie Ema'"]
        F_More["22 more female voices..."]
    end
    
    subgraph "Male Voices - 26 Total"
        M1["AndrewChipper<br/>'Andrew Chipper'"]
        M2["BadrOdhiambo<br/>'Badr Odhiambo'"]
        M3["DionisioSchuyler<br/>'Dionisio Schuyler'"]
        M4["RoystonMin<br/>'Royston Min'"]
        M_More["22 more male voices..."]
    end
```

### Complete XTTSv2 Voice List

**Female Voices (26):**

| Internal Name | Display Name |
|--------------|--------------|
| `ClaribelDervla` | Claribel Dervla |
| `DaisyStudious` | Daisy Studious |
| `GracieWise` | Gracie Wise |
| `TammieEma` | Tammie Ema |
| `AlisonDietlinde` | Alison Dietlinde |
| `AnaFlorence` | Ana Florence |
| `AnnmarieNele` | Annmarie Nele |
| `AsyaAnara` | Asya Anara |
| `BrendaStern` | Brenda Stern |
| `GittaNikolina` | Gitta Nikolina |
| `HenrietteUsha` | Henriette Usha |
| `SofiaHellen` | Sofia Hellen |
| `TammyGrit` | Tammy Grit |
| `TanjaAdelina` | Tanja Adelina |
| `VjollcaJohnnie` | Vjollca Johnnie |
| `NovaHogarth` | Nova Hogarth |
| `MajaRuoho` | Maja Ruoho |
| `UtaObando` | Uta Obando |
| `LidiyaSzekeres` | Lidiya Szekeres |
| `ChandraMacFarland` | Chandra MacFarland |
| `SzofiGranger` | Szofi Granger |
| `CamillaHolmström` | Camilla Holmström |
| `LilyaStainthorpe` | Lilya Stainthorpe |
| `ZofijaKendrick` | Zofija Kendrick |
| `NarelleMoon` | Narelle Moon |
| `BarboraMacLean` | Barbora MacLean |

**Male Voices (26):**

| Internal Name | Display Name |
|--------------|--------------|
| `AndrewChipper` | Andrew Chipper |
| `BadrOdhiambo` | Badr Odhiambo |
| `DionisioSchuyler` | Dionisio Schuyler |
| `RoystonMin` | Royston Min |
| `ViktorEka` | Viktor Eka |
| `AbrahanMack` | Abrahan Mack |
| `AddeMichal` | Adde Michal |
| `BaldurSanjin` | Baldur Sanjin |
| `CraigGutsy` | Craig Gutsy |
| `DamienBlack` | Damien Black |
| `GilbertoMathias` | Gilberto Mathias |
| `IlkinUrbano` | Ilkin Urbano |
| `KazuhikoAtallah` | Kazuhiko Atallah |
| `LudvigMilivoj` | Ludvig Milivoj |
| `SuadQasim` | Suad Qasim |
| `TorcullDiarmuid` | Torcull Diarmuid |
| `ViktorMenelaos` | Viktor Menelaos |
| `ZacharieAimilios` | Zacharie Aimilios |
| `AlexandraHisakawa` | Alexandra Hisakawa |
| `AlmaMaría` | Alma María |
| `RosemaryOkafor` | Rosemary Okafor |
| `IgeBehringer` | Ige Behringer |
| `FilipTraverse` | Filip Traverse |
| `DamjanChapman` | Damjan Chapman |
| `WulfCarlevaro` | Wulf Carlevaro |
| `AaronDreschner` | Aaron Dreschner |

And 5 more: `KumarDahl`, `EugenioMataracı`, `FerranSimen`, `XavierHayasaka`, `LuisMoray`, `MarcosRudaski`.

**Sources:** [lib/conf_models.py:73-94]()

---

## BARK Voice Library (140 Speakers)

BARK provides 10 numbered speakers for each of its 13 supported languages, totaling 140 distinct voices. Unlike XTTSv2's named personas, BARK uses a systematic `{language_code}_speaker_{number}` naming convention.

### Language-Speaker Matrix

```mermaid
graph TB
    subgraph "BARK Voice Organization"
        BARK["140 Total Speakers<br/>13 Languages × 10 Speakers"]
    end
    
    subgraph "Language Groups"
        Germanic["Germanic Languages<br/>de: German<br/>en: English<br/>13 Languages Total"]
        Romance["Romance Languages<br/>es: Spanish<br/>fr: French<br/>it: Italian<br/>pt: Portuguese"]
        Asian["Asian Languages<br/>hi: Hindi<br/>ja: Japanese<br/>ko: Korean<br/>zh: Chinese"]
        Other["Other Languages<br/>pl: Polish<br/>ru: Russian<br/>tr: Turkish"]
    end
    
    subgraph "Speaker Pattern Example - English"
        EN0["en_speaker_0"]
        EN1["en_speaker_1"]
        EN2["en_speaker_2"]
        ENDots["..."]
        EN9["en_speaker_9"]
    end
    
    BARK --> Germanic
    BARK --> Romance
    BARK --> Asian
    BARK --> Other
    
    Germanic --> EN0
    EN0 --> EN1
    EN1 --> EN2
    EN2 --> ENDots
    ENDots --> EN9
```

### BARK Language Support

| Language Code | Language Name | Speaker Range |
|---------------|---------------|---------------|
| `de` | German | de_speaker_0 to de_speaker_9 |
| `en` | English | en_speaker_0 to en_speaker_9 |
| `es` | Spanish | es_speaker_0 to es_speaker_9 |
| `fr` | French | fr_speaker_0 to fr_speaker_9 |
| `hi` | Hindi | hi_speaker_0 to hi_speaker_9 |
| `it` | Italian | it_speaker_0 to it_speaker_9 |
| `ja` | Japanese | ja_speaker_0 to ja_speaker_9 |
| `ko` | Korean | ko_speaker_0 to ko_speaker_9 |
| `pl` | Polish | pl_speaker_0 to pl_speaker_9 |
| `pt` | Portuguese | pt_speaker_0 to pt_speaker_9 |
| `ru` | Russian | ru_speaker_0 to ru_speaker_9 |
| `tr` | Turkish | tr_speaker_0 to tr_speaker_9 |
| `zh` | Chinese | zh_speaker_0 to zh_speaker_9 |

### Speaker Storage

BARK speakers are stored as `.npz` files in a dedicated directory structure. Each speaker file contains the audio embeddings that define that speaker's voice characteristics.

**Sources:** [lib/conf_models.py:97-150](), [lib/conf_models.py:103]()

---

## YOURTTS Voice Library (4 Voices)

YOURTTS provides a minimal set of 4 gender-identified voices across English and Portuguese. The naming convention explicitly includes gender and language information.

```mermaid
graph LR
    subgraph "YOURTTS Voice Library"
        YOURTTS["4 Total Voices<br/>2 Languages<br/>2 Genders per Language"]
    end
    
    subgraph "English Voices"
        EN_F["Machinella-5<br/>'female-en-5'"]
        EN_M["ElectroMale-2<br/>'male-en-2'"]
    end
    
    subgraph "Portuguese Voices"
        PT_F["Machinella-4<br/>'female-pt-4'"]
        PT_M["ElectroMale-3<br/>'male-pt-3'"]
    end
    
    YOURTTS --> EN_F
    YOURTTS --> EN_M
    YOURTTS --> PT_F
    YOURTTS --> PT_M
```

### YOURTTS Voice Details

| Internal Name | Display Name | Gender | Language |
|--------------|--------------|--------|----------|
| `Machinella-5` | female-en-5 | Female | English |
| `ElectroMale-2` | male-en-2 | Male | English |
| `Machinella-4` | female-pt-4 | Female | Portuguese |
| `ElectroMale-3` | male-pt-3 | Male | Portuguese |

The French language support mentioned in the engine definition does not have pre-defined built-in voices and requires voice cloning.

**Sources:** [lib/conf_models.py:173-179]()

---

## Engines Without Built-in Voices

Three TTS engines in the system do not provide built-in voices and require either voice cloning from audio samples or fine-tuned models:

```mermaid
graph TB
    subgraph "Voice Cloning Required"
        VITS["VITS<br/>34 Languages<br/>voices: {}"]
        FAIRSEQ["FAIRSEQ<br/>1100+ Languages<br/>voices: {}"]
        TACOTRON2["TACOTRON2<br/>7 Languages<br/>voices: {}"]
    end
    
    subgraph "Voice Sources"
        Clone["Voice Cloning<br/>Upload audio sample<br/>VoiceExtractor"]
        FineTuned["Fine-Tuned Model<br/>Upload custom model ZIP<br/>Custom speakers"]
    end
    
    VITS -.->|Requires| Clone
    VITS -.->|Or| FineTuned
    FAIRSEQ -.->|Requires| Clone
    FAIRSEQ -.->|Or| FineTuned
    TACOTRON2 -.->|Requires| Clone
    TACOTRON2 -.->|Or| FineTuned
```

### VITS (34 Languages, No Built-in Voices)

VITS supports 34 languages but defines an empty `voices` dictionary. Users must provide:
- A voice audio sample for cloning, or
- A fine-tuned VITS model with custom speakers

**Sources:** [lib/conf_models.py:152-157]()

### FAIRSEQ (1100+ Languages, No Built-in Voices)

FAIRSEQ provides the widest language coverage (1100+ low-resource languages) but also requires voice cloning or fine-tuned models. The empty `voices` dictionary indicates no pre-packaged speakers.

**Sources:** [lib/conf_models.py:159-164]()

### TACOTRON2 (7 Languages, No Built-in Voices)

TACOTRON2 supports 7 languages but requires voice conversion with models like `freevc24`, `knnvc`, `openvoice_v1`, or `openvoice_v2` after the initial TTS generation. The voices must be provided through cloning or fine-tuned models.

**Sources:** [lib/conf_models.py:166-171]()

---

## Voice Naming Conventions

The system uses distinct naming patterns for different engines to organize and identify voices:

### Internal Identifier to Display Name Mapping

```mermaid
graph LR
    subgraph "XTTSv2 Convention"
        X1["CamelCase Concatenation<br/>ClaribelDervla"]
        X2["Spaced Display Name<br/>'Claribel Dervla'"]
        X1 --> X2
    end
    
    subgraph "BARK Convention"
        B1["Language_Speaker_Number<br/>en_speaker_5"]
        B2["Generic Label<br/>'Speaker 5'"]
        B1 --> B2
    end
    
    subgraph "YOURTTS Convention"
        Y1["Synthetic Name-Number<br/>Machinella-5"]
        Y2["Gender-Language-Number<br/>'female-en-5'"]
        Y1 --> Y2
    end
```

### Naming Pattern Details

**XTTSv2:**
- **Internal:** CamelCase with no spaces (e.g., `ClaribelDervla`)
- **Display:** Spaced proper names (e.g., `Claribel Dervla`)
- **Purpose:** Human-recognizable persona names for easy selection

**BARK:**
- **Internal:** `{lang}_speaker_{0-9}` (e.g., `en_speaker_3`)
- **Display:** Generic `Speaker {0-9}` (e.g., `Speaker 3`)
- **Purpose:** Language-specific systematic enumeration

**YOURTTS:**
- **Internal:** Synthetic names with numbers (e.g., `Machinella-5`, `ElectroMale-2`)
- **Display:** Gender-language-number format (e.g., `female-en-5`, `male-en-2`)
- **Purpose:** Explicit gender and language identification

**Sources:** [lib/conf_models.py:73-94](), [lib/conf_models.py:104-149](), [lib/conf_models.py:177]()

---

## Technical Implementation

### Voice Configuration Structure

The built-in voices are defined within the `default_engine_settings` dictionary, which contains engine-specific configuration including voice mappings:

```mermaid
graph TB
    subgraph "Configuration Structure"
        DES["default_engine_settings<br/>Dict[engine_name, config]"]
    end
    
    subgraph "Engine Configuration Keys"
        Repo["repo: str<br/>HuggingFace model path"]
        Lang["languages: Dict<br/>ISO-639-3 to engine codes"]
        SR["samplerate: int<br/>Audio sample rate"]
        Voices["voices: Dict<br/>internal_id → display_name"]
        Files["files: List[str]<br/>Required model files"]
        Params["Engine Parameters<br/>temperature, speed, etc."]
    end
    
    subgraph "Voice Dictionary Format"
        VoiceKey["Internal Identifier<br/>String key"]
        VoiceVal["Display Name<br/>String value"]
        VoiceKey --> VoiceVal
    end
    
    DES --> Repo
    DES --> Lang
    DES --> SR
    DES --> Voices
    DES --> Files
    DES --> Params
    
    Voices --> VoiceKey
```

### Voice Dictionary Examples

Each engine's `voices` dictionary follows this pattern:

**XTTSv2 Format:**
```python
"voices": {
    "ClaribelDervla": "Claribel Dervla",
    "DaisyStudious": "Daisy Studious",
    # ... 50 more entries
}
```

**BARK Format:**
```python
"voices": {
    "de_speaker_0": "Speaker 0",
    "de_speaker_1": "Speaker 1",
    # ... 138 more entries across 13 languages
}
```

**YOURTTS Format:**
```python
"voices": {
    "Machinella-5": "female-en-5",
    "ElectroMale-2": "male-en-2",
    "Machinella-4": "female-pt-4",
    "ElectroMale-3": "male-pt-3"
}
```

**Sources:** [lib/conf_models.py:55-180]()

### Accessing Built-in Voices

The voice configuration is loaded at module import time and stored in the global `default_engine_settings` dictionary. TTS engine implementations access their voice lists through this configuration:

1. **Module Import:** Configuration loaded from `lib/conf_models.py`
2. **Engine Selection:** User selects TTS engine
3. **Voice Retrieval:** Engine accesses `default_engine_settings[engine_name]['voices']`
4. **Voice Selection:** User selects from available voices
5. **TTS Generation:** Engine uses selected voice identifier for synthesis

The voice identifiers are passed directly to the underlying TTS models, which have been trained with these specific speaker embeddings.

**Sources:** [lib/conf_models.py:1-180](), [lib/classes/tts_engines/common/headers.py:9]()

---

## Voice Storage Location

Built-in voice files are stored in engine-specific directories within the models cache:

| Engine | Voice Files | Storage Location |
|--------|-------------|------------------|
| **XTTSv2** | Embedded in model | HuggingFace cache: `coqui/XTTS-v2` |
| **BARK** | `.npz` files | `voices_dir/__bark/` directory |
| **YOURTTS** | Embedded in model | Model weights contain embeddings |

The BARK engine explicitly defines a `speakers_path` pointing to a dedicated voice directory, while XTTSv2 and YOURTTS embed voice information within their model files.

**Sources:** [lib/conf_models.py:103](), [lib/conf.py:2]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.sh
- lib/classes/device_installer.py
- podman-compose.yml

</details>



## Purpose and Scope

This document provides an overview of the three deployment methods available for ebook2audiobook: **Native Installation**, **Docker Containerization**, and **Cloud Deployment (HuggingFace Spaces)**. It explains how users access the system through various entry points, how the deployment mode is selected, and the architectural differences between native and containerized execution.

For detailed instructions on:
- Hardware detection and PyTorch installation for specific devices, see [Hardware Detection and Device Support](#5.1)
- Step-by-step native installation procedures, see [Native Installation](#5.2)
- Docker image building and container orchestration, see [Docker Deployment](#5.3)
- Running on HuggingFace Spaces, see [Cloud Deployment](#5.4)

---

## Deployment Modes Overview

The system supports three distinct deployment approaches, each optimized for different use cases:

| Deployment Mode | Use Case | Pros | Cons |
|---|---|---|---|
| **Native Installation** | Local development, direct hardware access | Full hardware support (CUDA, ROCm, XPU, MPS, Jetson), faster startup, persistent environment | Requires manual dependency management, OS-specific setup |
| **Docker Deployment** | Server deployments, reproducible environments, multi-user scenarios | Isolated dependencies, consistent across platforms, easy updates | Limited MPS support, requires Docker installation, additional abstraction layer |
| **Cloud Deployment** | Quick testing, no local setup required, public demos | Zero installation, accessible anywhere, shareable links | CPU-only, limited resources, public exposure (on HuggingFace) |

Sources: [README.md:1-180](), [ebook2audiobook.sh:36-100](), [ebook2audiobook.cmd:37-84]()

---

## System Entry Points

Users can invoke ebook2audiobook through three distinct entry points, all of which converge on the same application runtime:

```mermaid
graph TB
    subgraph "Entry Points"
        ShScript["ebook2audiobook.sh<br/>Linux/macOS<br/>Bash/Zsh"]
        CmdScript["ebook2audiobook.cmd<br/>Windows<br/>Batch/PowerShell"]
        DirectPy["python app.py<br/>Cross-platform<br/>Direct Python"]
    end
    
    subgraph "Mode Selection"
        ParseArgs["Argument Parser<br/>--script_mode<br/>--docker_device<br/>--headless"]
        ModeCheck{"script_mode?"}
    end
    
    subgraph "Execution Paths"
        NativeFlow["NATIVE mode<br/>Host environment<br/>Conda activation"]
        DockerBuildFlow["BUILD_DOCKER mode<br/>Container build<br/>Multi-stage process"]
    end
    
    subgraph "Application Runtime"
        AppPy["app.py:main()<br/>SessionContext<br/>Core conversion logic"]
    end
    
    ShScript --> ParseArgs
    CmdScript --> ParseArgs
    DirectPy --> ParseArgs
    
    ParseArgs --> ModeCheck
    
    ModeCheck -->|"NATIVE<br/>(default)"| NativeFlow
    ModeCheck -->|"BUILD_DOCKER<br/>(--script_mode build_docker)"| DockerBuildFlow
    
    NativeFlow --> AppPy
    DockerBuildFlow --> AppPy
```

**Key Entry Point Behaviors:**

1. **Shell Scripts** ([ebook2audiobook.sh](), [ebook2audiobook.cmd]())
   - Perform platform-specific initialization
   - Install missing system dependencies via package managers
   - Create and activate isolated Python environments
   - Detect hardware and install appropriate PyTorch variants
   - Support desktop application shortcuts (GUI mode)

2. **Direct Python Execution** (`python app.py`)
   - Assumes all dependencies are pre-installed
   - Useful for custom virtual environments
   - Required for cloud deployments (HuggingFace Spaces)

Sources: [ebook2audiobook.sh:1-100](), [ebook2audiobook.cmd:1-100](), [Diagram 1](), [Diagram 2]()

---

## Mode Selection and Environment Variables

The deployment mode is controlled through command-line arguments and environment variables:

### Script Mode Parameter

The `--script_mode` parameter determines execution behavior:

```mermaid
graph LR
    Input["User Command"]
    
    subgraph "Mode Selection Logic"
        Default["No --script_mode<br/>→ NATIVE mode"]
        BuildDocker["--script_mode build_docker<br/>→ BUILD_DOCKER mode"]
        FullDocker["--script_mode full_docker<br/>→ Container runtime<br/>(set by Dockerfile)"]
    end
    
    subgraph "Native Path"
        CheckEnv["Check virtual env<br/>Must be deactivated"]
        InstallDeps["Install system dependencies<br/>Homebrew/Scoop/apt"]
        SetupConda["Setup Miniforge3<br/>Create python_env"]
        DetectHW["DeviceInstaller.detect_device()<br/>Hardware detection"]
        InstallPyTorch["install_device_packages()<br/>PyTorch + dependencies"]
        RunApp["Activate conda env<br/>python app.py"]
    end
    
    subgraph "Docker Build Path"
        DetectHWDocker["DeviceInstaller.detect_device()<br/>Host hardware scan"]
        SelectTag["Select image tag<br/>cpu/cu128/rocm/xpu/jetson"]
        BuildImage["docker build or docker compose<br/>Multi-stage Dockerfile"]
        ShowInstructions["Display run commands<br/>with device flags"]
    end
    
    Input --> Default
    Input --> BuildDocker
    
    Default --> CheckEnv
    CheckEnv --> InstallDeps
    InstallDeps --> SetupConda
    SetupConda --> DetectHW
    DetectHW --> InstallPyTorch
    InstallPyTorch --> RunApp
    
    BuildDocker --> DetectHWDocker
    DetectHWDocker --> SelectTag
    SelectTag --> BuildImage
    BuildImage --> ShowInstructions
```

**Mode Values:**

- **`NATIVE`** (default): Install dependencies on host OS, run directly
- **`build_docker`**: Build a Docker image with appropriate hardware support
- **`full_docker`**: Internal mode used by Dockerfile entrypoint

Sources: [ebook2audiobook.sh:36-100](), [ebook2audiobook.cmd:37-174](), [lib/classes/device_installer.py:22-34]()

### Environment Variables

| Variable | Purpose | Example Values |
|---|---|---|
| `DEVICE_TAG` | Force specific hardware backend | `cpu`, `cu128`, `rocm61`, `xpu`, `jetson61`, `mps` |
| `SCRIPT_DIR` | Installation directory | `/path/to/ebook2audiobook` |
| `CONDA_HOME` | Miniforge3 installation path | `~/Miniforge3` |
| `TTS_CACHE` | Model cache directory | `$SCRIPT_DIR/models` |
| `TESSDATA_PREFIX` | Tesseract OCR data | `$SCRIPT_DIR/models/tessdata` |

The `DEVICE_TAG` environment variable allows users to override automatic hardware detection:

```bash
# Force CUDA 12.8 even if different version detected
export DEVICE_TAG=cu128
./ebook2audiobook.sh --script_mode build_docker

# Force CPU mode on a system with GPU
export DEVICE_TAG=cpu
./ebook2audiobook.sh
```

Sources: [ebook2audiobook.sh:26-34](), [ebook2audiobook.cmd:84](), [lib/classes/device_installer.py:382-393]()

---

## Native vs Docker Architecture

The two primary deployment paths diverge significantly in their dependency management and execution models:

```mermaid
graph TB
    subgraph "Native Installation Path"
        NativePkgMgr["Package Manager Detection<br/>Homebrew (macOS)<br/>apt/dnf/pacman (Linux)<br/>Scoop (Windows)"]
        NativeSysDeps["System Dependencies<br/>calibre, ffmpeg, espeak-ng<br/>tesseract, nodejs, sox, cmake"]
        NativePython["Miniforge3 Setup<br/>Isolated conda environment<br/>python_env directory"]
        NativeDeviceDetect["DeviceInstaller.detect_device()<br/>Hardware scanning<br/>Runtime detection"]
        NativePyTorch["PyTorch Installation<br/>Platform-specific wheels<br/>cu128/rocm/xpu/mps variants"]
        NativeReqs["requirements.txt<br/>40+ Python packages<br/>Progressive installation"]
        NativeApp["app.py execution<br/>Direct hardware access<br/>Full feature support"]
    end
    
    subgraph "Docker Build Path"
        DockerBase["Base Image<br/>python:3.12-slim-bookworm"]
        DockerArgs["Build Arguments<br/>DEVICE_TAG, DOCKER_DEVICE_STR<br/>PYTHON_VERSION, ISO3_LANG"]
        DockerSysDeps["System Layer<br/>apt-get install<br/>gcc, ffmpeg, tesseract-ocr-{lang}"]
        DockerRust["Optional Rust<br/>INSTALL_RUST=1<br/>Cargo toolchain"]
        DockerCalibre["Calibre Installation<br/>Official installer script<br/>Library symlinks"]
        DockerScript["ebook2audiobook.sh --script_mode build_docker<br/>--docker_device '{json_data}'"]
        DockerCleanup["Cleanup Layer<br/>Remove build tools<br/>Purge caches"]
        DockerImage["Final Image<br/>ebook2audiobook:{tag}<br/>Entry: python app.py"]
    end
    
    NativePkgMgr --> NativeSysDeps
    NativeSysDeps --> NativePython
    NativePython --> NativeDeviceDetect
    NativeDeviceDetect --> NativePyTorch
    NativePyTorch --> NativeReqs
    NativeReqs --> NativeApp
    
    DockerBase --> DockerArgs
    DockerArgs --> DockerSysDeps
    DockerSysDeps --> DockerRust
    DockerRust --> DockerCalibre
    DockerCalibre --> DockerScript
    DockerScript --> DockerCleanup
    DockerCleanup --> DockerImage
```

**Key Architectural Differences:**

| Aspect | Native Installation | Docker Deployment |
|---|---|---|
| **Dependency Installation** | Progressive, user-interactive | Single build-time layer |
| **Python Environment** | Conda-managed `python_env` directory | System-wide in container |
| **Hardware Detection** | Runtime, per execution | Build-time, baked into image tag |
| **System Modifications** | Modifies host environment | Isolated container filesystem |
| **Update Process** | `git pull` + re-run script | Rebuild image or pull new version |
| **Startup Time** | ~1-2 seconds (after initial setup) | ~3-5 seconds (container init) |
| **Disk Usage** | ~5-8 GB (models not included) | ~8-12 GB per image variant |

Sources: [ebook2audiobook.sh:364-546](), [Dockerfile:1-120](), [Diagram 4]()

---

## Docker Image Variants and Tags

The Docker deployment path produces multiple specialized images, each optimized for specific hardware:

```mermaid
graph TB
    subgraph "Image Build Process"
        BuildTrigger["Build Trigger<br/>--script_mode build_docker<br/>DEVICE_TAG environment variable"]
        DeviceInfo["DeviceInstaller.check_device_info()<br/>Returns JSON: name, os, arch, pyvenv, tag"]
        TagSelection["Image Tag Selection<br/>ebook2audiobook:{tag}"]
    end
    
    subgraph "Available Image Tags"
        CPU["cpu<br/>amd64 + arm64<br/>No GPU dependencies"]
        CU118["cu118<br/>CUDA 11.8<br/>amd64 only"]
        CU128["cu128 (latest)<br/>CUDA 12.8<br/>amd64 only"]
        ROCM61["rocm61<br/>ROCm 6.1<br/>amd64 only"]
        XPU["xpu<br/>Intel oneAPI<br/>amd64 only"]
        JETSON60["jetson60<br/>JetPack 6.0<br/>arm64 only<br/>Python 3.10"]
        JETSON61["jetson61<br/>JetPack 6.1<br/>arm64 only<br/>Python 3.10"]
    end
    
    subgraph "Runtime Flags"
        CPUFlags["docker run --rm -it<br/>-p 7860:7860"]
        CUDAFlags["docker run --gpus all<br/>--rm -it -p 7860:7860"]
        ROCMFlags["docker run<br/>--device=/dev/kfd<br/>--device=/dev/dri<br/>--rm -it -p 7860:7860"]
        XPUFlags["docker run<br/>--device=/dev/dri<br/>--rm -it -p 7860:7860"]
        JETSONFlags["docker run<br/>--runtime nvidia<br/>--gpus all<br/>--rm -it -p 7860:7860"]
    end
    
    BuildTrigger --> DeviceInfo
    DeviceInfo --> TagSelection
    
    TagSelection --> CPU
    TagSelection --> CU118
    TagSelection --> CU128
    TagSelection --> ROCM61
    TagSelection --> XPU
    TagSelection --> JETSON60
    TagSelection --> JETSON61
    
    CPU --> CPUFlags
    CU118 --> CUDAFlags
    CU128 --> CUDAFlags
    ROCM61 --> ROCMFlags
    XPU --> XPUFlags
    JETSON60 --> JETSONFlags
    JETSON61 --> JETSONFlags
```

**Image Tag Naming Convention:**

- **CPU**: `cpu` - Universal fallback
- **CUDA**: `cu{major}{minor}` - e.g., `cu118` (11.8), `cu128` (12.8)
- **ROCm**: `rocm{major}{minor}` - e.g., `rocm55` (5.5), `rocm61` (6.1)
- **XPU**: `xpu` - Intel Arc/oneAPI
- **Jetson**: `jetson{major}{minor}` - e.g., `jetson60` (JetPack 6.0)
- **MPS**: Not supported in Docker (use native installation on macOS)

The `latest` tag always points to `cu128` (most common CUDA version as of 2025).

Sources: [ebook2audiobook.sh:722-772](), [ebook2audiobook.cmd:529-586](), [lib/classes/device_installer.py:59-623](), [Dockerfile:7-9]()

---

## Volume Mounts and Data Persistence

Docker containers require explicit volume mounts to persist data and access host files:

```mermaid
graph LR
    subgraph "Host Filesystem"
        HostEbooks["/host/path/ebooks<br/>Input eBook files"]
        HostAudiobooks["/host/path/audiobooks<br/>Output audiobook files"]
        HostVoices["/host/path/voices<br/>Voice cloning samples"]
        HostModels["/host/path/models<br/>Fine-tuned TTS models"]
    end
    
    subgraph "Container Filesystem"
        ContainerEbooks["/app/ebooks<br/>Mounted input"]
        ContainerAudiobooks["/app/audiobooks<br/>Mounted output<br/>(defined in Dockerfile)"]
        ContainerVoices["/app/voices<br/>Mounted voices<br/>(defined in Dockerfile)"]
        ContainerModels["/app/models<br/>Cached models<br/>(defined in Dockerfile)"]
        ContainerTmp["/app/tmp<br/>Temporary processing<br/>(defined in Dockerfile)"]
    end
    
    HostEbooks -->|"-v mount"| ContainerEbooks
    HostAudiobooks -->|"-v mount"| ContainerAudiobooks
    HostVoices -->|"-v mount"| ContainerVoices
    HostModels -->|"-v mount"| ContainerModels
```

**Default Volume Declarations:**

The Dockerfile defines five volumes for data persistence:

```dockerfile
VOLUME \
    /app/audiobooks \
    /app/voices \
    /app/models \
    /app/tmp \
    /app/ebooks
```

**Headless Mode Example:**

```bash
docker run --gpus all --rm -it \
  -v "/home/user/mybooks:/app/ebooks" \
  -v "/home/user/audiobooks:/app/audiobooks" \
  -v "/home/user/voices:/app/voices" \
  -v "/home/user/models:/app/models" \
  -p 7860:7860 \
  ebook2audiobook:cu128 \
  --headless \
  --ebook "/app/ebooks/book.epub" \
  --voice "/app/voices/narrator.mp3" \
  --custom_model "/app/models/my_model.zip"
```

**Important Notes:**

1. Without volume mounts, all data is ephemeral and lost when container stops
2. Model downloads (several GB) will re-download each run without `/app/models` mount
3. Output audiobooks require `/app/audiobooks` mount to persist on host
4. Paths inside `--ebook`, `--voice`, `--custom_model` arguments must use container paths (`/app/...`)

Sources: [Dockerfile:77-82](), [README.md:407-415](), [docker-compose.yml:29-30]()

---

## Docker Compose and Podman Support

For persistent deployments, `docker-compose.yml` and `podman-compose.yml` provide declarative container orchestration:

### Docker Compose Configuration

```yaml
services:
  ebook2audiobook:
    image: ebook2audiobook:${DEVICE_TAG:-cu128}
    build:
      context: .
      dockerfile: Dockerfile
      args:
        DEVICE_TAG: ${DEVICE_TAG:-cu128}
    container_name: ebook2audiobook
    ports:
      - "7860:7860"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    volumes:
      - .:/app:rw
    restart: unless-stopped
```

**Usage:**

```bash
# Use default CUDA 12.8 image
docker compose up -d

# Build and run specific hardware variant
DEVICE_TAG=rocm61 docker compose up -d --build

# Stop and remove container
docker compose down
```

### Podman Compose Configuration

Podman requires additional security and device configurations for rootless operation:

```yaml
services:
  ebook2audiobook:
    # ... similar to docker-compose.yml ...
    security_opt:
      - label=disable  # Required for SELinux systems (Fedora, Unraid)
    devices:
      - nvidia.com/gpu=all       # NVIDIA via CDI
      - /dev/dri:/dev/dri        # Intel XPU / AMD ROCm
      - /dev/kfd:/dev/kfd        # AMD ROCm
    group_add:
      - video
      - render
```

**Podman-Specific Requirements:**

1. **NVIDIA CDI Setup**: Requires `nvidia-container-toolkit` with CDI generation:
   ```bash
   sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml
   ```

2. **SELinux**: The `label=disable` option is required on SELinux-enabled systems

3. **Rootless Groups**: `video` and `render` groups required for GPU access

**Usage:**

```bash
# Build and run with Podman
DEVICE_TAG=cu128 podman-compose up -d

# Stop
podman-compose down
```

Sources: [docker-compose.yml:1-37](), [podman-compose.yml:1-36](), [README.md:417-425]()

---

## Deployment Decision Matrix

Choose the appropriate deployment method based on your requirements:

```mermaid
graph TD
    Start["Deployment Choice"]
    
    Q1{"Need cloud access?<br/>No local hardware?"}
    Q2{"Need multiple<br/>hardware configs?"}
    Q3{"Need full hardware<br/>acceleration?"}
    Q4{"Using macOS<br/>Apple Silicon?"}
    Q5{"Need reproducible<br/>environment?"}
    Q6{"Have Docker<br/>installed?"}
    
    HuggingFace["HuggingFace Spaces<br/>Zero setup, CPU-only<br/>Public or private space"]
    NativeMPS["Native Installation<br/>Best MPS support<br/>Direct Metal access"]
    Docker["Docker Deployment<br/>Isolated, reproducible<br/>Multi-tag support"]
    Native["Native Installation<br/>Full hardware support<br/>Fastest performance"]
    
    Start --> Q1
    Q1 -->|Yes| HuggingFace
    Q1 -->|No| Q2
    
    Q2 -->|Yes| Docker
    Q2 -->|No| Q3
    
    Q3 -->|Yes| Q4
    Q3 -->|No| Docker
    
    Q4 -->|Yes| NativeMPS
    Q4 -->|No| Q5
    
    Q5 -->|Yes| Q6
    Q5 -->|No| Native
    
    Q6 -->|Yes| Docker
    Q6 -->|No| Native
```

**Recommendation Summary:**

| Scenario | Recommended Deployment | Rationale |
|---|---|---|
| **First-time user, testing only** | HuggingFace Spaces | Zero setup required, immediate access |
| **macOS Apple Silicon (M1/M2/M3)** | Native Installation | MPS acceleration not available in Docker |
| **Linux server, multiple users** | Docker Compose | Isolated environments, easy updates |
| **Windows development** | Native Installation | Better debugging experience, full tool support |
| **CI/CD pipelines** | Docker | Reproducible builds, version pinning |
| **NVIDIA Jetson devices** | Native Installation or Docker (jetson61) | Both well-supported, Docker simpler to maintain |
| **AMD ROCm workstations** | Docker (rocm61) | Easier ROCm version management |
| **Intel Arc GPUs** | Docker (xpu) or Native | Docker recommended for oneAPI toolkit isolation |
| **CPU-only, any platform** | Docker (cpu) | Simplest cross-platform deployment |

Sources: [README.md:127-136](), [Diagram 4](), All previous sections

---

## Platform-Specific Considerations

### Windows

- **Package Manager**: Scoop is automatically installed for dependency management ([ebook2audiobook.cmd:271-293]())
- **PowerShell**: Requires PowerShell 5.1+ or PowerShell 7+ ([ebook2audiobook.cmd:8-19]())
- **Constrained Language Mode**: Not supported (corporate lockdown environments) ([ebook2audiobook.cmd:14-19]())
- **Desktop Shortcuts**: Automatically created in Start Menu and Desktop ([ebook2audiobook.cmd:177-206]())

### macOS

- **Shell**: Automatically switches from Bash to Zsh on macOS ([ebook2audiobook.sh:10-13]())
- **Package Manager**: Homebrew is installed if not present ([ebook2audiobook.sh:392-403]())
- **LLVM Dependency**: llvm@15 required for numba/llvmlite ([ebook2audiobook.sh:404-409]())
- **Application Bundle**: Creates `.app` bundle in `~/Applications` ([ebook2audiobook.sh:219-291]())

### Linux

- **Package Manager Detection**: Supports apt, dnf, yum, zypper, pacman, apk, emerge ([ebook2audiobook.sh:415-452]())
- **Unraid Support**: Special `un-get` plugin installation ([ebook2audiobook.sh:432-446]())
- **Desktop Entry**: Creates `.desktop` files for system menu integration ([ebook2audiobook.sh:293-321]())
- **Sudo Requirements**: Required for system-wide dependency installation ([ebook2audiobook.sh:133]())

Sources: [ebook2audiobook.sh:10-546](), [ebook2audiobook.cmd:1-100]()

---

## Next Steps

- For hardware detection logic and PyTorch variant selection, see [Hardware Detection and Device Support](#5.1)
- For detailed native installation procedures, see [Native Installation](#5.2)
- For Docker image building and runtime configuration, see [Docker Deployment](#5.3)
- For HuggingFace Spaces deployment, see [Cloud Deployment](#5.4)

---

# Page: Hardware Detection and Device Support

# Hardware Detection and Device Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- VERSION.txt
- app.py
- components/sitecustomize.py
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.sh
- lib/__init__.py
- lib/classes/device_installer.py
- lib/classes/tts_manager.py
- lib/conf.py
- podman-compose.yml

</details>



This document describes the hardware detection system that automatically identifies available compute devices (CPU, CUDA, ROCm, XPU, MPS, Jetson) and installs the appropriate PyTorch variant. The system enables ebook2audiobook to run efficiently across diverse hardware platforms with zero user configuration.

For information about installing the system once hardware is detected, see [Native Installation](#5.2). For Docker-based hardware detection, see [Docker Deployment](#5.3).

---

## Supported Hardware Platforms

The system supports six hardware acceleration platforms with automatic detection and PyTorch variant selection:

| Device | Platform | Architecture | OS Support | Detection Method | Tag Format |
|--------|----------|--------------|------------|------------------|------------|
| **CPU** | x86_64, ARM64 | Any | All | Always available fallback | `cpu` |
| **CUDA** | NVIDIA GPU | x86_64 | Linux, Windows, WSL2 | `nvidia-smi` + runtime check | `cu118`, `cu121`, `cu124`, `cu126`, `cu128` |
| **ROCm** | AMD GPU | x86_64 | Linux only | `rocminfo` + `/dev/kfd` | `rocm55` through `rocm64` |
| **XPU** | Intel GPU | x86_64 | Linux, Windows | `sycl-ls` or `clinfo` | `xpu` |
| **MPS** | Apple Silicon | ARM64 | macOS only | Platform detection | `mps` |
| **Jetson** | NVIDIA Tegra | ARM64 | Linux (JetPack) | `/etc/nv_tegra_release` | `jetson60`, `jetson61` |

**Version Ranges** (defined in [lib/conf.py:131-135]()):

```python
cuda_version_range = {"min": (11,8), "max": (12,8)}
rocm_version_range = {"min": (5,5), "max": (6,4)}
jetson_version_range = {"min": (6,0), "max": (6,2)}
```

**Sources:** [lib/conf.py:75-135](), [lib/classes/device_installer.py:59-717]()

---

## DeviceInstaller Class Architecture

The `DeviceInstaller` class ([lib/classes/device_installer.py:8-717]()) provides the central abstraction for hardware detection and PyTorch installation. It uses cached properties for efficient repeated queries and integrates with both native and Docker deployment modes.

```mermaid
classDiagram
    class DeviceInstaller {
        +check_platform: str @cached_property
        +check_arch: str @cached_property
        +check_hardware: tuple @cached_property
        +check_device_info(mode) str
        +get_package_version(pkg) str|bool
        +detect_platform_tag() str
        +detect_arch_tag() str
        +detect_device() tuple
        +install_device_packages(device_info_str) int
        +install_python_packages() bool
    }
    
    class DetectionFunctions {
        <<internal>>
        +has_cmd(cmd) bool
        +try_cmd(cmd) str
        +lib_version_parse(text) str|None
        +toolkit_version_compare(version, range) int|None
        +tegra_version() str
        +jetpack_version(text) tuple
        +has_amd_gpu_pci() bool
        +has_working_rocm() bool
        +has_nvidia_gpu_pci() bool
        +has_working_cuda() bool
        +has_intel_gpu_pci() bool
        +has_working_xpu() bool
        +is_wsl2() bool
    }
    
    class TorchInstaller {
        <<internal>>
        +_install_torch_package(device_info)
        +_validate_torch_installation()
        +_get_torch_url(tag, os, arch)
    }
    
    DeviceInstaller --> DetectionFunctions : uses
    DeviceInstaller --> TorchInstaller : uses
    
    note for DeviceInstaller "Main entry point called from\napp.py and shell scripts"
    note for DetectionFunctions "Platform-specific hardware\ndetection helpers"
    note for TorchInstaller "PyTorch variant installation\nbased on detected hardware"
```

**Key Methods:**

- **`check_device_info(mode)`** - Returns JSON string with device metadata: `{"name": "cuda", "os": "linux", "arch": "x86_64", "pyvenv": [3,12], "tag": "cu128", "note": "..."}`
- **`detect_device()`** - Core detection logic returning `(name, tag, msg)` tuple
- **`install_device_packages(device_info_str)`** - Installs appropriate PyTorch variant from JSON device info

**Sources:** [lib/classes/device_installer.py:8-35](), [lib/classes/device_installer.py:59-717]()

---

## Hardware Detection Flow

The detection process follows a priority order with forced override support via the `DEVICE_TAG` environment variable:

```mermaid
flowchart TD
    Start["detect_device()"] --> CheckForced{"DEVICE_TAG\nenv var set?"}
    
    CheckForced -->|Yes| ForcedTag["Parse tag\n(cu*, rocm*, jetson*, xpu, mps, cpu)"]
    ForcedTag --> ReturnForced["Return forced device\nname, tag, msg"]
    
    CheckForced -->|No| CheckJetson{"ARM64 + Tegra\ndetected?"}
    
    CheckJetson -->|Yes| ParseJetpack["Read /etc/nv_tegra_release\nParse JetPack version"]
    ParseJetpack --> ValidateJP{"JetPack >= 6.0?"}
    ValidateJP -->|Yes| ReturnJetson["Return 'jetson', 'jetson60/61', msg"]
    ValidateJP -->|No| CheckROCm
    
    CheckJetson -->|No| CheckROCm{"has_working_rocm()\nAND\nhas_amd_gpu_pci()?"}
    
    CheckROCm -->|Yes| ParseROCm["Read version from\n/opt/rocm/.info/version\nor rocminfo output"]
    ParseROCm --> ValidateROCm{"Version in\nrange 5.5-6.4?"}
    ValidateROCm -->|Yes| ReturnROCm["Return 'rocm', 'rocm##', msg"]
    ValidateROCm -->|No| CheckCUDA
    
    CheckROCm -->|No| CheckCUDA{"has_working_cuda()\nAND\n(nvidia GPU OR WSL2)?"}
    
    CheckCUDA -->|Yes| ParseCUDA["Try cudaRuntimeGetVersion()\nFallback: read CUDA_PATH/version"]
    ParseCUDA --> ValidateCUDA{"Version in\nrange 11.8-12.8?"}
    ValidateCUDA -->|Yes| ReturnCUDA["Return 'cuda', 'cu##', msg"]
    ValidateCUDA -->|No| CheckXPU
    
    CheckCUDA -->|No| CheckXPU{"has_working_xpu()\nAND\nhas_intel_gpu_pci()?"}
    
    CheckXPU -->|Yes| ParseXPU["Check sycl-ls or clinfo\nRead /opt/intel/oneapi/version.txt"]
    ParseXPU --> ReturnXPU["Return 'xpu', 'xpu', msg"]
    
    CheckXPU -->|No| CheckMPS{"macOS\nAND\nApple Silicon?"}
    
    CheckMPS -->|Yes| ReturnMPS["Return 'mps', 'mps', msg"]
    CheckMPS -->|No| ReturnCPU["Return 'cpu', 'cpu', 'fallback'"]
    
    ReturnForced --> End["devices[NAME]['found'] = True"]
    ReturnJetson --> End
    ReturnROCm --> End
    ReturnCUDA --> End
    ReturnXPU --> End
    ReturnMPS --> End
    ReturnCPU --> End
```

**Detection Priority (highest to lowest):**
1. Forced via `DEVICE_TAG` environment variable
2. Jetson (ARM64 + Tegra detection)
3. ROCm (AMD GPU with working runtime)
4. CUDA (NVIDIA GPU with working runtime)
5. XPU (Intel GPU with Level Zero/OpenCL)
6. MPS (macOS Apple Silicon)
7. CPU (universal fallback)

**Sources:** [lib/classes/device_installer.py:378-618]()

---

## Platform-Specific Detection Logic

### CUDA Detection

CUDA detection uses a two-phase approach: runtime detection via `libcudart` (preferred) and toolkit detection via version files (fallback).

**Detection Sequence** ([lib/classes/device_installer.py:473-556]()):

1. **Runtime Detection** (Primary):
   - Windows: Search for `cudart64_{major}{minor}.dll` (e.g., `cudart64_118.dll`)
   - Linux/WSL2: Load `libcudart.so`
   - Call `cudaRuntimeGetVersion()` via ctypes
   - Verify device count > 0 via `cudaGetDeviceCount()`

2. **Toolkit Detection** (Fallback):
   - Linux: `/usr/local/cuda/version.json` or `/usr/local/cuda/version.txt`
   - Windows: `%CUDA_PATH%\version.json` or `%CUDA_PATH%\version.txt`

3. **Hardware Validation**:
   - Requires `nvidia-smi -L` to list GPUs
   - Or PCI device check: vendor `0x10de`, class `0x0300`/`0x0302`
   - WSL2: Checks `/proc/version` for "microsoft" string

**Version Parsing** ([lib/classes/device_installer.py:75-136]()):
- Handles JSON format: `{"cuda": {"version": "12.4"}}`
- Handles text format: `CUDA Version 12.4.0`
- Extracts major.minor and compares against `cuda_version_range`

**Sources:** [lib/classes/device_installer.py:297-308](), [lib/classes/device_installer.py:246-286](), [lib/classes/device_installer.py:473-556]()

---

### ROCm Detection

ROCm detection requires both hardware presence and working runtime, preventing false positives on systems with AMD GPUs but no ROCm drivers.

**Detection Sequence** ([lib/classes/device_installer.py:421-470]()):

1. **Runtime Check** (Required):
   - Requires `/dev/kfd` device node
   - Executes `rocminfo` and validates output contains "agent" and "gpu"
   - Guards against broken installs ("error"/"failed" in output)

2. **Version Detection**:
   - Linux: `/opt/rocm/.info/version` or `/opt/rocm/version`
   - Windows: `%ROCM_PATH%/version` or `%HIP_PATH%/.info/version`
   - Parses `ROCm version X.Y` or `HIP version X.Y`

3. **Hardware Check**:
   - PCI vendor `0x1002` or `0x1022` (AMD)
   - PCI class `0x0300` (VGA) or `0x0302` (3D)
   - Or `lspci -nn` contains AMD vendor with VGA/3D class

**Version Range Validation** ([lib/classes/device_installer.py:450-469]()):
```python
# Example: ROCm 6.1 detected
parts = version.split(".")  # ["6", "1"]
major = parts[0]            # "6"
minor = parts[1]            # "1"
tag = f'rocm{major}{minor}' # "rocm61"
```

**Platform Limitations:**
- macOS: ROCm not supported (returns False)
- Windows: Hardware may exist but runtime disabled (returns False)

**Sources:** [lib/classes/device_installer.py:225-244](), [lib/classes/device_installer.py:185-224](), [lib/classes/device_installer.py:421-470]()

---

### XPU Detection (Intel GPU)

Intel XPU detection prioritizes Level Zero runtime (preferred for Arc/Flex GPUs) with OpenCL fallback.

**Detection Sequence** ([lib/classes/device_installer.py:560-618]()):

1. **Render Node Check** (Linux):
   - Requires `/dev/dri/renderD128` device node

2. **Runtime Detection**:
   - Preferred: `sycl-ls` output contains "level-zero" and "gpu"
   - Fallback: `clinfo` output contains "intel" and "gpu"

3. **Version Detection**:
   - Linux: `/opt/intel/oneapi/version.txt` or `/opt/intel/oneapi/compiler/latest/version.txt`
   - Windows: `%ONEAPI_ROOT%\version.txt`
   - Parses oneAPI toolkit version (informational, no range check)

4. **Hardware Check**:
   - PCI vendor `0x8086` (Intel)
   - PCI class `0x0300` (VGA) or `0x0302` (3D)

**Platform Support:**
- Linux: Full support with oneAPI/Level Zero
- Windows: Supported via oneAPI drivers
- macOS: Not supported (iGPUs exist but XPU runtime unavailable)

**Sources:** [lib/classes/device_installer.py:349-376](), [lib/classes/device_installer.py:309-347](), [lib/classes/device_installer.py:560-618]()

---

### Jetson Detection (NVIDIA Tegra)

Jetson detection identifies ARM-based NVIDIA Tegra platforms and maps JetPack versions to compatible PyTorch builds.

**Detection Sequence** ([lib/classes/device_installer.py:398-417]()):

1. **Platform Check**:
   - Architecture: `aarch64` or `arm64`
   - Tegra file: `/etc/nv_tegra_release` exists
   - Or device tree: `/proc/device-tree/compatible` contains "tegra"

2. **Version Parsing** ([lib/classes/device_installer.py:161-183]()):
   ```
   # Example /etc/nv_tegra_release:
   # R36 (release), REVISION: 2.0, ...
   ```
   - Extract L4T major: `r(\d+)` → 36
   - Extract revision: `revision:\s*([\d\.]+)` → "2.0"
   - Map to JetPack:
     - L4T < 36: Unsupported (requires JetPack 6.0+)
     - Revision 2.x: JetPack 6.0 → `jetson60`
     - Revision 3.x+: JetPack 6.1+ → `jetson61`

3. **PyTorch Version Mapping** ([lib/conf.py:95-98]()):
   ```python
   jetson_torch_version_base = {
       "jetson60": "2.4.0",
       "jetson61": "2.5.0"
   }
   ```

**Special Requirements:**
- Python 3.10 enforced for Jetson ([lib/conf.py:30](), [ebook2audiobook.sh:609]())
- Requires `gfortran` for SciPy compilation ([ebook2audiobook.sh:608]())
- Custom PyTorch wheels from specialized repository

**Sources:** [lib/classes/device_installer.py:156-183](), [lib/classes/device_installer.py:398-417](), [lib/conf.py:95-98]()

---

### MPS Detection (Apple Silicon)

MPS (Metal Performance Shaders) detection is straightforward on macOS and always uses CPU elsewhere.

**Detection Logic:**
- Platform: `sys.platform == "darwin"`
- Architecture: `platform.machine()` returns `arm64`
- Returns: `('mps', 'mps', 'Apple Silicon Metal acceleration')`

**PyTorch Integration:**
- Uses standard PyTorch with MPS backend
- Falls back to CPU via `PYTORCH_ENABLE_MPS_FALLBACK=1` ([lib/conf.py:48]())
- Not exposed in Docker (Docker runs on Linux host, uses CPU)

**Limitations:**
- Intel Macs: Use CPU (MPS requires Apple Silicon)
- WSL2/Linux on Mac: Use CPU (no MPS in VMs)

**Sources:** [lib/conf.py:48](), [lib/classes/device_installer.py:618]()

---

## PyTorch Variant Selection

The system maintains a matrix mapping device tags to PyTorch installation URLs and selects packages based on detected hardware.

### Torch Matrix Configuration

**Matrix Definition** ([lib/conf.py:100-129]()):

```python
torch_matrix = {
    # CUDA variants
    "cu118": {"url": "https://download.pytorch.org/whl"},
    "cu121": {"url": "https://download.pytorch.org/whl"},
    "cu124": {"url": "https://download.pytorch.org/whl"},
    "cu126": {"url": "https://download.pytorch.org/whl"},
    "cu128": {"url": "https://download.pytorch.org/whl"},
    
    # ROCm variants
    "rocm5.5": {"url": "https://download.pytorch.org/whl"},
    "rocm6.0": {"url": "https://download.pytorch.org/whl"},
    "rocm6.1": {"url": "https://download.pytorch.org/whl"},
    "rocm6.2": {"url": "https://download.pytorch.org/whl"},
    "rocm6.3": {"url": "https://download.pytorch.org/whl"},
    "rocm6.4": {"url": "https://download.pytorch.org/whl"},
    
    # Other accelerators
    "mps": {"url": "https://download.pytorch.org/whl"},
    "xpu": {"url": "https://download.pytorch.org/whl"},
    
    # Jetson (custom repository)
    "jetson60": {"url": "https://www.e-blokos.com/whl/jetson"},
    "jetson61": {"url": "https://www.e-blokos.com/whl/jetson"}
}
```

### Installation Process

**Package Installation Flow** ([lib/classes/device_installer.py:688-717]()):

```mermaid
sequenceDiagram
    participant Script as "ebook2audiobook.sh/.cmd"
    participant App as "app.py"
    participant DI as "DeviceInstaller"
    participant PyPI as "PyPI/Custom Repos"
    
    Script->>App: Execute with args
    App->>DI: manager = DeviceInstaller()
    App->>DI: device_info_str = check_device_info(mode)
    
    DI->>DI: detect_device()
    Note over DI: Returns (name, tag, msg)
    
    DI->>DI: Construct JSON device_info
    DI-->>App: {"name":"cuda", "tag":"cu128", ...}
    
    App->>DI: install_device_packages(device_info_str)
    
    DI->>DI: Parse JSON device_info
    DI->>DI: Determine torch_url from torch_matrix[tag]
    
    alt Standard PyTorch
        DI->>PyPI: pip install torch torchvision torchaudio<br/>--index-url {torch_url}/{tag}
    else Jetson PyTorch
        DI->>PyPI: pip install torch-{version}-cp{py}-{tag}-linux_{arch}.whl
    end
    
    DI->>DI: Validate installation
    DI-->>App: exit_code (0=success, 1=failure)
    
    alt Success
        App->>Script: Continue execution
    else Failure
        App->>Script: Exit with error
    end
```

**Installation Commands** (generated dynamically):

```bash
# CUDA 12.8 on Linux x86_64, Python 3.12
pip install torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/cu128

# ROCm 6.1 on Linux x86_64, Python 3.12
pip install torch torchvision torchaudio \
    --index-url https://download.pytorch.org/whl/rocm6.1

# Jetson 6.1 on ARM64, Python 3.10
pip install torch-2.5.0-cp310-jetson61-linux_aarch64.whl \
    --index-url https://www.e-blokos.com/whl/jetson
```

**Sources:** [lib/conf.py:100-129](), [lib/classes/device_installer.py:688-717]()

---

## Device Information Format

The `check_device_info()` method returns a JSON string containing complete device metadata used for PyTorch installation and Docker image building.

**JSON Structure** ([lib/classes/device_installer.py:22-34]()):

```json
{
  "name": "cuda",
  "os": "linux",
  "arch": "x86_64",
  "pyvenv": [3, 12],
  "tag": "cu128",
  "note": "CUDA 12.8 detected"
}
```

**Field Descriptions:**

| Field | Type | Description | Example Values |
|-------|------|-------------|----------------|
| `name` | string | Hardware type identifier | `"cpu"`, `"cuda"`, `"rocm"`, `"xpu"`, `"mps"`, `"jetson"` |
| `os` | string | Platform tag for wheel selection | `"linux"`, `"win"`, `"macosx_11_0"`, `"manylinux_2_28"` |
| `arch` | string | CPU architecture | `"x86_64"`, `"amd64"`, `"aarch64"`, `"arm64"` |
| `pyvenv` | array | Python version [major, minor] | `[3, 12]`, `[3, 10]` |
| `tag` | string | Specific device variant tag | `"cu128"`, `"rocm61"`, `"jetson60"`, `"xpu"` |
| `note` | string | Human-readable detection message | Version info, warnings, or error messages |

**Mode-Specific Behavior** ([lib/classes/device_installer.py:26-33]()):

```python
if mode == NATIVE:
    os_env = 'linux' if name == 'jetson' else self.check_platform
elif mode == 'build_docker':
    os_env = 'linux' if name == 'jetson' else 'manylinux_2_28'
    pyvenv = [3,10] if tag in ['jetson60', 'jetson61'] else pyvenv
```

- **Native mode**: Uses actual platform tag for wheel compatibility
- **Docker mode**: Forces `manylinux_2_28` for container builds, Python 3.10 for Jetson

**Sources:** [lib/classes/device_installer.py:22-34]()

---

## Integration Points

### Native Installation Integration

The shell scripts invoke device detection early in the setup process to install correct dependencies before Python environment creation.

**Bash Script Flow** ([ebook2audiobook.sh:673-696]()):

```bash
function check_device_info {
    local ARG="$1"
    python3 - << EOF
from lib.classes.device_installer import DeviceInstaller
device = DeviceInstaller()
result = device.check_device_info("$ARG")
if result:
    print(result)
    raise SystemExit(0)
raise SystemExit(1)
EOF
}

function install_device_packages {
    local ARG="$1"
    python3 - "$ARG" << 'EOF'
import sys,json
from lib.classes.device_installer import DeviceInstaller
device = DeviceInstaller()
data = sys.argv[1]  # JSON string
exit_code = device.install_device_packages(data)
sys.exit(exit_code)
EOF
}
```

**Windows Script Flow** ([ebook2audiobook.cmd:470-498]()):

```batch
:check_device_info
set "arg=%~1"
"%PS_EXE%" %PS_ARGS% -Command ^
@"
python - << 'EOF'
from lib.classes.device_installer import DeviceInstaller
device = DeviceInstaller()
result = device.check_device_info(r"%arg%")
if result:
    print(result)
    raise SystemExit(0)
raise SystemExit(1)
EOF
"@
exit /b %errorlevel%
```

**Sources:** [ebook2audiobook.sh:673-696](), [ebook2audiobook.cmd:470-498]()

---

### Application Entry Point Integration

The `app.py` entry point calls device detection in native mode before GUI/headless execution.

**Detection Sequence** ([app.py:228-236]()):

```python
if args['script_mode'] == NATIVE:
    from lib.classes.device_installer import DeviceInstaller
    manager = DeviceInstaller()
    if manager.install_python_packages():
        device_info_str = manager.check_device_info(args['script_mode'])
        if manager.install_device_packages(device_info_str) == 1:
            error = f'Error: Could not installed device packages!'
            print(error)
            sys.exit(1)
```

**Flow Control:**

1. Check if running in `NATIVE` mode (not `FULL_DOCKER`)
2. Instantiate `DeviceInstaller`
3. Install base Python packages from `requirements.txt`
4. Detect device and get JSON device info
5. Install device-specific PyTorch variant
6. Exit on failure or continue to GUI/headless execution

**Sources:** [app.py:228-236]()

---

### Docker Build Integration

Docker builds invoke device detection with special `build_docker` mode to install PyTorch during image construction.

**Dockerfile Integration** ([Dockerfile:7-8](), [Dockerfile:92]()):

```dockerfile
ARG DEVICE_TAG=cu128
ARG DOCKER_DEVICE_STR='{"name": "cu128", "os": "manylinux_2_28", ...}'

# Later in build:
RUN ./ebook2audiobook.sh --script_mode build_docker --docker_device "${DOCKER_DEVICE_STR}"
```

**Build Flow:**

```mermaid
flowchart LR
    BuildArg["docker build<br/>--build-arg DEVICE_TAG=cu128"] --> Dockerfile["Dockerfile<br/>ARG DEVICE_TAG"]
    
    Dockerfile --> HostDetect{"DOCKER_DEVICE_STR<br/>provided?"}
    
    HostDetect -->|No| ScriptDetect["ebook2audiobook.sh:<br/>check_device_info('build_docker')"]
    ScriptDetect --> DeviceInfo["Return device JSON"]
    
    HostDetect -->|Yes| DeviceInfo
    
    DeviceInfo --> ScriptInstall["ebook2audiobook.sh:<br/>install_device_packages(json)"]
    ScriptInstall --> ImageReady["Docker image<br/>ebook2audiobook:cu128"]
```

**Tag-Based Device Selection** ([ebook2audiobook.sh:787-793]()):

```bash
export TAG=${DEVICE_TAG:-$(python3 -c 'import json,sys; \
    print(json.loads(sys.argv[1])["tag"])' "$device_info_str")}

if docker image inspect "${DOCKER_IMG_NAME}:${TAG}" >/dev/null 2>&1; then
    echo "[STOP] Docker image '${DOCKER_IMG_NAME}:${TAG}' already exists."
    exit 1
fi
```

**Sources:** [Dockerfile:7-8](), [Dockerfile:92](), [ebook2audiobook.sh:779-793]()

---

## Environment Variable Override

The `DEVICE_TAG` environment variable allows forced device selection, bypassing automatic detection for testing or special configurations.

**Override Syntax:**

```bash
# Force CUDA 11.8 regardless of installed version
export DEVICE_TAG=cu118
./ebook2audiobook.sh

# Force CPU mode on GPU-equipped system
export DEVICE_TAG=cpu
./ebook2audiobook.sh

# Force specific ROCm version
export DEVICE_TAG=rocm61
./ebook2audiobook.sh
```

**Detection Logic** ([lib/classes/device_installer.py:382-393]()):

```python
forced_tag = os.environ.get("DEVICE_TAG")

if forced_tag:
    tag_letters = re.match(r"[a-zA-Z]+", forced_tag)
    if tag_letters:
        tag_letters = tag_letters.group(0).lower()
        name = 'cuda' if tag_letters == 'cu' else \
               'rocm' if tag_letters == 'rocm' else \
               'jetson' if tag_letters == 'jetson' else \
               'xpu' if tag_letters == 'xpu' else \
               'mps' if tag_letters == 'mps' else 'cpu'
        devices[name.upper()]['found'] = True
        tag = forced_tag
        msg = f'Hardware forced from DEVICE_TAG={tag}'
```

**Use Cases:**
- Testing PyTorch variants without matching hardware
- Forcing CPU mode for debugging
- Building Docker images for specific platforms
- Working around detection bugs

**Sources:** [lib/classes/device_installer.py:382-393]()

---

## Version Comparison and Validation

The system validates detected toolkit versions against supported ranges and generates appropriate warnings or errors.

**Version Comparison Function** ([lib/classes/device_installer.py:138-154]()):

```python
def toolkit_version_compare(version_str: Union[str, None], 
                           version_range: dict) -> Union[int, None]:
    if version_str is None:
        return None
    
    min_tuple = tuple(version_range.get('min', (0, 0)))
    max_tuple = tuple(version_range.get('max', (0, 0)))
    
    if min_tuple == (0, 0) and max_tuple == (0, 0):
        return 0  # No range check needed
    
    parts = version_str.split('.')
    major = int(parts[0])
    minor = int(parts[1]) if len(parts) > 1 else 0
    current = (major, minor)
    
    if min_tuple != (0, 0) and current < min_tuple:
        return -1  # Too old
    if max_tuple != (0, 0) and current > max_tuple:
        return 1   # Too new
    return 0       # In range
```

**Validation Example - CUDA** ([lib/classes/device_installer.py:538-556]()):

```python
if version:
    cmp = toolkit_version_compare(version, cuda_version_range)
    min_ver = ".".join(str(part) for part in cuda_version_range["min"])
    max_ver = ".".join(str(part) for part in cuda_version_range["max"])
    
    if cmp == -1:
        msg = f'CUDA {version} < min {min_ver}. Please upgrade.'
    elif cmp == 1:
        msg = f'CUDA {version} > max {max_ver}. Falling back to CPU.'
    elif cmp == 0:
        devices['CUDA']['found'] = True
        parts = version.split(".")
        major = parts[0]
        minor = parts[1] if len(parts) > 1 else 0
        name = 'cuda'
        tag = f'cu{major}{minor}'
```

**Message Types:**

| Comparison Result | Action | Example Message |
|------------------|--------|-----------------|
| `-1` (too old) | Warn, may fall back to CPU | `CUDA 11.0 < min 11.8. Please upgrade.` |
| `1` (too new) | Warn, fall back to CPU | `CUDA 13.0 > max 12.8. Falling back to CPU.` |
| `0` (in range) | Proceed with detected version | `CUDA 12.4 detected` |
| `None` | Version not detected | `CUDA Toolkit or Runtime not installed` |

**Sources:** [lib/classes/device_installer.py:138-154](), [lib/classes/device_installer.py:538-556]()

---

# Page: Native Installation

# Native Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.egg-info/requires.txt
- ebook2audiobook.sh
- lib/classes/device_installer.py
- podman-compose.yml
- pyproject.toml
- requirements.txt
- setup.py

</details>



**Purpose**: This page documents the native installation method for ebook2audiobook, which installs the application directly on the host operating system rather than using containerization. Native installation provides the best performance and hardware integration, with automatic detection and optimization for available GPU hardware.

**Scope**: This page covers the platform-specific launcher scripts, system dependency installation, Python environment creation, and desktop integration. For hardware detection and PyTorch variant selection, see [Hardware Detection and Device Support](#5.1). For containerized deployment, see [Docker Deployment](#5.3).

---

## Installation Architecture

Native installation consists of four distinct phases executed by platform-specific launcher scripts:

```mermaid
graph TB
    Start["User Executes<br/>ebook2audiobook.sh/cmd"]
    
    subgraph Phase1["Phase 1: System Dependencies"]
        DetectPkgMgr["Detect Package Manager<br/>brew/scoop/apt/dnf/yum"]
        InstallPkgMgr["Install Package Manager<br/>if missing"]
        CheckProgs["Check Required Programs<br/>calibre ffmpeg nodejs"]
        InstallProgs["Install Missing Programs"]
    end
    
    subgraph Phase2["Phase 2: Python Environment"]
        CheckConda["Check Miniforge3"]
        InstallConda["Install Miniforge3"]
        CreateEnv["Create python_env<br/>Python 3.10-3.12"]
        InstallPyPkgs["Install requirements.txt<br/>40+ packages"]
    end
    
    subgraph Phase3["Phase 3: Hardware Optimization"]
        DetectDevice["DeviceInstaller.detect_device()<br/>CPU/CUDA/ROCm/XPU/MPS"]
        InstallPyTorch["Install PyTorch variant<br/>for detected hardware"]
        CheckSitePy["Install sitecustomize.py<br/>encoding hook"]
    end
    
    subgraph Phase4["Phase 4: Desktop Integration"]
        CheckGUI["GUI mode?<br/>--headless flag absent"]
        CreateShortcut["Create Desktop Shortcut<br/>.app/.desktop/.lnk"]
        OpenBrowser["Open Browser to<br/>http://127.0.0.1:7860"]
    end
    
    LaunchApp["Launch app.py<br/>--script_mode native"]
    
    Start --> DetectPkgMgr
    DetectPkgMgr --> InstallPkgMgr
    InstallPkgMgr --> CheckProgs
    CheckProgs --> InstallProgs
    InstallProgs --> CheckConda
    
    CheckConda --> InstallConda
    InstallConda --> CreateEnv
    CreateEnv --> InstallPyPkgs
    InstallPyPkgs --> DetectDevice
    
    DetectDevice --> InstallPyTorch
    InstallPyTorch --> CheckSitePy
    CheckSitePy --> CheckGUI
    
    CheckGUI -->|Yes| CreateShortcut
    CheckGUI -->|No| LaunchApp
    CreateShortcut --> OpenBrowser
    OpenBrowser --> LaunchApp
```

**Sources**: [ebook2audiobook.sh:1-836](), [ebook2audiobook.cmd:1-686]()

---

## Platform-Specific Launcher Scripts

The native installation system uses two entry-point scripts that detect the operating system and execute platform-appropriate installation logic:

| Script | Platforms | Shell | Key Features |
|--------|-----------|-------|--------------|
| `ebook2audiobook.sh` | macOS, Linux | bash/zsh | Auto-switches to zsh on macOS, supports 8 Linux package managers |
| `ebook2audiobook.cmd` | Windows | batch/PowerShell | UTF-8 enforcement, ANSI color support, Scoop integration |

### Unix-like Systems Script Structure

```mermaid
graph LR
    Entry["ebook2audiobook.sh"]
    
    subgraph Initialization["Initialization"]
        ZshSwitch["macOS: Switch to zsh<br/>SWITCHED_TO_ZSH=1"]
        SetVars["Set Environment Variables<br/>SCRIPT_DIR CONDA_HOME<br/>TTS_CACHE TESSDATA_PREFIX"]
        ParseArgs["Parse --arguments<br/>into associative array"]
    end
    
    subgraph Functions["Core Functions"]
        InstallProgs["install_programs()<br/>brew/apt/dnf/yum/zypper"]
        CheckConda["check_conda()<br/>Miniforge3 setup"]
        InstallPyPkgs["install_python_packages()<br/>requirements.txt"]
        CheckDevice["check_device_info()<br/>Python call to DeviceInstaller"]
        InstallDevice["install_device_packages()<br/>PyTorch installation"]
        MacApp["mac_app()<br/>.app bundle creation"]
        LinuxApp["linux_app()<br/>.desktop file creation"]
    end
    
    subgraph Execution["Execution Flow"]
        CheckVenv["Check for existing<br/>virtual environment"]
        ActivateEnv["Activate python_env<br/>conda activate"]
        LaunchApp["python app.py<br/>with forwarded args"]
    end
    
    Entry --> Initialization
    Initialization --> Functions
    Functions --> Execution
```

**Sources**: [ebook2audiobook.sh:1-43](), [ebook2audiobook.sh:142-834]()

### Windows Script Structure

The Windows launcher uses batch scripting with PowerShell integration for advanced operations:

```mermaid
graph LR
    Entry["ebook2audiobook.cmd"]
    
    subgraph Initialization["Initialization"]
        UTF8["Force UTF-8 encoding<br/>chcp 65001"]
        DetectPS["Detect PowerShell<br/>pwsh or powershell"]
        EnableANSI["Enable ANSI VT mode<br/>Registry modification"]
        SetVars["Set Environment Variables<br/>SCOOP_HOME CONDA_HOME"]
    end
    
    subgraph Functions["Core Functions"]
        ParseArgs["parse_args<br/>--key=value parsing"]
        CheckScoop["check_scoop<br/>Scoop package manager"]
        InstallProgs["install_programs<br/>scoop install"]
        CheckConda["check_conda<br/>Miniforge3 installer"]
        MakeShortcut["make_shortcut<br/>PowerShell WScript.Shell"]
        BuildGUI["build_gui<br/>Start Menu + Desktop"]
    end
    
    subgraph Execution["Dispatch Logic"]
        CheckVenv["Verify no active<br/>virtual environment"]
        ActivateConda["conda activate<br/>python_env"]
        LaunchApp["python app.py<br/>with FORWARD_ARGS"]
    end
    
    Entry --> Initialization
    Initialization --> Functions
    Functions --> Execution
```

**Sources**: [ebook2audiobook.cmd:1-110](), [ebook2audiobook.cmd:113-607]()

---

## System Dependencies Installation

### Required System Programs

Both launchers install the following system dependencies before creating the Python environment:

| Program | Purpose | Special Notes |
|---------|---------|---------------|
| `calibre` | eBook format conversion via `ebook-convert` | Custom installer on Linux [ebook2audiobook.sh:466-489]() |
| `ffmpeg` | Audio format conversion and filtering | Required for all audio processing |
| `nodejs` | Node.js runtime for certain TTS engines | Binary name is `node` [ebook2audiobook.sh:371]() |
| `espeak-ng` | Phoneme generation for TTS | Used by phonemizer |
| `sox` | Audio manipulation utilities | Audio trimming and effects |
| `tesseract` | OCR for image-based books | Installs language pack based on system locale |
| `cmake` | Build system for native extensions | Required for some Python packages |
| `cargo`/`rust` | Rust toolchain | Required for building some dependencies |

**Sources**: [ebook2audiobook.sh:46](), [ebook2audiobook.cmd:59]()

### Package Manager Matrix

```mermaid
graph TB
    subgraph macOS["macOS"]
        Homebrew["Homebrew<br/>brew install"]
        BrewInstall["Auto-install via<br/>get.scoop.sh"]
    end
    
    subgraph Windows["Windows"]
        Scoop["Scoop<br/>scoop install"]
        ScoopInstall["Auto-install via<br/>get.scoop.sh<br/>+ muggle bucket"]
    end
    
    subgraph Linux["Linux Distributions"]
        Apt["Debian/Ubuntu<br/>apt-get install"]
        Dnf["Fedora/RHEL 8+<br/>dnf install"]
        Yum["RHEL 7/CentOS<br/>yum install"]
        Zypper["openSUSE<br/>zypper install"]
        Pacman["Arch/Manjaro<br/>pacman -Sy"]
        Emerge["Gentoo<br/>emerge"]
        Apk["Alpine<br/>apk add"]
        UnGet["Unraid<br/>un-get install"]
    end
    
    Detection["Package Manager<br/>Detection"]
    
    Detection --> Homebrew
    Detection --> Scoop
    Detection --> Apt
    Detection --> Dnf
    Detection --> Yum
    Detection --> Zypper
    Detection --> Pacman
    Detection --> Emerge
    Detection --> Apk
    Detection --> UnGet
```

**Sources**: [ebook2audiobook.sh:390-546](), [ebook2audiobook.cmd:236-386]()

### Special Case: Tesseract OCR Language Packs

The installation automatically detects the system language and installs the corresponding Tesseract language pack:

```mermaid
graph LR
    GetLang["OS_LANG from<br/>LANG environment variable"]
    ISO3["get_iso3_lang()<br/>Convert to ISO-639-3<br/>en→eng de→deu"]
    InstallPack["Install tesseract-ocr-{lang}<br/>or tesseract-langpack-{lang}<br/>or tesseract-data-{lang}"]
    Verify["Verify with<br/>tesseract --list-langs"]
    
    GetLang --> ISO3
    ISO3 --> InstallPack
    InstallPack --> Verify
```

**Sources**: [ebook2audiobook.sh:336-362](), [ebook2audiobook.sh:498-531](), [ebook2audiobook.cmd:209-234]()

---

## Miniforge3 Python Environment

### Installation Process

Native installation uses Miniforge3 (a minimal conda distribution) rather than full Anaconda to reduce disk space and installation time:

| Variable | Value | Purpose |
|----------|-------|---------|
| `CONDA_HOME` | `$HOME/Miniforge3` (Unix) or `%USERPROFILE%\Miniforge3` (Windows) | Installation directory |
| `PYTHON_VERSION` | `3.12` (default), `3.11` (Intel macOS), `3.10` (Jetson) | Python version for environment |
| `PYTHON_ENV` | `python_env` | Virtual environment directory name |

```mermaid
graph TB
    CheckConda["Check for conda command<br/>and CONDA_ENV file"]
    
    subgraph Download["Download Miniforge3"]
        DetectOS["Detect OS:<br/>darwin/linux/win"]
        GetURL["Construct installer URL<br/>Miniforge3-{OS}-{ARCH}.sh/exe"]
        Download["Download installer<br/>curl/wget"]
    end
    
    subgraph Install["Install Miniforge3"]
        RunInstaller["Execute installer<br/>-b -u -p $CONDA_HOME"]
        ConfigRC["Add to shell RC<br/>~/.zshrc or ~/.bashrc"]
        SetAutoActivate["conda config<br/>--set auto_activate false"]
    end
    
    subgraph CreateEnv["Create Python Environment"]
        SelectVersion["Select Python version<br/>3.10/3.11/3.12"]
        CondaCreate["conda create --prefix<br/>./python_env python=X.Y"]
        ActivateEnv["conda activate<br/>./python_env"]
    end
    
    InstallReqs["Install requirements.txt<br/>40+ Python packages"]
    
    CheckConda -->|Missing| Download
    Download --> Install
    Install --> CreateEnv
    CreateEnv --> InstallReqs
```

**Sources**: [ebook2audiobook.sh:548-635](), [ebook2audiobook.cmd:388-438]()

### Python Version Selection Logic

The launcher selects the Python version based on platform and hardware:

```python
# From ebook2audiobook.sh:600-620
if darwin && x86_64:
    PYTHON_VERSION = "3.11"  # Intel Mac compatibility
elif jetson:
    PYTHON_VERSION = "3.10"  # Jetson JetPack requirement
else:
    PYTHON_VERSION = "3.12"  # Default for all other platforms
```

**Sources**: [ebook2audiobook.sh:600-620](), [ebook2audiobook.cmd:418-424]()

### Requirements Installation

Python packages are installed from [requirements.txt:1-37]() with progress tracking:

```mermaid
graph LR
    ReadReqs["Read requirements.txt<br/>40+ packages"]
    ParseLine["Parse each line<br/>Skip comments and blanks"]
    InstallPkg["pip install --upgrade<br/>--no-cache-dir package"]
    ShowProgress["Progress bar:<br/>[###] N/total"]
    UnidICDownload["python -m unidic download<br/>Japanese tokenizer data"]
    
    ReadReqs --> ParseLine
    ParseLine --> InstallPkg
    InstallPkg --> ShowProgress
    ShowProgress -->|Loop| ParseLine
    ParseLine -->|Done| UnidICDownload
```

**Key packages installed**:
- **TTS**: `coqui-tts[languages]==0.27.2`, `phonemizer-fork`, `demucs`
- **NLP**: `stanza==1.10.1`, `nagisa`, `jieba`, `pythainlp`
- **Audio**: `pydub`, `mutagen`, `pyannote-audio==3.4.0`
- **ML**: `torch<=2.7.1`, `torchaudio<=2.7.1` (specific version installed later)
- **Web**: `gradio==5.49.1`, `fastapi`
- **Document**: `ebooklib`, `pymupdf`, `pytesseract`

**Sources**: [ebook2audiobook.sh:645-671](), [ebook2audiobook.cmd:448-468](), [requirements.txt:1-37]()

---

## Hardware Detection and PyTorch Installation

After installing base dependencies, the launcher calls `DeviceInstaller` to detect GPU hardware and install the appropriate PyTorch variant:

```mermaid
graph TB
    CheckDevice["check_device_info()<br/>Python call"]
    
    subgraph DeviceInstaller["DeviceInstaller Class"]
        DetectHW["detect_device()<br/>Hardware detection"]
        DetectPlatform["detect_platform_tag()<br/>win/macosx/manylinux"]
        DetectArch["detect_arch_tag()<br/>x86_64/aarch64"]
    end
    
    subgraph HardwareChecks["Hardware Detection"]
        CheckJetson["Check Jetson<br/>/etc/nv_tegra_release"]
        CheckROCm["Check ROCm<br/>rocminfo + has_amd_gpu_pci()"]
        CheckCUDA["Check CUDA<br/>nvidia-smi + libcudart"]
        CheckXPU["Check XPU<br/>sycl-ls + has_intel_gpu_pci()"]
        CheckMPS["Check MPS<br/>darwin + arm64"]
        FallbackCPU["Fallback to CPU"]
    end
    
    InstallPyTorch["install_device_packages()<br/>Install PyTorch for tag"]
    SiteCustomize["Install sitecustomize.py<br/>Encoding hook"]
    
    CheckDevice --> DeviceInstaller
    DeviceInstaller --> HardwareChecks
    HardwareChecks --> InstallPyTorch
    InstallPyTorch --> SiteCustomize
```

**Device tag examples**:
- `cu128`: CUDA 12.8 on x86_64
- `rocm61`: ROCm 6.1 on x86_64
- `jetson61`: JetPack 6.1 on aarch64
- `xpu`: Intel XPU on x86_64
- `mps`: Apple Metal on arm64
- `cpu`: CPU-only on any architecture

**Sources**: [lib/classes/device_installer.py:8-623](), [ebook2audiobook.sh:673-696](), [ebook2audiobook.cmd:470-499]()

### sitecustomize.py Hook

A special encoding hook is installed to force UTF-8 encoding for all Python operations:

```mermaid
graph LR
    SourceFile["components/sitecustomize.py"]
    SitePackages["Detect site-packages path<br/>sysconfig.get_paths()['purelib']"]
    CopyHook["Copy to<br/>site-packages/sitecustomize.py"]
    AutoLoad["Automatically loaded<br/>by Python on startup"]
    
    SourceFile --> SitePackages
    SitePackages --> CopyHook
    CopyHook --> AutoLoad
```

**Sources**: [ebook2audiobook.sh:698-711](), [ebook2audiobook.cmd:500-527]()

---

## Desktop Integration

### macOS App Bundle Creation

On macOS GUI mode, the launcher creates a native `.app` bundle in `~/Applications/`:

```mermaid
graph TB
    CheckApp["Check if<br/>~/Applications/ebook2audiobook.app<br/>exists"]
    
    subgraph CreateBundle["Create App Bundle Structure"]
        MakeDirs["Create directories<br/>Contents/MacOS<br/>Contents/Resources"]
        CreateExec["Create executable script<br/>MacOS/ebook2audiobook"]
        CopyIcon["Copy icon<br/>tools/icons/mac/appIcon.icns"]
        CreatePlist["Create Info.plist<br/>Bundle metadata"]
    end
    
    CreateShortcut["Create desktop symlink<br/>~/Desktop/ebook2audiobook"]
    LaunchApp["Open browser via<br/>open_desktop_app()"]
    
    CheckApp -->|Missing| CreateBundle
    CheckApp -->|Exists| LaunchApp
    CreateBundle --> CreateShortcut
    CreateShortcut --> LaunchApp
```

**App bundle executable** [ebook2audiobook.sh:237-255]():
```bash
#!/bin/zsh
open_desktop_app  # Background process to open browser
osascript -e 'tell application "Terminal"
    do script "cd \"$SCRIPT_DIR\" && ./ebook2audiobook.sh"
    activate
end tell'
```

**Sources**: [ebook2audiobook.sh:219-291]()

### Linux Desktop Entry Creation

On Linux GUI mode, the launcher creates `.desktop` files for system integration:

```mermaid
graph TB
    CheckEntry["Check if<br/>~/.local/share/applications/ebook2audiobook.desktop<br/>exists"]
    
    subgraph CreateEntry["Create Desktop Entry"]
        MakeAppDir["Create<br/>~/.local/share/applications"]
        WriteDesktop["Write .desktop file<br/>Type=Application<br/>Exec=./ebook2audiobook.sh"]
        ChmodExec["chmod +x .desktop"]
    end
    
    CopyToDesktop["Copy to<br/>~/Desktop/ebook2audiobook.desktop"]
    UpdateDB["update-desktop-database<br/>if available"]
    LaunchApp["Open browser via<br/>open_desktop_app()"]
    
    CheckEntry -->|Missing| CreateEntry
    CheckEntry -->|Exists| LaunchApp
    CreateEntry --> CopyToDesktop
    CopyToDesktop --> UpdateDB
    UpdateDB --> LaunchApp
```

**Desktop entry format** [ebook2audiobook.sh:303-311]():
```ini
[Desktop Entry]
Type=Application
Name=ebook2audiobook
Exec=/path/to/ebook2audiobook.sh
Icon=/path/to/tools/icons/linux/appIcon
Terminal=true
Categories=Utility;
```

**Sources**: [ebook2audiobook.sh:293-321]()

### Windows Shortcut Creation

On Windows GUI mode, the launcher creates shortcuts using PowerShell's WScript.Shell COM object:

```mermaid
graph TB
    CheckGUI["Check for<br/>--headless flag"]
    
    subgraph CreateShortcuts["Create Shortcuts"]
        MakeStartMenu["Create<br/>%APPDATA%/Microsoft/Windows/Start Menu/Programs/ebook2audiobook"]
        CreateLnk["make_shortcut()<br/>PowerShell WScript.Shell"]
        DesktopShortcut["Copy to<br/>%USERPROFILE%/Desktop"]
    end
    
    subgraph Registry["Registry Integration"]
        AddUninstall["Add to<br/>HKCU/Software/Microsoft/Windows/CurrentVersion/Uninstall"]
        SetMetadata["Set DisplayName<br/>DisplayVersion<br/>DisplayIcon<br/>UninstallString"]
    end
    
    LaunchBrowser["Start PowerShell helper<br/>.bh.ps1 to open browser"]
    
    CheckGUI -->|GUI| CreateShortcuts
    CheckGUI -->|Headless| End["Skip"]
    CreateShortcuts --> Registry
    Registry --> LaunchBrowser
```

**Shortcut creation** [ebook2audiobook.cmd:178-180]():
```powershell
$s=New-Object -ComObject WScript.Shell
$sc=$s.CreateShortcut('%shortcut%')
$sc.TargetPath='cmd.exe'
$sc.Arguments='/k "cd /d "%SCRIPT_DIR%" && "%APP_FILE%""'
$sc.WorkingDirectory='%SCRIPT_DIR%'
$sc.IconLocation='%ICON_PATH%'
$sc.Save()
```

**Sources**: [ebook2audiobook.cmd:176-207]()

---

## Browser Launch Helper

For GUI mode, both launchers implement a background process that waits for the Gradio server to start on port 7860 and then opens the default browser:

```mermaid
graph LR
    StartHelper["Start background process<br/>open_desktop_app()"]
    WaitPort["Wait for port 7860<br/>nc -z 127.0.0.1 7860 (Unix)<br/>Test-NetConnection (Windows)"]
    Timeout["30 second timeout"]
    OpenBrowser["Open http://127.0.0.1:7860<br/>open/xdg-open/start"]
    
    StartHelper --> WaitPort
    WaitPort -->|Connection| OpenBrowser
    WaitPort -->|No connection| Timeout
    Timeout --> OpenBrowser
```

**Unix implementation** [ebook2audiobook.sh:188-217]():
```bash
while ! nc -z "$host" "$port" >/dev/null 2>&1; do
    sleep 1
    elapsed=$(( $(date +%s) - start_time ))
    if [[ "$elapsed" -ge "$timeout" ]]; then
        exit 0
    fi
done

if [[ "${OSTYPE-}" == darwin* ]]; then
    open "$url" >/dev/null 2>&1 &
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "$url" >/dev/null 2>&1 &
fi
```

**Windows implementation** [ebook2audiobook.cmd:204]():
- Uses a PowerShell helper script `.bh.ps1` that is dynamically generated
- Tests connection with `Test-NetConnection`
- Opens browser with `Start-Process`

**Sources**: [ebook2audiobook.sh:188-217](), [ebook2audiobook.cmd:204]()

---

## Environment Variables

The launcher scripts set numerous environment variables that affect application behavior:

| Variable | Value | Purpose |
|----------|-------|---------|
| `SCRIPT_DIR` | Launcher script directory | Base path for all relative paths |
| `PYTHONUTF8` | `1` | Force UTF-8 mode in Python |
| `PYTHONIOENCODING` | `utf-8` | Force UTF-8 I/O encoding |
| `TTS_CACHE` | `$SCRIPT_DIR/models` | Model cache directory |
| `TESSDATA_PREFIX` | `$SCRIPT_DIR/models/tessdata` | Tesseract data directory |
| `TMPDIR` / `TEMP` | `$SCRIPT_DIR/tmp` | Temporary files directory |
| `CONDA_HOME` | `$HOME/Miniforge3` | Conda installation directory |
| `DEVICE_TAG` | Auto-detected or forced | Hardware tag for PyTorch variant |

**Sources**: [ebook2audiobook.sh:23-34](), [ebook2audiobook.cmd:53-77]()

---

## Installation State Tracking

Both launchers maintain an `.installed` log file to track which components have been installed:

```mermaid
graph TB
    CheckLog["Check if .installed exists"]
    CreateLog["Create empty .installed"]
    
    subgraph InstallComponent["Install Component"]
        Install["Install component<br/>Homebrew/Scoop/Program"]
        CheckSuccess["Verify installation<br/>command -v / where.exe"]
        AppendLog["Append component name<br/>to .installed"]
    end
    
    UninstallScript["uninstall.sh/cmd reads<br/>.installed to remove components"]
    
    CheckLog -->|Missing| CreateLog
    CreateLog --> InstallComponent
    InstallComponent --> UninstallScript
```

**Logged components**:
- `homebrew` / `scoop` - Package manager
- `Miniforge3` - Conda distribution
- Individual programs: `calibre`, `ffmpeg`, `nodejs`, etc.

**Sources**: [ebook2audiobook.sh:55-56](), [ebook2audiobook.sh:138-140](), [ebook2audiobook.cmd:78]()

---

## Error Handling and Virtual Environment Detection

### Virtual Environment Detection

The launchers verify that no conflicting Python virtual environment is active before proceeding:

```mermaid
graph TB
    CheckConda["Check CONDA_DEFAULT_ENV<br/>environment variable"]
    CheckVenv["Check VIRTUAL_ENV<br/>environment variable"]
    CheckPython["Check python command path<br/>against CONDA_PREFIX/VIRTUAL_ENV"]
    
    subgraph Error["Error Condition"]
        ShowError["Display error message:<br/>Must be out of virtual environment"]
        ShowDeactivate["Show deactivate instructions:<br/>conda deactivate"]
        Exit["Exit with code 1"]
    end
    
    Proceed["Proceed with installation"]
    
    CheckConda -->|Set| Error
    CheckVenv -->|Set| Error
    CheckPython -->|In venv| Error
    CheckConda -->|Not set| CheckVenv
    CheckVenv -->|Not set| CheckPython
    CheckPython -->|Not in venv| Proceed
    
    Error --> Exit
```

**Sources**: [ebook2audiobook.sh:800-821](), [ebook2audiobook.cmd:395-436]()

### Architecture Check (Windows)

Windows launcher verifies 64-bit architecture before proceeding:

```batch
if "%ARCH%"=="x86" (
    echo Error: 32-bit architecture is not supported.
    goto :failed
)
```

**Sources**: [ebook2audiobook.cmd:96-99]()

---

## Execution Flow Summary

The complete native installation and launch sequence:

```mermaid
sequenceDiagram
    participant User
    participant Launcher as ebook2audiobook.sh/cmd
    participant PkgMgr as Package Manager<br/>brew/scoop/apt
    participant Conda as Miniforge3
    participant DeviceInst as DeviceInstaller
    participant App as app.py
    
    User->>Launcher: Execute script
    
    Launcher->>Launcher: Parse arguments
    Launcher->>PkgMgr: Check/install package manager
    PkgMgr-->>Launcher: Ready
    
    Launcher->>PkgMgr: Install system dependencies<br/>calibre ffmpeg nodejs etc.
    PkgMgr-->>Launcher: Dependencies installed
    
    Launcher->>Conda: Check/install Miniforge3
    Conda-->>Launcher: Conda ready
    
    Launcher->>Conda: Create python_env
    Conda->>Conda: conda create --prefix ./python_env
    Conda-->>Launcher: Environment created
    
    Launcher->>Conda: Activate python_env
    Conda-->>Launcher: Environment activated
    
    Launcher->>Conda: Install requirements.txt
    Conda->>Conda: pip install 40+ packages
    Conda-->>Launcher: Packages installed
    
    Launcher->>DeviceInst: check_device_info(mode="native")
    DeviceInst->>DeviceInst: Detect GPU hardware
    DeviceInst-->>Launcher: {"tag": "cu128", ...}
    
    Launcher->>DeviceInst: install_device_packages(device_info)
    DeviceInst->>DeviceInst: Install PyTorch for detected device
    DeviceInst-->>Launcher: PyTorch installed
    
    Launcher->>Launcher: Install sitecustomize.py
    
    alt GUI Mode
        Launcher->>Launcher: Create desktop shortcuts
        Launcher->>Launcher: Start browser opener background process
    end
    
    Launcher->>App: python app.py --script_mode native [args]
    App->>App: Launch Gradio server on port 7860
    App-->>User: Audiobook conversion ready
```

**Sources**: [ebook2audiobook.sh:799-834](), [ebook2audiobook.cmd:590-675]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- README.md
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.sh
- lib/classes/device_installer.py
- podman-compose.yml

</details>



This page provides a complete guide to deploying ebook2audiobook using Docker containers. Docker deployment provides a self-contained, reproducible environment with all dependencies pre-installed, eliminating the need for manual dependency management on the host system.

For native installation without Docker, see [Native Installation](#5.2). For hardware detection and device-specific optimizations, see [Hardware Detection and Device Support](#5.1).

---

## Overview

The ebook2audiobook Docker deployment supports multiple hardware acceleration backends through specialized image tags. The system provides two methods for building images: automated building via launcher scripts (`ebook2audiobook.sh` or `ebook2audiobook.cmd`) and manual building using `docker build` or `docker compose`. Once built, containers can run in either GUI mode (Gradio web interface) or headless mode (CLI conversion).

**Sources**: [README.md:375-427](), [Dockerfile:1-120]()

---

## Build Process Architecture

The Docker build process involves hardware detection, PyTorch variant installation, and dependency setup. The launcher scripts automate this process by detecting the host hardware and selecting appropriate build arguments.

### Docker Build Flow

```mermaid
graph TB
    User["User Invocation"]
    ScriptEntry["ebook2audiobook.sh/cmd<br>--script_mode build_docker"]
    DeviceDetect["DeviceInstaller.detect_device()"]
    CheckInfo["check_device_info()"]
    DeviceInfo["device_info JSON<br>{name, os, arch, pyvenv, tag, note}"]
    TagSelect["Select TAG from device_info<br>or DEVICE_TAG env var"]
    ImageCheck["docker image inspect<br>Check if image exists"]
    BuildFunc["build_docker_image()"]
    DockerBuild["docker build / docker compose build"]
    BuildArgs["Build Arguments<br>PYTHON_VERSION<br>DEVICE_TAG<br>DOCKER_DEVICE_STR<br>DOCKER_PROGRAMS_STR<br>ISO3_LANG"]
    Dockerfile["Dockerfile"]
    SystemDeps["apt-get install<br>System packages"]
    RustInstall["Rust toolchain<br>(optional)"]
    CalibreInstall["Calibre CLI install"]
    PyPkgs["Python packages<br>requirements.txt"]
    DevicePkgs["install_device_packages()<br>PyTorch + device-specific"]
    SiteCustom["sitecustomize.py hook"]
    FinalImage["Docker Image<br>ebook2audiobook:TAG"]
    
    User --> ScriptEntry
    ScriptEntry --> DeviceDetect
    DeviceDetect --> CheckInfo
    CheckInfo --> DeviceInfo
    DeviceInfo --> TagSelect
    TagSelect --> ImageCheck
    ImageCheck -->|Not Exists| BuildFunc
    ImageCheck -->|Exists| Abort["Abort: Image exists<br>Delete with docker rmi"]
    BuildFunc --> DockerBuild
    DockerBuild --> BuildArgs
    BuildArgs --> Dockerfile
    Dockerfile --> SystemDeps
    SystemDeps --> RustInstall
    RustInstall --> CalibreInstall
    CalibreInstall --> PyPkgs
    PyPkgs --> DevicePkgs
    DevicePkgs --> SiteCustom
    SiteCustom --> FinalImage
    
    style DeviceInfo fill:#f9f9f9
    style BuildArgs fill:#f9f9f9
    style FinalImage fill:#e8f5e9
```

**Sources**: [ebook2audiobook.sh:713-772](), [ebook2audiobook.cmd:529-586](), [lib/classes/device_installer.py:22-34]()

---

## Building Docker Images

### Using Launcher Scripts (Recommended)

The launcher scripts automatically detect hardware and build the appropriate image:

**Linux/macOS**:
```bash
./ebook2audiobook.sh --script_mode build_docker
```

**Windows**:
```bash
ebook2audiobook.cmd --script_mode build_docker
```

The script performs the following steps:
1. Detects hardware via `DeviceInstaller.detect_device()` [lib/classes/device_installer.py:59-623]()
2. Generates `device_info` JSON with platform metadata [lib/classes/device_installer.py:22-34]()
3. Determines the image tag (e.g., `cu128`, `rocm61`, `cpu`) [ebook2audiobook.sh:787]()
4. Checks if the image already exists [ebook2audiobook.sh:788-792]()
5. Builds the image using `docker compose build` or `docker build` [ebook2audiobook.sh:733-759]()

**Sources**: [ebook2audiobook.sh:779-798](), [ebook2audiobook.cmd:622-663]()

### Manual Building

Manual building allows explicit control over build arguments:

```bash
docker build \
  --build-arg PYTHON_VERSION=3.12 \
  --build-arg DEVICE_TAG=cu128 \
  --build-arg APP_VERSION=26.1.14 \
  -t ebook2audiobook:cu128 \
  .
```

**Sources**: [ebook2audiobook.sh:747-759](), [Dockerfile:1-8]()

### Build Arguments

| Argument | Purpose | Default | Location |
|----------|---------|---------|----------|
| `PYTHON_VERSION` | Python version for the image | `3.12` | [Dockerfile:1]() |
| `DEVICE_TAG` | Hardware tag (cu128, rocm61, etc.) | `cu128` | [Dockerfile:7]() |
| `DOCKER_DEVICE_STR` | JSON device info from detection | (from script) | [Dockerfile:8]() |
| `DOCKER_PROGRAMS_STR` | System packages to install | `ffmpeg nodejs espeak-ng sox tesseract-ocr` | [Dockerfile:9]() |
| `CALIBRE_INSTALLER_URL` | Calibre installer URL | `https://download.calibre-ebook.com/linux-installer.sh` | [Dockerfile:10]() |
| `ISO3_LANG` | Tesseract OCR language | `eng` | [Dockerfile:11]() |
| `APP_VERSION` | Application version | `26.1.14` | [Dockerfile:6]() |
| `INSTALL_RUST` | Whether to install Rust | `1` | [Dockerfile:12]() |

**Sources**: [Dockerfile:1-12]()

### Dockerfile Multi-Stage Process

The Dockerfile executes a multi-stage build process:

```mermaid
graph LR
    Base["Base Image<br>python:3.12-slim-bookworm"]
    SysDeps["System Dependencies<br>gcc, cmake, curl, git<br>libgl1, libegl1<br>fontconfig, libsndfile1"]
    Rust["Rust Toolchain<br>(conditional)"]
    Calibre["Calibre CLI<br>ebook-convert"]
    Libs["Library Symlinks<br>Debian compatibility"]
    PipUpgrade["pip upgrade"]
    Volumes["Volume Declarations<br>/app/audiobooks<br>/app/voices<br>/app/models<br>/app/tmp<br>/app/ebooks"]
    Script["Copy ebook2audiobook.sh<br>Make executable"]
    AppFiles["Copy application files<br>COPY . /app"]
    BuildScript["Run build script<br>./ebook2audiobook.sh<br>--script_mode build_docker"]
    Cleanup["Cleanup<br>Remove docs, cache<br>Purge build tools"]
    Entry["ENTRYPOINT<br>python3 app.py<br>--script_mode full_docker"]
    
    Base --> SysDeps
    SysDeps --> Rust
    Rust --> Calibre
    Calibre --> Libs
    Libs --> PipUpgrade
    PipUpgrade --> Volumes
    Volumes --> Script
    Script --> AppFiles
    AppFiles --> BuildScript
    BuildScript --> Cleanup
    Cleanup --> Entry
    
    style Base fill:#e3f2fd
    style BuildScript fill:#fff3e0
    style Entry fill:#e8f5e9
```

**Sources**: [Dockerfile:32-120]()

---

## Available Image Tags

The image tag determines which PyTorch variant and hardware acceleration is installed. The tag naming convention encodes the hardware type and driver version.

### Image Tag Structure

```mermaid
graph TB
    ImageName["ebook2audiobook:TAG"]
    
    CPU["cpu<br>CPU-only PyTorch<br>amd64 + arm64"]
    CUDA["cu[VERSION]<br>CUDA PyTorch<br>Examples:<br>cu118 (CUDA 11.8)<br>cu124 (CUDA 12.4)<br>cu128 (CUDA 12.8)"]
    ROCm["rocm[VERSION]<br>ROCm PyTorch<br>Examples:<br>rocm55 (ROCm 5.5)<br>rocm60 (ROCm 6.0)<br>rocm61 (ROCm 6.1)"]
    XPU["xpu<br>Intel XPU PyTorch<br>oneAPI backend"]
    Jetson["jetson[VERSION]<br>Jetson PyTorch<br>Examples:<br>jetson51 (JetPack 5.1)<br>jetson60 (JetPack 6.0)<br>jetson61 (JetPack 6.1)"]
    
    ImageName --> CPU
    ImageName --> CUDA
    ImageName --> ROCm
    ImageName --> XPU
    ImageName --> Jetson
    
    style ImageName fill:#e3f2fd
    style CUDA fill:#ffebee
    style ROCm fill:#f3e5f5
```

**Tag Selection Logic**: The launcher scripts determine the tag by calling `DeviceInstaller.detect_device()` [lib/classes/device_installer.py:59-623](), which checks for NVIDIA GPUs (CUDA), AMD GPUs (ROCm), Intel GPUs (XPU), Jetson hardware, or falls back to CPU.

**Sources**: [ebook2audiobook.sh:722-730](), [lib/classes/device_installer.py:378-623]()

### Supported Tags Table

| Tag Pattern | Hardware | Architectures | Docker Run Options | Example |
|-------------|----------|---------------|-------------------|---------|
| `cpu` | CPU-only | amd64, arm64 | None | `ebook2audiobook:cpu` |
| `cu118` | NVIDIA CUDA 11.8 | amd64 | `--gpus all` | `ebook2audiobook:cu118` |
| `cu124` | NVIDIA CUDA 12.4 | amd64 | `--gpus all` | `ebook2audiobook:cu124` |
| `cu128` | NVIDIA CUDA 12.8 (latest) | amd64 | `--gpus all` | `ebook2audiobook:cu128` |
| `rocm55` | AMD ROCm 5.5 | amd64 | `--device=/dev/kfd --device=/dev/dri` | `ebook2audiobook:rocm55` |
| `rocm60` | AMD ROCm 6.0 | amd64 | `--device=/dev/kfd --device=/dev/dri` | `ebook2audiobook:rocm60` |
| `rocm61` | AMD ROCm 6.1 | amd64 | `--device=/dev/kfd --device=/dev/dri` | `ebook2audiobook:rocm61` |
| `xpu` | Intel XPU/Arc | amd64 | `--device=/dev/dri` | `ebook2audiobook:xpu` |
| `jetson51` | Jetson JetPack 5.1 | arm64 | `--runtime nvidia --gpus all` | `ebook2audiobook:jetson51` |
| `jetson60` | Jetson JetPack 6.0 | arm64 | `--runtime nvidia --gpus all` | `ebook2audiobook:jetson60` |
| `jetson61` | Jetson JetPack 6.1 | arm64 | `--runtime nvidia --gpus all` | `ebook2audiobook:jetson61` |

**Note**: Apple Silicon MPS is not supported in Docker as Docker runs in a Linux VM on macOS and cannot access Metal Performance Shaders. Use native installation for MPS support.

**Sources**: [ebook2audiobook.sh:722-730](), [README.md:334-362]()

---

## Running Docker Containers

### GUI Mode

GUI mode launches the Gradio web interface on port 7860:

```bash
# CPU
docker run --rm -it -p 7860:7860 ebook2audiobook:cpu

# CUDA
docker run --gpus all --rm -it -p 7860:7860 ebook2audiobook:cu128

# ROCm
docker run --device=/dev/kfd --device=/dev/dri --rm -it -p 7860:7860 ebook2audiobook:rocm61

# Intel XPU
docker run --device=/dev/dri --rm -it -p 7860:7860 ebook2audiobook:xpu

# Jetson
docker run --runtime nvidia --gpus all --rm -it -p 7860:7860 ebook2audiobook:jetson61
```

The container starts `app.py` with `--script_mode full_docker` [Dockerfile:120](), which launches the Gradio interface without hardware detection (already done during build).

**Sources**: [README.md:391-402](), [Dockerfile:117-120]()

### Headless Mode

Headless mode performs direct conversion without the web interface. Volume mounts are required to access input files and save output:

```bash
docker run --gpus all --rm -it \
  -v "/path/to/ebooks:/app/ebooks" \
  -v "/path/to/output:/app/audiobooks" \
  -p 7860:7860 \
  ebook2audiobook:cu128 \
  --headless \
  --ebook "/app/ebooks/mybook.epub" \
  --voice "/app/voices/myvoice.wav" \
  --language eng
```

The container mounts two host directories:
- Input ebooks directory → `/app/ebooks` (read-only recommended)
- Output audiobooks directory → `/app/audiobooks` (read-write)

**Sources**: [README.md:404-415](), [README.md:346-354]()

### Volume Mount Structure

```mermaid
graph TB
    Host["Host System"]
    Container["Docker Container<br>/app"]
    
    subgraph "Host Directories"
        HostEbooks["/path/to/ebooks<br>(Input files)"]
        HostAudiobooks["/path/to/audiobooks<br>(Output files)"]
        HostVoices["/path/to/voices<br>(Voice cloning)"]
        HostModels["/path/to/models<br>(Custom models)"]
    end
    
    subgraph "Container Volumes"
        ContainerEbooks["/app/ebooks"]
        ContainerAudiobooks["/app/audiobooks"]
        ContainerVoices["/app/voices"]
        ContainerModels["/app/models"]
        ContainerTmp["/app/tmp"]
    end
    
    HostEbooks -->|"-v mount"| ContainerEbooks
    HostAudiobooks -->|"-v mount"| ContainerAudiobooks
    HostVoices -->|"-v mount (optional)"| ContainerVoices
    HostModels -->|"-v mount (optional)"| ContainerModels
    
    ContainerEbooks --> AppPy["app.py<br>Reads input"]
    AppPy --> ContainerAudiobooks
    ContainerVoices --> AppPy
    ContainerModels --> AppPy
    ContainerTmp -.-> AppPy
    
    style Host fill:#e3f2fd
    style Container fill:#fff3e0
```

The Dockerfile declares five volumes [Dockerfile:77-82]():
- `/app/audiobooks` - Output audiobook files
- `/app/voices` - Voice cloning samples
- `/app/models` - TTS model cache and custom models
- `/app/tmp` - Temporary processing files
- `/app/ebooks` - Input ebook files

**Sources**: [Dockerfile:77-82](), [README.md:346-354]()

---

## Docker Compose Deployment

Docker Compose simplifies multi-container deployments and persistent configurations. The `docker-compose.yml` file uses the `DEVICE_TAG` environment variable to select the appropriate image.

### Docker Compose Configuration

The compose file [docker-compose.yml:1-37]() defines:

```yaml
services:
  ebook2audiobook:
    image: ebook2audiobook:${DEVICE_TAG:-cu128}
    build:
      context: .
      dockerfile: Dockerfile
      args:
        APP_VERSION: ${APP_VERSION:-26.1.14}
        DEVICE_TAG: ${DEVICE_TAG:-cu128}
```

**Key Configuration Elements**:

| Element | Purpose | Line Reference |
|---------|---------|----------------|
| `image` | Image name with tag from `DEVICE_TAG` env var | [docker-compose.yml:3]() |
| `build.args` | Pass build arguments for image creation | [docker-compose.yml:7-9]() |
| `entrypoint` | Launches `app.py` with `full_docker` mode | [docker-compose.yml:12]() |
| `ports` | Exposes Gradio UI on host port 7860 | [docker-compose.yml:15-16]() |
| `deploy.resources.reservations.devices` | NVIDIA GPU passthrough | [docker-compose.yml:21-27]() |
| `volumes` | Bind-mounts current directory to `/app` | [docker-compose.yml:29-30]() |
| `environment` | Legacy NVIDIA environment variables | [docker-compose.yml:35-37]() |

**Sources**: [docker-compose.yml:1-37]()

### Running with Docker Compose

**Build and start**:
```bash
# Use default CUDA 12.8
docker compose up -d

# Specify different tag
DEVICE_TAG=rocm61 docker compose up -d

# Build from scratch
DEVICE_TAG=cpu docker compose up -d --build
```

**Stop and remove**:
```bash
docker compose down
```

**View logs**:
```bash
docker compose logs -f
```

**Sources**: [README.md:417-420]()

### GPU Access Configuration

The compose file handles NVIDIA GPUs through the Docker Compose v2 `deploy.resources` syntax:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: all
          capabilities: [gpu]
```

This configuration requires the **NVIDIA Container Toolkit** on the host. If the toolkit is not installed or no NVIDIA GPU is present, Docker safely ignores this section [docker-compose.yml:19-27]().

**Sources**: [docker-compose.yml:19-27]()

---

## Podman Compose Deployment

Podman is a daemonless container engine that can run rootless containers. The `podman-compose.yml` file provides Podman-specific configurations.

### Podman vs Docker Differences

| Aspect | Docker Compose | Podman Compose |
|--------|----------------|----------------|
| GPU Access | `deploy.resources.reservations.devices` | `devices` list with full paths |
| SELinux | Automatic | Requires `security_opt: [label=disable]` |
| NVIDIA GPUs | NVIDIA Container Toolkit | CDI (Container Device Interface) |
| Group Access | Implicit | Explicit `group_add: [video, render]` |

**Sources**: [podman-compose.yml:1-36]()

### Podman Compose Configuration

The Podman compose file [podman-compose.yml:17-35]() uses direct device passthrough:

```yaml
security_opt:
  - label=disable  # Required on SELinux systems
  
devices:
  - nvidia.com/gpu=all           # NVIDIA via CDI
  - /dev/dri:/dev/dri           # Intel XPU or ROCm
  - /dev/kfd:/dev/kfd           # AMD ROCm

group_add:
  - video
  - render  # Required for Intel/AMD graphics
```

**Sources**: [podman-compose.yml:17-36]()

### Running with Podman Compose

```bash
# Build and start
DEVICE_TAG=cu128 podman-compose up -d

# With explicit compose file
podman compose -f podman-compose.yml up

# Stop
podman compose -f podman-compose.yml down
```

**Sources**: [README.md:422-425]()

---

## Hardware-Specific Configuration Matrix

Different hardware types require different Docker runtime configurations. The launcher scripts automatically generate the correct options [ebook2audiobook.sh:722-730]().

```mermaid
graph TB
    ImageTag["Image Tag"]
    
    CPU["cpu"]
    CUDA["cu118/cu124/cu128"]
    ROCm["rocm55/rocm60/rocm61"]
    XPU["xpu"]
    Jetson["jetson51/jetson60/jetson61"]
    
    CPUOpt["--rm -it -p 7860:7860"]
    CUDAOpt["--gpus all<br>--rm -it -p 7860:7860"]
    ROCmOpt["--device=/dev/kfd<br>--device=/dev/dri<br>--rm -it -p 7860:7860"]
    XPUOpt["--device=/dev/dri<br>--rm -it -p 7860:7860"]
    JetsonOpt["--runtime nvidia<br>--gpus all<br>--rm -it -p 7860:7860"]
    
    CPUPyTorch["PyTorch CPU-only<br>torch+cpu"]
    CUDAPyTorch["PyTorch CUDA<br>torch+cu[VERSION]"]
    ROCmPyTorch["PyTorch ROCm<br>torch+rocm[VERSION]"]
    XPUPyTorch["PyTorch XPU<br>intel-extension-for-pytorch"]
    JetsonPyTorch["PyTorch Jetson<br>nvidia-pyindex packages"]
    
    ImageTag --> CPU
    ImageTag --> CUDA
    ImageTag --> ROCm
    ImageTag --> XPU
    ImageTag --> Jetson
    
    CPU --> CPUOpt
    CUDA --> CUDAOpt
    ROCm --> ROCmOpt
    XPU --> XPUOpt
    Jetson --> JetsonOpt
    
    CPU --> CPUPyTorch
    CUDA --> CUDAPyTorch
    ROCm --> ROCmPyTorch
    XPU --> XPUPyTorch
    Jetson --> JetsonPyTorch
    
    style ImageTag fill:#e3f2fd
    style CPUOpt fill:#f9f9f9
    style CUDAOpt fill:#f9f9f9
    style ROCmOpt fill:#f9f9f9
    style XPUOpt fill:#f9f9f9
    style JetsonOpt fill:#f9f9f9
```

**Sources**: [ebook2audiobook.sh:722-730](), [ebook2audiobook.cmd:534-550]()

### NVIDIA CUDA Configuration

**Requirements**:
- NVIDIA GPU with compute capability 3.5+
- NVIDIA Container Toolkit installed on host
- CUDA driver version matching or exceeding the container's CUDA version

**Runtime options**:
```bash
docker run --gpus all --rm -it -p 7860:7860 ebook2audiobook:cu128
```

The `--gpus all` flag exposes all NVIDIA GPUs to the container. For specific GPU selection:
```bash
docker run --gpus '"device=0,1"' --rm -it -p 7860:7860 ebook2audiobook:cu128
```

**Sources**: [docker-compose.yml:19-27](), [README.md:335-337]()

### AMD ROCm Configuration

**Requirements**:
- AMD GPU with ROCm support (GCN 4th gen+)
- ROCm drivers installed on host
- `/dev/kfd` and `/dev/dri` device nodes accessible

**Runtime options**:
```bash
docker run --device=/dev/kfd --device=/dev/dri --rm -it -p 7860:7860 ebook2audiobook:rocm61
```

The container requires access to:
- `/dev/kfd` - Kernel Fusion Driver for compute
- `/dev/dri` - Direct Rendering Infrastructure for graphics

**Sources**: [README.md:338-340](), [podman-compose.yml:31-32]()

### Intel XPU Configuration

**Requirements**:
- Intel Arc GPU or Iris Xe integrated graphics
- Intel GPU drivers installed on host
- oneAPI Base Toolkit runtime libraries

**Runtime options**:
```bash
docker run --device=/dev/dri --rm -it -p 7860:7860 ebook2audiobook:xpu
```

The container accesses Intel GPUs via `/dev/dri` render nodes. Podman users should add `group_add: [video, render]` for proper permissions [podman-compose.yml:34-36]().

**Sources**: [README.md:341](), [podman-compose.yml:28-29]()

### NVIDIA Jetson Configuration

**Requirements**:
- Jetson Orin, Xavier, or Nano module
- JetPack 6.0+ (L4T R36.x)
- Python 3.10 (automatically selected) [ebook2audiobook.sh:726]()

**Runtime options**:
```bash
docker run --runtime nvidia --gpus all --rm -it -p 7860:7860 ebook2audiobook:jetson61
```

Jetson containers use `--runtime nvidia` instead of `--gpus all` alone. The build process installs Jetson-specific PyTorch wheels from NVIDIA's PyPI index.

**Sources**: [README.md:342-343](), [ebook2audiobook.sh:726](), [lib/classes/device_installer.py:156-183]()

---

## Environment Variables

The Docker container respects several environment variables for runtime customization:

| Variable | Purpose | Default | Set By |
|----------|---------|---------|--------|
| `DEVICE_TAG` | Force specific hardware tag | (auto-detected) | User or script |
| `NVIDIA_VISIBLE_DEVICES` | Select NVIDIA GPUs | `all` | [docker-compose.yml:36]() |
| `NVIDIA_DRIVER_CAPABILITIES` | NVIDIA capabilities | `compute,utility` | [docker-compose.yml:37]() |
| `PYTHONUNBUFFERED` | Unbuffered Python output | `1` | [Dockerfile:23]() |
| `PYTHONDONTWRITEBYTECODE` | Disable .pyc files | `1` | [Dockerfile:22]() |
| `PIP_NO_CACHE_DIR` | Disable pip cache | `1` | [Dockerfile:24]() |

**Forcing a specific device tag**:
```bash
# Build with forced tag (bypasses detection)
DEVICE_TAG=cu118 ./ebook2audiobook.sh --script_mode build_docker

# Run with forced tag
DEVICE_TAG=rocm60 docker compose up -d
```

When `DEVICE_TAG` is set, the device detection is skipped and the specified tag is used directly [lib/classes/device_installer.py:382-393]().

**Sources**: [Dockerfile:21-25](), [docker-compose.yml:35-37](), [lib/classes/device_installer.py:382-393]()

---

## Image Management

### Checking Existing Images

Before building, the script checks if an image already exists:

```bash
docker image inspect ebook2audiobook:cu128 >/dev/null 2>&1
```

If the image exists, the build is aborted to prevent accidental overwrites [ebook2audiobook.sh:788-792]().

**Sources**: [ebook2audiobook.sh:788-792](), [ebook2audiobook.cmd:648-653]()

### Removing Images

To rebuild an existing image, remove it first:

```bash
# Remove specific image
docker rmi ebook2audiobook:cu128 --force

# Remove all ebook2audiobook images
docker images | grep ebook2audiobook | awk '{print $1":"$2}' | xargs docker rmi --force
```

**Sources**: [ebook2audiobook.sh:790]()

### Multi-Architecture Images

The `cpu` tag supports both `amd64` and `arm64` architectures. Docker automatically selects the correct variant for the host platform. CUDA, ROCm, and XPU tags are `amd64` only. Jetson tags are `arm64` only.

**Sources**: [lib/classes/device_installer.py:51-57]()

---

## Troubleshooting

### Common Issues

**Issue**: `docker: Error response from daemon: could not select device driver "" with capabilities: [[gpu]]`
- **Cause**: NVIDIA Container Toolkit not installed or Docker daemon not restarted
- **Solution**: Install toolkit and restart Docker: `sudo systemctl restart docker`
- **Reference**: For detailed GPU troubleshooting, see [Hardware Detection and Device Support](#5.1)

**Issue**: `failed to create shim: OCI runtime create failed: ... unknown or invalid runtime name: nvidia`
- **Cause**: Jetson containers require `--runtime nvidia` but it's not configured
- **Solution**: Verify `/etc/docker/daemon.json` contains NVIDIA runtime configuration

**Issue**: Volume mounts not working / permission denied
- **Cause**: SELinux or AppArmor restrictions
- **Solution**: Add `:z` or `:Z` suffix to volume mounts: `-v "/path:/app/ebooks:z"`

**Issue**: Container exits immediately in headless mode
- **Cause**: Missing required arguments or input file not found
- **Solution**: Check volume mounts and use absolute paths for `--ebook` parameter

**Sources**: [README.md:429-430]()

### Build Failures

**Issue**: Build fails during `install_device_packages`
- **Cause**: PyTorch index server unavailable or unsupported device configuration
- **Solution**: Check `DOCKER_DEVICE_STR` build argument matches a valid device configuration
- **Debug**: Review `DeviceInstaller.install_device_packages()` logs [lib/classes/device_installer.py:625-1334]()

**Issue**: `ImportError: libcudart.so.XX.Y: cannot open shared object file`
- **Cause**: CUDA library version mismatch between host driver and container
- **Solution**: Build image matching host CUDA driver version (check with `nvidia-smi`)

**Sources**: [lib/classes/device_installer.py:625-1334]()

---

## Advanced Usage

### Custom Dockerfile Modifications

To modify the Dockerfile for custom requirements:

1. Edit [Dockerfile:1-120]() locally
2. Add custom build arguments if needed [Dockerfile:1-12]()
3. Insert custom installation steps before cleanup [Dockerfile:92-115]()
4. Build with `--script_mode build_docker` to use modified Dockerfile

### Persistent Model Cache

To persist downloaded TTS models across container recreations:

```bash
docker run --gpus all --rm -it \
  -v "./models:/app/models" \
  -p 7860:7860 \
  ebook2audiobook:cu128
```

This mounts the host's `models` directory to `/app/models`, preventing re-downloads.

**Sources**: [Dockerfile:77-82]()

### Running Multiple Instances

To run multiple containers on different ports:

```bash
docker run --gpus '"device=0"' --rm -it -p 7860:7860 ebook2audiobook:cu128
docker run --gpus '"device=1"' --rm -it -p 7861:7860 ebook2audiobook:cu128
```

Each container can use a different GPU and expose Gradio on a different host port.

---

## Summary

Docker deployment provides an isolated, reproducible environment for ebook2audiobook with hardware-specific optimizations. The system supports:

- **6 hardware backends**: CPU, CUDA, ROCm, XPU, Jetson, MPS (native only)
- **2 build methods**: Automated via launcher scripts or manual via `docker build`
- **2 runtime modes**: GUI (Gradio) and headless (CLI)
- **2 orchestration tools**: Docker Compose and Podman Compose

The launcher scripts handle hardware detection and image building automatically, while manual building allows fine-grained control. Volume mounts enable file I/O between host and container, and Docker Compose simplifies persistent deployments.

For troubleshooting GPU detection issues, see [Hardware Detection and Device Support](#5.1). For native installation without Docker, see [Native Installation](#5.2).

**Sources**: [Dockerfile:1-120](), [docker-compose.yml:1-37](), [podman-compose.yml:1-36](), [ebook2audiobook.sh:713-772](), [README.md:375-427]()

---

# Page: Cloud Deployment (HuggingFace Spaces)

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/Docker-Build.yml
- .github/workflows/E2A-Test.yml
- .github/workflows/oldDockerBasedWorkflows.zip
- .github/workflows/update-huggingface-space.yml
- README.md
- tools/workflow-testing/urd-script_davanagari-test.txt

</details>



This page provides a comprehensive guide to deploying and running the ebook2audiobook system on various cloud platforms. This approach allows users to convert eBooks to audiobooks without requiring local installation or specialized hardware. For information about deploying locally, see [Local Deployment](#5.1) or with Docker, see [Docker Deployment](#5.2).

## Overview of Cloud Deployment Options

The ebook2audiobook system can be deployed on several cloud platforms, each with different advantages and limitations. These platforms provide accessible ways to run the system without having to set up the environment locally.

### Cloud Deployment Architecture

```mermaid
flowchart TD
    User([User]) --> CloudOptions[Cloud Deployment Options]
    
    CloudOptions --> HF["HuggingFace Spaces"]
    CloudOptions --> GC["Google Colab"]
    CloudOptions --> KG["Kaggle Notebook"]
    
    subgraph HFImplementation["HuggingFace Implementation"]
      HF --> HFApp["app.py"]
      HFApp --> HFGradio["Gradio Web Interface"]
    end
    
    subgraph ColabImplementation["Google Colab Implementation"]
      GC --> GCNotebook["colab_ebook2audiobook.ipynb"]
      GCNotebook --> GCApp["app.py"]
    end
    
    subgraph KaggleImplementation["Kaggle Implementation"]
      KG --> KGNotebook["kaggle-ebook2audiobook.ipynb"]
      KGNotebook --> KGApp["app.py"]
    end
    
    HFGradio --> Conversion["Conversion Process"]
    GCApp --> Conversion
    KGApp --> Conversion
    
    subgraph ConversionProcess["Core Conversion Process"]
      Conversion --> TextExtraction["Text Extraction"]
      TextExtraction --> TTSProcessing["TTS Processing"]
      TTSProcessing --> AudioGeneration["Audio Generation"]
      AudioGeneration --> FinalAudiobook["Final Audiobook"]
    end
    
    FinalAudiobook --> UserDownload["User Downloads Result"]
```

Sources:
- [README.md:26-29]()
- [README.md:150-169]()

## HuggingFace Spaces Deployment

HuggingFace Spaces provides a simple way to access the ebook2audiobook system through a web interface without any local installation.

### HuggingFace Spaces Workflow

```mermaid
sequenceDiagram
    participant User
    participant Space as "HuggingFace Space"
    participant Backend as "app.py Backend"
    participant TTSEngine as "TTS Engine Manager"
    
    User->>Space: Access HF Space URL
    Note over Space: Gradio web interface loads
    User->>Space: Upload eBook file
    User->>Space: Select language
    User->>Space: Upload voice sample (optional)
    User->>Space: Choose TTS engine
    User->>Space: Configure TTS parameters
    User->>Space: Click "Convert"
    Space->>Backend: Process request
    Backend->>Backend: Extract text from eBook
    Backend->>TTSEngine: Convert text to speech
    TTSEngine->>Backend: Return audio segments
    Backend->>Backend: Combine into chapters
    Backend->>Backend: Create final audiobook
    Backend->>Space: Return audiobook file
    Space->>User: Provide download link
```

### Using HuggingFace Spaces

1. Navigate to the official ebook2audiobook Space: https://huggingface.co/spaces/drewThomasson/ebook2audiobook
2. Upload your eBook file through the web interface
3. Configure your conversion parameters:
   - Select language
   - Choose TTS engine
   - Upload a voice sample for cloning (optional)
   - Adjust any additional parameters
4. Click "Convert" to start the process
5. Once completed, download your audiobook file

### Limitations of HuggingFace Spaces Free Tier

- Uses CPU-only processing, resulting in slow conversion
- Subject to timeout limitations for larger books
- Limited storage for input/output files
- May experience queue wait times during peak usage

### Creating Your Own HuggingFace Space

For more control over resources, you can duplicate the ebook2audiobook Space to your own account:

1. Visit the original Space: https://huggingface.co/spaces/drewThomasson/ebook2audiobook
2. Click the "Duplicate this Space" button
3. Configure hardware settings (upgrade to GPU for better performance)
4. The duplicated Space will use the same code but can be customized as needed

Sources:
- [README.md:28]()
- [README.md:74-76]()
- [README.md:150-169]()

## Google Colab Deployment

Google Colab provides notebook-based access to the ebook2audiobook system with optional GPU acceleration, making it significantly faster than CPU-only deployments.

### Google Colab Workflow

```mermaid
flowchart TD
    Start["Start"] --> OpenNotebook["Open Colab Notebook"]
    OpenNotebook --> SelectRuntime["Select Runtime Type (GPU)"]
    SelectRuntime --> RunInstall["Run Installation Cells"]
    RunInstall --> MountDrive["Mount Google Drive (Optional)"]
    MountDrive --> UploadEbook["Upload eBook File"]
    UploadEbook --> ConfigureParams["Configure Conversion Parameters"]
    ConfigureParams --> RunConversion["Run Conversion Cell"]
    RunConversion --> DownloadResult["Download Audiobook or Save to Drive"]
    
    subgraph Installation["Installation Process"]
        InstallDeps["Install Dependencies"]
        CloneRepo["Clone Repository"]
        SetupEnv["Setup Environment"]
    end
    
    subgraph ConversionProcess["Conversion Process"]
        ProcessEbook["Process eBook"]
        ExtractText["Extract Text"]
        ApplyTTS["Apply TTS Engine"]
        CombineAudio["Combine Audio Files"]
    end
    
    RunInstall -.-> Installation
    RunConversion -.-> ConversionProcess
```

### Using Google Colab

1. Open the ebook2audiobook Colab notebook: https://colab.research.google.com/github/DrewThomasson/ebook2audiobook/blob/main/Notebooks/colab_ebook2audiobook.ipynb
2. Change runtime type to GPU (if available):
   - Navigate to Runtime → Change runtime type → Hardware accelerator → GPU
3. Run the installation cells to set up the environment
4. Upload your eBook file
5. Configure conversion parameters in the provided cells
6. Run the conversion cell
7. Download the resulting audiobook or save to Google Drive

### Advantages of Google Colab

- Free GPU acceleration (K80, T4, or P100 depending on availability)
- More processing power than HuggingFace Spaces free tier
- Flexible environment configuration
- Can mount Google Drive for handling larger files

### Limitations of Google Colab

- Free tier sessions limited to 12 hours
- May disconnect after periods of inactivity
- GPU availability is not guaranteed
- Limited persistent storage

Sources:
- [README.md:29]()
- [README.md:82-84]()

## Kaggle Notebook Deployment

Kaggle provides another notebook-based environment for running ebook2audiobook with GPU support.

### Kaggle Notebook Workflow

```mermaid
flowchart TD
    Start["Start"] --> CreateAccount["Create/Login to Kaggle Account"]
    CreateAccount --> AccessNotebook["Access ebook2audiobook Notebook"]
    AccessNotebook --> EnableGPU["Enable GPU Accelerator"]
    EnableGPU --> RunInstall["Run Installation Cells"]
    RunInstall --> UploadEbook["Upload eBook File"]
    UploadEbook --> ConfigureParams["Configure Conversion Parameters"]
    ConfigureParams --> RunConversion["Run Conversion Cell"]
    RunConversion --> DownloadResult["Download Audiobook"]
    
    subgraph KaggleConfig["Kaggle Configuration"]
        SetAccelerator["Set GPU Accelerator"]
        InternetEnable["Enable Internet"]
    end
    
    EnableGPU -.-> KaggleConfig
```

### Using Kaggle Notebooks

1. Create or log in to a Kaggle account
2. Access the ebook2audiobook notebook: https://github.com/Rihcus/ebook2audiobookXTTS/blob/main/Notebooks/kaggle-ebook2audiobook.ipynb
3. Enable GPU accelerator:
   - Settings → Accelerator → GPU
4. Run the installation cells
5. Upload your eBook file
6. Configure your conversion parameters
7. Run the conversion cells
8. Download the resulting audiobook

### Advantages of Kaggle

- Free T4 GPU access
- 30 hours of GPU time per week (free tier)
- 20GB of persistent storage
- Stable environment with consistent hardware

Sources:
- [README.md:29]()
- [Notebooks/finetune/xtts/kaggle-xtts-finetune-webui-gradio-gui.ipynb:1-6]()

## Platform Comparison

The following table compares the key features of the different cloud deployment options for ebook2audiobook:

| Feature | HuggingFace Spaces | Google Colab | Kaggle |
|---------|-------------------|--------------|--------|
| GPU Support | Paid tiers only | Free tier: K80/T4/P100<br>Paid: Dedicated GPUs | Free tier: T4 |
| Session Time Limits | No limit (can timeout) | 12h (free)<br>24h+ (paid) | 30h/week (free) |
| Storage | Limited | 15GB (free) | 20GB (free) |
| Ease of Setup | Very easy - Web UI | Medium - Notebook | Medium - Notebook |
| Interface | Gradio Web UI | Jupyter Notebook | Jupyter Notebook |
| Persistent Sessions | Yes (paid tiers) | No (free tier) | Limited |
| Best For | Quick testing<br>Non-technical users | Medium-sized books<br>Custom setup | Larger books<br>Consistent use |

## Resource Requirements in Cloud Environments

When deploying ebook2audiobook in cloud environments, consider the following resource requirements:

| Resource | Minimum | Recommended | Notes |
|----------|---------|-------------|-------|
| RAM | 4GB | 8GB+ | More RAM needed for larger books |
| GPU VRAM | 4GB | 8GB+ | For GPU acceleration |
| Storage | 2GB | 10GB+ | Depends on book size and audio quality |
| CPU Cores | 2 | 4+ | More cores improve preprocessing |
| Network | 1 Mbps | 10+ Mbps | For downloading models and uploading/downloading files |

## Performance Considerations

The performance of ebook2audiobook in cloud environments varies significantly based on the hardware available:

- **CPU-only** (HuggingFace free tier):
  - Slow conversion (10-20× slower than real-time)
  - Best for short books or testing

- **GPU-accelerated** (Colab/Kaggle/HuggingFace paid tiers):
  - Near real-time conversion with XTTS
  - Multiple chapters processed quickly
  - Significant improvement for longer books

- **Model loading times** can be substantial in cloud environments:
  - Initial model download: 2-10 minutes depending on internet speed
  - Model loading into memory: 1-3 minutes depending on hardware

Sources:
- [README.md:449-457]()

## Cloud-Specific Configuration

When running in cloud environments, you may need to adjust certain parameters for optimal performance:

### HuggingFace Spaces Configuration

If duplicating the HuggingFace Space to your account, consider:

1. Selecting the appropriate hardware tier
2. Setting environment variables:
   - `HF_HUB_DISABLE_PROGRESS_BARS=1` (Can help with model downloads)
   - `HF_HUB_ENABLE_HF_TRANSFER=0` (For more reliable transfers)

### Google Colab and Kaggle Configuration

When running in notebook environments:

1. Mount Google Drive for persistent storage:
   ```python
   from google.colab import drive
   drive.mount('/content/drive')
   ```

2. Optimize memory usage for GPU environments by disabling text splitting for certain TTS engines:
   ```
   --enable_text_splitting False
   ```

Sources:
- [README.md:407-416]()

## Troubleshooting Cloud Deployments

Common issues when running ebook2audiobook in cloud environments:

1. **Session Timeout**:
   - Split large books into smaller chunks
   - Use a platform with longer session limits
   - Save intermediate results frequently

2. **Out of Memory Errors**:
   - Reduce batch size or model parameters
   - Process chapters sequentially rather than in parallel
   - Upgrade to a higher tier with more memory

3. **Slow Model Downloads**:
   - Set environment variables to disable progress bars
   - Use platforms with better network connectivity
   - Consider using pre-downloaded models when available

4. **Audio Quality Issues**:
   - GPU acceleration generally produces better quality audio
   - Adjust temperature, top_k, and top_p parameters for better results
   - Try different TTS engines if one produces poor results for a specific language

Sources:
- [README.md:407-416]()
- [README.md:449-457]()

## Conclusion

Cloud deployment provides a flexible way to use the ebook2audiobook system without installing dependencies or having powerful local hardware. The choice of platform depends on your specific needs:

- **HuggingFace Spaces**: Best for occasional use and non-technical users
- **Google Colab**: Good for experimentation and medium-sized books
- **Kaggle**: Best for consistent use with larger books

All platforms provide access to the same core functionality, with the main differences being in hardware availability, session limits, and user interface.

---

# Page: Development Guide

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

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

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



This page documents the organizational structure of the ebook2audiobook codebase, including the directory hierarchy, module organization, configuration file roles, and the complete dependency stack. It serves as a reference for developers who need to understand how the codebase is organized and how components are related.

For information about the build and deployment process, see [Docker Deployment](#5.3). For details about the CI/CD pipeline, see [CI/CD and Testing](#6.2).

---

## Project Directory Structure

The ebook2audiobook project follows a structured directory layout with clear separation between application code, configuration, data storage, and output.

```mermaid
graph TB
    Root["ebook2audiobook/<br/>(Root Directory)"]
    
    Root --> AppPy["app.py<br/>Main Entry Point"]
    Root --> VersionTxt["VERSION.txt<br/>Version String"]
    Root --> SetupPy["setup.py<br/>Setuptools Config"]
    Root --> PyprojectToml["pyproject.toml<br/>PEP 517/518 Build"]
    Root --> RequirementsTxt["requirements.txt<br/>Python Dependencies"]
    Root --> ReadmeMd["README.md<br/>Documentation"]
    Root --> FavicoIco["favicon.ico<br/>Web UI Icon"]
    
    Root --> LibDir["lib/<br/>Core Library"]
    Root --> ComponentsDir["components/<br/>Environment Patches"]
    Root --> PythonEnvDir["python_env/<br/>Virtual Environment"]
    Root --> ModelsDir["models/<br/>Model Cache"]
    Root --> TmpDir["tmp/<br/>Temporary Files"]
    Root --> EbooksDir["ebooks/<br/>Input eBooks"]
    Root --> VoicesDir["voices/<br/>Voice Files"]
    Root --> AudiobooksDir["audiobooks/<br/>Output Directory"]
    
    LibDir --> ConfPy["conf.py<br/>Global Config"]
    LibDir --> ConfLangPy["conf_lang.py<br/>Language Config"]
    LibDir --> ConfModelsPy["conf_models.py<br/>TTS Engine Config"]
    LibDir --> CorePy["core.py<br/>Conversion Logic"]
    LibDir --> GradioPy["gradio.py<br/>Web Interface"]
    LibDir --> ClassesDir["classes/<br/>OOP Components"]
    
    ClassesDir --> TTSManager["tts_manager.py"]
    ClassesDir --> TTSRegistry["tts_registry.py"]
    ClassesDir --> TTSEngines["tts_engines/<br/>Engine Implementations"]
    ClassesDir --> DeviceInstaller["device_installer.py"]
    ClassesDir --> VoiceExtractor["voice_extractor.py"]
    ClassesDir --> Others["subprocess_pipe.py<br/>background_detector.py<br/>vram_detector.py<br/>etc."]
    
    ComponentsDir --> Sitecustomize["sitecustomize.py<br/>Python Startup Hook"]
    
    ModelsDir --> TtsDir["tts/<br/>HuggingFace Cache"]
    ModelsDir --> StanzaDir["stanza/<br/>NLP Models"]
    ModelsDir --> ArgosDir["argostranslate/<br/>Translation Models"]
    ModelsDir --> TessdataDir["tessdata/<br/>OCR Language Data"]
    
    AudiobooksDir --> GuiDir["gui/<br/>Web UI Outputs"]
    AudiobooksDir --> CliDir["cli/<br/>Headless Outputs"]
    
    GuiDir --> GradioSubdir["gradio/<br/>Gradio Sessions"]
    GuiDir --> HostSubdir["host/<br/>Docker Host Mounts"]
    
    style Root fill:#f9f9f9
    style LibDir fill:#e3f2fd
    style ClassesDir fill:#e8f5e9
    style ModelsDir fill:#fff3e0
    style AudiobooksDir fill:#fce4ec
```

**Directory Purpose Summary:**

| Directory | Purpose | Created By |
|-----------|---------|------------|
| `lib/` | Core application modules and classes | Source code |
| `lib/classes/` | Object-oriented components (TTS engines, utilities) | Source code |
| `components/` | Python environment patches and customizations | Source code |
| `python_env/` | Isolated Python virtual environment | Installation script |
| `models/` | Cached ML models and language data | Runtime (lazy download) |
| `tmp/` | Temporary processing files (cleaned every 7 days) | Runtime |
| `ebooks/` | Input ebook storage for GUI | User upload |
| `voices/` | Voice cloning audio samples | User upload |
| `audiobooks/` | Final audiobook outputs | Runtime |

**Sources:** [lib/conf.py:9-18](), [lib/conf.py:141-189]()

---

## Module Organization

The application is organized into a hierarchical module structure with clear separation of concerns.

```mermaid
graph TB
    subgraph "Entry Point Layer"
        AppPy["app.py<br/>main()<br/>init_multiprocessing()<br/>check_virtual_env()<br/>check_python_version()"]
    end
    
    subgraph "Configuration Layer"
        ConfPy["lib/conf.py<br/>Environment Variables<br/>Hardware Mappings<br/>Directory Paths"]
        ConfLang["lib/conf_lang.py<br/>Language Codes<br/>Punctuation Rules<br/>NLP Settings"]
        ConfModels["lib/conf_models.py<br/>TTS_ENGINES<br/>default_engine_settings<br/>TTS_VOICE_CONVERSION"]
    end
    
    subgraph "Orchestration Layer"
        CorePy["lib/core.py<br/>convert_ebook()<br/>convert_ebook_batch()<br/>SessionContext<br/>SessionTracker"]
        GradioPy["lib/gradio.py<br/>build_interface()<br/>Gradio Component Definitions"]
    end
    
    subgraph "TTS Abstraction Layer"
        TTSManager["lib/classes/tts_manager.py<br/>TTSManager<br/>convert_sentence2audio()<br/>create_sentences2vtt()"]
        TTSRegistry["lib/classes/tts_registry.py<br/>TTSRegistry.ENGINES<br/>Registration System"]
    end
    
    subgraph "TTS Engine Implementations"
        EngineXTTS["tts_xtts.py<br/>TTSXTTSv2"]
        EngineBARK["tts_bark.py<br/>TTSBARK"]
        EngineVITS["tts_vits.py<br/>TTSVITS"]
        EngineFAIRSEQ["tts_fairseq.py<br/>TTSFAIRSEQ"]
        EngineTACO["tts_tacotron2.py<br/>TTSTACOTRON2"]
        EngineYOUR["tts_yourtts.py<br/>TTSYOURTTS"]
        TTSUtils["tts_utils.py<br/>TTSUtils<br/>Base Class"]
    end
    
    subgraph "Utility Layer"
        DeviceInstaller["device_installer.py<br/>DeviceInstaller<br/>detect_device()<br/>install_device_packages()"]
        VoiceExtractor["voice_extractor.py<br/>VoiceExtractor<br/>extract_voice()"]
        SubprocessPipe["subprocess_pipe.py<br/>SubprocessPipe<br/>run_external_command()"]
        BackgroundDetector["background_detector.py<br/>BackgroundDetector<br/>VAD Analysis"]
        VRAMDetector["vram_detector.py<br/>VRAMDetector<br/>get_vram_info()"]
    end
    
    AppPy --> ConfPy
    AppPy --> ConfLang
    AppPy --> ConfModels
    AppPy --> CorePy
    AppPy --> GradioPy
    AppPy --> DeviceInstaller
    
    CorePy --> TTSManager
    GradioPy --> CorePy
    
    TTSManager --> TTSRegistry
    TTSManager --> EngineXTTS
    TTSManager --> EngineBARK
    TTSManager --> EngineVITS
    TTSManager --> EngineFAIRSEQ
    TTSManager --> EngineTACO
    TTSManager --> EngineYOUR
    
    EngineXTTS --> TTSUtils
    EngineBARK --> TTSUtils
    EngineVITS --> TTSUtils
    EngineFAIRSEQ --> TTSUtils
    EngineTACO --> TTSUtils
    EngineYOUR --> TTSUtils
    
    TTSUtils --> VRAMDetector
    CorePy --> VoiceExtractor
    VoiceExtractor --> BackgroundDetector
    CorePy --> SubprocessPipe
```

**Key Module Responsibilities:**

| Module Path | Primary Classes/Functions | Responsibility |
|-------------|---------------------------|----------------|
| `app.py` | `main()`, `init_multiprocessing()` | Entry point, argument parsing, mode selection |
| `lib/conf.py` | Global constants | Environment configuration, directory paths |
| `lib/conf_lang.py` | Language mappings | Multi-language NLP settings |
| `lib/conf_models.py` | `TTS_ENGINES` dict | TTS engine registry and defaults |
| `lib/core.py` | `convert_ebook()`, `SessionContext` | Core conversion logic and state management |
| `lib/gradio.py` | `build_interface()` | Gradio web UI construction |
| `lib/classes/tts_manager.py` | `TTSManager` | Facade for TTS engine abstraction |
| `lib/classes/tts_registry.py` | `TTSRegistry` | Factory pattern for engine instantiation |
| `lib/classes/tts_utils.py` | `TTSUtils` | Base class with GPU management utilities |
| `lib/classes/device_installer.py` | `DeviceInstaller` | Hardware detection and PyTorch installation |
| `lib/classes/voice_extractor.py` | `VoiceExtractor` | Voice cloning preprocessing pipeline |

**Sources:** [app.py:1-354](), [lib/__init__.py:1-58](), [lib/classes/tts_manager.py:1-26]()

---

## Build and Package Configuration Files

The project uses multiple configuration files to support different packaging and build systems.

```mermaid
graph LR
    subgraph "Package Metadata Files"
        VersionTxt["VERSION.txt<br/>'26.1.14'"]
        SetupPy["setup.py<br/>Setuptools (Legacy)"]
        PyprojectToml["pyproject.toml<br/>PEP 517/518 (Modern)"]
    end
    
    subgraph "Dependency Specifications"
        RequirementsTxt["requirements.txt<br/>37 packages"]
        RequiresTxt["ebook2audiobook.egg-info/<br/>requires.txt<br/>(Generated)"]
    end
    
    subgraph "Build Outputs"
        EggInfo["ebook2audiobook.egg-info/<br/>Package Metadata"]
        WheelDist["dist/<br/>Built Wheel"]
    end
    
    VersionTxt --> SetupPy
    VersionTxt --> PyprojectToml
    RequirementsTxt --> SetupPy
    RequirementsTxt --> PyprojectToml
    
    SetupPy --> EggInfo
    PyprojectToml --> EggInfo
    EggInfo --> RequiresTxt
    
    SetupPy --> WheelDist
    PyprojectToml --> WheelDist
    
    style VersionTxt fill:#fff3cd
    style RequirementsTxt fill:#d1ecf1
```

### VERSION.txt

Single-line version string used by both `setup.py` and `pyproject.toml`. Currently at version `26.1.14`.

**Sources:** [VERSION.txt:1](), [lib/conf.py:63]()

### setup.py

Legacy setuptools configuration that provides:
- Package metadata (name, description, author)
- Entry point definition: `ebook2audiobook = app:main`
- Post-install hook that attempts to download unidic language data
- Dynamic version loading from `VERSION.txt`

```python
# Key sections from setup.py
setup(
    name='ebook2audiobook',
    version=get_version(),
    python_requires=">3.9,<3.13",
    entry_points={
        "console_scripts": [
            "ebook2audiobook = app:main",
        ],
    },
    cmdclass={
        'install': PostInstallCommand,  # Downloads unidic
    }
)
```

**Sources:** [setup.py:1-54]()

### pyproject.toml

Modern PEP 517/518 configuration that defines:
- Build system requirements: `setuptools >= 64`
- Project metadata identical to `setup.py`
- Dependency list inline (duplicates `requirements.txt`)
- Entry point: `ebook2audiobook = app:main`

Both files coexist for compatibility with different installation methods.

**Sources:** [pyproject.toml:1-68]()

---

## Python Dependencies

The project requires 40+ Python packages spanning multiple categories: deep learning, NLP, audio processing, document parsing, and web interfaces.

### Dependency Categories

```mermaid
graph TB
    subgraph "Core ML Framework"
        Torch["torch <= 2.7.1<br/>PyTorch Deep Learning"]
        Torchaudio["torchaudio <= 2.7.1<br/>Audio Processing"]
        Torchvggish["torchvggish<br/>Audio Feature Extraction"]
    end
    
    subgraph "TTS Engines"
        CoquiTTS["coqui-tts[languages] == 0.27.2<br/>Multi-engine TTS"]
        Demucs["demucs<br/>Source Separation"]
        PyannoteAudio["pyannote-audio == 3.4.0<br/>Voice Activity Detection"]
        PhonemizerFork["phonemizer-fork<br/>Text to Phonemes"]
    end
    
    subgraph "NLP & Language Processing"
        Stanza["stanza == 1.10.1<br/>Multi-language NLP"]
        Num2words["num2words @ git+<br/>Number to Text"]
        Jieba["jieba<br/>Chinese Segmentation"]
        Nagisa["nagisa<br/>Japanese Segmentation"]
        Pycantonese["pycantonese<br/>Cantonese Processing"]
        Pypinyin["pypinyin<br/>Chinese Pinyin"]
        Pythainlp["pythainlp<br/>Thai Processing"]
        Soynlp["soynlp<br/>Korean Processing"]
        HangulRomanize["hangul-romanize<br/>Korean Romanization"]
        IndicNLP["indic-nlp-library<br/>Indian Languages"]
        Unidic["unidic<br/>Japanese Dictionary"]
        Langdetect["langdetect<br/>Language Detection"]
        Unidecode["unidecode<br/>Unicode to ASCII"]
        ArgosTranslate["argostranslate == 1.10.0<br/>Machine Translation"]
        Iso639["iso639-lang<br/>Language Code Mapping"]
    end
    
    subgraph "Document Processing"
        Ebooklib["ebooklib<br/>EPUB Parsing"]
        Pymupdf["pymupdf<br/>PDF Processing"]
        PymupdfLayout["pymupdf-layout<br/>PDF Layout Analysis"]
        Pytesseract["pytesseract<br/>OCR Engine"]
        BeautifulSoup["beautifulsoup4<br/>HTML Parsing"]
    end
    
    subgraph "Audio Processing"
        Pydub["pydub<br/>Audio Manipulation"]
        Mutagen["mutagen<br/>Audio Metadata"]
    end
    
    subgraph "Web Interface"
        Gradio["gradio == 5.49.1<br/>Web UI Framework"]
        Fastapi["fastapi<br/>REST API"]
    end
    
    subgraph "Utilities"
        Tqdm["tqdm<br/>Progress Bars"]
        Regex["regex<br/>Advanced Regex"]
        Packaging["packaging<br/>Version Parsing"]
        Docker["docker<br/>Docker API"]
        HfXet["hf_xet<br/>HuggingFace Utils"]
        PyOpenGL["PyOpenGL<br/>Graphics"]
    end
```

**Sources:** [requirements.txt:1-37](), [pyproject.toml:19-57](), [ebook2audiobook.egg-info/requires.txt:1-37]()

### Critical Version Constraints

The project enforces strict version constraints on key packages to ensure compatibility:

| Package | Constraint | Reason |
|---------|------------|--------|
| `torch` | `<= 2.7.1` | API stability, hardware compatibility |
| `torchaudio` | `<= 2.7.1` | Must match PyTorch version |
| `stanza` | `== 1.10.1` | Known working version for multi-language NLP |
| `coqui-tts[languages]` | `== 0.27.2` | Last version before deprecation |
| `pyannote-audio` | `<= 3.4.0` | Speaker diarization compatibility |
| `argostranslate` | `<= 1.10.0` | Translation model stability |
| `gradio` | `== 5.49.1` | UI component compatibility |

**Python Version Requirement:** `3.10 <= version <= 3.12`

**Sources:** [requirements.txt:31-37](), [lib/conf.py:6-7](), [app.py:44-56]()

### Installation Sequence

The dependency installation follows this sequence in Native mode:

1. **System dependencies** (via platform package managers)
   - calibre, ffmpeg, espeak-ng, tesseract, nodejs, sox
2. **Python environment** (Miniforge3 virtual environment)
3. **PyTorch variant** (CUDA/ROCm/XPU/MPS/CPU specific)
4. **Core dependencies** (requirements.txt)
5. **Post-install hooks** (unidic download via `setup.py`)

For Docker mode, all dependencies are pre-installed in the container image.

**Sources:** [app.py:228-236](), [setup.py:20-26]()

---

## Environment Initialization

### sitecustomize.py Hook

The `components/sitecustomize.py` file is a Python startup hook that executes before user code. It patches the `transformers` library to bypass model safety checks that can cause issues during PyTorch builds and Jetson CUDA environments.

```mermaid
sequenceDiagram
    participant Python as Python Interpreter
    participant Site as sitecustomize.py
    participant Sys as sys.meta_path
    participant Trans as transformers module
    participant User as User Code
    
    Python->>Site: Auto-load on startup
    Site->>Site: Check TORCH_BUILD env
    
    alt Build Mode Active
        Site->>Site: Skip patch (inactive)
    else Normal Mode
        Site->>Sys: Insert TransformersHook
        Site->>Python: Hook installed
    end
    
    Python->>User: Run user code
    User->>Trans: import transformers
    
    alt Hook Installed
        Sys->>Site: Intercept import
        Site->>Trans: Patch check_torch_load_is_safe
        Site->>User: Return patched module
    else Hook Skipped
        Trans->>User: Return original module
    end
```

**Key Features:**
- Lazy activation: only patches when `transformers` is actually imported
- Build-safe: auto-detects PyTorch/CMake build contexts and becomes inactive
- Idempotent: can be re-loaded without side effects
- Debug mode: enabled via `DEBUG_SITECUSTOMIZE=1` environment variable

**Sources:** [components/sitecustomize.py:1-88]()

### Environment Variables

The `lib/conf.py` module sets 30+ environment variables at import time to configure runtime behavior:

| Category | Variables | Purpose |
|----------|-----------|---------|
| **Encoding** | `PYTHONUTF8`, `PYTHONIOENCODING` | Force UTF-8 encoding |
| **TOS Agreement** | `COQUI_TOS_AGREED` | Auto-accept Coqui TTS terms |
| **Calibre** | `CALIBRE_NO_NATIVE_FILEDIALOGS`, `CALIBRE_TEMP_DIR`, `CALIBRE_CONFIG_DIRECTORY` | Configure ebook-convert tool |
| **Gradio** | `GRADIO_DEBUG`, `DO_NOT_TRACK` | Web UI configuration |
| **Model Caching** | `HUGGINGFACE_HUB_CACHE`, `HF_HOME`, `TTS_CACHE`, `TORCH_HOME` | Redirect model downloads to `models/` |
| **PyTorch** | `PYTORCH_ENABLE_MPS_FALLBACK`, `PYTORCH_CUDA_ALLOC_CONF`, `CUDA_DEVICE_ORDER` | GPU memory management |
| **Specialized** | `STANZA_RESOURCES_DIR`, `TESSDATA_PREFIX`, `ESPEAK_DATA_PATH` | NLP and OCR data paths |

**Sources:** [lib/conf.py:22-58]()

---

## Import Path Resolution

The application uses the `lib/__init__.py` module to provide a unified import interface for configuration values.

```mermaid
graph LR
    subgraph "Downstream Modules"
        AppPy["app.py"]
        CorePy["lib/core.py"]
        GradioPy["lib/gradio.py"]
        Classes["lib/classes/*"]
    end
    
    subgraph "lib/__init__.py Exports"
        FromConf["from .conf import:<br/>NATIVE, FULL_DOCKER<br/>prog_version, devices<br/>models_dir, tmp_dir<br/>interface_port, etc."]
        FromConfLang["from .conf_lang import:<br/>language_mapping<br/>punctuation_list<br/>specialchars_mapping<br/>etc."]
        FromConfModels["from .conf_models import:<br/>TTS_ENGINES<br/>default_engine_settings<br/>xtts_builtin_speakers_list<br/>etc."]
    end
    
    subgraph "Configuration Sources"
        ConfPy["lib/conf.py"]
        ConfLangPy["lib/conf_lang.py"]
        ConfModelsPy["lib/conf_models.py"]
    end
    
    ConfPy --> FromConf
    ConfLangPy --> FromConfLang
    ConfModelsPy --> FromConfModels
    
    FromConf --> AppPy
    FromConf --> CorePy
    FromConf --> GradioPy
    FromConf --> Classes
    
    FromConfLang --> CorePy
    FromConfLang --> Classes
    
    FromConfModels --> AppPy
    FromConfModels --> CorePy
    FromConfModels --> GradioPy
```

This pattern allows downstream code to import configuration with clean paths:

```python
from lib.conf import models_dir, devices, prog_version
from lib.conf_lang import language_mapping, default_language_code
from lib.conf_models import TTS_ENGINES, default_engine_settings
```

**Sources:** [lib/__init__.py:1-58](), [app.py:3-5]()

---

## Dependency Installation Flow

The native installation mode uses `DeviceInstaller` to detect hardware and install appropriate PyTorch variants.

```mermaid
graph TB
    Start["app.py:main()"]
    CheckMode{script_mode<br/>== NATIVE?}
    
    CreateInstaller["DeviceInstaller()<br/>device_installer.py"]
    InstallPy["install_python_packages()<br/>pip install -r requirements.txt"]
    
    DetectHW["check_device_info()<br/>Detect CUDA/ROCm/XPU/MPS"]
    
    InstallDevice["install_device_packages()<br/>Install PyTorch variant"]
    
    subgraph "PyTorch Variant Selection"
        CPU["CPU: torch (no suffix)"]
        CUDA["CUDA: torch+cu118/cu121/etc."]
        ROCm["ROCm: torch+rocm5.7/6.0/etc."]
        XPU["XPU: torch+xpu"]
        MPS["MPS: torch (with mps support)"]
        Jetson["Jetson: torch (custom wheel)"]
    end
    
    Continue["Continue to app logic"]
    
    Start --> CheckMode
    CheckMode -->|Yes| CreateInstaller
    CheckMode -->|No Docker| Continue
    
    CreateInstaller --> InstallPy
    InstallPy --> DetectHW
    
    DetectHW --> InstallDevice
    
    InstallDevice --> CPU
    InstallDevice --> CUDA
    InstallDevice --> ROCm
    InstallDevice --> XPU
    InstallDevice --> MPS
    InstallDevice --> Jetson
    
    CPU --> Continue
    CUDA --> Continue
    ROCm --> Continue
    XPU --> Continue
    MPS --> Continue
    Jetson --> Continue
```

**PyTorch URL Matrix:** The `torch_matrix` dictionary in `lib/conf.py` defines download URLs for each hardware variant:

```python
torch_matrix = {
    "cu118": {"url": "https://download.pytorch.org/whl"},
    "cu121": {"url": "https://download.pytorch.org/whl"},
    # ... 18 more variants
    "rocm6.0": {"url": "https://download.pytorch.org/whl"},
    "jetson60": {"url": "https://www.e-blokos.com/whl/jetson"},
}
```

**Sources:** [app.py:228-236](), [lib/conf.py:100-129]()

---

## File Path References and Imports

The codebase uses absolute paths extensively to avoid import issues across different execution contexts (CLI, GUI, Docker).

### Path Construction Pattern

```python
# From lib/conf.py
tmp_dir = os.path.abspath('tmp')
models_dir = os.path.abspath('models')
ebooks_dir = os.path.abspath('ebooks')
voices_dir = os.path.abspath('voices')
tts_dir = os.path.join(models_dir, 'tts')
components_dir = os.path.abspath('components')
```

### Component Discovery

The `components/` directory is added to `sys.path` to enable the `sitecustomize.py` hook:

```python
# Automatic discovery via PYTHONPATH or pip install
# sitecustomize.py executes on Python startup
```

**Sources:** [lib/conf.py:9-18](), [components/sitecustomize.py:1-88]()

---

## Package Distribution Metadata

When installed via `pip install .` or `python setup.py install`, the package generates standard metadata in `ebook2audiobook.egg-info/`:

```
ebook2audiobook.egg-info/
├── PKG-INFO           # Package metadata
├── SOURCES.txt        # Files included in distribution
├── dependency_links.txt
├── entry_points.txt   # Console script entry points
├── requires.txt       # Dependency list
└── top_level.txt      # Top-level modules
```

The `entry_points.txt` file defines the command-line script:

```
[console_scripts]
ebook2audiobook = app:main
```

This allows users to invoke `ebook2audiobook` from any directory after installation.

**Sources:** [setup.py:44-49](), [pyproject.toml:65](), [ebook2audiobook.egg-info/requires.txt:1-37]()

---

## Multiprocessing Configuration

The `init_multiprocessing()` function in `app.py` configures the multiprocessing start method based on platform:

| Platform | Start Method | Reason |
|----------|--------------|--------|
| macOS (darwin) | `fork` | Faster process creation, shared memory |
| Linux | `fork` | Faster process creation, shared memory |
| Windows | `spawn` | Required by Windows (no fork support) |

This ensures proper session isolation when running concurrent conversions in GUI mode.

**Sources:** [app.py:10-25](), [app.py:353]()

---

## Summary

The ebook2audiobook project is organized as follows:

- **Entry point:** `app.py` with argument parsing and mode routing
- **Core logic:** `lib/` module with configuration, orchestration, and TTS abstraction
- **Configuration:** Three-tier system (`conf.py`, `conf_lang.py`, `conf_models.py`)
- **Dependencies:** 40+ packages covering ML, NLP, audio, documents, and web UI
- **Package management:** Dual setup (`setup.py` + `pyproject.toml`) for compatibility
- **Environment patching:** `sitecustomize.py` hook for runtime fixes
- **Hardware detection:** `DeviceInstaller` for automatic PyTorch variant installation
- **Storage hierarchy:** Separate directories for models, temporary files, inputs, and outputs

All paths use absolute references for cross-platform reliability, and environment variables redirect third-party library caches to a unified `models/` directory.

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/Docker-Build.yml
- .github/workflows/E2A-Test.yml
- .github/workflows/oldDockerBasedWorkflows.zip
- .github/workflows/update-huggingface-space.yml
- tools/workflow-testing/urd-script_davanagari-test.txt

</details>



This document describes the automated testing and continuous integration/deployment (CI/CD) infrastructure for the ebook2audiobook system. It covers the three primary GitHub Actions workflows that validate code changes, build Docker images for multiple hardware platforms, and synchronize deployments to HuggingFace Spaces.

For information about Docker deployment configurations and image variants, see [Docker Deployment](#5.3). For details on hardware detection and platform support, see [Hardware Detection and Device Support](#5.1).

---

## Overview of CI/CD Pipelines

The ebook2audiobook project uses three interconnected GitHub Actions workflows to ensure code quality and automate deployments:

| Workflow | Trigger | Purpose | Artifacts |
|----------|---------|---------|-----------|
| **E2A-Test** | PR, push, release, manual | Execute 13 test scenarios across all TTS engines | Audiobook outputs |
| **Docker-Build** | After E2A-Test success, manual | Build multi-platform Docker images | Docker images on Docker Hub |
| **update-huggingface-space** | After Docker-Build, daily schedule, manual | Synchronize HuggingFace Space deployment | Updated Space repository |

```mermaid
graph LR
    subgraph "Trigger Events"
        PR["Pull Request"]
        Push["Push to main"]
        Release["Release Published"]
        Manual["workflow_dispatch"]
        Schedule["Daily Cron"]
    end
    
    subgraph "E2A-Test Workflow"
        Clone["Clone & Merge Strategy"]
        Setup["Install Dependencies"]
        TestLoop["Run 13 Test Scenarios"]
        Artifacts["Upload Audiobook Artifacts"]
    end
    
    subgraph "Docker-Build Workflow"
        BuildCheck{"E2A-Test<br/>Success?"}
        BuildCPU["Build CPU Image<br/>amd64 + arm64"]
        BuildCUDA["Build CUDA 12.8<br/>amd64 only"]
        BuildHF["Build HuggingFace<br/>amd64 only"]
        Push2Hub["Push to Docker Hub"]
    end
    
    subgraph "HuggingFace Update"
        CheckSpace["Check Space Status"]
        UpdateREADME["Update VERSION<br/>in README.md"]
        PushHF["Push to HF Space"]
    end
    
    PR --> Clone
    Push --> Clone
    Release --> Clone
    Manual --> Clone
    
    Clone --> Setup
    Setup --> TestLoop
    TestLoop --> Artifacts
    
    Artifacts --> BuildCheck
    BuildCheck -->|Success| BuildCPU
    BuildCheck -->|Success| BuildCUDA
    BuildCheck -->|Success| BuildHF
    
    BuildCPU --> Push2Hub
    BuildCUDA --> Push2Hub
    BuildHF --> Push2Hub
    
    Push2Hub --> CheckSpace
    Schedule --> CheckSpace
    CheckSpace --> UpdateREADME
    UpdateREADME --> PushHF
```

**Sources:** [.github/workflows/E2A-Test.yml:1-319](), [.github/workflows/Docker-Build.yml:1-186](), [.github/workflows/update-huggingface-space.yml:1-119]()

---

## E2A-Test Workflow Architecture

The **E2A-Test** workflow is the primary validation mechanism, executing comprehensive integration tests across all supported TTS engines, voice cloning features, and document formats.

### Workflow Configuration and Triggers

```yaml
on:
  workflow_dispatch:
    inputs:
      wipeAndReinstall:
        type: boolean
  pull_request:
    branches: [main]
    types: [opened, synchronize, reopened]
    paths-ignore: [README.md, dockerfiles/**, ...]
  push:
    branches: [main]
    paths-ignore: [README.md, dockerfiles/**, ...]
  release:
    types: [published]
```

The workflow ignores documentation changes and Docker-related files to avoid unnecessary test runs.

**Sources:** [.github/workflows/E2A-Test.yml:3-42]()

### Repository Clone and PR Merge Simulation

The workflow implements a sophisticated git strategy to accurately test pull requests by simulating GitHub's merge behavior:

```mermaid
sequenceDiagram
    participant W as "Workflow Runner"
    participant R as "Repository Check"
    participant G as "Git Operations"
    participant M as "Merge Simulation"
    
    W->>R: Check if repo exists
    
    alt Repo Exists
        R->>G: Reuse existing clone
        G->>G: git reset --hard
        G->>G: git fetch --all --prune
    else Fresh Clone
        R->>G: git clone repository
    end
    
    alt Pull Request Event
        G->>M: Fetch base branch
        M->>M: Fetch head from fork
        M->>M: Checkout base branch
        M->>M: git merge --no-ff head
        
        alt Merge Conflict
            M->>M: git clean -ffd lib/
            M->>M: Retry merge
        end
    else Direct Push/Release
        G->>M: git checkout commit SHA
    end
    
    M->>W: Final repo state ready
```

This approach ensures that tests run against the exact code that would result from merging the PR, detecting integration conflicts early.

**Sources:** [.github/workflows/E2A-Test.yml:87-185]()

### OS Detection and Script Selection

The workflow dynamically determines the appropriate launcher script based on the operating system:

| OS | Script | Command Wrapper |
|----|--------|-----------------|
| Windows | `ebook2audiobook.cmd` | `cmd //c` |
| Unix (macOS/Linux) | `ebook2audiobook.sh` | Direct execution |

```bash
if [[ "${{ matrix.os }}" == "windows" ]]; then
  echo "RUN_CMD=cmd //c ebook2audiobook.cmd" >> $GITHUB_ENV
else
  echo "RUN_CMD=./ebook2audiobook.sh" >> $GITHUB_ENV
fi
```

The `RUN_CMD` environment variable is then used throughout the workflow to invoke the application consistently.

**Sources:** [.github/workflows/E2A-Test.yml:68-80]()

---

## Test Scenario Coverage

The E2A-Test workflow executes **13 distinct test scenarios** covering different combinations of TTS engines, languages, voice customization methods, and document formats:

### Test Matrix

| # | Test Name | Engine | Language | Voice Type | Input Format | Special Features |
|---|-----------|--------|----------|------------|--------------|------------------|
| 1 | English TACOTRON2 Custom-Voice | TACOTRON2 | eng | Custom WAV | TXT | Voice conversion |
| 2 | English FAIRSEQ OCR | FAIRSEQ | eng | Default | JPG | OCR processing |
| 3 | Haitian Creole FAIRSEQ OCR | FAIRSEQ | hat | Default | PDF | OCR + low-resource language |
| 4 | English FAIRSEQ Custom-Voice | FAIRSEQ | eng | Custom WAV | TXT | Voice cloning |
| 5 | Unusual FAIRSEQ Custom-Voice | FAIRSEQ | urd-script_devanagari | Custom WAV | TXT | Non-Latin script |
| 6 | English VITS Custom-Voice | VITS | eng | Custom WAV | TXT | Voice cloning |
| 7 | Hungarian VITS Custom-Voice | VITS | hun | Custom WAV | TXT | Non-English + voice clone |
| 8 | English YOURTTS Batch | YOURTTS | eng | Custom WAV | Multiple TXT | Batch processing (`--ebooks_dir`) |
| 9 | Default XTTSv2 Custom-Voice | XTTSv2 | eng | Custom WAV | TXT | Standard voice cloning |
| 10 | Hungarian XTTSv2 Custom-Voice | XTTSv2 | hun | Custom WAV | TXT | Multi-language support |
| 11 | English XTTSv2 Fine-Tuned | XTTSv2 | eng | AiExplained preset | TXT | Preset fine-tuned model |
| 12 | English XTTSv2 Custom Model | XTTSv2 | eng | Custom ZIP | TXT | User-uploaded fine-tuned model |
| 13 | English BARK Custom-Voice | BARK | eng | Custom WAV | TXT | High-realism synthesis |

```mermaid
graph TB
    subgraph "Voice Input Methods"
        CustomVoice["Custom Voice WAV<br/>9 tests"]
        PresetModel["Fine-Tuned Preset<br/>1 test"]
        CustomModel["Custom Model ZIP<br/>1 test"]
        Default["Default Voice<br/>2 tests"]
    end
    
    subgraph "TTS Engines Tested"
        TACO["TACOTRON2<br/>1 test"]
        FAIR["FAIRSEQ<br/>4 tests"]
        VITS["VITS<br/>2 tests"]
        YOUR["YOURTTS<br/>1 test"]
        XTTS["XTTSv2<br/>4 tests"]
        BARK["BARK<br/>1 test"]
    end
    
    subgraph "Document Formats"
        TXT["TXT<br/>10 tests"]
        JPG["JPG with OCR<br/>1 test"]
        PDF["PDF with OCR<br/>1 test"]
        Batch["Batch Directory<br/>1 test"]
    end
    
    subgraph "Language Coverage"
        English["English<br/>9 tests"]
        Hungarian["Hungarian<br/>2 tests"]
        Haitian["Haitian Creole<br/>1 test"]
        Urdu["Urdu Devanagari<br/>1 test"]
    end
```

**Sources:** [.github/workflows/E2A-Test.yml:202-311]()

### Example Test Execution

Each test step follows a consistent pattern:

```bash
cd ~/ebook2audiobook
if [ "$IS_WINDOWS" != "true" ]; then conda deactivate 2>/dev/null || true; fi

$RUN_CMD --headless \
  --language eng \
  --ebook "tools/workflow-testing/test1.txt" \
  --tts_engine TACOTRON2 \
  --voice "voices/eng/elder/male/DavidAttenborough.wav" \
  --output_dir ~/ebook2audiobook/audiobooks/TACOTRON2
```

Tests use the `--headless` flag to bypass the Gradio interface and the shared voice file `DavidAttenborough.wav` for consistency.

**Sources:** [.github/workflows/E2A-Test.yml:202-208]()

### Custom Model Test with Cleanup

Test #12 demonstrates custom fine-tuned model handling:

```bash
# Download custom model ZIP if not cached
[ ! -f BadCartmanSouthPark.zip ] && \
  curl -L "https://huggingface.co/.../BadCartmanSouthPark.zip" \
  -o BadCartmanSouthPark.zip || echo "Already exists"

# Run test with custom model
$RUN_CMD --headless --language eng \
  --ebook "tools/workflow-testing/test1.txt" \
  --custom_model "BadCartmanSouthPark.zip" \
  --tts_engine XTTSv2 \
  --output_dir ~/ebook2audiobook/audiobooks/XTTSv2FineTuneCustom

# Clean up session cache
rm -rf ./models/__sessions
```

This test validates the custom model upload feature (see [Fine-Tuned Models and Custom Models](#4.2)) and ensures proper cleanup of session directories.

**Sources:** [.github/workflows/E2A-Test.yml:291-303]()

---

## Artifact Management

### Audiobook Output Structure

The workflow creates separate output directories for each test scenario to prevent conflicts:

```bash
mkdir -p ~/ebook2audiobook/audiobooks/{
  TACOTRON2,FAIRSEQ,UnFAIRSEQ,VITS,YOURTTS,
  XTTSv2,XTTSv2FineTune,XTTSv2FineTuneCustom,BARK
}
```

Before tests run, existing outputs are purged:

```bash
find ~/ebook2audiobook/audiobooks/{...} -mindepth 1 -exec rm -rf {} +
```

**Sources:** [.github/workflows/E2A-Test.yml:187-191]()

### Artifact Upload

All generated audiobooks are uploaded as workflow artifacts, even if tests fail (`if: always()`):

```yaml
- name: Upload audiobooks folder artifact
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: audiobooks-${{ matrix.os }}
    path: ~/ebook2audiobook/audiobooks
```

This enables post-mortem analysis of failed tests by examining the generated audio output.

**Sources:** [.github/workflows/E2A-Test.yml:313-318]()

---

## Docker Build Workflow

The **Docker-Build** workflow constructs multi-platform Docker images after successful test completion. It runs on a self-hosted macOS runner with Docker Buildx support.

### Workflow Triggers and Dependencies

```yaml
on:
  workflow_dispatch:
    inputs:
      wipeAndReinstall: boolean
  workflow_run:
    workflows: ["E2A Test"]
    types: [completed]
    branches: [main]

jobs:
  DockerBuild:
    if: ${{ github.event.workflow_run.conclusion == 'success' }}
```

The workflow only executes if the E2A-Test workflow completed successfully, ensuring only validated code is containerized.

**Sources:** [.github/workflows/Docker-Build.yml:3-19]()

### Image Build Matrix

The workflow builds three primary image variants with multiple tags:

```mermaid
graph TB
    subgraph "CPU Image"
        CPUBuild["docker buildx build<br/>--platform linux/amd64,linux/arm64"]
        CPUTags["Tags:<br/>• {hash}-cpu<br/>• {release}-cpu<br/>• cpu"]
    end
    
    subgraph "CUDA 12.8 Image"
        CUDABuild["docker buildx build<br/>--platform linux/amd64"]
        CUDATags["Tags:<br/>• {hash}-cu128<br/>• {release}-cu128<br/>• cu128<br/>• latest"]
    end
    
    subgraph "HuggingFace Image"
        HFBuild["docker buildx build<br/>-f HuggingfaceDockerfile<br/>--platform linux/amd64"]
        HFTags["Tag:<br/>• HuggingfaceSpace"]
    end
    
    CPUBuild --> CPUTags
    CUDABuild --> CUDATags
    HFBuild --> HFTags
    
    CPUTags --> Push["Docker Hub<br/>drewThomasson/ebook2audiobook"]
    CUDATags --> Push
    HFTags --> Push
```

**Sources:** [.github/workflows/Docker-Build.yml:140-178]()

### Build Arguments and Device Configuration

Each image receives device-specific build arguments:

**CPU Image:**
```bash
--build-arg DEVICE_TAG=cpu
--build-arg DOCKER_DEVICE_STR='{
  "name": "cpu",
  "os": "manylinux_2_28",
  "arch": "x86_64",
  "pyvenv": [3, 12],
  "tag": "cpu",
  "note": "CPU only"
}'
```

**CUDA 12.8 Image:**
```bash
--build-arg DEVICE_TAG=cu128
--build-arg DOCKER_DEVICE_STR='{
  "name": "cuda",
  "os": "manylinux_2_28",
  "arch": "x86_64",
  "pyvenv": [3, 12],
  "tag": "cu128",
  "note": "CUDA 12.8"
}'
```

The `DOCKER_DEVICE_STR` is used by the DeviceInstaller to determine which PyTorch variant to install (see [Hardware Detection and Device Support](#5.1)).

**Sources:** [.github/workflows/Docker-Build.yml:146-164]()

### Tagging Strategy

The workflow implements a three-tier tagging scheme:

1. **Commit-specific:** `{githash}-{device}` (e.g., `abc123def-cu128`)
2. **Release-specific:** `{version}-{device}` (e.g., `v2.1.0-cu128`)
3. **Latest alias:** `{device}` and `latest` for CUDA image

```bash
GIT_HASH=${GITHUB_SHA::9}
RELEASE_TAG=$(curl -s https://api.github.com/.../releases/latest | jq -r .tag_name)

CUDA_TAG_1="${DOCKER_USERNAME}/ebook2audiobook:${GIT_HASH}-cu128"
CUDA_TAG_2="${DOCKER_USERNAME}/ebook2audiobook:${RELEASE_TAG}-cu128"
CUDA_TAG_3="${DOCKER_USERNAME}/ebook2audiobook:cu128"
CUDA_TAG_4="${DOCKER_USERNAME}/ebook2audiobook:latest"
```

This allows users to pin to specific versions or track the latest stable release.

**Sources:** [.github/workflows/Docker-Build.yml:125-168]()

### Docker Buildx Configuration

The workflow uses Docker Buildx with special entitlements for advanced features:

```yaml
- name: Set up Docker Buildx
  uses: docker/setup-buildx-action@v2
  with:
    driver: docker-container
    buildkitd-flags: "--allow-insecure-entitlement security.insecure 
                      --allow-insecure-entitlement network.host"
```

This enables multi-platform builds and network access during build time (required for downloading models).

**Sources:** [.github/workflows/Docker-Build.yml:113-117]()

### Cleanup Operations

After building all images, the workflow performs aggressive cleanup to reclaim disk space on the self-hosted runner:

```bash
docker system prune -af --volumes
docker buildx prune -af
```

**Sources:** [.github/workflows/Docker-Build.yml:181-184]()

---

## HuggingFace Space Synchronization

The **update-huggingface-space** workflow maintains the public demo deployment on HuggingFace Spaces, ensuring it stays synchronized with the main repository.

### Workflow Architecture

```mermaid
sequenceDiagram
    participant T as "Trigger"
    participant C as "check-space Job"
    participant U as "update-huggingface Job"
    participant API as "HuggingFace API"
    participant Repo as "HF Space Repo"
    
    T->>C: Trigger workflow
    C->>API: GET /api/spaces/{id}/runtime
    API-->>C: Return space status
    
    alt Space Not Running
        C->>U: Proceed with update
        U->>U: Clone HF Space repo
        U->>U: Read VERSION.txt from source
        U->>U: Update README.md title
        U->>U: Append to updates.txt
        U->>Repo: git push changes
        Repo->>Repo: Rebuild Space
    else Space Running
        C->>U: Skip update
    end
```

**Sources:** [.github/workflows/update-huggingface-space.yml:18-118]()

### Space Status Check

The workflow first verifies the Space status to avoid disrupting active user sessions:

```python
def check_space_status(space_id):
    url = f"https://huggingface.co/api/spaces/{space_id}/runtime"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        status = data.get("stage", "UNKNOWN")
        return status
    return "ERROR"

status = check_space_status("drewThomasson/ebook2audiobook")
is_running = "true" if status == "RUNNING" else "false"
```

The `update-huggingface` job only executes if the Space status is **not** `RUNNING`.

**Sources:** [.github/workflows/update-huggingface-space.yml:38-75]()

### Version Synchronization

The workflow reads the version from `VERSION.txt` in the main repository and updates the HuggingFace Space's README:

```bash
VERSION=$(cat source/VERSION.txt | tr -d ' \t\n')
cd ebook2audiobook

# Update README title with version
sed -i "s/^title: Ebook2audiobook v[0-9.]\+/title: Ebook2audiobook v$VERSION/" README.md

# Append update marker
echo "update" >> updates.txt

git add updates.txt README.md
git commit -m "Update version in README to $VERSION and add update entry"
git push
```

The `updates.txt` file serves as a simple trigger mechanism for Space rebuilds.

**Sources:** [.github/workflows/update-huggingface-space.yml:102-118]()

### Authentication Configuration

The workflow uses Git LFS (for large model files) and HuggingFace credentials:

```bash
# Install Git LFS
curl -s https://packagecloud.io/.../script.deb.sh | sudo bash
sudo apt-get install git-lfs
git lfs install

# Configure HuggingFace credentials
echo "machine huggingface.co login api password ${{ secrets.HUGGINGFACE_TOKEN }}" >> ~/.netrc
```

The `HUGGINGFACE_TOKEN` secret must have write access to the Space repository.

**Sources:** [.github/workflows/update-huggingface-space.yml:87-96]()

---

## Self-Hosted Runner Infrastructure

### Runner Configuration

The workflows run on self-hosted runners with the following labels:

```yaml
runs-on: [self-hosted, "${{ matrix.os }}"]
```

Currently, only macOS runners are configured, though the workflow includes detection logic for Windows and Linux:

```yaml
strategy:
  fail-fast: false
  matrix:
    os: [macos]  # windows and linux can be added
```

**Sources:** [.github/workflows/E2A-Test.yml:46-51]()

### Platform Detection

Each test run begins with runner information logging:

```bash
echo "Running on:"
uname -a
if [[ "$OSTYPE" == "darwin"* ]]; then 
  sw_vers
elif [[ -f /etc/os-release ]]; then
  cat /etc/os-release
else
  echo "Windows / Other OS detected"
fi
```

This helps diagnose platform-specific issues and validates the runner environment.

**Sources:** [.github/workflows/E2A-Test.yml:54-65]()

### Error Propagation

For Unix runners, the workflow prepends `set -e` to the launcher script to ensure errors propagate correctly:

```bash
cd ~/ebook2audiobook
conda deactivate 2>/dev/null || true
sed -i.bak '1s;^;set -e\n;' ebook2audiobook.sh && rm -f ebook2audiobook.sh.bak
```

Without this, the bash script might continue executing after a Python error, causing the workflow to incorrectly report success.

**Sources:** [.github/workflows/E2A-Test.yml:194-200]()

---

## Test Data and Input Files

The test scenarios use a small collection of test files stored in `tools/workflow-testing/`:

| File | Purpose | Size |
|------|---------|------|
| `test1.txt` | Primary English test document | Small |
| `hun-test.txt` | Hungarian language test | Small |
| `odc_test_haitian.pdf` | Haitian Creole OCR test | PDF |
| `ocr_eng_script_font.jpg` | English OCR test | JPG image |
| `urd-script_davanagari-test.txt` | Urdu Devanagari script test | Small |

The voice file used across tests is:

```
voices/eng/elder/male/DavidAttenborough.wav
```

This shared voice ensures consistent results and validates voice cloning functionality.

**Sources:** [.github/workflows/E2A-Test.yml:208-310](), [tools/workflow-testing/urd-script_davanagari-test.txt:1-2]()

---

## Workflow Path Filters

Both E2A-Test and Docker-Build workflows use path filters to avoid unnecessary runs:

```yaml
paths-ignore:
  - CODE_OF_CONDUCT.md
  - LICENSE
  - README.md
  - readme/**
  - dockerfiles/**
  - Notebooks/**
  - .github/workflows/stale.yml
  - .github/workflows/custom-command.yml
```

Changes to documentation, examples, or unrelated workflows do not trigger test runs, conserving runner resources.

**Sources:** [.github/workflows/E2A-Test.yml:17-38]()

---

## Summary: CI/CD Flow

```mermaid
graph TB
    Dev["Developer<br/>Push/PR"]
    
    subgraph "Quality Gate"
        E2ATest["E2A-Test Workflow<br/>13 test scenarios"]
        TestPass{"Tests<br/>Pass?"}
        Artifacts["Upload Artifacts<br/>audiobooks-{os}"]
    end
    
    subgraph "Docker Publishing"
        DockerBuild["Docker-Build Workflow"]
        BuildCPU["CPU Image<br/>amd64 + arm64"]
        BuildCUDA["CUDA Image<br/>amd64 + latest"]
        BuildHF["HuggingFace Image<br/>amd64"]
        DockerHub["Docker Hub<br/>Published Images"]
    end
    
    subgraph "Deployment"
        HFUpdate["update-huggingface-space"]
        CheckStatus{"Space<br/>Running?"}
        UpdateSpace["Update VERSION<br/>Rebuild Space"]
        HFLive["Public Demo Live"]
    end
    
    Dev --> E2ATest
    E2ATest --> TestPass
    TestPass -->|Success| Artifacts
    TestPass -->|Failure| Artifacts
    
    TestPass -->|Success| DockerBuild
    DockerBuild --> BuildCPU
    DockerBuild --> BuildCUDA
    DockerBuild --> BuildHF
    
    BuildCPU --> DockerHub
    BuildCUDA --> DockerHub
    BuildHF --> DockerHub
    
    DockerHub --> HFUpdate
    HFUpdate --> CheckStatus
    CheckStatus -->|Not Running| UpdateSpace
    CheckStatus -->|Running| HFUpdate
    UpdateSpace --> HFLive
```

The CI/CD pipeline ensures that every code change is validated through comprehensive testing before being containerized and deployed. The three-stage approach (test → build → deploy) provides high confidence in release quality while automating the entire process from commit to production.

---

# Page: Utility Classes and Helpers

# Utility Classes and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- lib/classes/argos_translator.py
- lib/classes/background_detector.py
- lib/classes/redirect_console.py
- lib/classes/subprocess_pipe.py
- lib/classes/tts_engines/bark.py
- lib/classes/tts_engines/common/audio.py
- lib/classes/tts_engines/common/utils.py
- lib/classes/tts_engines/fairseq.py
- lib/classes/tts_engines/tacotron.py
- lib/classes/tts_engines/vits.py
- lib/classes/tts_engines/xtts.py
- lib/classes/tts_engines/yourtts.py
- lib/classes/voice_extractor.py
- lib/classes/vram_detector.py
- lib/core.py

</details>



This page documents the key utility classes and helper functions that support the core functionality of ebook2audiobook. These classes provide reusable components for TTS engine management, voice processing, hardware detection, subprocess execution, and audio manipulation. For information about the TTS engines themselves, see [Text-to-Speech Engines](#2.4). For voice cloning workflows, see [Voice Cloning and Extraction](#4.1).

---

## Overview of Utility Architecture

The utility layer provides foundational services used throughout the application. The diagram below shows the major utility classes and their relationships:

```mermaid
graph TB
    subgraph "TTS Support"
        TTSUtils[TTSUtils<br/>lib/classes/tts_engines/common/utils.py<br/>Base class for all engines]
        AudioUtils[Audio Utilities<br/>lib/classes/tts_engines/common/audio.py<br/>detect_gender, trim_audio, normalize_audio]
    end
    
    subgraph "Voice Processing"
        VoiceExtractor[VoiceExtractor<br/>lib/classes/voice_extractor.py<br/>Voice cloning pipeline]
        BackgroundDetector[BackgroundDetector<br/>lib/classes/background_detector.py<br/>VAD with pyannote]
    end
    
    subgraph "System Utilities"
        SubprocessPipe[SubprocessPipe<br/>lib/classes/subprocess_pipe.py<br/>External command execution]
        VRAMDetector[VRAMDetector<br/>lib/classes/vram_detector.py<br/>Hardware VRAM detection]
    end
    
    subgraph "TTS Engine Implementations"
        XTTSv2[XTTSv2<br/>lib/classes/tts_engines/xtts.py]
        BARK[Bark<br/>lib/classes/tts_engines/bark.py]
        VITS[Vits<br/>lib/classes/tts_engines/vits.py]
        Fairseq[Fairseq<br/>lib/classes/tts_engines/fairseq.py]
        Tacotron2[Tacotron2<br/>lib/classes/tts_engines/tacotron.py]
        YourTTS[YourTTS<br/>lib/classes/tts_engines/yourtts.py]
    end
    
    TTSUtils --> XTTSv2
    TTSUtils --> BARK
    TTSUtils --> VITS
    TTSUtils --> Fairseq
    TTSUtils --> Tacotron2
    TTSUtils --> YourTTS
    
    VoiceExtractor --> SubprocessPipe
    VoiceExtractor --> BackgroundDetector
    VoiceExtractor --> AudioUtils
    
    TTSUtils --> VRAMDetector
    TTSUtils --> AudioUtils
    
    XTTSv2 --> AudioUtils
    BARK --> AudioUtils
    VITS --> AudioUtils
    Fairseq --> AudioUtils
    Tacotron2 --> AudioUtils
    YourTTS --> AudioUtils
```

**Sources:** [lib/classes/tts_engines/common/utils.py:1-498](), [lib/classes/voice_extractor.py:1-321](), [lib/classes/subprocess_pipe.py:1-126](), [lib/classes/background_detector.py:1-66](), [lib/classes/vram_detector.py:1-206]()

---

## TTSUtils Base Class

`TTSUtils` is the abstract base class inherited by all six TTS engine implementations. It provides common functionality for GPU management, memory optimization, audio processing, and model loading.

### Core Responsibilities

| Responsibility | Methods | Purpose |
|----------------|---------|---------|
| **GPU Policy Management** | `_apply_gpu_policy()` | Configure PyTorch for optimal performance based on hardware |
| **Memory Management** | `_cleanup_memory()`, `_loaded_tts_size_gb()` | Garbage collection and VRAM tracking |
| **Model Loading** | `_load_api()`, `_load_checkpoint()`, `_load_engine_zs()` | Load TTS models from HuggingFace or local paths |
| **Audio Processing** | `_tensor_type()`, `_resample_wav()`, `_get_resampler()` | Audio format conversion and resampling |
| **Voice Management** | `_set_voice()`, `_check_xtts_builtin_speakers()` | Handle voice selection and language adaptation |
| **SML Processing** | `_convert_sml()` | Parse Speech Markup Language tags |
| **VTT Generation** | `_build_vtt_file()`, `_format_timestamp()` | Create subtitle files |

### GPU Policy and Mixed Precision

The `_apply_gpu_policy()` method at [lib/classes/tts_engines/common/utils.py:56-161]() detects hardware capabilities and configures PyTorch for optimal performance:

```mermaid
graph TB
    Start["_apply_gpu_policy(enough_vram, seed)"]
    CheckGPU{Device Type?}
    
    CUDA[CUDA/Jetson]
    ROCm[ROCm AMD]
    MPS[Apple MPS]
    XPU[Intel XPU]
    CPU[CPU Fallback]
    
    CheckJetson{Is Jetson?}
    CheckROCm{Is ROCm?}
    CheckTF32{TF32 Support?}
    
    SetJetsonFP16["amp_dtype = torch.float16<br/>Disable TF32"]
    SetROCmFP16["amp_dtype = torch.float16<br/>Disable TF32"]
    SetBF16["amp_dtype = torch.bfloat16<br/>Enable TF32"]
    SetFP16["amp_dtype = torch.float16<br/>Enable TF32"]
    SetMPSBF16["amp_dtype = torch.bfloat16"]
    SetXPUBF16["amp_dtype = torch.bfloat16"]
    SetCPUFP32["amp_dtype = torch.float32"]
    
    ConfigCuDNN["Configure cuDNN:<br/>enabled=True<br/>deterministic=True<br/>benchmark=quality_mode"]
    SetMemFraction["set_per_process_memory_fraction<br/>0.95 if quality_mode else 0.70"]
    
    Start --> CheckGPU
    CheckGPU -->|cuda/jetson| CUDA
    CheckGPU -->|rocm| ROCm
    CheckGPU -->|mps| MPS
    CheckGPU -->|xpu| XPU
    CheckGPU -->|cpu| CPU
    
    CUDA --> CheckJetson
    CheckJetson -->|Yes| SetJetsonFP16
    CheckJetson -->|No| CheckROCm
    CheckROCm -->|Yes| SetROCmFP16
    CheckROCm -->|No| CheckTF32
    CheckTF32 -->|Yes quality_mode| SetBF16
    CheckTF32 -->|No| SetFP16
    
    CUDA --> ConfigCuDNN
    CUDA --> SetMemFraction
    
    ROCm --> SetROCmFP16
    MPS --> SetMPSBF16
    XPU --> SetXPUBF16
    CPU --> SetCPUFP32
```

**Key Implementation Details:**

- **Jetson Detection**: Uses `multi_processor_count < 32` to identify Jetson devices [lib/classes/tts_engines/common/utils.py:94-96]()
- **TF32 Support**: Enabled only on CUDA compute capability >= 8.0 and quality mode [lib/classes/tts_engines/common/utils.py:99-104]()
- **Memory Fraction**: Allocates 95% VRAM in quality mode, 70% otherwise [lib/classes/tts_engines/common/utils.py:81-85]()
- **BF16 Selection**: Prefers `bfloat16` on modern GPUs, falls back to `float16` [lib/classes/tts_engines/common/utils.py:126-134]()

**Sources:** [lib/classes/tts_engines/common/utils.py:56-161]()

### Model Loading Strategy

The class provides two model loading methods:

**1. API Loading (`_load_api`)**: Used for pre-packaged models [lib/classes/tts_engines/common/utils.py:163-180]()
- Loads via `TTS.api.TTS` wrapper
- Caches loaded models in global `loaded_tts` dict
- Checks VRAM before caching: `free_vram_gb > models_loaded_size_gb`

**2. Checkpoint Loading (`_load_checkpoint`)**: Used for custom/fine-tuned models [lib/classes/tts_engines/common/utils.py:182-222]()
- Directly loads `Xtts` model from config and checkpoint files
- Requires `config.json`, `model.pth`, and `vocab.json` files
- Used by XTTSv2 engine for custom models

```mermaid
sequenceDiagram
    participant Engine as TTS Engine
    participant TTSUtils
    participant Cache as loaded_tts dict
    participant VRAMDet as VRAMDetector
    participant HF as HuggingFace Hub
    
    Engine->>TTSUtils: _load_api(key, model_path)
    TTSUtils->>Cache: Check if key exists
    alt Model not cached
        TTSUtils->>HF: Download model files
        TTSUtils->>VRAMDet: detect_vram()
        VRAMDet-->>TTSUtils: free_vram_gb
        TTSUtils->>TTSUtils: _loaded_tts_size_gb()
        alt VRAM sufficient
            TTSUtils->>Cache: Store engine in cache
        end
    end
    Cache-->>Engine: Return engine
```

**Sources:** [lib/classes/tts_engines/common/utils.py:163-222]()

### XTTS Built-in Speaker Adaptation

The `_check_xtts_builtin_speakers()` method at [lib/classes/tts_engines/common/utils.py:240-357]() performs language adaptation for built-in voices:

**Process:**
1. Detects if voice is an English built-in speaker
2. Checks if target language has a translation text file at `voices/{language}/default.txt`
3. Synthesizes the translated text using the English voice
4. Saves adapted voice as `{language}/{speaker}.wav`
5. Normalizes audio with `normalize_audio()`

This allows English voices like `Claribel Dervla` to be used for languages like Spanish or French without re-training.

**Sources:** [lib/classes/tts_engines/common/utils.py:240-357]()

### SML (Speech Markup Language) Handling

The `_convert_sml()` method at [lib/classes/tts_engines/common/utils.py:411-441]() processes markup tags:

| Tag | Syntax | Effect |
|-----|--------|--------|
| `[break]` | `[break]` | Insert 0.3-0.6s silence |
| `[pause]` | `[pause]` or `[pause=1.5]` | Insert 1.0-1.6s silence or specified duration |
| `[voice]` | `[voice=/path/to/voice.wav]` | Switch to different voice file |

**Sources:** [lib/classes/tts_engines/common/utils.py:411-441]()

### VTT Subtitle Generation

The `_build_vtt_file()` method at [lib/classes/tts_engines/common/utils.py:448-498]() creates WebVTT subtitle files:

**Algorithm:**
1. Sort audio files numerically by filename (0.wav, 1.wav, ...)
2. Calculate duration of each audio file with `get_audio_duration()`
3. Accumulate timestamps: `start_time` = previous `end_time`
4. Strip SML tags from sentence text
5. Format as VTT cue: `HH:MM:SS.mmm --> HH:MM:SS.mmm\ntext`

**Sources:** [lib/classes/tts_engines/common/utils.py:448-498]()

---

## VoiceExtractor

`VoiceExtractor` at [lib/classes/voice_extractor.py:14-321]() implements the complete voice cloning pipeline, processing uploaded audio files into clean 24kHz WAV files suitable for TTS.

### Voice Processing Pipeline

```mermaid
graph LR
    Upload["User Upload<br/>Various Formats"]
    Validate["_validate_format()<br/>Check extension"]
    Convert["_convert2wav()<br/>FFmpeg mono conversion"]
    Detect["_detect_background()<br/>BackgroundDetector VAD"]
    
    CheckBG{Background<br/>Detected?}
    
    Demucs["_demucs_voice()<br/>Vocal separation<br/>htdemucs model"]
    Trim["_trim_and_clean()<br/>Remove silence<br/>Spectral analysis"]
    Normalize["normalize_audio()<br/>FFmpeg filters<br/>Gate+Denoise+Compress"]
    
    Final["Final Voice<br/>{voice_name}.wav<br/>24kHz mono"]
    
    Upload --> Validate
    Validate --> Convert
    Convert --> Detect
    Detect --> CheckBG
    CheckBG -->|Yes| Demucs
    CheckBG -->|No| Trim
    Demucs --> Trim
    Trim --> Normalize
    Normalize --> Final
```

**Sources:** [lib/classes/voice_extractor.py:282-321]()

### Format Validation

The `_validate_format()` method at [lib/classes/voice_extractor.py:32-38]() checks if the uploaded file has a supported extension. Supported formats are defined in `lib.conf.voice_formats`:

**Supported:** `.wav`, `.mp3`, `.ogg`, `.flac`, `.m4a`, `.wma`, `.aac`

**Sources:** [lib/classes/voice_extractor.py:32-38]()

### Audio Conversion to WAV

The `_convert2wav()` method at [lib/classes/voice_extractor.py:40-68]() uses FFmpeg to convert to mono WAV:

**Command:** `ffmpeg -i {input} -ac 1 -y {output}.wav`

- `-ac 1`: Force mono channel
- Progress tracking via `SubprocessPipe`

**Sources:** [lib/classes/voice_extractor.py:40-68]()

### Background Detection with VAD

The `_detect_background()` method at [lib/classes/voice_extractor.py:70-87]() uses `BackgroundDetector` (documented below) to determine if vocal separation is needed:

**Threshold:** `vad_ratio_thresh = 0.15` (15% non-speech)

If more than 15% of the audio is non-speech (music, noise, etc.), Demucs separation is triggered.

**Sources:** [lib/classes/voice_extractor.py:70-87]()

### Demucs Vocal Separation

The `_demucs_voice()` method at [lib/classes/voice_extractor.py:89-119]() isolates vocals from background:

**Command:** `demucs --verbose --two-stems=vocals --out {output_dir} {input_wav}`

**Output:** Creates `htdemucs/{voice_name}/vocals.wav` containing isolated voice

**Sources:** [lib/classes/voice_extractor.py:89-119]()

### Silence Removal and Trimming

The `_trim_and_clean()` method at [lib/classes/voice_extractor.py:167-226]() performs intelligent audio trimming:

**Phase 1: Silence Removal**
- Split audio on silence using `pydub.silence.split_on_silence()`
- Parameters: `min_silence_len=200ms`, `silence_thresh=-60dB`, `keep_silence=300ms`

**Phase 2: Optimal Window Selection** (if audio > min_required_duration)
- Minimum duration: 20s for BARK, 12s for other engines
- Uses sliding window with 25% hop size
- Calculates spectral entropy for each window: `entropy = -Σ(p * log2(p))`
- Selects window with highest entropy (most diverse frequency content)
- Trims to non-silent boundaries within selected window

**Sources:** [lib/classes/voice_extractor.py:167-226]()

### Audio Normalization

The `normalize_audio()` method at [lib/classes/voice_extractor.py:228-280]() applies a complex FFmpeg filter chain:

**Filter Chain:**
```
agate=threshold=-25dB:ratio=1.4:attack=10:release=250,     # Noise gate
afftdn=nf=-70,                                              # FFT denoiser
acompressor=threshold=-20dB:ratio=2:attack=80:release=200:makeup=1dB,  # Compressor
loudnorm=I=-14:TP=-3:LRA=7:linear=true,                    # Loudness normalization
equalizer=f=150:t=q:w=2:g=1,                                # Low boost
equalizer=f=250:t=q:w=2:g=-3,                               # Low-mid cut
equalizer=f=3000:t=q:w=2:g=2,                               # Mid boost
equalizer=f=5500:t=q:w=2:g=-4,                              # High-mid cut
equalizer=f=9000:t=q:w=2:g=-2,                              # High cut
highpass=f=63                                                # Subsonic filter
```

**Resampling:** Final output is resampled to 24kHz (standard for voice cloning)

**Sources:** [lib/classes/voice_extractor.py:228-280]()

---

## SubprocessPipe

`SubprocessPipe` at [lib/classes/subprocess_pipe.py:5-126]() provides a wrapper for external command execution with real-time progress tracking.

### Design Philosophy

The class monitors process output streams and extracts progress information from:
- **FFmpeg**: Parses `out_time_ms` progress reports
- **Demucs/tqdm**: Parses percentage-based progress bars

### FFmpeg Progress Parsing

```mermaid
graph TB
    Start["SubprocessPipe(cmd)"]
    Launch["subprocess.Popen<br/>stderr=PIPE"]
    
    CheckType{Command Type?}
    
    FFmpegLoop["Read stderr line-by-line<br/>Search for out_time_ms"]
    TqdmLoop["Read stdout chunks<br/>Search for percentage"]
    
    ParseFFmpeg["Extract time_ms<br/>Calculate percent<br/>= current_time / total_duration * 100"]
    ParseTqdm["Extract NN%<br/>from tqdm output"]
    
    Emit["_emit_progress(percent)<br/>Update Gradio<br/>Update stdout"]
    
    Complete["_on_complete()<br/>Success"]
    Error["_on_error()<br/>Failure"]
    
    Start --> Launch
    Launch --> CheckType
    CheckType -->|ffmpeg| FFmpegLoop
    CheckType -->|other| TqdmLoop
    
    FFmpegLoop --> ParseFFmpeg
    TqdmLoop --> ParseTqdm
    
    ParseFFmpeg --> Emit
    ParseTqdm --> Emit
    
    Emit --> FFmpegLoop
    Emit --> TqdmLoop
    
    FFmpegLoop -->|progress=end| Complete
    TqdmLoop -->|EOF| Complete
    FFmpegLoop -->|returncode!=0| Error
    TqdmLoop -->|returncode!=0| Error
```

**Sources:** [lib/classes/subprocess_pipe.py:39-117]()

### FFmpeg Time Extraction

At [lib/classes/subprocess_pipe.py:66-80](), the class parses FFmpeg's `-progress pipe:` output:

**Regex:** `out_time_ms=(\d+)`

**Calculation:**
```
current_time_sec = out_time_ms / 1_000_000
percent = min((current_time_sec / total_duration) * 100, 100)
```

**Throttling:** Only emits updates when `abs(percent - last_percent) >= 0.5` to avoid UI spam

**Sources:** [lib/classes/subprocess_pipe.py:66-80]()

### Tqdm Progress Extraction

At [lib/classes/subprocess_pipe.py:82-105](), the class parses tqdm-style progress bars:

**Regex:** `(\d{1,3})%\|`

**Buffering:** Uses a sliding buffer to handle `\r` carriage returns from tqdm

**Sources:** [lib/classes/subprocess_pipe.py:82-105]()

### Usage Pattern

```python
# Example from VoiceExtractor
cmd = [
    shutil.which('ffmpeg'), '-i', input_file,
    '-ac', '1', '-y', output_file
]
proc = SubprocessPipe(
    cmd,
    is_gui_process=True,
    total_duration=self._get_audio_duration(input_file),
    msg='Converting to WAV'
)
if proc:
    # Success
else:
    # Failure
```

**Sources:** [lib/classes/voice_extractor.py:47-57]()

---

## BackgroundDetector

`BackgroundDetector` at [lib/classes/background_detector.py:11-66]() uses Voice Activity Detection (VAD) to determine if an audio file contains background noise or music.

### VAD Pipeline Architecture

```mermaid
graph TB
    Init["BackgroundDetector(wav_file)"]
    GetPipeline["_get_pipeline()<br/>Load pyannote VAD model"]
    CheckCache{Model in<br/>_PIPELINE_CACHE?}
    
    LoadModel["Model.from_pretrained<br/>pyannote/segmentation"]
    CreatePipeline["VoiceActivityDetection<br/>min_duration_on=0<br/>min_duration_off=0"]
    MoveDevice["pipeline.to(device)<br/>cuda or cpu"]
    CacheIt["Store in _PIPELINE_CACHE"]
    
    RunVAD["pipeline(wav_file)<br/>Analyze audio"]
    CalcRatio["speech_time = sum(segments)<br/>non_speech_ratio = 1 - speech_time/total"]
    
    Decision{non_speech_ratio<br/>> 0.05?}
    
    Background["background_detected = True"]
    NoBackground["background_detected = False"]
    
    Return["Return status + report"]
    
    Init --> GetPipeline
    GetPipeline --> CheckCache
    CheckCache -->|Yes| RunVAD
    CheckCache -->|No| LoadModel
    LoadModel --> CreatePipeline
    CreatePipeline --> MoveDevice
    MoveDevice --> CacheIt
    CacheIt --> RunVAD
    
    RunVAD --> CalcRatio
    CalcRatio --> Decision
    Decision -->|Yes| Background
    Decision -->|No| NoBackground
    Background --> Return
    NoBackground --> Return
```

**Sources:** [lib/classes/background_detector.py:11-66]()

### Thread-Safe Model Caching

The `_get_pipeline()` method at [lib/classes/background_detector.py:18-51]() implements double-checked locking for thread safety:

**Pattern:**
```python
# Fast path: check without lock
if key in _PIPELINE_CACHE:
    return _PIPELINE_CACHE[key]

# Slow path: acquire lock
with _PIPELINE_LOCK:
    # Check again (another thread may have initialized)
    if key in _PIPELINE_CACHE:
        return _PIPELINE_CACHE[key]
    
    # Initialize and cache
    model = Model.from_pretrained(...)
    pipeline = VoiceActivityDetection(segmentation=model)
    pipeline.instantiate({...})
    pipeline.to(device)
    _PIPELINE_CACHE[key] = pipeline
    return pipeline
```

**Cache Key:** Device type (`cuda` or `cpu`) - separate pipelines for each device

**Sources:** [lib/classes/background_detector.py:18-51]()

### VAD Model Configuration

At [lib/classes/background_detector.py:40-48](), the pipeline is configured with:

**Model:** `pyannote/segmentation` (downloaded from HuggingFace)

**Parameters:**
- `min_duration_on: 0.0` - No minimum speech segment duration
- `min_duration_off: 0.0` - No minimum silence duration

This maximizes sensitivity to detect even brief speech segments.

**Sources:** [lib/classes/background_detector.py:40-48]()

### Detection Algorithm

The `detect()` method at [lib/classes/background_detector.py:52-66]() calculates the speech ratio:

**Formula:**
```
speech_time = Σ(segment.end - segment.start) for all speech segments
non_speech_ratio = 1.0 - (speech_time / total_duration)
background_detected = non_speech_ratio > vad_ratio_thresh
```

**Default Threshold:** `vad_ratio_thresh = 0.05` (5% non-speech triggers background detection)

**Return Value:**
```python
(background_detected: bool, {
    "non_speech_ratio": float,
    "background_detected": bool
})
```

**Sources:** [lib/classes/background_detector.py:52-66]()

---

## VRAMDetector

`VRAMDetector` at [lib/classes/vram_detector.py:6-206]() provides unified VRAM detection across all supported hardware platforms.

### Supported Hardware Detection

```mermaid
graph TB
    Start["VRAMDetector.detect_vram(device, script_mode)"]
    
    ImportTorch["import torch"]
    
    CheckDevice{device type?}
    
    Jetson["Jetson Detection<br/>/etc/nv_tegra_release"]
    JetsonCmd["tegrastats --interval 1000<br/>Parse RAM usage"]
    JetsonFallback["psutil.virtual_memory()<br/>System RAM"]
    
    CUDA["CUDA Detection<br/>torch.cuda.is_available()"]
    CUDAMem["torch.cuda.mem_get_info()<br/>torch.cuda.memory_allocated()<br/>torch.cuda.memory_reserved()"]
    
    ROCm["ROCm Detection<br/>torch.hip.is_available()"]
    ROCmMem["torch.hip.mem_get_info()<br/>torch.hip.memory_allocated()<br/>torch.hip.memory_reserved()"]
    
    XPU["XPU Detection<br/>torch.xpu.is_available()"]
    XPUMem["torch.xpu.mem_get_info()<br/>torch.xpu.memory_allocated()<br/>torch.xpu.memory_reserved()"]
    
    MPS["MPS Detection<br/>torch.backends.mps.is_available()"]
    MPSMem["psutil.virtual_memory()<br/>System RAM"]
    
    CheckDocker{In Docker?}
    DockerMem["Read cgroup memory limits<br/>/sys/fs/cgroup/memory.max"]
    CPUMem["psutil.virtual_memory()<br/>System RAM"]
    
    Result["Return dict:<br/>free_vram_gb<br/>total_vram_gb<br/>device_type<br/>device_name"]
    
    Start --> ImportTorch
    ImportTorch --> CheckDevice
    
    CheckDevice -->|jetson| Jetson
    CheckDevice -->|cuda| CUDA
    CheckDevice -->|rocm| ROCm
    CheckDevice -->|xpu| XPU
    CheckDevice -->|mps| MPS
    CheckDevice -->|cpu/fallback| CheckDocker
    
    Jetson --> JetsonCmd
    JetsonCmd -->|success| Result
    JetsonCmd -->|fail| JetsonFallback
    JetsonFallback --> Result
    
    CUDA --> CUDAMem
    CUDAMem --> Result
    
    ROCm --> ROCmMem
    ROCmMem --> Result
    
    XPU --> XPUMem
    XPUMem --> Result
    
    MPS --> MPSMem
    MPSMem --> Result
    
    CheckDocker -->|Yes| DockerMem
    CheckDocker -->|No| CPUMem
    DockerMem --> Result
    CPUMem --> Result
```

**Sources:** [lib/classes/vram_detector.py:49-206]()

### Device-Specific Detection Logic

**Jetson (Unified Memory)** [lib/classes/vram_detector.py:55-89]()
- Checks `/etc/nv_tegra_release` for Jetson presence
- Executes `tegrastats --interval 1000` and parses `RAM X/YMB` output
- Falls back to `psutil.virtual_memory()` if tegrastats unavailable
- Returns system RAM as VRAM (unified memory architecture)

**CUDA (NVIDIA)** [lib/classes/vram_detector.py:92-110]()
- Uses `torch.cuda.mem_get_info()` for free/total VRAM
- Tracks allocated and reserved memory via `torch.cuda.memory_allocated()` and `torch.cuda.memory_reserved()`
- Returns `device_name` from `torch.cuda.get_device_name(0)`

**ROCm (AMD)** [lib/classes/vram_detector.py:113-130]()
- Uses `torch.hip.mem_get_info()` for free/total VRAM
- Same tracking as CUDA: allocated, reserved memory
- Returns `device_name` from `torch.hip.get_device_name(0)`

**XPU (Intel)** [lib/classes/vram_detector.py:133-150]()
- Uses `torch.xpu.mem_get_info()` for free/total VRAM
- Same tracking pattern as CUDA/ROCm
- Returns `device_name` from `torch.xpu.get_device_name(0)`

**MPS (Apple Metal)** [lib/classes/vram_detector.py:153-165]()
- PyTorch MPS does not expose memory API
- Falls back to system RAM via `psutil.virtual_memory()`
- Note: "PyTorch MPS does not expose memory info; reporting system RAM"

**Sources:** [lib/classes/vram_detector.py:49-165]()

### Docker Memory Detection

The `_docker_memory()` method at [lib/classes/vram_detector.py:19-38]() reads cgroup limits:

**Cgroups v2:** `/sys/fs/cgroup/memory.max`  
**Cgroups v1:** `/sys/fs/cgroup/memory/memory.limit_in_bytes`

**Calculation:**
```python
limit = int(file_content)
used = psutil.virtual_memory().used
free = max(limit - used, 0)
```

Falls back to system memory if cgroup files don't exist.

**Sources:** [lib/classes/vram_detector.py:19-38]()

### Memory Unit Conversion

The class provides two conversion methods:

**`_fmt(bytes)`** [lib/classes/vram_detector.py:40-43]()
- Converts bytes to GB with 2 decimal places
- Returns: `float(f"{bytes/(1024**3):.2f}")`

**`_ceil_gb(bytes)`** [lib/classes/vram_detector.py:45-47]()
- Rounds up to nearest GB
- Returns: `math.ceil(bytes / (1024**3))`
- Used for VRAM reporting to avoid fractional GB confusion

**Sources:** [lib/classes/vram_detector.py:40-47]()

### Return Format

```python
{
    "os": "linux" | "darwin" | "windows",
    "device_type": "jetson" | "cuda" | "rocm" | "xpu" | "mps" | "docker" | "cpu",
    "device_name": str,  # e.g., "NVIDIA GeForce RTX 3090"
    "free_bytes": int,
    "total_bytes": int,
    "allocated_bytes": int,  # CUDA/ROCm/XPU only
    "reserved_bytes": int,   # CUDA/ROCm/XPU only
    "free_vram_gb": int,     # Rounded up
    "total_vram_gb": int,    # Rounded up
    "note": str | None       # Additional context
}
```

**Sources:** [lib/classes/vram_detector.py:49-206]()

---

## Audio Utility Functions

The `lib/classes/tts_engines/common/audio.py` module provides standalone audio processing functions used throughout the codebase.

### Function Summary

| Function | Location | Purpose |
|----------|----------|---------|
| `detect_gender()` | [audio.py:10-34]() | Detect male/female voice from FFT analysis |
| `trim_audio()` | [audio.py:36-57]() | Remove leading/trailing silence from tensor |
| `get_audio_duration()` | [audio.py:59-80]() | Get file duration via ffprobe |
| `normalize_audio()` | [audio.py:82-108]() | Apply FFmpeg normalization filter chain |
| `is_audio_data_valid()` | [audio.py:110-122]() | Validate audio data (tensor/list/ndarray) |

**Sources:** [lib/classes/tts_engines/common/audio.py:1-122]()

### Gender Detection Algorithm

The `detect_gender()` function at [lib/classes/tts_engines/common/audio.py:10-34]() uses FFT peak detection:

**Algorithm:**
1. Load audio with `scipy.io.wavfile.read()`
2. Convert to mono if stereo: `signal.mean(axis=1)`
3. Compute FFT: `np.abs(np.fft.fft(signal))`
4. Extract positive frequencies: `freqs[:len(freqs)//2]`
5. Find peaks above 20% of max amplitude: `find_peaks(..., height=max*0.2)`
6. Search for first peak in human pitch range (75-300 Hz)
7. Classify: `female` if peak > 135 Hz, else `male`

**Use Case:** Used by Tacotron2 and Fairseq engines to adjust pitch when applying voice conversion with mismatched genders.

**Sources:** [lib/classes/tts_engines/common/audio.py:10-34]()

### Silence Trimming

The `trim_audio()` function at [lib/classes/tts_engines/common/audio.py:36-57]() removes silence from audio tensors:

**Parameters:**
- `audio_data`: 1D PyTorch tensor (mono audio)
- `samplerate`: Sample rate in Hz
- `silence_threshold`: Amplitude threshold (default: 0.003)
- `buffer_sec`: Padding to retain around non-silent regions (default: 0.005s)

**Algorithm:**
```python
# Find non-silent samples
non_silent_indices = torch.where(audio_data.abs() > silence_threshold)[0]

# Calculate trim boundaries with buffer
start_index = max(non_silent_indices[0] - buffer_sec*samplerate, 0)
end_index = min(non_silent_indices[-1] + buffer_sec*samplerate, len(audio_data))

return audio_data[start_index:end_index]
```

**Usage:** Called by all TTS engines after generating each sentence part [lib/classes/tts_engines/xtts.py:142](), [lib/classes/tts_engines/bark.py:219]()

**Sources:** [lib/classes/tts_engines/common/audio.py:36-57]()

### Audio Duration Detection

The `get_audio_duration()` function at [lib/classes/tts_engines/common/audio.py:59-80]() uses ffprobe:

**Command:**
```bash
ffprobe -v error -show_entries format=duration -of json {filepath}
```

**Output Parsing:**
```python
result = subprocess.run(ffprobe_cmd, capture_output=True, text=True)
duration = json.loads(result.stdout)['format']['duration']
return float(duration)
```

**Error Handling:** Returns `0` on any error (file not found, invalid format, etc.)

**Sources:** [lib/classes/tts_engines/common/audio.py:59-80]()

### Audio Normalization

The `normalize_audio()` function at [lib/classes/tts_engines/common/audio.py:82-108]() applies the same filter chain as `VoiceExtractor.normalize_audio()` but as a standalone function:

**Filter Chain:** (Same as documented in VoiceExtractor section above)

**Difference from VoiceExtractor version:**
- This is a standalone function (not a class method)
- Used for normalizing generated audio, not voice cloning samples
- Integrated with `SubprocessPipe` for progress tracking

**Sources:** [lib/classes/tts_engines/common/audio.py:82-108]()

### Audio Data Validation

The `is_audio_data_valid()` function at [lib/classes/tts_engines/common/audio.py:110-122]() checks if audio data is usable:

**Supported Types:**
- `torch.Tensor`: Valid if `numel() > 0`
- `list` or `tuple`: Valid if `len() > 0`
- `numpy.ndarray`: Valid if `size > 0`

**Return:** `True` if data is valid, `False` otherwise

**Usage:** All TTS engines call this before processing audio output [lib/classes/tts_engines/xtts.py:137](), [lib/classes/tts_engines/bark.py:214]()

**Sources:** [lib/classes/tts_engines/common/audio.py:110-122]()

---

## Additional Utility Classes

### ArgosTranslator

`ArgosTranslator` at [lib/classes/argos_translator.py:12-122]() provides neural machine translation capabilities (currently unused in the main pipeline):

**Features:**
- Downloads translation models from Argos Translate package repository
- Supports 1100+ language pairs
- Caches installed models in `models_dir`

**Key Methods:**
- `get_all_sources_lang()`: List available source languages
- `get_all_targets_lang(source_lang)`: List target languages for given source
- `download_and_install_argos_package(source, target)`: Download translation model
- `process(text)`: Translate text

**Note:** This class is imported in [lib/core.py:46]() but currently commented out. It was likely intended for subtitle translation but not yet integrated.

**Sources:** [lib/classes/argos_translator.py:1-122]()

### RedirectConsole

`RedirectConsole` at [lib/classes/redirect_console.py:8-46]() provides console output capturing (currently unused):

**Features:**
- Captures stdout/stderr to a Queue
- Allows polling logs from other threads
- Sets up Transformers library logger to capture warnings

**Key Methods:**
- `write(message)`: Capture console output
- `poll_logs(stop_event)`: Generator yielding accumulated logs
- `setup_transformers_logger()`: Configure Transformers logging

**Note:** Imported but not actively used in [lib/core.py:45](). Was likely intended for the Gradio UI's console tab.

**Sources:** [lib/classes/redirect_console.py:1-46]()

---

## Utility Class Interaction Example

The following diagram shows how these utilities work together during voice cloning:

```mermaid
sequenceDiagram
    participant User
    participant Gradio as Gradio UI
    participant VE as VoiceExtractor
    participant SP as SubprocessPipe
    participant BD as BackgroundDetector
    participant AU as Audio Utils
    
    User->>Gradio: Upload voice.mp3
    Gradio->>VE: VoiceExtractor(session, voice.mp3, "my_voice")
    
    VE->>VE: _validate_format()
    VE->>SP: _convert2wav() → SubprocessPipe
    SP->>SP: Run ffmpeg -ac 1
    SP-->>Gradio: Progress updates (0-100%)
    SP-->>VE: Conversion complete
    
    VE->>BD: _detect_background()
    BD->>BD: _get_pipeline() → Load VAD model
    BD->>BD: pipeline(wav_file)
    BD->>BD: Calculate non_speech_ratio
    BD-->>VE: background_detected=True, ratio=0.23
    
    VE->>SP: _demucs_voice() → SubprocessPipe
    SP->>SP: Run demucs --two-stems=vocals
    SP-->>Gradio: Progress updates
    SP-->>VE: vocals.wav created
    
    VE->>VE: _trim_and_clean()
    VE->>VE: Calculate spectral entropy
    VE->>VE: Select optimal 12s window
    
    VE->>SP: normalize_audio() → SubprocessPipe
    SP->>SP: Run ffmpeg with filter chain
    SP-->>Gradio: Progress updates
    SP-->>VE: Normalized audio
    
    VE-->>Gradio: my_voice.wav ready
    Gradio-->>User: Voice cloning complete
```

**Sources:** [lib/classes/voice_extractor.py:282-321]()

---

## Common Patterns and Best Practices

### Progress Tracking Pattern

All long-running operations use `SubprocessPipe` or manual progress tracking:

```python
if is_gui_process:
    progress_bar = gr.Progress(track_tqdm=False)
    progress_bar(0.5, desc="Processing...")
```

**Sources:** [lib/classes/voice_extractor.py:28](), [lib/classes/tts_engines/common/utils.py:472]()

### Memory Management Pattern

All TTS engines follow this cleanup pattern:

```python
def _cleanup_memory(self):
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        torch.cuda.ipc_collect()
        torch.cuda.synchronize()
```

Called after model loading and after each sentence generation.

**Sources:** [lib/classes/tts_engines/common/utils.py:20-25]()

### VRAM-Aware Caching

Models are only cached if sufficient VRAM is available:

```python
vram_dict = VRAMDetector().detect_vram(device, script_mode)
free_vram_gb = vram_dict.get('free_vram_gb', 0)
models_loaded_size_gb = self._loaded_tts_size_gb(loaded_tts)

if free_vram_gb > models_loaded_size_gb:
    loaded_tts[key] = engine  # Cache it
```

**Sources:** [lib/classes/tts_engines/common/utils.py:171-175]()

### Error Handling Pattern

All utility classes use try-except with tuple returns:

```python
def method() -> tuple[bool, str]:
    try:
        # operation
        return True, "Success message"
    except Exception as e:
        error = f"method() error: {e}"
        print(error)
        return False, error
```

**Sources:** [lib/classes/voice_extractor.py:32-38](), [lib/classes/background_detector.py:52-66]()

---

This utility layer provides the foundation for all high-level operations in ebook2audiobook, handling hardware abstraction, audio processing, and external tool integration with consistent error handling and progress reporting.

---

# Page: Uninstallation and Cleanup

# Uninstallation and Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Dockerfile
- docker-compose.yml
- ebook2audiobook.cmd
- ebook2audiobook.sh
- lib/classes/device_installer.py
- podman-compose.yml
- uninstall.cmd
- uninstall.sh

</details>



This page documents the complete removal procedures for ebook2audiobook, covering both the uninstallation scripts and the cleanup mechanisms they employ. The system provides platform-specific uninstallers (`uninstall.sh` for Unix-like systems, `uninstall.cmd` for Windows) that safely remove the application, its dependencies, and all associated configuration.

**Scope**: This page covers the uninstaller scripts, the self-relaunch mechanism for safe removal, dependency tracking via `.installed` log, and complete cleanup procedures. For initial installation procedures, see [Installation](#1.1). For deployment configuration, see [Deployment Options](#5).

---

## Overview

The ebook2audiobook uninstallers implement a sophisticated self-relaunch pattern to ensure safe removal even when executed from within the application directory. Both platform variants maintain an installation log (`.installed`) that tracks which components were installed by the setup process, enabling selective cleanup of only user-installed dependencies.

**Key Design Principles**:
- **Safe Execution**: Scripts relaunch from temporary locations to avoid self-deletion conflicts
- **Selective Cleanup**: Only dependencies installed by ebook2audiobook are removed (tracked via `.installed`)
- **User Confirmation**: Interactive prompts before destructive operations (Windows)
- **Comprehensive Removal**: Desktop shortcuts, registry entries, and optional dependency removal

**Sources**: [uninstall.sh:1-118](), [uninstall.cmd:1-157](), [ebook2audiobook.sh:56](), [ebook2audiobook.cmd:79]()

---

## Self-Relaunch Mechanism

Both uninstallers use a self-relaunch pattern to avoid file-in-use conflicts when removing the script's own parent directory. This mechanism copies the uninstaller to a temporary location and re-executes from there.

### Self-Relaunch Flow

```mermaid
sequenceDiagram
    participant User
    participant Original as "Original Script<br/>(SCRIPT_DIR/uninstall.*)"
    participant Temp as "Temp Script<br/>(/tmp/...)"
    participant System as "System Resources"

    User->>Original: Execute uninstaller
    Original->>Original: Check if running from temp
    
    alt Not running from temp
        Original->>Original: Detect script location
        Note over Original: SCRIPT_NAME != "UNINSTALLER*" (sh)<br/>SELF != TEMP_UNINSTALL (cmd)
        Original->>Temp: Copy self to temp location
        Note over Temp: /tmp/${APP_NAME}_uninstaller.sh<br/>%TEMP%\%APP_NAME%_uninstall.cmd
        Original->>Temp: chmod +x (Unix only)
        Original->>Temp: exec (Unix) / start (Windows)
        Temp->>System: Continue execution from temp
    else Already in temp
        Temp->>System: Proceed with cleanup
    end
    
    Temp->>System: Read .installed log
    Temp->>System: Remove desktop shortcuts
    Temp->>System: Remove dependencies
    Temp->>System: Remove application folder
    Temp->>Temp: Delete self
```

**Sources**: [uninstall.sh:66-71](), [uninstall.cmd:27-36]()

### Implementation Details

| Platform | Temp Location | Detection Method | Relaunch Command |
|----------|---------------|------------------|------------------|
| **Unix** | `/tmp/${APP_NAME}_uninstaller.sh` | Check if `SCRIPT_NAME` starts with "UNINSTALLER" | `exec "$TEMP_UNINSTALLER"` |
| **Windows** | `%TEMP%\%APP_NAME%_uninstall.cmd` | Compare `SELF` with `TEMP_UNINSTALL` | `start "" cmd /c "%TEMP_UNINSTALL%" "%SCRIPT_DIR%"` |

**Unix Detection Logic** [uninstall.sh:66-71]():
```bash
if [[ "$SCRIPT_NAME" == "UNINSTALLER"* ]]; then
    echo "Copying uninstaller to temp and relaunching..."
    cp "$0" "$TEMP_UNINSTALLER"
    chmod +x "$TEMP_UNINSTALLER"
    exec "$TEMP_UNINSTALLER"
fi
```

**Windows Detection Logic** [uninstall.cmd:27-36]():
```batch
if /i not "%SELF%"=="%TEMP_UNINSTALL%" (
    echo Copying uninstaller to TEMP: %TEMP_UNINSTALL%
    copy "%SELF%" "%TEMP_UNINSTALL%" >nul
    echo Relaunching uninstaller from safe location...
    start "" cmd /c "%TEMP_UNINSTALL%" "%SCRIPT_DIR%"
    exit /b
)
```

**Sources**: [uninstall.sh:16-23](), [uninstall.cmd:8-15]()

---

## Dependency Tracking (.installed Log)

The installation scripts maintain a `.installed` log file in the application root directory that records which external dependencies were installed during setup. This enables selective cleanup—only components installed by ebook2audiobook are removed, preserving user-installed tools.

### .installed File Structure

The log is a simple line-delimited text file with one dependency name per line:

```
homebrew
Miniforge3
scoop
cmake
calibre-normal
ffmpeg
nodejs
...
```

**File Location**:
- **Unix**: `$SCRIPT_DIR/.installed` [ebook2audiobook.sh:55]()
- **Windows**: `%SCRIPT_DIR%\.installed` [ebook2audiobook.cmd:78]()

### Tracked Components

| Component | Platform | Installation Trigger | Cleanup Action |
|-----------|----------|---------------------|----------------|
| **homebrew** | macOS | Homebrew not found | Complete Homebrew removal + all packages |
| **Miniforge3** | All | Conda not found | Remove `~/Miniforge3` directory |
| **scoop** | Windows | Scoop not found | Scoop self-uninstall + folder removal |
| **Individual Packages** | All | Missing from `HOST_PROGRAMS` list | Package-specific uninstall |

**Writing to Log** [ebook2audiobook.sh:400-402]():
```bash
if ! grep -iqFx "homebrew" "$INSTALLED_LOG"; then
    echo "homebrew" >> "$INSTALLED_LOG"
fi
```

**Reading from Log** [uninstall.cmd:81-104]():
```batch
if exist "%INSTALLED_LOG%" (
    for /f "usebackq delims=" %%A in ("%INSTALLED_LOG%") do (
        set "ITEM=%%A"
        if /i "!ITEM!"=="Miniforge3" (
            set "REMOVE_MINIFORGE=1"
        )
        ...
    )
)
```

**Sources**: [ebook2audiobook.sh:138-140](), [ebook2audiobook.cmd:101-103](), [uninstall.sh:94-105](), [uninstall.cmd:81-104]()

---

## Unix/Linux/macOS Uninstallation (uninstall.sh)

The Unix uninstaller handles macOS and Linux systems with platform-specific desktop integration cleanup and optional Homebrew removal.

### Unix Uninstall Execution Flow

```mermaid
graph TB
    Start["uninstall.sh<br/>executed"]
    CheckShell{"Running in<br/>zsh (macOS)?"}
    SwitchShell["Switch to zsh<br/>exec env zsh"]
    CheckRelaunch{"Script name<br/>starts with<br/>UNINSTALLER?"}
    CopyTemp["Copy to<br/>/tmp/.._uninstaller.sh"]
    Relaunch["exec from temp"]
    
    CheckPlatform{"Platform?"}
    MacCleanup["Remove APP_BUNDLE<br/>~/Applications/ebook2audiobook.app<br/>Remove DESKTOP_SHORTCUT"]
    LinuxCleanup["Remove MENU_ENTRY<br/>~/.local/share/applications/<br/>Remove DESKTOP_SHORTCUT"]
    
    CheckLog{"Read<br/>.installed"}
    CheckHomebrew{"homebrew<br/>in log?"}
    RemoveHomebrew["remove_homebrew()"]
    UninstallPackages["Uninstall all brew packages"]
    RunBrewCleanup["brew cleanup -s"]
    RunBrewUninstall["Official brew uninstall"]
    RemoveBrewDirs["rm -rf BREW_PATH"]
    
    CheckMiniforge{"Miniforge3<br/>in log?"}
    RemoveMiniforge["rm -rf ~/Miniforge3"]
    
    RemoveScriptDir["rm -rf SCRIPT_DIR"]
    RemoveTempScript["rm -f TEMP_UNINSTALLER"]
    Complete["Uninstall complete"]
    
    Start --> CheckShell
    CheckShell -->|macOS + bash| SwitchShell
    CheckShell -->|Already zsh or Linux| CheckRelaunch
    SwitchShell --> CheckRelaunch
    
    CheckRelaunch -->|No| CopyTemp
    CheckRelaunch -->|Yes| CheckPlatform
    CopyTemp --> Relaunch
    Relaunch --> CheckPlatform
    
    CheckPlatform -->|macOS| MacCleanup
    CheckPlatform -->|Linux| LinuxCleanup
    
    MacCleanup --> CheckLog
    LinuxCleanup --> CheckLog
    
    CheckLog --> CheckHomebrew
    CheckHomebrew -->|Yes| RemoveHomebrew
    CheckHomebrew -->|No| CheckMiniforge
    
    RemoveHomebrew --> UninstallPackages
    UninstallPackages --> RunBrewCleanup
    RunBrewCleanup --> RunBrewUninstall
    RunBrewUninstall --> RemoveBrewDirs
    RemoveBrewDirs --> CheckMiniforge
    
    CheckMiniforge -->|Yes| RemoveMiniforge
    CheckMiniforge -->|No| RemoveScriptDir
    RemoveMiniforge --> RemoveScriptDir
    
    RemoveScriptDir --> RemoveTempScript
    RemoveTempScript --> Complete
```

**Sources**: [uninstall.sh:1-118]()

### Desktop Integration Cleanup

**macOS** [uninstall.sh:73-81]():
- **App Bundle**: `~/Applications/ebook2audiobook.app` (created by `mac_app()` in [ebook2audiobook.sh:219-291]())
- **Desktop Shortcut**: Symlink to app bundle on desktop
- **Detection**: Uses AppleScript to determine desktop path

**Linux** [uninstall.sh:82-92]():
- **Menu Entry**: `~/.local/share/applications/ebook2audiobook.desktop` (created by `linux_app()` in [ebook2audiobook.sh:293-321]())
- **Desktop Shortcut**: Copy of `.desktop` file on desktop
- **Database Update**: Runs `update-desktop-database` to refresh menu cache

**Sources**: [uninstall.sh:73-92](), [ebook2audiobook.sh:219-333]()

### Homebrew Removal (macOS)

The `remove_homebrew()` function [uninstall.sh:25-58]() performs comprehensive Homebrew cleanup:

1. **Detect Homebrew Location**:
   - `/opt/homebrew` (Apple Silicon)
   - `/usr/local/Homebrew` (Intel Mac)

2. **Uninstall All Packages**:
   ```bash
   "$BREW_BIN" list -1 | while read -r pkg; do
       "$BREW_BIN" uninstall --force --ignore-dependencies "$pkg"
   done
   ```

3. **Run Homebrew Cleanup**:
   ```bash
   "$BREW_BIN" cleanup -s
   ```

4. **Execute Official Uninstaller**:
   ```bash
   zsh -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/uninstall.sh)"
   ```

5. **Remove Residual Directories**:
   - `$BREW_PATH`
   - `~/Library/Caches/Homebrew`
   - `~/Library/Logs/Homebrew`
   - `~/Library/Preferences/com.apple.Homebrew.plist`

**Sources**: [uninstall.sh:25-58]()

### Miniforge3 Removal

When Miniforge3 is detected in `.installed` [uninstall.sh:98-105]():

```bash
if [[ -f "$INSTALLED_LOG" ]] && grep -iqFx "Miniforge3" "$INSTALLED_LOG"; then
    if [[ -d "$MINIFORGE_PATH" ]]; then
        echo "Removing Miniforge3 installation at: $MINIFORGE_PATH"
        rm -rf "$MINIFORGE_PATH"
    fi
fi
```

**Path**: `~/Miniforge3` (defined in [ebook2audiobook.sh:29]() as `CONDA_HOME`)

**Sources**: [uninstall.sh:98-105](), [ebook2audiobook.sh:29]()

---

## Windows Uninstallation (uninstall.cmd)

The Windows uninstaller uses batch scripting with PowerShell helpers for process management and provides interactive confirmation dialogs.

### Windows Uninstall Execution Flow

```mermaid
graph TB
    Start["uninstall.cmd<br/>executed"]
    CheckLocation{"Running from<br/>TEMP?"}
    CopyToTemp["Copy to<br/>%TEMP%\..._uninstall.cmd"]
    RelaunchFromTemp["start cmd /c from temp<br/>Pass SCRIPT_DIR as arg"]
    
    ConfirmPrompt["choice /M<br/>Proceed with uninstall?"]
    UserChoice{User<br/>confirms?}
    
    KillProcesses["Check tasklist<br/>for app processes"]
    KillAppExe["taskkill /IM app.exe /F"]
    KillPython["taskkill /IM python.exe /F"]
    
    ReadLog["Read .installed file"]
    ParseLog["Parse each line"]
    CheckItem{"Item type?"}
    
    MarkMiniforge["Set REMOVE_MINIFORGE=1"]
    MarkScoop["Set SCOOP_PRESENT=1"]
    UninstallPackage["scoop uninstall ITEM"]
    
    RemoveMiniforgePath["rd /s /q<br/>%USERPROFILE%\Miniforge3"]
    
    DeferredScoop["start cmd /c<br/>ping + scoop uninstall scoop<br/>+ rd /s /q scoop folder"]
    
    RemoveShortcuts["Delete STARTMENU_DIR<br/>Delete DESKTOP_LNK"]
    RemoveRegistry["reg delete<br/>Uninstall registry key"]
    
    RemoveAppDir["rd /s /q<br/>REAL_INSTALL_DIR"]
    DeleteSelf["del TEMP_UNINSTALL"]
    Complete["Uninstallation complete"]
    Exit["exit /b"]
    
    Start --> CheckLocation
    CheckLocation -->|Not in temp| CopyToTemp
    CheckLocation -->|In temp| ConfirmPrompt
    CopyToTemp --> RelaunchFromTemp
    RelaunchFromTemp --> Complete
    
    ConfirmPrompt --> UserChoice
    UserChoice -->|No| Exit
    UserChoice -->|Yes| KillProcesses
    
    KillProcesses --> KillAppExe
    KillAppExe --> KillPython
    KillPython --> ReadLog
    
    ReadLog --> ParseLog
    ParseLog --> CheckItem
    CheckItem -->|Miniforge3| MarkMiniforge
    CheckItem -->|scoop| MarkScoop
    CheckItem -->|Package| UninstallPackage
    
    MarkMiniforge --> CheckItem
    MarkScoop --> CheckItem
    UninstallPackage --> CheckItem
    CheckItem -->|Done| RemoveMiniforgePath
    
    RemoveMiniforgePath --> DeferredScoop
    DeferredScoop --> RemoveShortcuts
    RemoveShortcuts --> RemoveRegistry
    RemoveRegistry --> RemoveAppDir
    RemoveAppDir --> DeleteSelf
    DeleteSelf --> Complete
    Complete --> Exit
```

**Sources**: [uninstall.cmd:1-157]()

### Process Termination

Before removal, the uninstaller checks for running instances and offers to terminate them [uninstall.cmd:58-73]():

**Process Detection**:
```batch
tasklist | find /i "%APP_NAME%.exe" >nul && (
    choice /M "Terminate it to continue?" /C YN
    if errorlevel 1 taskkill /IM "%APP_NAME%.exe" /F
)

tasklist | find /i "python.exe" >nul && (
    choice /M "Close python.exe automatically?" /C YN
    if errorlevel 1 taskkill /IM "python.exe" /F
)
```

**Sources**: [uninstall.cmd:58-73]()

### Scoop Removal (Windows)

Scoop removal uses a deferred execution pattern to avoid self-deletion conflicts [uninstall.cmd:119-124]():

```batch
if defined SCOOP_PRESENT (
    start "" cmd /c "ping 127.0.0.1 -n 3 >nul & scoop uninstall scoop >nul 2>&1 & rd /s /q "%USERPROFILE%\scoop" >nul 2>&1"
)
```

**Deferred Execution**:
1. Launch new `cmd.exe` instance in background
2. Wait 3 seconds (`ping 127.0.0.1 -n 3`)
3. Run `scoop uninstall scoop`
4. Force-delete `%USERPROFILE%\scoop` directory

This allows the main uninstaller to exit before Scoop removal completes, avoiding conflicts with Scoop's own scripts.

**Sources**: [uninstall.cmd:119-124]()

### Registry Cleanup

Windows registry entries are removed to unregister the application from Add/Remove Programs [uninstall.cmd:135]():

**Registry Key**: `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\ebook2audiobook`

**Entries Created During Installation** (see [ebook2audiobook.cmd:196-203]()):
- `DisplayName`
- `DisplayVersion`
- `Publisher`
- `InstallLocation`
- `UninstallString`
- `DisplayIcon`
- `NoModify`
- `NoRepair`

**Removal Command**:
```batch
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\ebook2audiobook" /f
```

**Sources**: [uninstall.cmd:135](), [ebook2audiobook.cmd:196-203]()

### Desktop Integration Cleanup

**Start Menu** [uninstall.cmd:9-10]():
- **Directory**: `%APPDATA%\Microsoft\Windows\Start Menu\Programs\ebook2audiobook`
- **Content**: `ebook2audiobook.lnk` shortcut

**Desktop** [uninstall.cmd:10]():
- **File**: `%USERPROFILE%\Desktop\ebook2audiobook.lnk`

**Removal** [uninstall.cmd:132-133]():
```batch
if exist "%STARTMENU_DIR%" rd /s /q "%STARTMENU_DIR%"
if exist "%DESKTOP_LNK%" del /q "%DESKTOP_LNK%"
```

**Sources**: [uninstall.cmd:9-10,132-133](), [ebook2audiobook.cmd:49-51]()

---

## Cleanup Operations Summary

### Files and Directories Removed

| Component | Path (Unix) | Path (Windows) | Condition |
|-----------|-------------|----------------|-----------|
| **Application Root** | `$SCRIPT_DIR` | `%REAL_INSTALL_DIR%` | Always |
| **Python Environment** | `$SCRIPT_DIR/python_env` | `%SCRIPT_DIR%\python_env` | Always (within app root) |
| **Models Cache** | `$SCRIPT_DIR/models` | `%SCRIPT_DIR%\models` | Always (within app root) |
| **Temp Directory** | `$SCRIPT_DIR/tmp` | `%SCRIPT_DIR%\tmp` | Always (within app root) |
| **Miniforge3** | `~/Miniforge3` | `%USERPROFILE%\Miniforge3` | If in `.installed` |
| **Homebrew** | `/opt/homebrew` or `/usr/local/Homebrew` | N/A | If in `.installed` (macOS) |
| **Scoop** | N/A | `%USERPROFILE%\scoop` | If in `.installed` |
| **Desktop Shortcut** | Platform-dependent | `%USERPROFILE%\Desktop\ebook2audiobook.lnk` | Always |
| **Menu Entry** | `~/.local/share/applications/ebook2audiobook.desktop` | `%APPDATA%\...\Start Menu\Programs\ebook2audiobook` | Always |
| **Temp Uninstaller** | `/tmp/ebook2audiobook_uninstaller.sh` | `%TEMP%\ebook2audiobook_uninstall.cmd` | Self-cleanup |

**Sources**: [uninstall.sh:16-23,73-110](), [uninstall.cmd:8-14,132-143]()

### Preserved Items

The following are **not** removed by the uninstaller:

| Item | Reason |
|------|--------|
| **User-installed dependencies** | Not tracked in `.installed` log |
| **Audiobooks output** | `$SCRIPT_DIR/audiobooks` contains user data |
| **Custom voices** | `$SCRIPT_DIR/voices` contains user uploads |
| **Custom models** | User-provided model files |
| **Configuration** | Shell RC files (`.bashrc`, `.zshrc`) may retain PATH modifications |

**Note**: The `audiobooks` and `voices` directories are removed as part of the parent `SCRIPT_DIR` deletion, but users should back up these directories before uninstalling if they want to preserve their content.

**Sources**: [uninstall.sh:107-109](), [uninstall.cmd:140-143]()

---

## Manual Cleanup (Advanced)

If the uninstaller fails or is unavailable, perform manual cleanup:

### Unix/Linux/macOS

```bash
# Remove application directory
rm -rf /path/to/ebook2audiobook

# Remove Miniforge3 (if installed by app)
rm -rf ~/Miniforge3

# Remove Homebrew (macOS only, if installed by app)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/uninstall.sh)"

# Remove desktop shortcuts
rm -f ~/Desktop/ebook2audiobook                                    # macOS
rm -f ~/Desktop/ebook2audiobook.desktop                            # Linux
rm -f ~/.local/share/applications/ebook2audiobook.desktop          # Linux
rm -rf ~/Applications/ebook2audiobook.app                          # macOS

# Update desktop database (Linux)
update-desktop-database ~/.local/share/applications
```

### Windows

```batch
REM Remove application directory
rd /s /q "C:\path\to\ebook2audiobook"

REM Remove Miniforge3 (if installed by app)
rd /s /q "%USERPROFILE%\Miniforge3"

REM Remove Scoop (if installed by app)
scoop uninstall scoop
rd /s /q "%USERPROFILE%\scoop"

REM Remove shortcuts
rd /s /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\ebook2audiobook"
del "%USERPROFILE%\Desktop\ebook2audiobook.lnk"

REM Remove registry entry
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\ebook2audiobook" /f
```

**Sources**: [uninstall.sh:73-110](), [uninstall.cmd:109-143]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **"Access Denied" on folder deletion** | Application or Python still running | Terminate processes via Task Manager / `ps aux` + `kill` |
| **Homebrew removal fails** | Homebrew installed independently | Skip Homebrew removal or manually uninstall |
| **`.installed` log missing** | Interrupted installation | Manually identify and remove installed components |
| **Scoop removal hangs (Windows)** | Scoop trying to update during removal | Kill Scoop processes, manually delete `%USERPROFILE%\scoop` |
| **"Directory not empty" error** | Open file handles in directory | Close all shells/terminals from app directory, rerun |

### Verification

**Unix/Linux/macOS**:
```bash
# Verify application directory removed
[ ! -d "/path/to/ebook2audiobook" ] && echo "✓ App removed"

# Verify Miniforge3 removed (if applicable)
[ ! -d "$HOME/Miniforge3" ] && echo "✓ Miniforge3 removed"

# Verify desktop shortcuts removed
[ ! -L "$HOME/Desktop/ebook2audiobook" ] && echo "✓ Desktop shortcut removed (macOS)"
[ ! -f "$HOME/Desktop/ebook2audiobook.desktop" ] && echo "✓ Desktop shortcut removed (Linux)"
```

**Windows**:
```batch
REM Verify application directory removed
if not exist "C:\path\to\ebook2audiobook" echo ✓ App removed

REM Verify Miniforge3 removed
if not exist "%USERPROFILE%\Miniforge3" echo ✓ Miniforge3 removed

REM Verify registry key removed
reg query "HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\ebook2audiobook" 2>nul || echo ✓ Registry cleaned
```

**Sources**: [uninstall.sh:73-110](), [uninstall.cmd:109-143]()