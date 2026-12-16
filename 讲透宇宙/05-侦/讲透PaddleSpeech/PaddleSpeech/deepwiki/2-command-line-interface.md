<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleSpeech · page 2 Command Line Interface · fetched 2026-11-25 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/audio_tagging/README.md](demos/audio_tagging/README.md)
- [demos/audio_tagging/README_cn.md](demos/audio_tagging/README_cn.md)
- [demos/automatic_video_subtitiles/README.md](demos/automatic_video_subtitiles/README.md)
- [demos/automatic_video_subtitiles/README_cn.md](demos/automatic_video_subtitiles/README_cn.md)
- [demos/punctuation_restoration/README.md](demos/punctuation_restoration/README.md)
- [demos/punctuation_restoration/README_cn.md](demos/punctuation_restoration/README_cn.md)
- [demos/speech_recognition/README.md](demos/speech_recognition/README.md)
- [demos/speech_recognition/README_cn.md](demos/speech_recognition/README_cn.md)
- [demos/speech_translation/README.md](demos/speech_translation/README.md)
- [demos/speech_translation/README_cn.md](demos/speech_translation/README_cn.md)
- [demos/text_to_speech/README.md](demos/text_to_speech/README.md)
- [demos/text_to_speech/README_cn.md](demos/text_to_speech/README_cn.md)
- [docs/source/released_model.md](docs/source/released_model.md)
- [paddlespeech/cli/__init__.py](paddlespeech/cli/__init__.py)
- [paddlespeech/cli/asr/infer.py](paddlespeech/cli/asr/infer.py)
- [paddlespeech/cli/base_commands.py](paddlespeech/cli/base_commands.py)
- [paddlespeech/cli/cls/infer.py](paddlespeech/cli/cls/infer.py)
- [paddlespeech/cli/entry.py](paddlespeech/cli/entry.py)
- [paddlespeech/cli/executor.py](paddlespeech/cli/executor.py)
- [paddlespeech/cli/kws/infer.py](paddlespeech/cli/kws/infer.py)
- [paddlespeech/cli/st/infer.py](paddlespeech/cli/st/infer.py)
- [paddlespeech/cli/text/infer.py](paddlespeech/cli/text/infer.py)
- [paddlespeech/cli/tts/infer.py](paddlespeech/cli/tts/infer.py)
- [paddlespeech/cli/utils.py](paddlespeech/cli/utils.py)
- [paddlespeech/resource/pretrained_models.py](paddlespeech/resource/pretrained_models.py)
- [tests/unit/cli/test_cli.sh](tests/unit/cli/test_cli.sh)
- [tests/unit/doc/test_cli.md](tests/unit/doc/test_cli.md)

</details>



This document describes the Command Line Interface (CLI) of PaddleSpeech, which provides access to various speech processing tasks through a unified command-line tool. The CLI allows users to perform tasks such as speech recognition, text-to-speech synthesis, audio classification, speaker verification, and more using simple commands without writing code.

