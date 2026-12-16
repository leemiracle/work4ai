<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 11 Voice and TTS · fetched 2026-11-19 -->

# Voice and TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/tts_provider.py](agent/tts_provider.py)
- [apps/desktop/src/app/chat/composer/hooks/use-voice-conversation-boundary.test.tsx](apps/desktop/src/app/chat/composer/hooks/use-voice-conversation-boundary.test.tsx)
- [apps/desktop/src/app/chat/composer/hooks/use-voice-conversation-rearm.test.tsx](apps/desktop/src/app/chat/composer/hooks/use-voice-conversation-rearm.test.tsx)
- [apps/desktop/src/app/chat/composer/hooks/voice-conversation-speech.ts](apps/desktop/src/app/chat/composer/hooks/voice-conversation-speech.ts)
- [apps/desktop/src/lib/speech-text.identifier-corpus.test.ts](apps/desktop/src/lib/speech-text.identifier-corpus.test.ts)
- [apps/desktop/src/lib/speech-text.test.ts](apps/desktop/src/lib/speech-text.test.ts)
- [apps/desktop/src/lib/speech-text.ts](apps/desktop/src/lib/speech-text.ts)
- [apps/desktop/src/lib/voice-capture-lifecycle.test.tsx](apps/desktop/src/lib/voice-capture-lifecycle.test.tsx)
- [tests/fixtures/identifier_speech_corpus.json](tests/fixtures/identifier_speech_corpus.json)
- [tests/hermes_cli/test_stt_picker.py](tests/hermes_cli/test_stt_picker.py)
- [tests/hermes_cli/test_web_server_tts_lease.py](tests/hermes_cli/test_web_server_tts_lease.py)
- [tests/tools/test_transcription.py](tests/tools/test_transcription.py)
- [tests/tools/test_transcription_dotenv_fallback.py](tests/tools/test_transcription_dotenv_fallback.py)
- [tests/tools/test_transcription_tools.py](tests/tools/test_transcription_tools.py)
- [tests/tools/test_tts_command_providers.py](tests/tools/test_tts_command_providers.py)
- [tests/tools/test_tts_deepinfra.py](tests/tools/test_tts_deepinfra.py)
- [tests/tools/test_tts_dotenv_fallback.py](tests/tools/test_tts_dotenv_fallback.py)
- [tests/tools/test_tts_gemini.py](tests/tools/test_tts_gemini.py)
- [tests/tools/test_tts_identifier_speech.py](tests/tools/test_tts_identifier_speech.py)
- [tests/tools/test_tts_lifecycle_leases.py](tests/tools/test_tts_lifecycle_leases.py)
- [tests/tools/test_tts_mistral.py](tests/tools/test_tts_mistral.py)
- [tests/tools/test_tts_openai_config.py](tests/tools/test_tts_openai_config.py)
- [tests/tools/test_tts_openai_format_fallback.py](tests/tools/test_tts_openai_format_fallback.py)
- [tests/tools/test_tts_piper.py](tests/tools/test_tts_piper.py)
- [tests/tools/test_tts_plugin_dispatch.py](tests/tools/test_tts_plugin_dispatch.py)
- [tests/tools/test_tts_streaming.py](tests/tools/test_tts_streaming.py)
- [tests/tools/test_tts_text_normalize.py](tests/tools/test_tts_text_normalize.py)
- [tools/transcription_audio.py](tools/transcription_audio.py)
- [tools/transcription_cloud.py](tools/transcription_cloud.py)
- [tools/transcription_command.py](tools/transcription_command.py)
- [tools/transcription_common.py](tools/transcription_common.py)
- [tools/transcription_local.py](tools/transcription_local.py)
- [tools/transcription_tools.py](tools/transcription_tools.py)
- [tools/tts_command_provider.py](tools/tts_command_provider.py)
- [tools/tts_streaming.py](tools/tts_streaming.py)
- [tools/tts_text_normalize.py](tools/tts_text_normalize.py)
- [tools/tts_tool.py](tools/tts_tool.py)
- [tools/tts_tool_delivery.py](tools/tts_tool_delivery.py)
- [tools/tts_tool_lifecycle.py](tools/tts_tool_lifecycle.py)
- [tools/tts_tool_local.py](tools/tts_tool_local.py)
- [tools/tts_tool_openai.py](tools/tts_tool_openai.py)
- [tools/tts_tool_plugins.py](tools/tts_tool_plugins.py)
- [tools/tts_tool_providers.py](tools/tts_tool_providers.py)
- [tools/tts_tool_speaker.py](tools/tts_tool_speaker.py)
- [tools/xai_http.py](tools/xai_http.py)
- [website/docs/developer-guide/streaming-tts.md](website/docs/developer-guide/streaming-tts.md)
- [website/docs/user-guide/features/tts.md](website/docs/user-guide/features/tts.md)

