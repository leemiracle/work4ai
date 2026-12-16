<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/pyvideotrans · page 5 Speech Recognition System · fetched 2026-11-17 -->

# Speech Recognition System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [videotrans/language/en.json](videotrans/language/en.json)
- [videotrans/language/zh.json](videotrans/language/zh.json)
- [videotrans/recognition/__init__.py](videotrans/recognition/__init__.py)
- [videotrans/recognition/_funasr.py](videotrans/recognition/_funasr.py)
- [videotrans/translator/__init__.py](videotrans/translator/__init__.py)
- [videotrans/tts/__init__.py](videotrans/tts/__init__.py)

</details>



The Speech Recognition System is a multi-engine ASR (Automatic Speech Recognition) framework that converts audio tracks from video files into timestamped subtitle text. It supports over 20 different recognition providers, ranging from local high-performance models like `faster-whisper` to cloud-based APIs like OpenAI and Gemini.

For details on specific engines and model selection, see [Recognition Models and Engines](#5.1).
For details on VAD splitting, CJK handling, and subtitle post-processing, see [Recognition Configuration and Processing](#5.2).

## System Architecture

The system utilizes a factory-inspired pattern where the `run()` function in `videotrans/recognition/__init__.py` acts as the central dispatcher. Recognition engines inherit from `BaseRecogn` and are often executed in isolated subprocesses to prevent CUDA memory fragmentation or application crashes during heavy inference.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User selects 'Faster-whisper' in UI"]
        AudioInput["Input Audio File"]
        TaskRequest["Start Recognition Task"]
    end

    subgraph "Code Entity Space"
        Dispatcher["videotrans.recognition.run()"]
        Registry["_ID_NAME_DICT"]
        BaseClass["videotrans.recognition._base.BaseRecogn"]
        
        subgraph "Engine Implementations"
            FW["videotrans.recognition._whisper.FasterAll"]
            FX["videotrans.recognition._xxl.FasterWhisperXXL"]
            FA["videotrans.recognition._funasr.FunasrRecogn"]
            DG["videotrans.recognition._deepgram.DeepgramRecogn"]
        end

        SubProc["videotrans.process.GlobalProcessManager"]
    end

    UserChoice --> Dispatcher
    TaskRequest --> Dispatcher
    Dispatcher --> Registry
    Registry --> FW
    Registry --> FX
    Registry --> FA
    FW -- "Isolated Execution" --> SubProc
    FA -- "Isolated Execution" --> SubProc
    FW -- "Inherits" --> BaseClass
```

Sources: [videotrans/recognition/__init__.py:157-171](), [videotrans/recognition/__init__.py:47-78](), [videotrans/recognition/_funasr.py:14-16]()

## Core Components

### 1. The Dispatcher and Registry
The system maintains a mapping of engine IDs to `ChannelProvider` objects, which define the display name, implementation module, and associated configuration window.

| Engine ID | Constant | Provider Name | Implementation |
|:---|:---|:---|:---|
| 0 | `FASTER_WHISPER` | Faster-whisper | `videotrans.recognition._whisper` |
| 3 | `FUNASR_CN` | FunASR-Chinese | `videotrans.recognition._funasr` |
| 10 | `Deepgram` | Deepgram.com | `videotrans.recognition._deepgram` |
| 13 | `Faster_Whisper_XXL`| Faster-Whisper-XXL | `videotrans.recognition._xxl` |

Sources: [videotrans/recognition/__init__.py:10-38](), [videotrans/recognition/__init__.py:47-78]()

### 2. Execution Flow
When a task is initiated, the `run()` function instantiates the appropriate class and calls its internal logic. Most high-performance local engines utilize a "New Process" pattern to isolate the heavy `torch` or `ctranslate2` environments.

```mermaid
sequenceDiagram
    participant W as Worker Thread
    participant D as recognition.run()
    participant E as Engine Class (e.g. FunasrRecogn)
    participant P as Subprocess (paraformer/funasr_mlt)

    W->>D: run(audio_file, recogn_type, ...)
    D->>E: Instantiate & _exec()
    E->>E: cut_audio() [Optional VAD]
    E->>P: _new_process(callback, kwargs)
    Note over P: Heavy Inference (CUDA/CPU)
    P-->>E: Return Raw Transcription
    E-->>D: Return List[SrtItem]
    D-->>W: Return Subtitles
```

Sources: [videotrans/recognition/__init__.py:157-185](), [videotrans/recognition/_funasr.py:16-60]()

## Key Engine Categories

### Local High-Performance
- **Faster-Whisper**: The default engine, optimized for speed using CTranslate2.
- **FunASR**: Specialized for Chinese speech with `paraformer-zh` and `SenseVoiceSmall` models [videotrans/recognition/_funasr.py:21-40]().
- **Whisper.cpp / Whisper.NET**: High-efficiency C++ implementations for resource-constrained environments.

### Cloud and API-Based
- **OpenAI/Gemini/Zhipu**: Utilizes LLM-based speech-to-text APIs.
- **Deepgram**: Low-latency professional ASR API.
- **302.AI / ElevenLabs**: Third-party API aggregators.

### Specialized Models
- **HuggingFace ASR**: Allows users to specify arbitrary models from the Hugging Face Hub, such as `nvidia/parakeet-ctc-1.1b` or `kotoba-tech/kotoba-whisper` [videotrans/recognition/__init__.py:83-96]().

## Subprocess Isolation
To prevent the main GUI from freezing and to handle potential segmentation faults in deep learning libraries, the system uses a `_new_process` wrapper. This ensures that if a model crash occurs (e.g., Out of Memory on GPU), only the worker process dies while the main application remains stable.

Sources: [videotrans/recognition/_funasr.py:59](), [videotrans/recognition/__init__.py:172-175]()

---

