<!-- source: DeepWiki mcp.deepwiki.com · repo nextai-translator/nextai-translator · page 8 Text-to-Speech (TTS) System · fetched 2026-11-19 -->

# Text-to-Speech (TTS) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/components/PhoneticText.tsx](src/common/components/PhoneticText.tsx)
- [src/common/components/SpeakerIcon.tsx](src/common/components/SpeakerIcon.tsx)
- [src/common/highlight-in-textarea/index.css](src/common/highlight-in-textarea/index.css)
- [src/common/highlight-in-textarea/index.ts](src/common/highlight-in-textarea/index.ts)
- [src/common/i18n/locales/en/translation.json](src/common/i18n/locales/en/translation.json)
- [src/common/i18n/locales/zh-Hans/translation.json](src/common/i18n/locales/zh-Hans/translation.json)
- [src/common/i18n/locales/zh-Hant/translation.json](src/common/i18n/locales/zh-Hant/translation.json)
- [src/common/tts/edge-tts.ts](src/common/tts/edge-tts.ts)
- [src/common/tts/index.ts](src/common/tts/index.ts)
- [src/common/tts/local-tts.ts](src/common/tts/local-tts.ts)
- [src/common/tts/speech-segments.spec.ts](src/common/tts/speech-segments.spec.ts)
- [src/common/tts/speech-segments.ts](src/common/tts/speech-segments.ts)
- [src/common/tts/types.ts](src/common/tts/types.ts)
- [src/tauri/windows/UpdaterWindow.tsx](src/tauri/windows/UpdaterWindow.tsx)

</details>



The Text-to-Speech (TTS) system in `nextai-translator` provides a multi-engine architecture for audio synthesis. It supports high-quality local models (MeloTTS, Kokoro), system-native voices via WebSpeech, and cloud-based synthesis. The system includes advanced features like real-time word highlighting and automatic text segmentation for long passages.

## System Architecture

The TTS system is orchestrated through a central `doSpeak` function which routes requests to specific providers based on user settings and language support.

### TTS Provider Pipeline
```mermaid
graph TD
    A["UI (SpeakerIcon / PhoneticText)"] --> B["doSpeak() [src/common/tts/index.ts]"]
    B --> C{Provider Type?}
    C -- "LocalTTS (Tauri)" --> D["localSpeak() [src/common/tts/local-tts.ts]"]
    C -- "WebSpeech (Browser)" --> E["speechSynthesis.speak()"]
    C -- "EdgeTTS (Legacy)" --> F["EdgeTTS Engine"]
    
    D --> G["synthesize_local_tts (Rust Command)"]
    G --> H["MeloTTS / Kokoro Models"]
    H --> I["AudioBuffer Playback"]
    
    I --> J["onWordBoundary Callback"]
    E --> J
    J --> K["UI Highlight Update"]
```
**Sources:** [src/common/tts/index.ts:97-169](), [src/common/tts/local-tts.ts:116-129](), [src/common/tts/local-tts.ts:196-205]()

## TTS Providers

The system supports three primary synthesis engines:

| Provider | Implementation | Platform | Characteristics |
| :--- | :--- | :--- | :--- |
| **LocalTTS** | `local-tts.ts` | Desktop (Tauri) | Uses MeloTTS (Chinese/English) and Kokoro (English). High quality, offline. |
| **WebSpeech** | Browser API | All | Uses system-installed voices. No download required. |
| **EdgeTTS** | `edge-tts.ts` | All | Cloud-based Microsoft Edge voices (Legacy/Fallback). |

### Local TTS Engine
The `LocalTTS` engine is the default for desktop users. It leverages Rust-based synthesis exposed via the `synthesize_local_tts` Tauri command [src/common/tts/local-tts.ts:169](). 

Key features include:
- **Language Support:** Specifically optimized for `en`, `zh-Hans`, `zh-Hant`, `yue`, and `lzh` [src/common/tts/local-tts.ts:18]().
- **Audio Context Management:** Uses a singleton `AudioContext` with an idle-suspend mechanism to save resources after 5 seconds of inactivity [src/common/tts/local-tts.ts:23-83]().
- **Silence Detection:** Analyzes the `AudioBuffer` to find the "audible window," ensuring word highlighting matches the actual sound rather than the raw buffer duration [src/common/tts/local-tts.ts:180-194]().

## Text Segmentation and Timing

To handle long translations and provide visual feedback, the system performs complex text processing before synthesis.

### Speech Segmentation Pipeline
```mermaid
graph LR
    subgraph "Text Processing"
    A["Raw Text"] --> B["stripMarkdownForSpeech"]
    B --> C["splitSpeechText"]
    C --> D["segmentSpeechText"]
    end
    
    subgraph "Timing Estimation"
    D --> E["estimateWordWeight"]
    D --> F["estimatePauseWeight"]
    E & F --> G["getSpeechWordStarts"]
    end
    
    G --> H["Word Boundary Events"]
```
**Sources:** [src/common/tts/speech-segments.ts:64-78](), [src/common/tts/local-tts.ts:129-157]()

1.  **Markdown Stripping:** Removes code blocks, links, and formatting symbols that shouldn't be spoken [src/common/tts/local-tts.ts:85-103]().
2.  **Chunking:** Splits text into manageable sentences. If a sentence exceeds `MAX_CHUNK_LENGTH_ZH` (30 chars) or `MAX_CHUNK_LENGTH_EN` (80 chars), it is further split at word boundaries [src/common/tts/local-tts.ts:19-20](), [src/common/tts/local-tts.ts:109-127]().
3.  **Weighting:** Estimates the duration of words based on syllable count (for Latin scripts) or character count (for Han scripts) to project word boundary timings [src/common/tts/speech-segments.ts:83-103]().

## UI Components

### SpeakerIcon and SpeakerMotion
The `SpeakerIcon` component manages the local state of a specific TTS request, including loading (spinner) and speaking (animated waves) states [src/common/components/SpeakerIcon.tsx:34-36](). It uses an `AbortController` to stop playback if the component unmounts or the user clicks again [src/common/components/SpeakerIcon.tsx:52-59]().

### PhoneticText and Highlighting
The `PhoneticText` component parses translation results to identify phonetic notations (e.g., `· /.../`) and example sentences [src/common/components/PhoneticText.tsx:9-16](). It integrates with the TTS system to provide real-time word highlighting using the `readingWordStyle` [src/common/components/PhoneticText.tsx:145-150]().

For input fields, the `HighlightInTextarea` class creates a synchronized backdrop behind the `textarea` to render highlights without interfering with user input [src/common/highlight-in-textarea/index.ts:15-64]().

**Sources:** [src/common/components/SpeakerIcon.tsx:84-134](), [src/common/components/PhoneticText.tsx:170-220](), [src/common/highlight-in-textarea/index.ts:157-170]()

## Local Model Management
The desktop application manages the lifecycle of local TTS models.
- **Detection:** `isLocalTTSLanguage` checks if the requested language is supported by the built-in MeloTTS/Kokoro engines [src/common/tts/local-tts.ts:29-31]().
- **Voices:** `fetchLocalVoices` returns a static list of available local service URIs like `melo-tts-zh-en` and `kokoro-en` [src/common/tts/local-tts.ts:33-64]().
- **Invocation:** Synthesis is performed by calling the Rust backend via `invoke('synthesize_local_tts', ...)` which returns a base64 encoded audio string [src/common/tts/local-tts.ts:168-170]().

**Sources:** [src/common/tts/local-tts.ts:29-64](), [src/common/tts/local-tts.ts:168-170]()

---

