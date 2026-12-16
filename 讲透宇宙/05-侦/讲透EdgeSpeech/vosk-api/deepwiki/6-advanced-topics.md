<!-- source: DeepWiki mcp.deepwiki.com · repo alphacep/vosk-api · page 6 Advanced Topics · fetched 2026-11-25 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_alternatives.py](python/example/test_alternatives.py)
- [python/example/test_gpu_batch.py](python/example/test_gpu_batch.py)
- [python/example/test_nlsml.py](python/example/test_nlsml.py)
- [python/example/test_reset.py](python/example/test_reset.py)
- [python/example/test_webvtt.py](python/example/test_webvtt.py)
- [python/test/transcribe_scp.py](python/test/transcribe_scp.py)
- [python/vosk/transcriber/cli.py](python/vosk/transcriber/cli.py)
- [python/vosk/transcriber/transcriber.py](python/vosk/transcriber/transcriber.py)
- [training/README.md](training/README.md)
- [training/RESULTS](training/RESULTS)
- [training/RESULTS.txt](training/RESULTS.txt)
- [training/cmd.sh](training/cmd.sh)

</details>



This page covers advanced functionality and specialized features of the Vosk API beyond basic speech recognition. Here we explore tools for production use cases including the built-in transcription system, performance optimization with GPU acceleration, and methods to customize Vosk's behavior for specific applications.

