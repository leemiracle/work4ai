<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 5 AI Model Providers · fetched 2026-11-24 -->

# AI Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-plugins/livekit-plugins-anthropic/pyproject.toml](livekit-plugins/livekit-plugins-anthropic/pyproject.toml)
- [livekit-plugins/livekit-plugins-assemblyai/pyproject.toml](livekit-plugins/livekit-plugins-assemblyai/pyproject.toml)
- [livekit-plugins/livekit-plugins-aws/pyproject.toml](livekit-plugins/livekit-plugins-aws/pyproject.toml)
- [livekit-plugins/livekit-plugins-azure/pyproject.toml](livekit-plugins/livekit-plugins-azure/pyproject.toml)
- [livekit-plugins/livekit-plugins-bey/README.md](livekit-plugins/livekit-plugins-bey/README.md)
- [livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/__init__.py](livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/__init__.py)
- [livekit-plugins/livekit-plugins-cartesia/pyproject.toml](livekit-plugins/livekit-plugins-cartesia/pyproject.toml)
- [livekit-plugins/livekit-plugins-clova/livekit/plugins/clova/version.py](livekit-plugins/livekit-plugins-clova/livekit/plugins/clova/version.py)
- [livekit-plugins/livekit-plugins-clova/pyproject.toml](livekit-plugins/livekit-plugins-clova/pyproject.toml)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/__init__.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/__init__.py)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py)
- [livekit-plugins/livekit-plugins-deepgram/pyproject.toml](livekit-plugins/livekit-plugins-deepgram/pyproject.toml)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/__init__.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/__init__.py)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py)
- [livekit-plugins/livekit-plugins-elevenlabs/pyproject.toml](livekit-plugins/livekit-plugins-elevenlabs/pyproject.toml)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/__init__.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/__init__.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py)
- [livekit-plugins/livekit-plugins-google/pyproject.toml](livekit-plugins/livekit-plugins-google/pyproject.toml)
- [livekit-plugins/livekit-plugins-minimal/pyproject.toml](livekit-plugins/livekit-plugins-minimal/pyproject.toml)
- [livekit-plugins/livekit-plugins-nltk/pyproject.toml](livekit-plugins/livekit-plugins-nltk/pyproject.toml)
- [livekit-plugins/livekit-plugins-openai/pyproject.toml](livekit-plugins/livekit-plugins-openai/pyproject.toml)
- [livekit-plugins/livekit-plugins-silero/README.md](livekit-plugins/livekit-plugins-silero/README.md)
- [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/__init__.py](livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/__init__.py)
- [tests/test_plugin_elevenlabs_tts.py](tests/test_plugin_elevenlabs_tts.py)

</details>



This page provides an overview of the plugin ecosystem that enables LiveKit Agents to integrate with over 60 AI service providers. It explains the core abstraction layers, plugin package organization, initialization patterns, and resilience mechanisms.