</details>



## Purpose and Scope

This page covers voice mode, text-to-speech (TTS) synthesis, speech-to-text (STT) transcription, and the web platform adapter within Hermes Agent. For detailed technical specifications, configuration options, and implementation specifics, refer to the child pages:

- For voice mode activation, wakewords, Discord voice channel integration, and chat-specific voice settings, see [Voice Mode](#11.1).
- For TTS backend drivers, streaming speech synthesis, local/cloud transcription tools, and the browser-based web platform adapter, see [TTS and Transcription](#11.2).

---

## Architecture Overview

Hermes Agent integrates bidirectional speech capabilities to allow users to interact via audio channels. The system connects natural language audio inputs with the core agent loop by decoupling speech pipeline stages into discrete tool and provider subsystems.

```mermaid
---
title: "Voice Pipeline Architecture"
---
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AudioIn["Audio Input (Voice Notes / Stream)"]
        AudioOut["Audio Output (Opus/MP3 Bubbles)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        STT["Transcription Engine\n(tools/transcription_tools.py)"]
        TTS["TTS Engine\n(tools/tts_tool.py)"]
        Streamer["Streaming Pipeline\n(tools/tts_streaming.py)"]
        Chunker["SentenceChunker\n(tools/tts_streaming.py)"]
    end

    AudioIn --> STT
    STT --> AgentLoop["Core Agent Loop"]
    AgentLoop --> Chunker
    Chunker --> Streamer
    Streamer --> TTS
    TTS --> AudioOut
```

Sources:
- `tools/tts_tool.py:1-55` [tools/tts_tool.py:1-55]()
- `tools/transcription_tools.py:1-47` [tools/transcription_tools.py:1-47]()
- `tools/tts_streaming.py:1-120` [tools/tts_streaming.py:1-120]()

---

## Key Subsystems

### Text-to-Speech (TTS)
The TTS subsystem supports multiple cloud and local speech providers (such as Edge TTS, ElevenLabs, OpenAI, MiniMax, Mistral, Gemini, xAI, DeepInfra, NeuTTS, KittenTTS, and Piper) [tools/tts_tool.py:4-8] [website/docs/user-guide/features/tts.md:21-35]. It features bounded upstream response reading to guard against unbounded payloads [tools/tts_tool_providers.py:102-126] and streaming sentence chunking via `SentenceChunker` to feed synthesis backends incrementally [tools/tts_streaming.py:75-118]. For details, see [TTS and Transcription](#11.2).

```mermaid
---
title: "TTS Dispatcher Mapping"
---
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TextIn["LLM Token Stream"]
        AudioFile["Encoded Audio File"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SC[tools/tts_streaming.SentenceChunker]
        SP[tools/tts_streaming.StreamingTTSProvider]
        TP[tools/tts_tool.text_to_speech_tool]
    end

    TextIn --> SC
    SC --> SP
    SC --> TP
    SP --> AudioFile
    TP --> AudioFile
```

Sources:
- `tools/tts_tool.py:1-10` [tools/tts_tool.py:1-10]()
- `website/docs/user-guide/features/tts.md:19-36` [website/docs/user-guide/features/tts.md:19-36]()
- `tools/tts_streaming.py:75-118` [tools/tts_streaming.py:75-118]()
- `tools/tts_tool_providers.py:102-126` [tools/tts_tool_providers.py:102-126]()

### Speech-to-Text (STT) Transcription
The transcription pipeline translates voice messages and input audio streams into text transcripts [tools/transcription_tools.py:2-10]. It supports local execution through `faster-whisper` [tools/transcription_local.py:1-7] alongside cloud APIs like OpenAI, Groq, Mistral, xAI, ElevenLabs, and DeepInfra [tools/transcription_tools.py:4-8] [tools/transcription_cloud.py:1-8]. Audio preprocessing utilities normalize input formats, check file sizes, and handle silence trimming [tools/transcription_audio.py:1-33]. For details, see [TTS and Transcription](#11.2).

Sources:
- `tools/transcription_tools.py:1-10` [tools/transcription_tools.py:1-10]()
- `tools/transcription_cloud.py:1-8` [tools/transcription_cloud.py:1-8]()
- `tools/transcription_local.py:1-7` [tools/transcription_local.py:1-7]()
- `tools/transcription_audio.py:1-33` [tools/transcription_audio.py:1-33]()

---

## Child Pages

- **[Voice Mode](#11.1)** — Covers voice mode activation, wakewords, Discord voice channel integration, the STT pipeline, and per-chat voice settings.
- **[TTS and Transcription](#11.2)** — Covers TTS synthesis backends, streaming synthesis, local/cloud transcription tools, and the web platform adapter for browser-based voice interactions.

---

