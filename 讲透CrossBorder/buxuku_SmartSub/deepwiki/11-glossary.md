<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 11 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog/v3.3.0-release-note.md](Changelog/v3.3.0-release-note.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_JA.md](README_JA.md)
- [docs/docs/guides/engines/qwen3-asr.md](docs/docs/guides/engines/qwen3-asr.md)
- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/engines/qwenParams.ts](main/helpers/engines/qwenParams.ts)
- [main/helpers/fileProcessor.ts](main/helpers/fileProcessor.ts)
- [main/helpers/ipcHandlers.ts](main/helpers/ipcHandlers.ts)
- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [renderer/components/resources/QwenModelSection.tsx](renderer/components/resources/QwenModelSection.tsx)
- [renderer/components/tasks/TaskGridList.tsx](renderer/components/tasks/TaskGridList.tsx)
- [renderer/components/tasks/TaskRowList.tsx](renderer/components/tasks/TaskRowList.tsx)
- [renderer/components/tasks/stageUtils.ts](renderer/components/tasks/stageUtils.ts)
- [renderer/pages/[locale]/tasks/[type].tsx](renderer/pages/[locale]/tasks/[type].tsx)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/tasks.json](renderer/public/locales/en/tasks.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/tasks.json](renderer/public/locales/zh/tasks.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [resources/WechatIMG428.png](resources/WechatIMG428.png)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)
- [types/provider.ts](types/provider.ts)
- [types/types.ts](types/types.ts)

</details>



## Purpose and Scope
This page defines the core codebase-specific terms, architectural concepts, runtime mechanisms, and domain-specific data structures used across the SmartSub (妙幕) desktop application. It provides exact code pointers, functional roles, and maps high-level concepts to underlying implementation entities.

---

## 1. Core Application & Architecture Frameworks

### SmartSub / 妙幕
* **Definition**: The root desktop application name and open-source project combining an end-to-end media localization pipeline (speech transcription, translation, proofreading, text-to-speech dubbing, and video composition) into a single Electron-based runtime [README.md:5-30]().
* **Code Pointers**: 
  * Main application entry and packaging: [README.md:1-32]()
  * Brand localization and string bundles: [renderer/public/locales/zh/common.json:194]()

Sources:
* [README.md:1-32]()
* [renderer/public/locales/zh/common.json:194-194]()

### Nextron
* **Definition**: The hybrid desktop framework uniting Next.js (for the renderer process user interface) and Electron (for the Node.js main process, window management, and native integration).
* **Code Pointers**:
  * Renderer routing layout: [renderer/pages/[locale]/tasks/[type].tsx:1-10]()
  * Main background bootstrap configuration.

Sources:
* [README.md:29-30]()
* [renderer/pages/[locale]/tasks/[type].tsx:1-10]()

### media:// Protocol
* **Definition**: A custom registered Electron protocol handler used by the main process to securely stream local media files (videos, audio tracks) into the renderer's video players and waveform components without breaching local file-access restrictions.
* **Code Pointers**:
  * Main process bootstrap and protocol registration.

Sources:
* [README.md:29-31]()

### storageRoot
* **Definition**: The centralized base directory path configured on the user's machine where local Whisper models, Python runtimes, downloaded dependencies, and project caches are persisted.
* **Code Pointers**:
  * Store manager and path resolution logic.

Sources:
* [README.md:94-98]()

---

## 2. Task Models & Execution Pipeline

### Work Item / TaskProject
* **Definition**: A structured JSON representation of an active user job containing task type metadata, input files, active configuration snapshots, and step progress.
* **Code Pointers**:
  * Task persistence hooks and save keys: [renderer/pages/[locale]/tasks/[type].tsx:72-76]()
  * Pipeline work item validation: [main/helpers/ipcHandlers.ts:33-35]()

Sources:
* [renderer/pages/[locale]/tasks/[type].tsx:72-76]()
* [main/helpers/ipcHandlers.ts:33-35]()

### Stage
* **Definition**: An individual, sequential processing step within the overarching file processing pipeline (e.g., audio extraction, transcription, AI refinement, translation, export, dubbing, and composition).
* **Code Pointers**:
  * Pipeline stage orchestrator: [main/helpers/fileProcessor.ts:33-47]()

Sources:
* [main/helpers/fileProcessor.ts:33-47]()

### Gate
* **Definition**: A synchronization checkpoint in the task execution machine that pauses execution to wait for explicit human review and confirmation before advancing to subsequent stages (such as subtitle proofreading or dub audition).
* **Code Pointers**:
  * Gate docking logic: [main/helpers/fileProcessor.ts:49-53]()
  * Gate release operations: [renderer/pages/[locale]/tasks/[type].tsx:49-50]()

Sources:
* [main/helpers/fileProcessor.ts:49-53]()
* [renderer/pages/[locale]/tasks/[type].tsx:49-50]()

