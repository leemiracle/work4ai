<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 3 Audio Processing and Subtitle Generation · fetched 2026-11-17 -->

# Audio Processing and Subtitle Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/audioProcessor.ts](main/helpers/audioProcessor.ts)
- [main/helpers/builtinAudioChunking.ts](main/helpers/builtinAudioChunking.ts)
- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/engines/cloudProviderGate.ts](main/helpers/engines/cloudProviderGate.ts)
- [main/helpers/engines/localCliEngine.ts](main/helpers/engines/localCliEngine.ts)
- [main/helpers/engines/transcribeGate.ts](main/helpers/engines/transcribeGate.ts)
- [main/helpers/fileUtils.ts](main/helpers/fileUtils.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/helpers/subtitleTiming.ts](main/helpers/subtitleTiming.ts)
- [main/helpers/transcriptionRouter.ts](main/helpers/transcriptionRouter.ts)
- [main/helpers/wavWindowEnergy.ts](main/helpers/wavWindowEnergy.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [renderer/hooks/useIpcCommunication.tsx](renderer/hooks/useIpcCommunication.tsx)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of SmartSub's audio processing and subtitle generation architecture. The end-to-end pipeline handles raw media ingestion, audio extraction via FFmpeg [main/helpers/audioProcessor.ts:54-154](), intelligent engine routing across local runtimes and cloud services, and token-level subtitle segmentation into readable time-coded cues [main/helpers/subtitleSegmentation.ts:1-18](). 

As this is a parent documentation page, it outlines core concepts and control flow. For deep technical details, implementation specifics, and configuration parameters, please refer to the respective child pages:
- [Whisper Model Management](#3.1)
- [Transcription Engines](#3.2)
- [Subtitle Segmentation and Timing](#3.3)
- [Speaker Diarization and Manuscript Matching](#3.4)

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["Audio Extraction"] --> B["Engine Routing"]
        B --> C["Subtitle Segmentation"]
    end
    subgraph "CodeEntitySpace"
        D["extractAudio() <br/> main/helpers/audioProcessor.ts"] --> E["transcribeBuiltin() <br/> main/helpers/engines/builtinEngine.ts"]
        E --> F["groupTokenCues() <br/> main/helpers/subtitleSegmentation.ts"]
    end
    A --> D
    B --> E
    C --> F
```
Sources: [main/helpers/audioProcessor.ts:54-154](), [main/helpers/engines/builtinEngine.ts:60-80](), [main/helpers/subtitleSegmentation.ts:1-18]()

---

## 3.1 Whisper Model Management

SmartSub maintains a local catalog of whisper.cpp models [scripts/test-engine-units.ts:100-108]() to support offline, hardware-accelerated speech recognition. The model manager handles downloading binaries from official sources and mirror catalogs, verifying SHA/integrity checksums, and staging CoreML encoder specialization files (`.mlmodelc`) for Apple Silicon ANE acceleration [main/helpers/engines/builtinEngine.ts:112-122]().

For detailed information regarding model storage paths, quantization variants, mirror fallbacks, and import wizards, see [Whisper Model Management](#3.1).

Sources: [scripts/test-engine-units.ts:100-108](), [main/helpers/engines/builtinEngine.ts:112-122]()

---

## 3.2 Transcription Engines

The application utilizes a modular transcription adapter architecture (`TranscriptionEngineAdapter`) [main/helpers/engines/types.ts]() that abstracts underlying speech recognition backends. This permits seamless routing between:
- Builtin high-performance `whisper.cpp` native addons with VAD support [main/helpers/engines/builtinEngine.ts:60-184]()
- Python-based `faster-whisper` runtimes managed via isolated virtual environments [scripts/test-engine-units.ts:20-30]()
- `sherpa-onnx` model families including FunASR, Qwen3-ASR, FireRedASR, and Parakeet [scripts/test-engine-units.ts:71-96]()
- Cloud ASR providers (OpenAI, Volcengine, Aliyun, ElevenLabs, etc.) [scripts/test-engine-units.ts:178-200]()

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        Router["Engine Dispatcher"] --> Builtin["Builtin whisper.cpp"]
        Router --> Python["Faster-Whisper / Sherpa-ONNX"]
        Router --> Cloud["Cloud ASR Providers"]
    end
    subgraph "CodeEntitySpace"
        RD["transcribeBuiltin() <br/> main/helpers/engines/builtinEngine.ts"] --> WA["loadWhisperAddon() <br/> main/helpers/whisper.ts"]
        RD --> SG["groupTokenCues() <br/> main/helpers/subtitleSegmentation.ts"]
    end
    Builtin --> RD
    WA --> SG
```
Sources: [scripts/test-engine-units.ts:20-31](), [main/helpers/engines/builtinEngine.ts:60-80](), [main/helpers/whisper.ts:244-285]()

For configuration schemas, variant switching, and protocol version checks, see [Transcription Engines](#3.2).

---

## 3.3 Subtitle Segmentation and Timing

Once raw tokens or transcripts are emitted by ASR backends, SmartSub processes them through a rigorous timing and segmentation pipeline. This transforms continuous character or word streams into readable subtitle blocks (`TokenTriple` arrays) [main/helpers/subtitleSegmentation.ts:20-21]() by applying:
- Segment-aware VAD boundary mapping and silence clipping [main/helpers/subtitleSegmentation.ts:1-18]()
- Dynamic grouping based on gap thresholds, soft punctuation rules, and visual width constraints [main/helpers/subtitleSegmentation.ts:31-50]()
- Short-cue merging and minimum display duration guardrails [main/helpers/subtitleSegmentation.ts:154-168]()
- Word timeline sidecar generation and AI-driven subtitle refinement [main/helpers/engines/builtinEngine.ts:53-54]()

For details regarding timecode parsing, CJK visual width calculations (`visualWidth`), and punctuation realignment, see [Subtitle Segmentation and Timing](#3.3).

Sources: [main/helpers/subtitleSegmentation.ts:1-18](), [main/helpers/engines/builtinEngine.ts:53-54]()

---

## 3.4 Speaker Diarization and Manuscript Matching

For multi-speaker media or complex audio tracks, SmartSub supports speaker clustering algorithms to attribute cues to distinct speaker rosters. Additionally, reference manuscripts can be aligned against generated ASR timelines to correct terminology drift and structure long-form transcripts.

For details on speaker embedding clusters, roster management, and alignment algorithms, see [Speaker Diarization and Manuscript Matching](#3.4).

Sources: [scripts/test-engine-units.ts:150-168]()

---

