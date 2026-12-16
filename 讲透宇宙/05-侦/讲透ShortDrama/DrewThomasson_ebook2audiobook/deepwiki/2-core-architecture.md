<!-- source: DeepWiki mcp.deepwiki.com · repo DrewThomasson/ebook2audiobook · page 2 Core Architecture · fetched 2026-11-12 -->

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