For basic usage and core components, see [Core Components](#2). For language-specific implementation details, see [Language Bindings](#3).

## Transcriber Tool

The Vosk Transcriber tool is a complete audio transcription system built on top of the core Vosk functionality. It provides an easy-to-use command-line interface for batch processing audio files and producing formatted output.

### Overview and Architecture

The Transcriber uses FFmpeg for audio preprocessing, enabling it to handle virtually any audio format. It supports multiple output formats and can process files in parallel for efficiency.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["CLI Arguments Parser"]
        TaskGenerator["Task Generator"]
    end
    
    subgraph "Transcription Engine"
        Transcriber["Transcriber Class"]
        FFmpeg["FFmpeg Processor"]
        VoskEngine["Vosk Recognition Engine"]
        OutputFormatter["Output Formatter"]
    end
    
    subgraph "Output Formats"
        TXT["Plain Text"]
        SRT["SRT Subtitles"]
        JSON["JSON Format"]
    end
    
    CLI --> TaskGenerator
    TaskGenerator --> Transcriber
    Transcriber --> FFmpeg
    FFmpeg --> VoskEngine
    VoskEngine --> OutputFormatter
    OutputFormatter --> TXT
    OutputFormatter --> SRT
    OutputFormatter --> JSON

    classDef nocolor stroke:#333,stroke-width:1px;
    class CLI,TaskGenerator,Transcriber,FFmpeg,VoskEngine,OutputFormatter,TXT,SRT,JSON nocolor;
```
Sources: [python/vosk/transcriber/cli.py:11-46](), [python/vosk/transcriber/transcriber.py:18-23]()

### Command-Line Usage

The Transcriber tool has a comprehensive command-line interface for specifying input/output files, model selection, and processing parameters.

```bash
# Basic usage with model and input file
python -m vosk.transcriber --model /path/to/model --input audio.mp3

# Specify output file and format
python -m vosk.transcriber --model /path/to/model --input audio.mp3 --output transcript.srt --output-type srt

# Process a directory of files with 4 parallel tasks
python -m vosk.transcriber --model /path/to/model --input audio_dir/ --output output_dir/ --tasks 4
```

Key command-line options:

| Option | Description |
|--------|-------------|
| `--model`, `-m` | Path to the Vosk model directory |
| `--model-name`, `-n` | Select model by name (alternative to path) |
| `--lang`, `-l` | Select model by language code (default: en-us) |
| `--input`, `-i` | Audio file or directory to process |
| `--output`, `-o` | Output file or directory |
| `--output-type`, `-t` | Output format: txt, srt, or json |
| `--tasks`, `-ts` | Number of parallel recognition tasks |
| `--server`, `-s` | Use remote server for recognition (e.g., ws://localhost:2700) |

For details, see [Transcriber Tool](#6.1).

Sources: [python/vosk/transcriber/cli.py:12-46]()

### Processing Pipeline

The Transcriber uses a multi-step pipeline to convert audio to formatted text, utilizing either a local `Pool` for parallel processing or `asyncio` for WebSocket server modes.

```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant Transcriber as "Transcriber"
    participant FFmpeg as "FFmpeg"
    participant VoskRecognizer as "KaldiRecognizer"
    participant Formatter as "Result Formatter"
    
    CLI->>Transcriber: Create task list
    loop For each file in task list
        Transcriber->>FFmpeg: Resample audio (16kHz, mono)
        FFmpeg->>Transcriber: Stream PCM audio
        loop For each audio chunk
            Transcriber->>VoskRecognizer: AcceptWaveform(chunk)
            VoskRecognizer->>Transcriber: Return recognition results
        end
        Transcriber->>Formatter: Format results
        Formatter->>Transcriber: Return formatted output
        Transcriber->>CLI: Write output file
    end
```
Sources: [python/vosk/transcriber/transcriber.py:25-49](), [python/vosk/transcriber/transcriber.py:74-112](), [python/vosk/transcriber/transcriber.py:187-198]()

## GPU Acceleration

For high-throughput applications, Vosk provides GPU acceleration capabilities through CUDA integration. This significantly improves processing speed, especially for batch processing of multiple audio files.

### BatchModel and BatchRecognizer

The primary components for GPU-accelerated speech recognition are `BatchModel` and `BatchRecognizer`. These interface with the `kaldi-cudadecoder` to offload acoustic processing to the GPU.

```mermaid
classDiagram
    class BatchModel {
        +Wait()
        -LoadModel()
    }
    
    class BatchRecognizer {
        +AcceptWaveform(data)
        +FinishStream()
        +Result()
        -ProcessBatch()
    }
    
    class GpuInit {
        +Initialize CUDA
    }
    
    GpuInit <-- BatchModel
    BatchModel <-- BatchRecognizer
```
Sources: [python/example/test_gpu_batch.py:6-19]()

### GPU Processing Flow

GPU-accelerated batch processing differs from standard processing by requiring an explicit synchronization call to the GPU device via `model.Wait()`.

```mermaid
flowchart TD
    subgraph "Initialization"
        GpuInit["GpuInit()"] --> ModelLoad["BatchModel creation"]
        ModelLoad --> RecognizerInit["BatchRecognizer creation for each stream"]
    end
    
    subgraph "Processing Loop"
        InputData["Read audio data"] --> FeedData["Feed data to recognizers"]
        FeedData --> WaitForGPU["model.Wait() - Wait for CUDA processing"]
        WaitForGPU --> RetrieveResults["Retrieve results from recognizers"]
        RetrieveResults --> CheckComplete["Check if all streams complete"]
        CheckComplete -->|"No"| InputData
        CheckComplete -->|"Yes"| Finish["Processing complete"]
    end

    classDef nocolor stroke:#333,stroke-width:1px;
    class GpuInit,ModelLoad,RecognizerInit,InputData,FeedData,WaitForGPU,RetrieveResults,CheckComplete,Finish nocolor;
```
For details, see [GPU Acceleration](#6.2).

Sources: [python/example/test_gpu_batch.py:11-52]()

## Customization and Advanced Features

Vosk provides several features to customize recognition behavior, including grammar restrictions and alternative hypothesis generation.

### Multiple Recognition Alternatives

For applications requiring different interpretation options, Vosk can provide multiple alternative transcriptions with confidence scores using `SetMaxAlternatives`.

```python
rec = KaldiRecognizer(model, sample_rate)
rec.SetMaxAlternatives(10)  # Get up to 10 alternative transcriptions
rec.SetWords(True)
```
Sources: [python/example/test_alternatives.py:17-19]()

### NLSML Output Format

Natural Language Semantics Markup Language (NLSML) is an XML-based format often used in voice applications to provide semantic context.

Sources: [python/example/test_nlsml.py:17-18]()

### Recognition State Management

For streaming applications, it's sometimes necessary to reset the recognizer state using `Reset()` when a specific keyword or pattern is detected in `PartialResult()`.

Sources: [python/example/test_reset.py:31-33]()

For details on grammar-restricted recognition and dynamic updates, see [Customization](#6.3).

## Model Training

Vosk models are based on the Kaldi toolkit. The `training/` directory provides a structured environment for building custom models, from data preparation to TDNN chain model training.

### Training Pipeline Stages

The training process is orchestrated by `run.sh` and consists of several discrete stages:

1.  **Data Preparation**: Formatting datasets for Kaldi consumption.
2.  **MFCC Extraction**: Extracting Mel-frequency cepstral coefficients.
3.  **Acoustic Model Training**: Training GMM-based models (monophone, triphone).
4.  **TDNN Chain Training**: Training modern Time-Delay Neural Networks using i-vectors.
5.  **Decoding and Evaluation**: Calculating Word Error Rate (WER).

```mermaid
flowchart LR
    Data["Data Prep"] --> MFCC["MFCC Extraction"]
    MFCC --> GMM["GMM Training"]
    GMM --> TDNN["TDNN Chain Training"]
    TDNN --> Decode["Decoding & WER"]

    classDef nocolor stroke:#333,stroke-width:1px;
    class Data,MFCC,GMM,TDNN,Decode nocolor;
```
For details, see [Model Training](#6.4).

Sources: [training/README.md:10-17](), [training/README.md:68-108]()

---

