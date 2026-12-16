<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 5 File Processing Pipeline · fetched 2026-11-17 -->

# File Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/audioProcessor.ts](main/helpers/audioProcessor.ts)
- [main/helpers/builtinAudioChunking.ts](main/helpers/builtinAudioChunking.ts)
- [main/helpers/fileProcessor.ts](main/helpers/fileProcessor.ts)
- [main/helpers/fileUtils.ts](main/helpers/fileUtils.ts)
- [main/helpers/ipcHandlers.ts](main/helpers/ipcHandlers.ts)
- [main/helpers/subtitleTiming.ts](main/helpers/subtitleTiming.ts)
- [main/helpers/wavWindowEnergy.ts](main/helpers/wavWindowEnergy.ts)
- [renderer/components/tasks/TaskGridList.tsx](renderer/components/tasks/TaskGridList.tsx)
- [renderer/components/tasks/TaskRowList.tsx](renderer/components/tasks/TaskRowList.tsx)
- [renderer/components/tasks/stageUtils.ts](renderer/components/tasks/stageUtils.ts)
- [renderer/hooks/useIpcCommunication.tsx](renderer/hooks/useIpcCommunication.tsx)
- [renderer/pages/[locale]/tasks/[type].tsx](renderer/pages/[locale]/tasks/[type].tsx)
- [renderer/public/locales/en/tasks.json](renderer/public/locales/en/tasks.json)
- [renderer/public/locales/zh/tasks.json](renderer/public/locales/zh/tasks.json)
- [types/types.ts](types/types.ts)

</details>



## Purpose and Scope

The **File Processing Pipeline** orchestrates the end-to-end transformation of input media and subtitle files into polished deliverables across SmartSub (`妙幕`). Implemented primarily in `main/helpers/fileProcessor.ts`, it sequences stages such as audio extraction, transcription routing, subtitle refinement, manuscript matching, translation, speaker diarization, exporting, dubbing, and video composition [main/helpers/fileProcessor.ts:1-67]().