As a parent page, this overview introduces the modular architecture. For deep technical details on specific providers and advanced patterns, refer to the child pages:
- [LLM Providers](#5.1) — Document LLM plugin architecture, including OpenAI, Google, Anthropic, AWS Bedrock, MistralAI, Groq, Cerebras, Perplexity, FireworksAI and others, with chat streaming and tool calling
- [Speech-to-Text Providers](#5.2) — Document STT plugin implementations across all providers, streaming architecture, event types, and the MultiSpeakerAdapter for diarization
- [Text-to-Speech Providers](#5.3) — Document TTS plugin implementations across all providers, streaming vs chunked synthesis, connection pooling, and expressive markup tags
- [Realtime Models](#5.4) — Explain the RealtimeModel abstraction for low-latency streaming models (OpenAI Realtime, Google Live API, AWS Nova Sonic, Ultravox, xAI, Phonic, NVIDIA), including bidirectional streaming and session management
- [VAD and Utilities](#5.5) — Document VAD plugins (Silero, Krisp), turn detection utilities (EOU model, multilingual), tokenization utilities (NLTK, BlingFire), browser plugin, and other helpers
- [Plugin Adapters and Patterns](#5.6) — Explain adapter patterns including FallbackAdapter, StreamAdapter, connection pooling strategies, and the LangChain/LangGraph integration
- [LiveKit Cloud Inference Gateway](#5.7) — Document the inference module that routes LLM/STT/TTS requests through the LiveKit Cloud agent gateway, including model aliases, access token generation, and the InferenceRunner architecture

---

## Provider Abstraction Layer

The LiveKit Agents framework defines abstract base classes in the core package that individual plugins implement. This abstraction layer ensures that agent orchestration logic remains completely decoupled from specific vendor SDKs, allowing developers to switch providers by updating initialization parameters or configuration settings.

The framework standardizes interactions across several modality classes:
- **`LLM`**: Interface for chat completions, streaming responses, and tool/function calling.
- **`STT`**: Interface for speech-to-text transcription supporting both batch and continuous streaming.
- **`TTS`**: Interface for text-to-speech synthesis supporting chunked HTTP streaming or bidirectional WebSocket streams.
- **`VAD`**: Voice activity detection interface for locating speech segments within raw audio buffers.
- **`RealtimeModel`**: Low-latency, bidirectional streaming interface for native audio-to-audio models.

**Provider Implementation Mapping**
```mermaid
graph TD
    subgraph "Core Abstractions"
        LLM["LLMInterface"]
        STT["STTInterface"]
        TTS["TTSInterface"]
        VAD["VADInterface"]
        RealtimeModel["RealtimeModelInterface"]
    end

    subgraph "livekit-plugins-openai"
        OAI_LLM["OpenAILLM"]
        OAI_STT["OpenAISTT"]
        OAI_TTS["OpenAITTS"]
    end

    subgraph "livekit-plugins-google"
        G_LLM["GoogleLLM"]
        G_STT["GoogleSTT"]
        G_TTS["GoogleTTS"]
    end

    subgraph "livekit-plugins-aws"
        AWS_LLM["AWSBedrockLLM"]
        AWS_STT["AWSTranscribeSTT"]
        AWS_TTS["AWSPollyTTS"]
    end

    subgraph "livekit-plugins-elevenlabs"
        EL_STT["ElevenLabsSTT"]
        EL_TTS["ElevenLabsTTS"]
    end

    LLM --- OAI_LLM
    LLM --- G_LLM
    LLM --- AWS_LLM

    STT --- OAI_STT
    STT --- G_STT
    STT --- AWS_STT
    STT --- EL_STT

    TTS --- OAI_TTS
    TTS --- G_TTS
    TTS --- AWS_TTS
    TTS --- EL_TTS
```
Sources:
[livekit-plugins/livekit-plugins-google/pyproject.toml:6-35]()
[livekit-plugins/livekit-plugins-aws/pyproject.toml:6-32]()
[livekit-plugins/livekit-plugins-openai/pyproject.toml:6-28]()
[livekit-plugins/livekit-plugins-elevenlabs/__init__.py:20-22]()

---

## Plugin Architecture and Versioning

To maintain a lightweight core, integrations are distributed as separate packages under the `livekit-plugins-*` namespace. Each plugin package declares dependencies on `livekit-agents` and adheres to a synchronized versioning strategy across the entire repository.

For example, the `livekit-plugins-google` package provides integrations for Google Cloud services [livekit-plugins/livekit-plugins-google/pyproject.toml:6-8](), while `livekit-plugins-aws` handles AWS services [livekit-plugins/livekit-plugins-aws/pyproject.toml:6-8](). Similarly, `livekit-plugins-openai` integrates with OpenAI [livekit-plugins/livekit-plugins-openai/pyproject.toml:6-8](), `livekit-plugins-anthropic` with Anthropic [livekit-plugins/livekit-plugins-anthropic/pyproject.toml:6-8](), `livekit-plugins-azure` with Azure [livekit-plugins/livekit-plugins-azure/pyproject.toml:6-8](), `livekit-plugins-elevenlabs` with ElevenLabs [livekit-plugins/livekit-plugins-elevenlabs/__init__.py:15-18](), and `livekit-plugins-deepgram` with Deepgram [livekit-plugins/livekit-plugins-deepgram/pyproject.toml:6-8](). Other plugins include `assemblyai`, `clova`, `cartesia`, `nltk`, `silero`, and `bey` [livekit-plugins/livekit-plugins-assemblyai/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-clova/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-cartesia/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-nltk/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-silero/README.md:1-1](), [livekit-plugins/livekit-plugins-bey/README.md:1-1]().

Each plugin package defines its own set of supported models and languages, such as `SpeechModels`, `SpeechLanguages`, and `ChatModels` for Google [livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py:5-218](), `TTSModels` for ElevenLabs [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py:3-13](), and `DeepgramModels`, `DeepgramLanguages`, `TTSModels` for Deepgram [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py:3-145]().

For details on specific provider packages, see [LLM Providers](#5.1), [Speech-to-Text Providers](#5.2), and [Text-to-Speech Providers](#5.3).

Sources:
[livekit-plugins/livekit-plugins-google/pyproject.toml:24-35]()
[livekit-plugins/livekit-plugins-aws/pyproject.toml:25-32]()
[livekit-plugins/livekit-plugins-openai/pyproject.toml:24-28]()
[livekit-plugins/livekit-plugins-anthropic/pyproject.toml:24-28]()
[livekit-plugins/livekit-plugins-azure/pyproject.toml:24-27]()
[livekit-plugins/livekit-plugins-elevenlabs/__init__.py:15-18]()
[livekit-plugins/livekit-plugins-deepgram/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-assemblyai/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-clova/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-cartesia/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-nltk/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-silero/README.md:1-1]()
[livekit-plugins/livekit-plugins-bey/README.md:1-1]()
[livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py:5-218]()
[livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py:3-13]()
[livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py:3-145]()

---

## Resiliency, Adapters, and Initialization

Plugins support advanced initialization patterns and resilience wrappers to minimize latency and guarantee high availability in production voice pipelines:

- **Pre-warming**: Providers implement connection pre-warming to perform DNS lookups and TLS handshakes prior to the initial request, reducing time-to-first-token (TTFT).
- **Stream Adapters**: Providers utilize adapters to bridge modalities—such as wrapping a chunked synthesis TTS provider into a streaming interface [livekit-plugins/livekit-plugins-aws/pyproject.toml:35-42](). For further details, see [Plugin Adapters and Patterns](#5.6).
- **Fallback Adapters**: Built-in fallback wrappers automatically handle provider failures by routing requests to backup instances across different vendors or regions.

Sources: [livekit-plugins/livekit-plugins-aws/pyproject.toml:25-60]()

---

