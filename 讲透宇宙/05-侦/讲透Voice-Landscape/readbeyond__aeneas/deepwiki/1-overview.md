<!-- source: DeepWiki mcp.deepwiki.com · repo readbeyond/aeneas · page 1 Overview · fetched 2026-12-09 -->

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

