<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 5 Audio Transcription · fetched 2026-11-19 -->

# Audio Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aisuite/framework/parameter_mapper.py](aisuite/framework/parameter_mapper.py)
- [aisuite/providers/deepgram_provider.py](aisuite/providers/deepgram_provider.py)
- [aisuite/providers/google_provider.py](aisuite/providers/google_provider.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [tests/client/test_client.py](tests/client/test_client.py)
- [tests/providers/test_deepgram_provider.py](tests/providers/test_deepgram_provider.py)
- [tests/providers/test_google_provider.py](tests/providers/test_google_provider.py)
- [tests/providers/test_openai_provider.py](tests/providers/test_openai_provider.py)

</details>



Audio transcription in aisuite provides Automatic Speech Recognition (ASR) capabilities through a unified interface that abstracts multiple provider implementations. This system allows applications to transcribe audio files to text using OpenAI Whisper, Deepgram, Google Speech, or Hugging Face models without changing code when switching providers.

This document covers the overall audio transcription architecture and capabilities. For detailed information on specific aspects:
- **Transcription Overview**: Introduce audio transcription capabilities, supported providers, and API surface. See [Transcription Overview](#5.1)
- **Batch Transcription**: Explain synchronous audio transcription with file uploads and parameter options. See [Batch Transcription](#5.2)
- **Streaming Transcription**: Document real-time streaming transcription with audio chunking and interim results. See [Streaming Transcription](#5.3)
- **Provider-Specific Features**: Detail ASR parameter mapping, provider-specific options (punctuate, diarize), and TranscriptionResult structure. See [Provider-Specific Features](#5.4)

For chat completion functionality, see [Chat Completions](#4). For general provider architecture, see [Provider System](#3.2).

---

## Architecture Overview

The audio transcription system follows the same provider abstraction pattern as chat completions, using a hierarchical class structure where the `Client` exposes an `audio.transcriptions` API that routes requests to provider-specific implementations.

**Diagram: Audio Transcription Class Hierarchy**

```mermaid
graph TB
    Client["Client<br/>(aisuite/client.py)"]
    Audio["Audio<br/>Abstract Base Class<br/>(aisuite/provider.py)"]
    Transcription["Audio.Transcription<br/>Abstract Base Class"]
    
    subgraph "Provider Implementations"
        DeepgramAudio["DeepgramAudio<br/>(aisuite/providers/deepgram_provider.py)"]
        OpenAIAudio["OpenaiAudio<br/>(aisuite/providers/openai_provider.py)"]
        GoogleAudio["GoogleAudio<br/>(aisuite/providers/google_provider.py)"]
    end
    
    subgraph "Provider Transcription Classes"
        DGTrans["DeepgramAudio.Transcriptions<br/>create()<br/>create_stream_output()"]
        OAITrans["OpenaiAudio.Transcriptions<br/>create()<br/>create_stream_output()"]
        GoogleTrans["GoogleAudio.Transcriptions<br/>create()"]
    end
    
    TranscriptionResult["TranscriptionResult<br/>(aisuite/framework/message.py)<br/>text, language, confidence<br/>segments, words, channels"]
    StreamChunk["StreamingTranscriptionChunk<br/>text, is_final, confidence"]
    
    Client --> Audio
    Audio --> Transcription
    
    Transcription --> DGTrans
    Transcription --> OAITrans
    Transcription --> GoogleTrans
    
    DeepgramAudio --> DGTrans
    OpenAIAudio --> OAITrans
    GoogleAudio --> GoogleTrans
    
    DGTrans --> TranscriptionResult
    OAITrans --> TranscriptionResult
    GoogleTrans --> TranscriptionResult
    
    DGTrans -.streaming.-> StreamChunk
    OAITrans -.streaming.-> StreamChunk
```

Sources: [aisuite/providers/deepgram_provider.py:55-63](), [aisuite/providers/openai_provider.py:48-50](), [aisuite/framework/message.py:9-24]()

---

## Supported Providers

The audio transcription system currently supports multiple provider families, each with different model options and capabilities. Providers are identified using the `provider:model` string format.

| Provider | Model Example | Batch Support | Streaming Support | Key Features |
|----------|--------------|---------------|-------------------|--------------|
| **OpenAI** | `openai:whisper-1` | ✓ [tests/providers/test_openai_provider.py:66-68]() | ✓ [aisuite/providers/openai_provider.py:127-130]() | Industry-standard Whisper, word timestamps |
| **Deepgram** | `deepgram:nova-2` | ✓ [aisuite/providers/deepgram_provider.py:68-73]() | ✓ [aisuite/providers/deepgram_provider.py:111-117]() | Real-time streaming, punctuation, diarization |
| **Google** | `google:latest_long` | ✓ [aisuite/providers/google_provider.py:18-26]() | ✗ | Multi-language support, BCP-47 codes |

Sources: [pyproject.toml:12-17](), [aisuite/framework/parameter_mapper.py:15-72]()

---

## API Surface

The audio transcription API is accessed through the `Client` instance via the `audio.transcriptions` namespace, following OpenAI's API design pattern.

**Diagram: API Call Flow**

```mermaid
graph LR
    UserCode["User Code"]
    Client["client.audio.transcriptions<br/>.create()"]
    ProviderFactory["ProviderFactory<br/>create_provider()"]
    Provider["Provider Instance<br/>(e.g., DeepgramProvider)"]
    ProviderAudio["provider.audio<br/>.transcriptions"]
    TranscriptionImpl["Transcriptions<br/>.create()"]
    SDK["Provider SDK<br/>(e.g., DeepgramClient)"]
    
    UserCode -->|"model='deepgram:nova-2'<br/>file=audio_file"| Client
    Client -->|"Parse 'deepgram:nova-2'"| ProviderFactory
    ProviderFactory -->|"Load deepgram_provider.py"| Provider
    Provider -->|"Access .audio attribute"| ProviderAudio
    ProviderAudio -->|"Call .transcriptions.create()"| TranscriptionImpl
    TranscriptionImpl -->|"Map parameters<br/>Execute request"| SDK
    SDK -->|"TranscriptionResult"| UserCode
```

Sources: [aisuite/providers/deepgram_provider.py:44-46](), [tests/client/test_client.py:73-88]()

---

## Transcription Result Structure

All providers return a standardized `TranscriptionResult` object defined in the framework, ensuring portability across different ASR backends.

**Diagram: TranscriptionResult Data Model**

```mermaid
graph TB
    TranscriptionResult["TranscriptionResult<br/>(aisuite/framework/message.py)"]
    
    subgraph "Core Fields"
        text["text: str<br/>Full transcription"]
        language["language: str | None<br/>Detected/specified language"]
        confidence["confidence: float | None<br/>Overall confidence score"]
    end
    
    subgraph "Detailed Components"
        segments["segments: List[Segment] | None<br/>Time-segmented chunks"]
        words["words: List[Word] | None<br/>Word-level timestamps"]
    end
    
    subgraph "Provider-Specific Data"
        channels["channels: List[Channel] | None<br/>Alternative channels"]
        metadata["metadata: dict | None<br/>Raw provider metadata"]
    end
    
    TranscriptionResult --> text
    TranscriptionResult --> language
    TranscriptionResult --> confidence
    TranscriptionResult --> segments
    TranscriptionResult --> words
    TranscriptionResult --> channels
    TranscriptionResult --> metadata
```

Sources: [aisuite/framework/message.py:9-24](), [aisuite/providers/deepgram_provider.py:336-423]()

---

## Parameter Mapping

The `ParameterMapper` class handles the conversion of unified `TranscriptionOptions` into provider-specific API parameters. This allows users to use consistent names like `enable_automatic_punctuation` which map to `punctuate` for Deepgram or `enable_automatic_punctuation` for Google.

| Unified Parameter | OpenAI Mapping | Deepgram Mapping | Google Mapping |
|-----------|--------|----------|--------|
| `language` | `language` | `language` | `language_code` |
| `enable_automatic_punctuation` | N/A | `punctuate` | `enable_automatic_punctuation` |
| `include_word_timestamps` | `timestamp_granularities` | `utterances` | `enable_word_time_offsets` |
| `enable_speaker_diarization` | N/A | `diarize` | `enable_speaker_diarization` |

Sources: [aisuite/framework/parameter_mapper.py:12-72]()

---

## Streaming Transcription

Streaming is primarily supported by the Deepgram provider using the `create_stream_output()` method. This implementation handles audio chunking, WebSocket connection management, and yielding `StreamingTranscriptionChunk` objects.

**Diagram: Streaming Transcription Flow**

```mermaid
sequenceDiagram
    participant User
    participant Transcriptions["DeepgramAudio.Transcriptions<br/>.create_stream_output()"]
    participant Loader["_load_and_prepare_audio()"]
    participant WS["Deepgram WebSocket<br/>Connection"]
    
    User->>Transcriptions: create_stream_output(model, file)
    Transcriptions->>Loader: Load and resample audio
    Loader-->>Transcriptions: 16kHz Mono PCM16 data
    
    Transcriptions->>WS: Open Connection
    loop For each 3-minute chunk
        Transcriptions->>WS: Send audio samples
        WS-->>User: yield StreamingTranscriptionChunk
    end
    Transcriptions->>WS: Close Connection
```

Sources: [aisuite/providers/deepgram_provider.py:111-243](), [aisuite/providers/deepgram_provider.py:261-318]()

---

## Error Handling

Audio transcription uses the `ASRError` exception for all provider-related failures, such as API errors, network issues, or unsupported audio formats.

```python
from aisuite.provider import ASRError

try:
    result = client.audio.transcriptions.create(
        model="openai:whisper-1", 
        file="audio.mp3"
    )
except ASRError as e:
    print(f"Transcription failed: {e}")
```

Sources: [aisuite/provider.py:9-10](), [aisuite/providers/openai_provider.py:156-159](), [aisuite/providers/deepgram_provider.py:108-109]()

---

## Summary

The audio transcription system in aisuite provides:

1.  **Unified API**: Single interface for OpenAI, Deepgram, and Google ASR backends.
2.  **Standardized Results**: All providers return `TranscriptionResult` with consistent field names.
3.  **Intelligent Mapping**: `ParameterMapper` handles provider-specific parameter names.
4.  **Streaming Capabilities**: Support for real-time transcription with interim results.
5.  **Audio Preprocessing**: Automatic resampling and mono conversion for streaming providers.

For detailed guides on each topic, refer to the child pages:
- [Transcription Overview](#5.1)
- [Batch Transcription](#5.2)
- [Streaming Transcription](#5.3)
- [Provider-Specific Features](#5.4)

---