As a parent page, this document provides a high-level overview of the pipeline architecture, task stages, progress reporting, and error handling. For deep technical implementation details, consult the child pages:
- **Media Handling**: FFmpeg wrappers, audio extraction/chunking, format parsing/detection, embedded subtitle probing, and encoding detection. For details, see [Media Handling: FFmpeg, Audio Extraction and Formats](#5.1).
- **Subtitle Export and Deliverables**: Subtitle output configuration, deliverable path identity, export stages, and work item migration. For details, see [Subtitle Export and Deliverables](#5.2).
- **Dubbing and Video Composition Stages**: TTS synthesis, alignment/speed curves, ASS style burn-in, and compose configuration derivation. For details, see [Dubbing and Video Composition Stages](#5.3).

Sources:
- [main/helpers/fileProcessor.ts:1-67]()

---

## Pipeline Architecture and Stage Sequencing

The pipeline executes tasks via worker routines that inspect user configuration (`formData`) and file properties (`IFiles`) to determine active stages. The sequence is defined in stage utility modules (`renderer/components/tasks/stageUtils.ts`) and executed in the main process.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Concept"]
        A[""Audio Extraction & Transcription""]
        B[""Subtitle Translation & Refinement""]
        C[""Deliverable Export & Dubbing""]
    end

    subgraph CodeSpace["Code Entity Space"]
        D[""extractAudioFromVideo() / routeTranscription()""]
        E[""translateSubtitle() / runSubtitleRefineStage()""]
        F[""runSubtitleExportStage() / runDubStage() / runComposeStage()""]
    end

    A --> D
    B --> E
    C --> F
```
*Diagram 1: Natural Language to Code Entity Space mapping for pipeline stages.*

Sources:
- [renderer/components/tasks/stageUtils.ts:27-101]()
- [main/helpers/fileProcessor.ts:88-225]()

### Pipeline Execution Flow

When a user triggers a run from the renderer interface (`renderer/pages/[locale]/tasks/[type].tsx`), files flow through the pipeline stages sequentially. Each file status (`IFiles`) is tracked and reported back over IPC channels (`renderer/hooks/useIpcCommunication.tsx`).

```mermaid
flowchart TD
    Start[""processFileImpl()""] --> Ext[""extractAudioFromVideo [main/helpers/audioProcessor.ts:159]()""]
    Ext --> Trans[""routeTranscription [main/helpers/fileProcessor.ts:95]()""]
    Trans --> Refine{"AI Refine / Manuscript Match?"}
    Refine -->|Yes| RefineStage[""runSubtitleRefineStage() [main/helpers/fileProcessor.ts:39]()""]
    Refine -->|No| TransLate{"Translate Needed?"}
    RefineStage --> TransLate
    TransLate -->|Yes| TransStage[""translateSubtitle() [main/helpers/fileProcessor.ts:142]()""]
    TransLate -->|No| Diar{"Speaker Diarization?"}
    TransStage --> Diar
    Diar -->|Yes| DiarStage[""runSpeakerDiarizationStage() [main/helpers/fileProcessor.ts:61]()""]
    Diar -->|No| Export[""runSubtitleExportStage() [main/helpers/fileProcessor.ts:33]()""]
    DiarStage --> Export
    Export --> Dub{"Dubbing Enabled?"}
    Dub -->|Yes| DubStage[""runDubStage() [main/helpers/fileProcessor.ts:46]()""]
    Dub -->|No| Compose{"Compose Video?"}
    DubStage --> Compose
    Compose -->|Yes| ComposeStage[""runComposeStage() [main/helpers/fileProcessor.ts:47]()""]
    Compose -->|No| Finish[""Task Complete""]
    ComposeStage --> Finish
```
*Diagram 2: End-to-end stage execution sequence mapped to codebase entities.*

Sources:
- [main/helpers/fileProcessor.ts:33-67]()
- [main/helpers/audioProcessor.ts:159-178]()

---

## 5.1 Media Handling: FFmpeg, Audio Extraction and Formats

Input media processing relies heavily on external binaries (FFmpeg) wrapped via `fluent-ffmpeg` and custom native probing routines. The system identifies media and subtitle extensions (`MEDIA_EXTENSIONS`, `SUBTITLE_EXTENSIONS`), probes embedded subtitle streams (`probeEmbeddedSubtitles`), and extracts 16kHz mono PCM WAV audio (`extractAudio`) for Whisper and downstream engines.

For comprehensive details on FFmpeg wrappers, audio extraction chunking, subtitle format detection, and embedded stream probing, see [Media Handling: FFmpeg, Audio Extraction and Formats](#5.1).

Sources:
- [main/helpers/ipcHandlers.ts:43-102]()
- [main/helpers/audioProcessor.ts:54-209]()

---

## 5.2 Subtitle Export and Deliverables

Once transcription, refinement, and translation conclude, the pipeline enters the export phase. It manages output naming templates (`resolveSubtitleOutputFormats`), ensures sidecar persistence (`readProofreadDataFile`), and anchors checkpoints (`subtitleExportCheckpoint`) so that export retries never re-trigger expensive ASR or translation steps.

For full documentation on output configuration, deliverable path identity, export stages, and work item migration, see [Subtitle Export and Deliverables](#5.2).

Sources:
- [types/types.ts:89-130]()
- [main/helpers/fileProcessor.ts:33]()

---

## 5.3 Dubbing and Video Composition Stages

For advanced pipelines resulting in audio-visual deliverables, optional post-processing stages execute after translation. The **Dub stage** coordinates Text-to-Speech (TTS) synthesis, alignment, and speed curve adjustments. The **Compose stage** coordinates ASS subtitle style generation, subtitle burn-in or soft-muxing, and hardware-accelerated video encoding.

For detailed coverage of TTS providers, alignment curves, ASS styles, and compose configurations, see [Dubbing and Video Composition Stages](#5.3).

Sources:
- [main/helpers/fileProcessor.ts:46-47]()
- [renderer/public/locales/zh/tasks.json:86-107]()

---

## Task Integration, Progress Reporting and Error Handling

The pipeline reports progress and errors through IPC event emitters (`taskStatusChange`, `taskProgressChange`, `taskErrorChange`), which are synchronized with the UI using `useIpcCommunication` [renderer/hooks/useIpcCommunication.tsx:73-155]().

```typescript
function onError(event, file, key, error) {
  const errorMsg = error?.message || error?.toString() || '未知错误';
  logMessage(`${key} error: ${errorMsg}`, 'error');
  event.sender.send('taskStatusChange', file, key, 'error');
  event.sender.send('taskErrorChange', file, key, errorMsg);

  createMessageSender(event.sender).send('message', {
    type: 'error',
    message: errorMsg,
  });
}
```
*Code snippet: Task error handling and reporting structure [main/helpers/fileProcessor.ts:72-83]().*

Sources:
- [main/helpers/fileProcessor.ts:72-83]()
- [renderer/hooks/useIpcCommunication.tsx:73-155]()
- [types/types.ts:89-190]()

---