### Compose Stage
* **Definition**: The final assembly stage of the pipeline responsible for executing FFmpeg wrappers to burn-in hard subtitles or mux soft subtitle tracks and replace audio streams with synthesized TTS voice tracks.
* **Code Pointers**:
  * Compose stage execution: [main/helpers/fileProcessor.ts:47-47]()

Sources:
* [main/helpers/fileProcessor.ts:47-47]()

---

## Natural Language to Code Mapping: Pipeline Execution

The following diagram illustrates how natural-language task goals map to concrete execution functions and gates in the main process codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Video Localization Task"] --> B["Subtitle Generation"]
        B --> C["Human Subtitle Review Gate"]
        C --> D["AI Translation & Refinement"]
        D --> E["Video Composition & Burn-in"]
    end

    subgraph "Code Entity Space"
        A --> F["TaskPage component\n[renderer/pages/[locale]/tasks/[type].tsx:104]()"]
        F --> G["processFileImpl\n[main/helpers/fileProcessor.ts:230]()"]
        G --> H["routeTranscription\n[main/helpers/fileProcessor.ts:95]()"]
        H --> I["shouldDockAtSubtitleGate\n[main/helpers/fileProcessor.ts:49]()"]
        I --> J["translateSubtitle\n[main/helpers/fileProcessor.ts:141]()"]
        J --> K["runComposeStage\n[main/helpers/fileProcessor.ts:47]()"]
    end
```
Sources:
* [renderer/pages/[locale]/tasks/[type].tsx:104-110]()
* [main/helpers/fileProcessor.ts:47-95]()
* [main/helpers/fileProcessor.ts:141-230]()

---

## 3. Transcription, Segmentation, and Audio Processing

### VAD (Voice Activity Detection)
* **Definition**: A signal-processing mechanism used to detect speech boundaries, separate silent gaps from active speech chunks, and prevent hallucination loops in ASR models.
* **Code Pointers**:
  * VAD settings and configuration builders: [scripts/test-engine-units.ts:18-18]()
  * Sherpa VAD config: [scripts/test-engine-units.ts:122-123]()

Sources:
* [scripts/test-engine-units.ts:18-18]()
* [scripts/test-engine-units.ts:122-123]()

### TokenTriple
* **Definition**: A data tuple structure (`[start, end, text]`) representing word-level or token-level boundary timestamps generated during ASR decoding.
* **Code Pointers**:
  * Token triple conversion and segmentation helpers: [scripts/test-engine-units.ts:154-168]()

Sources:
* [scripts/test-engine-units.ts:154-168]()

### ITN (Inverse Text Normalization)
* **Definition**: Text normalization rules applied to convert spoken number words, symbols, and dates into standard written forms (e.g., converting "twenty twenty four" into "2024").

Sources:
* [README.md:56-62]()

### Diarization
* **Definition**: Speaker clustering and segmentation process that identifies "who spoke when" across multi-speaker audio tracks, aligning speaker IDs to subtitle cues.
* **Code Pointers**:
  * Speaker diarization stage execution: [main/helpers/fileProcessor.ts:61-61]()
  * Diarization support check: [main/helpers/fileProcessor.ts:64-64]()

Sources:
* [main/helpers/fileProcessor.ts:61-67]()

### Toolbox Queue
* **Definition**: A collection of utilities integrated into the toolbox view for embedded subtitle extraction, format conversion, timeline synchronization, and media compression.
* **Code Pointers**:
  * Embedded subtitle extraction: [main/helpers/fileProcessor.ts:10-12]()

Sources:
* [main/helpers/fileProcessor.ts:10-12]()
* [renderer/public/locales/zh/common.json:16-16]()

---

## Natural Language to Code Mapping: Transcription & Segmentation

The following diagram maps high-level acoustic terms to the underlying segmentation and timing functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["Raw Audio Stream"] --> L2["Voice Activity Detection (VAD)"]
        L2 --> L3["Token Alignment & TokenTriples"]
        L3 --> L4["Subtitle Cue Grouping"]
    end

    subgraph "Code Entity Space"
        L1 --> C1["extractAudioFromVideo\n[main/helpers/fileProcessor.ts:9]()"]
        C1 --> C2["getVadSettings / buildVadConfig\n[scripts/test-engine-units.ts:18]()"]
        C2 --> C3["tokensToTriples\n[scripts/test-engine-units.ts:154]()"]
        C3 --> C4["groupTokenCues\n[scripts/test-engine-units.ts:156]()"]
    end
```
Sources:
* [main/helpers/fileProcessor.ts:9-12]()
* [scripts/test-engine-units.ts:18-18]()
* [scripts/test-engine-units.ts:154-156]()

---

## 4. Translation and Proofreading Mechanisms

