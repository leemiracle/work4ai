<!-- source: DeepWiki mcp.deepwiki.com · repo YILS-LIN/short-video-factory · page 3 Video Generation Pipeline · fetched 2026-11-17 -->

# Video Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [electron/lib/tools.ts](electron/lib/tools.ts)
- [images/ScreenShot.png](images/ScreenShot.png)
- [src/views/Home/index.vue](src/views/Home/index.vue)

</details>



## Purpose and Scope

The Video Generation Pipeline is the core workflow that transforms a text prompt into a complete rendered video through four sequential stages: text generation, speech synthesis, asset selection, and video rendering. This document provides a comprehensive overview of how these stages are orchestrated, how status transitions are managed, and how errors are handled throughout the pipeline.

For details on specific stages, see:
- Pipeline orchestration and coordination: [Pipeline Overview and Orchestration](#3.1)
- Text generation stage: [LLM Text Generation](#3.2)
- Speech synthesis stage: [Speech Synthesis Integration](#3.3)
- Asset selection stage: [Video Asset Management](#3.4)
- Final rendering stage: [Video Rendering Process](#3.5)

For information on the underlying FFmpeg and TTS infrastructure, see [Core Infrastructure](#4).

---

## Pipeline Architecture

The video generation pipeline is implemented as a coordinated sequence of operations managed by the `Home` view component. Each stage is handled by a specialized component that can be invoked independently or as part of the automated pipeline flow.

### Pipeline Stages and Components

| Stage | Component | Primary Function | IPC Channels Used |
|-------|-----------|------------------|-------------------|
| **Stage 1: Text Generation** | `TextGenerate` | Generate script from user prompt via LLM API | None (direct API call from renderer) |
| **Stage 2: Speech Synthesis** | `TtsControl` | Convert script to audio and subtitle files | `edge-tts-synthesize-to-file` |
| **Stage 3: Asset Selection** | `VideoManage` | Select and segment video clips to match audio duration | `list-files-from-folder` |
| **Stage 4: Video Rendering** | `VideoRender` | Combine all assets into final video output | `render-video`, `cancel-render-video` |

**Pipeline Orchestration Flow**

```mermaid
graph TB
    User["User Action<br/>(handleRenderVideo)"]
    
    subgraph "Home View Orchestrator"
        Validation["Validate Configuration<br/>outputFileName, outputPath, outputSize"]
        BgmSelect["Random BGM Selection<br/>listFilesFromFolder"]
        
        Stage1["Stage 1: GenerateText<br/>TextGenerateInstance.handleGenerate()"]
        Stage2["Stage 2: SynthesizedSpeech<br/>TtsControlInstance.synthesizedSpeechToFile()"]
        Stage3["Stage 3: SegmentVideo<br/>VideoManageInstance.getVideoSegments()"]
        Stage4["Stage 4: Rendering<br/>window.electron.renderVideo()"]
        
        Complete["Status: Completed<br/>toast.success()"]
        Failed["Status: Failed<br/>toast.error()"]
        
        AutoBatch{"autoBatch<br/>enabled?"}
        ClearText["clearOutputText()"]
    end
    
    User --> Validation
    Validation --> BgmSelect
    BgmSelect --> Stage1
    
    Stage1 -->|"text: string"| Stage2
    Stage2 -->|"ttsResult: {duration, path}"| Stage3
    Stage3 -->|"videoSegments: {videoFiles, timeRanges}"| Stage4
    
    Stage4 --> Complete
    Stage1 -.->|"error"| Failed
    Stage2 -.->|"error"| Failed
    Stage3 -.->|"error"| Failed
    Stage4 -.->|"error"| Failed
    
    Complete --> AutoBatch
    AutoBatch -->|"Yes"| ClearText
    ClearText --> Stage1
    AutoBatch -->|"No"| User
    Failed --> User
```

Sources: [src/views/Home/index.vue:53-196]()

---

## Status Management with RenderStatus

The pipeline tracks its execution state using the `RenderStatus` enumeration, which enables UI updates, component disabling, and cancellation handling. The status flows linearly through the pipeline stages unless an error occurs or the user cancels the operation.

### RenderStatus Enumeration

| Status Value | Description | Active Component | Cancelable Via |
|--------------|-------------|------------------|----------------|
| `None` | Idle state, no operation in progress | - | - |
| `GenerateText` | Calling LLM API to generate script | `TextGenerate` | `handleStopGenerate()` |
| `SynthesizedSpeech` | Converting text to audio/subtitles | `TtsControl` | Not cancelable |
| `SegmentVideo` | Selecting and segmenting video clips | `VideoManage` | Not cancelable |
| `Rendering` | FFmpeg processing final video | FFmpeg Module | `cancel-render-video` IPC |
| `Completed` | Pipeline finished successfully | - | - |
| `Failed` | Pipeline encountered an error | - | - |

**Status Transition Diagram**

```mermaid
stateDiagram-v2
    [*] --> None
    
    None --> GenerateText: handleRenderVideo()
    GenerateText --> SynthesizedSpeech: text generated
    SynthesizedSpeech --> SegmentVideo: audio created
    SegmentVideo --> Rendering: segments selected
    Rendering --> Completed: video rendered
    
    GenerateText --> None: cancel/error
    SynthesizedSpeech --> Failed: error
    SegmentVideo --> Failed: error
    Rendering --> None: cancel
    Rendering --> Failed: error
    
    Completed --> None: reset
    Completed --> GenerateText: autoBatch
    Failed --> None: reset
```

The status is managed through `appStore.updateRenderStatus()` and is used to:
- Disable UI components during their active stage (via `disabled` prop)
- Display current operation to the user
- Enable proper cleanup during cancellation
- Trigger auto-batch loops

Sources: [src/views/Home/index.vue:106-194](), [@/store]()

---

## Sequential Execution Flow

The `handleRenderVideo()` method in the Home view implements the sequential pipeline execution. Each stage must complete successfully before the next stage begins, with status checks preventing race conditions if the user cancels mid-pipeline.

### Stage 1: Text Generation

```mermaid
graph LR
    Start["appStore.updateRenderStatus<br/>(RenderStatus.GenerateText)"]
    GetText["TextGenerateInstance.getCurrentOutputText()"]
    Generate["TextGenerateInstance.handleGenerate()"]
    CheckCancel{"renderStatus ==<br/>GenerateText?"}
    
    Start --> GetText
    GetText -->|"has text"| CheckCancel
    GetText -->|"no text"| Generate
    Generate --> CheckCancel
    CheckCancel -->|"Yes"| NextStage["Continue to Stage 2"]
    CheckCancel -->|"No"| Abort["Return early<br/>(user canceled)"]
```

The text generation stage attempts to reuse existing text in the output field. If no text exists, it triggers a new LLM API call. The generated script is passed to the next stage.

Sources: [src/views/Home/index.vue:105-109]()

### Stage 2: Speech Synthesis

```mermaid
graph LR
    CheckStatus{"renderStatus ==<br/>GenerateText?"}
    UpdateStatus["appStore.updateRenderStatus<br/>(RenderStatus.SynthesizedSpeech)"]
    Synthesize["TtsControlInstance.synthesizedSpeechToFile<br/>({text, withCaption: true})"]
    Validate["Validate ttsResult.duration"]
    
    CheckStatus -->|"No (canceled)"| Abort["Return early"]
    CheckStatus -->|"Yes"| UpdateStatus
    UpdateStatus --> Synthesize
    Synthesize --> Validate
    Validate -->|"undefined/0"| Error["Throw Error"]
    Validate -->|"valid"| NextStage["Continue to Stage 3"]
```

This stage checks that the previous stage wasn't canceled, then invokes TTS synthesis with caption generation enabled. The resulting `ttsResult` contains `{duration, path}` information needed for video segmentation.

Sources: [src/views/Home/index.vue:113-126]()

### Stage 3: Asset Selection

```mermaid
graph LR
    CheckStatus{"renderStatus ==<br/>SynthesizedSpeech?"}
    UpdateStatus["appStore.updateRenderStatus<br/>(RenderStatus.SegmentVideo)"]
    GetSegments["VideoManageInstance.getVideoSegments<br/>({duration: ttsResult.duration})"]
    Delay["Random delay<br/>1000-3000ms"]
    
    CheckStatus -->|"No (canceled)"| Abort["Return early"]
    CheckStatus -->|"Yes"| UpdateStatus
    UpdateStatus --> GetSegments
    GetSegments --> Delay
    Delay --> NextStage["Continue to Stage 4"]
```

The video segmentation stage uses the audio duration to determine how much video content is needed. The component returns `{videoFiles: string[], timeRanges: string[]}` describing which clips to use and their time ranges.

Sources: [src/views/Home/index.vue:129-137]()

### Stage 4: Video Rendering

```mermaid
graph LR
    CheckStatus{"renderStatus ==<br/>SegmentVideo?"}
    UpdateStatus["appStore.updateRenderStatus<br/>(RenderStatus.Rendering)"]
    Render["window.electron.renderVideo<br/>({videoSegments, audioFiles, outputSize, ...})"]
    Success["toast.success<br/>appStore.updateRenderStatus(Completed)"]
    
    CheckStatus -->|"No (canceled)"| Abort["Return early"]
    CheckStatus -->|"Yes"| UpdateStatus
    UpdateStatus --> Render
    Render --> Success
    Success --> CheckBatch{"appStore.autoBatch?"}
    CheckBatch -->|"Yes"| Clear["clearOutputText()<br/>restart pipeline"]
    CheckBatch -->|"No"| End["Pipeline complete"]
```

The final stage invokes the FFmpeg module via IPC to combine video segments, audio, BGM, and subtitles into the output file. On success, it checks the `autoBatch` flag to determine whether to restart the pipeline automatically.

Sources: [src/views/Home/index.vue:139-169]()

---

## Error Handling and Recovery

The pipeline implements comprehensive error handling with detailed error messages and recovery options. All errors are caught in a single try-catch block that wraps the entire pipeline execution.

### Error Display Pattern

```mermaid
graph TB
    CatchError["catch (error)"]
    CheckStatus{"renderStatus ==<br/>None?"}
    ExtractMessage["Extract error message:<br/>error?.error?.message ||<br/>error?.message || error"]
    
    CreateToast["toast.error({<br/>component: ActionToastEmbed<br/>})"]
    
    subgraph "ActionToastEmbed Component"
        Message["Display: t('features.render.errors.failed')"]
        Detail["Detail: errorMessage"]
        CopyButton["Copy Error Detail button"]
    end
    
    UpdateFailed["appStore.updateRenderStatus<br/>(RenderStatus.Failed)"]
    
    CatchError --> CheckStatus
    CheckStatus -->|"Yes (already canceled)"| Return["Return without toast"]
    CheckStatus -->|"No"| ExtractMessage
    ExtractMessage --> CreateToast
    CreateToast --> Message
    CreateToast --> Detail
    CreateToast --> CopyButton
    CreateToast --> UpdateFailed
```

The error handling pattern extracts error messages from multiple possible locations (`error.error.message`, `error.message`, or the error itself as a string) and displays them in a custom `ActionToastEmbed` component that allows users to copy error details for troubleshooting.

Sources: [src/views/Home/index.vue:170-195]()

### BGM Selection Error Handling

BGM selection has separate error handling that doesn't abort the pipeline:

```mermaid
graph LR
    GetBgmPath["appStore.renderConfig.bgmPath"]
    ListFiles["window.electron.listFilesFromFolder"]
    FilterMp3["filter .mp3 files"]
    RandomChoice["random.choice(bgmList)"]
    
    GetBgmPath -->|"path exists"| ListFiles
    GetBgmPath -->|"no path"| Continue["Continue with<br/>randomBgm = undefined"]
    ListFiles -->|"success"| FilterMp3
    ListFiles -->|"error"| ShowError["toast.error<br/>(bgmListFailed)"]
    FilterMp3 --> RandomChoice
    RandomChoice --> Continue
    ShowError --> Continue
```

If BGM selection fails, the error is logged and displayed, but the pipeline continues without background music rather than aborting entirely.

Sources: [src/views/Home/index.vue:67-102]()

---

## Cancellation Handling

The pipeline supports cancellation at different stages through the `handleCancelRender()` method, which dispatches to stage-specific cancellation handlers based on the current `renderStatus`.

### Cancellation Dispatch Logic

| Current Status | Cancellation Action | Implementation |
|----------------|---------------------|----------------|
| `GenerateText` | Stop LLM API request | `TextGenerateInstance.handleStopGenerate()` |
| `SynthesizedSpeech` | No action (non-cancelable) | No operation |
| `SegmentVideo` | No action (synchronous) | No operation |
| `Rendering` | Stop FFmpeg process | `window.ipcRenderer.send('cancel-render-video')` |
| Other | No action | No operation |

After dispatching the cancellation, the status is reset to `RenderStatus.None` and a cancellation notification is displayed via `toast.info()`.

Sources: [src/views/Home/index.vue:197-219]()

---

## Configuration Validation

Before starting the pipeline, the orchestrator validates critical configuration parameters to ensure all required inputs are present:

**Validation Checks**

```mermaid
graph TD
    Start["handleRenderVideo()"]
    
    CheckFileName{"outputFileName<br/>exists?"}
    CheckPath{"outputPath<br/>exists?"}
    CheckWidth{"outputSize.width<br/>exists?"}
    CheckHeight{"outputSize.height<br/>exists?"}
    
    Start --> CheckFileName
    CheckFileName -->|"No"| ErrFileName["toast.warning<br/>(outputFileNameRequired)<br/>return"]
    CheckFileName -->|"Yes"| CheckPath
    CheckPath -->|"No"| ErrPath["toast.warning<br/>(outputPathRequired)<br/>return"]
    CheckPath -->|"Yes"| CheckWidth
    CheckWidth -->|"No"| ErrSize["toast.warning<br/>(outputSizeRequired)<br/>return"]
    CheckWidth -->|"Yes"| CheckHeight
    CheckHeight -->|"No"| ErrSize
    CheckHeight -->|"Yes"| Continue["Continue pipeline"]
```

These validations prevent the pipeline from starting if essential parameters are missing, providing immediate feedback to the user rather than failing mid-execution.

Sources: [src/views/Home/index.vue:54-65]()

---

## Auto-Batch Processing

The auto-batch feature enables continuous video generation by automatically restarting the pipeline after each successful completion. This is controlled by the `appStore.autoBatch` boolean flag.

**Auto-Batch Flow**

```mermaid
sequenceDiagram
    participant User
    participant Home as "Home View"
    participant TextGen as "TextGenerate"
    participant Pipeline as "Pipeline Stages 2-4"
    participant Store as "appStore"
    
    User->>Store: Enable autoBatch
    User->>Home: Start pipeline
    
    loop Continuous Generation
        Home->>TextGen: Generate new text
        TextGen-->>Home: Return script
        Home->>Pipeline: Execute stages 2-4
        Pipeline-->>Home: Complete
        Home->>Store: Check autoBatch flag
        
        alt autoBatch enabled
            Home->>Home: toast.info("batchNext")
            Home->>TextGen: clearOutputText()
            Note over Home,TextGen: Start next iteration
        else autoBatch disabled
            Home->>User: Stop and show success
        end
    end
```

Each iteration generates fresh text content by clearing the previous output with `clearOutputText()`, ensuring variability in batch production. The loop continues indefinitely until:
- User disables `autoBatch` flag
- User cancels the operation
- An error occurs

Sources: [src/views/Home/index.vue:165-169]()

---

## Component References and Communication

The Home view maintains template refs to all component instances, enabling direct method invocation for pipeline coordination:

| Template Ref | Type | Methods Used |
|--------------|------|--------------|
| `TextGenerateInstance` | `TextGenerate` | `getCurrentOutputText()`, `handleGenerate()`, `handleStopGenerate()`, `clearOutputText()` |
| `VideoManageInstance` | `VideoManage` | `getVideoSegments({duration})` |
| `TtsControlInstance` | `TtsControl` | `synthesizedSpeechToFile({text, withCaption})` |

The `VideoRender` component doesn't require a ref because it emits events (`@render-video`, `@cancel-render`) that are handled directly by the orchestrator.

Sources: [src/views/Home/index.vue:50-52](), [src/views/Home/index.vue:9-26]()

---

