<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 6 Video Generation · fetched 2026-11-12 -->

# Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- README_JA.md
- components/StageScript/index.tsx
- images/qrcode.jpg
- services/geminiService.ts

</details>



**Purpose**: This page documents the video generation system in BigBanana AI Director, covering the core workflow, model routing, API integration patterns, and storage mechanisms. For detailed information about synchronous vs asynchronous workflows, see [Veo vs Sora: Sync vs Async](#6.1). For aspect ratio and duration constraints, see [Aspect Ratios & Duration](#6.2). For video storage implementation details, see [Base64 Video Storage](#6.3).

---

## Overview

Video generation in BigBanana follows a **keyframe interpolation** approach: the system generates precise start and end frame images, then uses video models to create smooth motion between them. This differs from traditional text-to-video generation by providing precise visual control over the beginning and ending states of each shot.

The system supports two primary video generation APIs with fundamentally different workflows:
- **Veo models** (Google): Synchronous generation via chat completion endpoint
- **Sora-2 models** (OpenAI): Asynchronous generation via dedicated videos endpoint with polling

**Sources**: [services/geminiService.ts:1294-1469](), [README.md:83-87]()

---

## Video Generation Entry Point

All video generation requests flow through the `generateVideo` function in `geminiService`, which acts as a unified interface that abstracts provider-specific implementation details.

### Function Signature

```typescript
generateVideo(
  prompt: string,
  referenceImageUrl: string | null,
  startImageUrl?: string,
  endImageUrl?: string,
  aspectRatio: AspectRatio = '16:9',
  videoDuration: VideoDuration = '5s',
  modelId?: string,
  onRenderLogCallback?: (log: any) => void
): Promise<string>
```

**Key Parameters**:
- `prompt`: Text description of desired motion/action
- `referenceImageUrl`: Optional scene/environment reference image
- `startImageUrl`: Start frame (required for keyframe interpolation)
- `endImageUrl`: Optional end frame (if provided, enables dual-keyframe mode)
- `aspectRatio`: Video dimensions - '16:9', '9:16', or '1:1'
- `videoDuration`: Length - '5s' or '10s' (model-dependent)
- `modelId`: Override default active video model
- `onRenderLogCallback`: Callback for usage tracking

**Sources**: [services/geminiService.ts:1294-1315]()

---

## Video Generation Workflow

```mermaid
graph TB
    UI["StageDirector UI<br/>(Shot Component)"]
    GenerateVideo["generateVideo()<br/>services/geminiService.ts"]
    CheckKey["checkApiKey('video')<br/>3-tier resolution"]
    ResolveModel["resolveModel('video')<br/>Get active video model"]
    
    RouteDecision{"Model Provider?"}
    
    VeoPath["Veo Models<br/>(veo_3_1_*)"]
    SoraPath["Sora Models<br/>(sora-2*)"]
    
    VeoAPI["POST /v1/chat/completions<br/>Synchronous API"]
    SoraAPI["POST /v1/videos<br/>Asynchronous API"]
    SoraPoll["pollVideoStatus()<br/>Polling loop"]
    
    RetryLogic["retryOperation()<br/>Exponential backoff"]
    
    Base64Result["Base64 video string"]
    UpdateShot["Update Shot.videoIntervals[]<br/>with videoData"]
    RenderLog["addRenderLogWithTokens()<br/>Usage tracking"]
    
    UI --> GenerateVideo
    GenerateVideo --> CheckKey
    GenerateVideo --> ResolveModel
    GenerateVideo --> RouteDecision
    
    RouteDecision -->|"startsWith('veo')"| VeoPath
    RouteDecision -->|"startsWith('sora')"| SoraPath
    
    VeoPath --> RetryLogic
    RetryLogic --> VeoAPI
    VeoAPI -->|"Response.video_url"| Base64Result
    
    SoraPath --> RetryLogic
    RetryLogic --> SoraAPI
    SoraAPI -->|"video_id"| SoraPoll
    SoraPoll -->|"status=completed"| Base64Result
    
    Base64Result --> UpdateShot
    Base64Result --> RenderLog
```

**Model Routing Logic**:

The system determines which API workflow to use based on the model ID string prefix:
- Models starting with `"veo"` → Synchronous chat completion workflow
- Models starting with `"sora"` → Asynchronous videos API workflow

**Sources**: [services/geminiService.ts:1316-1469]()

---

## Veo Video Generation (Synchronous)

Veo models use the standard chat completion API endpoint with video-specific parameters embedded in the message structure.

### Request Structure

```typescript
// Model name format
const veoModelName = getVeoModelName(hasReferenceImage, aspectRatio);
// Examples:
// - veo_3_1_i2v_s_fast_fl_landscape (image-to-video with reference, landscape)
// - veo_3_1_t2v_fast_portrait (text-to-video, portrait)

// Request body
{
  model: veoModelName,
  messages: [{
    role: "user",
    content: [
      { type: "text", text: prompt },
      { type: "image_url", image_url: { url: startImageDataUrl } },
      { type: "image_url", image_url: { url: referenceImageDataUrl } }  // optional
    ]
  }],
  temperature: 0.7,
  video_duration: "5s"  // or "10s"
}
```

The response contains the generated video directly in the `video_url` field as a base64-encoded MP4 or video URL.

**Model Name Resolution**:

The `getVeoModelName` function selects the appropriate Veo variant based on two factors:

| Has Reference Image | Aspect Ratio | Model Name |
|---------------------|--------------|------------|
| Yes | 9:16 | `veo_3_1_i2v_s_fast_fl_portrait` |
| Yes | 16:9 or 1:1 | `veo_3_1_i2v_s_fast_fl_landscape` |
| No | 9:16 | `veo_3_1_t2v_fast_portrait` |
| No | 16:9 or 1:1 | `veo_3_1_t2v_fast_landscape` |

**Sources**: [services/geminiService.ts:1317-1395](), [services/geminiService.ts:138-147]()

---

## Sora Video Generation (Asynchronous)

Sora models use a dedicated videos API with a create-then-poll pattern for handling long-running video generation tasks.

### Phase 1: Video Creation Request

```typescript
// Initial request
POST /v1/videos
{
  model: "sora-2",
  prompt: promptText,
  size: getSoraVideoSize(aspectRatio),  // e.g., "1280x720", "720x1280", "720x720"
  duration: videoDuration,  // "5s" or "10s"
  image: startImageBase64  // base64-encoded start frame
}

// Response
{
  id: "video_abc123",
  status: "processing",
  created_at: 1234567890
}
```

**Size Resolution**:

The `getSoraVideoSize` function maps aspect ratios to pixel dimensions:

| Aspect Ratio | Video Size |
|--------------|------------|
| 16:9 | 1280x720 |
| 9:16 | 720x1280 |
| 1:1 | 720x720 |

**Sources**: [services/geminiService.ts:1396-1429](), [services/geminiService.ts:152-159]()

### Phase 2: Status Polling

```mermaid
graph TB
    CreateVideo["POST /v1/videos<br/>Returns video_id"]
    PollStart["pollVideoStatus()<br/>Start polling loop"]
    
    WaitDelay["await sleep(5000)<br/>5-second interval"]
    GetStatus["GET /v1/videos/{video_id}"]
    
    CheckStatus{"Response<br/>status?"}
    
    Processing["status: 'processing'<br/>Continue polling"]
    Completed["status: 'completed'<br/>video_url available"]
    Failed["status: 'failed'<br/>Throw error"]
    
    MaxRetries{"Exceeded<br/>120 polls?"}
    TimeoutError["Throw 'Video generation<br/>timeout' error"]
    
    ReturnVideo["Return video_url<br/>(base64 or URL)"]
    
    CreateVideo --> PollStart
    PollStart --> WaitDelay
    WaitDelay --> GetStatus
    GetStatus --> CheckStatus
    
    CheckStatus -->|"processing"| Processing
    CheckStatus -->|"completed"| Completed
    CheckStatus -->|"failed"| Failed
    
    Processing --> MaxRetries
    MaxRetries -->|"No"| WaitDelay
    MaxRetries -->|"Yes"| TimeoutError
    
    Completed --> ReturnVideo
    Failed --> TimeoutError
```

**Polling Configuration**:
- **Interval**: 5 seconds between polls
- **Max Attempts**: 120 polls (10 minutes total wait time)
- **Timeout Behavior**: Throws error if status remains "processing" after max attempts

**Sources**: [services/geminiService.ts:1430-1469]()

---

## Video Duration and Aspect Ratio Constraints

Different video models support different combinations of duration and aspect ratio:

### Veo Models

| Feature | Support |
|---------|---------|
| Duration | 5s, 10s |
| Aspect Ratios | 16:9, 9:16, 1:1 (limited) |
| Max Resolution | 1280x720 (landscape), 720x1280 (portrait) |
| Generation Mode | Synchronous (instant response) |

### Sora-2 Models

| Feature | Support |
|---------|---------|
| Duration | 5s, 10s |
| Aspect Ratios | 16:9, 9:16, 1:1 |
| Max Resolution | 1280x720 (landscape), 720x1280 (portrait), 720x720 (square) |
| Generation Mode | Asynchronous (polling required) |

**Note**: Aspect ratio configuration is set at the project level in Phase 01 (Script & Storyboard) and applies uniformly to all shots in the project. Individual shots cannot have different aspect ratios.

**Sources**: [services/geminiService.ts:138-159](), [types/index.ts:60-61]()

---

## Code-to-Concept Mapping

```mermaid
graph LR
    subgraph "User Interface Layer"
        ShotCard["ShotCard component<br/>components/StageDirector"]
        GenerateButton["'Generate Video' button"]
    end
    
    subgraph "Service Layer (geminiService.ts)"
        GenerateVideoFn["generateVideo(prompt, refs, start, end, aspect, duration)"]
        CheckApiFn["checkApiKey('video', modelId)"]
        ResolveModelFn["resolveModel('video', modelId)"]
        GetVeoNameFn["getVeoModelName(hasRef, aspect)"]
        GetSoraSizeFn["getSoraVideoSize(aspect)"]
        RetryOpFn["retryOperation(operation, 3, 2000)"]
        PollStatusFn["pollVideoStatus(videoId, apiKey, apiBase)"]
    end
    
    subgraph "Model Registry (modelRegistry.ts)"
        GetActiveVideoModelFn["getActiveVideoModel()"]
        GetApiKeyForModelFn["getApiKeyForModel(modelId)"]
        GetApiBaseUrlFn["getApiBaseUrlForModel(modelId)"]
    end
    
    subgraph "External APIs"
        VeoEndpoint["/v1/chat/completions<br/>Veo synchronous API"]
        SoraCreateEndpoint["/v1/videos<br/>Sora create API"]
        SoraGetEndpoint["/v1/videos/{id}<br/>Sora status API"]
    end
    
    subgraph "Data Storage"
        VideoInterval["Shot.videoIntervals[]<br/>Array of VideoInterval"]
        VideoIntervalType["VideoInterval: {id, startTime,<br/>endTime, videoData (base64)}"]
    end
    
    GenerateButton --> GenerateVideoFn
    
    GenerateVideoFn --> CheckApiFn
    GenerateVideoFn --> ResolveModelFn
    
    CheckApiFn --> GetApiKeyForModelFn
    ResolveModelFn --> GetActiveVideoModelFn
    
    GenerateVideoFn -->|"if modelId.startsWith('veo')"| GetVeoNameFn
    GenerateVideoFn -->|"if modelId.startsWith('sora')"| GetSoraSizeFn
    
    GetVeoNameFn --> RetryOpFn
    RetryOpFn --> VeoEndpoint
    
    GetSoraSizeFn --> RetryOpFn
    RetryOpFn --> SoraCreateEndpoint
    SoraCreateEndpoint --> PollStatusFn
    PollStatusFn --> SoraGetEndpoint
    
    VeoEndpoint -->|"base64 video"| VideoInterval
    SoraGetEndpoint -->|"base64 video"| VideoInterval
    
    VideoInterval --> VideoIntervalType
```

**Sources**: [services/geminiService.ts:1294-1469](), [services/modelRegistry.ts:1-200](), [types/index.ts:43-49]()

---

## Error Handling and Retry Logic

All video generation API calls are wrapped in `retryOperation` for resilience:

### Retry Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| Max Retries | 3 | Total attempts including initial request |
| Base Delay | 2000ms | Initial delay between retries |
| Backoff Strategy | Exponential | Delay doubles each retry (2s → 4s → 8s) |

### Retryable Errors

- **429 Rate Limit**: API quota exceeded, automatic retry
- **5xx Server Errors**: Temporary server issues
- **Network Timeouts**: Connection failures (ETIMEDOUT, ECONNRESET)
- **504 Gateway Timeout**: Proxy/load balancer issues

### Non-Retryable Errors

- **400 Bad Request**: Invalid parameters (logged and thrown immediately)
- **401 Unauthorized**: Invalid API key (triggers API key configuration modal)
- **Content Safety Violations**: Prompt blocked by moderation filters

**Error Propagation**: After all retries are exhausted, the error is logged to `renderLogs` with status `'failed'` and re-thrown to the UI for user notification.

**Sources**: [services/geminiService.ts:218-252](), [services/geminiService.ts:1450-1469]()

---

## Video Storage Format

Generated videos are stored as **base64-encoded strings** directly in the `VideoInterval.videoData` field. This eliminates dependencies on external file systems or cloud storage.

### Storage Structure

```typescript
// VideoInterval type
interface VideoInterval {
  id: string;
  startTime: number;      // Start timestamp in seconds
  endTime: number;        // End timestamp in seconds
  videoData: string;      // Base64-encoded MP4 video
  status: 'pending' | 'generating' | 'generated' | 'failed';
  prompt?: string;
  error?: string;
}

// Example storage in Shot
shot.videoIntervals.push({
  id: generateId(),
  startTime: 0,
  endTime: 5,
  videoData: "data:video/mp4;base64,AAAAIGZ0eXBpc29tAAACAGlzb21pc28y...",
  status: 'generated'
});
```

### Storage Trade-offs

**Advantages**:
- No external dependencies (no S3, CDN, or file system)
- Offline operation capability
- Simplified export (all data in IndexedDB)
- No broken links or expired URLs

**Disadvantages**:
- Large IndexedDB size (5-10s video ≈ 5-15 MB base64)
- Memory pressure when loading multiple projects
- Slower JSON serialization during save operations

For detailed migration history and size optimization strategies, see [Base64 Video Storage](#6.3).

**Sources**: [types/index.ts:43-49](), [services/geminiService.ts:1460-1469]()

---

## Integration with Director Workbench

Video generation is triggered from the Phase 03: Director Workbench interface, specifically from the `ShotCard` component's video generation controls.

### Typical User Flow

1. **User generates keyframes** (start/end images) for a shot using `generateImage`
2. **User reviews keyframes** to ensure visual consistency with assets
3. **User clicks "Generate Video"** button on `ShotCard`
4. **System calls `generateVideo`** with keyframe images as input
5. **UI shows progress indicator** (synchronous: spinner; asynchronous: polling message)
6. **Generated video** is stored in `shot.videoIntervals[]` and displayed inline
7. **Video preview** plays in timeline view in Phase 04: Export

**Concurrent Generation**: Users can generate videos for multiple shots simultaneously. Each request is tracked independently via `status` field in `VideoInterval`.

**Sources**: [components/StageDirector/index.tsx:1-800](), [components/StageDirector/ShotCard.tsx:1-600]()

---

## Render Logging and Usage Tracking

All video generation operations are logged via `addRenderLogWithTokens` callback for cost tracking and debugging:

### Logged Information

| Field | Description |
|-------|-------------|
| `type` | `'video-generation'` |
| `resourceId` | Unique ID for this generation request |
| `resourceName` | Shot ID + interval description |
| `status` | `'success'` or `'failed'` |
| `model` | Model ID used (e.g., `veo_3_1_i2v_s_fast_fl_landscape`) |
| `prompt` | Truncated motion prompt (first 200 chars) |
| `duration` | Wall-clock time in milliseconds |
| `error` | Error message (if failed) |

These logs are stored in `ProjectState.renderLogs[]` and displayed in the Render Log panel for cost analysis and troubleshooting.

**Sources**: [services/geminiService.ts:1450-1469](), [services/renderLogService.ts:1-100]()

---

## Summary

The video generation system provides a **unified interface** (`generateVideo`) that abstracts two fundamentally different API workflows:

- **Veo models**: Synchronous, chat completion-based, instant results
- **Sora models**: Asynchronous, dedicated videos API, polling required

The system automatically routes requests based on model ID prefix, handles retries with exponential backoff, and stores results as base64-encoded videos in IndexedDB for offline capability. All operations are logged for usage tracking and debugging.

For implementation details on specific aspects:
- Sync vs async workflow internals → [6.1 Veo vs Sora: Sync vs Async](#6.1)
- Aspect ratio/duration constraints → [6.2 Aspect Ratios & Duration](#6.2)  
- Base64 storage rationale → [6.3 Base64 Video Storage](#6.3)

**Sources**: [services/geminiService.ts:1294-1469]()

---