### Proofread Sidecar
* **Definition**: A persistent sidecar data file linked to a media or task item that stores granular proofreading rows, speaker rosters, undo/redo history, and review edits separate from the raw exported subtitle files.
* **Code Pointers**:
  * Proofread file reading and updating: [main/helpers/fileProcessor.ts:35-37]()
  * IPC proofread data handlers: [main/helpers/ipcHandlers.ts:19-22]()

Sources:
* [main/helpers/fileProcessor.ts:35-37]()
* [main/helpers/ipcHandlers.ts:19-22]()

### Echo Anchoring
* **Definition**: A translation prompt and validation design pattern where LLM providers are instructed to return a structured JSON object containing both the verbatim source echo (`src`) and the target translation (`tr`) to prevent sliding, hallucination, or cue merging.
* **Code Pointers**:
  * Prompt echo anchoring verification: [types/provider.ts:244-246]()
  * Default system prompt structure: [types/provider.ts:210-241]()

Sources:
* [types/provider.ts:210-246]()

### Spot Repair
* **Definition**: Error-handling and retry logic that tracks individual translation line failures (`translationFailures`) and re-translates uncompleted or erroneous segments without discarding successful batch results.
* **Code Pointers**:
  * Translation failure logging and tracking: [main/helpers/fileProcessor.ts:193-200]()

Sources:
* [main/helpers/fileProcessor.ts:193-200]()

### Fallback Chain
* **Definition**: An automatic provider redundancy sequence where an active translation or ASR instance, upon encountering rate limits or failures, falls through to pre-configured backup provider IDs of the same type.
* **Code Pointers**:
  * Provider fallback configuration: [types/provider.ts:38-39]()
  * Translate parameter dispatch: [main/helpers/fileProcessor.ts:145-179]()

Sources:
* [types/provider.ts:38-39]()
* [main/helpers/fileProcessor.ts:145-179]()

### Glossary Resolution
* **Definition**: The dynamic injection and matching of domain-specific terminology glossaries into system prompt placeholders (`${glossary}`) prior to dispatching translation requests to AI providers.
* **Code Pointers**:
  * Historical prompt templates with glossary variables: [types/provider.ts:191-194]()
  * Default prompt template expansion: [types/provider.ts:221-221]()

Sources:
* [types/provider.ts:191-221]()

---

## 5. Engines, Runtimes, and Hardware Acceleration

### Sherpa-onnx
* **Definition**: An open-source speech recognition and text-to-speech engine family utilized for offline transcription (FunASR, Qwen3-ASR, FireRedASR, Parakeet) and local TTS generation.
* **Code Pointers**:
  * Sherpa engine identifier checks: [scripts/test-engine-units.ts:174-174]()
  * Recognizer configuration builders: [scripts/test-engine-units.ts:123-128]()

Sources:
* [scripts/test-engine-units.ts:123-128]()
* [scripts/test-engine-units.ts:174-174]()

### Parked Runtime
* **Definition**: A runtime process management state where previous Python environment slots are held or swapped out during dynamic engine variant switching (e.g., switching between CPU and CUDA environments).
* **Code Pointers**:
  * Runtime parking and slot disposal planning: [scripts/test-engine-units.ts:33-36]()

Sources:
* [scripts/test-engine-units.ts:33-36]()

### Protocol Version
* **Definition**: A version compatibility contract regulating communication between the Electron main process and embedded Python engine workers, checked during installation and startup gatekeeping.
* **Code Pointers**:
  * Protocol support and version limits: [scripts/test-engine-units.ts:28-31]()

Sources:
* [scripts/test-engine-units.ts:28-31]()

### CoreML mlmodelc
* **Definition**: Apple's compiled model format for Neural Engine and GPU acceleration on macOS, requiring a one-time compilation phase upon first execution.
* **Code Pointers**:
  * First-run compilation UI hint constants: [renderer/public/locales/zh/common.json:191-192]()

Sources:
* [renderer/public/locales/zh/common.json:191-192]()

### Outcome Presets
* **Definition**: Configuration mapping that resolves effective user settings into final display and subtitle generation outcomes (such as bilingual formatting or formatting options).
* **Code Pointers**:
  * Outcome resolution helpers: [scripts/test-engine-units.ts:170-176]()

Sources:
* [scripts/test-engine-units.ts:170-176]()

### Voice Clone
* **Definition**: Zero-shot voice cloning capabilities leveraging reference audio transcription cascades (via ZipVoice, ElevenLabs, or Volcano Engine) to replicate speaker timbres for TTS dubbing.
* **Code Pointers**:
  * Voice clone workflow integration and descriptions.

Sources:
* [README.md:81-81]()

---
*Sources:*
* [README.md]()
* [scripts/test-engine-units.ts]()
* [main/helpers/fileProcessor.ts]()
* [types/provider.ts]()
* [main/helpers/ipcHandlers.ts]()
* [renderer/public/locales/zh/common.json]()