For information about server deployment, see [Server & Client](#7).

## Overview

PaddleSpeech CLI follows a consistent command structure:

```bash
paddlespeech <task> [options]
```

Where `<task>` is one of the available speech processing tasks (asr, tts, cls, vector, text, st, whisper, ssl), and `[options]` are specific arguments for that task.

## CLI Architecture

The CLI is designed with a modular architecture where each speech processing task has a dedicated executor class that implements the specific functionality.

### CLI Task Mapping
The following diagram shows how CLI commands map to their respective implementation classes in the codebase.

```mermaid
graph TD
    subgraph "CLI Entry Point"
        CLI["paddlespeech command"]
    end
    
    subgraph "Task Commands"
        ASR["asr (Speech Recognition)"]
        TTS["tts (Text-to-Speech)"]
        CLS["cls (Audio Classification)"]
        VECTOR["vector (Speaker Verification)"]
        TEXT["text (Punctuation)"]
        ST["st (Speech Translation)"]
        SSL["ssl (Self-Supervised Learning)"]
        WHISPER["whisper (OpenAI Whisper)"]
    end
    
    CLI --> ASR
    CLI --> TTS
    CLI --> CLS
    CLI --> VECTOR
    CLI --> TEXT
    CLI --> ST
    CLI --> SSL
    CLI --> WHISPER
    
    ASR --> ASRExecutor["ASRExecutor [paddlespeech/cli/asr/infer.py]"]
    TTS --> TTSExecutor["TTSExecutor [paddlespeech/cli/tts/infer.py]"]
    CLS --> CLSExecutor["CLSExecutor [paddlespeech/cli/cls/infer.py]"]
    VECTOR --> VectorExecutor["VectorExecutor [paddlespeech/cli/vector/infer.py]"]
    TEXT --> TextExecutor["TextExecutor [paddlespeech/cli/text/infer.py]"]
    ST --> STExecutor["STExecutor [paddlespeech/cli/st/infer.py]"]
    SSL --> SSLExecutor["SSLExecutor [paddlespeech/cli/ssl/infer.py]"]
    WHISPER --> WhisperExecutor["WhisperExecutor [paddlespeech/cli/whisper/infer.py]"]
    
    subgraph "Base Class"
        BaseExecutor["BaseExecutor (Abstract)"]
    end
    
    ASRExecutor -.->|inherits| BaseExecutor
    TTSExecutor -.->|inherits| BaseExecutor
    CLSExecutor -.->|inherits| BaseExecutor
    TextExecutor -.->|inherits| BaseExecutor
    STExecutor -.->|inherits| BaseExecutor
```

Sources: [paddlespeech/cli/executor.py:31-97](), [paddlespeech/cli/asr/infer.py:45-47](), [paddlespeech/cli/tts/infer.py:64-66](), [paddlespeech/cli/cls/infer.py:34-36](), [paddlespeech/cli/text/infer.py:34-36](), [paddlespeech/cli/st/infer.py:47-49]()

## Command Execution Flow

Each CLI command follows the same execution pattern managed by the `BaseExecutor` class.

### Executor Pipeline
The diagram below illustrates the internal logic flow from Natural Language Space (User Command) to Code Entity Space (Executor Methods).

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Entry Point (entry.py)"
    participant Executor as "Task Executor (BaseExecutor)"
    participant Resource as "CommonTaskResource"
    
    User->>CLI: paddlespeech <task> --input <file>
    CLI->>Executor: execute(argv)
    activate Executor
    
    Executor->>Resource: set_task_model(tag)
    Resource-->>Executor: model_path, cfg_path
    
    Executor->>Executor: _init_from_path()
    Note over Executor: Loads self.model using paddle.load()
    
    Executor->>Executor: preprocess(input)
    Note over Executor: Converts input to paddle.Tensor
    
    Executor->>Executor: infer()
    Note over Executor: Executes self.model(self._inputs)
    
    Executor->>Executor: postprocess()
    Note over Executor: Converts self._outputs to text/audio
    
    Executor-->>CLI: return result
    deactivate Executor
    CLI-->>User: Display result (stdout)
```

Sources: [paddlespeech/cli/executor.py:31-97](), [paddlespeech/cli/asr/infer.py:132-176](), [paddlespeech/cli/tts/infer.py:200-240]()

## Available Commands

### Speech Recognition (ASR)
The `asr` command converts audio to text. It supports multiple architectures including Conformer and DeepSpeech2. For details, see [ASR Commands](#2.1).

```bash
# Basic usage
paddlespeech asr --input ./zh.wav
```
Sources: [paddlespeech/cli/asr/infer.py:48-130](), [demos/speech_recognition/README.md:24-52]()

### Text-to-Speech (TTS)
The `tts` command synthesizes speech. It allows selecting acoustic models (e.g., FastSpeech2) and vocoders (e.g., HiFiGAN). For details, see [TTS Commands](#2.2).

```bash
# Basic usage
paddlespeech tts --input "你好，欢迎使用百度飞桨深度学习框架！"
```
Sources: [paddlespeech/cli/tts/infer.py:67-199](), [demos/text_to_speech/README.md:18-92]()

### Other Speech Commands
PaddleSpeech provides specialized commands for various audio and text tasks. For details, see [Other Speech Commands](#2.3).

*   **CLS**: Audio classification using PANNs models [paddlespeech/cli/cls/infer.py:37-84]().
*   **Vector**: Speaker verification and embedding extraction [paddlespeech/cli/vector/infer.py:33-80]().
*   **Text**: Punctuation restoration for ASR results [paddlespeech/cli/text/infer.py:37-91]().
*   **ST**: End-to-end speech translation [paddlespeech/cli/st/infer.py:52-105]().
*   **Whisper**: Integration with OpenAI Whisper models for multilingual transcription [paddlespeech/cli/whisper/infer.py:40-100]().
*   **SSL**: Self-supervised learning feature extraction (Wav2Vec2, HuBERT) [paddlespeech/cli/ssl/infer.py:34-85]().

Sources: [tests/unit/cli/test_cli.sh:5-117]()

## Pretrained Models

The CLI automatically manages model downloads through the `CommonTaskResource` class [paddlespeech/cli/executor.py:39](). Available models are defined in a central registry.

| Task | Example Model Tags | Languages |
| :--- | :--- | :--- |
| **ASR** | `conformer_wenetspeech-zh-16k`, `transformer_librispeech-en-16k` | zh, en, zh_en |
| **TTS** | `fastspeech2_csmsc-zh`, `fastspeech2_ljspeech-en` | zh, en, mix, canton |
| **CLS** | `panns_cnn14-32k`, `panns_cnn10-32k` | N/A |
| **Text** | `ernie_linear_p7_wudao-punc-zh` | zh, en |

Sources: [paddlespeech/resource/pretrained_models.py:41-198](), [docs/source/released_model.md:1-37]()

## Common CLI Patterns

### Batch Processing
The CLI supports batch processing via job files (`.job`, `.scp`, `.txt`) or standard input.
```bash
# Using a job file
paddlespeech asr --input vec.job

# Using stdin pipe
echo -e "1 欢迎光临。\n2 谢谢惠顾。" | paddlespeech tts
```
Sources: [paddlespeech/cli/executor.py:163-176](), [tests/unit/cli/test_cli.sh:87-95]()

### Pipeline Processing
Commands can be chained to form a full speech processing pipeline.
```bash
# ASR followed by Punctuation Restoration
paddlespeech asr --input ./zh.wav | paddlespeech text --task punc
```
Sources: [tests/unit/cli/test_cli.sh:98](), [demos/speech_recognition/README.md:32-34]()

### Performance Stats
Users can inspect performance metrics (RTF, latency) using the `stats` command.
```bash
paddlespeech stats --task asr
```
Sources: [tests/unit/cli/test_cli.sh:101-106](), [paddlespeech/cli/utils.py:215-240]()

---

