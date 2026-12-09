<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMOSS/MOSS-TTS · page 7 Advanced Topics · fetched 2026-12-09 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/moss_sound_effect_model_card.md](docs/moss_sound_effect_model_card.md)
- [docs/moss_tts_model_card.md](docs/moss_tts_model_card.md)
- [docs/moss_ttsd_model_card.md](docs/moss_ttsd_model_card.md)
- [docs/moss_voice_generator_model_card.md](docs/moss_voice_generator_model_card.md)
- [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py](moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py)

</details>



This page documents advanced features and specialized use cases of the MOSS-TTS Family. It covers multilingual synthesis, fine-grained pronunciation control, voice cloning techniques, multi-speaker dialogue generation, real-time streaming synthesis, and duration control mechanisms.

For basic model usage and API reference, see [Quick Start](#2.2) and [Python API](#6.2). For model architecture details, see [Architecture Variants](#3.3). For complete parameter specifications, see [Generation Hyperparameters](#8.1).

---

## 7.1 Multilingual Support

The MOSS-TTS Family supports **20 languages** across six major linguistic groups. Multilingual capabilities are implemented at the audio tokenizer level through the MOSS-Audio-Tokenizer, which provides a unified discrete audio interface.

### Supported Languages

| Language Group | Languages |
|---|---|
| **East Asian** | Chinese, Japanese, Korean |
| **Western European** | English, German, Spanish, French, Italian, Portuguese |
| **Eastern European** | Russian, Polish, Czech, Hungarian |
| **Scandinavian** | Danish, Swedish |
| **Mediterranean** | Greek |
| **Middle Eastern** | Arabic, Hebrew, Persian, Turkish |

### Model-Specific Language Support

MOSS-TTS, MOSS-TTSD, and MOSS-TTS-Realtime provide full multilingual and code-switching support. MOSS-VoiceGenerator currently focuses on high-quality synthesis in Chinese and English.

**Sources**: [README.md:59](), [docs/moss_tts_model_card.md:33](), [docs/moss_voice_generator_model_card:16]()

### Code-Switching Capabilities

MOSS-TTS supports **code-switching**: generating speech that naturally transitions between languages within a single utterance (e.g., Chinese–English). This is enabled by a shared acoustic space and joint multilingual training, ensuring smooth transitions and consistent speaker identity.

**Sources**: [docs/moss_tts_model_card.md:34](), [README.md:89]()

For details, see [Multilingual Support](#7.1).

---

## 7.2 Pronunciation Control

MOSS-TTS provides fine-grained pronunciation control through multiple input modalities: native text, tone-numbered Pinyin, and IPA phonetic notation.

### Input Modalities

*   **Pinyin**: Tone-numbered format (e.g., `ni3 hao3`) for precise Mandarin control.
*   **IPA**: International Phonetic Alphabet sequences wrapped in `/.../` delimiters (e.g., `/həˈloʊ/`).
*   **Mixed Mode**: Arbitrary combinations of Chinese, English, Pinyin, and IPA in a single string.

### System Flow: Text to Phonetic Space

```mermaid
graph TD
    subgraph "Text_Input_Space"
        T1["Native Script (UTF-8)"]
        T2["Pinyin (Tone-Numbered)"]
        T3["IPA (Wrapped in /.../)"]
    end

    subgraph "Code_Entity_Space"
        PROC["MossTTSDelayProcessor / MossTTSLocalProcessor"]
        BUM["build_user_message()"]
        TOKENIZER["PreTrainedTokenizerBase"]
    end

    T1 --> BUM
    T2 --> BUM
    T3 --> BUM
    BUM --> PROC
    PROC --> TOKENIZER
    TOKENIZER --> MODEL_INPUTS["input_ids"]
```

**Sources**: [docs/moss_tts_model_card.md:28-32](), [README.md:89]()

For details, see [Pronunciation Control](#7.2).

---

## 7.3 Voice Cloning

MOSS-TTS implements zero-shot voice cloning, enabling synthesis in a target speaker's voice using only a short reference audio sample (3-10 seconds).

### Cloning Modes

1.  **Generation Mode**: Reference audio informs the voice timbre, but the synthesized text is independent.
2.  **Continuation Mode**: Synthesizes text as a direct continuation of the reference audio, ensuring seamless flow and identity consistency.

**Sources**: [docs/moss_tts_model_card.md:25-26](), [docs/moss_ttsd_model_card.md:50]()

For details, see [Voice Cloning](#7.3).

---

## 7.4 Multi-speaker Dialogue

MOSS-TTSD is specialized for multi-party conversational speech synthesis. It handles natural turn-taking, overlapping patterns, and distinct persona maintenance for 1 to 5 speakers.

### Dialogue Specification

Speakers are identified using tags like `[S1]`, `[S2]`, etc. Each tag is mapped to a corresponding reference audio sample provided in the `reference` list.

```python
# Mapping speaker tags to reference audios in MOSS-TTSD
text = "[S1] Hello there. [S2] Hi! How are you?"
refs = [ref_audio_s1, ref_audio_s2]
conversation = [processor.build_user_message(text=text, reference=refs)]
```

**Sources**: [docs/moss_ttsd_model_card.md:19-21](), [docs/moss_ttsd_model_card.md:110-113]()

For details, see [Multi-speaker Dialogue](#7.4).

---

## 7.5 Streaming and Real-time Synthesis

MOSS-TTS-Realtime is designed for low-latency voice agents. It uses incremental generation and multi-turn KV cache reuse to minimize response time.

### Streaming Pipeline

The system uses a `MossTTSRealtimeStreamingSession` to manage state across turns. Text is pushed via `push_text()`, and audio chunks are retrieved via `drain()`.

```mermaid
graph LR
    subgraph "Realtime_API_Entities"
        SESS["MossTTSRealtimeStreamingSession"]
        PT["push_text()"]
        DR["drain()"]
        RT_PROC["MossTTSRealtimeProcessor"]
    end

    subgraph "Inference_Engine"
        MODEL["MossTTSRealtimeModel"]
        KV["KV Cache (Reuse)"]
        ASD["AudioStreamDecoder"]
    end

    PT --> SESS
    SESS --> RT_PROC
    RT_PROC --> MODEL
    MODEL --> KV
    MODEL --> ASD
    ASD --> DR
    DR --> AUDIO_CHUNKS["24kHz Audio Chunks"]
```

**Sources**: [moss_tts_realtime/mossttsrealtime/processing_mossttsrealtime.py:25-53](), [README.md:92]()

For details, see [Streaming and Real-time Synthesis](#7.5).

---

## 7.6 Duration Control

MOSS-TTS supports precise timing control through the `tokens` parameter. Because the audio tokenizer operates at a fixed rate, the relationship is deterministic.

### Timing Logic

*   **Rate**: 1 second ≈ 12.5 tokens.
*   **Mechanism**: The `tokens` field in `UserMessage` specifies the target length for the synthesized segment.
*   **Support**: Available in MOSS-TTS, MOSS-TTSD, and MOSS-SoundEffect.

**Sources**: [docs/moss_tts_model_card.md:27](), [docs/moss_sound_effect_model_card.md:142]()

For details, see [Duration Control](#7.6).

---

