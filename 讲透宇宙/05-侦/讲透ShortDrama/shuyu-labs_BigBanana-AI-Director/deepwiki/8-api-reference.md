<!-- source: DeepWiki mcp.deepwiki.com · repo shuyu-labs/BigBanana-AI-Director · page 8 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/StageScript/index.tsx
- services/geminiService.ts
- services/modelRegistry.ts
- types/model.ts

</details>



This section provides complete technical documentation for the core service APIs that power BigBanana AI Director. These services form the abstraction layer between UI components and external AI providers, handling AI generation, model configuration, and data persistence.

**Related Pages:**
- For architectural overview of how services integrate with the application, see [Technical Architecture](#4)
- For usage patterns in components, see [Development Guide](#7)
- For data structures passed to/from these APIs, see [Data Model](#2.2)

**Coverage:**
- [geminiService API](#8.1) - AI generation orchestration (chat, image, video)
- [modelRegistry API](#8.2) - Model configuration and provider management
- [storageService API](#8.3) - IndexedDB persistence operations

---

## Service Layer Architecture

The service layer follows a three-tier architecture where `geminiService` orchestrates AI operations, `modelRegistry` provides configuration state, and `storageService` handles persistence.

```mermaid
graph TB
    subgraph "UI Components"
        StageScript["StageScript"]
        StageAssets["StageAssets"]
        StageDirector["StageDirector"]
        ModelConfigModal["ModelConfigModal"]
    end
    
    subgraph "Service Layer APIs"
        geminiService["geminiService<br/>(services/geminiService.ts)"]
        modelRegistry["modelRegistry<br/>(services/modelRegistry.ts)"]
        storageService["storageService<br/>(services/storageService.ts)"]
        assetLibrary["assetLibraryService<br/>(services/assetLibraryService.ts)"]
        renderLog["renderLogService<br/>(services/renderLogService.ts)"]
    end
    
    subgraph "External Systems"
        ChatAPI["/v1/chat/completions<br/>OpenAI-compatible"]
        ImageAPI["/v1beta/models/:generateContent<br/>Gemini API"]
        VideoSync["/v1/chat/completions<br/>Veo (sync)"]
        VideoAsync["/v1/videos<br/>Sora (async)"]
    end
    
    subgraph "Storage"
        IndexedDB["IndexedDB<br/>projects store<br/>assetLibrary store"]
        LocalStorage["localStorage<br/>bigbanana_model_registry<br/>antsk_api_key"]
    end
    
    StageScript --> geminiService
    StageAssets --> geminiService
    StageDirector --> geminiService
    
    StageAssets --> assetLibrary
    StageDirector --> assetLibrary
    
    ModelConfigModal --> modelRegistry
    
    geminiService --> modelRegistry
    geminiService --> renderLog
    
    geminiService --> ChatAPI
    geminiService --> ImageAPI
    geminiService --> VideoSync
    geminiService --> VideoAsync
    
    storageService --> IndexedDB
    modelRegistry --> LocalStorage
    assetLibrary --> IndexedDB
    
    style geminiService fill:#166534
    style modelRegistry fill:#7c2d12
    style storageService fill:#1e3a8a
```

**Sources:** [services/geminiService.ts:1-2400](), [services/modelRegistry.ts:1-537](), High-Level System Architecture diagrams

---

## Service API Overview

| Service | Primary Functions | Responsibility |
|---------|------------------|----------------|
| **geminiService** | `parseScriptToData`<br/>`generateShotList`<br/>`generateImage`<br/>`generateVideo`<br/>`generateVisualPrompts` | Orchestrates all AI generation operations. Abstracts provider-specific APIs into unified interface. Handles retry logic and error classification. |
| **modelRegistry** | `getActiveModel`<br/>`setActiveModel`<br/>`registerModel`<br/>`getApiKeyForModel`<br/>`getProviders` | Manages model definitions, provider configurations, and API key resolution. Implements 3-tier key priority (model → provider → global). |
| **storageService** | `saveProjectToDB`<br/>`loadProjectFromDB`<br/>`exportIndexedDBData`<br/>`importIndexedDBData` | Handles all IndexedDB operations for project persistence, import/export, and data migration. |
| **assetLibraryService** | `createLibraryItemFromCharacter`<br/>`createLibraryItemFromScene`<br/>`applyLibraryItemToProject` | Manages reusable asset library stored separately from projects. Enables cross-project asset sharing. |
| **renderLogService** | `addRenderLogWithTokens`<br/>`getRenderLogs` | Tracks API usage, token consumption, and generation history for auditing and debugging. |

**Sources:** [services/geminiService.ts:1-50](), [services/modelRegistry.ts:1-50](), System Architecture Diagram 3

---

## API Call Flow: Script to Shot Generation

This diagram shows how a typical AI operation flows through the service layer, from UI trigger to external API and back.

```mermaid
sequenceDiagram
    participant UI as "StageScript Component"
    participant GS as "geminiService"
    participant MR as "modelRegistry"
    participant RL as "renderLogService"
    participant API as "External API<br/>/v1/chat/completions"
    
    UI->>GS: parseScriptToData(rawText, language, model)
    
    GS->>MR: resolveModel('chat', modelId)
    MR-->>GS: ModelDefinition
    
    GS->>MR: getApiKeyForModel(modelId)
    MR-->>GS: apiKey (3-tier resolution)
    
    GS->>MR: getApiBaseUrlForModel(modelId)
    MR-->>GS: baseUrl
    
    GS->>GS: chatCompletion(prompt, model, ...)
    GS->>GS: retryOperation(operation, maxRetries=3)
    
    loop Retry up to 3 times
        GS->>API: POST /v1/chat/completions
        alt Success
            API-->>GS: JSON response
        else Retryable Error (429, 5xx)
            API-->>GS: Error
            GS->>GS: Exponential backoff (2s, 4s, 8s)
        else Non-Retryable Error (400, 4xx)
            API-->>GS: Error
            GS->>RL: addRenderLogWithTokens(status: 'failed')
            GS-->>UI: throw Error
        end
    end
    
    GS->>GS: cleanJsonString(response)
    GS->>GS: Parse and validate ScriptData
    
    GS->>RL: addRenderLogWithTokens(status: 'success')
    GS-->>UI: ScriptData
```

**Sources:** [services/geminiService.ts:475-603](), [services/geminiService.ts:218-252](), [services/modelRegistry.ts:448-477]()

---

## Key Concepts

### 1. Model Resolution

The service layer uses a **3-tier API key resolution** system to determine which key to use for a given operation:

1. **Model-specific API Key** - Highest priority, set via `model.apiKey`
2. **Provider API Key** - Second priority, set via `provider.apiKey`
3. **Global API Key** - Fallback, stored in `localStorage` and `globalApiKey`

```mermaid
graph LR
    Request["API Request"] --> CheckModel["Check model.apiKey"]
    CheckModel -->|Found| UseModel["Use Model Key"]
    CheckModel -->|Not Found| CheckProvider["Check provider.apiKey"]
    CheckProvider -->|Found| UseProvider["Use Provider Key"]
    CheckProvider -->|Not Found| CheckGlobal["Check globalApiKey"]
    CheckGlobal -->|Found| UseGlobal["Use Global Key"]
    CheckGlobal -->|Not Found| Error["throw ApiKeyError"]
    
    UseModel --> Execute["Execute API Call"]
    UseProvider --> Execute
    UseGlobal --> Execute
```

**Sources:** [services/geminiService.ts:76-100](), [services/modelRegistry.ts:448-465]()

---

### 2. Retry Logic and Error Classification

All external API calls are wrapped in `retryOperation`, which implements exponential backoff for transient failures:

**Retryable Errors:**
- `429` - Rate limit exceeded
- `5xx` - Server errors
- Network timeouts (`ETIMEDOUT`, `ECONNRESET`)
- Gateway timeout (`504`)

**Non-Retryable Errors:**
- `400` - Content moderation (prompt blocked)
- `401`, `403` - Authentication failures
- Other `4xx` - Client errors

**Backoff Schedule:** 2s → 4s → 8s (exponential, 3 retries max)

**Sources:** [services/geminiService.ts:218-252]()

---

### 3. Synchronous vs Asynchronous Video Generation

Video generation has two distinct workflows based on the model's `VideoModelParams.mode`:

| Mode | Model | Flow | Implementation |
|------|-------|------|----------------|
| **sync** | Veo | Single request → wait → return video | `generateVideoWithVeo()` [services/geminiService.ts:1363-1476]() |
| **async** | Sora-2 | Create task → poll status → download video | `generateVideoWithSora2()` [services/geminiService.ts:1213-1361]() |

**Async Flow Details:**
1. `POST /v1/videos` - Create task, returns `task_id`
2. Poll `GET /v1/videos/{task_id}` every 10s
3. When `status === 'completed'`, fetch video URL
4. Convert video to base64 for storage

**Sources:** [services/geminiService.ts:1168-1476](), [types/model.ts:26-28]()

---

## Function Signature Patterns

### Standard Pattern

Most service functions follow this pattern:

```typescript
async function operationName(
  // Required parameters
  primaryInput: Type,
  
  // Optional parameters with defaults
  model: string = 'default-model',
  
  // Context/options
  options?: OptionsType
): Promise<ReturnType>
```

### Error Handling Pattern

Functions throw typed errors that can be caught and handled by callers:

```typescript
try {
  const result = await geminiService.parseScriptToData(...);
} catch (error) {
  if (error instanceof ApiKeyError) {
    // Trigger API key configuration modal
  } else {
    // Generic error handling
  }
}
```

**Sources:** [services/geminiService.ts:35-40](), [services/geminiService.ts:589-602]()

---

## Type Safety and Model Parameters

The service layer uses TypeScript discriminated unions to ensure type safety across different model types:

```mermaid
graph TD
    ModelDefinition["ModelDefinition<br/>(Union Type)"]
    
    ModelDefinition --> Chat["ChatModelDefinition<br/>type: 'chat'<br/>params: ChatModelParams"]
    ModelDefinition --> Image["ImageModelDefinition<br/>type: 'image'<br/>params: ImageModelParams"]
    ModelDefinition --> Video["VideoModelDefinition<br/>type: 'video'<br/>params: VideoModelParams"]
    
    Chat --> ChatParams["temperature: number<br/>maxTokens?: number<br/>topP?: number"]
    Image --> ImageParams["defaultAspectRatio: AspectRatio<br/>supportedAspectRatios: AspectRatio[]"]
    Video --> VideoParams["mode: 'sync' | 'async'<br/>defaultAspectRatio: AspectRatio<br/>supportedDurations: VideoDuration[]"]
```

This ensures that when you call `getActiveModel('video')`, TypeScript knows the return type is `VideoModelDefinition | undefined` and that `model.params` has video-specific properties.

**Sources:** [types/model.ts:76-116](), [services/modelRegistry.ts:295-320]()

---

## Common Usage Patterns

### Pattern 1: Generating AI Content with Current Active Model

```typescript
// Let modelRegistry resolve the active model
const scriptData = await parseScriptToData(
  rawText, 
  language
  // No model ID - uses getActiveChatModel()
);
```

### Pattern 2: Generating with Specific Model

```typescript
// Explicitly specify model ID
const scriptData = await parseScriptToData(
  rawText,
  language,
  'gpt-5.2'  // Override active model
);
```

### Pattern 3: Checking Model Availability

```typescript
import { isModelAvailable } from './services/modelRegistry';

if (!isModelAvailable('sora-2')) {
  // Show configuration prompt
}
```

**Sources:** [components/StageScript/index.tsx:69-143](), [services/modelRegistry.ts:493-499]()

---

## Next Steps

For detailed function signatures, parameters, and return types:
- [geminiService API](#8.1) - Complete reference for AI generation functions
- [modelRegistry API](#8.2) - Model and provider management functions
- [storageService API](#8.3) - Data persistence functions

For architectural context and integration patterns:
- [AI Service Integration](#4.2) - How services fit into the application
- [Error Handling & Resilience](#7.4) - Error handling patterns and recovery strategies

**Sources:** Table of Contents, [services/geminiService.ts:1-2400](), [services/modelRegistry.ts:1-537]()

---

