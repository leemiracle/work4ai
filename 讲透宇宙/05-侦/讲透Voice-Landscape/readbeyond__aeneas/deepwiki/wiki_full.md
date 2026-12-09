# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



Aeneas is a Python/C library and a set of tools for automatic audio and text synchronization (forced alignment). The system takes an audio file and a corresponding text file as input, and generates a synchronization map indicating when each text fragment is spoken in the audio.

This document provides a comprehensive overview of the aeneas system architecture, key components, and workflows. For information about installation and setup, see [Installation and Setup](#7), and for command-line usage, see [Command Line Interface](#6).

Sources: [README.md:3-21](), [aeneas/diagnostics.py:24-35]()

## System Architecture Overview

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Tools"]
        PythonAPI["Python API"]
    end
    
    subgraph "Core Components"
        Task["Task"]
        ExecuteTask["ExecuteTask"]
        Config["Configuration"]
        RuntimeConf["RuntimeConfiguration"]
    end
    
    subgraph "Processing Modules"
        AudioProc["Audio Processing"]
        TextProc["Text Processing"]
        Alignment["Alignment Engine"]
        SyncMapGen["SyncMap Generation"]
    end
    
    subgraph "External Dependencies"
        FFmpeg["FFmpeg/FFprobe"]
        TTS["TTS Engines"]
    end
    
    CLI --> Task
    PythonAPI --> Task
    
    Task --> AudioProc
    Task --> TextProc
    Task --> Config
    
    ExecuteTask --> Task
    ExecuteTask --> RuntimeConf
    ExecuteTask --> Alignment
    
    AudioProc --> FFmpeg
    TextProc --> TTS
    
    AudioProc --> Alignment
    TextProc --> Alignment
    Alignment --> SyncMapGen
    
    SyncMapGen --> OutputFormats["Multiple Output Formats"]
```

Sources: [README.md:15-21](), [aeneas/tools/execute_task.py:24-28](), [setupmeta.py:196-245]()

## Key Features

Aeneas provides a robust solution for audio-text synchronization with these key capabilities:

| Feature | Description |
|---------|-------------|
| Multiple Input Formats | Support for plain text, subtitles, parsed XML, multilevel texts |
| Multiple Output Formats | Over 15 formats including JSON, SMIL, SRT, VTT, TTML, TextGrid |
| Language Support | 38+ confirmed languages including English, Spanish, French, German, etc. |
| Performance Optimizations | C extensions for critical algorithms (DTW, MFCC) |
| TTS Integrations | Multiple TTS engines (eSpeak, Festival, AWS, Nuance, etc.) |
| Batch Processing | Process multiple audio/text pairs |
| Multilevel Alignment | Recursive alignment from paragraph to sentence to word level |
| Boundary Adjustment | Algorithms to refine timing boundaries |

Sources: [README.md:229-252](), [setupmeta.py:196-245]()

## Core Data Flow

The basic workflow of the aeneas system follows this pattern:

```mermaid
flowchart LR
    subgraph "Input"
        Audio["Audio File"]
        Text["Text File"]
        Config["Configuration"]
    end

    subgraph "Processing Pipeline"
        Task["Task"]
        ExecuteTask["ExecuteTask"]
        AudioProcessing["Audio Processing\n(MFCC Extraction)"]
        TextProcessing["Text Processing\n(TTS Synthesis)"]
        DTW["DTW Alignment"]
        ABA["Boundary Adjustment"]
    end

    subgraph "Output"
        SyncMap["Synchronization Map"]
        OutputFile["Output File\n(Various Formats)"]
    end

    Audio --> Task
    Text --> Task
    Config --> Task
    
    Task --> ExecuteTask
    ExecuteTask --> AudioProcessing
    ExecuteTask --> TextProcessing
    
    AudioProcessing --> DTW
    TextProcessing --> DTW
    
    DTW --> ABA
    ABA --> SyncMap
    SyncMap --> OutputFile
```

Sources: [README.md:16-21](), [aeneas/tools/execute_task.py:606-635]()

# Key Components

## Task and Configuration

The `Task` class is the central component that holds all information for a synchronization job:

```mermaid
classDiagram
    class Task {
        +audio_file_path: str
        +text_file_path: str
        +sync_map_file_path: str
        +configuration: TaskConfiguration
        +audio_file: AudioFile
        +text_file: TextFile
        +sync_map: SyncMap
        +output_sync_map_file()
    }
    
    class TaskConfiguration {
        +config_string: str
        +task_language: str
        +is_text_type: TextFileFormat
        +os_task_file_format: SyncMapFormat
        +task_adjust_boundary_algorithm: str
    }
    
    class RuntimeConfiguration {
        +MFCC_WINDOW_LENGTH: TimeValue
        +MFCC_WINDOW_SHIFT: TimeValue
        +TTS: str
        +C_EXTENSIONS: bool
        +DTW_ALGORITHM: str
    }
    
    Task --> TaskConfiguration: has
    Task ..> RuntimeConfiguration: uses
```

The `Task` class encapsulates all the data and parameters needed for alignment. The `TaskConfiguration` holds task-specific settings, while `RuntimeConfiguration` controls runtime behavior across multiple tasks.

Sources: [aeneas/tools/execute_task.py:605-611](), [docs/source/libtutorial.rst:92-122]()

## Audio Processing

Audio processing involves extracting features from the audio file for alignment:

```mermaid
flowchart TD
    AudioFile["AudioFile"]
    AudioFileMFCC["AudioFileMFCC"]
    FFmpeg["FFMPEGWrapper"]
    FFprobe["FFPROBEWrapper"]
    MFCC["MFCC Extraction"]
    VAD["Voice Activity Detection"]
    
    AudioFile --> FFprobe
    AudioFile --> FFmpeg
    AudioFileMFCC --> AudioFile
    AudioFileMFCC --> MFCC
    AudioFileMFCC --> VAD
    
    subgraph "C Extension"
        CMFCC["CMFCC"]
    end
    
    MFCC --> CMFCC
```

The system uses FFmpeg for audio conversion and extraction. It computes Mel-frequency cepstral coefficients (MFCCs) from the audio, which are used in the alignment process. The Python implementation falls back to a faster C extension when available.

Sources: [docs/source/libtutorial.rst:185-200](), [aeneas/diagnostics.py:229-243]()

## Text Processing

Text processing includes parsing text files and synthesizing audio from the text:

```mermaid
flowchart TD
    TextFile["TextFile"]
    TextFileParser["Text File Parsing"]
    TTS["Text-to-Speech"]
    
    TextFile --> TextFileParser
    TextFile --> TTS
    
    subgraph "TTS Wrappers"
        BaseTTSWrapper["BaseTTSWrapper"]
        ESpeakTTS["ESpeakTTSWrapper"]
        FestivalTTS["FestivalTTSWrapper"]
        AWSTTS["AWSTTSWrapper"]
        NuanceTTS["NuanceTTSWrapper"]
        MacOSTTS["MacOSTTSWrapper"]
    end
    
    TTS --> BaseTTSWrapper
    BaseTTSWrapper --> ESpeakTTS
    BaseTTSWrapper --> FestivalTTS
    BaseTTSWrapper --> AWSTTS
    BaseTTSWrapper --> NuanceTTS
    BaseTTSWrapper --> MacOSTTS
    
    subgraph "C Extensions"
        CEW["CEW (eSpeak)"]
        CFW["CFW (Festival)"]
    end
    
    ESpeakTTS --> CEW
    FestivalTTS --> CFW
```

Text files are parsed according to their format, and then a Text-to-Speech (TTS) engine synthesizes audio for each text fragment. This synthesized audio is compared with the real audio during alignment.

Sources: [setupmeta.py:196-245](), [aeneas/tools/execute_task.py:48-54](), [docs/source/libtutorial.rst:197-228]()

## Alignment Algorithm

The core alignment algorithm is based on Dynamic Time Warping (DTW):

```mermaid
flowchart TD
    AudioMFCC["Audio MFCC Features"]
    SynthMFCC["Synthesized Text MFCC Features"]
    
    AudioMFCC --> DTWAligner
    SynthMFCC --> DTWAligner
    
    subgraph "Alignment"
        DTWAligner["DTWAligner"]
        ABA["AdjustBoundaryAlgorithm"]
    end
    
    subgraph "C Extension"
        CDTW["CDTW"]
    end
    
    DTWAligner --> CDTW
    DTWAligner --> RawAlignment["Raw Alignment"]
    RawAlignment --> ABA
    ABA --> SyncMap["SyncMap"]
```

DTW aligns the MFCC features from the original audio and the synthesized audio, creating a raw alignment. The boundary adjustment algorithm then refines these boundaries based on various strategies (rate, offset, percent, etc.).

Sources: [aeneas/tools/execute_task.py:33-46](), [docs/source/libtutorial.rst:185-196]()

## SyncMap Generation

The final output is generated as a synchronization map in one of many supported formats:

```mermaid
flowchart TD
    SyncMap["SyncMap"]
    
    subgraph "Output Formats"
        JSON["JSON"]
        SMIL["SMIL"]
        SRT["SRT/VTT/SUB"]
        TTML["TTML/DFXP"]
        TextGrid["TextGrid"]
        EAF["EAF (ELAN)"]
        AUD["AUD (Audacity)"]
        CSV["CSV/TSV/SSV/TXT"]
        XML["XML"]
    end
    
    SyncMap --> JSON
    SyncMap --> SMIL
    SyncMap --> SRT
    SyncMap --> TTML
    SyncMap --> TextGrid
    SyncMap --> EAF
    SyncMap --> AUD
    SyncMap --> CSV
    SyncMap --> XML
```

The system can output to multiple formats suited for various applications, including e-book synchronization, subtitle creation, and research tools.

Sources: [README.md:48-56](), [setupmeta.py:196-245]()

# Performance Optimizations

## C Extensions

Aeneas uses Python C extensions to accelerate computationally intensive operations:

| Extension | Purpose | Performance Impact |
|-----------|---------|-------------------|
| CDTW | Dynamic Time Warping algorithm | Significantly faster alignment |
| CMFCC | MFCC feature extraction | Significantly faster audio processing |
| CEW | eSpeak TTS integration | Faster text synthesis |
| CFW | Festival TTS integration | Faster text synthesis (experimental) |

These extensions provide a substantial speed improvement, reducing processing time from hours to seconds or minutes.

Sources: [docs/source/libtutorial.rst:154-166](), [aeneas/diagnostics.py:195-243]()

## Caching and Memory Management

The system employs several optimization strategies:

- TTS caching to reduce duplicate synthesis calls
- Memory-efficient processing to handle large audio files
- NumPy array views to avoid data copying
- Dynamic configuration of processing parameters (window size, resolution)

Sources: [docs/source/libtutorial.rst:326-343]()

# Command Line and Python API Usage

The system can be used via command line tools or as a Python library:

Command line example:
```
python -m aeneas.tools.execute_task \
    audio.mp3 \
    text.txt \
    "task_language=eng|is_text_type=plain|os_task_file_format=json" \
    map.json
```

Python API example:
```python
from aeneas.executetask import ExecuteTask
from aeneas.task import Task

# create Task object
config_string = u"task_language=eng|is_text_type=plain|os_task_file_format=json"
task = Task(config_string=config_string)
task.audio_file_path_absolute = u"/path/to/input/audio.mp3"
task.text_file_path_absolute = u"/path/to/input/plain.txt"
task.sync_map_file_path_absolute = u"/path/to/output/syncmap.json"

# process Task
ExecuteTask(task).execute()

# output sync map to file
task.output_sync_map_file()
```

Sources: [README.md:126-177](), [docs/source/libtutorial.rst:14-38]()

The aeneas system combines high performance with flexibility, making it suitable for a wide range of applications from e-book production to subtitle generation and speech research.

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)

</details>



This page provides an overview of the core features and capabilities of aeneas, a Python/C library designed for automatic audio and text synchronization (also known as forced alignment). For information about the overall system architecture, see [System Architecture](#1.2).

## Core Functionality

Aeneas is designed to automatically generate a **synchronization map** between a list of text fragments and an audio file containing the narration of that text. Given an audio file and corresponding text, aeneas identifies the time intervals in the audio that correspond to each text fragment.

```mermaid
flowchart LR
    subgraph "Input"
        Audio["Audio File"]
        Text["Text File"]
        Config["Configuration"]
    end
    
    Process["aeneas Processing"]
    
    subgraph "Output"
        SyncMap["Synchronization Map"]
    end
    
    Audio --> Process
    Text --> Process
    Config --> Process
    Process --> SyncMap
```

Sources: [README.md:1-56]()

## Supported Input Formats

### Text Input Formats

Aeneas supports multiple text input formats to accommodate various content structures:

| Format | Description | Code Reference |
|--------|-------------|----------------|
| `plain` | Plain text with one fragment per line | `TextFileFormat.PLAIN` |
| `parsed` | Pre-parsed text with fragment IDs | `TextFileFormat.PARSED` |
| `subtitles` | Text in subtitle format with multiline fragments | `TextFileFormat.SUBTITLES` |
| `unparsed` | XML/HTML files with text fragments identified by ID attributes | `TextFileFormat.UNPARSED` |
| `mplain` | Multilevel plain text for hierarchical alignment | `TextFileFormat.MPLAIN` |
| `munparsed` | Multilevel unparsed XML for hierarchical alignment | `TextFileFormat.MUNPARSED` |

### Audio Input Formats

Aeneas leverages FFmpeg to support a wide range of audio input formats:
- MP3, WAV, OGG, FLAC, and any other format supported by FFmpeg
- Audio can be extracted directly from YouTube videos

```mermaid
flowchart TD
    subgraph "Audio Sources"
        AudioFile["Local Audio File"]
        YouTube["YouTube URL"]
    end
    
    subgraph "Processing"
        FFmpeg["FFmpeg"]
        Downloader["Downloader"]
    end
    
    subgraph "Internal Processing"
        AudioFileMFCC["AudioFileMFCC"]
    end
    
    AudioFile --> FFmpeg
    YouTube --> Downloader
    Downloader --> FFmpeg
    FFmpeg --> AudioFileMFCC
```

Sources: [README.md:229-240](), [aeneas/tools/execute_task.py:579-596]()

## Output Synchronization Map Formats

Aeneas supports an extensive list of output formats for different applications:

| Category | Formats | Application |
|----------|---------|-------------|
| Research | Audacity (AUD), ELAN (EAF), TextGrid | Audio analysis tools |
| Digital Publishing | SMIL | EPUB 3 media overlays |
| Closed Captioning | SubRip (SRT), SubViewer (SBV/SUB), TTML/DFXP, WebVTT (VTT) | Video subtitles |
| Web | JSON | Web applications |
| Processing | CSV, SSV, TSV, TXT, XML | Further data processing |

Each format can be specified using the `os_task_file_format` configuration parameter.

Sources: [README.md:48-55](), [README.md:235-247]()

## Language Support

Aeneas has been tested and confirmed working with 38 languages:

```mermaid
graph TD
    subgraph "Confirmed Languages"
        direction LR
        EuropeanLangs["European Languages: 
        AFR, BUL, CAT, CYM, CES, DAN, 
        DEU, ELL, ENG, EPO, EST, FIN, 
        FRA, GLE, GRC, HRV, HUN, ISL, 
        ITA, LAT, LAV, LIT, NLD, NOR, 
        RON, RUS, POL, POR, SLK, SPA, 
        SRP, SWE, UKR"]
        
        OtherLangs["Other Languages: 
        ARA, FAS, JPN, SWA, TUR"]
    end
    
    TTS["Text-to-Speech Engine"] --> EuropeanLangs
    TTS --> OtherLangs
```

Sources: [README.md:248-251]()

## Text-to-Speech Integration

Aeneas supports multiple TTS engines for synthesizing audio from text fragments:

```mermaid
classDiagram
    class BaseTTSWrapper {
        +synthesize_multiple()
        +clear_cache()
    }
    
    BaseTTSWrapper <|-- ESPEAKTTSWrapper
    BaseTTSWrapper <|-- ESPEAKNGTTSWrapper
    BaseTTSWrapper <|-- FESTIVALTTSWrapper
    BaseTTSWrapper <|-- MacOSTTSWrapper
    BaseTTSWrapper <|-- AWSTTSWrapper
    BaseTTSWrapper <|-- NuanceTTSWrapper
    BaseTTSWrapper <|-- CustomTTSWrapper
    
    class ESPEAKTTSWrapper {
        +DEFAULT_TTS_PATH
        +synthesize_multiple()
    }
    
    class FESTIVALTTSWrapper {
        +DEFAULT_TTS_PATH
        +synthesize_multiple()
    }
```

| TTS Engine | Type | Configuration Parameter |
|------------|------|-------------------------|
| eSpeak | Local (Default) | `tts=espeak` |
| eSpeak-ng | Local | `tts=espeak-ng` |
| Festival | Local | `tts=festival` |
| MacOS | Local (MacOS only) | `tts=macos` |
| AWS Polly | Cloud | `tts=aws` |
| Nuance | Cloud | `tts=nuance` |
| Custom | User-defined | `tts=custom` |

The TTS engine is used to create synthesized audio from the text, which is then aligned with the actual audio using DTW algorithm.

Sources: [README.md:254-257](), [aeneas/tools/execute_task.py:398-404]()

## Performance Optimization

Aeneas includes several performance optimizations to enable faster processing:

### C Extensions

Critical algorithms are implemented as C extensions with Python fallbacks:

```mermaid
flowchart LR
    subgraph "Python Implementation"
        PyDTW["Python DTW Algorithm"]
        PyMFCC["Python MFCC Extraction"]
        PyTTS["Python TTS Interface"]
    end
    
    subgraph "C/C++ Extensions"
        CDTW["cdtw Extension"]
        CMFCC["cmfcc Extension"]
        CEW["cew Extension"]
        CFW["cfw Extension"]
    end
    
    PyDTW --> CDTW
    PyMFCC --> CMFCC
    PyTTS --> CEW
    PyTTS --> CFW
    
    CDTW --> Performance["10-100x Speed Improvement"]
    CMFCC --> Performance
    CEW --> Performance
    CFW --> Performance
```

### TTS Caching

Aeneas includes a TTS caching mechanism to reduce repetitive TTS calls for the same text fragments:

```mermaid
sequenceDiagram
    participant Task
    participant TTS as TTSWrapper
    participant Cache as TTSCache
    
    Task->>TTS: synthesize_multiple()
    TTS->>Cache: check_cache(text)
    
    alt Text in cache
        Cache-->>TTS: cached_audio
    else Text not in cache
        TTS->>TTS: generate_audio()
        TTS->>Cache: store_in_cache(text, audio)
        Cache-->>TTS: audio
    end
    
    TTS-->>Task: audio
```

The TTS caching can be enabled with the `tts_cache=True` runtime configuration parameter.

Sources: [README.md:252-253](), [README.md:303-305]()

## Advanced Alignment Features

### Multilevel Alignment

Aeneas supports hierarchical text alignment from paragraph to sentence to word level:

```mermaid
flowchart TD
    Audio["Audio File"] --> Task
    Text["Multilevel Text File"] --> Task
    
    Task --> ExecuteTask
    
    ExecuteTask --> L1["Level 1 (Paragraphs)"]
    L1 --> L2["Level 2 (Sentences)"]
    L2 --> L3["Level 3 (Words)"]
    
    L1 --> SyncMap1["Level 1 Sync Map"]
    L2 --> SyncMap2["Level 2 Sync Map"]
    L3 --> SyncMap3["Level 3 Sync Map"]
    
    SyncMap1 --> FinalSyncMap["Multilevel Sync Map"]
    SyncMap2 --> FinalSyncMap
    SyncMap3 --> FinalSyncMap
```

In multilevel mode, different parameters can be set for each level independently:
- MFCC resolution
- MFCC masking
- DTW margin
- TTS engine

Sources: [README.md:262-264]()

### Boundary Adjustment Algorithms

Aeneas offers several algorithms to fine-tune the boundaries between fragments:

| Algorithm | Description | Configuration Parameter |
|-----------|-------------|-------------------------|
| `aftercurrent` | Add a fixed time after the current fragment | `task_adjust_boundary_algorithm=aftercurrent` |
| `beforenext` | Add a fixed time before the next fragment | `task_adjust_boundary_algorithm=beforenext` |
| `offset` | Apply a fixed offset to all boundaries | `task_adjust_boundary_algorithm=offset` |
| `percent` | Place boundary at a percentage between fragments | `task_adjust_boundary_algorithm=percent` |
| `rate` | Adjust boundaries to maintain a maximum characters/second rate | `task_adjust_boundary_algorithm=rate` |
| `rateaggressive` | More aggressive rate adjustment | `task_adjust_boundary_algorithm=rateaggressive` |

Sources: [aeneas/tools/execute_task.py:70-129](), [aeneas/tools/execute_task.py:410]()

### Audio Head/Tail Detection

Aeneas can automatically detect and handle non-speech sections at the beginning (head) and end (tail) of the audio file:

```mermaid
flowchart LR
    subgraph "Audio File"
        Head["Head (Non-speech)"]
        Speech["Speech Section"]
        Tail["Tail (Non-speech)"]
    end
    
    VAD["Voice Activity Detection"]
    SD["Speech Detection"]
    
    Audio["AudioFileMFCC"] --> VAD
    Audio --> SD
    
    VAD --> Detected["Detected Sections"]
    SD --> Detected
    
    Detected --> Adjusted["Adjusted Alignment"]
```

Sources: [README.md:270](), [aeneas/tools/execute_task.py:313-321]()

## Additional Features

### YouTube Integration

Aeneas can download audio directly from YouTube videos for alignment:

```mermaid
sequenceDiagram
    participant User
    participant CLI as ExecuteTaskCLI
    participant Downloader
    participant YouTube
    participant Task
    
    User->>CLI: Provide YouTube URL
    CLI->>Downloader: audio_from_youtube()
    Downloader->>YouTube: Request video
    YouTube-->>Downloader: Video stream
    Downloader-->>CLI: Local audio file
    CLI->>Task: Process with audio file
    Task-->>User: Sync map
```

This can be used by specifying a YouTube URL as the audio file and using the `-y` or `--youtube` option.

Sources: [README.md:261](), [aeneas/tools/execute_task.py:385-394]()

### HTML Output for Fine-Tuning

Aeneas can generate an HTML file for manually fine-tuning the sync map using the `finetuneas` project.

Sources: [README.md:271-272](), [aeneas/tools/execute_task.py:636-651]()

### Robust Against Various Issues

The alignment algorithm is designed to be robust against:
- Misspelled or mispronounced words
- Local rearrangements of words
- Background noise and sporadic audio spikes

Sources: [README.md:266-267]()

## Configuration System

Aeneas provides an extensive configuration system with two main components:

1. **Task Configuration** - Controls how a specific task is processed, including input/output formats and behavior
2. **Runtime Configuration** - Controls system-level behavior and performance settings

```mermaid
classDiagram
    class Configuration {
        +config_string
        +parameters
    }
    
    class RuntimeConfiguration {
        +TTS
        +DTW_ALGORITHM
        +MFCC_FILTERS
        +VAD_EXTEND_SPEECH_INTERVAL
        +C_EXTENSIONS
    }
    
    class TaskConfiguration {
        +task_language
        +is_text_type
        +os_task_file_format
        +task_adjust_boundary_algorithm
    }
    
    Configuration <|-- RuntimeConfiguration
    Configuration <|-- TaskConfiguration
```

Configuration parameters can be specified via a configuration string (for Task configuration) or through the RuntimeConfiguration object.

Sources: [README.md:273-274](), [aeneas/tools/execute_task.py:396-410]()

## Limitations

While aeneas is a powerful tool, it has some limitations to be aware of:

1. The audio should generally match the text - large portions of spurious text or audio might produce incorrect alignment
2. The system is designed for spoken audio, not for song captioning
3. Memory requirements scale with audio length - no protection against memory swapping
4. Word-level alignment quality may be inferior to ASR-based forced aligners for languages with good ASR models

For word-level alignment, aeneas provides special options like multilevel processing and MFCC masking to improve results.

Sources: [README.md:256-290]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/globalconstants.py](aeneas/globalconstants.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/task.py](aeneas/task.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



This document provides a high-level overview of aeneas's architecture, explaining how its components interact to perform automatic audio-text synchronization (forced alignment). For information about specific components like the Task Configuration, see [Task and Task Configuration](#2.1), and for implementation details of the alignment algorithm, see [Alignment Algorithm](#3).

## Core Architecture Overview

Aeneas follows a modular design pattern with several key components working together to synchronize audio and text.

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Tools"]
        API["Python API"]
    end
    
    subgraph "Core Components"
        Task["Task"]
        ExecTask["ExecuteTask"]
        RC["RuntimeConfiguration"]
    end
    
    subgraph "Processing Components"
        AudioProc["Audio Processing"]
        TextProc["Text Processing"]
        TTS["Text-to-Speech"]
        DTW["Dynamic Time Warping"]
        ABA["Adjust Boundary Algorithm"]
    end
    
    subgraph "I/O"
        TextFile["TextFile"]
        AudioFile["AudioFile"]
        SyncMap["SyncMap"]
    end
    
    subgraph "Performance Optimizations"
        CDTW["CDTW C Extension"]
        CMFCC["CMFCC C Extension"]
        CEW["CEW C Extension"]
        CFW["CFW C Extension"]
    end
    
    CLI --> ExecTask
    API --> ExecTask
    API --> Task
    
    ExecTask --> Task
    ExecTask --> RC
    ExecTask --> AudioProc
    ExecTask --> TextProc
    ExecTask --> DTW
    ExecTask --> ABA
    
    Task --> TextFile
    Task --> AudioFile
    Task --> SyncMap
    
    AudioProc --> CMFCC
    DTW --> CDTW
    TTS --> CEW
    TTS --> CFW
    
    TextProc --> TTS
```

Sources: [aeneas/executetask.py:35-55](), [setupmeta.py:92-102](), [aeneas/diagnostics.py:186-244]()

## Data Flow

The following diagram illustrates the data flow during the audio-text synchronization process:

```mermaid
flowchart LR
    subgraph "Inputs"
        Audio["Audio File"]
        Text["Text File"]
        Config["Configuration"]
    end

    subgraph "Processing"
        Task["Task Object"]
        ETObj["ExecuteTask Object"]
        MFCC["Audio MFCC Extraction"]
        TTS["Text-to-Speech Synthesis"]
        SynthMFCC["Synthesized Audio MFCC"]
        DTW["DTW Alignment"]
        ABA["Boundary Adjustment"]
    end

    subgraph "Output"
        SM["SyncMap"]
        SMIO["SyncMap File"]
    end

    Audio --> Task
    Text --> Task
    Config --> Task
    
    Task --> ETObj
    ETObj --> MFCC
    ETObj --> TTS
    
    MFCC --> DTW
    TTS --> SynthMFCC
    SynthMFCC --> DTW
    
    DTW --> ABA
    ABA --> SM
    SM --> SMIO
```

Sources: [aeneas/executetask.py:135-184](), [aeneas/executetask.py:185-226](), [aeneas/task.py:166-227]()

## Core Components

### Task

The `Task` class is a central entity that represents the synchronization job to be performed. It contains references to:
- Audio file path and object
- Text file path and object
- Synchronization map path and object 
- Configuration parameters

`Task` acts as a container for all relevant input and output data and maintains the state of the synchronization process.

### ExecuteTask

The `ExecuteTask` class orchestrates the entire synchronization process. It:
1. Validates inputs (audio file and text file)
2. Processes audio to extract MFCCs
3. Synthesizes text into audio using a TTS engine
4. Extracts MFCCs from synthesized audio
5. Performs alignment using DTW
6. Adjusts boundaries between fragments
7. Creates the final sync map

`ExecuteTask` supports both single-level and multi-level alignment, where multi-level alignment processes the text hierarchically (e.g., paragraphs, sentences, words).

```mermaid
sequenceDiagram
    participant Client
    participant Task
    participant ExecuteTask
    participant AudioProcessor
    participant TextProcessor
    participant DTWAligner
    participant ABA as AdjustBoundaryAlgorithm
    
    Client->>Task: Create with audio, text, config
    Client->>ExecuteTask: execute()
    ExecuteTask->>Task: Validate inputs
    ExecuteTask->>AudioProcessor: Extract MFCCs
    ExecuteTask->>TextProcessor: Process text
    TextProcessor->>TextProcessor: Synthesize text
    ExecuteTask->>AudioProcessor: Extract MFCCs from synthesized audio
    ExecuteTask->>DTWAligner: Align MFCCs
    ExecuteTask->>ABA: Adjust boundaries
    ExecuteTask->>Task: Set sync_map
    Client->>Task: output_sync_map_file()
```

Sources: [aeneas/executetask.py:72-94](), [aeneas/executetask.py:135-184](), [aeneas/executetask.py:185-226]() 

### RuntimeConfiguration

The `RuntimeConfiguration` class provides a flexible way to customize the behavior of the alignment process. It contains parameters for:
- MFCC extraction (window length, window shift, etc.)
- TTS engine selection and configuration
- DTW algorithm selection and parameters
- Boundary adjustment parameters
- Performance optimization settings (C extensions, etc.)

This configuration can be passed to various components to customize their behavior.

## Alignment Process

### Single-Level vs. Multi-Level Alignment

Aeneas supports two types of alignment:

1. **Single-Level Alignment**: Treats the text as a flat list of fragments
2. **Multi-Level Alignment**: Processes text hierarchically (up to 3 levels)

For multi-level alignment, the process is repeated for each level, with information from higher levels constraining the alignment of lower levels.

```mermaid
flowchart TD
    subgraph "Single-Level"
        SL_Audio["Extract Audio MFCCs"]
        SL_Text["Process Text"]
        SL_Align["Align All Fragments"]
        SL_Audio --> SL_Align
        SL_Text --> SL_Align
    end
    
    subgraph "Multi-Level"
        ML_Audio["Extract Audio MFCCs"]
        ML_L1["Process Level 1 (Paragraphs)"]
        ML_L2["Process Level 2 (Sentences)"]
        ML_L3["Process Level 3 (Words)"]
        
        ML_Audio --> ML_L1
        ML_L1 --> ML_L2
        ML_L2 --> ML_L3
    end
```

Sources: [aeneas/executetask.py:179-184](), [aeneas/executetask.py:186-301](), [aeneas/executetask.py:303-358]()

### Audio Processing

Audio processing involves:
1. Loading audio file using FFmpeg
2. Converting to a uniform format (WAV)
3. Extracting MFCCs (Mel-frequency cepstral coefficients)
4. Optionally performing VAD (Voice Activity Detection)

The MFCC extraction is optimized using the CMFCC C extension for performance.

### Text Processing and Synthesis

Text processing involves:
1. Parsing text fragments from various formats
2. Synthesizing text using a TTS engine
3. Extracting MFCCs from synthesized audio

Aeneas supports multiple TTS engines, including eSpeak, Festival, AWS Polly, Nuance, and platform-specific engines.

### Dynamic Time Warping (DTW)

DTW is used to align the MFCCs from the original audio and the synthesized text:
1. Compute optimal path between two MFCC sequences
2. Derive time boundaries for each text fragment
3. Convert indices to time values

The DTW algorithm is optimized using the CDTW C extension.

### Boundary Adjustment

The `AdjustBoundaryAlgorithm` class provides various algorithms to refine the boundaries between text fragments:
- `auto`: Keep boundaries as determined by DTW
- `aftercurrent`: Set boundary after current fragment
- `beforenext`: Set boundary before next fragment
- `percent`: Set boundary at a percentage of the non-speech interval
- `rate`: Adjust boundaries to maintain a max characters/second rate
- `rateaggressive`: Aggressively adjust to maintain a max rate
- `offset`: Shift all boundaries by a fixed amount

```mermaid
graph TD
    subgraph "Boundary Adjustment Algorithms"
        Auto["AUTO - No adjustment"]
        AfterCurrent["AFTERCURRENT - Set after current"]
        BeforeNext["BEFORENEXT - Set before next"]
        Percent["PERCENT - Set at % of non-speech"]
        Rate["RATE - Enforce max rate"]
        RateAgg["RATEAGGRESSIVE - Force max rate"]
        Offset["OFFSET - Shift by amount"]
    end
    
    DTW["DTW Alignment"] --> Initial["Initial Boundaries"]
    Initial --> |"Select Algorithm"| Algorithms
    
    subgraph "Algorithms"
        Auto
        AfterCurrent
        BeforeNext
        Percent
        Rate
        RateAgg
        Offset
    end
    
    Algorithms --> AdjustedBoundaries["Adjusted Boundaries"]
    AdjustedBoundaries --> SyncMap["SyncMap"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:52-246](), [aeneas/adjustboundaryalgorithm.py:474-637]()

## Performance Optimization

Aeneas uses C extensions to optimize critical parts of the alignment process:

```mermaid
graph TD
    subgraph "Python Implementation"
        PyDTW["Python DTW Algorithm"]
        PyMFCC["Python MFCC Extraction"]
        PyTTS["Python TTS Interface"]
    end
    
    subgraph "C Extensions"
        CDTW["CDTW Extension"]
        CMFCC["CMFCC Extension"]
        CEW["CEW Extension (eSpeak)"]
        CFW["CFW Extension (Festival)"]
    end
    
    PyDTW --> |"Falls back to"| CDTW
    PyMFCC --> |"Falls back to"| CMFCC
    PyTTS --> |"Falls back to"| CEW
    PyTTS --> |"Falls back to"| CFW
    
    CDTW --> |"~10-15x speedup"| DTWAligner
    CMFCC --> |"~5-10x speedup"| AudioFileMFCC
    CEW --> |"~2-3x speedup"| ESpeakTTSWrapper
    CFW --> |"~1.5-2x speedup"| FestivalTTSWrapper
```

The system automatically checks for available C extensions and falls back to Python implementations when necessary. This design ensures the library works across platforms while providing optimal performance when possible.

Sources: [aeneas/diagnostics.py:195-243](), [aeneas/libtutorial.rst:151-229]()

## Text-to-Speech Integration

Aeneas integrates with multiple TTS engines through a common interface:

```mermaid
classDiagram
    class BaseTTSWrapper {
        +synthesize_multiple()
        +clear_cache()
    }
    
    class ESpeakTTSWrapper {
        +use_c_extension
    }
    
    class ESpeakNGTTSWrapper {
    }
    
    class FestivalTTSWrapper {
        +use_c_extension
    }
    
    class MacOSTTSWrapper {
    }
    
    class AWSPollyTTSWrapper {
        +access_key_id
        +secret_access_key
        +region
    }
    
    class NuanceTTSWrapper {
        +api_id
        +api_key
    }
    
    BaseTTSWrapper <|-- ESpeakTTSWrapper
    BaseTTSWrapper <|-- ESpeakNGTTSWrapper
    BaseTTSWrapper <|-- FestivalTTSWrapper
    BaseTTSWrapper <|-- MacOSTTSWrapper
    BaseTTSWrapper <|-- AWSPollyTTSWrapper
    BaseTTSWrapper <|-- NuanceTTSWrapper
    
    BaseTTSWrapper --> Synthesizer
    Synthesizer --> ExecuteTask
```

The TTS system uses a caching mechanism to avoid re-synthesizing identical text fragments, improving performance in repetitive scenarios.

Sources: [aeneas/executetask.py:507-517](), [aeneas/executetask.py:519-539](), [aeneas/libtutorial.rst:475-484]()

## Data Structures

### TimeValue and TimeInterval

Aeneas uses precise timing representations:
- `TimeValue`: A subclass of Python's `Decimal` for accurate time values
- `TimeInterval`: Represents a time interval with begin and end points

These classes help avoid floating-point precision issues that could affect alignment quality.

### SyncMapFragmentList

`SyncMapFragmentList` manages ordered lists of synchronized fragments, enforcing constraints:
- Fragments must be within list boundaries
- Fragments can only overlap at boundaries
- The list is kept sorted

It provides methods for adding, removing, and adjusting fragments and features like:
- Moving transition points
- Fixing zero-length fragments
- Handling non-speech intervals

Sources: [aeneas/exacttiming.py:47-152](), [aeneas/exacttiming.py:153-650](), [aeneas/syncmap/fragmentlist.py:37-95]()

## Summary

Aeneas's architecture is designed to be:

1. **Modular**: Clear separation between audio processing, text processing, and alignment
2. **Flexible**: Extensive configuration options via RuntimeConfiguration
3. **Performant**: Critical algorithms implemented as C extensions with Python fallbacks
4. **Extensible**: Support for multiple TTS engines, input formats, and output formats
5. **Precise**: Careful handling of timing information using exact decimal arithmetic

This design allows aeneas to handle a wide range of audio-text synchronization tasks with high accuracy and performance.

Sources: [aeneas/libtutorial.rst:8-122](), [aeneas/executetask.py:24-55]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/globalconstants.py](aeneas/globalconstants.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/task.py](aeneas/task.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)

</details>



This page documents the primary building blocks that make up the aeneas audio-text synchronization system. These core components work together to enable precise alignment between audio files and text fragments. If you're looking for details about the alignment algorithm itself, see [Alignment Algorithm](#3).

## System Overview

Aeneas is built around a set of core classes that work together to transform input audio and text into synchronized timing maps:

```mermaid
graph TD
    subgraph "Core Components"
        Task["Task"]
        TaskConfig["TaskConfiguration"]
        ExecuteTask["ExecuteTask"]
        SyncMap["SyncMap"]
        ABA["AdjustBoundaryAlgorithm"]
        TimeRep["Time Representation"]
        SMF["SyncMapFragment"]
        SMFL["SyncMapFragmentList"]
        RuntimeConfig["RuntimeConfiguration"]
    end

    Task --> TaskConfig
    Task --> ExecuteTask
    ExecuteTask --> ABA
    ExecuteTask --> SyncMap
    ABA --> SMF
    ABA --> SMFL
    SMF --> TimeRep
    SMFL --> TimeRep
    ExecuteTask --> RuntimeConfig
```

Sources: [aeneas/task.py](), [aeneas/executetask.py](), [aeneas/adjustboundaryalgorithm.py](), [aeneas/exacttiming.py](), [aeneas/syncmap/fragmentlist.py]()

## Task and TaskConfiguration

The `Task` class is the central unit of work in aeneas. It represents a single audio-text synchronization job and holds references to the input audio file, text file, and the resulting sync map.

```mermaid
classDiagram
    class Task {
        +identifier: str
        +configuration: TaskConfiguration
        +audio_file_path: str
        +audio_file_path_absolute: str
        +audio_file: AudioFile
        +text_file_path: str
        +text_file_path_absolute: str
        +text_file: TextFile
        +sync_map_file_path: str
        +sync_map_file_path_absolute: str
        +sync_map: SyncMap
        +output_sync_map_file()
        +sync_map_leaves()
    }
    
    class TaskConfiguration {
        +config_string: str
        +parameters: dict
        +aba_parameters()
    }
    
    Task --> TaskConfiguration: has
```

Sources: [aeneas/task.py:46-228](), [aeneas/task.py:281-408]()

The `TaskConfiguration` class handles all the configuration parameters for a task, including:

- Input/output options
- Language settings
- Boundary adjustment parameters
- Audio processing options
- Text file format specifications

TaskConfiguration parameters are exposed through a dictionary-like interface. For example:

```python
# Access language configuration
language = task.configuration["language"]

# Access boundary adjustment settings
aba_params = task.configuration.aba_parameters()
```

Sources: [aeneas/task.py:374-408]()

## ExecuteTask Process

The `ExecuteTask` class is responsible for orchestrating the alignment process. It takes a `Task` as input and executes the necessary steps to produce a synchronized map.

```mermaid
flowchart TD
    subgraph "ExecuteTask Process"
        direction TB
        Start(["Start"]) --> LoadTask["Load Task"]
        LoadTask --> ValidateInputs["Validate Inputs"]
        ValidateInputs --> CheckTaskType{"Multi-level\ntext?"}
        
        CheckTaskType -->|"Yes"| MultiLevel["Execute Multi-level Task"]
        CheckTaskType -->|"No"| SingleLevel["Execute Single-level Task"]
        
        SingleLevel --> ExtractMFCC["Extract MFCC from Audio"]
        SingleLevel --> ComputeHeadTail["Compute Head/Tail"]
        ComputeHeadTail --> CreateSynth["Create Synthesizer"]
        CreateSynth --> ExecuteInner["Execute Inner Alignment"]
        ExecuteInner --> CreateSyncMap["Create SyncMap"]
        
        MultiLevel --> ExtractLevelMFCC["Extract MFCC for Each Level"]
        ExtractLevelMFCC --> ComputeLevelHead["Compute Head/Tail (Level 1)"]
        ComputeLevelHead --> ProcessLevels["Process Each Level"]
        ProcessLevels --> CreateMSyncMap["Create SyncMap"]
        
        CreateSyncMap --> End(["End"])
        CreateMSyncMap --> End
    end
```

Sources: [aeneas/executetask.py:72-631]()

The execution process differs depending on whether the text is single-level or multi-level:

### Single-Level Execution
For simple text files, `ExecuteTask` follows a straightforward process:
1. Extract Mel-frequency cepstral coefficients (MFCC) from the real audio
2. Compute head and tail sections of the audio (may be silent or irrelevant portions)
3. Synthesize text using text-to-speech (TTS)
4. Extract MFCC from synthesized audio
5. Align the real and synthesized audio waveforms using Dynamic Time Warping (DTW)
6. Adjust boundaries between text fragments
7. Create and populate the sync map

Sources: [aeneas/executetask.py:185-227]()

### Multi-Level Execution
For hierarchical text (like paragraphs containing sentences containing words), aeneas processes each level separately:
1. Extract MFCC for each level (with different parameters)
2. Compute head and tail for the entire audio
3. Process each level in sequence, passing timing constraints from parent levels to child levels
4. Create a hierarchical sync map

Sources: [aeneas/executetask.py:227-301]()

## Time Representation

Aeneas uses precise time handling through two specialized classes:

```mermaid
classDiagram
    class TimeValue {
        +is_integer: bool
        +geq_multiple()
        +operations: add, sub, mul, div, etc.
    }
    
    class TimeInterval {
        +begin: TimeValue
        +end: TimeValue
        +length: TimeValue
        +has_zero_length: bool
        +contains()
        +inner_contains()
        +overlaps()
        +intersection()
        +offset()
        +is_adjacent_before()
        +is_adjacent_after()
    }
    
    TimeInterval --> TimeValue: contains
```

Sources: [aeneas/exacttiming.py:47-152](), [aeneas/exacttiming.py:153-713]()

### TimeValue
The `TimeValue` class extends Python's `Decimal` type to provide precise time values with arbitrary precision, preventing floating-point errors that could affect alignment quality. It provides arithmetic operations that maintain this precision.

### TimeInterval
The `TimeInterval` class represents a time span with a begin and end point. It provides methods for:
- Checking containment and overlap
- Finding intersections
- Calculating relative positions
- Offsetting time points
- Determining adjacency with other intervals

These timing classes are fundamental to fragment management and boundary adjustment.

Sources: [aeneas/exacttiming.py:153-713]()

## SyncMap and Fragment Representation

Synchronization data is represented through fragments organized in lists:

```mermaid
classDiagram
    class SyncMapFragment {
        +text_fragment: TextFragment
        +interval: TimeInterval
        +fragment_type: int
        +begin: TimeValue
        +end: TimeValue
        +has_zero_length: bool
        +is_head_or_tail: bool
    }
    
    class SyncMapFragmentList {
        +begin: TimeValue
        +end: TimeValue
        +fragments: List[SyncMapFragment]
        +add()
        +sort()
        +offset()
        +remove()
        +fix_zero_length_fragments()
        +move_transition_point()
        +has_zero_length_fragments()
        +has_adjacent_fragments_only()
    }
    
    class SyncMap {
        +fragments_tree: Tree
        +output_format: str
        +write()
        +read()
        +leaves_are_consistent: bool
    }
    
    SyncMapFragmentList --> SyncMapFragment: contains
    SyncMap --> SyncMapFragment: contains
```

Sources: [aeneas/syncmap/fragmentlist.py:37-1250]()

### SyncMapFragment
A `SyncMapFragment` connects a text fragment to its corresponding time interval. Fragments can be of different types:
- Regular fragments (containing text)
- Head fragments (representing time before the first text)
- Tail fragments (representing time after the last text)
- Nonspeech fragments (representing silent periods)

### SyncMapFragmentList
The `SyncMapFragmentList` manages a collection of fragments, ensuring they:
- Do not overlap in time (except at boundaries)
- Stay within the overall time span of the audio
- Can be properly sorted, offset, and adjusted

This class provides methods to fix issues like zero-length fragments and manage transitions between fragments.

Sources: [aeneas/syncmap/fragmentlist.py:37-630]()

## Boundary Adjustment

The `AdjustBoundaryAlgorithm` class provides methods to fine-tune the boundaries between text fragments, improving the quality of the synchronization.

```mermaid
flowchart TD
    subgraph "Boundary Adjustment Process"
        Start(["Start"]) --> ConvertBoundaries["Convert boundary indices\nto fragment list"]
        ConvertBoundaries --> ProcessZeroLength["Process fragments\nwith zero length"]
        ProcessZeroLength --> ProcessNonspeech["Process long\nnonspeech fragments"]
        ProcessNonspeech --> ApplyAlgorithm["Apply selected\nadjustment algorithm"]
        ApplyAlgorithm --> Smooth["Smooth fragment list"]
        Smooth --> End(["End"])
    end
```

Sources: [aeneas/adjustboundaryalgorithm.py:236-311]()

### Available Adjustment Algorithms

The system supports several boundary adjustment algorithms:

| Algorithm | Description | Use Case |
|-----------|-------------|----------|
| `AUTO` | Keep boundaries as determined by DTW | Good baseline results |
| `AFTERCURRENT` | Set boundary a fixed time after current fragment | When you need a pause after each fragment |
| `BEFORENEXT` | Set boundary a fixed time before next fragment | When you need a pause before each fragment |
| `OFFSET` | Move all boundaries by a fixed offset | For global timing adjustments |
| `PERCENT` | Set boundary at X% of nonspeech intervals | For natural-sounding transitions |
| `RATE` | Adjust to keep text rate below threshold | For controlling reading speed |
| `RATEAGGRESSIVE` | More aggressive rate adjustment | For strict reading speed limits |

Sources: [aeneas/adjustboundaryalgorithm.py:64-227](), [aeneas/adjustboundaryalgorithm.py:474-633]()

The boundary adjustment process:
1. Converts boundary indices to a fragment list
2. Processes fragments with zero length (if configured)
3. Identifies and processes long nonspeech intervals
4. Applies the selected adjustment algorithm
5. Smooths the fragment list by handling nonspeech fragments and fixing boundaries

Sources: [aeneas/adjustboundaryalgorithm.py:236-469]()

## Runtime Configuration

The `RuntimeConfiguration` class provides operational settings for the alignment process, separate from task-specific configuration. It controls:

- Dynamic Time Warping (DTW) algorithm parameters
- MFCC extraction settings
- Text-to-speech (TTS) engine selection
- C extension usage for performance optimization
- Voice Activity Detection (VAD) parameters

```mermaid
flowchart TD
    subgraph "RuntimeConfiguration Usage"
        Task["Task"] --> ExecTask["ExecuteTask"]
        RuntimeConfig["RuntimeConfiguration"] --> ExecTask
        RuntimeConfig --> AudioProc["Audio Processing"]
        RuntimeConfig --> TTS["Text-to-Speech"]
        RuntimeConfig --> DTW["Dynamic Time Warping"]
        RuntimeConfig --> VAD["Voice Activity Detection"]
        RuntimeConfig --> CExtensions["C Extensions"]
    end
```

The runtime configuration is passed to the `ExecuteTask` instance and propagated to the various components that need it.

Sources: [aeneas/executetask.py:86-88](), [aeneas/executetask.py:146-153]()

## Component Interactions

The following diagram shows how the core components interact during the alignment process:

```mermaid
sequenceDiagram
    participant Client
    participant Task
    participant ExecuteTask
    participant AudioFileMFCC
    participant TextFile
    participant Synthesizer
    participant DTWAligner
    participant ABA as AdjustBoundaryAlgorithm
    participant SyncMap
    
    Client->>Task: Create with configuration
    Client->>ExecuteTask: Load task
    Client->>ExecuteTask: execute()
    
    ExecuteTask->>AudioFileMFCC: Extract MFCC from audio
    ExecuteTask->>AudioFileMFCC: Compute head/tail
    
    ExecuteTask->>Synthesizer: Create
    ExecuteTask->>Synthesizer: synthesize(text_file)
    Synthesizer-->>ExecuteTask: Return synthesized audio
    
    ExecuteTask->>AudioFileMFCC: Extract MFCC from synthesized audio
    
    ExecuteTask->>DTWAligner: Create with real and synth MFCCs
    ExecuteTask->>DTWAligner: compute_boundaries()
    DTWAligner-->>ExecuteTask: Return boundary indices
    
    ExecuteTask->>ABA: adjust(boundary_indices)
    ABA->>ABA: Create SyncMapFragmentList
    ABA->>ABA: Process zero-length fragments
    ABA->>ABA: Process nonspeech fragments
    ABA->>ABA: Apply adjustment algorithm
    ABA-->>ExecuteTask: Return adjusted fragments
    
    ExecuteTask->>SyncMap: Create with fragments
    ExecuteTask->>Task: Assign sync_map
    
    Client->>Task: output_sync_map_file()
```

Sources: [aeneas/executetask.py:135-183](), [aeneas/executetask.py:360-404]()

## Summary

The core components of aeneas work together to provide a flexible and powerful audio-text synchronization system:

- **Task and TaskConfiguration** define what needs to be synchronized and how
- **ExecuteTask** orchestrates the synchronization process
- **TimeValue and TimeInterval** ensure precise timing representation
- **SyncMapFragment and SyncMapFragmentList** organize and manage the fragments
- **AdjustBoundaryAlgorithm** fine-tunes the synchronization boundaries
- **RuntimeConfiguration** controls operational aspects of the synchronization

These components form the foundation upon which the more specialized parts of aeneas are built, such as the alignment algorithm (see [Alignment Algorithm](#3)) and the TTS integration (see [Text-to-Speech Integration](#4)).

---

# Page: Task and Task Configuration

# Task and Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/globalconstants.py](aeneas/globalconstants.py)
- [aeneas/task.py](aeneas/task.py)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)

</details>



This page documents the `Task` and `TaskConfiguration` classes, which are central components in the aeneas forced alignment system. The Task class represents a single synchronization job, containing all the necessary information (audio file, text file, configuration) to execute the alignment process. For information about how a Task is executed, see [ExecuteTask Process](#2.2).

## Overview

The Task is the fundamental unit of work in aeneas. A Task represents the pairing of an audio file with a text file, along with configuration specifying how the synchronization should be performed. When a Task is executed, it produces a sync map that aligns fragments of text with their corresponding time intervals in the audio.

```mermaid
graph TD
    subgraph "Task Components"
        direction TB
        Task["Task"]
        AudioFile["AudioFile"]
        TextFile["TextFile"]
        Configuration["TaskConfiguration"]
        SyncMap["SyncMap"]

        Task -->|"contains"| AudioFile
        Task -->|"contains"| TextFile
        Task -->|"configured by"| Configuration
        Task -->|"produces"| SyncMap
    end

    subgraph "External Resources"
        Audio["Audio File"]
        Text["Text File"]
        OutputFile["Sync Map File"]
    end

    Audio -->|"loaded into"| AudioFile
    Text -->|"loaded into"| TextFile
    SyncMap -->|"written to"| OutputFile
```

Sources: [aeneas/task.py:46-279]()

## Task Class Structure

The `Task` class is defined in `aeneas/task.py` and serves as a container for all the components necessary for alignment:

```mermaid
classDiagram
    class Task {
        +identifier: string
        +configuration: TaskConfiguration
        +audio_file_path: string
        +audio_file_path_absolute: string
        +audio_file: AudioFile
        +text_file_path: string
        +text_file_path_absolute: string
        +text_file: TextFile
        +sync_map_file_path: string
        +sync_map_file_path_absolute: string
        +sync_map: SyncMap
        +output_sync_map_file()
        +sync_map_leaves()
    }
```

Sources: [aeneas/task.py:46-228]()

### Key Properties and Methods

1. **Identifier**: A unique identifier for the task (UUID)

2. **File Paths**:
   - `audio_file_path`: Path to the audio file relative to input container
   - `audio_file_path_absolute`: Absolute path to the audio file
   - `text_file_path`: Path to the text file relative to input container
   - `text_file_path_absolute`: Absolute path to the text file
   - `sync_map_file_path`: Path for the output sync map relative to output container
   - `sync_map_file_path_absolute`: Absolute path for the output sync map

3. **Component Objects**:
   - `audio_file`: An `AudioFile` object representing the audio to be aligned
   - `text_file`: A `TextFile` object containing the text fragments to be aligned
   - `sync_map`: A `SyncMap` object containing the resulting alignment information
   - `configuration`: A `TaskConfiguration` object with settings for the task

4. **Methods**:
   - `output_sync_map_file()`: Writes the sync map to a file in the specified format
   - `sync_map_leaves()`: Returns the list of fragments in the sync map

Sources: [aeneas/task.py:46-166]()

## Task Configuration

The `TaskConfiguration` class extends the base `Configuration` class and provides a structured way to define parameters for a Task. It contains numerous parameters that control the behavior of the alignment process, input file interpretation, and output format.

```mermaid
graph TD
    subgraph "TaskConfiguration Categories"
        direction TB
        TaskConfig["TaskConfiguration"]
        Basic["Basic Parameters<br>- task_language<br>- task_description<br>- etc."]
        InputAudio["Audio Input Parameters<br>- is_audio_file_head_length<br>- is_audio_file_process_length<br>- etc."]
        InputText["Text Input Parameters<br>- is_text_type<br>- is_text_unparsed_id_regex<br>- etc."]
        Adjustment["Boundary Adjustment<br>- task_adjust_boundary_algorithm<br>- task_adjust_boundary_rate_value<br>- etc."]
        Output["Output Parameters<br>- os_task_file_format<br>- os_task_file_smil_audio_ref<br>- etc."]
        
        TaskConfig --> Basic
        TaskConfig --> InputAudio
        TaskConfig --> InputText
        TaskConfig --> Adjustment
        TaskConfig --> Output
    end
```

Sources: [aeneas/task.py:281-408](), [aeneas/globalconstants.py:300-1000]()

### Configuration Parameters

The TaskConfiguration class contains over 30 parameters, which can be grouped into several categories:

#### Basic Task Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `task_language` | Language of the text (required) | `eng`, `ita`, `fra` |
| `task_description` | Human-readable description | `"Alignment for Chapter 1"` |
| `task_custom_id` | Custom identifier for the task | `"sonnet001"` |

#### Audio Input Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `is_audio_file_head_length` | Seconds to ignore at start of audio | `0.0`, `12.345` |
| `is_audio_file_process_length` | Seconds of audio to process | `120.0` |
| `is_audio_file_tail_length` | Seconds to ignore at end of audio | `5.0` |
| `is_audio_file_detect_head_max` | Auto-detect head, max seconds | `10.0` |
| `is_audio_file_detect_tail_max` | Auto-detect tail, max seconds | `8.0` |

#### Text Input Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `is_text_type` | Format of input text (required) | `plain`, `parsed`, `unparsed` |
| `is_text_unparsed_id_regex` | Regex for fragment IDs in unparsed text | `f[0-9]+` |
| `is_text_unparsed_id_sort` | Algorithm to sort fragments | `numeric`, `lexicographic` |
| `is_text_file_ignore_regex` | Regex for text to ignore | `\\[.*?\\]` |
| `is_text_mplain_word_separator` | Word separator for multilevel plain text | `space`, `tab`, `,` |

#### Boundary Adjustment Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `task_adjust_boundary_algorithm` | Algorithm for adjusting boundaries | `rate`, `offset`, `percent` |
| `task_adjust_boundary_rate_value` | Maximum rate in chars/sec | `21.0` |
| `task_adjust_boundary_percent_value` | Percent value for percent algorithm | `50` |
| `task_adjust_boundary_offset_value` | Offset in seconds | `0.200` |
| `task_adjust_boundary_no_zero` | Prevent zero-duration fragments | `True` |
| `task_adjust_boundary_nonspeech_min` | Min duration for nonspeech fragments | `0.500` |

#### Output Parameters

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `os_task_file_format` | Format of output sync map (required) | `json`, `smil`, `srt` |
| `os_task_file_name` | Name of output file | `map.smil` |
| `os_task_file_smil_audio_ref` | Audio reference for SMIL output | `../audio/p001.mp3` |
| `os_task_file_smil_page_ref` | Text reference for SMIL output | `../xhtml/p001.xhtml` |
| `os_task_file_head_tail_format` | How to handle head/tail in output | `add`, `hidden`, `stretch` |
| `os_task_file_levels` | Which levels to output (multilevel) | `123`, `3` |

Sources: [aeneas/task.py:332-370](), [aeneas/globalconstants.py:327-1012]()

## Creating and Using Tasks

A Task can be created programmatically or through the command-line interface. Here's a simplified example of how a Task is typically created and processed:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "ExecuteTaskCLI"
    participant T as "Task"
    participant ET as "ExecuteTask"
    participant SM as "SyncMap"
    
    User->>CLI: Run with audio file, text file, config
    CLI->>T: Create Task(config_string)
    CLI->>T: Set audio_file_path_absolute
    CLI->>T: Set text_file_path_absolute
    CLI->>T: Set sync_map_file_path_absolute
    CLI->>ET: Create ExecuteTask(task)
    CLI->>ET: execute()
    ET->>T: Process and populate sync_map
    CLI->>T: output_sync_map_file()
    T->>SM: write(format, path, parameters)
    SM-->>User: Output sync map file
```

Sources: [aeneas/tools/execute_task.py:443-680]()

### Configuration String Format

The configuration for a Task is typically provided as a configuration string, using a format of `key1=value1|key2=value2|...`. For example:

```
task_language=eng|is_text_type=plain|os_task_file_format=json
```

This configures:
- The language as English
- The text file format as plain text
- The output format as JSON

Sources: [aeneas/tools/execute_task.py:167-169]()

## Task Execution Flow

When a Task is executed, it goes through the following steps:

1. **Initialization**: The Task object is created with a configuration string
2. **Path Setting**: Absolute paths for audio file, text file, and sync map file are set
3. **Execution**: The ExecuteTask processor handles the Task:
   - Audio file is processed to extract features
   - Text file is parsed and synthesized
   - Audio and synthesized text are aligned using DTW algorithm
   - Boundaries are adjusted according to configuration
4. **Output**: The resulting sync map is written to a file in the specified format

Sources: [aeneas/tools/execute_task.py:606-630]()

## Task Usage Examples

A Task is typically created and executed through the `aeneas.tools.execute_task` command-line interface. Here are some example commands:

1. **Basic alignment with plain text**:
   ```bash
   python -m aeneas.tools.execute_task \
       audio.mp3 \
       text.txt \
       "task_language=eng|is_text_type=plain|os_task_file_format=json" \
       map.json
   ```

2. **Alignment with XML text file and SMIL output**:
   ```bash
   python -m aeneas.tools.execute_task \
       audio.mp3 \
       page.xhtml \
       "task_language=eng|is_text_type=unparsed|is_text_unparsed_id_regex=f[0-9]+|is_text_unparsed_id_sort=numeric|os_task_file_format=smil|os_task_file_smil_audio_ref=audio.mp3|os_task_file_smil_page_ref=page.xhtml" \
       map.smil
   ```

3. **Alignment with custom boundary adjustment**:
   ```bash
   python -m aeneas.tools.execute_task \
       audio.mp3 \
       text.txt \
       "task_language=eng|is_text_type=plain|os_task_file_format=srt|task_adjust_boundary_algorithm=rate|task_adjust_boundary_rate_value=14.000" \
       map.srt
   ```

Sources: [aeneas/tools/execute_task.py:167-173](), [aeneas/tools/execute_task.py:335-339](), [aeneas/tools/execute_task.py:278-285]()

## Programmatic Usage

Tasks can also be created and processed programmatically:

```python
from aeneas.task import Task
from aeneas.executetask import ExecuteTask

# Create a task with configuration
config_string = "task_language=eng|is_text_type=plain|os_task_file_format=json"
task = Task(config_string=config_string)

# Set file paths
task.audio_file_path_absolute = "/path/to/audio.mp3"
task.text_file_path_absolute = "/path/to/text.txt"
task.sync_map_file_path_absolute = "/path/to/output.json"

# Execute the task
executor = ExecuteTask(task=task)
executor.execute()

# Write output
task.output_sync_map_file()
```

Sources: [aeneas/tools/execute_task.py:606-630]()

## Summary

The Task class represents the core unit of work in aeneas, encapsulating all the information needed to perform audio-text synchronization. It contains references to the audio file, text file, and configuration, and produces a sync map as output. The TaskConfiguration class provides a rich set of parameters to control the alignment process, from input handling to boundary adjustment and output formatting.

When working with aeneas, most interactions will involve creating and configuring Task objects, either directly through the API or via the command-line tools.

---

# Page: ExecuteTask Process

# ExecuteTask Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



The `ExecuteTask` class is a core component of the aeneas system that orchestrates the forced alignment process between audio and text. This page explains how the `ExecuteTask` class functions, its internal workflow, and how it coordinates the various processing components to produce a synchronization map.

For information about the Task object that ExecuteTask processes, see [Task and Task Configuration](#2.1).

## Overview and Purpose

The `ExecuteTask` class takes a `Task` object (containing paths to audio and text files along with configuration parameters) and produces a synchronization map that aligns the text fragments with specific time intervals in the audio file. This component is at the heart of aeneas' functionality.

```mermaid
flowchart TD
    subgraph "Clients"
        CLI["Command Line Tools"]
        API["Python API"]
    end
    
    subgraph "Task Processing"
        ET["ExecuteTask"]
        Task["Task"]
        RC["RuntimeConfiguration"]
    end
    
    subgraph "Processing Components"
        AudioMFCC["AudioFileMFCC"]
        TTS["Text-to-Speech"]
        DTW["DTW Aligner"]
        ABA["AdjustBoundaryAlgorithm"]
    end
    
    subgraph "Output"
        SM["SyncMap"]
    end
    
    CLI --> ET
    API --> Task
    Task --> ET
    RC --> ET
    ET --> AudioMFCC
    ET --> TTS
    AudioMFCC --> DTW
    TTS --> DTW
    DTW --> ABA
    ABA --> SM
    ET --> SM
```

Sources: [aeneas/executetask.py:72-95](). [High-Level System Components diagram]()

## ExecuteTask Workflow

The main processing flow of `ExecuteTask` depends on whether the task involves single-level text (e.g., plain text fragments) or multi-level text (e.g., hierarchical structure like paragraphs containing sentences). The class detects this automatically and routes to the appropriate execution path.

```mermaid
flowchart TD
    Start([Start]) --> LoadTask["Load Task"]
    LoadTask --> Validate["Validate inputs\n- Audio file exists and valid\n- Text file exists and has content"]
    Validate --> TextFormat{"Text file\nmulti-level?"}
    TextFormat -- No --> SingleLevel["_execute_single_level_task()"]
    TextFormat -- Yes --> MultiLevel["_execute_multi_level_task()"]
    
    SingleLevel --> ExtractAudioMFCC["Extract MFCC from audio"]
    ExtractAudioMFCC --> ComputeHeadTail["Compute head/tail/process boundaries"]
    ComputeHeadTail --> SetupSynth["Set up synthesizer"]
    SetupSynth --> ExecuteInner["_execute_inner()\nPerform alignment"]
    ExecuteInner --> CreateSyncMap["Create SyncMap"]
    CreateSyncMap --> End([End])
    
    MultiLevel --> ExtractMFCCLevels["Extract MFCC for each level"]
    ExtractMFCCLevels --> ComputeGlobalHeadTail["Compute global head/tail"]
    ComputeGlobalHeadTail --> ProcessLevels["Process each level\n(parent to child)"]
    ProcessLevels --> CreateHierarchicalMap["Create hierarchical SyncMap"]
    CreateHierarchicalMap --> End
```

Sources: [aeneas/executetask.py:135-183](), [aeneas/executetask.py:185-301]()

## Single-Level Alignment Process

For single-level tasks (the more common case), the alignment process follows these steps:

```mermaid
flowchart TD
    Start([Start]) --> ExtractMFCC["Extract MFCC from real audio\n_extract_mfcc()"]
    ExtractMFCC --> HeadTail["Compute head/tail/process intervals\n_compute_head_process_tail()"]
    HeadTail --> Synthesize["Synthesize text to audio\n_synthesize()"]
    Synthesize --> SynthMFCC["Extract MFCC from synthesized audio\n_extract_mfcc()"]
    SynthMFCC --> AlignWaves["Align real and synthesized MFCCs\n_align_waves()"]
    AlignWaves --> AdjustBoundaries["Adjust boundaries\n_adjust_boundaries()"]
    AdjustBoundaries --> CreateSyncMap["Create SyncMap\n_create_sync_map()"]
    CreateSyncMap --> End([End])
```

Sources: [aeneas/executetask.py:185-224]()

### Key Processing Steps

#### 1. MFCC Extraction

The Mel-frequency cepstral coefficients (MFCCs) are extracted from the audio file, which creates a compact representation of the audio signal's characteristics.

```
_extract_mfcc()
  ├── Creates AudioFileMFCC object
  ├── Optionally runs Voice Activity Detection (VAD)
  └── Returns MFCC matrix
```

Sources: [aeneas/executetask.py:436-458]()

#### 2. Head/Tail Processing

The system determines the actual audio content boundaries by detecting leading and trailing silence:

```
_compute_head_process_tail()
  ├── Use explicit values from task configuration if provided
  ├── Otherwise detect head/tail using Silence Detection (SD)
  └── Returns (head_length, process_length, tail_length)
```

Sources: [aeneas/executetask.py:460-505]()

#### 3. Text Synthesis

The text is synthesized into audio using a Text-to-Speech (TTS) engine:

```
_synthesize()
  ├── Uses Synthesizer class with configured TTS engine
  └── Returns (file_handler, audio_path, time_anchors, format)
```

Sources: [aeneas/executetask.py:519-539]()

#### 4. Alignment

The real audio and synthesized audio MFCCs are aligned using Dynamic Time Warping (DTW):

```
_align_waves()
  ├── Creates DTWAligner object
  ├── Computes path using DTW algorithm
  └── Returns boundary indices
```

Sources: [aeneas/executetask.py:541-559]()

#### 5. Boundary Adjustment

The raw alignment boundaries are adjusted according to the task configuration:

```
_adjust_boundaries()
  ├── Uses AdjustBoundaryAlgorithm
  ├── Applies specified algorithm (auto, rate, percent, etc.)
  └── Appends fragments to sync_root
```

Sources: [aeneas/executetask.py:561-588]()

## Multi-Level Alignment Process

For multi-level text files (e.g., hierarchical structures like SMIL), the alignment process is more complex as it needs to handle multiple levels of text fragments:

```mermaid
flowchart TD
    Start([Start]) --> ExtractMFCC["Extract MFCC for each level\n(with different parameters)"]
    ExtractMFCC --> HeadTail["Compute global head/tail for level 1"]
    HeadTail --> Level1["Process level 1 (e.g., paragraphs)\n_execute_level()"]
    Level1 --> Level2["Process level 2 (e.g., sentences)\n_execute_level()"]
    Level2 --> Level3["Process level 3 (e.g., words)\n_execute_level()"]
    Level3 --> CreateHierarchy["Create hierarchical SyncMap"]
    CreateHierarchy --> End([End])
    
    subgraph "For each level"
        Level["_execute_level()"] --> Synthesize["Synthesize text for this level"]
        Synthesize --> Align["Align with corresponding audio segment"]
        Align --> NextLevel["Prepare fragments for next level"]
    end
```

Sources: [aeneas/executetask.py:226-302](), [aeneas/executetask.py:303-358]()

### Level Processing

Each level in a multi-level task is processed while respecting the boundaries established by its parent level:

```
_execute_level()
  ├── For each text fragment in this level:
  │   ├── If only one fragment or zero-length parent, create trivial tree
  │   └── Otherwise:
  │       ├── Set audio segment boundaries from parent
  │       ├── Execute inner alignment for this fragment
  │       └── Store child fragments for next level
  └── Return fragments for next level
```

Sources: [aeneas/executetask.py:303-358]()

## Inner Execution Process

Both single and multi-level tasks rely on the `_execute_inner` method for the core alignment of text fragments to audio segments:

```mermaid
flowchart TD
    Start([Start]) --> Synthesize["Synthesize text fragments\n_synthesize()"]
    Synthesize --> ExtractSynthMFCC["Extract MFCC from synthesized audio\n_extract_mfcc()"]
    ExtractSynthMFCC --> Align["Align waves using DTW\n_align_waves()"]
    Align --> AdjustBoundaries["Adjust boundaries\n_adjust_boundaries()"]
    AdjustBoundaries --> End([End])
```

Sources: [aeneas/executetask.py:360-403]()

## Data Transformations

The `ExecuteTask` process involves several key data transformations as the alignment progresses:

```mermaid
flowchart LR
    Audio["Audio File\n(.mp3, .wav, etc.)"] --> AudioMFCC["Audio MFCC Matrix\n(acoustic features)"]
    Text["Text File\n(.txt, .xml, etc.)"] --> SynthAudio["Synthesized Audio\n(via TTS)"]
    SynthAudio --> SynthMFCC["Synthesized MFCC Matrix"]
    
    AudioMFCC --> DTW["DTW Alignment"]
    SynthMFCC --> DTW
    
    DTW --> RawBoundaries["Raw Time Boundaries"]
    RawBoundaries --> ABA["Boundary Adjustment\n(AdjustBoundaryAlgorithm)"]
    ABA --> SyncMap["Sync Map\n(fragments with time intervals)"]
```

Sources: [aeneas/executetask.py](), [Core Data Flow diagram]()

## Boundary Adjustment Algorithms

The `ExecuteTask` class uses the `AdjustBoundaryAlgorithm` to fine-tune the alignment boundaries. Several algorithms are available:

| Algorithm | Description |
|-----------|-------------|
| `AUTO` | No adjustment, use the exact boundaries from DTW |
| `RATE` | Adjust to maintain specified characters/second rate |
| `RATEAGGRESSIVE` | More aggressive rate adjustment |
| `PERCENT` | Set boundary at specified percent of nonspeech interval |
| `AFTERCURRENT` | Set boundary after current fragment by specified time |
| `BEFORENEXT` | Set boundary before next fragment by specified time |
| `OFFSET` | Apply fixed offset to all boundaries |

Sources: [aeneas/adjustboundaryalgorithm.py:65-227]()

## Error Handling

The `ExecuteTask` class provides robust error handling with specific exception types:

| Exception | Purpose |
|-----------|---------|
| `ExecuteTaskInputError` | Raised for invalid or missing input parameters |
| `ExecuteTaskExecutionError` | Raised when execution fails due to internal problems |

Error conditions checked include:
- Missing or invalid audio file
- Missing or empty text file
- Audio file exceeding maximum allowed length
- Text file exceeding maximum fragment count

Sources: [aeneas/executetask.py:58-69](), [aeneas/executetask.py:135-183]()

## Performance Optimization

`ExecuteTask` leverages several performance optimizations:

1. **Caching**: The TTS synthesizer caches results to avoid redundant synthesis operations
2. **C Extensions**: Critical operations (MFCC extraction, DTW) use C extensions when available
3. **Step Monitoring**: Includes timing for each processing step for performance analysis
4. **Resource Management**: Clears audio data from memory after use to reduce memory footprint

Sources: [aeneas/executetask.py:96-130](), [aeneas/diagnostics.py:195-243]()

## Usage Example

Here's a simple example of using `ExecuteTask` from Python code:

```python
from aeneas.executetask import ExecuteTask
from aeneas.task import Task

# Create Task object
task = Task(config_string="task_language=eng|is_text_type=plain|os_task_file_format=json")
task.audio_file_path_absolute = "/path/to/audio.mp3"
task.text_file_path_absolute = "/path/to/text.txt"
task.sync_map_file_path_absolute = "/path/to/output.json"

# Execute task
ExecuteTask(task).execute()

# Output result
task.output_sync_map_file()
```

Sources: [docs/source/libtutorial.rst:20-37]()

## Related Pages

- For information about Task configuration, see [Task and Task Configuration](#2.1)
- For details about runtime configuration, see [Runtime Configuration](#2.3)
- For information about the dynamic time warping algorithm, see [Dynamic Time Warping](#3.1)
- For information about boundary adjustment algorithms, see [Boundary Adjustment](#3.4)

---

# Page: Runtime Configuration

# Runtime Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/runtimeconfiguration.py](aeneas/runtimeconfiguration.py)
- [aeneas/tests/test_runtimeconfiguration.py](aeneas/tests/test_runtimeconfiguration.py)
- [aeneas/ttswrappers/awsttswrapper.py](aeneas/ttswrappers/awsttswrapper.py)
- [aeneas/ttswrappers/nuancettswrapper.py](aeneas/ttswrappers/nuancettswrapper.py)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



The Runtime Configuration system in aeneas provides a flexible way to customize and control the behavior of the audio-text alignment process. It allows users to fine-tune various aspects of the system's behavior, from audio processing settings to Text-to-Speech (TTS) engine selection. This page documents the runtime configuration options and how they affect the alignment process.

For information about task-specific configuration settings, see [Task and Task Configuration](#2.1).

## Overview

Runtime Configuration (`RuntimeConfiguration`) serves as a central control system for the alignment algorithms, providing a comprehensive set of parameters that influence how aeneas processes audio files, extracts features, synthesizes text, and performs alignment.

```mermaid
graph TD
    subgraph "RuntimeConfiguration System"
        direction TB
        RuntimeConfig["RuntimeConfiguration"]
        ConfigParams["Configuration Parameters"]
        RuntimeConfig -->|"contains"| ConfigParams
        
        subgraph "Parameter Categories"
            AudioParams["Audio Processing"]
            TTSParams["Text-to-Speech"]
            DTWParams["DTW Algorithm"]
            SafetyParams["Safety Checks"]
            PerfParams["Performance"]
            PathParams["External Tools"]
        end
        
        ConfigParams -->|"includes"| AudioParams
        ConfigParams -->|"includes"| TTSParams
        ConfigParams -->|"includes"| DTWParams
        ConfigParams -->|"includes"| SafetyParams
        ConfigParams -->|"includes"| PerfParams
        ConfigParams -->|"includes"| PathParams
    end
```

Sources: [aeneas/runtimeconfiguration.py:40-1003](), [docs/source/libtutorial.rst:242-250]()

## Key Concepts

### Parameter System

The `RuntimeConfiguration` class inherits from `Configuration` and provides a dictionary-like interface for accessing configuration parameters. Each parameter has a default value, which can be overridden by the user.

```mermaid
classDiagram
    class Configuration {
        +parameters: dict
        +config_string: str
        +__getitem__(key)
        +__setitem__(key, value)
    }
    
    class RuntimeConfiguration {
        +FIELDS: list
        +sample_rate
        +dtw_margin
        +tts
        +set_granularity(level)
        +set_tts(level)
    }
    
    Configuration <|-- RuntimeConfiguration
```

Sources: [aeneas/runtimeconfiguration.py:40-53](), [aeneas/runtimeconfiguration.py:1003-1019]()

### Granularity Levels

A key concept in aeneas is the ability to process text at different levels of granularity:

- **Level 1**: Paragraph level
- **Level 2**: Sentence level
- **Level 3**: Word level

The Runtime Configuration provides specific parameters for each granularity level, allowing fine-tuned processing at each level.

```mermaid
graph TD
    subgraph "Granularity Mapping"
        Granularity["Granularity Levels"]
        L1["Level 1: Paragraph"]
        L2["Level 2: Sentence"]
        L3["Level 3: Word"]
        
        Granularity --> L1
        Granularity --> L2
        Granularity --> L3
        
        L1 --> L1_DTW["DTW_MARGIN_L1: 60s"]
        L1 --> L1_MFCC_WIN["MFCC_WINDOW_LENGTH_L1: 0.100s"]
        L1 --> L1_MFCC_SHIFT["MFCC_WINDOW_SHIFT_L1: 0.040s"]
        
        L2 --> L2_DTW["DTW_MARGIN_L2: 30s"]
        L2 --> L2_MFCC_WIN["MFCC_WINDOW_LENGTH_L2: 0.050s"]
        L2 --> L2_MFCC_SHIFT["MFCC_WINDOW_SHIFT_L2: 0.020s"]
        
        L3 --> L3_DTW["DTW_MARGIN_L3: 10s"]
        L3 --> L3_MFCC_WIN["MFCC_WINDOW_LENGTH_L3: 0.020s"]
        L3 --> L3_MFCC_SHIFT["MFCC_WINDOW_SHIFT_L3: 0.005s"]
    end
```

Sources: [aeneas/runtimeconfiguration.py:478-507](), [aeneas/runtimeconfiguration.py:856-866]()

## Configuration Parameters

The Runtime Configuration system provides a wide range of parameters organized into several categories.

### Performance Optimization Parameters

These parameters control the use of C/C++ extensions for performance-critical operations.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `C_EXTENSIONS` | `True` | Enable/disable all C/C++ extensions |
| `CDTW` | `True` | Enable/disable C extension for DTW algorithm |
| `CMFCC` | `True` | Enable/disable C extension for MFCC extraction |
| `CEW` | `True` | Enable/disable C extension for eSpeak wrapper |
| `CFW` | `True` | Enable/disable C++ extension for Festival wrapper |

Sources: [aeneas/runtimeconfiguration.py:84-130](), [aeneas/diagnostics.py:195-243](), [docs/source/libtutorial.rst:151-182]()

### Audio Processing Parameters

These parameters control how audio is processed and how MFCCs (Mel-frequency cepstral coefficients) are extracted.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `FFMPEG_SAMPLE_RATE` | `16000` | Sample rate for audio processing (Hz) |
| `MFCC_FILTERS` | `40` | Number of MFCC filters |
| `MFCC_SIZE` | `13` | Number of MFCCs to extract |
| `MFCC_WINDOW_LENGTH` | `0.100` | MFCC window length (seconds) |
| `MFCC_WINDOW_SHIFT` | `0.040` | MFCC window shift (seconds) |
| `MFCC_MASK_NONSPEECH` | `False` | Mask out non-speech frames |

Sources: [aeneas/runtimeconfiguration.py:256-352](), [aeneas/runtimeconfiguration.py:942-956]()

### DTW Algorithm Parameters

These parameters control the Dynamic Time Warping algorithm used for alignment.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `DTW_ALGORITHM` | `stripe` | DTW algorithm type (`stripe` or `exact`) |
| `DTW_MARGIN` | `60.000` | Margin for the stripe algorithm (seconds) |
| `DTW_MARGIN_L1` | `60.000` | Margin for level 1 (paragraph) alignment |
| `DTW_MARGIN_L2` | `30.000` | Margin for level 2 (sentence) alignment |
| `DTW_MARGIN_L3` | `10.000` | Margin for level 3 (word) alignment |

Sources: [aeneas/runtimeconfiguration.py:190-243](), [aeneas/runtimeconfiguration.py:932-935]()

### Text-to-Speech Parameters

These parameters control the Text-to-Speech (TTS) engine used for synthesis.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `TTS` | `espeak` | TTS engine to use |
| `TTS_PATH` | `None` | Path to TTS executable or wrapper |
| `TTS_VOICE_CODE` | `None` | Voice code to use (overrides language default) |
| `TTS_CACHE` | `False` | Enable caching of synthesized audio |
| `TTS_L1`, `TTS_L2`, `TTS_L3` | `espeak` | TTS engines for each granularity level |

Sources: [aeneas/runtimeconfiguration.py:641-866](), [aeneas/runtimeconfiguration.py:982-993]()

### External Tools Configuration

These parameters specify paths and settings for external tools used by aeneas.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `FFMPEG_PATH` | `ffmpeg` | Path to ffmpeg executable |
| `FFPROBE_PATH` | `ffprobe` | Path to ffprobe executable |
| `TMP_PATH` | System default | Path for temporary files |
| `NUANCE_TTS_API_ID` | `None` | API ID for Nuance TTS |
| `NUANCE_TTS_API_KEY` | `None` | API Key for Nuance TTS |

Sources: [aeneas/runtimeconfiguration.py:245-274](), [aeneas/runtimeconfiguration.py:935-939](), [aeneas/runtimeconfiguration.py:971-980]()

### Safety and Limit Parameters

These parameters control safety checks and set limits on the size of inputs.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `SAFETY_CHECKS` | `True` | Enable/disable safety checks |
| `TASK_MAX_AUDIO_LENGTH` | `0` (disabled) | Maximum audio file length (seconds) |
| `TASK_MAX_TEXT_LENGTH` | `0` (disabled) | Maximum number of text fragments |
| `JOB_MAX_TASKS` | `0` (disabled) | Maximum number of tasks in a job |

Sources: [aeneas/runtimeconfiguration.py:587-626](), [aeneas/runtimeconfiguration.py:974-977]()

## Integration with System Components

The Runtime Configuration system is integrated with various components throughout the aeneas system.

```mermaid
graph TD
    RuntimeConfig["RuntimeConfiguration"]
    
    subgraph "Core Components"
        Task["Task"]
        ExecuteTask["ExecuteTask"]
        AudioProcessor["AudioProcessor"]
        TextProcessor["TextProcessor"]
        DTWAligner["DTWAligner"]
    end
    
    subgraph "TTS Wrappers"
        BaseTTSWrapper["BaseTTSWrapper"]
        ESpeakTTSWrapper["ESpeakTTSWrapper"]
        NuanceTTSWrapper["NuanceTTSWrapper"]
        AWSTTSWrapper["AWSTTSWrapper"]
    end
    
    subgraph "C Extensions"
        CDTW["CDTW"]
        CMFCC["CMFCC"]
        CEW["CEW"]
        CFW["CFW"]
    end
    
    RuntimeConfig -->|"configures"| Task
    RuntimeConfig -->|"controls"| ExecuteTask
    RuntimeConfig -->|"tunes"| AudioProcessor
    RuntimeConfig -->|"tunes"| TextProcessor
    RuntimeConfig -->|"tunes"| DTWAligner
    
    RuntimeConfig -->|"configures"| BaseTTSWrapper
    BaseTTSWrapper -->|"inherits config"| ESpeakTTSWrapper
    BaseTTSWrapper -->|"inherits config"| NuanceTTSWrapper
    BaseTTSWrapper -->|"inherits config"| AWSTTSWrapper
    
    RuntimeConfig -->|"enables/disables"| CDTW
    RuntimeConfig -->|"enables/disables"| CMFCC
    RuntimeConfig -->|"enables/disables"| CEW
    RuntimeConfig -->|"enables/disables"| CFW
```

Sources: [aeneas/runtimeconfiguration.py:84-166](), [aeneas/ttswrappers/nuancettswrapper.py:351-427](), [aeneas/ttswrappers/awsttswrapper.py:271-344]()

## Usage Examples

### Creating and Using a RuntimeConfiguration

A `RuntimeConfiguration` object can be created with default values or with a configuration string:

```python
# Create with default values
rconf = RuntimeConfiguration()

# Create with a configuration string
rconf = RuntimeConfiguration("tts=espeak|dtw_algorithm=stripe|mfcc_filters=40")

# Access a parameter
sample_rate = rconf.sample_rate  # 16000

# Set a parameter
rconf[RuntimeConfiguration.MFCC_WINDOW_LENGTH] = TimeValue("0.150")
```

Sources: [docs/source/libtutorial.rst:251-270]()

### Setting Granularity Levels

The Runtime Configuration provides methods to set parameters for specific granularity levels:

```python
# Set parameters for paragraph level (level 1)
rconf.set_granularity(level=1)
# This sets MFCC_WINDOW_LENGTH to 0.100s, MFCC_WINDOW_SHIFT to 0.040s

# Set parameters for word level (level 3)
rconf.set_granularity(level=3)
# This sets MFCC_WINDOW_LENGTH to 0.020s, MFCC_WINDOW_SHIFT to 0.005s
```

Sources: [aeneas/runtimeconfiguration.py:1096-1120](), [aeneas/tests/test_runtimeconfiguration.py:68-81]()

### Configuring TTS

Various TTS engines can be configured using the Runtime Configuration:

```python
# Use eSpeak as the TTS engine
rconf = RuntimeConfiguration("tts=espeak")

# Use AWS Polly with caching enabled
rconf = RuntimeConfiguration("tts=aws|tts_cache=True")

# Use Nuance TTS with API credentials
rconf = RuntimeConfiguration("tts=nuance|nuance_tts_api_id=YOUR_ID|nuance_tts_api_key=YOUR_KEY")
```

Sources: [aeneas/ttswrappers/nuancettswrapper.py:59-89](), [aeneas/ttswrappers/awsttswrapper.py:66-98]()

### Using with ExecuteTask

A `RuntimeConfiguration` object can be passed to `ExecuteTask` to control the alignment process:

```python
# Create a RuntimeConfiguration with custom parameters
rconf = RuntimeConfiguration()
rconf[RuntimeConfiguration.MFCC_WINDOW_LENGTH] = TimeValue("0.150")
rconf[RuntimeConfiguration.MFCC_WINDOW_SHIFT] = TimeValue("0.050")

# Pass to ExecuteTask
ExecuteTask(task, rconf=rconf).execute()
```

Sources: [docs/source/libtutorial.rst:253-269]()

## Performance Considerations

The Runtime Configuration system allows fine-tuning the performance of the alignment process through several key parameters:

1. **C Extensions**: Enabling C extensions (`C_EXTENSIONS`, `CDTW`, `CMFCC`, etc.) can significantly improve performance, especially for large audio files.

2. **DTW Algorithm**: The `DTW_ALGORITHM` parameter affects both performance and accuracy. The `stripe` algorithm (default) is faster but may be less accurate than the `exact` algorithm for some inputs.

3. **MFCC Parameters**: The `MFCC_WINDOW_LENGTH` and `MFCC_WINDOW_SHIFT` parameters affect the granularity of the alignment. Smaller values provide more precise alignment but require more processing time.

4. **TTS Caching**: Enabling `TTS_CACHE` can improve performance when processing many fragments with the same text, especially with network-based TTS engines.

Sources: [docs/source/libtutorial.rst:151-182](), [docs/source/libtutorial.rst:321-343]()

## Compatibility and Versioning

The Runtime Configuration system has evolved across different versions of aeneas, with new parameters added in various releases:

- Many core parameters were added in version 1.4.1
- Granularity-specific parameters were added in versions 1.5.0 and 1.7.0
- TTS-related parameters were added in versions 1.5.0 and 1.6.0

When using newer parameters, ensure your version of aeneas supports them.

Sources: [aeneas/runtimeconfiguration.py:60-70](), [aeneas/runtimeconfiguration.py:107-118](), [aeneas/runtimeconfiguration.py:230-241]()

## Diagnostics and Troubleshooting

The `Diagnostics` class can be used to check if your environment is properly configured, including whether C extensions are available:

```python
from aeneas.diagnostics import Diagnostics

# Check all components
errors, warnings, c_ext_warnings = Diagnostics.check_all()

# Check specific components
has_cdtw_error = Diagnostics.check_cdtw()
has_cmfcc_error = Diagnostics.check_cmfcc()
```

If C extensions are not available, the system will fall back to pure Python implementations, which are slower but functionally equivalent.

Sources: [aeneas/diagnostics.py:44-277]()

---

# Page: Alignment Algorithm

# Alignment Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)

</details>



This page describes the core alignment algorithm used in aeneas, the automatic audio-text synchronization system. The alignment algorithm is responsible for matching text fragments with their corresponding positions in an audio file, producing an accurate synchronization map. For details about specific audio processing techniques, see [Audio Processing](#3.2), and for text synthesis details, see [Text-to-Speech Integration](#4).

## Overview of the Alignment Process

The aeneas alignment algorithm employs a multi-step process to match text fragments with audio:

1. Extract acoustic features (MFCCs) from the original audio
2. Synthesize speech from the text using a TTS engine
3. Extract acoustic features from the synthesized speech
4. Align the two feature sets using Dynamic Time Warping (DTW)
5. Adjust the boundaries between text fragments using configurable algorithms

This approach allows aeneas to synchronize text with audio without requiring a full speech recognition system.

```mermaid
flowchart TD
    realAudio["Original Audio"] --> extractReal["Extract MFCCs"]
    text["Text Content"] --> tts["TTS Engine"]
    tts --> synthAudio["Synthesized Audio"]
    synthAudio --> extractSynth["Extract MFCCs"]
    extractReal --> dtw["DTW Alignment"]
    extractSynth --> dtw
    dtw --> boundaries["Raw Boundaries"]
    boundaries --> adjust["Boundary Adjustment"]
    adjust --> syncMap["Final Sync Map"]
```

Sources: [aeneas/executetask.py:135-183](), [aeneas/executetask.py:360-403]()

## Key Components of the Alignment Process

### MFCC Feature Extraction

The alignment process starts by extracting Mel-frequency cepstral coefficients (MFCCs) from both the original audio and the synthesized speech. MFCCs capture the perceptually relevant aspects of speech in a compact representation.

```mermaid
flowchart LR
    subgraph "MFCC Extraction"
        audio["Audio File"] --> af["AudioFile"]
        af --> afm["AudioFileMFCC"]
        afm --> spectrum["Spectrum Analysis"]
        spectrum --> melFilter["Mel Filter Bank"]
        melFilter --> dct["Discrete Cosine Transform"]
        dct --> mfcc["MFCC Matrix"]
    end
```

Sources: [aeneas/executetask.py:436-458]()

### Dynamic Time Warping Alignment

The core of the alignment algorithm is Dynamic Time Warping (DTW), which finds the optimal alignment between the two MFCC sequences. DTW handles variations in speech rate between the original audio and synthesized speech.

```mermaid
flowchart TD
    realMFCC["Real Audio MFCCs"] --> dtw["DTWAligner"]
    synthMFCC["Synthesized Audio MFCCs"] --> dtw
    synthAnchors["TTS Fragment Anchors"] --> boundaries
    dtw --> path["Compute Path Matrix"]
    path --> boundaries["Compute Boundaries"]
    boundaries --> indices["Boundary Indices"]
```

Sources: [aeneas/executetask.py:541-559]()

### Boundary Adjustment Algorithms

After obtaining the initial boundary points from DTW, aeneas offers several algorithms to refine these boundaries. These adjustments help improve the alignment quality by considering factors like speech rate, non-speech regions, and ensuring fragments have minimum durations.

```mermaid
flowchart TD
    indices["Boundary Indices"] --> aba["AdjustBoundaryAlgorithm"]
    aba --> algorithms["Adjustment Algorithms"]
    algorithms --> auto["AUTO: No adjustment"]
    algorithms --> percent["PERCENT: Set boundary at percent of nonspeech"]
    algorithms --> aftercurrent["AFTERCURRENT: Delay after current fragment"]
    algorithms --> beforenext["BEFORENEXT: Position before next fragment"]
    algorithms --> offset["OFFSET: Shift all boundaries"]
    algorithms --> rate["RATE: Adjust to meet rate constraint"]
    algorithms --> rateaggressive["RATEAGGRESSIVE: More aggressive rate adjustment"]
    aba --> syncFragments["SyncMapFragmentList"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:62-226](), [aeneas/adjustboundaryalgorithm.py:236-310]()

## Detailed Execution Flow

The alignment process is executed by the `ExecuteTask` class, which orchestrates the workflow from loading the input files to producing the final sync map. Below is the detailed execution flow:

```mermaid
sequenceDiagram
    participant ET as ExecuteTask
    participant AFMFCC as AudioFileMFCC
    participant S as Synthesizer
    participant DTW as DTWAligner
    participant ABA as AdjustBoundaryAlgorithm
    
    ET->>AFMFCC: extract_mfcc(audio_file)
    Note over ET,AFMFCC: Extract MFCCs from real audio
    ET->>AFMFCC: set_head_middle_tail()
    Note over ET,AFMFCC: Set processing boundaries
    ET->>S: synthesize(text_file)
    Note over ET,S: Generate synthesized speech with anchors
    ET->>AFMFCC: extract_mfcc(synthesized_audio)
    Note over ET,AFMFCC: Extract MFCCs from synthetic audio
    ET->>DTW: compute_boundaries(synth_anchors)
    Note over ET,DTW: Align using DTW and compute boundaries
    ET->>ABA: adjust(boundary_indices, parameters)
    Note over ET,ABA: Apply boundary adjustment algorithm
    ABA->>ET: return SyncMapFragmentList
    ET->>ET: create_sync_map(sync_root)
```

Sources: [aeneas/executetask.py:185-225](), [aeneas/executetask.py:360-403]()

## Multilevel Alignment

Aeneas supports hierarchical alignment for structured text (e.g., paragraphs containing sentences containing words). This is performed through a multi-level process, where each level is aligned with appropriate parameters:

```mermaid
flowchart TD
    task["Task"] --> isMulti{"Is Multilevel?"}
    isMulti -- "No" --> singleLevel["Single Level Task"]
    isMulti -- "Yes" --> multiLevel["Multi Level Task"]
    
    multiLevel --> level1["Level 1 (e.g., Paragraphs)"]
    level1 --> level2["Level 2 (e.g., Sentences)"]
    level2 --> level3["Level 3 (e.g., Words)"]
    
    level1 --> align1["Align with coarse parameters"]
    level2 --> align2["Align with medium parameters"]
    level3 --> align3["Align with fine parameters"]
    
    align1 --> constraint1["Constrains Level 2"]
    align2 --> constraint2["Constrains Level 3"]
    align3 --> syncMap["Final Hierarchical Sync Map"]
```

Sources: [aeneas/executetask.py:185-302](), [aeneas/executetask.py:303-358]()

## Boundary Adjustment Algorithms in Detail

The `AdjustBoundaryAlgorithm` class provides several methods to adjust the boundaries between text fragments:

1. **AUTO**: No adjustment, uses boundaries directly from DTW
2. **PERCENT**: Sets the boundary at a specified percentage within nonspeech intervals
3. **AFTERCURRENT**: Places the boundary a specified time after the current fragment ends
4. **BEFORENEXT**: Places the boundary a specified time before the next fragment begins
5. **OFFSET**: Applies a global offset to all boundaries
6. **RATE**: Adjusts boundaries to ensure fragments don't exceed a specified characters/second rate
7. **RATEAGGRESSIVE**: Similar to RATE but more aggressive in modifying boundaries

Each algorithm addresses different alignment challenges:

| Algorithm | Purpose | Best Used When |
|-----------|---------|----------------|
| AUTO | Default behavior, no special adjustment | DTW produces good results |
| PERCENT | Position boundaries within silence | Audio has clear pauses between fragments |
| AFTERCURRENT | Ensure fragments end cleanly | Need clear separation after fragments |
| BEFORENEXT | Ensure fragments start cleanly | Need clear introduction to fragments |
| OFFSET | Global timing adjustment | Systematic shift needed in timestamps |
| RATE | Prevent fragments from being too fast | Text reading speed is important |
| RATEAGGRESSIVE | Strongly enforce reading rate | Maximum reading speed is critical |

Sources: [aeneas/adjustboundaryalgorithm.py:64-225](), [aeneas/adjustboundaryalgorithm.py:294-310](), [aeneas/adjustboundaryalgorithm.py:474-632]()

## Special Processing for Edge Cases

The algorithm includes special processing for challenging cases:

### Zero-Length Fragment Handling

When adjacent fragments have the same boundary time (creating a zero-length fragment), the system can expand these fragments to ensure a minimum duration:

```mermaid
flowchart TD
    detect["Detect Zero-Length Fragments"] --> hasZero{"Has Zero Length?"}
    hasZero -- "Yes" --> expand["Expand to Minimum Duration"]
    hasZero -- "No" --> keep["Keep Original Boundaries"]
    expand --> redistribute["Redistribute Neighboring Fragments"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:407-435](), [aeneas/syncmap/fragmentlist.py:552-650]()

### Nonspeech Region Processing

The system can identify long nonspeech regions (silence) and adjust boundaries accordingly:

```mermaid
flowchart TD
    detect["Detect Nonspeech Intervals"] --> process{"Process Nonspeech?"}
    process -- "Yes" --> identify["Identify Long Silence"]
    identify --> adjust["Adjust Boundaries at Silence"]
    adjust --> option{"Nonspeech Option"}
    option -- "Keep" --> tag["Tag as NONSPEECH"]
    option -- "Remove" --> remove["Remove NONSPEECH Fragments"]
    process -- "No" --> keep["Keep Original Boundaries"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:437-454](), [aeneas/adjustboundaryalgorithm.py:455-469]()

## Key Classes and Implementation

The alignment algorithm is implemented through several key classes that work together:

```mermaid
classDiagram
    class ExecuteTask {
        +execute()
        -_execute_single_level_task()
        -_execute_multi_level_task()
        -_execute_level()
        -_execute_inner()
    }
    
    class DTWAligner {
        +compute_path()
        +compute_boundaries()
    }
    
    class AudioFileMFCC {
        +compute_mfcc()
        +set_head_middle_tail()
        +run_vad()
        +intervals()
    }
    
    class AdjustBoundaryAlgorithm {
        +adjust()
        +intervals_to_fragment_list()
        +append_fragment_list_to_sync_root()
        -_process_zero_length()
        -_process_long_nonspeech()
    }
    
    class SyncMapFragmentList {
        +add()
        +sort()
        +offset()
        +fix_zero_length_fragments()
        +has_zero_length_fragments()
    }
    
    class TimeInterval {
        +begin
        +end
        +length
        +has_zero_length
        +contains()
        +overlaps()
        +offset()
    }
    
    ExecuteTask -- DTWAligner: creates
    ExecuteTask -- AudioFileMFCC: creates
    ExecuteTask -- AdjustBoundaryAlgorithm: creates
    AdjustBoundaryAlgorithm -- SyncMapFragmentList: creates
    SyncMapFragmentList -- TimeInterval: contains
```

Sources: [aeneas/executetask.py:72-85](), [aeneas/adjustboundaryalgorithm.py:52-63](), [aeneas/exacttiming.py:153-170](), [aeneas/syncmap/fragmentlist.py:37-78]()

## Performance Considerations

The alignment algorithm has several parameters that affect performance and accuracy:

- **MFCC parameters**: Window size and filter count affect feature precision
- **DTW implementation**: C extension provides significant speed improvements
- **Boundary adjustment algorithms**: Different algorithms have different computational costs
- **Multi-level processing**: Hierarchical alignment adds processing time but improves accuracy for complex documents

For optimal performance on large documents, consider using:
- The C extensions for MFCC extraction and DTW
- Single-level alignment for simple documents
- Appropriate boundary adjustment algorithms (AUTO being fastest)

Sources: [aeneas/executetask.py:185-225](), [aeneas/executetask.py:436-458]()

---

# Page: Dynamic Time Warping

# Dynamic Time Warping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/dtw.py](aeneas/dtw.py)
- [aeneas/ffmpegwrapper.py](aeneas/ffmpegwrapper.py)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



This page documents the Dynamic Time Warping (DTW) algorithm implementation in the aeneas system, which is a core component of the audio-text synchronization process. DTW is used to align the audio features extracted from the real audio file with those from the synthesized text, enabling precise synchronization between text fragments and their corresponding positions in the audio.

For information about the broader alignment algorithm, see [Alignment Algorithm](#3), and for audio processing details, see [Audio Processing](#3.2).

## Overview

Dynamic Time Warping is a pattern matching algorithm that finds the optimal alignment between two time series by warping them non-linearly in the time dimension. In aeneas, DTW is used to match the audio patterns of real recorded speech with synthesized speech generated from text fragments.

```mermaid
flowchart LR
    subgraph "DTW Alignment Process"
        direction TB
        A["AudioFileMFCC (Real)"] --> MFCC1["MFCC Features"]
        B["AudioFileMFCC (Synth)"] --> MFCC2["MFCC Features"]
        MFCC1 --> DTW["DTWAligner"]
        MFCC2 --> DTW
        DTW --> Path["Minimum Cost Path"]
        Path --> Boundaries["Fragment Boundaries"]
    end
    
    Boundaries --> ABA["AdjustBoundaryAlgorithm"]
    ABA --> SM["SyncMap"]
```

Sources: [aeneas/dtw.py:103-296]()

## Implementation in aeneas

The DTW functionality in aeneas is implemented in the `aeneas.dtw` module with several classes that handle different aspects of the alignment process.

### DTW Classes

```mermaid
classDiagram
    class DTWAlgorithm {
        +EXACT: string
        +STRIPE: string
        +ALLOWED_VALUES: list
    }
    
    class DTWAligner {
        +real_wave_mfcc: AudioFileMFCC
        +synt_wave_mfcc: AudioFileMFCC
        +compute_accumulated_cost_matrix()
        +compute_path()
        +compute_boundaries(synt_anchors)
    }
    
    class DTWExact {
        -m1: MFCC matrix
        -m2: MFCC matrix
        +compute_accumulated_cost_matrix()
        +compute_path()
        -_compute_cost_matrix()
        -_compute_best_path()
    }
    
    class DTWStripe {
        -m1: MFCC matrix
        -m2: MFCC matrix
        -delta: int
        +compute_accumulated_cost_matrix()
        +compute_path()
        -_compute_cost_matrix()
        -_compute_best_path()
    }
    
    DTWAligner --> DTWAlgorithm: uses
    DTWAligner --> DTWExact: creates
    DTWAligner --> DTWStripe: creates
```

Sources: [aeneas/dtw.py:65-92](), [aeneas/dtw.py:103-364](), [aeneas/dtw.py:366-610](), [aeneas/dtw.py:613-738]()

### Key Components

1. **DTWAlgorithm** - An enumeration class that defines the supported DTW algorithms:
   - `EXACT`: Classical DTW algorithm with O(nm) time and space complexity
   - `STRIPE`: DTW algorithm restricted to a diagonal band (Sakoe-Chiba Band) with O(nd) complexity

2. **DTWAligner** - The main interface class for performing audio alignment:
   - Takes two `AudioFileMFCC` objects representing the real and synthesized audio
   - Provides methods to compute the alignment path and boundaries
   - Selects the appropriate algorithm based on configuration

3. **DTWExact** - Implements the full DTW algorithm that computes the entire cost matrix

4. **DTWStripe** - Implements a band-restricted DTW algorithm that only computes costs within a stripe around the diagonal

Sources: [aeneas/dtw.py:65-92](), [aeneas/dtw.py:103-159]()

## DTW Process Flow

The alignment process using DTW consists of several key steps:

```mermaid
sequenceDiagram
    participant User as "Caller (ExecuteTask)"
    participant Aligner as "DTWAligner"
    participant Algorithm as "DTWExact/DTWStripe"
    participant C as "C Extension (cdtw)"
    
    User->>Aligner: create(real_mfcc, synt_mfcc)
    User->>Aligner: compute_path()
    Aligner->>Aligner: _setup_dtw()
    
    alt C extensions enabled & available
        Aligner->>C: compute_best_path()
        C-->>Aligner: path
    else
        Aligner->>Algorithm: compute_path()
        Algorithm->>Algorithm: _compute_cost_matrix()
        Algorithm->>Algorithm: _compute_accumulated_cost_matrix()
        Algorithm->>Algorithm: _compute_best_path()
        Algorithm-->>Aligner: path
    end
    
    Aligner->>Aligner: translate indices
    Aligner-->>User: (real_indices, synt_indices)
    
    User->>Aligner: compute_boundaries(synt_anchors)
    Aligner->>Aligner: compute_path()
    Aligner->>Aligner: map anchor times to indices
    Aligner-->>User: boundary_indices
```

Sources: [aeneas/dtw.py:160-296](), [aeneas/dtw.py:422-468]()

### Initialization

1. A `DTWAligner` instance is created with MFCC features from both the real audio and the synthesized audio
2. The `_setup_dtw()` method selects the appropriate algorithm based on the runtime configuration and data characteristics

### Path Computation

1. The cost matrix is computed, measuring the similarity between MFCC frames
2. The accumulated cost matrix is calculated using dynamic programming
3. The optimal path is traced through the accumulated cost matrix
4. The resulting path is translated to actual frame indices

### Boundary Computation

1. Synthesized anchor times (beginnings of text fragments) are mapped to MFCC indices
2. The path is used to find corresponding positions in the real audio
3. Boundary indices are returned for use in creating the final sync map

Sources: [aeneas/dtw.py:226-296]()

## Technical Details

### Cost Matrix Computation

The cost matrix represents the dissimilarity between frames of the two MFCC representations. For each pair of frames (i, j), the algorithm:

1. Computes the dot product of the MFCC vectors
2. Normalizes by the L2 norms of the vectors
3. Subtracts from 1 to get a distance (1 - similarity)

```python
# Simplified representation of cost calculation
cost_matrix[i][j] = 1 - (mfcc1[:, i].dot(mfcc2[:, j]) / (norm2_1[i] * norm2_2[j]))
```

The `STRIPE` algorithm only computes this for frames within a band around the diagonal, significantly reducing computation.

Sources: [aeneas/dtw.py:470-502](), [aeneas/dtw.py:636-653]()

### Accumulated Cost Matrix

The accumulated cost matrix (ACM) is computed using dynamic programming:

```python
# For DTWExact (simplified)
acc_matrix[i][j] = cost_matrix[i][j] + min(
    acc_matrix[i-1][j],     # insertion
    acc_matrix[i][j-1],     # deletion
    acc_matrix[i-1][j-1]    # match
)
```

For `DTWStripe`, the calculation is similar but limited to the diagonal band.

Sources: [aeneas/dtw.py:504-535](), [aeneas/dtw.py:655-680]()

### Path Computation

The optimal path is computed by backtracking through the accumulated cost matrix:

1. Start at the bottom-right cell (end of both sequences)
2. At each step, move to the neighbor with the minimum accumulated cost
3. Continue until reaching the top-left cell (beginning of both sequences)
4. Reverse the path to get the alignment from start to end

Sources: [aeneas/dtw.py:564-610](), [aeneas/dtw.py:703-738]()

## Performance Optimization

The DTW algorithm is computationally intensive, especially for long audio files. To address this, aeneas implements several optimizations:

### C Extension

The most critical optimization is the C extension implementation `cdtw`, which provides:

1. Much faster computation of the cost matrix
2. Efficient calculation of the accumulated cost matrix
3. Quick path tracing

```mermaid
flowchart LR
    subgraph "Python Implementation"
        PyDTW["DTWAligner/DTWStripe/DTWExact"]
    end
    
    subgraph "C Extension"
        CDTW["aeneas.cdtw"]
    end
    
    PyDTW --> |"compute_acm_c_extension()"| CDTW
    PyDTW --> |"compute_path_c_extension()"| CDTW
    
    PyDTW --> |"fallback if C extension not available"| PyImpl["Pure Python Implementation"]
```

Sources: [aeneas/dtw.py:377-385](), [aeneas/dtw.py:422-429](), [docs/source/libtutorial.rst:149-196]()

### Stripe Algorithm

When the C extension is not available, the `STRIPE` algorithm provides significant performance benefits:

- Reduces time complexity from O(nm) to O(nd) where d is the stripe width
- Reduces space complexity proportionally
- Maintains accuracy for most alignment scenarios

The stripe width is controlled by the `dtw_margin` runtime configuration parameter.

Sources: [aeneas/dtw.py:78-88](), [aeneas/dtw.py:313-315]()

## Integration with aeneas

DTW is a critical component in the aeneas alignment pipeline. It bridges the audio processing and text processing subsystems:

```mermaid
flowchart TD
    subgraph "Input"
        Audio["Audio File"] --> FFmpeg["FFMPEGWrapper"]
        Text["Text File"] --> TextP["TextFile Parser"]
    end
    
    subgraph "Processing"
        FFmpeg --> AFMFCC["AudioFileMFCC"]
        AFMFCC --> |"real_wave_mfcc"| DTWAligner
        
        TextP --> |"text fragments"| TTS["TTS Engine"]
        TTS --> SynthAudio["Synthesized Audio"]
        SynthAudio --> |"synt_wave_mfcc"| DTWAligner
        
        DTWAligner --> |"compute_boundaries()"| Boundaries["Boundary Indices"]
        Boundaries --> ABA["AdjustBoundaryAlgorithm"]
    end
    
    subgraph "Output"
        ABA --> SyncMap["SyncMap"]
        SyncMap --> Formatter["Output Format Converter"]
    end
```

Sources: [aeneas/dtw.py:103-158](), [aeneas/dtw.py:226-296]()

## Configuration Options

The DTW algorithm can be configured through the runtime configuration:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `DTW_ALGORITHM` | Algorithm to use (`EXACT` or `STRIPE`) | `STRIPE` |
| `DTW_MARGIN` | Margin (in seconds) for the STRIPE algorithm | Varies |
| `MFCC_WINDOW_SHIFT` | Time shift between consecutive MFCC frames | 0.010 (10ms) |
| `C_EXTENSIONS` | Whether to use C extensions if available | True |

Sources: [aeneas/dtw.py:313-315](), [aeneas/dtw.py:322-327]()

## Best Practices

When using DTW alignment in aeneas:

1. Keep the C extensions enabled when possible for optimal performance
2. For long audio files, the `STRIPE` algorithm is recommended
3. If alignment quality is critical and performance is less important, the `EXACT` algorithm may provide better results
4. The quality of alignment depends heavily on the quality of the MFCC features and the synthesized audio

Sources: [aeneas/dtw.py:322-327](), [docs/source/libtutorial.rst:149-196]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/audiofile.py](aeneas/audiofile.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/tests/long_test_task_parameters.py](aeneas/tests/long_test_task_parameters.py)
- [aeneas/tests/res/audioformats/exact.5600.16000.wav](aeneas/tests/res/audioformats/exact.5600.16000.wav)
- [aeneas/tests/res/inputtext/exact.5600.16000.munparsed.xhtml](aeneas/tests/res/inputtext/exact.5600.16000.munparsed.xhtml)
- [aeneas/tests/test_audiofile.py](aeneas/tests/test_audiofile.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)
- [aeneas/tests/tool_test_read_audio.py](aeneas/tests/tool_test_read_audio.py)
- [aeneas/tools/read_audio.py](aeneas/tools/read_audio.py)

</details>



This page documents the audio processing components within the aeneas system. Audio processing is a fundamental step in the forced alignment workflow, converting raw audio files into feature representations that can be efficiently synchronized with text content.

The audio processing subsystem handles the loading, conversion, analysis, and feature extraction from audio files. These features (specifically MFCCs - Mel-frequency cepstral coefficients) serve as the basis for the alignment with text using Dynamic Time Warping (DTW) as described in [Dynamic Time Warping](#3.1).

## Audio File Representation

At the core of audio processing in aeneas is the `AudioFile` class, which provides a comprehensive interface for handling audio files of various formats.

```mermaid
classDiagram
    class AudioFile {
        +file_path: string
        +file_format: tuple
        +file_size: int
        +audio_length: TimeValue
        +audio_format: string
        +audio_sample_rate: int
        +audio_channels: int
        -__samples: numpy.ndarray
        +read_properties()
        +read_samples_from_file()
        +add_samples()
        +clear_data()
        +reverse()
        +trim()
        +write()
    }
```

The `AudioFile` class supports:

- Reading audio file properties (length, format, sample rate, channels)
- Converting audio to a standard format (PCM16 mono WAVE) using FFmpeg
- Loading audio samples into memory for processing
- Performing operations on audio data (append, reverse, trim)
- Writing processed audio data back to files

The internal audio representation uses a NumPy 1D array of `float64` values in the range [-1.0, 1.0], providing a normalized representation for further processing.

Sources: [aeneas/audiofile.py:84-734]()

## Audio Processing Workflow

The audio processing workflow in aeneas follows these key steps:

```mermaid
flowchart LR
    Input["Audio File"] --> LoadAudio["Load Audio File"]
    LoadAudio --> ReadProps["Read Properties"]
    ReadProps --> ConvertAudio["Convert to PCM16 Mono"]
    ConvertAudio --> Segment["Segment Audio\n(Head/Process/Tail)"]
    Segment --> ExtractMFCC["Extract MFCC Features"]
    ExtractMFCC --> VAD["Apply Voice Activity\nDetection (Optional)"]
    VAD --> Output["MFCC Features\nfor Alignment"]
```

The `ExecuteTask` class orchestrates this workflow, coordinating the loading, segmentation, and feature extraction steps within the task execution process.

Sources: [aeneas/executetask.py:405-458]()

## Audio Segmentation

Audio segmentation divides the audio file into three parts:

```mermaid
flowchart LR
    subgraph "Audio File"
        direction LR
        Head["Head"] --> Process["Process (Main Content)"] --> Tail["Tail"]
    end
    
    Head --> Labeled["Optional: Non-speech region\nbefore content"]
    Process --> Labeled2["Contains speech to be aligned"]
    Tail --> Labeled3["Optional: Non-speech region\nafter content"]
```

The segmentation can be:
- **Explicit**: Directly specified in the task configuration using `i_a_head`, `i_a_process`, and `i_a_tail` parameters
- **Automatic**: Detected using silence detection (SD) with parameters `head_min`, `head_max`, `tail_min`, and `tail_max`

This segmentation allows the system to focus alignment on the relevant speech content while correctly handling leading and trailing silence.

Sources: [aeneas/executetask.py:460-505]()

## MFCC Feature Extraction

MFCC (Mel-frequency cepstral coefficients) extraction is a critical step that transforms the raw audio waveform into features that represent the speech characteristics in a compact form suitable for alignment.

```mermaid
flowchart TB
    AudioFile["AudioFile"] --> AudioFileMFCC["AudioFileMFCC"]
    AudioFileMFCC --> LoadAudio["Load Audio Samples"]
    LoadAudio --> Framing["Frame Audio"]
    Framing --> Window["Apply Window Function"]
    Window --> FFT["Compute FFT"]
    FFT --> MelFilter["Apply Mel Filter Bank"]
    MelFilter --> LogEnergy["Compute Log Energy"]
    LogEnergy --> DCT["Apply DCT"]
    DCT --> MFCCs["MFCC Features Matrix"]
    
    AudioFileMFCC --> SetSegments["Set Head/Middle/Tail Segments"]
    AudioFileMFCC --> RunVAD["Run Voice Activity Detection"]
```

The `AudioFileMFCC` class extends `AudioFile` to provide MFCC extraction capabilities. The system uses configuration parameters to control the MFCC extraction process, including:
- Number of MFCC filters
- Sample window length
- Sample window shift
- Whether to apply voice activity detection

Sources: [aeneas/executetask.py:436-458]()

## Voice Activity Detection

Voice Activity Detection (VAD) is an optional step that masks non-speech regions in the audio, improving alignment accuracy by focusing on speech content:

```mermaid
flowchart LR
    MFCC["MFCC Matrix"] --> LogEnergy["Calculate Log Energy"]
    LogEnergy --> Threshold["Apply Energy Threshold"]
    Threshold --> MarkSpeech["Mark Speech/Non-speech Regions"]
    MarkSpeech --> ExtendRegions["Extend Speech Regions"]
    ExtendRegions --> MaskedMFCC["Masked MFCC Matrix"]
```

The VAD process is controlled by several parameters:
- `MFCC_MASK_LOG_ENERGY_THRESHOLD`: Energy threshold for speech detection
- `MFCC_MASK_MIN_NONSPEECH_LENGTH`: Minimum length for non-speech segments
- `MFCC_MASK_EXTEND_SPEECH_INTERVAL_BEFORE`: How much to extend speech intervals before
- `MFCC_MASK_EXTEND_SPEECH_INTERVAL_AFTER`: How much to extend speech intervals after

When enabled through the `mmn` parameter in runtime configuration, VAD helps eliminate alignment issues caused by background noise or silence.

Sources: [aeneas/executetask.py:449-458]()

## Time Representation

Accurate time representation is crucial for audio processing. The system uses two specialized classes:

```mermaid
classDiagram
    class TimeValue {
        +is_integer: bool
        +geq_multiple(other): TimeValue
        +__add__()
        +__sub__()
        +__mul__()
        +__div__()
    }
    
    class TimeInterval {
        +begin: TimeValue
        +end: TimeValue
        +length: TimeValue
        +has_zero_length: bool
        +contains(time_point): bool
        +inner_contains(time_point): bool
        +intersection(other): TimeInterval
        +overlaps(other): bool
        +offset(offset): TimeInterval
    }
    
    TimeValue <-- TimeInterval : uses
```

- `TimeValue`: A subclass of `Decimal` that represents time values with arbitrary precision
- `TimeInterval`: Represents a time interval with begin and end `TimeValue` points

These classes provide precise timing operations needed for accurate audio segmentation and alignment, supporting operations like interval intersection, overlap detection, and containment testing.

Sources: [aeneas/exacttiming.py:47-713]()

## Integration with Task Processing

The audio processing components are integrated into the task execution workflow through the `ExecuteTask` class:

```mermaid
flowchart TB
    subgraph "Task Execution Flow"
        Task["Task"] --> ExecuteTask["ExecuteTask"]
        ExecuteTask --> LoadAudio["Load Audio File"]
        LoadAudio --> ExtractMFCC["Extract MFCC"]
        ExtractMFCC --> ComputeHeadTail["Compute Head/Process/Tail"]
        ComputeHeadTail --> SetHeadTail["Set Audio Segments"]
        SetHeadTail --> SynthesizeText["Synthesize Text"]
        SynthesizeText --> ExtractSynthMFCC["Extract MFCC from Synthesized Audio"]
        ExtractSynthMFCC --> AlignWaves["Align Real and Synthesized Audio"]
        AlignWaves --> AdjustBoundaries["Adjust Boundaries"]
        AdjustBoundaries --> CreateSyncMap["Create Sync Map"]
    end
```

The audio processing steps are executed in a specific sequence:
1. Loading the audio file using `_load_audio_file()`
2. Extracting MFCCs using `_extract_mfcc()`
3. Computing head, process, and tail segments using `_compute_head_process_tail()`
4. Setting these segments in the audio representation
5. Processing the audio for alignment with text through the `_execute_inner()` method

Sources: [aeneas/executetask.py:403-457](), [aeneas/executetask.py:360-403]()

## Boundary Adjustment

After the initial alignment, boundary adjustments refine the synchronization points between text fragments based on audio characteristics:

```mermaid
flowchart LR
    DTW["DTW Alignment"] --> InitialBoundaries["Initial Fragment Boundaries"]
    InitialBoundaries --> ProcessZero["Process Zero-Length Fragments"]
    ProcessZero --> ProcessNonSpeech["Process Long Non-Speech Regions"]
    ProcessNonSpeech --> ApplyAlgorithm["Apply Boundary Adjustment Algorithm"]
    ApplyAlgorithm --> SmoothFragments["Smooth Fragment List"]
    
    subgraph "Boundary Adjustment Algorithms"
        AUTO["AUTO (No adjustment)"]
        AFTERCURRENT["AFTERCURRENT"]
        BEFORENEXT["BEFORENEXT"]
        OFFSET["OFFSET"]
        PERCENT["PERCENT"]
        RATE["RATE"]
        RATEAGGRESSIVE["RATEAGGRESSIVE"]
    end
```

The `AdjustBoundaryAlgorithm` class provides several algorithms to optimize boundary placement:

| Algorithm | Description |
|-----------|-------------|
| `AUTO` | No adjustment to boundaries |
| `AFTERCURRENT` | Place boundary after the current fragment by a specified time |
| `BEFORENEXT` | Place boundary before the next fragment by a specified time |
| `OFFSET` | Offset all boundaries by a specified value |
| `PERCENT` | Place boundary at a specified percentage point in non-speech intervals |
| `RATE` | Adjust boundaries to respect a maximum characters-per-second rate |
| `RATEAGGRESSIVE` | More aggressive rate-based adjustment |

These adjustments can significantly improve the perceived quality of the alignment by accounting for natural pauses and speech patterns.

Sources: [aeneas/adjustboundaryalgorithm.py:52-635]()

## Performance Considerations

Audio processing is one of the most computationally intensive parts of the alignment process. To optimize performance, aeneas provides several configuration options:

- Sample rate selection (higher rates increase accuracy but require more processing)
- MFCC parameter tuning (filters, window size)
- Optional C extensions for faster MFCC computation
- Memory pre-allocation for efficient audio sample handling
- VAD parameters to reduce processing of non-speech segments

For large audio files or resource-constrained environments, these settings can significantly impact processing time and memory usage.

Sources: [aeneas/audiofile.py:198-211](), [aeneas/executetask.py:449-458]()

## Relationship to Other Components

Audio processing interfaces with several other components in the aeneas system:

```mermaid
flowchart LR
    subgraph "Audio Processing"
        AudioFile["AudioFile"]
        AudioFileMFCC["AudioFileMFCC"]
        TimeValue["TimeValue"]
        TimeInterval["TimeInterval"]
    end
    
    subgraph "Task Management"
        Task["Task"]
        ExecuteTask["ExecuteTask"]
    end
    
    subgraph "Alignment"
        DTWAligner["DTW Aligner"]
        AdjustBoundary["AdjustBoundaryAlgorithm"]
    end
    
    subgraph "Text Processing"
        TextFile["TextFile"]
        TTS["TTS Engine"]
    end
    
    AudioFile --> AudioFileMFCC
    AudioFileMFCC --> DTWAligner
    Task --> ExecuteTask
    ExecuteTask --> AudioFileMFCC
    ExecuteTask --> TTS
    TTS --> DTWAligner
    DTWAligner --> AdjustBoundary
    TextFile --> TTS
    TimeValue --> TimeInterval
    TimeInterval --> AdjustBoundary
```

Audio processing serves as a bridge between raw audio input and the mathematical alignment algorithms, transforming audio data into a form that can be efficiently compared with synthesized text representations.

Sources: [aeneas/executetask.py:135-184]()

---

# Page: Text Synthesis and Processing

# Text Synthesis and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/ffprobewrapper.py](aeneas/ffprobewrapper.py)
- [aeneas/globalfunctions.py](aeneas/globalfunctions.py)
- [aeneas/sd.py](aeneas/sd.py)
- [aeneas/synthesizer.py](aeneas/synthesizer.py)
- [aeneas/tests/test_globalfunctions.py](aeneas/tests/test_globalfunctions.py)
- [aeneas/tests/test_textfile.py](aeneas/tests/test_textfile.py)
- [aeneas/textfile.py](aeneas/textfile.py)

</details>



This document describes how the aeneas system processes text files and synthesizes them into audio for alignment. The text synthesis and processing subsystem is responsible for parsing text files in various formats, organizing them into fragments, and converting these fragments to speech using Text-to-Speech (TTS) engines. This synthesized audio is then used in the alignment process to synchronize with the original audio file.

For information about how the audio files are processed, see [Audio Processing](#3.2). For details on how the alignment actually works, see [Dynamic Time Warping](#3.1).

## Text File Representation

The text processing subsystem centers around representing and managing text that will be aligned with audio.

### Core Components

```mermaid
classDiagram
    class TextFile {
        +file_path: string
        +file_format: TextFileFormat
        +parameters: dict
        +fragments_tree: Tree
        +add_fragment()
        +get_subtree()
        +read_from_list()
        +set_language()
    }
    
    class TextFileFormat {
        +PLAIN: string
        +PARSED: string
        +SUBTITLES: string
        +UNPARSED: string
        +MPLAIN: string
        +MUNPARSED: string
        +ALLOWED_VALUES: list
        +MULTILEVEL_VALUES: list
    }
    
    class TextFragment {
        +identifier: string
        +language: Language
        +lines: list
        +filtered_lines: list
        +text: string
        +filtered_text: string
    }
    
    class TextFilter {
        +apply_filter()
    }
    
    TextFilter <|-- TextFilterIgnoreRegex
    TextFilter <|-- TextFilterTransliterate
    
    TextFile o-- "many" TextFragment
    TextFile --> TextFileFormat
```

Sources: [aeneas/textfile.py:27-37](), [aeneas/textfile.py:48-238](), [aeneas/textfile.py:241-385](), [aeneas/textfile.py:387-853]()

### Text Fragment Structure

Text in aeneas is organized into a tree structure of fragments. The system can represent multi-level text (paragraphs, sentences, words) or flat text fragments.

```mermaid
graph TD
    subgraph "Tree Structure"
        Root["Root"] --- P1["Paragraph 1"]
        Root --- P2["Paragraph 2"]
        P1 --- S1["Sentence 1.1"]
        P1 --- S2["Sentence 1.2"]
        S1 --- W1["Word 1.1.1"]
        S1 --- W2["Word 1.1.2"]
        S1 --- W3["Word 1.1.3"]
        S2 --- W4["Word 1.2.1"]
        S2 --- W5["Word 1.2.2"]
        P2 --- S3["Sentence 2.1"]
        S3 --- W6["Word 2.1.1"]
        S3 --- W7["Word 2.1.2"]
    end
```

Each node in the tree is a `TextFragment` object that contains:
- A unique identifier
- Language information
- Text content (original and filtered)
- Metadata for processing

Sources: [aeneas/textfile.py:241-385](), [aeneas/textfile.py:455-474]()

## Text File Formats

The system supports various text file formats through the `TextFileFormat` enumeration:

| Format | Description | Structure |
|--------|-------------|-----------|
| PLAIN | One fragment per line | `Text of the first fragment` |
| PARSED | One fragment per line with ID | `f001\|Text of the first fragment` |
| SUBTITLES | Multi-line fragments separated by blank lines | `Fragment on two rows`<br>`because it is quite long` |
| UNPARSED | HTML/XHTML with fragments in marked elements | `<span class="ra" id="f001">Fragment text</span>` |
| MPLAIN | Multi-level: paragraphs, sentences, words | Paragraphs separated by blank lines |
| MUNPARSED | Multi-level HTML/XHTML | Fragments in nested elements with IDs |

### Format-Specific Parsing

The `TextFile` class contains specialized methods for parsing each format:

```mermaid
flowchart TD
    Input["Input Text File"] --> Format["Determine Format"]
    Format --> Plain["_read_plain()"]
    Format --> Parsed["_read_parsed()"]
    Format --> Subtitles["_read_subtitles()"]
    Format --> Unparsed["_read_unparsed()"]
    Format --> MPlain["_read_mplain()"]
    Format --> MUnparsed["_read_munparsed()"]
    
    Plain --> Tree["Text Fragment Tree"]
    Parsed --> Tree
    Subtitles --> Tree
    Unparsed --> Tree
    MPlain --> Tree
    MUnparsed --> Tree
```

Sources: [aeneas/textfile.py:53-236](), [aeneas/textfile.py:638-849]()

## Text Filtering

Before synthesis, text can be filtered to improve alignment quality:

```mermaid
flowchart LR
    Original["Original Text"] --> Filter["Text Filter"]
    Filter --> Filtered["Filtered Text"]
    
    subgraph "Filter Types"
        RegexFilter["TextFilterIgnoreRegex"]
        TransFilter["TextFilterTransliterate"] 
    end
    
    Filter --- RegexFilter
    Filter --- TransFilter
```

Filtering operations include:
- Removing unwanted patterns with regex (stage directions, annotations)
- Transliterating characters from one script to another
- Normalizing text for better TTS engine performance

Sources: [aeneas/textfile.py:29-33](), [aeneas/tests/test_textfile.py:486-562]()

## Text Synthesis Process

The text synthesis process converts the processed text fragments into audio using one of several TTS engines.

### Synthesizer Component

```mermaid
classDiagram
    class Synthesizer {
        +tts_engine: BaseTTSWrapper
        +synthesize()
        +clear_cache()
        +output_audio_format: tuple
        -_select_tts_engine()
    }
    
    class BaseTTSWrapper {
        +synthesize_multiple()
        +clear_cache()
    }
    
    BaseTTSWrapper <|-- ESPEAKTTSWrapper
    BaseTTSWrapper <|-- ESPEAKNGTTSWrapper
    BaseTTSWrapper <|-- FESTIVALTTSWrapper
    BaseTTSWrapper <|-- MacOSTTSWrapper
    BaseTTSWrapper <|-- AWSTTSWrapper
    BaseTTSWrapper <|-- NuanceTTSWrapper
    BaseTTSWrapper <|-- CustomTTSWrapper
    
    Synthesizer --> BaseTTSWrapper
```

Sources: [aeneas/synthesizer.py:25-33](), [aeneas/synthesizer.py:49-222]()

### TTS Engine Selection

The `Synthesizer` class selects a TTS engine based on the runtime configuration:

```mermaid
flowchart TD
    Start["Start Synthesizer"] --> CheckConfig["Check TTS Configuration"]
    
    CheckConfig --> IsCustom{"Is custom TTS?"}
    IsCustom -->|Yes| LoadCustom["Load custom TTS module"]
    
    CheckConfig --> IsAWS{"Is AWS?"}
    IsAWS -->|Yes| LoadAWS["Initialize AWS TTS wrapper"]
    
    CheckConfig --> IsNuance{"Is Nuance?"}
    IsNuance -->|Yes| LoadNuance["Initialize Nuance TTS wrapper"]
    
    CheckConfig --> IsESpeakNG{"Is eSpeak-NG?"}
    IsESpeakNG -->|Yes| LoadESpeakNG["Initialize eSpeak-NG wrapper"]
    
    CheckConfig --> IsFestival{"Is Festival?"}
    IsFestival -->|Yes| LoadFestival["Initialize Festival wrapper"]
    
    CheckConfig --> IsMacOS{"Is MacOS?"}
    IsMacOS -->|Yes| LoadMacOS["Initialize MacOS TTS wrapper"]
    
    CheckConfig -->|Default| LoadESpeak["Initialize eSpeak wrapper"]
    
    LoadCustom --> End["Return TTS Engine"]
    LoadAWS --> End
    LoadNuance --> End
    LoadESpeakNG --> End
    LoadFestival --> End
    LoadMacOS --> End
    LoadESpeak --> End
```

Sources: [aeneas/synthesizer.py:98-150]()

### Synthesis Process

The synthesis process involves:

1. Breaking text into fragments
2. Converting fragments to speech using the selected TTS engine
3. Assembling timing information (anchors)
4. Producing a single audio file with all synthesized fragments

```mermaid
sequenceDiagram
    participant Client
    participant Synthesizer
    participant TTSEngine
    participant AudioFile
    
    Client->>Synthesizer: synthesize(text_file, audio_file_path)
    Synthesizer->>TTSEngine: synthesize_multiple(text_file)
    
    loop For each fragment
        TTSEngine->>TTSEngine: Convert text to speech
        TTSEngine->>TTSEngine: Record timing information
    end
    
    TTSEngine->>AudioFile: Write synthesized audio
    TTSEngine->>Synthesizer: Return anchors, total_time, num_chars
    Synthesizer->>Client: Return result
```

Sources: [aeneas/synthesizer.py:174-222](), [aeneas/sd.py:245-251]()

## Integration with Alignment

The text synthesis subsystem integrates with the overall alignment process by providing synthesized audio that can be compared with the original audio file.

```mermaid
flowchart TD
    TextFile["TextFile"] --> Synthesizer["Synthesizer"]
    Synthesizer --> SynthAudio["Synthesized Audio"]
    SynthAudio --> MFCC["MFCC Extraction"]
    MFCC --> DTW["DTW Alignment"]
    
    AudioFile["Original Audio File"] --> AudioMFCC["MFCC Extraction"]
    AudioMFCC --> DTW
    
    DTW --> SyncMap["Synchronized Map"]
```

Key integration points:
- The synthesized audio contains timing information (anchors) for each text fragment
- These anchors help establish the initial alignment hypothesis
- The DTW algorithm refines this alignment by comparing the MFCC features
- The final sync map associates text fragments with timestamps in the original audio

Sources: [aeneas/sd.py:82-101](), [aeneas/sd.py:240-256]()

## Special Handling for Different Languages

Each text fragment can have a language property, which affects:
- The TTS engine selection and configuration
- Voice and pronunciation rules
- Specific processing for better alignment

```mermaid
flowchart TD
    TextFragment["TextFragment"] --> Language["Language"]
    Language --> TTSConfig["TTS Engine Configuration"]
    TTSConfig --> Voice["Select Voice"]
    TTSConfig --> PronunciationRules["Apply Pronunciation Rules"]
    TTSConfig --> SpeechRate["Set Speech Rate"]
```

Sources: [aeneas/textfile.py:598-607]()

## Example Text Processing Flow

To illustrate how text processing and synthesis work in practice, here's an end-to-end example:

```mermaid
flowchart TD
    InputFile["Input Text File"] --> ReadFile["Read File Contents"]
    ReadFile --> ParseFormat["Parse Based on Format"]
    ParseFormat --> FragmentTree["Create Fragment Tree"]
    FragmentTree --> SetLanguage["Set Language for Fragments"]
    SetLanguage --> FilterText["Apply Text Filters"]
    FilterText --> Synthesize["Synthesize to Audio"]
    Synthesize --> ExtractAnchors["Extract Timing Anchors"]
    
    subgraph "Synthesis Process"
        SelectTTS["Select TTS Engine"]
        ProcessFragments["Process Each Fragment"]
        GenerateAudio["Generate Audio Files"]
        CombineAudio["Combine into Single Audio"]
        RecordTimings["Record Fragment Timings"]
    end
    
    Synthesize --> SelectTTS
    SelectTTS --> ProcessFragments
    ProcessFragments --> GenerateAudio
    GenerateAudio --> CombineAudio
    ProcessFragments --> RecordTimings
    
    ExtractAnchors --> AlignWithRealAudio["Align with Real Audio"]
```

Sources: [aeneas/textfile.py:638-666](), [aeneas/synthesizer.py:174-222]()

## Summary

The text synthesis and processing subsystem in aeneas performs several critical functions:

1. **Text Representation**: It provides flexible structures for representing text at various levels of granularity (words, sentences, paragraphs).

2. **Format Support**: It handles multiple text formats, from simple plain text to complex HTML with markup.

3. **Text Filtering**: It offers mechanisms to filter and transform text for optimal processing.

4. **Synthesis**: It converts text to speech using various TTS engines, generating audio with precise timing information.

5. **Integration**: It produces synthesized audio that serves as a reference for aligning original audio with text.

This subsystem is essential to the overall alignment process, providing the synthetic audio baseline against which real audio is aligned using Dynamic Time Warping.

---

# Page: Boundary Adjustment

# Boundary Adjustment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/adjustboundaryalgorithm.py](aeneas/adjustboundaryalgorithm.py)
- [aeneas/exacttiming.py](aeneas/exacttiming.py)
- [aeneas/executetask.py](aeneas/executetask.py)
- [aeneas/syncmap/__init__.py](aeneas/syncmap/__init__.py)
- [aeneas/syncmap/fragment.py](aeneas/syncmap/fragment.py)
- [aeneas/syncmap/fragmentlist.py](aeneas/syncmap/fragmentlist.py)
- [aeneas/tests/test_exacttiming.py](aeneas/tests/test_exacttiming.py)
- [aeneas/tests/test_syncmap.py](aeneas/tests/test_syncmap.py)
- [aeneas/tests/test_syncmap_all.py](aeneas/tests/test_syncmap_all.py)
- [aeneas/tests/test_syncmapfragmentlist.py](aeneas/tests/test_syncmapfragmentlist.py)
- [aeneas/tests/test_task.py](aeneas/tests/test_task.py)

</details>



Boundary Adjustment is a crucial component in the aeneas audio-text synchronization pipeline that refines the boundaries between text fragments after the initial alignment has been established. It provides mechanisms to adjust the timestamps where one text fragment ends and another begins, optimizing synchronization quality based on various criteria including speech detection, character rates, and timing preferences.

For information about the overall alignment process, see [Alignment Algorithm](#3), and for specifics on the Dynamic Time Warping algorithm, see [Dynamic Time Warping](#3.1).

## Purpose and Key Features

The Boundary Adjustment system provides algorithms to:

1. Refine synchronization boundaries according to different strategies
2. Handle non-speech intervals between fragments
3. Eliminate fragments with zero length
4. Optimize speaking rates (characters per second)
5. Apply various offset and percentage-based adjustments

Sources: [aeneas/adjustboundaryalgorithm.py:26-33](), [aeneas/adjustboundaryalgorithm.py:53-61]()

## Position in the Alignment Process

Boundary adjustment is applied as the final step in the alignment process, after the Dynamic Time Warping (DTW) algorithm has produced the initial boundaries.

### Process Flow Diagram

```mermaid
flowchart TD
    subgraph "Alignment Process"
        direction TB
        MFCC["Extract MFCC Features"] --> DTW["Dynamic Time Warping"]
        DTW --> Raw["Raw Boundary Indices"]
        Raw --> ABA["Adjust Boundary Algorithm"]
        ABA --> Final["Final Sync Map"]
    end

    subgraph "Boundary Adjustment Process"
        direction TB
        Adjust["adjust() method"] --> ZeroLength["Process zero-length fragments"]
        ZeroLength --> Nonspeech["Process long nonspeech intervals"]
        Nonspeech --> ApplyAlgo["Apply selected algorithm"]
        ApplyAlgo --> Smooth["Smooth fragment list"]
    end

    Raw -.-> Adjust
    ABA -.-> Adjust
```

Sources: [aeneas/executetask.py:561-588](), [aeneas/adjustboundaryalgorithm.py:236-311]()

## Available Adjustment Algorithms

The `AdjustBoundaryAlgorithm` class implements several strategies to refine the boundaries between text fragments. Each strategy is designed for specific needs and audio characteristics:

| Algorithm | Description | Use Case |
|-----------|-------------|----------|
| `AUTO` | No adjustment, keep original time intervals | When initial alignment is sufficient |
| `AFTERCURRENT` | Set boundary at a fixed time after the current fragment end | When you want a consistent gap after fragments |
| `BEFORENEXT` | Set boundary before the beginning of the next fragment | When you want a consistent preparation time before fragments |
| `OFFSET` | Shift all boundaries by a fixed value (positive or negative) | When all timestamps need a uniform shift |
| `PERCENT` | Set boundary at a specified percentage within nonspeech intervals | For proportional distribution of silence |
| `RATE` | Adjust boundaries to respect a maximum characters/second rate | To prevent speaking rates that are too fast |
| `RATEAGGRESSIVE` | Like RATE but more aggressively adjusts boundaries | For stricter speaking rate control |

Sources: [aeneas/adjustboundaryalgorithm.py:64-226]()

### Visual Representation of Adjustment Algorithms

```mermaid
flowchart LR
    subgraph "AUTO"
        direction TB
        AUTO_F1["Fragment 1"] --- AUTO_F2["Fragment 2"]
        AUTO_F1 --> AUTO_B["Boundary"]
        AUTO_F2 --> AUTO_B
    end

    subgraph "AFTERCURRENT"
        direction TB
        AC_F1["Fragment 1"] --- AC_GAP["Fixed Gap"] --- AC_F2["Fragment 2"]
        AC_F1 --> AC_B["Boundary"]
        AC_B --> AC_GAP
    end

    subgraph "BEFORENEXT"
        direction TB
        BN_F1["Fragment 1"] --- BN_GAP["Fixed Gap"] --- BN_F2["Fragment 2"]
        BN_GAP --> BN_B["Boundary"]
        BN_B --> BN_F2
    end

    subgraph "PERCENT"
        direction TB
        P_F1["Fragment 1"] --- P_NS["Nonspeech"] --- P_F2["Fragment 2"]
        P_NS --> P_B["Boundary at X%"]
        P_B --> P_NS
    end

    subgraph "RATE"
        direction TB
        R_F1["Fragment 1\nAdjusted to maintain\ncharacter rate"] --- R_F2["Fragment 2"]
        R_F1 --> R_B["Boundary"]
        R_B --> R_F2
    end
```

Sources: [aeneas/adjustboundaryalgorithm.py:474-547]()

## Core Components and Their Relationships

The boundary adjustment functionality involves several interconnected components:

```mermaid
classDiagram
    class AdjustBoundaryAlgorithm {
        +ALLOWED_VALUES
        +adjust()
        +intervals_to_fragment_list()
        +append_fragment_list_to_sync_root()
        -_process_zero_length()
        -_process_long_nonspeech()
        -_smooth_fragment_list()
        -_adjust_auto()
        -_adjust_aftercurrent()
        -_adjust_beforenext()
        -_adjust_offset()
        -_adjust_percent()
        -_adjust_rate()
        -_adjust_rate_aggressive()
    }
    
    class ExecuteTask {
        -_adjust_boundaries()
    }
    
    class SyncMapFragmentList {
        +fragments
        +add()
        +sort()
        +fix_zero_length_fragments()
        +fragments_ending_inside_nonspeech_intervals()
        +inject_long_nonspeech_fragments()
        +move_transition_point()
    }
    
    class SyncMapFragment {
        +text_fragment
        +interval
        +fragment_type
        +begin
        +end
        +rate
    }
    
    class TimeInterval {
        +begin
        +end
        +length
        +offset()
        +contains()
        +percent_value()
    }
    
    class TimeValue {
        +is_integer
        +geq_multiple()
    }
    
    ExecuteTask --> AdjustBoundaryAlgorithm : uses
    AdjustBoundaryAlgorithm --> SyncMapFragmentList : manages
    SyncMapFragmentList --> SyncMapFragment : contains
    SyncMapFragment --> TimeInterval : has
    TimeInterval --> TimeValue : uses for begin/end
```

Sources: [aeneas/adjustboundaryalgorithm.py:52-62](), [aeneas/syncmap/fragment.py:33-64](), [aeneas/exacttiming.py:47-152](), [aeneas/exacttiming.py:153-213](), [aeneas/syncmap/fragmentlist.py:37-81]()

## Detailed Process Flow

The boundary adjustment process follows a well-defined sequence of operations:

1. **Initial Setup**:
   - `ExecuteTask._adjust_boundaries()` calls `AdjustBoundaryAlgorithm.adjust()`
   - Boundary indices from DTW are converted to time values and fragments

2. **Zero-Length Processing**:
   - If enabled, fragments with zero length are expanded to a minimum duration
   - Implemented in `_process_zero_length()` method

3. **Nonspeech Processing**:
   - If enabled, long nonspeech intervals are identified and processed
   - Can add special NONSPEECH fragments or adjust boundaries at nonspeech sections
   - Implemented in `_process_long_nonspeech()` method

4. **Algorithm Application**:
   - The selected adjustment algorithm is applied to all fragments
   - Each algorithm (`AUTO`, `AFTERCURRENT`, etc.) is implemented in a dedicated method

5. **Final Smoothing**:
   - Remove NONSPEECH fragments if requested
   - Ensure HEAD begins at time 0 and TAIL ends at audio file length
   - Implemented in `_smooth_fragment_list()` method

Sources: [aeneas/executetask.py:561-588](), [aeneas/adjustboundaryalgorithm.py:236-311]()

### Detailed Adjustment Algorithm Flow

```mermaid
flowchart TD
    Start["adjust()"] --> Convert["Convert boundary indices\nto fragment list"]
    Convert --> ZeroCheck{"nozero\nenabled?"}
    ZeroCheck -- Yes --> ZeroProc["Process zero-length fragments"]
    ZeroCheck -- No --> NSCheck
    ZeroProc --> NSCheck{"nonspeech\nmin defined?"}
    NSCheck -- Yes --> NSProc["Process long nonspeech intervals"]
    NSCheck -- No --> AlgoSelect
    NSProc --> AlgoSelect["Select algorithm"]
    
    AlgoSelect --> AUTO["AUTO\n(No adjustment)"]
    AlgoSelect --> AFTERCURRENT["AFTERCURRENT\n(Fixed delay after)"]
    AlgoSelect --> BEFORENEXT["BEFORENEXT\n(Fixed time before)"]
    AlgoSelect --> OFFSET["OFFSET\n(Shift by value)"]
    AlgoSelect --> PERCENT["PERCENT\n(Set at % of nonspeech)"]
    AlgoSelect --> RATE["RATE\n(Respect char/sec)"]
    AlgoSelect --> RATEAGG["RATEAGGRESSIVE\n(Strictly respect char/sec)"]
    
    AUTO --> Smooth["Smooth fragment list"]
    AFTERCURRENT --> Smooth
    BEFORENEXT --> Smooth
    OFFSET --> Smooth
    PERCENT --> Smooth
    RATE --> Smooth
    RATEAGG --> Smooth
    
    Smooth --> End["Return adjusted fragments"]
```

Sources: [aeneas/adjustboundaryalgorithm.py:236-311](), [aeneas/adjustboundaryalgorithm.py:407-633]()

## Algorithm Implementation Details

### Zero-Length Fragment Processing

Zero-length fragments (where begin equals end time) can be problematic for synchronization. The `_process_zero_length()` method expands these fragments to have a minimum duration:

```python
# Pseudo-code summary of zero-length processing
if nozero is True:
    duration = configuration.ABA_NO_ZERO_DURATION
    if not allow_arbitrary_shift:
        duration = round_to_multiple_of_mws(duration)
    for fragment in fragments[1:-1]:  # Skip HEAD and TAIL
        if fragment.has_zero_length:
            expand_to_duration(fragment, duration)
```

Sources: [aeneas/adjustboundaryalgorithm.py:407-436]()

### Long Nonspeech Interval Processing

The system can detect long nonspeech intervals and adjust boundaries accordingly. The `_process_long_nonspeech()` method handles this:

```python
# Pseudo-code summary of nonspeech processing
if nonspeech_min is not None:
    # Get nonspeech intervals longer than minimum
    long_nonspeech_intervals = get_intervals_longer_than(nonspeech_min)
    
    # Find fragments ending inside nonspeech intervals
    pairs = find_fragments_ending_in_nonspeech(long_nonspeech_intervals)
    
    # Inject nonspeech fragments or adjust boundaries
    inject_nonspeech_fragments(pairs, nonspeech_string)
```

Sources: [aeneas/adjustboundaryalgorithm.py:437-469]()

### Specialized Adjustment Methods

Each adjustment algorithm has its own implementation method:

1. **AUTO** (`_adjust_auto`): Makes no changes (identity function)
2. **OFFSET** (`_adjust_offset`): Applies a uniform time shift to all fragments
3. **PERCENT** (`_adjust_percent`): Sets boundaries at a percentage point within nonspeech intervals
4. **AFTERCURRENT** (`_adjust_aftercurrent`): Sets boundaries a fixed time after the current fragment
5. **BEFORENEXT** (`_adjust_beforenext`): Sets boundaries a fixed time before the next fragment
6. **RATE** (`_adjust_rate`): Adjusts boundaries to maintain a maximum character rate
7. **RATEAGGRESSIVE** (`_adjust_rate_aggressive`): More aggressively adjusts for character rate

Sources: [aeneas/adjustboundaryalgorithm.py:474-546]()

## Configuration and Usage

Boundary adjustment is configured via the task configuration parameters. The key parameters are:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `aba_algorithm` | The adjustment algorithm to use | `"auto"` |
| `aba_aftercurrent_value` | Time value for AFTERCURRENT | `0.200` seconds |
| `aba_beforenext_value` | Time value for BEFORENEXT | `0.200` seconds |
| `aba_offset_value` | Time value for OFFSET | `0.200` seconds |
| `aba_percent_value` | Percentage value for PERCENT | `50` (%) |
| `aba_rate_value` | Maximum character rate for RATE | `14.0` chars/sec |
| `aba_no_zero` | Whether to expand zero-length fragments | `True` |
| `aba_nonspeech_min` | Minimum length to consider nonspeech | `0.500` seconds |
| `aba_nonspeech_string` | Text for nonspeech fragments | `"[NONSPEECH]"` |

Sources: [aeneas/executetask.py:571-577]()

### Usage in Task Execution

The boundary adjustment is automatically applied during task execution:

```python
# Pseudo-code showing where boundary adjustment occurs
def execute_task():
    # ... earlier processing steps ...
    
    # Extract MFCCs from audio
    real_wave_mfcc = extract_mfcc(audio_file)
    
    # Synthesize text and extract MFCCs
    synt_wave_mfcc = synthesize_and_extract_mfcc(text_file)
    
    # Align with DTW to get boundary indices
    boundary_indices = align_waves(real_wave_mfcc, synt_wave_mfcc)
    
    # Apply boundary adjustment (this is where ABA is used)
    adjust_boundaries(boundary_indices, text_file, real_wave_mfcc)
    
    # Create final sync map
    create_sync_map()
```

Sources: [aeneas/executetask.py:135-184](), [aeneas/executetask.py:360-403]()

## Performance Considerations

- Boundary adjustment is relatively lightweight compared to MFCC extraction and DTW alignment
- The most computationally intensive adjustment methods are RATE and RATEAGGRESSIVE, as they may require multiple passes
- Processing long nonspeech intervals adds extra fragments that must later be removed or managed
- Zero-length processing may add small durations that accumulate, potentially affecting the overall synchronization length

Sources: [aeneas/adjustboundaryalgorithm.py:407-546]()

## Summary

The Boundary Adjustment system is the final refinement step in the aeneas synchronization pipeline. It takes the raw alignment from the DTW algorithm and applies various adjustments to improve the synchronization quality. It offers multiple adjustment strategies to handle different synchronization needs and audio characteristics, from simple time shifts to complex rate-based adjustments.

The system is highly configurable through task parameters, allowing users to select the most appropriate adjustment method for their specific audio-text synchronization task. The resulting boundaries determine the final timestamps in the output synchronization map that links text fragments to their corresponding audio intervals.

---

# Page: Text-to-Speech Integration

# Text-to-Speech Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/ffprobewrapper.py](aeneas/ffprobewrapper.py)
- [aeneas/language.py](aeneas/language.py)
- [aeneas/sd.py](aeneas/sd.py)
- [aeneas/synthesizer.py](aeneas/synthesizer.py)
- [aeneas/ttswrappers/basettswrapper.py](aeneas/ttswrappers/basettswrapper.py)
- [aeneas/ttswrappers/espeakngttswrapper.py](aeneas/ttswrappers/espeakngttswrapper.py)
- [aeneas/ttswrappers/espeakttswrapper.py](aeneas/ttswrappers/espeakttswrapper.py)
- [aeneas/ttswrappers/festivalttswrapper.py](aeneas/ttswrappers/festivalttswrapper.py)

</details>



This page documents the Text-to-Speech (TTS) integration within the aeneas system. The TTS system is responsible for synthesizing text fragments into audio, which is a critical part of the alignment process. For information on the specific TTS engines like eSpeak and Festival, see [eSpeak and Festival](#4.1). For cloud-based TTS services, see [Cloud TTS Services](#4.2).

## 1. Overview

The aeneas library uses Text-to-Speech engines to convert text fragments into audio files, which are then aligned with the original audio using Dynamic Time Warping. The TTS system is designed with a modular architecture that allows for multiple TTS engines to be used interchangeably, supporting different languages and platforms.

```mermaid
flowchart TB
    Fragments["Text Fragments"]
    TTS["TTS System"]
    Audio["Synthesized Audio"]
    MFCC["MFCC Extraction"]
    DTW["DTW Alignment"]
    SyncMap["Synchronization Map"]
    
    Fragments --> TTS
    TTS --> Audio
    Audio --> MFCC
    MFCC --> DTW
    DTW --> SyncMap
```

Sources: [aeneas/synthesizer.py:174-216](). [aeneas/ttswrappers/basettswrapper.py:380-409]()

## 2. TTS System Architecture

The TTS system is built around a core abstraction layer that allows plugging in different TTS engines. The `Synthesizer` class acts as a factory that creates the appropriate TTS wrapper based on configuration settings.

```mermaid
classDiagram
    class Synthesizer {
        +tts_engine: BaseTTSWrapper
        +synthesize(text_file, audio_file_path)
        +clear_cache()
        +output_audio_format()
    }
    
    class BaseTTSWrapper {
        <<abstract>>
        +synthesize_multiple(text_file, output_file_path)
        +clear_cache()
        +_language_to_voice_code(language)
        #_synthesize_multiple_python()
        #_synthesize_multiple_c_extension()
        #_synthesize_multiple_subprocess()
    }
    
    class TTSCache {
        +cache: dict
        +add(fragment_info, file_info)
        +get(fragment_info)
        +clear()
    }
    
    class ESPEAKTTSWrapper {
        +HAS_C_EXTENSION_CALL: True
        +HAS_SUBPROCESS_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class FESTIVALTTSWrapper {
        +HAS_C_EXTENSION_CALL: True
        +HAS_SUBPROCESS_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class AWSTTSWrapper {
        +HAS_PYTHON_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class MacOSTTSWrapper {
        +HAS_SUBPROCESS_CALL: True
        +OUTPUT_AUDIO_FORMAT
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class CustomTTSWrapper {
        +HAS_SUBPROCESS_CALL: True
    }
    
    Synthesizer --> BaseTTSWrapper
    BaseTTSWrapper <|-- ESPEAKTTSWrapper
    BaseTTSWrapper <|-- FESTIVALTTSWrapper
    BaseTTSWrapper <|-- AWSTTSWrapper
    BaseTTSWrapper <|-- MacOSTTSWrapper
    BaseTTSWrapper <|-- CustomTTSWrapper
    BaseTTSWrapper --> TTSCache
```

Sources: [aeneas/synthesizer.py:49-96](). [aeneas/ttswrappers/basettswrapper.py:140-156]().

## 3. The Synthesizer Class

The `Synthesizer` class functions as the main entry point for the TTS system. It's responsible for selecting and initializing the appropriate TTS engine based on the runtime configuration.

```mermaid
flowchart LR
    Config["Runtime Configuration"]
    Synth["Synthesizer"]
    ESP["ESPEAKTTSWrapper"]
    ESPNG["ESPEAKNGTTSWrapper"]
    FES["FESTIVALTTSWrapper"]
    MAC["MacOSTTSWrapper"]
    AWS["AWSTTSWrapper"]
    NUA["NuanceTTSWrapper"]
    CUS["CustomTTSWrapper"]
    
    Config -->|"tts=espeak"| Synth
    Config -->|"tts=espeak-ng"| Synth
    Config -->|"tts=festival"| Synth
    Config -->|"tts=macos"| Synth
    Config -->|"tts=aws"| Synth
    Config -->|"tts=nuance"| Synth
    Config -->|"tts=custom"| Synth
    
    Synth -->|"Default"| ESP
    Synth --> ESPNG
    Synth --> FES
    Synth --> MAC
    Synth --> AWS
    Synth --> NUA
    Synth --> CUS
```

Sources: [aeneas/synthesizer.py:98-150]()

The `Synthesizer.synthesize()` method is the main interface for synthesizing text into audio:

```python
def synthesize(self, text_file, audio_file_path, quit_after=None, backwards=False):
    """
    Synthesize the text contained in the given fragment list into a wav file.
    Return a tuple (anchors, total_time, num_chars).
    """
```

Parameters:
- `text_file`: A `TextFile` object containing the text fragments to synthesize
- `audio_file_path`: The path where the synthesized audio will be saved
- `quit_after`: Optional time limit to stop synthesis (for partial synthesis)
- `backwards`: If `True`, synthesizes from the end of the text (for tail detection)

Return value: A tuple containing time anchors, total duration, and character count.

Sources: [aeneas/synthesizer.py:174-222]()

## 4. BaseTTSWrapper

The `BaseTTSWrapper` is the abstract base class for all TTS engine wrappers. It defines a consistent interface and provides common functionality for all TTS engines.

### 4.1 Key Methods

- `synthesize_multiple()`: Main method to synthesize multiple text fragments
- `clear_cache()`: Clears the TTS cache
- `_language_to_voice_code()`: Maps language codes to voice codes

Each concrete TTS wrapper must implement at least one of these synthesis methods:
- `_synthesize_multiple_python()`: For direct Python integration
- `_synthesize_multiple_c_extension()`: For C/C++ extension calls
- `_synthesize_multiple_subprocess()`: For subprocess command-line calls

### 4.2 Call Hierarchy

The call flow for synthesizing text illustrates how the system attempts different methods based on availability:

```mermaid
flowchart TD
    subgraph "BaseTTSWrapper.synthesize_multiple"
        CheckPython{"Has Python\nCall?"}
        Python["Call _synthesize_multiple_python()"]
        CheckSuccess{"Successful?"}
        ChkCExt{"Has C Extension\nCall?"}
        CExt["Call _synthesize_multiple_c_extension()"]
        SubProc["Call _synthesize_multiple_subprocess()"]
        Return["Return result"]
    end
    
    CheckPython -->|"Yes"| Python
    Python --> CheckSuccess
    CheckSuccess -->|"Yes"| Return
    CheckSuccess -->|"No"| ChkCExt
    CheckPython -->|"No"| ChkCExt
    ChkCExt -->|"Yes"| CExt
    ChkCExt -->|"No"| SubProc
    CExt --> Return
    SubProc --> Return
```

Sources: [aeneas/ttswrappers/basettswrapper.py:363-443]()

## 5. TTSCache

The `TTSCache` provides a caching mechanism for synthesized audio fragments to avoid redundant synthesis of the same text. It stores synthesized audio files keyed by language and text content.

```mermaid
classDiagram
    class TTSCache {
        +cache: dict
        +__init__(rconf, logger)
        +keys()
        +is_cached(fragment_info)
        +add(fragment_info, file_info)
        +get(fragment_info)
        +clear()
    }
    
    class BaseTTSWrapper {
        -cache: TTSCache
        -use_cache: bool
        +_loop_use_cache()
        +_loop_no_cache()
    }
    
    BaseTTSWrapper --> TTSCache
```

Sources: [aeneas/ttswrappers/basettswrapper.py:46-137]()

The TTSCache uses a dictionary where:
- **Keys**: Tuples of `(fragment_language, fragment_text)`
- **Values**: Tuples of `(file_handler, file_path)` for cached audio files

## 6. Supported TTS Engines

Aeneas supports multiple TTS engines through specialized wrapper classes:

| TTS Engine | Wrapper Class | Access Methods | Default Path |
|------------|---------------|----------------|--------------|
| eSpeak | ESPEAKTTSWrapper | C Extension, Subprocess | "espeak" |
| eSpeak-ng | ESPEAKNGTTSWrapper | Subprocess | "espeak-ng" |
| Festival | FESTIVALTTSWrapper | C Extension, Subprocess | "text2wave" |
| AWS Polly | AWSTTSWrapper | Python API | N/A |
| Nuance | NuanceTTSWrapper | Python API | N/A |
| macOS | MacOSTTSWrapper | Subprocess | "say" |
| Custom | CustomTTSWrapper | Subprocess | Configured |

Sources: [aeneas/synthesizer.py:67-86](), [aeneas/ttswrappers/espeakttswrapper.py:45-790](), [aeneas/ttswrappers/festivalttswrapper.py:45-152]()

### 6.1 Default TTS Engine

eSpeak is the default TTS engine, and it can be selected explicitly in the configuration with `"tts=espeak"`. Being the default, it will be used if no other TTS engine is specified.

Sources: [aeneas/synthesizer.py:146-149]()

## 7. Language Support

The TTS system provides extensive language support through ISO 639-3 language codes, which are mapped to TTS-specific voice codes.

```mermaid
flowchart LR
    subgraph "Language Code Handling"
        ISO["ISO 639-3\nLanguage Code"]
        Voice["TTS-specific\nVoice Code"]
        
        ISO -->|"_language_to_voice_code()"| Voice
    end
```

Sources: [aeneas/ttswrappers/basettswrapper.py:299-322](), [aeneas/language.py:31-408]()

Each TTS wrapper defines a `LANGUAGE_TO_VOICE_CODE` dictionary that maps standard language codes to engine-specific voice codes. For example:

```python
LANGUAGE_TO_VOICE_CODE = {
    ENG: "en",         # English
    FRA: "fr",         # French
    SPA: "es",         # Spanish
    # ... many more mappings
}
```

This allows the system to be language-agnostic while properly utilizing the specific voice capabilities of each TTS engine.

Sources: [aeneas/ttswrappers/espeakttswrapper.py:639-777](), [aeneas/ttswrappers/festivalttswrapper.py:109-120]()

## 8. Performance Optimization

The TTS system includes several optimizations to improve performance:

### 8.1 TTS Caching

When enabled with `"tts_cache=True"` in the runtime configuration, the system caches synthesized audio fragments to avoid redundant synthesis of identical text fragments.

Sources: [aeneas/ttswrappers/basettswrapper.py:769-835]()

### 8.2 C/C++ Extensions

For performance-critical TTS engines like eSpeak and Festival, C/C++ extensions are provided to speed up text synthesis:

```mermaid
flowchart LR
    subgraph "Performance Optimization"
        Python["Python Implementation"]
        C["C/C++ Extensions"]
        
        Python -->|"Falls back to"| C
    end
```

- eSpeak uses the `cew` extension
- Festival uses the `cfw` extension

Sources: [aeneas/ttswrappers/espeakttswrapper.py:786-788](), [aeneas/ttswrappers/festivalttswrapper.py:157-159]()

## 9. Extending With Custom TTS

Aeneas allows users to integrate custom TTS engines by specifying:

```
"tts=custom|tts_path=/path/to/custom_tts_wrapper.py"
```

The custom wrapper should:
1. Define a `CustomTTSWrapper` class 
2. Extend `BaseTTSWrapper`
3. Implement at least one of the synthesis methods (`_synthesize_multiple_*`)

Sources: [aeneas/synthesizer.py:104-123]()

## 10. TTS Within the Alignment Process

The TTS system plays a pivotal role in the forced alignment process:

```mermaid
flowchart TD
    RealAudio["Original Audio File"]
    Text["Text File"]
    TTS["TTS System"]
    SynAudio["Synthesized Audio"]
    RealMFCC["Original MFCC"]
    SynMFCC["Synthesized MFCC"]
    DTW["DTW Aligner"]
    SyncMap["Synchronization Map"]
    
    RealAudio -->|"Extract Features"| RealMFCC
    Text --> TTS
    TTS --> SynAudio
    SynAudio -->|"Extract Features"| SynMFCC
    RealMFCC --> DTW
    SynMFCC --> DTW
    DTW --> SyncMap
```

Sources: [aeneas/sd.py:240-251]()

The synthesized audio isn't meant to sound natural or be heard by users. Instead, it serves as an intermediate representation of the text, allowing the alignment algorithm to match the text content to the original audio precisely.

## 11. Runtime Configuration Options

The following runtime configuration options affect TTS behavior:

| Configuration Key | Description | Default |
|-------------------|-------------|---------|
| `tts` | The TTS engine to use | `"espeak"` |
| `tts_path` | Path to the TTS executable | Engine-specific |
| `tts_voice_code` | Override for the voice code | `None` (use language mapping) |
| `tts_cache` | Whether to cache synthesized audio | `True` |
| `allow_unlisted_languages` | Allow languages not explicitly supported | `False` |

Sources: [aeneas/ttswrappers/basettswrapper.py:291-293](), [aeneas/synthesizer.py:103]()

---

# Page: eSpeak and Festival

# eSpeak and Festival

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/language.py](aeneas/language.py)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [aeneas/ttswrappers/basettswrapper.py](aeneas/ttswrappers/basettswrapper.py)
- [aeneas/ttswrappers/espeakngttswrapper.py](aeneas/ttswrappers/espeakngttswrapper.py)
- [aeneas/ttswrappers/espeakttswrapper.py](aeneas/ttswrappers/espeakttswrapper.py)
- [aeneas/ttswrappers/festivalttswrapper.py](aeneas/ttswrappers/festivalttswrapper.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)

</details>



This page documents the eSpeak and Festival text-to-speech (TTS) engines integrated with aeneas, explaining how they're used in the forced alignment process to convert text to synthesized speech. For information about other TTS options like cloud services, see [Cloud TTS Services](#4.2), or for platform-specific TTS like MacOS, see [Platform-Specific TTS](#4.3).

## Overview

eSpeak and Festival are the primary local TTS engines supported by aeneas:

- **eSpeak**: A compact, open-source TTS engine that is the default in aeneas
- **Festival**: A more comprehensive TTS system offering different voice qualities

These engines generate synthesized audio from text fragments, which aeneas then compares against the input audio to determine timing alignments. The quality and language support of the TTS engine directly impacts alignment accuracy.

Both engines can be called via subprocess (command-line interface) or through C/C++ extensions for improved performance.

Sources: [aeneas/ttswrappers/espeakttswrapper.py:784-789](), [aeneas/ttswrappers/festivalttswrapper.py:155-159]()

## Architecture and Integration

### TTS Wrapper Class Hierarchy

```mermaid
classDiagram
    class BaseTTSWrapper {
        +synthesize_multiple()
        +clear_cache()
        +set_subprocess_arguments()
        #_language_to_voice_code()
        #_synthesize_multiple_generic()
    }
    
    class ESPEAKTTSWrapper {
        +DEFAULT_TTS_PATH = "espeak"
        +HAS_SUBPROCESS_CALL = True
        +HAS_C_EXTENSION_CALL = True
        +C_EXTENSION_NAME = "cew"
    }
    
    class FESTIVALTTSWrapper {
        +DEFAULT_TTS_PATH = "text2wave"
        +HAS_SUBPROCESS_CALL = True
        +HAS_C_EXTENSION_CALL = True
        +C_EXTENSION_NAME = "cfw"
    }
    
    class ESPEAKNGTTSWrapper {
        +DEFAULT_TTS_PATH = "espeak-ng"
        +HAS_SUBPROCESS_CALL = True
    }
    
    BaseTTSWrapper <|-- ESPEAKTTSWrapper
    BaseTTSWrapper <|-- FESTIVALTTSWrapper
    BaseTTSWrapper <|-- ESPEAKNGTTSWrapper
```

Sources: [aeneas/ttswrappers/basettswrapper.py:140-281](), [aeneas/ttswrappers/espeakttswrapper.py:45-791](), [aeneas/ttswrappers/festivalttswrapper.py:45-162](), [aeneas/ttswrappers/espeakngttswrapper.py:45-1024]()

### TTS Execution Flow

```mermaid
flowchart TD
    Start["Request to synthesize text"] --> CheckCache{"Text in cache?"}
    CheckCache -- "Yes" --> ReturnCache["Return cached audio"]
    CheckCache -- "No" --> TryPython{"Python call available?"}
    
    TryPython -- "Yes" --> CallPython["Call Python implementation"]
    TryPython -- "No" --> TryC{"C extension available?"}
    
    CallPython --> PythonSuccess{"Success?"}
    PythonSuccess -- "Yes" --> ReturnResult["Return result"]
    PythonSuccess -- "No" --> TryC
    
    TryC -- "Yes" --> CallC["Call C extension"]
    TryC -- "No" --> CallSubprocess["Call subprocess"]
    
    CallC --> CSuccess{"Success?"}
    CSuccess -- "Yes" --> ReturnResult
    CSuccess -- "No" --> CallSubprocess
    
    CallSubprocess --> SubprocessSuccess{"Success?"}
    SubprocessSuccess -- "Yes" --> ReturnResult
    SubprocessSuccess -- "No" --> ReturnError["Return error"]
    
    ReturnCache --> End["End"]
    ReturnResult --> End
    ReturnError --> End
```

Sources: [aeneas/ttswrappers/basettswrapper.py:363-443]()

## eSpeak Integration

eSpeak is the default TTS engine in aeneas due to its:
- Wide language support (over 90 language/voice combinations)
- Lightweight resource requirements
- Consistent speech synthesis quality
- Availability on multiple platforms

### Configuration and Execution Methods

eSpeak can be called in two ways:

1. **Via subprocess** - Calls the `espeak` command-line tool
2. **Via C extension** - Uses the `cew` Python C extension for better performance

The subprocess command format used is:
```
espeak -v [VOICE_CODE] -w [OUTPUT_FILE] [TEXT]
```

Sources: [aeneas/ttswrappers/espeakttswrapper.py:794-801]()

### C Extension Integration (cew)

The `cew` C extension provides direct access to the eSpeak library, bypassing subprocess overhead:

```mermaid
flowchart LR
    subgraph "Python Code"
        ESPEAKTTSWrapper["ESPEAKTTSWrapper"]
    end
    
    subgraph "C Extension"
        cew_module["cew Python Module"]
        libespeak["libespeak Library"]
    end
    
    ESPEAKTTSWrapper -- "1. Call synthesize_multiple" --> cew_module
    cew_module -- "2. Call espeak API" --> libespeak
    libespeak -- "3. Return synthesized audio" --> cew_module
    cew_module -- "4. Return timing info" --> ESPEAKTTSWrapper
```

Sources: [aeneas/ttswrappers/espeakttswrapper.py:803-913]()

### Language Support

eSpeak supports many languages, including:

| Language Code | Description |
|---------------|-------------|
| eng, en       | English |
| eng-GBR, en-gb | English (UK) |
| eng-USA, en-us | English (US) |
| fra, fr       | French |
| deu, de       | German |
| ita, it       | Italian |
| spa, es       | Spanish |
| por, pt       | Portuguese |

See the full list of supported languages in `ESPEAKTTSWrapper.CODE_TO_HUMAN`.

Sources: [aeneas/ttswrappers/espeakttswrapper.py:500-635]()

## Festival Integration

Festival is an alternative TTS engine that provides different voice characteristics and potentially higher quality speech synthesis for certain languages.

### Configuration and Execution Methods

Festival can be called in two ways:

1. **Via subprocess** - Uses the `text2wave` command-line tool
2. **Via C++ extension** - Uses the `cfw` Python C++ extension (experimental)

The subprocess command format used is:
```
text2wave -eval "[VOICE_CODE_FUNCTION]" -o [OUTPUT_FILE] [TEXT_STDIN]
```

Where `VOICE_CODE_FUNCTION` is a Festival function like `(language_english)`.

Sources: [aeneas/ttswrappers/festivalttswrapper.py:165-171]()

### C++ Extension Integration (cfw)

The `cfw` extension provides direct access to the Festival C++ API:

```mermaid
flowchart LR
    subgraph "Python Code"
        FESTIVALTTSWrapper["FESTIVALTTSWrapper"]
    end
    
    subgraph "C++ Extension"
        cfw_module["cfw Python Module"]
        festival_lib["Festival Library"]
    end
    
    FESTIVALTTSWrapper -- "1. Call synthesize_multiple" --> cfw_module
    cfw_module -- "2. Call Festival API" --> festival_lib
    festival_lib -- "3. Return synthesized audio" --> cfw_module
    cfw_module -- "4. Return timing info" --> FESTIVALTTSWrapper
```

Sources: [aeneas/ttswrappers/festivalttswrapper.py:176-271]()

### Language Support

Festival supports a smaller set of languages than eSpeak:

| Language Code | Description |
|---------------|-------------|
| ces           | Czech |
| cym           | Welsh |
| eng           | English |
| eng-GBR       | English (GB) |
| eng-SCT       | English (Scotland) |
| eng-USA       | English (USA) |
| fin           | Finnish |
| ita           | Italian |
| rus           | Russian |
| spa           | Spanish |

Note that Festival's default language is `eng-USA`, while eSpeak's default is `eng`.

Sources: [aeneas/ttswrappers/festivalttswrapper.py:79-136]()

## TTS Caching Mechanism

aeneas implements a caching system to avoid redundant synthesis of the same text:

```mermaid
classDiagram
    class TTSCache {
        -cache: dict
        +is_cached()
        +add()
        +get()
        +clear()
    }
    
    class BaseTTSWrapper {
        -use_cache: bool
        -cache: TTSCache
        +clear_cache()
    }
    
    BaseTTSWrapper *-- TTSCache
```

The cache stores synthesized audio indexed by (language, text) pairs, making repeated synthesis of the same text fragments much faster.

Sources: [aeneas/ttswrappers/basettswrapper.py:46-138]()

## Usage and Configuration

### Basic TTS Engine Selection

To specify which TTS engine to use in the runtime configuration:

```
# For eSpeak (default, can be omitted)
tts=espeak

# For Festival
tts=festival

# For eSpeak-ng
tts=espeak-ng
```

Sources: [aeneas/tools/execute_task.py:133-140](), [aeneas/tools/execute_task.py:497-506]()

### Custom TTS Paths

To use a non-default installation path:

```
# Custom eSpeak path
tts=espeak|tts_path=/path/to/espeak

# Custom Festival path
tts=festival|tts_path=/path/to/text2wave
```

Sources: [aeneas/ttswrappers/basettswrapper.py:287-292]()

### Language and Voice Configuration

To override the default voice:

```
# For specific voice
tts=espeak|tts_voice_code=en-us

# For specific language (using language code)
task_language=eng-USA
```

Sources: [aeneas/ttswrappers/basettswrapper.py:311-322]()

### Using C Extension Subprocess

For eSpeak, you can run the C extension in a separate process to avoid issues with libespeak:

```
tts=espeak|cew_subprocess_enabled=True
```

Sources: [aeneas/ttswrappers/espeakttswrapper.py:842-856]()

### Enabling TTS Cache

To enable caching of synthesized audio:

```
tts_cache=True
```

Sources: [aeneas/ttswrappers/basettswrapper.py:292](), [aeneas/tools/execute_task.py:382]()

### Multilevel TTS Configuration

For multilevel alignment, you can specify different TTS engines for each level:

```
tts_l1=festival|tts_l2=festival|tts_l3=espeak
```

This can optimize performance by using higher quality TTS for higher levels and faster TTS for word-level alignment.

Sources: [aeneas/tools/execute_task.py:503-506]()

## Command Line Examples

Here are examples of using different TTS engines with the command-line tool:

```bash
# Using Festival
python -m aeneas.tools.execute_task \
    audio.mp3 \
    text.txt \
    "task_language=eng-USA|is_text_type=plain|os_task_file_format=json" \
    output.json \
    -r="tts=festival"

# Using Festival with TTS cache enabled
python -m aeneas.tools.execute_task \
    audio.mp3 \
    words.txt \
    "task_language=eng-USA|is_text_type=plain|os_task_file_format=json" \
    output.json \
    -r="tts=festival|tts_cache=True"

# Using different TTS engines for multilevel alignment
python -m aeneas.tools.execute_task \
    audio.mp3 \
    mplain.txt \
    "task_language=eng-USA|is_text_type=mplain|os_task_file_format=json" \
    output.json \
    -r="tts_l1=festival|tts_l2=festival|tts_l3=espeak"
```

Sources: [aeneas/tools/execute_task.py:133-140](), [aeneas/tools/execute_task.py:376-384](), [aeneas/tools/execute_task.py:205-213]()

## Performance Considerations

- **eSpeak**: Faster, more resource-efficient, wider language support, default choice
- **Festival**: Sometimes higher quality voices for specific languages
- **C Extensions**: Significantly faster than subprocess calls
  - `cew` for eSpeak
  - `cfw` for Festival (experimental, primarily on Linux)
- **TTS Cache**: Reduces synthesis time when processing texts with repeated fragments
- **Subprocess mode**: More stable but slower than C extensions
- **CEW Subprocess**: Hybrid approach that balances stability and performance for eSpeak

For word-level alignment, where many small text fragments need to be synthesized, the C extensions and TTS cache can dramatically improve performance.

Sources: [aeneas/ttswrappers/basettswrapper.py:283-298](), [aeneas/ttswrappers/espeakttswrapper.py:842-856]()

---

# Page: Cloud TTS Services

# Cloud TTS Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/language.py](aeneas/language.py)
- [aeneas/runtimeconfiguration.py](aeneas/runtimeconfiguration.py)
- [aeneas/tests/test_runtimeconfiguration.py](aeneas/tests/test_runtimeconfiguration.py)
- [aeneas/ttswrappers/awsttswrapper.py](aeneas/ttswrappers/awsttswrapper.py)
- [aeneas/ttswrappers/basettswrapper.py](aeneas/ttswrappers/basettswrapper.py)
- [aeneas/ttswrappers/espeakngttswrapper.py](aeneas/ttswrappers/espeakngttswrapper.py)
- [aeneas/ttswrappers/espeakttswrapper.py](aeneas/ttswrappers/espeakttswrapper.py)
- [aeneas/ttswrappers/festivalttswrapper.py](aeneas/ttswrappers/festivalttswrapper.py)
- [aeneas/ttswrappers/nuancettswrapper.py](aeneas/ttswrappers/nuancettswrapper.py)

</details>



This page documents the cloud-based Text-to-Speech (TTS) services integrated into the Aeneas system. Aeneas supports AWS Polly and Nuance TTS APIs for synthesizing text into speech for alignment purposes. For local TTS engines like eSpeak and Festival, see [eSpeak and Festival](#4.1).

## Overview

Cloud TTS services provide high-quality voice synthesis with support for dozens of languages and dialects. Aeneas integrates these services to give users alternatives to built-in TTS engines when higher quality speech synthesis is needed, when local engines don't support specific languages, or when deployment restrictions limit local TTS installation.

The main advantages of cloud TTS services include:
- Higher quality speech synthesis
- Broader language support
- No need to install additional software locally
- Multiple voice options per language

However, using cloud TTS introduces some considerations:
- API requests incur costs according to your cloud provider plan
- Internet connectivity is required
- Rate limitations may apply
- Higher latency due to network requests

Sources: [aeneas/ttswrappers/awsttswrapper.py:26-49](), [aeneas/ttswrappers/nuancettswrapper.py:25-41]()

## Architecture

Aeneas implements cloud TTS integrations by extending the `BaseTTSWrapper` class, just like local TTS engines. These wrappers provide a consistent interface for TTS functionality regardless of whether the underlying engine is local or cloud-based.

```mermaid
classDiagram
    BaseTTSWrapper <|-- AWSTTSWrapper
    BaseTTSWrapper <|-- NuanceTTSWrapper
    BaseTTSWrapper <|-- ESPEAKTTSWrapper
    BaseTTSWrapper <|-- FESTIVALTTSWrapper
    BaseTTSWrapper <|-- ESPEAKNGTTSWrapper
    BaseTTSWrapper <|-- CustomTTSWrapper
    
    class BaseTTSWrapper {
        +synthesize_multiple()
        +clear_cache()
        #_language_to_voice_code()
        #_voice_code_to_subprocess()
        -_loop_use_cache()
        -_loop_no_cache()
    }
    
    class AWSTTSWrapper {
        +HAS_PYTHON_CALL = True
        -_synthesize_single_python_helper()
        +LANGUAGE_TO_VOICE_CODE
    }
    
    class NuanceTTSWrapper {
        +HAS_PYTHON_CALL = True
        -_synthesize_single_python_helper()
        +LANGUAGE_TO_VOICE_CODE
    }
```

Sources: [aeneas/ttswrappers/basettswrapper.py:139-142](), [aeneas/ttswrappers/awsttswrapper.py:66-102](), [aeneas/ttswrappers/nuancettswrapper.py:58-92]()

Unlike local TTS engines that can be called via subprocess or C extensions, cloud TTS services are only accessible through Python API calls. They use HTTP requests to communicate with their respective cloud services.

```mermaid
sequenceDiagram
    participant Task as "ExecuteTask"
    participant TTSWrapper as "CloudTTSWrapper"
    participant APIClient as "API Client Library"
    participant Cloud as "Cloud TTS Service"
    
    Task->>TTSWrapper: synthesize_multiple(text_file, output_path)
    Note right of Task: Processes each text fragment
    
    loop For each fragment
        alt Fragment in Cache
            TTSWrapper->>TTSWrapper: Retrieve from cache
        else Fragment not in Cache
            TTSWrapper->>APIClient: Call API with text
            APIClient->>Cloud: HTTP Request
            Cloud->>APIClient: Audio Response
            APIClient->>TTSWrapper: Return audio data
            TTSWrapper->>TTSWrapper: Add to cache if enabled
        end
    end
    
    TTSWrapper->>TTSWrapper: Concatenate audio segments
    TTSWrapper->>Task: Return audio file and time anchors
```

Sources: [aeneas/ttswrappers/basettswrapper.py:363-445](), [aeneas/ttswrappers/awsttswrapper.py:271-344](), [aeneas/ttswrappers/nuancettswrapper.py:354-427]()

## AWS Polly Integration

### Overview

AWS Polly is Amazon's cloud-based text-to-speech service with support for dozens of voices across multiple languages. Aeneas integrates with AWS Polly through the `AWSTTSWrapper` class, which requires the `boto3` Python library.

### Configuration

To use AWS Polly, you need:

1. An AWS account with Polly service access
2. AWS credentials configured (API keys in `~/.aws/credentials` or environment variables)
3. The `boto3` Python library installed
4. Runtime configuration specifying AWS as the TTS engine:

```
tts=aws
```

Optionally, enable caching to reduce API calls:

```
tts=aws|tts_cache=True
```

Sources: [aeneas/ttswrappers/awsttswrapper.py:77-96]()

### Supported Languages

AWS Polly supports many languages and regional variations. The `AWSTTSWrapper` exposes these through its `LANGUAGE_TO_VOICE_CODE` dictionary. Some of the supported languages include:

| Language Code | Description | Default Voice |
|---------------|-------------|---------------|
| eng-USA | English (USA) | Joanna |
| eng-GBR | English (UK) | Emma |
| fra | French | Celine |
| deu | German | Marlene |
| ita | Italian | Carla |
| spa | Spanish | Conchita |
| por-BRA | Portuguese (Brazil) | Vitoria |
| jpn | Japanese | Mizuki |
| rus | Russian | Tatyana |

Sources: [aeneas/ttswrappers/awsttswrapper.py:224-252]()

### Implementation

The AWS wrapper uses boto3 to interact with the AWS Polly service:

1. Creates a Polly client using boto3
2. For each text fragment, makes a `synthesize_speech` API call
3. Receives audio data from the API response
4. Processes the audio data into the required format
5. Caches results if caching is enabled

Sources: [aeneas/ttswrappers/awsttswrapper.py:271-344]()

## Nuance TTS Integration

### Overview

Nuance TTS API is another cloud-based text-to-speech service supported by Aeneas. It's implemented through the `NuanceTTSWrapper` class and requires the `requests` Python library.

### Configuration

To use Nuance TTS, you need:

1. A Nuance Developer account with TTS API access
2. Nuance API ID and Key configured in the runtime configuration
3. The `requests` Python library installed
4. Runtime configuration specifying Nuance as the TTS engine:

```
tts=nuance|nuance_tts_api_id=YOUR_API_ID|nuance_tts_api_key=YOUR_API_KEY
```

Caching is particularly important for Nuance TTS to minimize API costs:

```
tts=nuance|nuance_tts_api_id=YOUR_API_ID|nuance_tts_api_key=YOUR_API_KEY|tts_cache=True
```

Sources: [aeneas/ttswrappers/nuancettswrapper.py:70-82]()

### Supported Languages

Nuance TTS supports a wide range of languages and dialects, including:

| Language Code | Description | Default Voice |
|---------------|-------------|---------------|
| eng-GBR | English (GB) | Kate |
| eng-USA | English (USA) | Ava |
| fra | French | Audrey-ML |
| deu | German | Anna-ML |
| ita | Italian | Alice-ML |
| spa | Spanish | Monica |
| por-BRA | Portuguese (Brazil) | Luciana |
| jpn | Japanese | Kyoko |
| rus | Russian | Katya |

Sources: [aeneas/ttswrappers/nuancettswrapper.py:284-332]()

### Implementation

The Nuance wrapper uses the `requests` library to make HTTP requests to the Nuance TTS API:

1. Generates a unique request ID
2. Prepares request headers and parameters
3. Makes a POST request to the Nuance TTS endpoint
4. Processes the audio response
5. Caches results if enabled

Sources: [aeneas/ttswrappers/nuancettswrapper.py:354-427]()

## Common Features and Considerations

### TTS Caching

Both cloud TTS wrappers support caching of synthesized audio to avoid duplicate API calls for the same text fragments. This is particularly useful when:

- Processing text with repeated phrases or words
- Working with multi-level alignment (paragraph, sentence, word)
- Minimizing API costs by reducing the number of requests

Caching creates temporary files that store the synthesized audio for each unique (language, text) pair. These files are cleaned up after processing is complete.

```mermaid
flowchart TD
    TextFragment["Text Fragment + Language"] --> CacheCheck{"In Cache?"}
    
    CacheCheck -->|"Yes"| GetFromCache["Retrieve from Cache"]
    CacheCheck -->|"No"| CallAPI["Call Cloud TTS API"]
    
    CallAPI --> StoreInCache["Store in Cache"]
    StoreInCache --> ProcessAudio["Process Audio"]
    GetFromCache --> ProcessAudio
```

Sources: [aeneas/ttswrappers/basettswrapper.py:46-137](), [aeneas/ttswrappers/basettswrapper.py:717-835]()

### API Rate Limiting and Retries

Cloud TTS wrappers include mechanisms to handle API rate limiting and retry failed requests:

- `tts_api_sleep`: Controls the delay between consecutive API requests (default: 1 second)
- `tts_api_retry_attempts`: Specifies the number of retry attempts for failed requests (default: 5)

These parameters help manage API usage and handle temporary failures gracefully.

Sources: [aeneas/runtimeconfiguration.py:755-782]()

### Cost Considerations

Using cloud TTS services incurs costs based on your provider's pricing model, typically based on:

- Amount of text synthesized
- Number of API requests
- Service tier/quality

Strategies to minimize costs include:

1. Enable TTS caching (`tts_cache=True`)
2. Use local TTS engines for development/testing
3. Consider the granularity level required (paragraph vs. sentence vs. word)
4. Batch processing where possible

Sources: [aeneas/ttswrappers/nuancettswrapper.py:35-38](), [aeneas/ttswrappers/awsttswrapper.py:36-37]()

## Configuration Options

### Runtime Configuration Parameters

The following RuntimeConfiguration parameters are relevant for cloud TTS services:

| Parameter | Description | Default |
|-----------|-------------|---------|
| TTS | TTS engine to use ("aws" or "nuance") | "espeak" |
| TTS_CACHE | Enable caching of synthesized audio | False |
| TTS_API_SLEEP | Delay between API requests in seconds | 1.0 |
| TTS_API_RETRY_ATTEMPTS | Number of retry attempts for failed requests | 5 |
| NUANCE_TTS_API_ID | Nuance Developer API ID | None |
| NUANCE_TTS_API_KEY | Nuance Developer API Key | None |
| TTS_VOICE_CODE | Override default voice for the selected language | None |

Sources: [aeneas/runtimeconfiguration.py:553-753]()

### Example Configurations

#### AWS Polly with caching:
```
tts=aws|tts_cache=True
```

#### Nuance TTS with credentials and custom settings:
```
tts=nuance|nuance_tts_api_id=YOUR_API_ID|nuance_tts_api_key=YOUR_API_KEY|tts_cache=True|tts_api_sleep=2.0|tts_voice_code=Joanna
```

Sources: [aeneas/runtimeconfiguration.py:641-694]()

## Integration with Multi-level Processing

Aeneas supports using different TTS engines at different granularity levels. This allows you to use cloud TTS for paragraph level but local TTS for word level, for example.

```
tts_l1=aws|tts_l2=espeak|tts_l3=espeak
```

This configuration:
- Uses AWS Polly for paragraph level (L1) alignment
- Uses eSpeak for sentence (L2) and word (L3) level alignment

This approach can balance quality and cost considerations based on the requirements of your project.

Sources: [aeneas/runtimeconfiguration.py:784-866]()

---

# Page: Platform-Specific TTS

# Platform-Specific TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/tests/test_macosttswrapper.py](aeneas/tests/test_macosttswrapper.py)
- [aeneas/ttswrappers/README.md](aeneas/ttswrappers/README.md)
- [aeneas/ttswrappers/macosttswrapper.py](aeneas/ttswrappers/macosttswrapper.py)
- [docs/source/macosttswrapper.rst](docs/source/macosttswrapper.rst)

</details>



This page documents the platform-specific Text-to-Speech (TTS) integrations in the aeneas system. While aeneas supports several TTS engines that work across platforms, it also includes specific integrations for certain operating systems. Currently, this primarily focuses on macOS TTS integration through the `MacOSTTSWrapper` class.

For information about the eSpeak and Festival TTS engines, see [eSpeak and Festival](#4.1). For information about cloud-based TTS services, see [Cloud TTS Services](#4.2).

## MacOS TTS Integration

The aeneas system integrates with macOS's built-in speech synthesis capabilities through the `say` command-line utility. This integration is implemented via the `MacOSTTSWrapper` class, which inherits from the base `BaseTTSWrapper` class.

```mermaid
classDiagram
    class BaseTTSWrapper {
        +synthesize_multiple()
        +clear_cache()
    }
    class MacOSTTSWrapper {
        +TAG: "MacOSTTSWrapper"
        +DEFAULT_LANGUAGE: ENG
        +OUTPUT_AUDIO_FORMAT: (pcm_s16le, 1, 22050)
        +HAS_SUBPROCESS_CALL: True
    }
    BaseTTSWrapper <|-- MacOSTTSWrapper
```

Sources: [aeneas/ttswrappers/macosttswrapper.py:42-226](). [aeneas/ttswrappers/README.md:1-27]()

### Implementation Method

The `MacOSTTSWrapper` uses the subprocess approach to call the macOS native `say` command. It does not currently use a Python C extension, although this is mentioned as a planned future development.

```mermaid
flowchart LR
    subgraph "MacOSTTSWrapper"
        call["subprocess call"]
    end
    call --> say["say command"]
    say --> audio["Output audio file
    (LEF32@22050)"]
    text["Input text"] --> call
```

Sources: [aeneas/ttswrappers/macosttswrapper.py:42-51](). [aeneas/ttswrappers/macosttswrapper.py:230-239]()

The wrapper configures the `say` command with specific parameters:
- `-v [voice_code]`: Specify the voice to use
- `-o [output_file]`: Specify the output wave file
- `--data-format LEF32@22050`: Specify the audio output format
- Text is provided via standard input

### Supported Languages

`MacOSTTSWrapper` supports a wide range of languages through the different voices available in macOS. Each language is mapped to a specific voice code used by the `say` command.

| Language Code | Language Name    | Voice Code |
|---------------|------------------|------------|
| ara           | Arabic           | Maged      |
| ces           | Czech            | Zuzana     |
| dan           | Danish           | Sara       |
| deu           | German           | Anna       |
| ell           | Greek (Modern)   | Melina     |
| eng           | English          | Alex       |
| fin           | Finnish          | Satu       |
| fra           | French           | Thomas     |
| heb           | Hebrew           | Carmit     |
| hin           | Hindi            | Lekha      |
| hun           | Hungarian        | Mariska    |
| ind           | Indonesian       | Damayanti  |
| ita           | Italian          | Alice      |
| jpn           | Japanese         | Kyoko      |
| kor           | Korean           | Yuna       |
| nld           | Dutch            | Xander     |
| nor           | Norwegian        | Nora       |
| pol           | Polish           | Zosia      |
| por           | Portuguese       | Luciana    |
| ron           | Romanian         | Ioana      |
| rus           | Russian          | Yuri       |
| slk           | Slovak           | Laura      |
| spa           | Spanish          | Juan       |
| swe           | Swedish          | Alva       |
| tha           | Thai             | Kanya      |
| tur           | Turkish          | Yelda      |
| zho           | Chinese          | Ting-Ting  |
| eng-GBR       | English (GB)     | Daniel     |

Sources: [aeneas/ttswrappers/macosttswrapper.py:72-218]()

## Integration with the Aeneas System

The `MacOSTTSWrapper` class integrates with the broader aeneas system as part of the text processing pipeline. When configured to use macOS TTS, the system will use this wrapper to synthesize audio from text fragments, which is then aligned with the original audio.

```mermaid
flowchart TD
    subgraph "Aeneas Text Processing"
        TextFile["TextFile"] --> fragments["Text Fragments"]
        fragments --> MacOSTTSWrapper
        MacOSTTSWrapper --> synth["Synthesized Audio"]
        synth --> MFCC["MFCC Extraction"]
        MFCC --> features["Synthetic MFCC Features"]
    end
    
    subgraph "Alignment Process"
        features --> DTWAligner["DTWAligner"]
        real_features["Real Audio MFCC Features"] --> DTWAligner
        DTWAligner --> alignment["Alignment Result"]
    end
```

Sources: [aeneas/ttswrappers/macosttswrapper.py:42-51]()

## Configuration and Usage

To use the macOS TTS engine in aeneas, you need to specify `"tts=macos"` in the `RuntimeConfiguration` object. This tells the system to use the `MacOSTTSWrapper` for text synthesis.

The default language for the macOS TTS is English (`eng`), but you can specify a different language using the `language` parameter.

Example configuration in Python code:
```python
from aeneas.runtimeconfiguration import RuntimeConfiguration

# Create configuration with macOS TTS
config = RuntimeConfiguration()
config["tts"] = "macos"
config["tts_language"] = "ita"  # Use Italian voice
```

Sources: [aeneas/ttswrappers/macosttswrapper.py:56-60]()

## Technical Specifications

The `MacOSTTSWrapper` has the following technical specifications:

1. **Audio Format**: PCM signed 16-bit little-endian, mono, 22050 Hz sample rate
2. **Implementation Method**: Subprocess call to the macOS `say` command
3. **Default Language**: English (`eng`)
4. **Required System Components**: macOS operating system with the `say` command (located at `/usr/bin/say`)

Sources: [aeneas/ttswrappers/macosttswrapper.py:221-223](). [aeneas/tests/test_macosttswrapper.py:33]()

## Limitations and Future Development

The current implementation of `MacOSTTSWrapper` has some limitations:

1. **Platform Dependency**: Only works on macOS systems
2. **Subprocess Overhead**: Using subprocess calls introduces some overhead compared to direct API calls
3. **Voice Selection**: Limited to the default voice for each language; no ability to choose between multiple voices for the same language

Future development plans mentioned in the code include:
- Support for calling the TTS engine via Python C extension for improved performance

Sources: [aeneas/ttswrappers/macosttswrapper.py:49-50]()

## Other Platform-Specific TTS Integrations

Currently, macOS is the only platform with a dedicated platform-specific TTS wrapper in aeneas. Other platforms can use the cross-platform TTS engines like eSpeak, Festival, or cloud-based services.

While not explicitly platform-specific, it's worth noting that the `ESPEAKTTSWrapper` and `FESTIVALTTSWrapper` can use C extensions for improved performance on platforms where these extensions are compiled and available.

Sources: [aeneas/ttswrappers/README.md:16-21]()

---

# Page: Input and Output Formats

# Input and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



This document describes the various input and output formats supported by aeneas, how they are specified in task configurations, and how they are processed internally. For information about configuring tasks with these formats, see [Task and Task Configuration](#2.1). For details on audio processing, see [Audio Processing](#3.2).

## Audio Input Formats

Aeneas leverages FFmpeg to support a wide range of audio input formats. Any audio format that can be processed by FFmpeg can be used with aeneas.

| Format | Extensions | Description |
|--------|------------|-------------|
| MP3 | .mp3 | MPEG-1/2 Audio Layer III |
| WAVE | .wav | Waveform Audio File Format |
| OGG | .ogg | Ogg Vorbis |
| FLAC | .flac | Free Lossless Audio Codec |
| AAC | .aac, .m4a | Advanced Audio Coding |
| MP4 | .mp4 | MPEG-4 Part 14 |

The audio file processing workflow is as follows:

1. The input audio file is converted to a monaural (single channel) WAVE file
2. The audio is resampled to the appropriate sample rate (default: 16000 Hz)
3. Audio samples are extracted for MFCC computation

Sources: [aeneas/ffmpegwrapper.py](), [aeneas/ffprobewrapper.py](), [aeneas/audiofile.py]()

## Text Input Formats

Aeneas supports several text input formats to accommodate different use cases. The text format is specified using the `is_text_type` parameter in the task configuration.

| Format | Value | Description |
|--------|-------|-------------|
| Plain | `plain` | Simple text files with one fragment per line |
| Parsed | `parsed` | Text files with ID and text separated by a delimiter |
| Subtitles | `subtitles` | Text files supporting multi-line fragments |
| Unparsed XML | `unparsed` | XML/XHTML files where fragments are identified by element attributes |
| Multilevel Plain | `mplain` | Plain text with multiple levels of hierarchy |
| Multilevel Unparsed | `munparsed` | XML/XHTML with multiple levels of hierarchy |

### Plain Text Format

One text fragment per line:

```
First fragment
Second fragment
Third fragment
```

### Parsed Format

ID and text separated by a delimiter (default: `|`):

```
f001|First fragment
f002|Second fragment
f003|Third fragment
```

### Subtitles Format

Text fragments that can span multiple lines, separated by blank lines:

```
First fragment
that spans
multiple lines

Second fragment
```

### Unparsed XML Format

XML/XHTML files where fragments are identified by `id` or `class` attributes:

```xml
<div id="f001">First fragment</div>
<div id="f002">Second fragment</div>
<div id="f003">Third fragment</div>
```

For unparsed XML, additional parameters can be used:
- `is_text_unparsed_id_regex`: Regular expression to match `id` attributes
- `is_text_unparsed_id_sort`: How to sort IDs (`lexicographic`, `numeric`, `unsorted`)
- `is_text_unparsed_class_regex`: Regular expression to match `class` attributes

### Multilevel Formats

Multilevel formats allow for hierarchical text structures, such as chapters, paragraphs, sentences, and words:

**Multilevel Plain** (`mplain`):
```
# Level 1 Fragment
## Level 2 Fragment 1
### Level 3 Fragment 1
### Level 3 Fragment 2
## Level 2 Fragment 2
```

**Multilevel Unparsed** (`munparsed`):
```xml
<div id="p001">
  <div id="p001s001">
    <span id="p001s001w001">Word</span>
    <span id="p001s001w002">by</span>
    <span id="p001s001w003">word</span>
  </div>
</div>
```

For multilevel unparsed XML, you specify regex patterns for each level:
- `is_text_munparsed_l1_id_regex`: Regex for level 1 IDs
- `is_text_munparsed_l2_id_regex`: Regex for level 2 IDs
- `is_text_munparsed_l3_id_regex`: Regex for level 3 IDs

Sources: [aeneas/textfile.py](), [aeneas/tools/execute_task.py:200-230]()

## Output Formats (Sync Maps)

Aeneas can generate synchronization maps in numerous formats suited for different applications. The output format is specified using the `os_task_file_format` parameter in the task configuration.

### Format Categories

#### Research Formats
- **Audacity Labels**:
  - `AUD`: Basic Audacity label format
  - `AUDH`: Human-readable Audacity label format
  - `AUDM`: Machine-readable Audacity label format
- **ELAN (`EAF`)**: For use with ELAN linguistic analysis software
- **TextGrid (`TEXTGRID`, `TEXTGRID_SHORT`)**: For use with Praat phonetic analysis software

#### Digital Publishing Formats
- **SMIL**:
  - `SMIL`, `SMILH`: Human-readable SMIL for EPUB 3 Media Overlays
  - `SMILM`: Machine-readable SMIL

#### Closed Captioning Formats
- **SubRip (`SRT`)**: Common subtitle format
- **SubViewer**: 
  - `SBV`: SubViewer format with newline (used by YouTube)
  - `SUB`: SubViewer format with `[br]`
- **TTML/DFXP**: Timed Text Markup Language
- **WebVTT (`VTT`)**: Web Video Text Tracks format

#### Web Formats
- **JSON**: For web applications and APIs

#### General Processing Formats
- **CSV/TSV/SSV**: 
  - `CSV`, `CSVH`: Comma-Separated Values (machine/human readable)
  - `TSV`, `TSVH`: Tab-Separated Values
  - `SSV`, `SSVH`: Space-Separated Values
- **TXT**, `TXTH`: Basic text format
- **XML**, `XML_LEGACY`: Extensible Markup Language

Each format has different settings and requirements, which can be specified through additional parameters:

- `os_task_file_smil_audio_ref`: Audio file reference for SMIL output
- `os_task_file_smil_page_ref`: Page reference for SMIL output
- `os_task_file_eaf_audio_ref`: Audio file URI for EAF output

Sources: [aeneas/syncmap/__init__.py](), [aeneas/syncmap/format.py]()

## Format Handling in aeneas

### Input and Output Processing Flow

```mermaid
graph TD
    InputAudio["Input Audio File"] --> FFmpeg["FFmpeg/FFprobe"]
    FFmpeg --> WAVFile["Mono WAVE File"]
    WAVFile --> AudioFileMFCC["AudioFileMFCC"]
    
    InputText["Input Text File"] --> TextFile["TextFile Parser"]
    TextFile --> TextFragments["Text Fragments Tree"]
    
    TextFragments --> TTSEngine["TTS Engine"]
    TTSEngine --> SynthAudio["Synthesized Audio"]
    SynthAudio --> SynthMFCC["Synthesized Audio MFCC"]
    
    AudioFileMFCC --> DTWAligner["DTWAligner"]
    SynthMFCC --> DTWAligner
    DTWAligner --> RawAlignment["Raw Alignment"]
    RawAlignment --> ABA["AdjustBoundaryAlgorithm"]
    ABA --> SyncMap["SyncMap Object"]
    
    SyncMap --> FormatSelection["Format Selection"]
    FormatSelection --> SyncMapWriter["SyncMap Writer"]
    SyncMapWriter --> OutputFile["Output Sync Map File"]
```

Sources: [aeneas/executetask.py](), [aeneas/task.py]()

### Format-Related Class Structure

```mermaid
classDiagram
    class TextFileFormat {
        +PLAIN
        +PARSED
        +SUBTITLES
        +UNPARSED
        +MPLAIN
        +MUNPARSED
        +ALLOWED_VALUES
    }
    
    class SyncMapFormat {
        +AUD
        +CSV
        +JSON
        +SMIL
        +SRT
        +TEXTGRID
        +VTT
        +ALLOWED_VALUES
    }
    
    class TextFile {
        +file_path
        +file_format
        +fragments_tree
        +read()
        +write()
        +add_fragment()
    }
    
    class TextFragment {
        +identifier
        +language
        +text
        +filtered_text
    }
    
    class SyncMap {
        +fragments_tree
        +output_format
        +read()
        +write()
        +output_html_for_tuning()
    }
    
    class SyncMapFragment {
        +identifier
        +begin
        +end
        +text
        +children
    }
    
    class Task {
        +text_file
        +sync_map
        +configuration
        +output_sync_map_file()
    }
    
    class Tree {
        +value
        +children
        +add_child()
        +get_subtree()
        +vleaves()
    }
    
    TextFile --> TextFileFormat
    SyncMap --> SyncMapFormat
    Task --> TextFile
    Task --> SyncMap
    TextFile --> Tree
    SyncMap --> Tree
    Tree --> TextFragment
    Tree --> SyncMapFragment
```

Sources: [aeneas/textfile.py](), [aeneas/syncmap/__init__.py](), [aeneas/tree.py]()

### Format Specification Parameters

Formats are specified in the task configuration using parameters. Here are the key parameters related to input and output formats:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `is_text_type` | Input text format | `plain`, `unparsed`, `mplain` |
| `os_task_file_format` | Output sync map format | `json`, `smil`, `srt` |
| `is_text_unparsed_id_regex` | Regex pattern for IDs in unparsed XML | `f[0-9]+` |
| `is_text_unparsed_id_sort` | How to sort extracted IDs | `numeric` |
| `is_text_unparsed_class_regex` | Regex pattern for class attributes | `fragment` |
| `os_task_file_smil_audio_ref` | Audio file reference for SMIL output | `audio.mp3` |
| `os_task_file_smil_page_ref` | Page reference for SMIL output | `page.xhtml` |
| `os_task_file_head_tail_format` | Format for head/tail fragments | `stretch` |
| `os_task_file_levels` | Levels to include in multilevel output | `123` |

Sources: [aeneas/task.py](), [aeneas/tools/execute_task.py:300-350]()

## Internal Format Representation

Internally, aeneas represents both text and sync map data using tree structures:

1. **Text representation**: The `TextFile` class contains a tree of `TextFragment` objects
2. **Sync map representation**: The `SyncMap` class contains a tree of `SyncMapFragment` objects

Both structures use the `Tree` class to represent hierarchical relationships, especially important for multilevel formats.

### Tree Structure for Multilevel Content

```mermaid
graph TD
    Root["Root (virtual)"] --> Level1A["Level 1 Fragment 1"]
    Root --> Level1B["Level 1 Fragment 2"]
    
    Level1A --> Level2A["Level 2 Fragment 1"]
    Level1A --> Level2B["Level 2 Fragment 2"]
    
    Level2A --> Level3A["Level 3 Fragment 1"]
    Level2A --> Level3B["Level 3 Fragment 2"]
```

Sources: [aeneas/tree.py](), [aeneas/textfile.py](), [aeneas/syncmap/__init__.py]()

## Multilevel Format Processing

For multilevel formats, aeneas can:
1. Process alignment at each level separately
2. Propagate timing information from higher to lower levels
3. Output sync maps for specific levels or all levels

This capability is especially useful for word-level alignment or creating sync maps with different granularities. The `os_task_file_levels` parameter controls which levels are included in the output sync map.

For example:
- `os_task_file_levels=1`: Include only level 1 fragments
- `os_task_file_levels=123`: Include all three levels
- `os_task_file_levels=13`: Include only levels 1 and 3

The multilevel processing flow is as follows:

```mermaid
graph TD
    InputText["Multilevel Text"] --> ParseText["Parse Text"]
    ParseText --> L1["Level 1 Fragments"]
    ParseText --> L2["Level 2 Fragments"]
    ParseText --> L3["Level 3 Fragments"]
    
    InputAudio["Audio File"] --> L1Process["Level 1 Processing"]
    L1 --> L1Process
    L1Process --> L1Align["Level 1 Alignment"]
    
    L1Align --> L2Process["Level 2 Processing"]
    L2 --> L2Process
    L2Process --> L2Align["Level 2 Alignment"]
    
    L2Align --> L3Process["Level 3 Processing"]
    L3 --> L3Process
    L3Process --> L3Align["Level 3 Alignment"]
    
    L1Align --> LevelSelection["Level Selection\n(os_task_file_levels)"]
    L2Align --> LevelSelection
    L3Align --> LevelSelection
    
    LevelSelection --> OutputSyncMap["Output Sync Map"]
```

Sources: [aeneas/executetask.py](), [aeneas/tools/execute_task.py:143-170]()

## Example Usage

Here's an example of specifying input and output formats in a task configuration:

```python
from aeneas.task import Task

# Plain text input, JSON output
config_string = "task_language=eng|is_text_type=plain|os_task_file_format=json"
task = Task(config_string=config_string)
task.audio_file_path_absolute = "/path/to/audio.mp3"
task.text_file_path_absolute = "/path/to/text.txt"
task.sync_map_file_path_absolute = "/path/to/output.json"
```

Using the command line tool:

```bash
python -m aeneas.tools.execute_task \
    audio.mp3 \
    text.txt \
    "task_language=eng|is_text_type=plain|os_task_file_format=json" \
    output.json
```

For more complex cases like unparsed XML input with SMIL output:

```python
config_string = (
    "task_language=eng|"
    "is_text_type=unparsed|"
    "is_text_unparsed_id_regex=f[0-9]+|"
    "is_text_unparsed_id_sort=numeric|"
    "os_task_file_format=smil|"
    "os_task_file_smil_audio_ref=audio.mp3|"
    "os_task_file_smil_page_ref=page.xhtml"
)
```

Sources: [aeneas/tools/execute_task.py:143-186](), [aeneas/tools/execute_task.py:300-350]()

---

# Page: Text File Formats

# Text File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/globalfunctions.py](aeneas/globalfunctions.py)
- [aeneas/tests/test_globalfunctions.py](aeneas/tests/test_globalfunctions.py)
- [aeneas/tests/test_textfile.py](aeneas/tests/test_textfile.py)
- [aeneas/textfile.py](aeneas/textfile.py)
- [docs/source/_static/execute_job_help.txt](docs/source/_static/execute_job_help.txt)
- [docs/source/_static/execute_task_examples.txt](docs/source/_static/execute_task_examples.txt)
- [docs/source/_static/execute_task_examples_all.txt](docs/source/_static/execute_task_examples_all.txt)
- [docs/source/_static/execute_task_help.txt](docs/source/_static/execute_task_help.txt)
- [docs/source/_static/execute_task_help_arg.txt](docs/source/_static/execute_task_help_arg.txt)
- [docs/source/_static/execute_task_list_parameters.txt](docs/source/_static/execute_task_list_parameters.txt)
- [docs/source/_static/execute_task_list_values.txt](docs/source/_static/execute_task_list_values.txt)
- [docs/source/clitutorial.rst](docs/source/clitutorial.rst)

</details>



This document describes the text file formats supported by the aeneas library for synchronizing text with audio. It covers how different text formats are parsed and structured to prepare them for alignment with audio segments. For information about audio file handling, see [Audio File Handling](#5.2); for information about the output synchronization formats, see [Sync Map Formats](#5.3).

## Text Files in the Synchronization Process

In aeneas, text files serve as one of the primary inputs to the synchronization process. The `TextFile` class processes these files according to their specified format and creates a tree of `TextFragment` objects. These fragments are then synchronized with corresponding audio segments through a process involving Text-to-Speech synthesis and alignment algorithms.

```mermaid
graph TD
    AudioFile["Audio File"] --> ExecuteTask["ExecuteTask"]
    TextFile["TextFile"] --> ExecuteTask
    TextFile --> |"_read_from_file()"| TextFragments["TextFragments"]
    ExecuteTask --> |"produces"| SyncMap["SyncMap"]
    ExecuteTask --> |"uses"| TTS["Text-to-Speech"]
    TTS --> |"synthesizes"| TextFragments
    ExecuteTask --> |"aligns"| DTWAligner["DTW Aligner"]
    DTWAligner --> SyncMap
```

Sources: [aeneas/textfile.py:387-423](), [aeneas/textfile.py:636-670]()

## Supported Text File Formats

Aeneas supports several text file formats defined in the `TextFileFormat` class:

| Format | Description | Use Case |
|--------|-------------|----------|
| PLAIN | One fragment per line | Simple text files |
| PARSED | One fragment per line with identifiers | When explicit fragment IDs are needed |
| SUBTITLES | Fragments separated by blank lines | Multi-line subtitle-like content |
| UNPARSED | XML with fragments identified by attributes | Structured XHTML/XML documents |
| MPLAIN | Multilevel version of PLAIN | Hierarchical synchronization |
| MUNPARSED | Multilevel version of UNPARSED | Hierarchical XML synchronization |

Sources: [aeneas/textfile.py:48-238]()

The following diagram shows how text file formats are processed in the code:

```mermaid
graph TD
    TextFile["TextFile"] --> FormatType["Format Type"]
    FormatType --> PLAIN["TextFileFormat.PLAIN"]
    FormatType --> PARSED["TextFileFormat.PARSED"]
    FormatType --> SUBTITLES["TextFileFormat.SUBTITLES"]
    FormatType --> UNPARSED["TextFileFormat.UNPARSED"]
    FormatType --> MPLAIN["TextFileFormat.MPLAIN"]
    FormatType --> MUNPARSED["TextFileFormat.MUNPARSED"]
    
    TextFile --> ReadFromFile["_read_from_file()"]
    ReadFromFile --> ReadPlain["_read_plain()"]
    ReadFromFile --> ReadParsed["_read_parsed()"]
    ReadFromFile --> ReadSubtitles["_read_subtitles()"]
    ReadFromFile --> ReadUnparsed["_read_unparsed()"]
    ReadFromFile --> ReadMPlain["_read_mplain()"]
    ReadFromFile --> ReadMUnparsed["_read_munparsed()"]
    
    ReadPlain --> Fragments["fragments"]
    ReadParsed --> Fragments
    ReadSubtitles --> Fragments
    ReadUnparsed --> Fragments
    ReadMPlain --> Fragments
    ReadMUnparsed --> Fragments
    
    Fragments --> FragmentsTree["fragments_tree"]
```

Sources: [aeneas/textfile.py:638-666]()

## Detailed Format Descriptions

### PLAIN Format

The PLAIN format contains fragments, one per line, without explicitly-assigned identifiers:

```
Text of the first fragment
Text of the second fragment
Text of the third fragment
```

When using this format, fragment identifiers are automatically generated using the pattern defined in `TextFile.DEFAULT_ID_FORMAT` (default: "f%06d").

Sources: [aeneas/textfile.py:159-168]()

### PARSED Format

The PARSED format contains fragments, one per line, with the syntax `id|text`, where `id` is a non-empty fragment identifier and `text` is the text of the fragment:

```
f001|Text of the first fragment
f002|Text of the second fragment
f003|Text of the third fragment
```

Sources: [aeneas/textfile.py:146-157]()

### SUBTITLES Format

The SUBTITLES format contains fragments where each fragment is contained in one or more consecutive lines, separated by (at least) a blank line, without explicitly-assigned identifiers:

```
Fragment on a single row

Fragment on two rows
because it is quite long

Another one liner
```

This format is useful when outputting to subtitle formats like SRT, TTML, or VTT and you want to preserve multiline fragments in the output.

Sources: [aeneas/textfile.py:170-189]()

### UNPARSED Format

The UNPARSED format is a well-formed HTML/XHTML file, where the text fragments have already been marked up:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
 <body>
  <div id="divTitle">
   <h1><span class="ra" id="f001">I</span></h1>
  </div>
  <div id="divSonnet">
   <p>
    <span class="ra" id="f002">From fairest creatures we desire increase,</span>
    <span class="ra" id="f003">That thereby beauty's rose might never die,</span>
   </p>
  </div>
 </body>
</html>
```

The text fragments are extracted by matching the `id` and/or `class` attributes of each element with provided regular expressions.

Sources: [aeneas/textfile.py:191-232]()

### MPLAIN Format

The MPLAIN format is the multilevel version of the PLAIN format:

```
First sentence of Paragraph One.
Second sentence of Paragraph One.

First sentence of Paragraph Two.

First sentence of Paragraph Three.
Second sentence of Paragraph Three.
Third sentence of Paragraph Three.
```

Paragraphs are separated by (at least) a blank line, sentences are on different lines, and words are recognized automatically.

Sources: [aeneas/textfile.py:53-92]()

### MUNPARSED Format

The MUNPARSED format is the multilevel version of the UNPARSED format:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml">
 <body>
  <div id="divSonnet">
   <p class="stanza" id="p000002">
    <span id="p000002s000001">
     <span id="p000002s000001w000001">From</span>
     <span id="p000002s000001w000002">fairest</span>
     <span id="p000002s000001w000003">creatures</span>
    </span>
    <span id="p000002s000002">
     <span id="p000002s000002w000001">That</span>
     <span id="p000002s000002w000002">thereby</span>
     <span id="p000002s000002w000003">beauty's</span>
    </span>
   </p>
  </div>
 </body>
</html>
```

This format contains fragments on three levels: paragraph, sentence, and word.

Sources: [aeneas/textfile.py:94-144]()

## Format-Specific Parameters

Some text formats require additional parameters to be properly parsed. These parameters are passed to the `TextFile` constructor as a dictionary.

### Parameters for UNPARSED Format

| Parameter | Description |
|-----------|-------------|
| `is_text_unparsed_id_regex` | Regular expression for matching `id` attributes |
| `is_text_unparsed_class_regex` | Regular expression for matching `class` attributes |
| `is_text_unparsed_id_sort` | Algorithm to sort matched elements (`unsorted`, `lexicographic`, or `numeric`) |

Example parameter string:

```
is_text_unparsed_id_regex=f[0-9]+|is_text_unparsed_class_regex=ra|is_text_unparsed_id_sort=numeric
```

Sources: [aeneas/tests/test_textfile.py:49-56](), [docs/source/clitutorial.rst:275-290]()

### Parameters for MUNPARSED Format

| Parameter | Description |
|-----------|-------------|
| `is_text_munparsed_l1_id_regex` | Regular expression for matching level 1 (paragraph) `id` attributes |
| `is_text_munparsed_l2_id_regex` | Regular expression for matching level 2 (sentence) `id` attributes |
| `is_text_munparsed_l3_id_regex` | Regular expression for matching level 3 (word) `id` attributes |

Example parameter string:

```
is_text_munparsed_l1_id_regex=p[0-9]+|is_text_munparsed_l2_id_regex=p[0-9]+s[0-9]+|is_text_munparsed_l3_id_regex=p[0-9]+s[0-9]+w[0-9]+
```

Sources: [aeneas/tests/test_textfile.py:49-56](), [docs/source/clitutorial.rst:297-300]()

## Working with Multilevel Text

Multilevel text formats (MPLAIN, MUNPARSED) enable hierarchical synchronization with three levels: paragraphs, sentences, and words. This hierarchical structure is represented as a tree in the code:

```mermaid
graph TD
    Root["Root Node"] --> P1["Paragraph (p000001)"]
    Root --> P2["Paragraph (p000002)"]
    
    P1 --> S1["Sentence (p000001s000001)"]
    P1 --> S2["Sentence (p000001s000002)"]
    
    S1 --> W1["Word (p000001s000001w000001)"]
    S1 --> W2["Word (p000001s000001w000002)"]
    S1 --> W3["Word (p000001s000001w000003)"]
    
    S2 --> W4["Word (p000001s000002w000001)"]
    S2 --> W5["Word (p000001s000002w000002)"]
    
    P2 --> S3["Sentence (p000002s000001)"]
    
    S3 --> W6["Word (p000002s000001w000001)"]
    S3 --> W7["Word (p000002s000001w000002)"]
```

This structure is particularly useful for word-level synchronization, as it provides more accurate timings by leveraging the natural hierarchy of text.

Sources: [aeneas/textfile.py:688-754](), [aeneas/textfile.py:768-849]()

## TextFile and TextFragment Classes

The text processing system in aeneas is built around two primary classes: `TextFile` and `TextFragment`. The `TextFile` class manages a tree of `TextFragment` objects, representing the hierarchical structure of the text.

```mermaid
classDiagram
    class TextFile {
        +file_path: string
        +file_format: TextFileFormat
        +parameters: dict
        +fragments_tree: Tree
        +add_fragment(fragment, as_last)
        +get_subtree(root)
        +set_language(language)
        +clear()
        +read_from_list(lines)
    }
    
    class TextFragment {
        +identifier: string
        +language: Language
        +lines: list~string~
        +filtered_lines: list~string~
        +text: string
        +filtered_text: string
        +characters: int
        +chars: int
    }
    
    class Tree {
        +value: object
        +children: list~Tree~
        +add_child(tree, as_last)
        +pre: list~Tree~
        +leaves: list~Tree~
    }
    
    TextFile --> Tree: fragments_tree
    Tree --> TextFragment: value
    Tree --> Tree: children
```

Sources: [aeneas/textfile.py:241-385](), [aeneas/textfile.py:406-597]()

## Text File Processing Workflow

The following diagram shows the process of reading and parsing text files in aeneas:

```mermaid
sequenceDiagram
    participant User
    participant TextFile
    participant Parser
    participant TextFragment
    
    User->>TextFile: create(file_path, file_format, parameters)
    TextFile->>TextFile: _read_from_file()
    TextFile->>Parser: select parser based on format
    Parser->>TextFile: parse file and create fragments
    TextFile->>TextFragment: create fragments
    TextFile->>TextFile: build fragments_tree
    TextFile-->>User: return TextFile object with fragments
```

Sources: [aeneas/textfile.py:636-670]()

## Best Practices for Text File Formats

### Choosing the Right Format

| Format | Best Used When |
|--------|----------------|
| PLAIN | You have simple text, one fragment per line |
| PARSED | You need explicit control over fragment identifiers |
| SUBTITLES | You have multiline fragments separated by blank lines |
| UNPARSED | You're working with HTML/XHTML documents |
| MPLAIN | You need hierarchical synchronization with plain text |
| MUNPARSED | You need hierarchical synchronization with HTML/XHTML |

### For Word-Level Synchronization

If you need word-level synchronization, consider:

1. Using multilevel formats (MPLAIN, MUNPARSED)
2. Enabling MFCC nonspeech masking
3. Using better TTS engines (Festival, AWS, or Nuance)

You can enable word-level presets using the `--presets-word` switch in the CLI tool:

```
python -m aeneas.tools.execute_task --example-words-multilevel --presets-word
```

For multilevel formats, you can specify which levels to include in the output using the `os_task_file_levels` parameter.

Sources: [docs/source/clitutorial.rst:305-373]()

## Text Filtering Options

The `TextFile` class also supports filtering text for alignment purposes through two main mechanisms:

1. **Regular Expression Filtering**: Using the `is_text_file_ignore_regex` parameter, you can specify patterns of text to ignore during alignment.

2. **Transliteration**: Using the `is_text_file_transliterate_map` parameter, you can provide a transliteration map to convert characters for better TTS pronunciation.

These filters are applied to create the `filtered_lines` in each `TextFragment`, which are used during the alignment process while preserving the original text for output.

Sources: [aeneas/textfile.py:371-385](), [aeneas/tests/test_textfile.py:486-562]()

---

# Page: Audio File Handling

# Audio File Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/audiofile.py](aeneas/audiofile.py)
- [aeneas/tests/long_test_task_parameters.py](aeneas/tests/long_test_task_parameters.py)
- [aeneas/tests/res/audioformats/exact.5600.16000.wav](aeneas/tests/res/audioformats/exact.5600.16000.wav)
- [aeneas/tests/res/inputtext/exact.5600.16000.munparsed.xhtml](aeneas/tests/res/inputtext/exact.5600.16000.munparsed.xhtml)
- [aeneas/tests/test_audiofile.py](aeneas/tests/test_audiofile.py)
- [aeneas/tests/tool_test_read_audio.py](aeneas/tests/tool_test_read_audio.py)
- [aeneas/tools/read_audio.py](aeneas/tools/read_audio.py)

</details>



The aeneas system processes audio files to synchronize them with text. This page documents the audio file handling component of the system, which is responsible for reading, analyzing, converting, and manipulating audio files in various formats.

For information about text file processing, see [Text File Formats](#5.1). For details about the alignment algorithms, see [Audio Processing](#3.2).

## Overview

The audio file handling subsystem is primarily implemented through the `AudioFile` class, which provides a unified interface for working with audio files of different formats. It can extract properties from audio files, load audio samples into memory, manipulate these samples, and write them back to disk.

```mermaid
graph TD
    subgraph "Audio File Handling"
        AudioFile["AudioFile Class"]
        AF_Properties["Audio Properties<br/>- length<br/>- format<br/>- sample rate<br/>- channels"]
        AF_Samples["Audio Samples<br/>(NumPy array)"]
        AudioFile --> AF_Properties
        AudioFile --> AF_Samples
    end
    
    subgraph "External Dependencies"
        FFProbe["FFPROBEWrapper<br/>(audio file probe)"]
        FFMpeg["FFMPEGWrapper<br/>(audio converter)"]
        SciPyWav["SciPy wavfile<br/>(WAV read/write)"]
        NumPy["NumPy<br/>(array operations)"]
    end
    
    AudioFile --> FFProbe
    AudioFile --> FFMpeg
    AudioFile --> SciPyWav
    AudioFile --> NumPy
    
    User([User]) --> AudioFile
```

Sources: [aeneas/audiofile.py:84-123]()

## Supported Audio Formats

The `AudioFile` class supports a wide range of audio formats through FFmpeg and FFprobe. Here's a list of common supported file extensions:

| Category | File Extensions |
|----------|----------------|
| Uncompressed | wav, pcm, au, raw |
| Compressed Lossy | mp3, mp4, m4a, aac, ogg, opus, flac, wma |
| Compressed Lossless | flac, alac, ape |
| Video with Audio | mp4, mkv, avi, mov, webm, flv |
| Other | mid, midi, gsm, amr, vox |

The full list includes over 70 different file extensions, making the system highly flexible in terms of input formats.

Sources: [aeneas/audiofile.py:125-193]()

## Audio File Processing Workflow

The typical workflow for processing an audio file in aeneas involves the following steps:

```mermaid
flowchart TD
    Start([Start]) --> CreateAF["Create AudioFile object<br/>with file path"]
    CreateAF --> ReadProps["Read properties using<br/>FFprobe"]
    ReadProps --> Convert{"Needs<br/>conversion?"}
    Convert -->|"Yes"| ConvertAudio["Convert to PCM16 mono WAV<br/>using FFmpeg"]
    Convert -->|"No"| LoadDirect["Load audio samples<br/>directly"]
    ConvertAudio --> ReadSamples["Read audio samples<br/>from temporary WAV"]
    LoadDirect --> ProcessSamples["Process audio samples<br/>(trim, reverse, etc.)"]
    ReadSamples --> ProcessSamples
    ProcessSamples --> UseSamples["Use samples for<br/>alignment"]
    UseSamples --> End([End])

    subgraph "Memory Management"
        Allocate["Preallocate memory<br/>for audio samples"]
        AddSamples["Add more samples<br/>(if needed)"]
        Minimize["Minimize memory<br/>after processing"]
        Allocate --> AddSamples --> Minimize
    end
    
    ProcessSamples -.-> Allocate
```

Sources: [aeneas/audiofile.py:378-458](), [aeneas/audiofile.py:466-518](), [aeneas/audiofile.py:519-606]()

## Core Components

### AudioFile Class

The `AudioFile` class is the main component for audio file handling. It provides methods to:
- Read audio file properties
- Load audio samples into memory
- Manipulate audio samples (append, reverse, trim)
- Write audio samples to file

```mermaid
classDiagram
    class AudioFile {
        +file_path: string
        +file_format: tuple
        +file_size: int
        +audio_length: TimeValue
        +audio_format: string
        +audio_sample_rate: int
        +audio_channels: int
        +read_properties()
        +read_samples_from_file()
        +add_samples(samples, reverse)
        +reverse()
        +trim(begin, length)
        +write(file_path)
        +clear_data()
        +preallocate_memory(capacity)
        +minimize_memory()
    }
    
    class FFMPEGWrapper {
        +convert()
    }
    
    class FFPROBEWrapper {
        +read_properties()
    }
    
    AudioFile --> FFMPEGWrapper: uses
    AudioFile --> FFPROBEWrapper: uses
```

Sources: [aeneas/audiofile.py:84-654]()

### Audio File Properties

The `AudioFile` class extracts and stores several properties from audio files:

| Property | Description | Accessor |
|----------|-------------|----------|
| file_path | Path to the audio file | `file_path` |
| file_size | Size of the file in bytes | `file_size` |
| audio_length | Duration of the audio in seconds | `audio_length` |
| audio_format | Format of the audio (codec) | `audio_format` |
| audio_sample_rate | Sample rate in Hz | `audio_sample_rate` |
| audio_channels | Number of audio channels | `audio_channels` |
| audio_samples | NumPy array of audio samples | `audio_samples` |

Sources: [aeneas/audiofile.py:231-329]()

### Audio Sample Handling

The `AudioFile` class internally represents audio samples as a NumPy array of float64 values in the range [-1.0, 1.0]. This representation allows for easy manipulation of the audio data.

Key operations on audio samples include:

1. **Loading**: Converting original format to PCM16 mono WAV and loading into memory
2. **Appending**: Adding more samples to the end of existing samples
3. **Reversing**: Flipping the sample array
4. **Trimming**: Extracting a portion of the audio based on time boundaries
5. **Writing**: Saving samples to a WAV file

Sources: [aeneas/audiofile.py:328-631]()

## Memory Management

The `AudioFile` class includes features for efficient memory management when working with audio samples:

```mermaid
flowchart TD
    Init["Initialize AudioFile"] --> Prealloc{"Preallocate<br/>memory?"}
    Prealloc -->|"Yes"| AllocateInit["Preallocate memory<br/>with initial capacity"]
    Prealloc -->|"No"| LazyAlloc["Allocate on first<br/>add_samples() call"]
    
    AllocateInit --> AddSamples["add_samples()"]
    LazyAlloc --> AddSamples
    
    AddSamples --> CheckCapacity{"Enough<br/>capacity?"}
    CheckCapacity -->|"Yes"| AppendToBuffer["Append to<br/>existing buffer"]
    CheckCapacity -->|"No"| DoubleCapacity["Double capacity<br/>and reallocate"]
    
    DoubleCapacity --> AppendToBuffer
    AppendToBuffer --> MoreSamples{"More<br/>samples?"}
    
    MoreSamples -->|"Yes"| AddSamples
    MoreSamples -->|"No"| Minimize["minimize_memory()<br/>to reduce<br/>memory footprint"]
```

Sources: [aeneas/audiofile.py:466-518](), [aeneas/audiofile.py:519-547]()

## Error Handling

The audio file handling subsystem defines several custom exception classes to handle specific error scenarios:

| Exception | Description |
|-----------|-------------|
| `AudioFileConverterError` | Raised when the audio converter (ffmpeg) cannot be executed |
| `AudioFileNotInitializedError` | Raised when trying to access audio samples before they're loaded |
| `AudioFileProbeError` | Raised when the audio probe (ffprobe) cannot be executed |
| `AudioFileUnsupportedFormatError` | Raised when the audio format cannot be decoded |

Sources: [aeneas/audiofile.py:54-81]()

## Common Operations

### Reading Audio Properties

To read the properties of an audio file without loading its samples:

```python
audiofile = AudioFile("path/to/audio.mp3")
audiofile.read_properties()
print(audiofile.audio_length)     # Duration in seconds
print(audiofile.audio_format)     # Audio codec
print(audiofile.audio_sample_rate) # Sample rate in Hz
```

Sources: [aeneas/audiofile.py:330-376](), [aeneas/tools/read_audio.py:63-80]()

### Loading and Processing Audio

To load an audio file, manipulate it, and save it:

```python
# Load audio
audiofile = AudioFile("path/to/audio.mp3")
audiofile.read_samples_from_file()

# Manipulate audio
audiofile.trim(begin=TimeValue("10.0"), length=TimeValue("30.0"))
audiofile.reverse()

# Save to file
audiofile.write("path/to/output.wav")
```

Sources: [aeneas/audiofile.py:566-630]()

## Audio File Conversion

If an audio file is not in PCM16 mono WAV format with the correct sample rate, it is automatically converted using FFmpeg before loading the samples. This ensures that all audio processing operates on a standardized format.

```mermaid
flowchart LR
    Input["Input Audio File<br/>(any format)"] --> CheckFormat{"Is PCM16<br/>mono WAV?"}
    
    CheckFormat -->|"Yes"| DirectRead["Read directly<br/>with SciPy wavfile"]
    CheckFormat -->|"No"| Convert["Convert with FFmpeg<br/>to PCM16 mono WAV"]
    
    Convert --> TempFile["Temporary WAV file"]
    TempFile --> ReadSamples["Read samples<br/>with SciPy wavfile"]
    DirectRead --> ReadSamples
    
    ReadSamples --> ProcessSamples["Process samples"]
    ProcessSamples --> DeleteTemp["Delete temporary file<br/>(if created)"]
```

Sources: [aeneas/audiofile.py:378-458]()

## Implementation Details

### Internal Sample Representation

The `AudioFile` class stores audio samples as a NumPy array of float64 values normalized to the range [-1.0, 1.0], regardless of the original audio format. 

When reading from a WAV file (which typically uses int16 samples in the range [-32768, 32767]), the values are normalized by dividing by 32768. When writing to a WAV file, the values are denormalized by multiplying by 32768 and converting to int16.

Sources: [aeneas/audiofile.py:444-447](), [aeneas/audiofile.py:623-627]()

### Memory Optimization

The `AudioFile` class implements an amortized memory allocation strategy to efficiently handle audio samples:

1. Memory is allocated in chunks to avoid frequent reallocations
2. When adding samples requires more memory than available, the capacity is doubled
3. After processing is complete, the `minimize_memory()` method can be called to shrink the array to the actual size needed

Sources: [aeneas/audiofile.py:466-518]()

## Command-Line Tools

The `read_audio` tool allows users to read and display audio file properties from the command line:

```bash
python -m aeneas.tools.read_audio audio_file.mp3
```

Adding the `-f` (or `--full`) flag will also load the audio samples:

```bash
python -m aeneas.tools.read_audio -f audio_file.mp3
```

Sources: [aeneas/tools/read_audio.py:24-100]()

## Integration with Other Components

The `AudioFile` class is primarily used by the audio processing components for alignment. It provides the raw audio data needed for creating MFCC features used in the forced alignment process.

```mermaid
flowchart TD
    Task["Task"] --> ExecuteTask["ExecuteTask"]
    ExecuteTask --> AudioFile["AudioFile"]
    AudioFile --> AudioFileMFCC["AudioFileMFCC"]
    AudioFileMFCC --> ExtractMFCC["Extract MFCC<br/>features"]
    ExtractMFCC --> DTWAligner["DTWAligner"]
    
    subgraph "Audio File Handling"
        AudioFile
    end
    
    subgraph "Audio Processing"
        AudioFileMFCC
        ExtractMFCC
    end
    
    subgraph "Alignment"
        DTWAligner
    end
```

Sources: [aeneas/audiofile.py:84-123]()

## Additional Audio Manipulation Options

The `AudioFile` class provides several methods for manipulating audio data:

1. **Trim**: Extract a portion of the audio using the `trim(begin, length)` method
2. **Reverse**: Reverse the audio data using the `reverse()` method
3. **Add samples**: Append new samples to the existing audio using the `add_samples(samples, reverse)` method
4. **Clear data**: Free memory by calling the `clear_data()` method

These operations are used by various parts of the aeneas system, particularly when working with audio samples for text-to-speech and alignment.

Sources: [aeneas/audiofile.py:519-642]()

---

# Page: Sync Map Formats

# Sync Map Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/syncmap/__init__.py](aeneas/syncmap/__init__.py)
- [aeneas/syncmap/fragment.py](aeneas/syncmap/fragment.py)
- [aeneas/tests/test_syncmap.py](aeneas/tests/test_syncmap.py)
- [aeneas/tests/test_syncmap_all.py](aeneas/tests/test_syncmap_all.py)
- [aeneas/tests/test_task.py](aeneas/tests/test_task.py)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [docs/source/changelog.rst](docs/source/changelog.rst)

</details>



This document provides a comprehensive overview of the sync map formats supported by the aeneas library. Sync maps are the primary output of the aeneas forced alignment process, mapping text fragments to their corresponding time intervals in an audio file.

For information about the text file formats that can be used as input, see [Text File Formats](#5.1).

## Sync Map Structure

A sync map in aeneas connects text fragments to time intervals in an audio file. Internally, sync maps are represented as hierarchical trees of fragments, with each fragment associating a text segment with its corresponding time in the audio.

```mermaid
classDiagram
    class SyncMap {
        +fragments_tree: Tree
        +is_single_level
        +fragments
        +leaves()
        +read()
        +write()
    }
    
    class SyncMapFragment {
        +text_fragment: TextFragment
        +interval: TimeInterval
        +fragment_type: int
        +confidence: float
        +begin: TimeValue
        +end: TimeValue
        +length: TimeValue
        +identifier: string
        +text: string
    }
    
    class TextFragment {
        +identifier: string
        +language: Language
        +lines: list
        +chars: int
    }
    
    class TimeInterval {
        +begin: TimeValue
        +end: TimeValue
        +length: TimeValue
    }
    
    SyncMap "1" *-- "*" SyncMapFragment: contains
    SyncMapFragment --> TextFragment: references
    SyncMapFragment --> TimeInterval: has
```

Sources: [aeneas/syncmap/__init__.py:31-517](), [aeneas/syncmap/fragment.py:33-387]()

## Supported Output Formats

Aeneas supports a wide range of sync map output formats, organized by their typical application areas:

```mermaid
flowchart TD
    SM["SyncMap"] --> R["Research"]
    SM --> DP["Digital Publishing"]
    SM --> CC["Closed Captioning"]
    SM --> W["Web"]
    SM --> FP["Further Processing"]
    
    R --> AUD["AUD (Audacity)"]
    R --> EAF["EAF (ELAN)"]
    R --> TG["TEXTGRID (Praat)"]
    R --> TGS["TEXTGRID_SHORT (Praat)"]
    
    DP --> SMIL["SMIL (EPUB 3)"]
    SMIL --> SMILH["SMILH (Human-readable)"]
    SMIL --> SMILM["SMILM (Machine-readable)"]
    
    CC --> SRT["SRT (SubRip)"]
    CC --> SBV["SBV (SubViewer with newline)"]
    CC --> SUB["SUB (SubViewer with [br])"]
    CC --> TTML["TTML/DFXP"]
    CC --> VTT["VTT (WebVTT)"]
    
    W --> JSON["JSON"]
    W --> RBSE["RBSE (Legacy JSON)"]
    
    FP --> CSV["CSV"]
    CSV --> CSVM["CSVM (Machine-readable)"]
    CSV --> CSVH["CSVH (Human-readable)"]
    
    FP --> SSV["SSV"]
    SSV --> SSVM["SSVM (Machine-readable)"]
    SSV --> SSVH["SSVH (Human-readable)"]
    
    FP --> TSV["TSV"]
    TSV --> TSVM["TSVM (Machine-readable)"]
    TSV --> TSVH["TSVH (Human-readable)"]
    
    FP --> TXT["TXT"]
    TXT --> TXTM["TXTM (Machine-readable)"]
    TXT --> TXTH["TXTH (Human-readable)"]
    
    FP --> XML["XML"]
    FP --> XMLL["XML_LEGACY"]
```

Sources: [README.md:50-56](), [aeneas/syncmap/__init__.py:84-95](), [docs/source/changelog.rst:37-48](), [docs/source/changelog.rst:322-326]()

### Format Descriptions

#### Research Formats

- **AUD**: Audacity label format, suitable for audio editing applications
- **EAF**: ELAN annotation format, used in linguistic research
- **TEXTGRID**: Praat long TextGrid format for phonetic analysis
- **TEXTGRID_SHORT**: Praat short TextGrid format (more compact)

#### Digital Publishing Formats

- **SMIL**: Synchronized Multimedia Integration Language for EPUB 3 (alias of SMILH)
  - **SMILH**: SMIL with human-readable time values
  - **SMILM**: SMIL with machine-readable time values

#### Closed Captioning Formats

- **SRT**: SubRip format, widely used for subtitles
- **SBV**: SubViewer format with newlines, used by YouTube
- **SUB**: SubViewer format with `[br]` tags
- **TTML/DFXP**: Timed Text Markup Language/Distribution Format Exchange Profile
- **VTT**: Web Video Text Tracks format (WebVTT)

#### Web Formats

- **JSON**: JavaScript Object Notation, useful for web applications
- **RBSE**: Legacy JSON format (deprecated)

#### Further Processing Formats

- **CSV/CSVM/CSVH**: Comma-separated values (machine-readable or human-readable)
- **SSV/SSVM/SSVH**: Space-separated values
- **TSV/TSVM/TSVH**: Tab-separated values
- **TXT/TXTM/TXTH**: Plain text
- **XML**: Extensible Markup Language
- **XML_LEGACY**: Legacy XML format (deprecated)

Sources: [docs/source/changelog.rst:37-48](), [docs/source/changelog.rst:322-326]()

## Reading and Writing Sync Maps

Aeneas provides a consistent interface for reading and writing sync maps in different formats.

### Reading Sync Maps

```mermaid
flowchart LR
    InputFile["Input File\n(any format)"] --> Reader["Format-specific\nReader"]
    Reader --> Parser["parse(input_text)"]
    Parser --> SM["SyncMap\n(internal representation)"]
```

The `read()` method loads a sync map from a file:

```python
sync_map = SyncMap()
sync_map.read(
    sync_map_format=SyncMapFormat.JSON,
    input_file_path="path/to/input.json",
    parameters=None
)
```

Sources: [aeneas/syncmap/__init__.py:370-416]()

### Writing Sync Maps

```mermaid
flowchart LR
    SM["SyncMap\n(internal representation)"] --> SelectLevels["Select Levels\n(optional)"]
    SelectLevels --> SetHeadTail["Set Head/Tail Format\n(optional)"]
    SetHeadTail --> Writer["Format-specific\nWriter"]
    Writer --> OutputFile["Output File\n(selected format)"]
```

The `write()` method saves a sync map to a file:

```python
sync_map.write(
    sync_map_format=SyncMapFormat.JSON,
    output_file_path="path/to/output.json",
    parameters=None
)
```

Sources: [aeneas/syncmap/__init__.py:417-516]()

## Format-Specific Requirements

Some formats require additional parameters:

### SMIL Format

The SMIL format requires two parameters:
- `os_task_file_smil_audio_ref`: Reference to the audio file
- `os_task_file_smil_page_ref`: Reference to the text file (XHTML)

```python
parameters = {
    "os_task_file_smil_audio_ref": "audio.mp3",
    "os_task_file_smil_page_ref": "text.xhtml"
}
```

Sources: [aeneas/tests/test_syncmap.py:302-317]()

### TTML Format

The TTML format accepts an optional language parameter:
- `syncmap_language`: Language code (e.g., `Language.ENG`)

Sources: [aeneas/tests/test_syncmap.py:319-326]()

## Head and Tail Handling

Sync maps can include special HEAD and TAIL fragments representing the beginning and end of the audio file. When writing, you can control how these are handled:

```mermaid
flowchart TD
    SyncMap["SyncMap with HEAD and TAIL"] --> FormatChoice{"os_task_file_head_tail_format"}
    FormatChoice -->|"ADD"| AddFormat["Include HEAD and TAIL\nas regular fragments"]
    FormatChoice -->|"STRETCH"| StretchFormat["Stretch first and last\nfragments to include\nHEAD and TAIL times"]
    FormatChoice -->|"REMOVE (default)"| RemoveFormat["Remove HEAD and TAIL\nfrom output"]
```

Sources: [aeneas/syncmap/__init__.py:447-476]()

## Multilevel Sync Maps

Aeneas supports hierarchical sync maps with multiple levels (e.g., paragraphs containing sentences containing words). When writing a multilevel sync map, you can select which levels to include:

```python
parameters = {
    "os_task_file_levels": "123"  # Include levels 1, 2, and 3
}
```

Sources: [aeneas/syncmap/__init__.py:432-446]()

## Manual Fine-Tuning

Aeneas includes functionality to generate an HTML file for manually fine-tuning the sync map:

```python
sync_map.output_html_for_tuning(
    audio_file_path="path/to/audio.mp3",
    output_file_path="path/to/finetune.html",
    parameters={"os_task_file_format": "json"}
)
```

This generates an HTML file with JavaScript code that allows interactive adjustment of fragment timings.

Sources: [aeneas/syncmap/__init__.py:309-368](), [docs/source/changelog.rst:296-298]()

## Fragment Types

Sync map fragments can have different types:

| Fragment Type | Value | Description |
|---------------|-------|-------------|
| REGULAR       | 0     | Standard text fragment |
| HEAD          | 1     | Beginning of audio (non-speech portion) |
| TAIL          | 2     | End of audio (non-speech portion) |
| NONSPEECH     | 3     | Non-speech segment within the audio |

The fragment type affects how the fragment is handled when writing sync maps, particularly with respect to the head/tail format option.

Sources: [aeneas/syncmap/fragment.py:49-62]()

## Output Format Examples

To see examples of the different sync map formats, you can run:

```bash
python -m aeneas.tools.execute_task --examples
```

This will show various examples demonstrating different input and output formats.

Sources: [aeneas/tools/execute_task.py:69-393]()

## Working with Sync Maps Programmatically

Here's an example of creating a sync map, adding fragments, and writing it to a file:

```python
from aeneas.exacttiming import TimeValue
from aeneas.language import Language
from aeneas.syncmap import SyncMap, SyncMapFormat, SyncMapFragment
from aeneas.textfile import TextFragment

# Create a sync map
sync_map = SyncMap()

# Add fragments
fragment1 = TextFragment("f001", Language.ENG, ["Fragment 1"])
sync_map.add_fragment(
    SyncMapFragment(
        text_fragment=fragment1,
        begin=TimeValue("0.000"),
        end=TimeValue("12.345")
    )
)

fragment2 = TextFragment("f002", Language.ENG, ["Fragment 2"])
sync_map.add_fragment(
    SyncMapFragment(
        text_fragment=fragment2,
        begin=TimeValue("12.345"),
        end=TimeValue("23.456")
    )
)

# Write to file
sync_map.write(
    sync_map_format=SyncMapFormat.JSON,
    output_file_path="output.json"
)
```

Sources: [aeneas/tests/test_task.py:42-53](), [aeneas/tests/test_syncmap.py:72-142]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/downloader.py](aeneas/downloader.py)
- [aeneas/tests/net_test_downloader.py](aeneas/tests/net_test_downloader.py)
- [aeneas/tools/abstract_cli_program.py](aeneas/tools/abstract_cli_program.py)
- [aeneas/tools/download.py](aeneas/tools/download.py)
- [docs/source/_static/execute_job_help.txt](docs/source/_static/execute_job_help.txt)
- [docs/source/_static/execute_task_examples.txt](docs/source/_static/execute_task_examples.txt)
- [docs/source/_static/execute_task_examples_all.txt](docs/source/_static/execute_task_examples_all.txt)
- [docs/source/_static/execute_task_help.txt](docs/source/_static/execute_task_help.txt)
- [docs/source/_static/execute_task_help_arg.txt](docs/source/_static/execute_task_help_arg.txt)
- [docs/source/_static/execute_task_list_parameters.txt](docs/source/_static/execute_task_list_parameters.txt)
- [docs/source/_static/execute_task_list_values.txt](docs/source/_static/execute_task_list_values.txt)
- [docs/source/clitutorial.rst](docs/source/clitutorial.rst)

</details>



This document provides comprehensive documentation for the command line tools available in the aeneas package. The command line interface (CLI) allows users to access and control aeneas functionality through terminal commands without writing Python code. For information about using aeneas as a Python library, see [Python API](#2.1).

## CLI Architecture Overview

All command line tools in aeneas are built on a common foundation that handles argument parsing, help display, logging, and error management. The diagram below illustrates the architecture of the CLI system:

```mermaid
classDiagram
    class AbstractCLIProgram {
        +NAME
        +HELP
        +run(arguments)
        +perform_command()
        +print_help()
        +print_error()
        +print_info()
        +exit(code)
    }
    
    class ExecuteTaskCLI {
        +NAME = "execute_task"
        +HELP
        +perform_command()
        +check_input_parameters()
        +process_task()
    }
    
    class ExecuteJobCLI {
        +NAME = "execute_job"
        +HELP
        +perform_command()
        +validate_job_container()
        +process_job()
    }
    
    class DownloadCLI {
        +NAME = "download"
        +HELP
        +perform_command()
    }
    
    AbstractCLIProgram <|-- ExecuteTaskCLI
    AbstractCLIProgram <|-- ExecuteJobCLI
    AbstractCLIProgram <|-- DownloadCLI
    
    note for AbstractCLIProgram "Base class for all CLI tools"
    note for ExecuteTaskCLI "Processes a single synchronization task"
    note for ExecuteJobCLI "Processes multiple tasks as a batch job"
    note for DownloadCLI "Downloads media from external sources"
```

Sources: [aeneas/tools/abstract_cli_program.py:43-457]()

The `AbstractCLIProgram` class provides common functionality that all CLI tools inherit, including:

- Argument parsing and command execution
- Help message generation
- Verbosity control and logging
- Error handling and reporting
- File validation utilities

## Common CLI Features

All aeneas command line tools share these common features and options:

### Standard Help Commands

```
-h                  # Print short help message
--help              # Print detailed help message
--version           # Print program name and version information
--help-rconf        # List all runtime configuration parameters
```

### Verbosity and Logging Options

```
-v, --verbose       # Enable verbose output to console
-vv, --very-verbose # Enable more detailed verbose output with timestamps
-l, --log           # Log output to a temporary file
-l=FILE, --log=FILE # Log output to a specific file
```

### Runtime Configuration

```
-r=CONF, --runtime-configuration=CONF # Apply custom runtime configuration
```

The runtime configuration allows fine-tuning of various processing parameters. Runtime configuration strings use a `key1=value1|key2=value2` format.

Sources: [aeneas/tools/abstract_cli_program.py:84-107](), [aeneas/tools/abstract_cli_program.py:278-322](), [docs/source/clitutorial.rst:434-546]()

## Primary CLI Tools

### execute_task

The `execute_task` tool is the primary interface for processing a single audio-text synchronization task. It takes an audio file, a text file, configuration parameters, and produces a synchronized map output file.

#### Basic Usage

```
python -m aeneas.tools.execute_task AUDIO_FILE TEXT_FILE CONFIG_STRING OUTPUT_FILE [OPTIONS]
```

For YouTube audio sources:
```
python -m aeneas.tools.execute_task YOUTUBE_URL TEXT_FILE CONFIG_STRING OUTPUT_FILE -y [OPTIONS]
```

#### Key Options

- `--skip-validator`: Skip validation of the configuration string
- `--rate`: Print the rate (characters per second) of each fragment
- `--zero`: Print fragments with zero duration
- `--output-html`: Generate an HTML file for fine-tuning
- `--presets-word`: Apply presets for word-level alignment
- `-y, --youtube`: Download audio from YouTube instead of using a local file

#### Configuration Parameters

The CONFIG_STRING parameter uses a pipe-separated format:

```
key1=value1|key2=value2|key3=value3
```

Common parameters include:

- `is_text_type`: Format of the text file (plain, parsed, subtitles, etc.)
- `task_language`: Language of the text (e.g., eng, ita, deu)
- `os_task_file_format`: Format of the output sync map file (json, smil, srt, etc.)

To list all available parameters:
```
python -m aeneas.tools.execute_task --list-parameters
```

To list values for a specific parameter:
```
python -m aeneas.tools.execute_task --list-values=PARAM
```

#### Built-in Examples

The tool includes many built-in examples that can be run to demonstrate various features:

```
python -m aeneas.tools.execute_task --examples      # List basic examples
python -m aeneas.tools.execute_task --examples-all  # List all examples
python -m aeneas.tools.execute_task --example-json  # Run a specific example
```

Sources: [docs/source/clitutorial.rst:86-432](), [docs/source/_static/execute_task_help.txt:1-38](), [docs/source/_static/execute_task_help_arg.txt:1-59]()

### execute_job

The `execute_job` tool processes multiple synchronization tasks as a batch job. It takes a container (ZIP file or directory) with multiple audio and text files plus a configuration file.

#### Basic Usage

```
python -m aeneas.tools.execute_job CONTAINER OUTPUT_DIR [CONFIG_STRING] [OPTIONS]
```

#### Container Structure

A typical job container includes:
- Audio files
- Text files
- A configuration file (`config.txt` or `config.xml`)

Example of a job container structure:
```
job.zip
├── config.txt
└── OEBPS
    └── Resources
        ├── sonnet001.mp3
        ├── sonnet001.txt
        ├── sonnet002.mp3
        ├── sonnet002.txt
        ├── sonnet003.mp3
        └── sonnet003.txt
```

#### Configuration Files

Two formats are supported:

1. **TXT Config** (`config.txt`) - Simple, all tasks share the same settings
2. **XML Config** (`config.xml`) - More flexible, allows different settings per task

Sources: [docs/source/clitutorial.rst:566-683](), [docs/source/_static/execute_job_help.txt:1-28]()

### download

The `download` tool provides functionality to download audio files from online sources, primarily YouTube videos.

#### Basic Usage

```
python -m aeneas.tools.download YOUTUBE_URL [OUTPUT_FILE] [OPTIONS]
```

#### Key Options

- `--list`: List available audio streams without downloading
- `--format=IDX`: Download audio stream with a specific format
- `--largest-audio`: Download the largest audio stream (default)
- `--smallest-audio`: Download the smallest audio stream

#### Requirements

The download tool requires the `youtube-dl` Python module to be installed:
```
pip install youtube-dl
```

Sources: [aeneas/downloader.py:25-242](), [aeneas/tools/download.py:24-125]()

## CLI Workflow

The following diagram illustrates the typical workflow for using the aeneas CLI tools:

```mermaid
flowchart TB
    subgraph "Input Preparation"
        A["Audio File"] --> |"Local file"| C["execute_task"]
        T["Text File"] --> C
        
        Y["YouTube URL"] --> |"-y flag"| C
        
        X["Configuration String"] --> C
    end
    
    subgraph "Single Task Processing"
        C --> V["(Optional) Validation"]
        V --> P["Task Processing"]
        P --> O["Sync Map Output"]
    end
    
    subgraph "Batch Processing"
        MA["Multiple Audio Files"] --> J["Container (ZIP)"]
        MT["Multiple Text Files"] --> J
        CF["Config File"] --> J
        
        J --> E["execute_job"]
        E --> MO["Multiple Sync Maps Output"]
    end
    
    O --> U["Use in Applications"]
    MO --> U
```

Sources: [docs/source/clitutorial.rst:6-107](), [docs/source/clitutorial.rst:566-599]()

## YouTube Integration

Aeneas provides the ability to download audio from YouTube videos for alignment purposes. This functionality is integrated into both the `execute_task` tool and the dedicated `download` tool.

### Using YouTube with execute_task

```
python -m aeneas.tools.execute_task YOUTUBE_URL TEXT_FILE CONFIG_STRING OUTPUT_FILE -y [OPTIONS]
```

Additional YouTube-specific options:
- `--keep-audio`: Do not delete the downloaded audio file after processing
- `--largest-audio`: Download the largest audio stream (default)

### Standalone Download Tool

For more control over the download process, use the dedicated download tool:

```
python -m aeneas.tools.download YOUTUBE_URL [OUTPUT_FILE] [OPTIONS]
```

#### Download Process

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Download CLI"
    participant Downloader
    participant YouTubeDL
    participant FileSystem
    
    User->>CLI: Run download command
    CLI->>Downloader: Create Downloader instance
    Downloader->>YouTubeDL: Extract video information
    YouTubeDL-->>Downloader: Return available audio streams
    
    alt --list option specified
        Downloader-->>CLI: Return stream list
        CLI-->>User: Display available streams
    else Normal download
        Downloader->>Downloader: Select best stream
        Downloader->>YouTubeDL: Download selected stream
        YouTubeDL->>FileSystem: Save audio file
        Downloader-->>CLI: Return file path
        CLI-->>User: Display success message
    end
```

Sources: [aeneas/downloader.py:66-242](), [aeneas/tools/download.py:39-125](), [docs/source/clitutorial.rst:413-432]()

## Example Commands

Here are some practical examples of using the CLI tools:

### Basic Task with JSON Output

```bash
python -m aeneas.tools.execute_task audio.mp3 text.txt "is_text_type=plain|task_language=eng|os_task_file_format=json" output.json
```

### YouTube Audio with SRT Output

```bash
python -m aeneas.tools.execute_task https://www.youtube.com/watch?v=VIDEO_ID text.txt "is_text_type=subtitles|task_language=eng|os_task_file_format=srt" output.srt -y
```

### Word-Level Alignment

```bash
python -m aeneas.tools.execute_task audio.mp3 words.txt "is_text_type=plain|task_language=eng|os_task_file_format=json" output.json --presets-word
```

### Processing a Job Container

```bash
python -m aeneas.tools.execute_job job.zip output_dir/
```

### Downloading Audio from YouTube

```bash
python -m aeneas.tools.download https://www.youtube.com/watch?v=VIDEO_ID output.mp3
```

### Listing Available Audio Streams

```bash
python -m aeneas.tools.download https://www.youtube.com/watch?v=VIDEO_ID --list
```

Sources: [docs/source/clitutorial.rst:144-145](), [docs/source/clitutorial.rst:420-421](), [docs/source/_static/execute_job_help.txt:24-26](), [aeneas/tools/download.py:56-62]()

## Runtime Configuration

The runtime configuration allows fine-tuning of internal parameters. These are passed using the `-r` or `--runtime-configuration` switch.

### Common Runtime Configuration Examples

| Purpose | Configuration String |
|---------|----------------------|
| Disable C extensions | `-r="c_extensions=False"` |
| Set DTW margin to 10 seconds | `-r="dtw_margin=10"` |
| Use Festival TTS instead of eSpeak | `-r="tts=festival"` |
| Set time resolution to 0.05 seconds | `-r="mfcc_window_length=0.150\|mfcc_window_shift=0.050"` |
| Use AWS Polly TTS with caching | `-r="tts=aws\|tts_cache=True"` |
| Set temporary directory | `-r="tmp_path=/path/to/tmp/"` |

Sources: [docs/source/clitutorial.rst:433-547]()

## CLI Implementation Details

The CLI tools in aeneas follow an object-oriented architecture centered around the `AbstractCLIProgram` class. This approach ensures consistent behavior across all tools while allowing each specific tool to implement its unique functionality.

```mermaid
sequenceDiagram
    participant User
    participant Main
    participant CLI as "Concrete CLI Class"
    participant Abstract as "AbstractCLIProgram"
    participant Core as "Core Aeneas Components"
    
    User->>Main: Run command (sys.argv)
    Main->>CLI: Create instance
    Main->>CLI: Call run(sys.argv)
    CLI->>Abstract: run(sys.argv)
    
    Abstract->>Abstract: Parse common options
    Abstract->>Abstract: Setup logging
    Abstract->>CLI: perform_command()
    
    CLI->>Core: Perform actual work
    Core-->>CLI: Return results
    
    CLI-->>Abstract: Return exit code
    Abstract-->>Main: Exit with code
    Main-->>User: Display output
```

The `AbstractCLIProgram` provides several key services to concrete CLI implementations:

1. **Argument parsing** - Processing command line arguments consistently
2. **Help generation** - Standardized help formatting
3. **Logging** - Console and file-based logging
4. **Error handling** - Consistent error reporting
5. **Input/output validation** - File existence and permission checking

Sources: [aeneas/tools/abstract_cli_program.py:44-136](), [aeneas/tools/abstract_cli_program.py:279-386]()

## Conclusion

The aeneas command line interface provides powerful tools for audio-text synchronization without requiring Python programming knowledge. The primary tools—`execute_task`, `execute_job`, and `download`—offer a comprehensive set of features for both single-task processing and batch operations.

For more details on specific aspects of the CLI tools, see:
- [execute_task Tool](#6.1) for detailed documentation on processing single tasks
- [execute_job Tool](#6.2) for batch processing of multiple tasks
- [Other CLI Tools](#6.3) for additional utilities like download and convert_syncmap

---

# Page: execute_task Tool

# execute_task Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [aeneas/tests/long_test_task_formats.py](aeneas/tests/long_test_task_formats.py)
- [aeneas/tests/long_test_task_rconf.py](aeneas/tests/long_test_task_rconf.py)
- [aeneas/tests/long_test_task_switches.py](aeneas/tests/long_test_task_switches.py)
- [aeneas/tests/tool_test_execute_task.py](aeneas/tests/tool_test_execute_task.py)
- [docs/source/_static/execute_job_help.txt](docs/source/_static/execute_job_help.txt)
- [docs/source/_static/execute_task_examples.txt](docs/source/_static/execute_task_examples.txt)
- [docs/source/_static/execute_task_examples_all.txt](docs/source/_static/execute_task_examples_all.txt)
- [docs/source/_static/execute_task_help.txt](docs/source/_static/execute_task_help.txt)
- [docs/source/_static/execute_task_help_arg.txt](docs/source/_static/execute_task_help_arg.txt)
- [docs/source/_static/execute_task_list_parameters.txt](docs/source/_static/execute_task_list_parameters.txt)
- [docs/source/_static/execute_task_list_values.txt](docs/source/_static/execute_task_list_values.txt)
- [docs/source/clitutorial.rst](docs/source/clitutorial.rst)

</details>



The `execute_task` tool is a command-line interface for processing individual forced alignment tasks in the aeneas system. It takes an audio file, a text file, configuration parameters, and produces a sync map file that aligns the text with the audio.

For information about processing multiple tasks in batch mode, see [execute_job Tool](#6.2).

## Overview

The `execute_task` tool is the primary command-line interface to the core alignment functionality of aeneas. It allows users to:

1. Process a single audio-text synchronization task
2. Configure alignment parameters via a simple string format
3. Output synchronized text in multiple formats
4. Fine-tune the synchronization process

```mermaid
flowchart LR
    subgraph "Input"
        AudioFile["Audio File"]
        TextFile["Text File"]
        ConfigParams["Configuration Parameters"]
    end

    subgraph "execute_task Tool"
        CLI["ExecuteTaskCLI"]
        Validator["Task Validator"]
        ExecuteTask["ExecuteTask"]
        Task["Task"]
    end

    subgraph "Output"
        SyncMap["Sync Map File"]
        LogFile["Log File (optional)"]
        HTMLOutput["HTML Output (optional)"]
    end

    AudioFile --> CLI
    TextFile --> CLI
    ConfigParams --> CLI
    
    CLI --> Validator
    Validator --> Task
    Task --> ExecuteTask
    ExecuteTask --> SyncMap
    CLI --> LogFile
    CLI --> HTMLOutput
```

Sources: [aeneas/tests/tool_test_execute_task.py:27-31](aeneas/tests/tool_test_execute_task.py:27-31), [docs/source/clitutorial.rst:86-87](docs/source/clitutorial.rst:86-87)

## Command-line Syntax

The basic syntax of the `execute_task` tool is:

```
python -m aeneas.tools.execute_task AUDIO_FILE TEXT_FILE CONFIG_STRING OUTPUT_FILE [OPTIONS]
```

For YouTube audio sources:

```
python -m aeneas.tools.execute_task YOUTUBE_URL TEXT_FILE CONFIG_STRING OUTPUT_FILE -y [OPTIONS]
```

### Command-line Arguments

| Argument | Description |
|----------|-------------|
| `AUDIO_FILE` | Path to the input audio file (or YouTube URL with `-y` flag) |
| `TEXT_FILE` | Path to the input text file |
| `CONFIG_STRING` | Configuration parameters in format `key1=value1\|key2=value2\|...\|keyN=valueN` |
| `OUTPUT_FILE` | Path where the output sync map file will be created |

Sources: [docs/source/clitutorial.rst:88-93](docs/source/clitutorial.rst:88-93), [docs/source/_static/execute_task_help.txt:10-11](docs/source/_static/execute_task_help.txt:10-11)

## Common Options

The tool provides numerous command-line options:

| Option | Description |
|--------|-------------|
| `-h`, `--help` | Display help message and exit |
| `-v`, `--verbose` | Enable verbose output |
| `-vv`, `--very-verbose` | Enable very verbose output |
| `-l[=FILE]`, `--log[=FILE]` | Log output to temporary file or specified file |
| `-r=CONF`, `--runtime-configuration=CONF` | Apply runtime configuration |
| `--skip-validator` | Skip validation of the config string |
| `--presets-word` | Apply presets for word-level alignment (MFCC masking) |
| `--rate` | Print character rate of each fragment |
| `--zero` | Print fragments with zero duration |
| `--output-html` | Generate HTML output for fine-tuning |
| `-y`, `--youtube` | Download audio from YouTube URL |

Sources: [docs/source/_static/execute_task_help.txt:13-33](docs/source/_static/execute_task_help.txt:13-33), [docs/source/clitutorial.rst:170-188](docs/source/clitutorial.rst:170-188)

## How execute_task Works

```mermaid
sequenceDiagram
    participant User
    participant ExecuteTaskCLI
    participant Task
    participant TextFile
    participant AudioFile
    participant ExecuteTask
    participant TTS
    participant DTWAligner
    participant SyncMap

    User->>ExecuteTaskCLI: Run with arguments
    ExecuteTaskCLI->>ExecuteTaskCLI: Parse arguments
    
    alt If validation not skipped
        ExecuteTaskCLI->>Task: Validate parameters
    end
    
    ExecuteTaskCLI->>Task: Create Task object
    Task->>TextFile: Load & parse text
    Task->>AudioFile: Load audio
    
    ExecuteTaskCLI->>ExecuteTask: Process task
    ExecuteTask->>TTS: Synthesize text
    ExecuteTask->>AudioFile: Extract MFCC features
    ExecuteTask->>TTS: Extract MFCC features
    ExecuteTask->>DTWAligner: Align features
    DTWAligner->>SyncMap: Generate sync map
    
    ExecuteTask->>SyncMap: Format output
    SyncMap->>ExecuteTaskCLI: Return sync map
    ExecuteTaskCLI->>User: Write sync map to file
```

Sources: [docs/source/clitutorial.rst:86-94](docs/source/clitutorial.rst:86-94), [aeneas/tests/tool_test_execute_task.py:42-45](aeneas/tests/tool_test_execute_task.py:42-45)

## Input Text Formats

The `execute_task` tool supports several text formats, specified through the `is_text_type` parameter:

| Format | Description | Example Parameter |
|--------|-------------|-------------------|
| `PLAIN` | One fragment per line | `is_text_type=plain` |
| `PARSED` | One fragment per line with ID | `is_text_type=parsed` |
| `SUBTITLES` | Fragments separated by blank lines | `is_text_type=subtitles` |
| `UNPARSED` | XML file with text extraction | `is_text_type=unparsed` |
| `MPLAIN` | Multilevel plain text | `is_text_type=mplain` |
| `MUNPARSED` | Multilevel unparsed XML | `is_text_type=munparsed` |

Sources: [docs/source/clitutorial.rst:194-373](docs/source/clitutorial.rst:194-373)

For special formats like `UNPARSED`, additional parameters are required:

```
is_text_unparsed_id_regex=f[0-9]+|is_text_unparsed_id_sort=numeric
```

Sources: [docs/source/clitutorial.rst:272-294](docs/source/clitutorial.rst:272-294)

## Output Sync Map Formats

The tool can output sync maps in numerous formats through the `os_task_file_format` parameter:

```mermaid
graph TD
    Task["Task Execution"] --> SyncMap["Sync Map"]
    
    SyncMap --> TextBased["Text-Based Formats"]
    SyncMap --> XMLBased["XML-Based Formats"]
    SyncMap --> SubtitleFormats["Subtitle Formats"]
    SyncMap --> AudioFormats["Audio-Related Formats"]
    
    TextBased --> CSV["CSV/CSVH"]
    TextBased --> TSV["TSV/TSVH/TSVM"]
    TextBased --> JSON["JSON"]
    TextBased --> TXT["TXT/TXTH/TXTM"]
    
    XMLBased --> SMIL["SMIL/SMILH/SMILM"]
    XMLBased --> TTML["TTML"]
    XMLBased --> XML["XML/XML_LEGACY"]
    
    SubtitleFormats --> SRT["SRT"]
    SubtitleFormats --> VTT["VTT"]
    SubtitleFormats --> DFXP["DFXP"]
    SubtitleFormats --> SBV["SBV"]
    
    AudioFormats --> AUD["AUD/AUDH/AUDM"]
    AudioFormats --> TEXTGRID["TEXTGRID"]
    AudioFormats --> EAF["EAF"]
```

Sources: [docs/source/clitutorial.rst:374-388](docs/source/clitutorial.rst:374-388), [aeneas/tests/long_test_task_formats.py:52-306](aeneas/tests/long_test_task_formats.py:52-306)

Some formats require additional parameters. For example, SMIL output requires:

```
os_task_file_smil_audio_ref=audio.mp3|os_task_file_smil_page_ref=text.xhtml
```

Sources: [docs/source/clitutorial.rst:387-389](docs/source/clitutorial.rst:387-389)

## Configuration Parameters

The tool uses a pipe-delimited string to specify task parameters:

```
task_language=eng|is_text_type=plain|os_task_file_format=json
```

You can list available parameters with `--list-parameters` and their valid values with `--list-values=PARAM`:

```
python -m aeneas.tools.execute_task --list-parameters
python -m aeneas.tools.execute_task --list-values=task_language
```

Key parameters include:

| Parameter | Description | Required | Example |
|-----------|-------------|----------|---------|
| `task_language` | Language code for TTS | Yes | `eng` |
| `is_text_type` | Format of the input text | Yes | `plain` |
| `os_task_file_format` | Format of the output sync map | Yes | `json` |
| `is_audio_file_head_length` | Ignore beginning of audio | No | `0.5` |
| `is_audio_file_tail_length` | Ignore end of audio | No | `0.5` |
| `task_adjust_boundary_algorithm` | Boundary adjustment method | No | `rate` |

Sources: [docs/source/_static/execute_task_list_parameters.txt:1-44](docs/source/_static/execute_task_list_parameters.txt:1-44), [docs/source/clitutorial.rst:395-412](docs/source/clitutorial.rst:395-412)

## Runtime Configuration

Advanced users can modify internal parameters using the `-r` or `--runtime-configuration` option:

```
python -m aeneas.tools.execute_task input.mp3 input.txt "task_language=eng|is_text_type=plain|os_task_file_format=json" output.json -r="tts=festival|mfcc_window_length=0.100"
```

Common runtime configuration options:

| Option | Description | Example |
|--------|-------------|---------|
| `c_extensions` | Enable/disable C extensions | `c_extensions=False` |
| `tts` | TTS engine to use | `tts=festival` |
| `dtw_margin` | DTW algorithm margin | `dtw_margin=10` |
| `mfcc_window_length` | MFCC window length in seconds | `mfcc_window_length=0.150` |
| `mfcc_window_shift` | MFCC window shift in seconds | `mfcc_window_shift=0.050` |
| `tmp_path` | Path for temporary files | `tmp_path=/path/to/tmp/` |

Sources: [docs/source/clitutorial.rst:433-540](docs/source/clitutorial.rst:433-540), [aeneas/tests/long_test_task_rconf.py:52-413](aeneas/tests/long_test_task_rconf.py:52-413)

## Word-level Alignment

For word-level synchronization, the tool provides the `--presets-word` option, which enables MFCC nonspeech masking:

```
python -m aeneas.tools.execute_task input.mp3 words.txt "task_language=eng|is_text_type=plain|os_task_file_format=json" output.json --presets-word
```

Best practices for word-level alignment:

1. Use MFCC nonspeech masking (via `--presets-word`)
2. Use multilevel text formats when possible
3. Use better TTS engines (Festival or AWS/Nuance)
4. For multilevel tasks, apply MFCC masking at word level (level 3)

Sources: [docs/source/clitutorial.rst:304-373](docs/source/clitutorial.rst:304-373), [aeneas/tests/long_test_task_switches.py:79-86](aeneas/tests/long_test_task_switches.py:79-86)

## Built-in Examples

The tool includes several built-in examples for quick learning:

```
python -m aeneas.tools.execute_task --examples
python -m aeneas.tools.execute_task --examples-all
```

To run a specific example:

```
python -m aeneas.tools.execute_task --example-json
```

This shortcut is equivalent to:

```
python -m aeneas.tools.execute_task /path/to/audio.mp3 /path/to/plain.txt "task_language=eng|is_text_type=plain|os_task_file_format=json" output/sonnet.json
```

Sources: [docs/source/_static/execute_task_examples.txt:1-33](docs/source/_static/execute_task_examples.txt:1-33), [docs/source/clitutorial.rst:110-169](docs/source/clitutorial.rst:110-169)

## YouTube Integration

The tool can download audio from YouTube videos with the `-y` flag:

```
python -m aeneas.tools.execute_task "https://www.youtube.com/watch?v=VIDEO_ID" input.txt "task_language=eng|is_text_type=plain|os_task_file_format=json" output.json -y
```

Additional YouTube options:

- `--keep-audio`: Don't delete the downloaded audio file
- `--largest-audio`: Download the largest audio stream

Sources: [docs/source/clitutorial.rst:413-432](docs/source/clitutorial.rst:413-432), [aeneas/tests/long_test_task_switches.py:116-133](aeneas/tests/long_test_task_switches.py:116-133)

## Implementation Details

The `execute_task` tool is implemented in the `ExecuteTaskCLI` class in the `aeneas.tools.execute_task` module:

```mermaid
classDiagram
    class ExecuteTaskCLI {
        +run(arguments): int
        -process_arguments()
        -check_input_file()
        -parse_runtime_config()
        -execute_task()
    }
    
    class Task {
        +audio_file_path: str
        +text_file_path: str
        +configuration: dict
        +sync_map_file_path: str
        +output_sync_map_file()
    }
    
    class ExecuteTask {
        +task: Task
        +execute()
        -_execute_single_level_task()
        -_execute_multi_level_task()
    }
    
    ExecuteTaskCLI --> Task: creates
    ExecuteTaskCLI --> ExecuteTask: uses
```

Sources: [aeneas/tests/tool_test_execute_task.py:27-43](aeneas/tests/tool_test_execute_task.py:27-43)

## Exit Codes

The tool returns the following exit codes:

| Code | Meaning |
|------|---------|
| 0 | Success, no error |
| 1 | Error during processing |
| 2 | Help shown, no command run |

Sources: [docs/source/_static/execute_task_help_arg.txt:39-42](docs/source/_static/execute_task_help_arg.txt:39-42), [aeneas/tests/tool_test_execute_task.py:45](aeneas/tests/tool_test_execute_task.py:45)

## Best Practices

1. **Validation**: Use the validator by default (remove `--skip-validator` unless needed)
2. **Logging**: For troubleshooting, use `-v` and `-l` to capture detailed logs
3. **Performance**: Use C extensions for better performance (default)
4. **Text format**: Choose the appropriate text format for your use case
5. **Word alignment**: For word-level synchronization, use `--presets-word` and consider multilevel text formats
6. **Boundary adjustment**: Experiment with different boundary adjustment algorithms for better results
7. **TTS engine**: For higher quality, use Festival or cloud TTS services

Sources: [docs/source/clitutorial.rst:304-373](docs/source/clitutorial.rst:304-373), [docs/source/clitutorial.rst:433-540](docs/source/clitutorial.rst:433-540)

## Troubleshooting

- If validation fails, check your parameters with `--list-parameters` and `--list-values`
- For audio processing issues, check ffmpeg installation and paths
- If synchronization quality is poor, try adjusting the DTW margin and MFCC parameters
- For slow processing, ensure C extensions are compiled and enabled
- If you need to debug, use `-v` and `-l` options for verbose logging

Sources: [docs/source/clitutorial.rst:170-188](docs/source/clitutorial.rst:170-188), [docs/source/clitutorial.rst:433-540](docs/source/clitutorial.rst:433-540)

---

# Page: execute_job Tool

# execute_job Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [aeneas/tools/execute_task.py](aeneas/tools/execute_task.py)
- [docs/source/_static/execute_job_help.txt](docs/source/_static/execute_job_help.txt)
- [docs/source/_static/execute_task_examples.txt](docs/source/_static/execute_task_examples.txt)
- [docs/source/_static/execute_task_examples_all.txt](docs/source/_static/execute_task_examples_all.txt)
- [docs/source/_static/execute_task_help.txt](docs/source/_static/execute_task_help.txt)
- [docs/source/_static/execute_task_help_arg.txt](docs/source/_static/execute_task_help_arg.txt)
- [docs/source/_static/execute_task_list_parameters.txt](docs/source/_static/execute_task_list_parameters.txt)
- [docs/source/_static/execute_task_list_values.txt](docs/source/_static/execute_task_list_values.txt)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/clitutorial.rst](docs/source/clitutorial.rst)

</details>



The `execute_job` tool is a command-line utility in aeneas that enables batch processing of multiple audio-text synchronization tasks. While the [execute_task Tool](#6.1) handles individual audio-text synchronization tasks, `execute_job` processes multiple tasks defined in a job container, allowing for efficient batch processing with consistent configuration settings.

## Job Concept

A Job in aeneas is a container (compressed file or uncompressed directory) that includes:

1. One or more pairs of audio and text files
2. A configuration file (`config.txt` or `config.xml`) specifying parameters for processing

### Job Container Structure

```mermaid
graph TD
    JobContainer["Job Container (ZIP/Directory)"]
    ConfigFile["Configuration File (config.txt or config.xml)"]
    AudioDir["Audio Directory"]
    TextDir["Text Directory"]
    Audio1["Audio File 1 (e.g., chapter001.mp3)"]
    Audio2["Audio File 2 (e.g., chapter002.mp3)"]
    Text1["Text File 1 (e.g., chapter001.xhtml)"]
    Text2["Text File 2 (e.g., chapter002.xhtml)"]
    
    JobContainer --> ConfigFile
    JobContainer --> AudioDir
    JobContainer --> TextDir
    AudioDir --> Audio1
    AudioDir --> Audio2
    TextDir --> Text1
    TextDir --> Text2
```

Sources: [docs/source/clitutorial.rst:565-599]()

## Basic Usage

The basic usage of the `execute_job` tool requires at least two arguments:

1. The path to the input job container (ZIP file or directory)
2. The path to an output directory where results will be saved

```bash
python -m aeneas.tools.execute_job job.zip output/
```

This command processes the job defined in `job.zip` and places the output files in the `output/` directory.

Sources: [docs/source/_static/execute_job_help.txt:1-28]()

## Processing Workflow

```mermaid
graph TD
    UserInput["User Input: Container Path, Output Dir"]
    ExecuteJobCLI["ExecuteJobCLI: Processes arguments"]
    JobContainer["Job Container: Loaded and parsed"]
    ConfigExtract["Configuration: Extracted"]
    TaskCreation["Tasks: Created for each audio-text pair"]
    TaskProcessing["Tasks: Processed (ExecuteTask)"]
    OutputGeneration["Output: Sync maps generated"]
    OutputPackaging["Output: Packaged in specified format"]
    
    UserInput --> ExecuteJobCLI
    ExecuteJobCLI --> JobContainer
    JobContainer --> ConfigExtract
    ConfigExtract --> TaskCreation
    TaskCreation --> TaskProcessing
    TaskProcessing --> OutputGeneration
    OutputGeneration --> OutputPackaging
```

Sources: [docs/source/clitutorial.rst:570-582]()

## Command-Line Options

The `execute_job` tool supports several command-line options:

| Option | Description |
|--------|-------------|
| `--help` | Display help information |
| `--version` | Display version information |
| `--cewsubprocess` | Run C extension wrapper in a separate process |
| `--skip-validator` | Skip validation of the job container and configuration |
| `-v`, `--verbose` | Enable verbose output |
| `-vv`, `--very-verbose` | Enable very verbose output |
| `-l`, `--log` | Log output to a file |
| `-r=CONF`, `--runtime-configuration=CONF` | Apply runtime configuration |
| `--list-parameters` | List all available job configuration parameters |

Sources: [docs/source/_static/execute_job_help.txt:11-21](), [docs/source/changelog.rst:80]()

## Configuration Files

Jobs can be configured using either `config.txt` (key-value pairs) or `config.xml` (XML format).

### TXT Configuration Format

The `config.txt` file uses a simple key=value format, with each parameter on a new line:

```
is_hierarchy_type=flat
is_hierarchy_prefix=assets/
is_text_file_relative_path=.
is_text_file_name_regex=.*\.xhtml
is_text_type=unparsed
is_audio_file_relative_path=.
is_audio_file_name_regex=.*\.mp3
is_text_unparsed_id_regex=f[0-9]+
is_text_unparsed_id_sort=numeric
os_job_file_name=demo_sync_job_output
os_job_file_container=zip
os_job_file_hierarchy_type=flat
os_job_file_hierarchy_prefix=assets/
os_task_file_name=$PREFIX.xhtml.smil
os_task_file_format=smil
os_task_file_smil_page_ref=$PREFIX.xhtml
os_task_file_smil_audio_ref=../Audio/$PREFIX.mp3
job_language=eng
job_description=Demo Sync Job
```

### XML Configuration Format

The `config.xml` file uses an XML structure:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<job>
  <job_language>eng</job_language>
  <job_description>Demo Sync Job</job_description>
  <input>
    <is_hierarchy_type>flat</is_hierarchy_type>
    <is_hierarchy_prefix>assets/</is_hierarchy_prefix>
    <is_text_file_relative_path>.</is_text_file_relative_path>
    <is_text_file_name_regex>.*\.xhtml</is_text_file_name_regex>
    <is_text_type>unparsed</is_text_type>
    <is_audio_file_relative_path>.</is_audio_file_relative_path>
    <is_audio_file_name_regex>.*\.mp3</is_audio_file_name_regex>
    <is_text_unparsed_id_regex>f[0-9]+</is_text_unparsed_id_regex>
    <is_text_unparsed_id_sort>numeric</is_text_unparsed_id_sort>
  </input>
  <output>
    <os_job_file_name>demo_sync_job_output</os_job_file_name>
    <os_job_file_container>zip</os_job_file_container>
    <os_job_file_hierarchy_type>flat</os_job_file_hierarchy_type>
    <os_job_file_hierarchy_prefix>assets/</os_job_file_hierarchy_prefix>
    <os_task_file_name>$PREFIX.xhtml.smil</os_task_file_name>
    <os_task_file_format>smil</os_task_file_format>
    <os_task_file_smil_page_ref>$PREFIX.xhtml</os_task_file_smil_page_ref>
    <os_task_file_smil_audio_ref>../Audio/$PREFIX.mp3</os_task_file_smil_audio_ref>
  </output>
</job>
```

Sources: [docs/source/clitutorial.rst:621-705]()

## Class Relationships

```mermaid
classDiagram
    class AbstractCLIProgram {
        +perform_command()
        +check_input_file()
        +check_output_file()
    }
    class ExecuteJobCLI {
        +perform_command()
    }
    class ExecuteJob {
        +execute()
    }
    class Task {
        +audio_file_path
        +text_file_path
        +sync_map_file_path
        +configuration
    }
    class ExecuteTask {
        +execute()
    }
    class JobConfiguration {
        +config_string
        +parameters
    }
    class TaskConfiguration {
        +config_string
        +parameters
    }
    class Container {
        +open()
        +extract()
        +compress()
    }
    
    AbstractCLIProgram <|-- ExecuteJobCLI
    ExecuteJobCLI --> ExecuteJob
    ExecuteJob --> Task
    ExecuteJob --> JobConfiguration
    ExecuteJob --> Container
    Task --> TaskConfiguration
    Task --> ExecuteTask
```

Sources: [docs/source/clitutorial.rst:573-590]()

## Advanced Usage

### Providing Configuration on the Command Line

If the job container doesn't include a configuration file, you can provide the configuration as a command-line argument:

```bash
python -m aeneas.tools.execute_job job_no_config.zip output/ "is_hierarchy_type=flat|is_hierarchy_prefix=assets/|is_text_file_relative_path=.|is_text_file_name_regex=.*\.xhtml|is_text_type=unparsed|is_audio_file_relative_path=.|is_audio_file_name_regex=.*\.mp3|is_text_unparsed_id_regex=f[0-9]+|is_text_unparsed_id_sort=numeric|os_job_file_name=demo_sync_job_output|os_job_file_container=zip|os_job_file_hierarchy_type=flat|os_job_file_hierarchy_prefix=assets/|os_task_file_name=\$PREFIX.xhtml.smil|os_task_file_format=smil|os_task_file_smil_page_ref=\$PREFIX.xhtml|os_task_file_smil_audio_ref=../Audio/\$PREFIX.mp3|job_language=eng|job_description=Demo Sync Job"
```

Sources: [docs/source/_static/execute_job_help.txt:23-26]()

### Runtime Configuration

You can modify runtime parameters using the `-r` option:

```bash
python -m aeneas.tools.execute_job job.zip output/ -r="dtw_margin=10|tts=festival"
```

This example sets the DTW margin to 10 seconds and uses the Festival TTS engine instead of the default eSpeak.

Sources: [docs/source/clitutorial.rst:433-547]()

### Using C Extensions in a Separate Process

The `--cewsubprocess` option runs the C extension wrapper for eSpeak in a separate process, which can help avoid issues in some environments:

```bash
python -m aeneas.tools.execute_job job.zip output/ --cewsubprocess
```

Sources: [docs/source/changelog.rst:202]()

## Examples

### Basic Example
```bash
python -m aeneas.tools.execute_job aeneas/tools/res/job.zip output/
```

### With Runtime Configuration
```bash
python -m aeneas.tools.execute_job aeneas/tools/res/job.zip output/ -r="tts=festival"
```

### With Verbose Output and Logging
```bash
python -m aeneas.tools.execute_job job.zip output/ -v -l=job_log.txt
```

Sources: [docs/source/_static/execute_job_help.txt:23-26]()

## Typical Job Organization

```mermaid
graph TD
    JobZip["job.zip (Container)"]
    ConfigTxt["config.txt (Configuration)"]
    AssetsDir["assets/ (Directory)"]
    AudioDir["Audio/ (Directory)"]
    TextDir["Text/ (Directory)"]
    Audio1["chapter001.mp3 (Audio File)"]
    Audio2["chapter002.mp3 (Audio File)"]
    Text1["chapter001.xhtml (Text File)"]
    Text2["chapter002.xhtml (Text File)"]
    
    JobZip --> ConfigTxt
    JobZip --> AssetsDir
    AssetsDir --> AudioDir
    AssetsDir --> TextDir
    AudioDir --> Audio1
    AudioDir --> Audio2
    TextDir --> Text1
    TextDir --> Text2
```

Sources: [docs/source/clitutorial.rst:583-599]()

## Configuration Parameters

Starting with version 1.7.0, you can use the `--list-parameters` switch to view all available job configuration parameters:

```bash
python -m aeneas.tools.execute_job --list-parameters
```

This will display all parameters that can be used in the configuration file or command-line configuration string.

Sources: [docs/source/changelog.rst:80]()

## Troubleshooting

### Common Issues
1. **Missing configuration file**: If the job container doesn't have a config file, provide it on the command line
2. **Invalid container structure**: Ensure the container structure matches what's specified in the configuration
3. **Missing files**: Check that all audio and text files referenced in the configuration exist in the container
4. **Memory issues with large jobs**: For large jobs, process them in smaller batches

### Logging
Use the `-l` option to log the execution to a file for debugging:

```bash
python -m aeneas.tools.execute_job job.zip output/ -l=job_log.txt
```

### Validation
By default, the job container and configuration are validated before processing. If you know your job is valid and want to skip this step for faster processing, use the `--skip-validator` option.

Sources: [docs/source/_static/execute_job_help.txt:13-20]()

## Conclusion

The `execute_job` tool provides an efficient way to process multiple audio-text synchronization tasks in batch. It's particularly useful for applications like ebook production, where multiple audio and text files need to be synchronized with the same configuration parameters.

For details about the individual synchronization process that happens for each task within the job, refer to the [execute_task Tool](#6.1) documentation.

---

# Page: Other CLI Tools

# Other CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/downloader.py](aeneas/downloader.py)
- [aeneas/tests/net_test_downloader.py](aeneas/tests/net_test_downloader.py)
- [aeneas/tools/abstract_cli_program.py](aeneas/tools/abstract_cli_program.py)
- [aeneas/tools/download.py](aeneas/tools/download.py)

</details>



This page documents the additional command-line tools provided by aeneas beyond the main `execute_task` and `execute_job` tools (documented in [execute_task Tool](#6.1) and [execute_job Tool](#6.2)). These tools provide supplementary functionality that complements the core alignment process.

## CLI Architecture Overview

All command-line tools in aeneas share a common architecture based on the `AbstractCLIProgram` class, which provides a standardized framework for CLI functionality.

### CLI Tools Hierarchy

```mermaid
classDiagram
    class AbstractCLIProgram {
        +NAME: string
        +HELP: dict
        +TAG: string
        +run(arguments, show_help): int
        +perform_command(): int
        +print_help(short): int
        +check_input_file(): bool
        +check_output_file(): bool
    }
    
    class DownloadCLI {
        +NAME: string
        +HELP: dict
        +perform_command(): int
    }
    
    class ExecuteTaskCLI {
        +NAME: string
        +HELP: dict
        +perform_command(): int
    }
    
    class ExecuteJobCLI {
        +NAME: string
        +HELP: dict
        +perform_command(): int
    }
    
    AbstractCLIProgram <|-- DownloadCLI
    AbstractCLIProgram <|-- ExecuteTaskCLI
    AbstractCLIProgram <|-- ExecuteJobCLI
    AbstractCLIProgram <|-- OtherCLITools
```

Sources: [aeneas/tools/abstract_cli_program.py:43-544]()

## The AbstractCLIProgram Base Class

All CLI tools in aeneas extend the `AbstractCLIProgram` base class, which handles common functionality:

- Argument parsing and validation
- Help message generation and display
- Error handling and reporting
- Logging configuration
- File/directory checks
- Common utility functions

Key components of the base class include:

- **NAME**: The name of the CLI program, derived from the filename
- **HELP**: Dictionary containing help information (description, synopsis, options, parameters, examples)
- **TAG**: Identifier used for logging (default: "CLI")

Important methods include:

| Method | Purpose |
|--------|---------|
| `run(arguments, show_help)` | Entry point that processes arguments and calls `perform_command()` |
| `perform_command()` | Abstract method to be implemented by derived classes |
| `print_help(short)` | Displays formatted help information |
| `exit(code)` | Handles program exit with appropriate code |
| `check_input_file(path)` | Validates input file existence and readability |
| `check_output_file(path)` | Validates that output file path is writable |
| `check_c_extensions(name)` | Checks for C extension availability |

Sources: [aeneas/tools/abstract_cli_program.py:43-544]()

## Download Tool

The `download` tool allows users to download audio files from web sources. Currently, it only supports downloading audio from YouTube videos.

```mermaid
flowchart TD
    UserRun["User runs download tool"] --> ParseArgs["Parse command line arguments"]
    ParseArgs --> CheckArgs["Check required arguments"]
    CheckArgs --> CheckDeps["Check for youtube-dl dependency"]
    
    CheckDeps -->|Missing| PrintError["Print dependency error"]
    CheckDeps -->|Present| CheckListMode["Check if --list mode"]
    
    CheckListMode -->|Yes| ListStreams["List available audio streams"]
    CheckListMode -->|No| SelectStream["Select audio stream"]
    
    SelectStream --> CheckFormat{"Format specified?"}
    CheckFormat -->|Yes| UseFormat["Use specified format"]
    CheckFormat -->|No| CheckSize{"Size preference?"}
    
    CheckSize -->|Largest| SelectLargest["Select largest stream"]
    CheckSize -->|Smallest| SelectSmallest["Select smallest stream"]
    
    UseFormat --> Download["Download audio file"]
    SelectLargest --> Download
    SelectSmallest --> Download
    
    Download --> OutputSuccess["Display success message"]
    ListStreams --> OutputList["Display stream information"]
    
    PrintError --> ExitError["Exit with error"]
    OutputSuccess --> ExitSuccess["Exit with success"]
    OutputList --> ExitSuccess
```

Sources: [aeneas/tools/download.py:39-126](), [aeneas/downloader.py:52-242]()

### Dependencies

The download tool requires the `youtube-dl` Python module:

```
pip install youtube-dl
```

If this dependency is missing, the tool will display an error message guiding the user to install it ([aeneas/tools/abstract_cli_program.py:538-542]()).

### Command-Line Usage

#### Basic Syntax

```
python -m aeneas.tools.download YOUTUBE_URL [OUTPUT_FILE] [OPTIONS]
```

#### Options

| Option | Description |
|--------|-------------|
| `--list` | List all available audio streams without downloading |
| `--format=IDX` | Download audio stream with the specified format |
| `--largest-audio` | Download the largest audio stream (default) |
| `--smallest-audio` | Download the smallest audio stream |

Sources: [aeneas/tools/download.py:51-69]()

#### Examples

```
# List available audio streams
python -m aeneas.tools.download https://www.youtube.com/watch?v=rU4a7AA8wM0 --list

# Download audio to specified file (largest stream by default)
python -m aeneas.tools.download https://www.youtube.com/watch?v=rU4a7AA8wM0 output/sonnet.m4a

# Download with specific format
python -m aeneas.tools.download https://www.youtube.com/watch?v=rU4a7AA8wM0 output/sonnet.m4a --format=140

# Download smallest audio stream
python -m aeneas.tools.download https://www.youtube.com/watch?v=rU4a7AA8wM0 output/sonnet.ogg --smallest-audio
```

Sources: [aeneas/tools/download.py:56-62]()

### Downloader Class

The core functionality is implemented in the `Downloader` class in the `aeneas.downloader` module.

```mermaid
classDiagram
    class Downloader {
        +TAG: string
        +audio_from_youtube(source_url, download, output_file_path, download_format, largest_audio): string or list
    }
    
    class DownloadError {
        Error raised when URL is invalid or network issues occur
    }
    
    Downloader --> DownloadError: raises
    Downloader --> "youtube_dl": uses
```

Sources: [aeneas/downloader.py:52-242]()

#### The audio_from_youtube Method

This method handles downloading audio streams from YouTube. Key parameters:

- `source_url`: YouTube video URL
- `download`: Boolean flag (True to download, False to list streams)
- `output_file_path`: Path to save the downloaded file (or None for temporary file)
- `download_format`: Specific format to download (if available)
- `largest_audio`: Boolean flag to select largest (True) or smallest (False) audio stream

The method employs a retry mechanism to handle temporary network issues, configured by `RuntimeConfiguration.DOWNLOADER_SLEEP` and `RuntimeConfiguration.DOWNLOADER_RETRY_ATTEMPTS`.

When the `--list` option is used, it returns a list of available audio streams with information about format, extension, bitrate, and file size.

Sources: [aeneas/downloader.py:66-242](), [aeneas/tests/net_test_downloader.py:37-105]()

## Future CLI Tools

According to the project documentation, there may be other CLI tools like `convert_syncmap`. However, these are not covered in the provided code snippets for this documentation.

Sources: [aeneas/tools/abstract_cli_program.py:24-27]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [aeneas/__init__.py](aeneas/__init__.py)
- [aeneas_check_setup.py](aeneas_check_setup.py)
- [check_dependencies.py](check_dependencies.py)
- [docs/source/conf.py](docs/source/conf.py)
- [install_dependencies.sh](install_dependencies.sh)
- [run_all_unit_tests.py](run_all_unit_tests.py)
- [wiki/HOWITWORKS.md](wiki/HOWITWORKS.md)
- [wiki/INSTALL.md](wiki/INSTALL.md)
- [wiki/PLATFORMS.md](wiki/PLATFORMS.md)
- [wiki/PYINSTALLER.md](wiki/PYINSTALLER.md)
- [wiki/TESTING.md](wiki/TESTING.md)

</details>



This page provides comprehensive instructions for installing and configuring aeneas on various operating systems. aeneas is a Python/C library and set of tools for automatic audio-text synchronization (forced alignment). For information about using aeneas after installation, please refer to the [Command Line Interface](#6) page.

## 1. Installation Overview

aeneas can be installed on Linux, Mac OS X, and Windows using different methods depending on your requirements and environment. This document covers all supported installation methods, required dependencies, and setup verification steps.

### 1.1 Supported Platforms

The table below lists the platforms where aeneas has been confirmed to work:

| OS                | 32/64 bit | Python 2.7 | Python 3.5+ | PyPy 5.x |
|-------------------|-----------|------------|-------------|----------|
| Linux (Debian/Ubuntu) | 32/64 | Yes | Yes | Yes |
| Mac OS X 10.9-10.12   | 64    | Yes | Yes | Yes |
| Windows 7/8.1/10      | 32/64 | Yes | Yes | Unknown |

Sources: [wiki/PLATFORMS.md:6-24]()

### 1.2 Installation Methods

The recommended installation methods for each platform are:

| Operating System | Recommended Installation Method |
|------------------|--------------------------------|
| Linux            | via `pip` |
| Mac OS X         | All-in-one installer or via `brew` |
| Windows          | All-in-one installer |

## 2. Dependencies

### 2.1 Required Dependencies

The following diagram shows the relationship between aeneas and its required dependencies:

```mermaid
graph TD
    aeneas["aeneas Library"]
    
    pylib["Python Dependencies"]
    bs4["BeautifulSoup4"]
    lxml["lxml"]
    numpy["numpy"]
    
    exttools["External Tools"]
    ffmpeg["FFmpeg"]
    ffprobe["FFprobe"]
    espeak["eSpeak"]
    
    cext["C Extensions"]
    cdtw["cdtw"]
    cmfcc["cmfcc"]
    cew["cew"]
    
    aeneas --> pylib
    pylib --> bs4
    pylib --> lxml
    pylib --> numpy
    
    aeneas --> exttools
    exttools --> ffmpeg
    exttools --> ffprobe
    exttools --> espeak
    
    aeneas --> cext
    cext --> cdtw
    cext --> cmfcc
    cext --> cew
```

Sources: [wiki/INSTALL.md:40-46](), [check_dependencies.py:89-102]()

#### Python Packages
- `BeautifulSoup4`: For text file parsing
- `lxml`: XML processing library
- `numpy`: Numerical operations (must be installed before aeneas)

#### External Tools
- `ffmpeg` and `ffprobe`: Audio file processing
- `espeak`: Text-to-speech synthesis

### 2.2 Optional Dependencies

- **Festival**: Alternative TTS engine (Linux, Mac)
- **eSpeak-ng**: Enhanced version of eSpeak
- **Cloud TTS Services**: AWS Polly, Nuance TTS
- **Platform-specific TTS**: MacOS TTS

### 2.3 C Extensions

aeneas includes C extensions that significantly improve performance:

```mermaid
graph TD
    pyImpl["Python Implementation"]
    pyDTW["DTW Algorithm"]
    pyMFCC["MFCC Extraction"]
    pyTTS["TTS Interface"]
    
    cExt["C/C++ Extensions"]
    cdtw["cdtw Extension"]
    cmfcc["cmfcc Extension"]
    cew["cew Extension (eSpeak)"]
    cfw["cfw Extension (Festival)"]
    
    envVars["Environment Variables"]
    withCDTW["AENEAS_WITH_CDTW"]
    withCEW["AENEAS_WITH_CEW"]
    withCMFCC["AENEAS_WITH_CMFCC"]
    forceCEW["AENEAS_FORCE_CEW"]
    forceCFW["AENEAS_FORCE_CFW"]
    
    pyDTW -->|"Falls back to"| cdtw
    pyMFCC -->|"Falls back to"| cmfcc
    pyTTS -->|"Falls back to"| cew
    pyTTS -->|"Falls back to"| cfw
    
    withCDTW -->|"Controls"| cdtw
    withCEW -->|"Controls"| cew
    withCMFCC -->|"Controls"| cmfcc
    forceCEW -->|"Forces"| cew
    forceCFW -->|"Forces"| cfw
```

Sources: [wiki/INSTALL.md:26-34]()

You can control C extension compilation with environment variables:

| Environment Variable | Purpose |
|---------------------|---------|
| `AENEAS_WITH_CDTW=False` | Disable cdtw compilation |
| `AENEAS_WITH_CEW=False` | Disable cew compilation |
| `AENEAS_WITH_CMFCC=False` | Disable cmfcc compilation |
| `AENEAS_FORCE_CEW=True` | Force cew compilation |
| `AENEAS_FORCE_CFW=True` | Force cfw compilation |

## 3. Installation Methods

### 3.1 OS-Independent Installation via `pip`

This method works on all supported platforms:

```mermaid
graph TD
    start["Start pip Installation"]
    instDeps["Install Dependencies:
    - ffmpeg/ffprobe
    - espeak
    - python-dev"]
    instNumpy["pip install numpy"]
    instAeneas["pip install aeneas"]
    verify["python aeneas_check_setup.py"]
    
    start --> instDeps
    instDeps --> instNumpy
    instNumpy --> instAeneas
    instAeneas --> verify
```

Steps:
1. Install dependencies:
   - `ffmpeg` and `ffprobe`
   - `espeak`
   - Python development package (`python-dev` or similar)

2. Install `aeneas`:
   ```bash
   pip install numpy
   pip install aeneas
   ```

**Note**: Install `numpy` before `aeneas`, otherwise the setup process will fail.

Sources: [wiki/INSTALL.md:39-56]()

### 3.2 Linux Installation

#### Via dependencies script and source
For Debian/Ubuntu-based distributions:

1. Use the dependencies installation script:
   ```bash
   wget https://raw.githubusercontent.com/readbeyond/aeneas/master/install_dependencies.sh
   bash install_dependencies.sh
   ```

2. Clone and set up aeneas:
   ```bash
   git clone https://github.com/ReadBeyond/aeneas.git
   cd aeneas
   pip install -r requirements.txt
   python setup.py build_ext --inplace
   python aeneas_check_setup.py
   ```

Sources: [wiki/INSTALL.md:58-103](), [install_dependencies.sh:32-67]()

### 3.3 Mac OS X Installation

Mac users have several options:

1. **All-in-one Installer** (recommended): Provides aeneas and all required dependencies in a single installer package. Download from the [SIL International releases page](https://github.com/sillsdev/aeneas-installer/releases).

2. **Via `brew`**:
   ```bash
   xcode-select --install
   brew update
   brew install danielbair/tap/aeneas
   ```

3. **Manual installation**:
   ```bash
   brew install espeak
   brew install ffmpeg
   brew install python
   # Add Python to path
   export PATH=/usr/local/bin:/usr/local/sbin:~/bin:$PATH
   # Install aeneas
   pip install numpy
   pip install aeneas
   ```

Sources: [wiki/INSTALL.md:106-271]()

### 3.4 Windows Installation

Windows users should use:

1. **All-in-one Installer** (strongly recommended): Provides aeneas and all required dependencies in a single installer package. Download from the [SIL International releases page](https://github.com/sillsdev/aeneas-installer/releases).

2. **Manual procedure**: Involves multiple steps including:
   - Creating a parent installation folder (e.g., `C:\sync`)
   - Installing eSpeak to `C:\sync\eSpeak`
   - Installing FFmpeg to `C:\sync\ffmpeg`
   - Installing Miniconda (Python 2.7.x)
   - Installing Python packages
   - Installing aeneas
   - Compiling C extensions

Sources: [wiki/INSTALL.md:274-489]()

## 4. Verifying Installation

After installation, verify that aeneas is correctly set up by running:

```bash
python aeneas_check_setup.py
```

A successful installation will show:

```
[INFO] aeneas         OK
[INFO] ffprobe        OK
[INFO] ffmpeg         OK
[INFO] espeak         OK
[INFO] aeneas.tools   OK
[INFO] aeneas.cdtw    COMPILED
[INFO] aeneas.cmfcc   COMPILED
[INFO] aeneas.cew     COMPILED
[INFO] All required dependencies are met and all available Python C extensions are compiled
[INFO] Enjoy running aeneas!
```

Sources: [aeneas_check_setup.py:89-127](), [check_dependencies.py:85-127]()

## 5. Troubleshooting

### 5.1 Common Issues

| Issue | Solution |
|-------|----------|
| Import errors for aeneas | Ensure aeneas and its dependencies are properly installed |
| Missing numpy | Install numpy before aeneas: `pip install numpy` |
| C extension compilation failures | Install development tools (`build-essential` on Linux) |
| FFmpeg/eSpeak not found | Ensure they're installed and in your PATH |

### 5.2 Platform-Specific Issues

#### Mac OS X Issues

- **C extension compilation failures**: Use `AENEAS_WITH_CEW=False` to disable problematic extensions:
  ```bash
  AENEAS_WITH_CEW=False python setup.py build_ext --inplace
  # or
  AENEAS_WITH_CEW=False pip install aeneas
  ```

- **eSpeak version issues**: Update brew and upgrade eSpeak:
  ```bash
  brew update && brew upgrade --cleanup espeak
  ```

#### Windows Issues

- **cew compilation issues**: The `cew` extension currently works only on 32-bit Windows machines
- **Unicode issues**: Set `PYTHONIOENCODING=UTF-8` in your environment
- **Path issues**: Ensure eSpeak and FFmpeg are properly added to the system PATH variable

Sources: [wiki/INSTALL.md:248-271](), [wiki/INSTALL.md:491-530]()

## 6. Installation for Developers

If you're developing with aeneas or want to run the test suite:

1. Clone the repository:
   ```bash
   git clone https://github.com/ReadBeyond/aeneas.git
   cd aeneas
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Compile C extensions:
   ```bash
   python setup.py build_ext --inplace
   ```

4. Run the verification script:
   ```bash
   python aeneas_check_setup.py
   ```

5. Run tests (optional):
   ```bash
   python run_all_unit_tests.py
   ```

Sources: [wiki/TESTING.md:1-116](), [run_all_unit_tests.py:72-152]()

## 7. Portable Distribution with PyInstaller

aeneas can be compiled into a standalone executable using PyInstaller:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller==3.1.1
   ```

2. Compile aeneas:
   ```bash
   # For a single file
   pyinstaller pyinstaller-onefile.spec
   # OR for a directory
   pyinstaller pyinstaller-onedir.spec
   ```

3. Distribute the file(s) created in the `dist/` directory

**Note**: Users will still need to install eSpeak and FFmpeg separately.

Sources: [wiki/PYINSTALLER.md:1-93]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [aeneas/__init__.py](aeneas/__init__.py)
- [aeneas_check_setup.py](aeneas_check_setup.py)
- [check_dependencies.py](check_dependencies.py)
- [docs/source/conf.py](docs/source/conf.py)
- [install_dependencies.sh](install_dependencies.sh)
- [requirements.txt](requirements.txt)
- [run_all_unit_tests.py](run_all_unit_tests.py)

</details>



This page documents the required dependencies for running the aeneas system. Aeneas relies on both Python packages and external system libraries to perform its audio-text synchronization functionality. For information about installing these dependencies, see [Installation Methods](#7.2).

## Core Python Dependencies

Aeneas requires the following Python packages to be installed:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| BeautifulSoup4 | 4.5.1 | HTML/XML parsing for text processing |
| lxml | 3.6.0 | XML processing for various formats |
| numpy | 1.9 | Numerical operations and array processing |

Sources: [requirements.txt:1-3]()

## External Dependencies

Aeneas depends on several external tools and libraries to provide its functionality. These dependencies fall into two main categories: audio processing and text-to-speech synthesis.

### Audio Processing Dependencies

```mermaid
flowchart LR
    subgraph "Audio Processing"
        direction TB
        Audio["Audio Files"] --> FFmpeg["FFmpeg/FFprobe"]
        FFmpeg --> AudioProcessor["AudioProcessor"]
        AudioProcessor --> MFCC["MFCC Extraction"]
    end
    
    subgraph "Dependency Libraries"
        direction TB
        lib1["flac"] --> FFmpeg
        lib2["libsndfile"] --> FFmpeg
        lib3["libasound"] --> FFmpeg
        lib4["vorbis-tools"] --> FFmpeg
    end
```

Sources: [install_dependencies.sh:48-49](), [install_dependencies.sh:62]()

### Text-to-Speech Dependencies

```mermaid
flowchart LR
    subgraph "Text-to-Speech System"
        direction TB
        TextFile["Text File"] --> TextProcessor["TextProcessor"]
        TextProcessor --> TTS["TTS Interface"]
        TTS --> Outputs["Synthesized Audio"]
    end
    
    subgraph "TTS Engines"
        direction TB
        TTS --> espeak["eSpeak/eSpeak-NG"]
        TTS --> festival["Festival"]
        TTS --> other["Other TTS Engines"]
    end
    
    subgraph "System Dependencies"
        lib1["espeak"] --> espeak
        lib2["espeak-data"] --> espeak
        lib3["libespeak1"] --> espeak
        lib4["libespeak-dev"] --> espeak
        lib5["festival packages"] --> festival
    end
```

Sources: [install_dependencies.sh:52-54](), [install_dependencies.sh:56-58]()

The following table summarizes the external dependencies required by aeneas:

| Category | Dependency | Purpose |
|----------|------------|---------|
| Audio Processing | ffmpeg | Audio file conversion and processing |
| Text-to-Speech | espeak | Speech synthesis for most languages |
| Text-to-Speech | festival | Alternative speech synthesis |
| Build | build-essential | Tools for building C extensions |
| XML Processing | libxml2-dev, libxslt-dev | XML parsing support for lxml |
| Audio Processing | flac, libasound2-dev, libsndfile1-dev, vorbis-tools | Audio codec support |
| Compression | zlib1g-dev | Compression library |
| Python | python-dev, python-pip | Python development files |

Sources: [install_dependencies.sh:48-64]()

## C Extensions

Aeneas includes C extensions for performance-critical operations. These extensions require additional build dependencies to compile successfully.

```mermaid
flowchart TB
    subgraph "C Extensions"
        CDTW["CDTW Extension"] --> DTWAligner["DTW Aligner"]
        CMFCC["CMFCC Extension"] --> AudioMFCC["Audio MFCC"]
        CEW["CEW Extension"] --> ESpeakWrapper["eSpeak Wrapper"]
        CFW["CFW Extension"] --> FestivalWrapper["Festival Wrapper"]
    end
    
    subgraph "Build Dependencies"
        build["build-essential"] --> CDTW
        build --> CMFCC
        build --> CEW
        build --> CFW
        espeakDev["libespeak-dev"] --> CEW
        festivalDev["festival packages"] --> CFW
    end
    
    subgraph "Performance Impact"
        DTWAligner --> Speed["Faster Alignment"]
        AudioMFCC --> Efficiency["Efficient MFCC Extraction"]
        ESpeakWrapper --> TTSSpeed["Optimized TTS"]
        FestivalWrapper --> TTSAlt["Alternative TTS"]
    end
```

Sources: [check_dependencies.py:115-126]()

## Dependency Verification

Aeneas provides tools to verify that all dependencies are correctly installed. The verification process checks both required Python packages and optional C extensions.

```mermaid
flowchart TB
    start["Start Verification"] --> CheckImport["Check aeneas Import"]
    CheckImport -->|Success| Diagnostics["Run aeneas.diagnostics.Diagnostics.check_all()"]
    CheckImport -->|Failure| ImportError["Missing Python Packages"]
    
    Diagnostics --> CheckDependencies["Check Required Dependencies"]
    Diagnostics --> CheckCExtensions["Check C Extensions"]
    
    CheckDependencies -->|All OK| DepsOK["Dependencies OK"]
    CheckDependencies -->|Missing| DepsError["Dependencies Missing"]
    
    CheckCExtensions -->|All OK| CExtOK["C Extensions OK"]
    CheckCExtensions -->|Missing| CExtWarning["C Extensions Missing (slower)"]
    
    DepsOK --> FinalCheck["Final Verification"]
    CExtOK --> FinalCheck
    CExtWarning --> FinalCheck
    
    FinalCheck -->|All Critical OK| Success["System Ready"]
    FinalCheck -->|Critical Missing| Failure["Setup Incomplete"]
```

Sources: [check_dependencies.py:85-127](), [aeneas_check_setup.py:85-127]()

## Dependency Relationships to System Components

The following diagram illustrates how dependencies relate to the main components of the aeneas system:

```mermaid
flowchart TB
    subgraph "Core Components"
        Task["Task"] --> ExecuteTask["ExecuteTask"]
        ExecuteTask --> AudioProcessor["AudioProcessor"]
        ExecuteTask --> TextProcessor["TextProcessor"]
        ExecuteTask --> Aligner["DTW Aligner"]
    end
    
    subgraph "Python Dependencies"
        numpy["numpy"] --> AudioProcessor
        numpy --> Aligner
        bs4["BeautifulSoup4"] --> TextProcessor
        lxml["lxml"] --> TextProcessor
    end
    
    subgraph "External Dependencies"
        ffmpeg["FFmpeg"] --> AudioProcessor
        espeak["eSpeak"] --> TextProcessor
        festival["Festival"] --> TextProcessor
    end
    
    subgraph "C Extensions"
        cmfcc["CMFCC Extension"] --> AudioProcessor
        cdtw["CDTW Extension"] --> Aligner
        cew["CEW Extension"] --> TextProcessor
        cfw["CFW Extension"] --> TextProcessor
    end
```

Sources: [check_dependencies.py:115-127]()

## System Requirements

Aeneas has been tested on the following platforms:

| Platform | Versions |
|----------|----------|
| Linux | Debian, Ubuntu, CentOS |
| macOS | 10.7 and newer |
| Windows | 7, 8, 10 |

Note that the installation process varies by platform, especially for the external dependencies like FFmpeg and the TTS engines. For platform-specific installation instructions, refer to [Installation Methods](#7.2).

## Why These Dependencies?

Each dependency serves a specific purpose in the aeneas workflow:

1. **Audio Processing**:
   - FFmpeg handles audio file conversion, extraction, and format support
   - Audio libraries (flac, libsndfile, etc.) provide codec support

2. **Text Processing**:
   - BeautifulSoup4 and lxml parse and process text files in various formats
   - TTS engines (eSpeak, Festival) convert text to speech for alignment

3. **Numerical Processing**:
   - numpy provides efficient numerical operations for signal processing
   - C extensions optimize performance-critical algorithms

4. **Build Tools**:
   - build-essential and development libraries allow compiling C extensions

Sources: [check_dependencies.py:95-102](), [install_dependencies.sh:48-64]()

## Checking Dependencies

You can verify your installation using the included check script:

```
python check_dependencies.py
```

This script will check:
1. If the aeneas package can be imported
2. If all required dependencies are available
3. If C extensions are properly compiled and functional

A successful check will report that all dependencies are met, while a failed check will indicate missing components.

Sources: [check_dependencies.py:108-132](), [aeneas_check_setup.py:108-132]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [debian/changelog](debian/changelog)
- [debian/compat](debian/compat)
- [debian/control](debian/control)
- [debian/copyright](debian/copyright)
- [debian/python-aeneas.install](debian/python-aeneas.install)
- [debian/python-aeneas.lintian-overrides](debian/python-aeneas.lintian-overrides)
- [debian/python3-aeneas.install](debian/python3-aeneas.install)
- [debian/python3-aeneas.lintian-overrides](debian/python3-aeneas.lintian-overrides)
- [debian/rules](debian/rules)
- [setup.py](setup.py)

</details>



This page details the different methods for installing aeneas, a Python/C library for automatic audio and text synchronization. You'll learn how to install aeneas using various approaches, including pip, package managers, and from source code. For information about the required dependencies, see [Dependencies](#7.1). For details on setting up the C extensions for performance optimization, see [C Extensions Setup](#7.3).

## Overview of Installation Options

Aeneas can be installed through several methods, depending on your platform and requirements:

1. **Python Package Index (PyPI)** - Using pip, the standard Python package manager
2. **Platform-specific package managers** - Debian/Ubuntu packages
3. **Source code installation** - Building and installing from the GitHub repository
4. **Pre-built packages** - For Windows and macOS systems

The installation method you choose will depend on your operating system, whether you need the performance-enhancing C extensions, and your specific requirements.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        direction TB
        PIP["pip install"] --> PY["Python Package"]
        SRC["Source Code"] --> PY
        DEB["Debian/Ubuntu\nPackage"] --> PY
        PKG["Pre-built Packages\n(Windows/macOS)"] --> PY
        
        PY --> BASIC["Basic Installation"]
        PY --> CEXT["With C Extensions"]
        
        BASIC --> NU["Python + NumPy"]
        CEXT --> PERF["Performance-Enhanced\nComponents"]
    end
    
    subgraph "Optional Components"
        PERF --> CDTW["cdtw Extension"]
        PERF --> CMFCC["cmfcc Extension"]
        PERF --> CEW["cew Extension"]
        PERF --> CFW["cfw Extension"]
    end
```

Sources: [setup.py:339-358](), [debian/control:1-37]()

## Prerequisites

Before installing aeneas, ensure you have the following prerequisites:

1. **Python** - Compatible with both Python 2.7.x and Python 3.4.x or later
2. **NumPy** - Required for all installation methods 
3. **C compiler** - Only if building the C extensions from source

```mermaid
graph TD
    subgraph "Required Dependencies"
        PY["Python 2.7.x or 3.4+"]
        NP["NumPy"]
        CC["C Compiler (for C extensions)"]
    end
    
    subgraph "Optional Dependencies"
        FFM["FFmpeg"]
        ESP["eSpeak/eSpeak-ng"]
        FES["Festival (for cfw)"]
    end
    
    PY --> INST["Aeneas Installation"]
    NP --> INST
    CC -.-> INST
    
    FFM -.-> INST
    ESP -.-> INST
    FES -.-> INST
```

Sources: [setup.py:187-195](), [debian/control:5-13]()

## Installing with pip

The recommended way to install aeneas is using pip, Python's package manager.

### Basic Installation

For a basic installation without C extensions:

```bash
pip install aeneas
```

This will install aeneas with its Python dependencies but without the performance-enhancing C extensions.

### Installing with C Extensions

To install with C extensions for improved performance:

```bash
pip install aeneas
```

By default, the setup script will attempt to build the available C extensions for your platform. You can control which extensions to build using environment variables (see the C Extensions section below).

Sources: [setup.py:339-358]()

## Installing from Source

To install the latest version directly from the source code:

1. Clone the repository:
   ```bash
   git clone https://github.com/readbeyond/aeneas.git
   cd aeneas
   ```

2. Install using setup.py:
   ```bash
   python setup.py install
   ```

The setup.py script will detect your platform and attempt to build the appropriate C extensions.

Sources: [setup.py:25-60](), [setup.py:339-358]()

## Platform-Specific Installation

### Debian/Ubuntu

Aeneas is available as a Debian package for both Python 2 and Python 3:

```bash
# For Python 2
sudo apt-get install python-aeneas

# For Python 3
sudo apt-get install python3-aeneas
```

The Debian packages include dependencies like espeak, vorbis-tools, ffmpeg, and flac.

Sources: [debian/control:17-37](), [debian/changelog:1-6]()

### Windows and macOS

The setup.py file indicates that there are special considerations for compiling C extensions on Windows and macOS. For these platforms, pre-built packages may be available:

1. **Windows**: The repository includes special handling for setting up the `cew` extension on Windows, which involves copying the eSpeak DLL files to the appropriate locations.

2. **macOS**: Compiling the C extensions requires additional steps, such as installing libespeak via Homebrew.

The installation documentation referenced in setup.py suggests that there are installers available for these platforms.

Sources: [setup.py:69-145](), [setup.py:300-328]()

## C Extensions

Aeneas includes several C extensions that significantly improve performance:

```mermaid
graph TD
    subgraph "C Extensions"
        CDTW["cdtw - Dynamic Time Warping"]
        CMFCC["cmfcc - MFCC Feature Extraction"]
        CEW["cew - eSpeak Wrapper"]
        CFW["cfw - Festival Wrapper"]
    end
    
    subgraph "Performance Benefits"
        CDTW --> DTW["Faster alignment\nalgorithm"]
        CMFCC --> FE["Faster audio\nfeature extraction"]
        CEW --> TTS1["Faster text-to-speech\nwith eSpeak"]
        CFW --> TTS2["Faster text-to-speech\nwith Festival"]
    end
```

### Controlling C Extension Compilation

You can control which C extensions are built during installation by setting environment variables:

| Environment Variable | Default | Description |
|----------------------|---------|-------------|
| `AENEAS_WITH_CDTW`   | `True`  | Build the cdtw extension for faster DTW alignment |
| `AENEAS_WITH_CMFCC`  | `True`  | Build the cmfcc extension for faster MFCC extraction |
| `AENEAS_WITH_CEW`    | `True`  | Build the cew extension for faster eSpeak TTS |
| `AENEAS_FORCE_CEW`   | `False` | Force building cew extension without checks |
| `AENEAS_FORCE_CFW`   | `False` | Force building cfw extension without checks |

For example, to install aeneas without the cew extension:

```bash
AENEAS_WITH_CEW=False pip install aeneas
```

Sources: [setup.py:174-178](), [setup.py:270-337]()

### Platform-Specific C Extension Notes

#### Linux
- All C extensions should build without issues on most Linux distributions
- Required development packages (headers) should be installed

#### macOS
- Building the `cew` extension on macOS is experimental
- Requires installing libespeak via Homebrew:
  ```bash
  brew update && brew upgrade --cleanup espeak
  ```

#### Windows
- Building the `cew` extension on Windows requires special setup
- The setup script attempts to locate and copy the eSpeak DLL and LIB files
- The script looks for eSpeak DLL in various standard locations and copies it to the appropriate directory

Sources: [setup.py:300-328](), [setup.py:69-145]()

## Verifying Installation

After installation, you can verify that aeneas is properly installed by running:

```bash
python -m aeneas.diagnostics
```

or using the provided script:

```bash
python aeneas_check_setup.py
```

These tools will check that all components are correctly installed and will report any issues with dependencies or C extensions.

Sources: [debian/python-aeneas.install:1-4](), [debian/python3-aeneas.install:1-4]()

## Version History

The current stable version is 1.7.3.1, which includes:
- Fixes for spurious warnings about UTF-8 encoding
- Addition of Debian packaging for python3-aeneas

Previous versions have added features like:
- TextGrid output format
- MFCC masking for better word-level alignment
- AWS Polly TTS API wrapper
- Various TTS engine wrappers
- Improved Python C extensions compatibility

Sources: [debian/changelog:1-158](), [setup.py:60]()

---

# Page: C Extensions Setup

# C Extensions Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)
- [wiki/HOWITWORKS.md](wiki/HOWITWORKS.md)
- [wiki/INSTALL.md](wiki/INSTALL.md)
- [wiki/PLATFORMS.md](wiki/PLATFORMS.md)
- [wiki/PYINSTALLER.md](wiki/PYINSTALLER.md)
- [wiki/TESTING.md](wiki/TESTING.md)

</details>



This page provides detailed information on setting up, configuring, and troubleshooting the C extensions in aeneas. These extensions significantly improve performance for computationally intensive operations. For general installation instructions, see [Installation Methods](#7.2), and for information about dependencies, see [Dependencies](#7.1).

## 1. Overview of C Extensions

Aeneas includes several C extensions that accelerate critical performance-sensitive algorithms. While the entire system works in pure Python mode, using these extensions can provide significant speed improvements (5-20x faster depending on the task).

```mermaid
flowchart TD
    subgraph "Python Implementation" 
        PyDTW["Python DTW Algorithm"]
        PyMFCC["Python MFCC Extraction"]
        PyESpeak["Python eSpeak Interface"]
        PyFestival["Python Festival Interface"]
    end
    
    subgraph "C/C++ Extensions"
        CDTW["CDTW Extension"]
        CMFCC["CMFCC Extension"]
        CEW["CEW Extension (eSpeak)"]
        CFW["CFW Extension (Festival)"]
    end
    
    PyDTW -->|"falls back to"| CDTW
    PyMFCC -->|"falls back to"| CMFCC
    PyESpeak -->|"falls back to"| CEW
    PyFestival -->|"falls back to"| CFW
    
    CDTW -->|"accelerates"| DTWAligner
    CMFCC -->|"accelerates"| AudioFileMFCC
    CEW -->|"accelerates"| ESpeakTTSWrapper
    CFW -->|"accelerates"| FestivalTTSWrapper
    
    RuntimeConfiguration -->|"controls usage of"| CDTW
    RuntimeConfiguration -->|"controls usage of"| CMFCC
    RuntimeConfiguration -->|"controls usage of"| CEW
    RuntimeConfiguration -->|"controls usage of"| CFW
```

Sources: [setup.py:207-256](), [setup.py:270-337]()

### 1.1. Available Extensions

Aeneas provides the following C extensions:

| Extension | Purpose | Performance Gain | Platform Support |
|-----------|---------|------------------|------------------|
| `cdtw` | Accelerates Dynamic Time Warping algorithm | 10-20x | All platforms |
| `cmfcc` | Accelerates MFCC feature extraction | 5-10x | All platforms |
| `cew` | Accelerates eSpeak TTS integration | 2-5x | Linux, Mac OS X*, Windows 32-bit** |
| `cfw` | Accelerates Festival TTS integration | 2-5x | Linux, Mac OS X* only |

\* Experimental on Mac OS X  
\** Experimental on Windows, 32-bit only

Sources: [wiki/PLATFORMS.md:27-30](), [wiki/PLATFORMS.md:41-42]()

### 1.2. Extension Structure

All C extensions follow a similar structure with Python binding code and core implementation files:

```mermaid
graph TD
    subgraph "aeneas" ["aeneas Package Structure"]
        cdtw["cdtw/"]
        cmfcc["cmfcc/"]
        cew["cew/"]
        cfw["cfw/"]
        cint["cint/"]
        cwave["cwave/"]
    end
    
    cdtw --> cdtw_py["cdtw_py.c (Python bindings)"]
    cdtw --> cdtw_func["cdtw_func.c (Implementation)"]
    cdtw -->|"depends on"| cint
    
    cmfcc --> cmfcc_py["cmfcc_py.c (Python bindings)"]
    cmfcc --> cmfcc_func["cmfcc_func.c (Implementation)"]
    cmfcc -->|"depends on"| cint
    cmfcc -->|"depends on"| cwave_func["cwave_func.c"]
    
    cew --> cew_py["cew_py.c (Python bindings)"]
    cew --> cew_func["cew_func.c (Implementation)"]
    
    cfw --> cfw_py["cfw_py.cc (Python bindings)"]
    cfw --> cfw_func["cfw_func.cc (Implementation)"]
    
    cint --> cint_c["cint.c (Common utilities)"]
```

Sources: [MANIFEST.in:1-7]()

## 2. Controlling Extension Compilation

You can control which extensions are compiled during installation using environment variables:

| Environment Variable | Effect |
|---------------------|--------|
| `AENEAS_WITH_CDTW=False` | Disables compilation of `cdtw` |
| `AENEAS_WITH_CMFCC=False` | Disables compilation of `cmfcc` |
| `AENEAS_WITH_CEW=False` | Disables compilation of `cew` |
| `AENEAS_FORCE_CEW=True` | Forces compilation of `cew` without platform checks |
| `AENEAS_FORCE_CFW=True` | Forces compilation of `cfw` without platform checks |

Example usage:

```bash
# Skip compiling the cew extension
AENEAS_WITH_CEW=False pip install aeneas

# or when building from source
AENEAS_WITH_CEW=False python setup.py build_ext --inplace
```

Sources: [setup.py:174-178](), [wiki/INSTALL.md:26-34]()

## 3. Platform-Specific Setup

### 3.1. Linux

On Linux, all C extensions are supported and generally compile without issues:

1. Ensure you have the necessary build tools and dependencies:
   - Python development headers (`python-dev`)
   - C compiler (gcc/clang)
   - NumPy
   - For `cew`: eSpeak installed with development files
   - For `cfw`: Festival installed with development files

2. Install with pip or build from source:
   ```bash
   # Install NumPy first
   pip install numpy
   pip install aeneas
   
   # or build from source
   python setup.py build_ext --inplace
   ```

Sources: [wiki/INSTALL.md:58-104]()

### 3.2. Mac OS X

On Mac OS X, `cdtw` and `cmfcc` usually compile without issues, but `cew` and `cfw` require additional setup:

1. For `cew`, you need a special version of eSpeak that provides the shared library:
   ```bash
   brew update && brew upgrade --cleanup espeak
   ```

2. If you encounter issues with `cew`, you can disable it:
   ```bash
   AENEAS_WITH_CEW=False pip install aeneas
   ```

3. `cfw` is experimental on Mac OS X and requires manual installation of Festival with development files.

Sources: [wiki/INSTALL.md:248-271](), [setup.py:302-315]()

### 3.3. Windows

Windows setup is more complex, especially for `cew`:

1. `cdtw` and `cmfcc` usually compile without issues
2. `cew` works only on 32-bit Windows and requires specific setup:
   - Copy `espeak_sapi.dll` from the eSpeak installation to `C:\Windows\System32\espeak.dll` (note the filename change)
   - Copy `espeak.lib` from the `thirdparty/` directory to Python's `libs` directory

The setup script attempts to handle these file operations automatically but may fail if eSpeak is installed in a non-standard location or if you lack administrative privileges.

```mermaid
flowchart TD
    setup["setup.py prepare_cew_for_windows()"]
    check_dll["Check for espeak.dll in aeneas/cew/"]
    copy_dll["Copy espeak_sapi.dll to aeneas/cew/espeak.dll"]
    check_lib["Check for espeak.lib"]
    copy_lib["Copy thirdparty/espeak.lib to current directory"]
    
    setup --> check_dll
    check_dll -->|"not found"| copy_dll
    check_dll -->|"found"| check_lib
    copy_dll --> check_lib
    check_lib -->|"not found"| copy_lib
    check_lib -->|"found"| success["Ready to compile CEW"]
    copy_lib --> success
    
    classDef process fill:#fff,stroke:#000;
    classDef decision fill:#fff,stroke:#000;
    class setup,copy_dll,copy_lib,success process;
    class check_dll,check_lib decision;
```

Sources: [setup.py:69-145](), [wiki/INSTALL.md:491-530]()

## 4. Verifying Extension Installation

To verify that the C extensions are properly compiled and working:

1. Run the aeneas diagnostic script:
   ```bash
   python -m aeneas.diagnostics
   ```
   
   Or run the standalone checker:
   ```bash
   python aeneas_check_setup.py
   ```

2. Look for output like:
   ```
   [INFO] aeneas.cdtw    COMPILED
   [INFO] aeneas.cmfcc   COMPILED
   [INFO] aeneas.cew     COMPILED
   ```

3. To explicitly test if a specific extension is working:
   ```python
   import aeneas.globalconstants as gc
   from aeneas.runtimeconfiguration import RuntimeConfiguration
   
   # Create configuration
   config = RuntimeConfiguration()
   
   # Check if an extension is available and enabled
   print(f"CDTW available: {config.c_extensions.cdtw}")
   print(f"CMFCC available: {config.c_extensions.cmfcc}")
   print(f"CEW available: {config.c_extensions.cew}")
   ```

Sources: [wiki/INSTALL.md:457-488]()

## 5. Troubleshooting

### 5.1. Common Issues with CEW

1. **Missing espeak.dll on Windows**:
   - Manually copy `espeak_sapi.dll` from your eSpeak installation directory to `C:\Windows\System32\espeak.dll`
   - Ensure you've renamed the file from `espeak_sapi.dll` to `espeak.dll`

2. **Missing espeak.lib on Windows**:
   - Copy `espeak.lib` from the `thirdparty/` directory to your Python's libs directory

3. **Library not loading on Mac OS X**:
   - Ensure you've installed eSpeak using the updated Homebrew formula:
     ```bash
     brew update && brew upgrade --cleanup espeak
     ```

4. **As a last resort**, disable the problematic extension:
   ```bash
   AENEAS_WITH_CEW=False pip install aeneas
   ```

Sources: [wiki/INSTALL.md:248-271](), [wiki/INSTALL.md:491-530]()

### 5.2. Performance Considerations

If you need to run aeneas at scale, ensure that the C extensions are properly compiled, especially `cdtw` and `cmfcc` which provide the greatest performance gains. You can verify if the extensions are being used by enabling debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
# Run your aeneas task
```

Look for log messages indicating which implementation (Python or C) is being used.

Sources: [wiki/TESTING.md:1-116]()

## 6. Using C Extensions at Runtime

The C extensions will be used automatically if available. You can also explicitly control their usage through the `RuntimeConfiguration`:

```python
from aeneas.runtimeconfiguration import RuntimeConfiguration

# Create configuration with all C extensions disabled
config = RuntimeConfiguration()
config.c_extensions.cdtw = False
config.c_extensions.cmfcc = False
config.c_extensions.cew = False

# Pass this configuration to your Task
from aeneas.task import Task
task = Task(config=config)
```

This allows you to test your application with and without C extensions to ensure it works in all environments.

Sources: [setup.py:177-178]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [venvs/manage_venvs.sh](venvs/manage_venvs.sh)
- [venvs/run_tests.sh](venvs/run_tests.sh)

</details>



This page provides resources and guidance for developers who wish to work on or extend the aeneas codebase. It covers setting up a development environment, running tests, and extending the system with new features. For information about installing aeneas for regular use, see [Installation and Setup](#7).

## Development Environment Setup

Setting up a proper development environment is crucial for working with aeneas. The repository includes helpful scripts to manage Python virtual environments for different Python versions.

### Virtual Environment Management

The `manage_venvs.sh` script provides a comprehensive way to create and manage development environments for aeneas:

```mermaid
flowchart TD
    User["Developer"] -->|"bash manage_venvs.sh <python-version> <action>"| Script["manage_venvs.sh"]
    
    Script -->|"install"| CreateVenv["Create Virtual Environment"]
    Script -->|"deps"| InstallDeps["Install Dependencies"]
    Script -->|"tests"| CopyTests["Copy Tests"]
    Script -->|"sdist"| InstallSDist["Install from Source Dist"]
    Script -->|"uninstall"| RemoveVenv["Remove Virtual Environment"]
    Script -->|"full"| FullSetup["Complete Setup\n(install+deps+tests)"]
    
    CreateVenv --> VenvDir["Virtual Environment Directory"]
    InstallDeps --> DepsInstalled["Numpy, lxml, etc."]
    CopyTests --> TestsReady["Tests Ready to Run"]
    
    subgraph "Supported Python Versions"
        Py27["Python 2.7"]
        Py35["Python 3.5"]
        Py36["Python 3.6"]
        PyPy["PyPy"]
    end
```

Sources: [venvs/manage_venvs.sh:1-292]()

To set up a development environment:

1. **Create a virtual environment**:
   ```bash
   bash venvs/manage_venvs.sh py2.7 install  # For Python 2.7
   # Or
   bash venvs/manage_venvs.sh py3.6 install  # For Python 3.6
   # Or
   bash venvs/manage_venvs.sh pypy install   # For PyPy
   ```

2. **Install dependencies**:
   ```bash
   bash venvs/manage_venvs.sh py2.7 deps
   ```

3. **Complete setup** (create environment, install dependencies, and prepare tests):
   ```bash
   bash venvs/manage_venvs.sh py2.7 full
   ```

### Key Dependencies

The development environment installs the following dependencies:

| Category | Dependencies |
|----------|-------------|
| Core | numpy, lxml |
| Web Services | boto3, requests |
| Text Processing | BeautifulSoup4 |
| Media Processing | Pillow |
| File Formats | tgt, youtube-dl |

Sources: [venvs/manage_venvs.sh:41-82]()

## Testing Framework

aeneas includes a comprehensive testing framework with different test categories to ensure code quality and correctness.

### Test Categories

```mermaid
graph TD
    subgraph "Test Categories"
        Fast["Fast Tests\n(Unit Tests)"]
        Bench["Benchmark Tests\n(Performance)"]
        Tool["Tool Tests\n(CLI Tools)"]
        Long["Long Tests\n(Comprehensive)"]
        Net["Network Tests\n(Web Services)"]
    end
    
    Developer -->|"run_tests.sh"| TestRunner["Test Runner"]
    TestRunner --> Fast
    TestRunner --> Bench
    TestRunner --> Tool
    TestRunner --> Long
    TestRunner --> Net
    
    Fast -->|"Validates"| CoreFunctionality["Core Functionality"]
    Bench -->|"Measures"| Performance["Performance"]
    Tool -->|"Tests"| CLITools["Command Line Tools"]
    Long -->|"Validates"| EdgeCases["Edge Cases & Integration"]
    Net -->|"Tests"| WebServices["Web Services Integration"]
```

Sources: [venvs/run_tests.sh:50-78]()

### Running Tests

The `run_tests.sh` script provides a convenient way to run tests:

```bash
bash venvs/run_tests.sh py2.7 all      # Run all tests
bash venvs/run_tests.sh py2.7 fast     # Run only fast tests
bash venvs/run_tests.sh py2.7 nonet    # Run all tests except network tests
bash venvs/run_tests.sh py2.7 noben    # Run all tests except benchmark tests
```

Tests are run using the `run_all_unit_tests.py` script, which accepts flags to specify test categories:

```
-v: Verbose output
-b: Run benchmark tests
-t: Run tool tests
-l: Run long tests
-n: Run network tests
```

Sources: [venvs/run_tests.sh:1-228]()

## Source Code Structure

Understanding the aeneas source code structure is essential for development.

```mermaid
classDiagram
    class Task {
        +audio_file_path
        +text_file_path
        +sync_map_file_path
        +configuration
        +output_sync_map_file()
    }
    
    class ExecuteTask {
        +task
        +execute()
        -_execute_single_level_task()
        -_execute_multi_level_task()
    }
    
    class AudioProcessing {
        +AudioFile
        +AudioFileMFCC
        +compute_mfcc()
    }
    
    class TextProcessing {
        +TextFile
        +parse_text()
    }
    
    class TTSEngine {
        +BaseTTSWrapper
        +ESpeakTTSWrapper
        +FestivalTTSWrapper
        +synthesize_text()
    }
    
    class Aligner {
        +DTWAligner
        +compute_alignment()
    }
    
    class CExtensions {
        +CDTW
        +CMFCC
        +CEW
        +CFW
    }
    
    Task <-- ExecuteTask
    ExecuteTask --> AudioProcessing
    ExecuteTask --> TextProcessing
    ExecuteTask --> TTSEngine
    ExecuteTask --> Aligner
    AudioProcessing <-- CExtensions
    TTSEngine <-- CExtensions
    Aligner <-- CExtensions
```

## Extending aeneas

aeneas is designed to be extensible in several key areas. Developers can add new functionality while maintaining compatibility with the existing system.

### Core Extension Points

```mermaid
graph TD
    subgraph "Extension Points"
        TTS["Text-to-Speech Engines"]
        OutputFormats["Sync Map Output Formats"]
        AdjustmentAlgorithms["Boundary Adjustment Algorithms"]
        CExtensions["C Extensions"]
    end
    
    TTS -->|"Extend"| TTSEngine["BaseTTSWrapper Class"]
    OutputFormats -->|"Extend"| SyncMapFormatter["SyncMapFormatter Class"]
    AdjustmentAlgorithms -->|"Extend"| ABA["AdjustBoundaryAlgorithm Class"]
    CExtensions -->|"Optimize"| PerformanceCritical["Performance-Critical Code"]
    
    TTSEngine --> CustomTTS["Your Custom TTS Implementation"]
    SyncMapFormatter --> CustomFormat["Your Custom Output Format"]
    ABA --> CustomAlgorithm["Your Custom Adjustment Algorithm"]
    PerformanceCritical --> OptimizedCode["Your Optimized C Implementation"]
```

### Adding a New TTS Engine

To add support for a new Text-to-Speech engine:

1. Create a new class that inherits from `BaseTTSWrapper`
2. Implement the required methods, especially `synthesize_multiple()`
3. Register the new TTS engine in the appropriate configuration system

### Adding a New Output Format

To add a new sync map output format:

1. Add a new output format identifier in the appropriate configuration
2. Create a formatter class that converts the internal sync map representation to the desired format
3. Register the new formatter in the output format handler

### Working with C Extensions

For performance-critical code, aeneas uses C extensions. To work with these extensions:

1. Ensure your development environment has the necessary C/C++ compilers
2. Understand the existing C extensions:
   - CDTW: Dynamic Time Warping implemented in C
   - CMFCC: MFCC extraction implemented in C
   - CEW: eSpeak wrapper in C
   - CFW: Festival wrapper in C++

Sources: [venvs/manage_venvs.sh:153-160]()

## Building and Packaging

The development scripts include functionality for creating source distributions:

```bash
bash venvs/manage_venvs.sh py2.7 sdist     # Install from source distribution
```

This command uninstalls any existing aeneas installation, installs the new distribution, and runs diagnostic checks to ensure everything is working correctly.

Sources: [venvs/manage_venvs.sh:84-162]()

## Development Best Practices

When contributing to aeneas, consider these best practices:

1. **Test Coverage**: Ensure your changes have appropriate test coverage
2. **Documentation**: Update documentation to reflect your changes
3. **Compatibility**: Maintain compatibility with supported Python versions
4. **Performance**: Be mindful of performance implications, especially for audio processing code
5. **C Extensions**: Provide Python fallbacks for C extensions to ensure compatibility

## Contribution Workflow

For contributing to aeneas:

1. Set up your development environment
2. Make your changes
3. Run tests to ensure functionality
4. Create a pull request with a clear description of your changes

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)
- [venvs/manage_venvs.sh](venvs/manage_venvs.sh)
- [venvs/run_tests.sh](venvs/run_tests.sh)

</details>



This page explains how to set up and configure a development environment for working on the aeneas codebase. It covers creating virtual environments, installing dependencies, building C extensions, and running tests. For detailed information about testing specifically, see [Testing](#8.2).

## Requirements

Before setting up a development environment for aeneas, you need the following prerequisites:

- Python (2.7, 3.5, 3.6, or PyPy)
- virtualenv tool
- NumPy
- C/C++ compiler (for building extensions)
- External dependencies:
  - FFmpeg (for audio processing)
  - eSpeak or Festival (for text-to-speech)

Sources: [setup.py:187-195]()

## Development Environment Components

Below is a diagram showing the main components of the aeneas development environment:

```mermaid
graph TD
    subgraph "Development Environment"
        Dev["Developer Workstation"]
        VEnv["Python Virtual Environment"]
        Dev -->|"Creates"| VEnv
        
        subgraph "Components"
            PyCode["Python Code"]
            CCode["C Extensions"]
            Tests["Test Suite"]
            Docs["Documentation"]
        end
        
        VEnv -->|"Contains"| PyCode
        VEnv -->|"Builds"| CCode
        VEnv -->|"Runs"| Tests
        VEnv -->|"Generates"| Docs
        
        subgraph "Dependencies"
            NumPy["NumPy"]
            FFmpeg["FFmpeg"]
            TTS["TTS Engines\n(eSpeak/Festival)"]
            OtherDeps["Other Dependencies\n(lxml, BeautifulSoup4, etc.)"]
        end
        
        VEnv -->|"Requires"| NumPy
        VEnv -->|"Requires"| FFmpeg
        VEnv -->|"Requires"| TTS
        VEnv -->|"Requires"| OtherDeps
    end
```

Sources: [setup.py:35-50](), [venvs/manage_venvs.sh:63-82]()

## Setting Up a Development Environment

aeneas includes helper scripts to set up development environments for different Python versions. These scripts create isolated virtual environments for development and testing.

### Creating a Virtual Environment

The `manage_venvs.sh` script in the `venvs` directory helps create and manage virtual environments:

```mermaid
flowchart LR
    Start(["Start"]) --> CreateCmd["bash manage_venvs.sh py2.7 install"]
    CreateCmd --> Create["Create venv_python2.7"]
    Create --> Activate["Activate Virtual Environment"]
    Activate --> End(["Development Environment Ready"])
```

To create a virtual environment:

1. Navigate to the `venvs` directory
2. Run `bash manage_venvs.sh [python-version] install`
   - Supported versions: py2.7, py3.5, py3.6, pypy

Example:
```
cd venvs
bash manage_venvs.sh py3.6 install
```

This creates a virtual environment in the `venvs/venv_python3.6` directory.

Sources: [venvs/manage_venvs.sh:14-39]()

### Installing Dependencies

After creating a virtual environment, install the required dependencies:

```
bash manage_venvs.sh py3.6 deps
```

This will install:
- NumPy (required for numerical computations)
- lxml and BeautifulSoup4 (for XML/HTML processing)
- boto3 and requests (for cloud services)
- Pillow (for image processing)
- Other required dependencies

Sources: [venvs/manage_venvs.sh:41-82]()

### Building C Extensions

aeneas includes several C extensions for performance optimization:

| Extension | Purpose | Files |
|-----------|---------|-------|
| cdtw | Dynamic Time Warping algorithm | aeneas/cdtw/* |
| cmfcc | MFCC feature extraction | aeneas/cmfcc/* |
| cew | eSpeak wrapper | aeneas/cew/* |
| cfw | Festival wrapper | aeneas/cfw/* |

To build all extensions for development:

```
cd tests
python setup.py build_ext --inplace
```

On macOS, you may need to specify the rpath:

```
python setup.py build_ext --inplace --rpath=/usr/local/lib
```

Sources: [venvs/manage_venvs.sh:183-193](), [setup.py:207-256]()

## Build Process for Development

The diagram below shows the build process for development:

```mermaid
flowchart TD
    Setup["setup.py"] -->|"Detects OS"| OSDetection["OS Detection"]
    OSDetection -->|"Linux"| LinuxBuild["Linux Build Configuration"]
    OSDetection -->|"Mac OS X"| MacBuild["Mac OS X Build Configuration"]
    OSDetection -->|"Windows"| WinBuild["Windows Build Configuration"]
    
    NumPy["NumPy Headers"] --> ExtensionBuild["Extension Building"]
    
    LinuxBuild --> ExtOptions["Set Extension Options"]
    MacBuild --> ExtOptions
    WinBuild -->|"Prepare eSpeak libraries"| WinPrep["Windows Preparation"]
    WinPrep --> ExtOptions
    
    ExtOptions -->|"Add CDTW"| CDTWExt["cdtw Extension"]
    ExtOptions -->|"Add CMFCC"| CMFCCExt["cmfcc Extension"]
    ExtOptions -->|"Add CEW"| CEWExt["cew Extension"]
    ExtOptions -->|"Add CFW"| CFWExt["cfw Extension"]
    
    CDTWExt --> ExtensionBuild
    CMFCCExt --> ExtensionBuild
    CEWExt --> ExtensionBuild
    CFWExt --> ExtensionBuild
    
    ExtensionBuild -->|"Build Extensions"| BuildOutput["Compiled Extensions"]
```

Sources: [setup.py:154-158](), [setup.py:270-338]()

## Testing the Development Setup

aeneas includes a comprehensive test suite that can be run in the development environment.

### Types of Tests

| Test Type | Description | Command |
|-----------|-------------|---------|
| Fast | Quick unit tests | `run_tests.sh py3.6 fast` |
| Benchmark | Performance tests | `run_tests.sh py3.6 bench` |
| Tool | CLI tool tests | `run_tests.sh py3.6 tool` |
| Long | Extended tests | `run_tests.sh py3.6 long` |
| Net | Network-based tests | `run_tests.sh py3.6 net` |
| All | All test types | `run_tests.sh py3.6 all` |

Sources: [venvs/run_tests.sh:50-78]()

### Setting Up and Running Tests

To set up the test environment:

```
bash manage_venvs.sh py3.6 tests
```

This copies the current code to the tests directory in the virtual environment.

To run tests:

```
bash run_tests.sh py3.6 fast
```

Sources: [venvs/run_tests.sh:126-227](), [venvs/manage_venvs.sh:164-200]()

## OS-Specific Considerations

### Linux

On Linux, building C extensions generally works without special configuration. The eSpeak library should be installed system-wide:

```
# Debian/Ubuntu
sudo apt-get install espeak

# CentOS/RHEL
sudo yum install espeak
```

Sources: [setup.py:300-301]()

### macOS

On macOS, you need to install eSpeak with Homebrew to get the library version:

```
brew update && brew upgrade --cleanup espeak
```

When building the cew extension, you need to specify the rpath:

```
python setup.py build_ext --inplace --rpath=/usr/local/lib
```

Sources: [setup.py:302-315]()

### Windows

Windows setup requires additional preparation, especially for the cew extension:

1. The script attempts to find and copy `espeak_sapi.dll` to the appropriate location
2. The `espeak.lib` file is copied from the `thirdparty` directory

```mermaid
flowchart TD
    WinSetup["Windows Setup"] --> FindESpeak["Find eSpeak DLL"]
    FindESpeak -->|"Found"| CopyDLL["Copy espeak_sapi.dll"]
    FindESpeak -->|"Not Found"| ManualCopy["Manual Copy Required"]
    
    CopyDLL -->|"Success"| CopyLib["Copy espeak.lib"]
    CopyDLL -->|"Failure"| ManualCopy
    
    CopyLib -->|"Success"| SetupComplete["Setup Complete"]
    CopyLib -->|"Failure"| ManualCopy
    
    ManualCopy -->|"User Action"| SetupComplete
```

Sources: [setup.py:69-145](), [setup.py:316-328]()

## Full Development Setup Command

For a complete development environment setup, use:

```
bash manage_venvs.sh py3.6 full
```

This will:
1. Create a virtual environment
2. Install all dependencies
3. Copy and set up the test environment

Sources: [venvs/manage_venvs.sh:286-291]()

## Build Configuration Environment Variables

The build process can be customized using environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| AENEAS_WITH_CDTW | Build cdtw extension | True |
| AENEAS_WITH_CMFCC | Build cmfcc extension | True |
| AENEAS_WITH_CEW | Build cew extension | True |
| AENEAS_FORCE_CEW | Force build cew without checks | False |
| AENEAS_FORCE_CFW | Force build cfw without checks | False |

For example, to skip building the cew extension:

```
export AENEAS_WITH_CEW=False
python setup.py install
```

Sources: [setup.py:159-178](), [setup.py:270-337]()

## Development Workflow

```mermaid
flowchart TD
    Start(["Start Development"]) --> Clone["Clone Repository"]
    Clone --> SetupEnv["Set Up VirtualEnv\n(manage_venvs.sh)"]
    SetupEnv --> InstallDeps["Install Dependencies"]
    InstallDeps --> BuildExt["Build C Extensions"]
    BuildExt --> RunTests["Run Tests\n(run_tests.sh)"]
    RunTests -->|"Pass"| Develop["Develop Features/Fixes"]
    RunTests -->|"Fail"| FixIssues["Fix Environment Issues"]
    FixIssues --> RunTests
    Develop --> TestChanges["Test Changes"]
    TestChanges -->|"Pass"| Commit["Commit Changes"]
    TestChanges -->|"Fail"| Develop
    Commit --> End(["End"])
```

Sources: [venvs/manage_venvs.sh](), [venvs/run_tests.sh](), [setup.py]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [venvs/manage_venvs.sh](venvs/manage_venvs.sh)
- [venvs/run_tests.sh](venvs/run_tests.sh)

</details>



This document describes the testing infrastructure for the aeneas codebase, including how tests are organized, set up, and executed across different Python versions. The document focuses on how to use the testing tools rather than the specific test cases or implementation details.

For information about the development environment, see [Development Environment](#8.1).

Sources: [venvs/manage_venvs.sh](), [venvs/run_tests.sh]()

## 1. Testing Infrastructure Overview

The aeneas project uses a comprehensive testing framework that enables running different categories of tests across multiple Python versions (2.7, 3.5, 3.6, and PyPy). The testing infrastructure is primarily managed through shell scripts that create isolated virtual environments for testing.

### Testing Architecture Diagram

```mermaid
graph TD
    User["Developer"] --> RunTestsSh["run_tests.sh script"]
    RunTestsSh --> ManageVenvsSh["manage_venvs.sh script"]
    RunTestsSh --> RunPythonTests["run_all_unit_tests.py script"]
    
    ManageVenvsSh --> VenvPy27["venv_python2.7/ directory"]
    ManageVenvsSh --> VenvPy35["venv_python3.5/ directory"]
    ManageVenvsSh --> VenvPy36["venv_python3.6/ directory"]
    ManageVenvsSh --> VenvPyPy["venv_pypy/ directory"]
    
    VenvPy27 --> TestsDir["tests/ directory"]
    VenvPy35 --> TestsDir
    VenvPy36 --> TestsDir
    VenvPyPy --> TestsDir
    
    RunPythonTests --> FastTests["Fast Tests (-v flag)"]
    RunPythonTests --> BenchTests["Benchmark Tests (-b flag)"]
    RunPythonTests --> ToolTests["Tool Tests (-t flag)"]
    RunPythonTests --> LongTests["Long Tests (-l flag)"]
    RunPythonTests --> NetTests["Network Tests (-n flag)"]
    
    RunTestsSh --> LogFile["/tmp/log_aeneas_pythonX.Y"]
```

Sources: [venvs/manage_venvs.sh:1-292](), [venvs/run_tests.sh:1-228]()

## 2. Test Categories

Tests in aeneas are organized into several categories, allowing developers to run specific subsets of tests based on their needs:

| Category | Description | Command Flag | Use Case |
|----------|-------------|-------------|----------|
| Fast     | Basic unit tests that run quickly | (default) | Quick verification during development |
| Bench    | Benchmark tests to measure performance | `-b` | Performance testing and optimization |
| Tool     | Tests for command-line tools | `-t` | Verifying CLI functionality |
| Long     | Tests that take longer to complete | `-l` | Comprehensive testing (e.g., CI/CD) |
| Net      | Tests requiring network access | `-n` | Testing network-dependent features |

Additionally, several combined test configurations are available:

| Configuration | Description |
|---------------|-------------|
| `all`         | Runs all test categories (fast, tool, long, bench, net) |
| `nonet`       | Runs all tests except network tests |
| `noben`       | Runs all tests except benchmark tests |

### Test Categories Organization

```mermaid
graph TD
    runAlltests["run_all_unit_tests.py"] --> FastFlag["-v (Fast Tests)"]
    runAlltests --> BenchFlag["-b (Benchmark Tests)"]
    runAlltests --> ToolFlag["-t (Tool Tests)"]
    runAlltests --> LongFlag["-l (Long Tests)"]
    runAlltests --> NetFlag["-n (Network Tests)"]
    
    subgraph "Test Categories"
        FastFlag --> CoreModules["Core Module Tests"]
        FastFlag --> UtilityFunctions["Utility Function Tests"]
        
        ToolFlag --> ExecuteTaskCLI["execute_task CLI Tests"]
        ToolFlag --> ExecuteJobCLI["execute_job CLI Tests"]
        ToolFlag --> OtherTools["Other CLI Tool Tests"]
        
        LongFlag --> ExtensiveTests["Extensive Scenario Tests"]
        LongFlag --> EdgeCaseTests["Edge Case Tests"]
        
        BenchFlag --> MFCC["MFCC Performance Tests"]
        BenchFlag --> DTW["DTW Algorithm Performance"]
        BenchFlag --> TTS["TTS Performance Tests"]
        
        NetFlag --> CloudTTS["Cloud TTS API Tests"]
        NetFlag --> RemoteResources["Remote Resource Tests"]
    end
    
    AllOption["all option"] --> FastFlag
    AllOption --> ToolFlag
    AllOption --> LongFlag
    AllOption --> BenchFlag
    AllOption --> NetFlag
    
    NonetOption["nonet option"] --> FastFlag
    NonetOption --> ToolFlag
    NonetOption --> LongFlag
    NonetOption --> BenchFlag
    
    NobenOption["noben option"] --> FastFlag
    NobenOption --> ToolFlag
    NobenOption --> LongFlag
```

Sources: [venvs/run_tests.sh:52-78]()

## 3. Testing Environment Setup

Before running tests, you need to set up the testing environment. The `manage_venvs.sh` script handles creating and configuring virtual environments for testing.

### Environment Setup Flow

```mermaid
sequenceDiagram
    participant Developer
    participant ManageVenvsSh as manage_venvs.sh
    participant VirtualEnv as Virtual Environment
    participant PythonInstall as Python Installation
    
    Developer->>ManageVenvsSh: bash manage_venvs.sh py3.6 full
    ManageVenvsSh->>PythonInstall: Check python3.6 availability
    PythonInstall-->>ManageVenvsSh: Python 3.6 is available
    ManageVenvsSh->>VirtualEnv: Create venv with virtualenv -p python3.6
    ManageVenvsSh->>VirtualEnv: Install dependencies (pip, numpy, lxml)
    ManageVenvsSh->>VirtualEnv: Copy tests into venv/tests/
    ManageVenvsSh->>VirtualEnv: Build C extensions
    VirtualEnv-->>ManageVenvsSh: Environment setup complete
    ManageVenvsSh-->>Developer: Virtual environment ready
```

Sources: [venvs/manage_venvs.sh:20-39](), [venvs/manage_venvs.sh:41-82](), [venvs/manage_venvs.sh:164-200]()

### 3.1 Creating Virtual Environments

To create a virtual environment for a specific Python version:

```bash
bash manage_venvs.sh [python_version] full
```

Where `[python_version]` can be:
- `py2.7` (Python 2.7)
- `py3.5` (Python 3.5)
- `py3.6` (Python 3.6)
- `pypy` (PyPy)

This command will:
1. Create a new virtual environment
2. Install required dependencies (numpy, lxml, BeautifulSoup4, boto3, etc.)
3. Set up the testing infrastructure

Sources: [venvs/manage_venvs.sh:286-291]()

### 3.2 Managing Virtual Environments

The `manage_venvs.sh` script provides several operations for managing virtual environments:

| Operation | Description | Command |
|-----------|-------------|---------|
| `install` | Create a new virtual environment | `bash manage_venvs.sh [python_version] install` |
| `deps`    | Install or update dependencies | `bash manage_venvs.sh [python_version] deps` |
| `tests`   | Copy test files to the environment | `bash manage_venvs.sh [python_version] tests` |
| `uninstall` | Remove a virtual environment | `bash manage_venvs.sh [python_version] uninstall` |
| `sdist`   | Install aeneas from a source distribution | `bash manage_venvs.sh [python_version] sdist [path_to_tarball]` |
| `full`    | Perform install, deps, and tests operations | `bash manage_venvs.sh [python_version] full` |

Sources: [venvs/manage_venvs.sh:251-291]()

## 4. Running Tests

Once the testing environment is set up, the `run_tests.sh` script is used to execute tests.

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Developer
    participant RunTestsSh as run_tests.sh
    participant VirtualEnv as Virtual Environment
    participant RunAllTests as run_all_unit_tests.py
    participant LogFile as /tmp/log_aeneas_pythonX.Y
    
    Developer->>RunTestsSh: bash run_tests.sh py3.6 all
    RunTestsSh->>RunTestsSh: Check for venv_python3.6 directory
    RunTestsSh->>VirtualEnv: Copy tests with manage_venvs.sh
    RunTestsSh->>VirtualEnv: Activate venv with source bin/activate
    RunTestsSh->>RunAllTests: Run fast tests (-v flag)
    RunAllTests->>LogFile: Write results of fast tests
    RunTestsSh->>RunAllTests: Run tool tests (-t flag)
    RunAllTests->>LogFile: Write results of tool tests
    RunTestsSh->>RunAllTests: Run long tests (-l flag)
    RunAllTests->>LogFile: Write results of long tests
    RunTestsSh->>RunAllTests: Run benchmark tests (-b flag)
    RunAllTests->>LogFile: Write results of benchmark tests
    RunTestsSh->>RunAllTests: Run network tests (-n flag)
    RunAllTests->>LogFile: Write results of network tests
    RunTestsSh->>LogFile: Extract summary with grep INFO
    LogFile-->>Developer: Display test summary
```

Sources: [venvs/run_tests.sh:1-228]()

### 4.1 Running Tests for a Specific Python Version

To run tests for a specific Python version:

```bash
bash run_tests.sh [python_version] [test_category]
```

Where:
- `[python_version]` is the Python version (py2.7, py3.5, py3.6, pypy)
- `[test_category]` is the category of tests to run (all, nonet, noben, fast, bench, tool, long, net, clean)

Sources: [venvs/run_tests.sh:127-141]()

### 4.2 Test Category Examples

Some common test commands:

```bash
# Run all tests on Python 2.7
bash run_tests.sh py2.7 all

# Run fast tests on Python 3.5
bash run_tests.sh py3.5 fast

# Run all tests except network tests on PyPy
bash run_tests.sh pypy nonet

# Clean test environment for Python 3.6
bash run_tests.sh py3.6 clean
```

Sources: [venvs/run_tests.sh:148-227]()

## 5. Test Output and Logs

Test results are logged to a temporary file in `/tmp/log_aeneas_[python_version]`. The log contains detailed information about test execution, and a summary is displayed at the end of the test run using the `grep "INFO"` command to extract key information.

Key information in the logs includes:
- Test success/failure status
- Test execution time
- Error messages for failed tests

The logging mechanism captures output from all test categories and presents a consolidated view after test execution is complete.

Sources: [venvs/run_tests.sh:80-85](), [venvs/run_tests.sh:141-142]()

## 6. Adding New Tests

New tests should be added to the appropriate test category in the aeneas codebase. The testing framework automatically discovers and runs these tests based on their location and naming convention.

After adding new tests, run the tests to ensure they're working as expected:

```bash
bash run_tests.sh [python_version] fast  # For quick tests
bash run_tests.sh [python_version] all   # For comprehensive testing
```

When adding new tests, consider which test category is most appropriate based on:
- Test runtime (fast, long)
- Test dependencies (network access, benchmark requirements)
- Functionality being tested (core modules, CLI tools)

Sources: [venvs/run_tests.sh:184-191](), [venvs/run_tests.sh:148-159]()

---

# Page: Extending aeneas

# Extending aeneas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aeneas/diagnostics.py](aeneas/diagnostics.py)
- [aeneas/language.py](aeneas/language.py)
- [aeneas/ttswrappers/basettswrapper.py](aeneas/ttswrappers/basettswrapper.py)
- [aeneas/ttswrappers/espeakngttswrapper.py](aeneas/ttswrappers/espeakngttswrapper.py)
- [aeneas/ttswrappers/espeakttswrapper.py](aeneas/ttswrappers/espeakttswrapper.py)
- [aeneas/ttswrappers/festivalttswrapper.py](aeneas/ttswrappers/festivalttswrapper.py)
- [docs/source/libtutorial.rst](docs/source/libtutorial.rst)
- [setupmeta.py](setupmeta.py)

</details>



This page provides a comprehensive guide for developers who want to extend the aeneas system with new functionality. It covers the primary extension points available in the codebase, explains how to create custom components, and provides examples of implementing new features.

For information about setting up a development environment, see [Development Environment](#8.1); for testing your extensions, see [Testing](#8.2).

## 1. Extension Points Overview

The aeneas system is designed with modularity in mind, allowing developers to extend its functionality in several ways.

```mermaid
flowchart TD
    subgraph "Extension Points"
        TTS["TTS Wrappers"]
        CE["C/C++ Extensions"]
        LP["Language Support"]
        CF["Custom Functionality"]
    end

    TTS -->|"Extend"| BTTS["BaseTTSWrapper"]
    TTS -->|"Examples"| ETTS["ESpeakTTSWrapper\nFestivalTTSWrapper\nCustomTTSWrapper"]
    
    CE -->|"Performance Critical"| CDTW["CDTW Extension"]
    CE -->|"Performance Critical"| CMFCC["CMFCC Extension"]
    CE -->|"TTS Integration"| CEW["CEW Extension"] 
    CE -->|"TTS Integration"| CFW["CFW Extension"]
    
    LP -->|"Add Languages"| LANG["Language Class"]
    LP -->|"Map to Voice"| MAP["Language to Voice Mapping"]
    
    CF -->|"Create in"| EXTRA["aeneas.extra package"]
    CF -->|"Examples"| CTW["Custom TTS Wrappers"]
```

Sources: [aeneas/ttswrappers/basettswrapper.py:140-290](), [aeneas/language.py:31-408](), [docs/source/libtutorial.rst:405-413](), [setupmeta.py:92-103]()

## 2. Creating Custom TTS Wrappers

The Text-to-Speech (TTS) system in aeneas is designed to be extensible, allowing developers to add support for additional TTS engines.

### 2.1 TTS Wrapper Architecture

```mermaid
classDiagram
    class BaseTTSWrapper {
        +DEFAULT_LANGUAGE
        +LANGUAGE_TO_VOICE_CODE
        +HAS_SUBPROCESS_CALL
        +HAS_C_EXTENSION_CALL
        +HAS_PYTHON_CALL
        +synthesize_multiple()
        +clear_cache()
        #_language_to_voice_code()
        #_voice_code_to_subprocess()
    }
    
    class ESpeakTTSWrapper {
        +DEFAULT_TTS_PATH = "espeak"
        +LANGUAGE_TO_VOICE_CODE
        +HAS_SUBPROCESS_CALL = True
        +HAS_C_EXTENSION_CALL = True
        -_synthesize_multiple_c_extension()
    }
    
    class FestivalTTSWrapper {
        +DEFAULT_TTS_PATH = "text2wave"
        +LANGUAGE_TO_VOICE_CODE
        +HAS_SUBPROCESS_CALL = True
        +HAS_C_EXTENSION_CALL = True
        -_synthesize_multiple_c_extension()
    }
    
    class CustomTTSWrapper {
        +DEFAULT_TTS_PATH = "custom_tts"
        +LANGUAGE_TO_VOICE_CODE
        +Override required methods
    }
    
    BaseTTSWrapper <|-- ESpeakTTSWrapper
    BaseTTSWrapper <|-- FestivalTTSWrapper
    BaseTTSWrapper <|-- CustomTTSWrapper
```

Sources: [aeneas/ttswrappers/basettswrapper.py:140-290](), [aeneas/ttswrappers/espeakttswrapper.py:45-913](), [aeneas/ttswrappers/festivalttswrapper.py:45-271]()

### 2.2 Creating a New TTS Wrapper

To create a new TTS wrapper, follow these steps:

1. Create a new class that inherits from `BaseTTSWrapper`
2. Set the class constants for supported languages, voice codes, and TTS engine details
3. Implement the required methods, particularly for calling the TTS engine

The minimum requirements for a TTS wrapper are:

| Required Elements | Description |
|-----------------|-------------|
| `LANGUAGE_TO_VOICE_CODE` | Dictionary mapping language codes to voice codes |
| `DEFAULT_LANGUAGE` | The default language for this TTS engine |
| `DEFAULT_TTS_PATH` | Path to the TTS executable (if using subprocess) |
| Call method flags | At least one of `HAS_SUBPROCESS_CALL`, `HAS_C_EXTENSION_CALL`, or `HAS_PYTHON_CALL` must be `True` |
| Implementation | Corresponding call method implementation based on flags above |

Here's a simplified example structure for a custom TTS wrapper:

```python
# Simplified example structure
class CustomTTSWrapper(BaseTTSWrapper):
    """A wrapper for a custom TTS engine."""
    
    # Languages supported
    ENG = Language.ENG
    FRA = Language.FRA
    
    # Map language codes to voice codes
    LANGUAGE_TO_VOICE_CODE = {
        ENG: "en_voice",
        FRA: "fr_voice"
    }
    
    DEFAULT_LANGUAGE = ENG
    DEFAULT_TTS_PATH = "custom_tts_path"
    
    # Call method flags
    HAS_SUBPROCESS_CALL = True
    HAS_C_EXTENSION_CALL = False
    HAS_PYTHON_CALL = False
    
    def __init__(self, rconf=None, logger=None):
        super(CustomTTSWrapper, self).__init__(rconf=rconf, logger=logger)
        # Set up subprocess arguments
        self.set_subprocess_arguments([
            self.tts_path,
            "-v",
            self.CLI_PARAMETER_VOICE_CODE_STRING,
            "-o",
            self.CLI_PARAMETER_WAVE_PATH,
            self.CLI_PARAMETER_TEXT_STDIN
        ])
    
    def _voice_code_to_subprocess(self, voice_code):
        """Convert the voice_code to subprocess parameters."""
        return [voice_code]
```

The `aeneas.extra` package contains examples of custom TTS wrappers that you can use as a starting point.

Sources: [aeneas/ttswrappers/basettswrapper.py:140-272](), [aeneas/ttswrappers/espeakttswrapper.py:792-802](), [docs/source/libtutorial.rst:405-413]()

### 2.3 Wrapper Call Method Hierarchy

The `BaseTTSWrapper` class provides a hierarchy of call methods that are attempted in the following order:

```mermaid
flowchart TD
    A["synthesize_multiple()"] --> B{HAS_PYTHON_CALL?}
    B -->|"Yes"| C["_synthesize_multiple_python()"]
    C -->|"Success"| D["Return result"]
    C -->|"Failure"| E{HAS_C_EXTENSION_CALL?}
    B -->|"No"| E
    
    E -->|"Yes"| F["_synthesize_multiple_c_extension()"]
    E -->|"No"| G{HAS_SUBPROCESS_CALL?}
    
    F -->|"Success"| D
    F -->|"Failure"| G
    
    G -->|"Yes"| H["_synthesize_multiple_subprocess()"]
    G -->|"No"| I["Error: No call method available"]
    
    H -->|"Success"| D
    H -->|"Failure"| I
```

Sources: [aeneas/ttswrappers/basettswrapper.py:363-443]()

## 3. Adding New Language Support

Aeneas supports a wide range of languages via its TTS engines. To add support for a new language:

1. Add the language code to the `Language` class if it's not already present
2. Update the `LANGUAGE_TO_VOICE_CODE` dictionary in your TTS wrapper

### 3.1 Language Class

The `Language` class defines ISO 639-3 language codes as constants. Each TTS wrapper then maps these codes to the specific voice codes supported by its TTS engine.

```python
# Example: Adding a new language to the Language class
class Language(object):
    # Existing languages...
    
    # New language
    KLI = "kli"  # Klingon
    
    # Update the CODE_TO_HUMAN dictionary
    CODE_TO_HUMAN = {
        # Existing mappings...
        KLI: u"Klingon",
    }
    
    # The ALLOWED_VALUES and CODE_TO_HUMAN_LIST will be automatically updated
```

Then, in your TTS wrapper:

```python
# Example: Supporting the new language in your TTS wrapper
class CustomTTSWrapper(BaseTTSWrapper):
    # Existing code...
    
    # Add the new language
    KLI = Language.KLI
    
    # Update the LANGUAGE_TO_VOICE_CODE dictionary
    LANGUAGE_TO_VOICE_CODE = {
        # Existing mappings...
        KLI: "klingon_voice_code",
    }
```

Sources: [aeneas/language.py:31-408](), [aeneas/ttswrappers/espeakttswrapper.py:639-777]()

## 4. Creating C/C++ Extensions

For performance-critical operations, aeneas provides Python C/C++ extensions. These extensions provide significant performance improvements, especially for MFCC extraction and DTW alignment.

### 4.1 Available Extensions

```mermaid
graph TD
    subgraph "Python/C/C++ Extensions"
        CDTW["CDTW (Dynamic Time Warping)"]
        CMFCC["CMFCC (MFCC Extraction)"]
        CEW["CEW (eSpeak TTS)"]
        CFW["CFW (Festival TTS)"]
        CWAVE["CWAVE (Wave Reading)"]
    end
    
    CDTW --> DTW["aeneas.dtw module"]
    CMFCC --> MFCC["aeneas.mfcc module"]
    CEW --> ESPEAK["aeneas.ttswrappers.espeakttswrapper"]
    CFW --> FESTIVAL["aeneas.ttswrappers.festivalttswrapper"]
    CWAVE --> AUDIOFILE["aeneas.audiofile module"]
```

Sources: [docs/source/libtutorial.rst:185-228](), [aeneas/diagnostics.py:195-243]()

### 4.2 Creating a New C/C++ Extension

Creating a new C/C++ extension involves the following steps:

1. Develop the C/C++ code with Python bindings
2. Implement both the C/C++ extension and a Python fallback
3. Use the `run_c_extension_with_fallback` function for execution

The `run_c_extension_with_fallback` function in `aeneas.globalfunctions` provides a mechanism to attempt to run the C/C++ extension and fall back to pure Python if the extension is not available.

```python
# Example: Using run_c_extension_with_fallback in a TTS wrapper
def _synthesize_multiple(self, text_file, output_file_path, quit_after=None, backwards=False):
    c_extension_function = self._synthesize_multiple_c_extension if self.HAS_C_EXTENSION_CALL else None
    subprocess_function = self._synthesize_multiple_subprocess if self.HAS_SUBPROCESS_CALL else None
    
    return gf.run_c_extension_with_fallback(
        self.log,
        self.C_EXTENSION_NAME,
        c_extension_function,
        subprocess_function,
        (text_file, output_file_path, quit_after, backwards),
        rconf=self.rconf
    )
```

When creating a new C extension:

1. Place your C/C++ code in a new directory like `aeneas/myextension/`
2. Update `setupmeta.py` to include your extension in the setup
3. Implement the Python fallback in a corresponding Python module
4. Use `run_c_extension_with_fallback` to handle execution

Sources: [aeneas/ttswrappers/basettswrapper.py:432-443](), [docs/source/libtutorial.rst:151-200](), [setupmeta.py:92-151]()

## 5. Using the Extra Package

The `aeneas.extra` package provides a space for experimental and non-official extensions. It's a good place to add custom functionality without modifying the core code.

### 5.1 Structure of Extra Package

```mermaid
graph TD
    EXTRA["aeneas.extra"] --> CTW["Custom TTS Wrappers"]
    EXTRA --> TOOLS["Extra Tools"]
    EXTRA --> MISC["Miscellaneous Extensions"]
    
    CTW --> EXAMPLE["ctw_espeak.py (Example)"]
    CTW --> CUSTOM["Your Custom Wrapper"]
```

Sources: [docs/source/libtutorial.rst:405-413]()

### 5.2 Creating Extensions in Extra

For example, to create a custom TTS wrapper in the `extra` package:

1. Create a new Python file in the `aeneas/extra/` directory
2. Implement your custom wrapper, inheriting from `BaseTTSWrapper`
3. Use the existing examples as a template

```python
# Example: Creating a custom TTS wrapper in aeneas.extra
from aeneas.ttswrappers.basettswrapper import BaseTTSWrapper
from aeneas.language import Language

class MyCustomTTSWrapper(BaseTTSWrapper):
    """Custom TTS wrapper implementation."""
    # Implementation following the BaseTTSWrapper interface
```

The existing `ctw_espeak.py` file in the `extra` package is heavily commented and designed to be used as a template for custom TTS wrappers.

Sources: [docs/source/libtutorial.rst:405-413]()

## 6. Best Practices for Extensions

When extending aeneas, follow these best practices:

1. **Maintain compatibility**: Ensure your extensions conform to the interfaces defined in the base classes
2. **Provide Python fallbacks**: Always implement pure Python fallbacks for C/C++ extensions
3. **Comprehensive language support**: Document the languages supported by your TTS wrapper
4. **Error handling**: Use the logging system to report issues and gracefully handle errors
5. **Testing**: Create unit tests for your extensions (see [Testing](#8.2))

### 6.1 Error Handling and Logging

Aeneas provides a `Loggable` base class that includes logging functionality. Make use of this for error reporting:

```python
# Example: Proper logging in a custom extension
self.log(u"Starting custom processing...")
try:
    # Your code here
    result = self._process_data()
    self.log(u"Processing completed successfully")
    return result
except Exception as exc:
    self.log_exc(u"An error occurred during processing", exc, False, None)
    return None
```

Sources: [aeneas/ttswrappers/basettswrapper.py:619-621](), [docs/source/libtutorial.rst:235-250]()

### 6.2 Checking Extension Availability

You can use the `diagnostics` module to check if your extensions are properly installed:

```python
from aeneas.diagnostics import Diagnostics

# Check for a specific extension
if Diagnostics.check_cdtw():
    print("CDTW extension not available")
else:
    print("CDTW extension is available")
```

Sources: [aeneas/diagnostics.py:195-243]()

## 7. Integration with Aeneas

Once you've created your extension, you need to integrate it with the rest of the aeneas system.

### 7.1 Registering TTS Wrappers

To make your custom TTS wrapper available in the aeneas system:

1. Place your TTS wrapper class in a module (either in the `aeneas.ttswrappers` package or in `aeneas.extra`)
2. Update the runtime configuration to use your TTS wrapper:

```python
from aeneas.runtimeconfiguration import RuntimeConfiguration

# Using your TTS wrapper
rconf = RuntimeConfiguration()
rconf[RuntimeConfiguration.TTS] = "custom"  # Your custom TTS key
rconf[RuntimeConfiguration.TTS_PATH] = "/path/to/custom_tts"
```

Sources: [aeneas/ttswrappers/basettswrapper.py:290-293](), [docs/source/libtutorial.rst:257-270]()

### 7.2 Using Custom Extensions

To use a custom C/C++ extension:

```python
# Example: Using a custom C extension
import aeneas.globalfunctions as gf

def process_data(self, input_data):
    c_extension_function = self._process_data_c_extension if hasattr(self, "_process_data_c_extension") else None
    python_function = self._process_data_python
    
    return gf.run_c_extension_with_fallback(
        self.log,
        "my_c_extension",
        c_extension_function,
        python_function,
        (input_data,),
        rconf=self.rconf
    )
```

Sources: [aeneas/ttswrappers/basettswrapper.py:432-443]()

## 8. Conclusion

Extending aeneas provides numerous opportunities to enhance its functionality with new TTS engines, language support, and performance improvements. By following the patterns established in the existing code, you can create robust extensions that integrate seamlessly with the core system.

For further assistance with development, refer to the following resources:

- [Development Environment](#8.1) for setting up your development environment
- [Testing](#8.2) for information on testing your extensions
- The [aeneas Library Tutorial](#libtutorial) for more detailed examples and documentation