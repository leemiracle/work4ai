<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 4 AI Service Integration · fetched 2026-11-12 -->

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/index.js
- server/model-config.json
- server/public/index.html
- services/geminiService.ts
- services/soraProviders/sutuProvider.ts
- services/soraProviders/yunwuProvider.ts
- services/soraService.ts

</details>



This page documents the AI service integration architecture of the AIYOU platform. It covers how the system integrates with multiple external AI providers (Gemini, Sora, Kling, Luma, Veo, etc.) through a unified provider abstraction layer and backend proxy server.

For detailed information about specific node action handlers that use these services, see [Node Types Reference](#3). For UI components that display service responses, see [User Interface Components](#5).

## Architecture Overview

The AI service integration follows a three-tier architecture: a **service layer** in the frontend that provides high-level APIs, a **provider abstraction layer** that implements provider-specific logic, and a **backend proxy server** that handles API key management and request forwarding.

```mermaid
graph TB
    subgraph "Frontend Service Layer"
        GeminiService["geminiService.ts<br/>Text/Image Generation"]
        SoraService["soraService.ts<br/>Video Task Management"]
        VideoGenService["videoGenerationService.ts<br/>Multi-provider Orchestration"]
        CharacterHandler["characterActionHandler.ts<br/>Character Generation Pipeline"]
    end
    
    subgraph "Provider Abstraction Layer"
        LLMProviderManager["llmProviderManager<br/>services/llmProviders/index.ts"]
        GeminiProvider["GeminiProvider<br/>services/llmProviders/gemini.ts"]
        YunwuLLMProvider["YunwuProvider<br/>services/llmProviders/yunwu.ts"]
        
        SoraProviderRegistry["getProvider()<br/>services/soraProviders/index.ts"]
        YunwuProvider["YunwuProvider<br/>services/soraProviders/yunwuProvider.ts"]
        SutuProvider["SutuProvider<br/>services/soraProviders/sutuProvider.ts"]
        DayuapiProvider["DayuapiProvider<br/>services/soraProviders/dayuapiProvider.ts"]
    end
    
    subgraph "Backend Proxy Server"
        ProxyServer["Express Server<br/>server/index.js:3001"]
        YunwuProxy["/api/yunwu/create<br/>/api/yunwu/query"]
        SutuProxy["/api/sutu/create<br/>/api/sutu/query"]
        DayuapiProxy["/api/dayuapi/create<br/>/api/dayuapi/query"]
        OSSProxy["/api/upload-oss"]
    end
    
    subgraph "External APIs"
        GeminiAPI["Google Gemini API<br/>generativelanguage.googleapis.com"]
        YunwuAPI["Yunwu API<br/>yunwu.ai/v1/*"]
        SutuAPI["Sutu API<br/>api.wuyinkeji.com/*"]
        DayuapiAPI["Dayuapi API<br/>api.dyuapi.com/v1/*"]
        TencentCOS["Tencent COS<br/>cos.ap-*.myqcloud.com"]
    end
    
    GeminiService --> LLMProviderManager
    LLMProviderManager --> GeminiProvider
    LLMProviderManager --> YunwuLLMProvider
    
    SoraService --> SoraProviderRegistry
    SoraProviderRegistry --> YunwuProvider
    SoraProviderRegistry --> SutuProvider
    SoraProviderRegistry --> DayuapiProvider
    
    CharacterHandler --> GeminiService
    VideoGenService --> SoraService
    
    GeminiProvider -->|Direct API Call| GeminiAPI
    YunwuLLMProvider --> YunwuProxy
    YunwuProvider --> YunwuProxy
    SutuProvider --> SutuProxy
    DayuapiProvider --> DayuapiProxy
    
    YunwuProxy --> YunwuAPI
    SutuProxy --> SutuAPI
    DayuapiProxy --> DayuapiAPI
    OSSProxy --> TencentCOS
    
    ProxyServer --> YunwuProxy
    ProxyServer --> SutuProxy
    ProxyServer --> DayuapiProxy
    ProxyServer --> OSSProxy
```

**Sources:** [services/geminiService.ts:1-1185](), [services/soraService.ts:1-315](), [server/index.js:1-1481](), [services/soraProviders/yunwuProvider.ts:1-246](), [services/soraProviders/sutuProvider.ts:1-255]()

## Provider Pattern

The platform uses the **Provider Pattern** to abstract differences between AI service providers. Each provider implements a common interface, allowing the system to switch between providers without modifying calling code.

### LLM Provider Interface

The LLM provider system manages text and image generation across multiple backends (Gemini, Yunwu, custom endpoints).

```mermaid
graph LR
    subgraph "Provider Manager"
        LLMManager["llmProviderManager<br/>getCurrentProvider()<br/>getCurrentProviderType()<br/>generateImages()"]
    end
    
    subgraph "Provider Implementations"
        GeminiProv["GeminiProvider<br/>getName(): 'Gemini API'<br/>getClient(): GoogleGenAI<br/>generateContent()<br/>generateImages()"]
        YunwuProv["YunwuProvider<br/>getName(): 'Yunwu API'<br/>getClient(): OpenAI-compatible<br/>generateContent()<br/>generateImages()"]
        CustomProv["CustomProvider<br/>getName(): 'Custom API'<br/>getClient(): OpenAI-compatible<br/>generateContent()<br/>generateImages()"]
    end
    
    subgraph "Configuration"
        LocalStorage["localStorage<br/>LLM_API_PROVIDER<br/>GEMINI_API_KEY<br/>YUNWU_API_KEY<br/>CUSTOM_API_*"]
    end
    
    LLMManager --> GeminiProv
    LLMManager --> YunwuProv
    LLMManager --> CustomProv
    
    GeminiProv -.reads.-> LocalStorage
    YunwuProv -.reads.-> LocalStorage
    CustomProv -.reads.-> LocalStorage
```

The `llmProviderManager` provides a unified interface that delegates to the currently selected provider:

| Method | Purpose | Returns |
|--------|---------|---------|
| `getCurrentProvider()` | Get active provider instance | `LLMProvider` |
| `getCurrentProviderType()` | Get provider type identifier | `'gemini' \| 'yunwu' \| 'custom'` |
| `generateContent(params)` | Generate text using current provider | `Promise<GenerateContentResponse>` |
| `generateImages(prompt, model, inputs, options)` | Generate images using current provider | `Promise<string[]>` |

**Sources:** [services/geminiService.ts:27-30](), [services/geminiService.ts:33-42]()

### Sora Provider Interface

The Sora provider system abstracts video generation APIs from multiple vendors (Sutu, Yunwu, Dayuapi, Kie, Yijiapi).

```mermaid
classDiagram
    class SoraProvider {
        <<interface>>
        +name: string
        +displayName: string
        +transformConfig(userConfig) ProviderSpecificConfig
        +submitTask(params, apiKey, context) Promise~SoraSubmitResult~
        +checkStatus(taskId, apiKey, onProgress, context) Promise~SoraVideoResult~
    }
    
    class YunwuProvider {
        +name: "yunwu"
        +displayName: "云雾 API"
        +transformConfig(userConfig)
        +submitTask(params, apiKey, context)
        +checkStatus(taskId, apiKey, onProgress, context)
    }
    
    class SutuProvider {
        +name: "sutu"
        +displayName: "速创 API"
        +transformConfig(userConfig)
        +submitTask(params, apiKey, context)
        +checkStatus(taskId, apiKey, onProgress, context)
    }
    
    class DayuapiProvider {
        +name: "dayuapi"
        +displayName: "大洋芋 API"
        +transformConfig(userConfig)
        +submitTask(params, apiKey, context)
        +checkStatus(taskId, apiKey, onProgress, context)
    }
    
    class SoraSubmitResult {
        +id: string
        +status: string
        +progress: number
        +createdAt: number
    }
    
    class SoraVideoResult {
        +taskId: string
        +status: "queued"|"processing"|"completed"|"error"
        +progress: number
        +videoUrl?: string
        +quality: string
        +isCompliant: boolean
        +violationReason?: string
    }
    
    SoraProvider <|.. YunwuProvider
    SoraProvider <|.. SutuProvider
    SoraProvider <|.. DayuapiProvider
    
    YunwuProvider ..> SoraSubmitResult
    YunwuProvider ..> SoraVideoResult
    SutuProvider ..> SoraSubmitResult
    SutuProvider ..> SoraVideoResult
```

Each provider implements three core methods:

1. **`transformConfig(userConfig)`** - Converts standard `Sora2UserConfig` to provider-specific parameters
2. **`submitTask(params, apiKey, context)`** - Submits video generation task, returns task ID
3. **`checkStatus(taskId, apiKey, onProgress, context)`** - Polls task status, returns result when complete

**Sources:** [services/soraProviders/yunwuProvider.ts:19-245](), [services/soraProviders/sutuProvider.ts:22-254]()

## Service Layer Components

### Gemini Service

The `geminiService.ts` provides high-level APIs for text and image generation, script planning, character profiling, and storyboard generation.

**Key Functions:**

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `generateImageFromText()` | Generate images from text prompts | `prompt, model, inputImages[], options` | `Promise<string[]>` (base64 images) |
| `generateVideo()` | Generate video using Veo model | `prompt, model, options, inputImage, videoInput` | `Promise<{uri, isFallbackImage, videoMetadata}>` |
| `generateScriptPlanner()` | Generate drama script outline | `userPrompt, visualStyle, constraints` | `Promise<string>` (Markdown) |
| `generateScriptEpisodes()` | Generate episode scripts | `plannerText, selectedChapter, constraints` | `Promise<Episode[]>` |
| `generateCharacterProfile()` | Generate detailed character profile | `characterName, scriptContext, visualStyle` | `Promise<CharacterProfile>` |
| `generateDetailedStoryboard()` | Generate shot-by-shot storyboard | `episodeContent, constraints, visualStyle` | `Promise<StoryboardShot[]>` |
| `extractCharactersFromText()` | Extract character names from script | `scriptText` | `Promise<string[]>` |

**Provider Requirement Checks:**

Some advanced features require the official Gemini provider. The service checks this using `requireGeminiProvider()`:

```typescript
// services/geminiService.ts:33-42
const requireGeminiProvider = (featureName: string): void => {
  const currentProvider = llmProviderManager.getCurrentProviderType();
  if (currentProvider !== 'gemini') {
    throw new Error(
        `"${featureName}" 功能需要使用 Gemini 官方 API。\n\n` +
        `当前提供商：${llmProviderManager.getCurrentProvider().getName()}\n\n` +
        `请切换到 Gemini API (Google Official) 以使用此功能。`
    );
  }
};
```

Features requiring Gemini:
- Video generation (`generateVideo`)
- Video analysis (`analyzeVideo`)
- Image editing (`editImageWithText`)

**Sources:** [services/geminiService.ts:929-1130](), [services/geminiService.ts:33-42]()

### Sora Service

The `soraService.ts` manages the complete lifecycle of Sora video generation tasks: submission, polling, and completion.

**Core Workflow:**

```mermaid
sequenceDiagram
    participant Node as "Node Action Handler"
    participant SoraService as "soraService.ts"
    participant Provider as "SoraProvider (Yunwu/Sutu)"
    participant ProxyServer as "Express Server :3002"
    participant ExternalAPI as "External API"
    
    Note over Node,ExternalAPI: 1. Task Submission Phase
    Node->>SoraService: submitSoraTask(prompt, imageUrl, config)
    SoraService->>SoraService: getSoraProvider() → "yunwu"
    SoraService->>SoraService: getProviderApiKey()
    SoraService->>Provider: provider.submitTask(params, apiKey)
    Provider->>ProxyServer: POST /api/yunwu/create
    ProxyServer->>ExternalAPI: POST yunwu.ai/v1/video/create
    ExternalAPI-->>ProxyServer: {id, status: "pending"}
    ProxyServer-->>Provider: {id, status}
    Provider-->>SoraService: SoraSubmitResult {id, status, progress: 0}
    SoraService-->>Node: taskId
    
    Note over Node,ExternalAPI: 2. Polling Phase (every 10s)
    loop Poll until complete
        Node->>SoraService: checkSoraTaskStatus(taskId, onProgress)
        SoraService->>Provider: provider.checkStatus(taskId, apiKey, onProgress)
        Provider->>ProxyServer: GET /api/yunwu/query?id=taskId
        ProxyServer->>ExternalAPI: GET yunwu.ai/v1/video/query?id=taskId
        ExternalAPI-->>ProxyServer: {status: "processing", progress: 45}
        ProxyServer-->>Provider: {status, progress}
        Provider->>Provider: Map status: "processing" → "processing"
        Provider-->>SoraService: SoraVideoResult {status, progress}
        SoraService->>Node: onProgress(45)
        Note over Node: Wait 10 seconds
    end
    
    Note over Node,ExternalAPI: 3. Completion Phase
    Provider->>ProxyServer: GET /api/yunwu/query?id=taskId
    ProxyServer->>ExternalAPI: GET yunwu.ai/v1/video/query?id=taskId
    ExternalAPI-->>ProxyServer: {status: "completed", videoUrl: "https://..."}
    ProxyServer-->>Provider: {status: "completed", videoUrl}
    Provider-->>SoraService: SoraVideoResult {status: "completed", videoUrl}
    SoraService-->>Node: videoUrl
```

**Key Functions:**

| Function | Purpose | Details |
|----------|---------|---------|
| `submitSoraTask()` | Submit video generation task | Gets current provider, submits via `provider.submitTask()`, returns task ID |
| `checkSoraTaskStatus()` | Query task progress | Calls `provider.checkStatus()`, invokes `onProgress` callback |
| `pollSoraTaskUntilComplete()` | Poll until completion | Loops every 10s, max 240 attempts (40 minutes), handles multiple status formats |
| `generateSoraVideo()` | Complete generation flow | Handles image upload to OSS, task submission, polling with progress updates |
| `generateMultipleSoraVideos()` | Batch generation | Processes multiple task groups sequentially, collects results in Map |

**Status Handling:**

The service normalizes various status strings from different providers:

```typescript
// services/soraService.ts:143-158
const isCompleted = result.status === 'completed' ||
                   result.status === 'succeeded' ||
                   result.status === 'success' ||
                   result.status === 'SUCCESS' ||
                   result.status === 'done' ||
                   result.status === 'finished';

const isError = result.status === 'error' ||
                result.status === 'failed' ||
                result.status === 'failure' ||
                result.status === 'FAILED';
```

**Sources:** [services/soraService.ts:39-85](), [services/soraService.ts:91-111](), [services/soraService.ts:116-192]()

## Backend Proxy Architecture

The Node.js Express server running on port 3002 acts as a proxy for all third-party API calls, providing API key management, request logging, and CORS handling.

**Proxy Endpoints:**

| Route | Method | Purpose | Target API |
|-------|--------|---------|------------|
| `/api/yunwu/create` | POST | Submit Yunwu video task | `https://yunwu.ai/v1/video/create` |
| `/api/yunwu/query` | GET | Query Yunwu task status | `https://yunwu.ai/v1/video/query?id={taskId}` |
| `/api/sutu/create` | POST | Submit Sutu video task | `https://api.wuyinkeji.com/sora2/generations` |
| `/api/sutu/query` | GET | Query Sutu task status | `https://api.wuyinkeji.com/sora2/query?id={taskId}` |
| `/api/dayuapi/create` | POST | Submit Dayuapi video task | `https://api.dyuapi.com/v1/videos` |
| `/api/dayuapi/query` | GET | Query Dayuapi task status | `https://api.dyuapi.com/v1/videos/{taskId}` |
| `/api/upload-oss` | POST | Upload file to Tencent COS | Tencent Cloud Object Storage |

### Yunwu Proxy Implementation

**Submission Endpoint:**

```mermaid
graph LR
    Frontend["Provider.submitTask()"] -->|"POST /api/yunwu/create<br/>X-API-Key: ***<br/>{prompt, images, model}"| Server["server/index.js:493-625"]
    Server -->|"POST https://yunwu.ai/v1/video/create<br/>Authorization: Bearer ***<br/>{prompt, images, model, aspect_ratio}"| YunwuAPI["Yunwu API"]
    YunwuAPI -->|"{id, status: 'pending'}"| Server
    Server -->|"{id, status}"| Frontend
    Server -.logs.-> Logger["writeLog()<br/>server/logger.js"]
```

The submission endpoint:
1. Extracts API key from `X-API-Key` header
2. Validates required fields (`prompt`)
3. Constructs Yunwu-specific request body with Veo parameters
4. Forwards to `https://yunwu.ai/v1/video/create` with Bearer token
5. Logs request/response for debugging
6. Returns task ID to frontend

**Query Endpoint:**

```mermaid
graph LR
    Frontend["Provider.checkStatus()"] -->|"GET /api/yunwu/query?id=xxx<br/>X-API-Key: ***"| Server["server/index.js:631-719"]
    Server -->|"GET https://yunwu.ai/v1/video/query?id=xxx<br/>Authorization: Bearer ***"| YunwuAPI["Yunwu API"]
    YunwuAPI -->|"{status, progress, detail: {generations: [{url}]}}"| Server
    Server -->|Parse nested structure| Server
    Server -->|"{status, progress, videoUrl}"| Frontend
```

The query endpoint handles complex response parsing:

```javascript
// server/index.js:670-689
const detail = data.detail || {};
const taskStatus = data.status || detail.status;
const progress = data.progress || detail.progress_pct || 0;

// Video URL may be in different locations
const generations = detail.generations || data.generations || [];
const videoUrl = generations[0]?.url || data.video_url || data.url;

console.log(`[${logId}] 🔍 解析后的数据:`, {
  hasDetail: !!data.detail,
  detailKeys: data.detail ? Object.keys(data.detail) : [],
  rootStatus: data.status,
  rootProgress: data.progress,
  detailStatus: detail.status,
  detailProgressPct: detail.progress_pct,
  generationsCount: generations.length,
  hasVideoUrl: !!videoUrl,
  videoUrl: videoUrl || 'none'
});
```

**Sources:** [server/index.js:493-625](), [server/index.js:631-719]()

### Sutu Proxy Implementation

The Sutu proxy follows a similar pattern but uses `application/x-www-form-urlencoded` encoding:

**Key Differences:**
- Uses FormData encoding instead of JSON
- Supports both standard and Pro models via `model` parameter
- Maps duration parameters (10/15/25 seconds)
- Includes `size` parameter for standard model

```javascript
// server/index.js:1165-1203
app.post('/api/sutu/create', async (req, res) => {
  const { prompt, url, model, aspectRatio, duration, size } = req.body;
  
  const formData = new URLSearchParams();
  formData.append('prompt', prompt);
  formData.append('model', model); // 'sora2' or 'sora2pro'
  if (url) formData.append('url', url);
  formData.append('aspectRatio', aspectRatio);
  formData.append('duration', duration);
  if (!model.includes('pro')) {
    formData.append('size', size || 'small');
  }
  
  const response = await fetch('https://api.wuyinkeji.com/sora2/generations', {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${apiKey}`,
      'Content-Type': 'application/x-www-form-urlencoded;charset:utf-8;'
    },
    body: formData.toString()
  });
  
  // ... handle response
});
```

**Status Mapping:**

Sutu uses numeric status codes that the provider maps to standard status strings:

| Sutu Code | Mapped Status | Meaning |
|-----------|---------------|---------|
| 0 | `queued` | Waiting in queue |
| 1 | `completed` | Successfully generated |
| 2 | `error` | Generation failed |
| 3 | `processing` | Currently generating |

**Sources:** [server/index.js:1165-1289](), [services/soraProviders/sutuProvider.ts:196-205]()

## API Key Management

API keys are stored in `localStorage` and passed through the service layer to the backend proxy.

**Configuration Flow:**

```mermaid
graph TB
    SettingsPanel["SettingsPanel.tsx<br/>User configures API keys"]
    LocalStorage["localStorage<br/>GEMINI_API_KEY<br/>YUNWU_API_KEY<br/>SUTU_API_KEY<br/>LLM_API_PROVIDER<br/>sora_provider"]
    
    GeminiService["geminiService.ts<br/>getApiKey()"]
    SoraConfigService["soraConfigService.ts<br/>getProviderApiKey()"]
    
    Provider["Provider.submitTask()<br/>Provider.checkStatus()"]
    ProxyServer["Express Server<br/>Validates X-API-Key header"]
    
    SettingsPanel -->|saves| LocalStorage
    GeminiService -.reads.-> LocalStorage
    SoraConfigService -.reads.-> LocalStorage
    
    GeminiService -->|apiKey param| Provider
    SoraConfigService -->|apiKey param| Provider
    
    Provider -->|X-API-Key header| ProxyServer
    ProxyServer -.validates.-> ProxyServer
    ProxyServer -->|Authorization: Bearer| ExternalAPI["External API"]
```

**Gemini API Key:**

```typescript
// services/geminiService.ts:16-25
const getApiKey = (): string | null => {
  // Only use user configured API Key in localStorage
  const userApiKey = localStorage.getItem('GEMINI_API_KEY');
  if (userApiKey && userApiKey.trim()) {
    return userApiKey.trim();
  }

  // No fallback - user must configure their own key
  return null;
};
```

**Sora Provider API Key:**

```typescript
// services/soraConfigService.ts
export function getProviderApiKey(): string | null {
  const provider = getSoraProvider(); // 'sutu', 'yunwu', etc.
  
  switch (provider) {
    case 'sutu':
      return localStorage.getItem('SUTU_API_KEY');
    case 'yunwu':
      return localStorage.getItem('YUNWU_API_KEY');
    case 'dayuapi':
      return localStorage.getItem('DAYUAPI_API_KEY');
    // ... other providers
    default:
      return null;
  }
}
```

**Proxy Server Validation:**

```javascript
// server/index.js:498-506
const apiKey = req.headers['x-api-key'];
if (!apiKey) {
  console.error(`[${logId}] ❌ 缺少 API Key`);
  return res.status(401).json({
    success: false,
    error: '缺少 API Key，请在请求头中提供 X-API-Key'
  });
}
```

**Sources:** [services/geminiService.ts:16-25](), [server/index.js:498-506]()

## Request/Response Flow

### Text/Image Generation Flow

```mermaid
sequenceDiagram
    participant Node as "Script/Character Node"
    participant GeminiService as "geminiService.ts"
    participant LLMManager as "llmProviderManager"
    participant Provider as "GeminiProvider"
    participant API as "Google Gemini API"
    participant Logger as "apiLogger.ts"
    
    Node->>GeminiService: generateScriptPlanner(userPrompt, visualStyle, constraints)
    GeminiService->>GeminiService: Build SCRIPT_PLANNER_INSTRUCTION prompt
    GeminiService->>LLMManager: generateContent({model, contents})
    LLMManager->>LLMManager: getCurrentProvider() → GeminiProvider
    LLMManager->>Provider: provider.generateContent(params)
    Provider->>Provider: getClient() → GoogleGenAI instance
    
    Provider->>Logger: logAPICall('generateScriptPlanner', operation, metadata)
    Logger->>Logger: Create log entry with timestamp
    
    Provider->>API: POST /v1beta/models/gemini-2.0-flash-exp:generateContent
    API-->>Provider: {candidates: [{content: {parts: [{text}]}}]}
    
    Provider->>Logger: Log success with response summary
    Logger->>Logger: Store in apiLogs array
    
    Provider-->>LLMManager: GenerateContentResponse
    LLMManager-->>GeminiService: response.text
    GeminiService->>GeminiService: Parse Markdown result
    GeminiService-->>Node: scriptPlannerText (Markdown)
    
    alt Error occurs
        API-->>Provider: Error 503 (Overloaded)
        Provider->>Provider: retryWithBackoff (3 attempts)
        Provider->>Logger: Log error with retry info
    end
```

**Error Handling:**

The `retryWithBackoff` function handles transient API failures:

```typescript
// services/geminiService.ts:63-87
async function retryWithBackoff<T>(
  operation: () => Promise<T>, 
  maxRetries: number = 3, 
  baseDelay: number = 2000
): Promise<T> {
  let lastError: any;
  for (let i = 0; i < maxRetries; i++) {
    try {
      return await operation();
    } catch (error: any) {
      lastError = error;
      const msg = getErrorMessage(error).toLowerCase();
      const isOverloaded = error.status === 503 || error.status === 429 || 
                          msg.includes("overloaded") || msg.includes("503");

      if (isOverloaded && i < maxRetries - 1) {
        const delay = baseDelay * Math.pow(2, i); // Exponential backoff
        console.warn(`API Overloaded (503/429). Retrying in ${delay}ms... (Attempt ${i + 1}/${maxRetries})`);
        await wait(delay);
        continue;
      }
      throw error;
    }
  }
  throw lastError;
}
```

**Sources:** [services/geminiService.ts:1133-1185](), [services/geminiService.ts:63-87]()

### Video Generation Flow

```mermaid
sequenceDiagram
    participant Node as "SORA_VIDEO_GENERATOR Node"
    participant SoraService as "soraService.ts"
    participant YunwuProvider as "YunwuProvider"
    participant ProxyServer as "Express :3002"
    participant YunwuAPI as "yunwu.ai API"
    participant OSSService as "ossService.ts"
    participant TencentCOS as "Tencent COS"
    
    Note over Node: User has fusion image (base64)
    Node->>SoraService: generateSoraVideo(taskGroup, onProgress)
    
    alt Reference image is base64
        SoraService->>OSSService: uploadFileToOSS(base64Image, fileName, ossConfig)
        OSSService->>TencentCOS: PUT /sora-reference-{id}-{timestamp}.png
        TencentCOS-->>OSSService: Success
        OSSService-->>SoraService: imageUrl (https://...)
    end
    
    SoraService->>SoraService: getSoraProvider() → "yunwu"
    SoraService->>SoraService: getProviderApiKey() → API key from localStorage
    SoraService->>YunwuProvider: submitTask({prompt, referenceImageUrl, config}, apiKey)
    
    YunwuProvider->>YunwuProvider: transformConfig(userConfig)
    Note over YunwuProvider: {aspect_ratio: "16:9", enhance_prompt: false, enable_upsample: true}
    
    YunwuProvider->>ProxyServer: POST /api/yunwu/create<br/>X-API-Key: ***<br/>{prompt, images: [imageUrl], model: "veo3.1-fast", ...}
    ProxyServer->>ProxyServer: Validate API key from header
    ProxyServer->>YunwuAPI: POST /v1/video/create<br/>Authorization: Bearer ***<br/>{prompt, images, model, ...}
    YunwuAPI-->>ProxyServer: {id: "task123", status: "pending", status_update_time: 1234567890}
    ProxyServer->>ProxyServer: writeLog({apiName: 'yunwuSubmitTask', ...})
    ProxyServer-->>YunwuProvider: {id, status}
    YunwuProvider-->>SoraService: {id: "task123", status: "pending", progress: 0}
    
    SoraService->>Node: onProgress("正在生成视频，请耐心等待...", 10)
    SoraService->>SoraService: pollSoraTaskUntilComplete(taskId, onProgress, interval: 10000)
    
    loop Every 10 seconds (max 240 attempts)
        SoraService->>YunwuProvider: checkStatus("task123", apiKey, onProgress)
        YunwuProvider->>ProxyServer: GET /api/yunwu/query?id=task123<br/>X-API-Key: ***
        ProxyServer->>YunwuAPI: GET /v1/video/query?id=task123<br/>Authorization: Bearer ***
        
        alt Task still processing
            YunwuAPI-->>ProxyServer: {status: "processing", progress: 45, detail: {...}}
            ProxyServer-->>YunwuProvider: {status: "processing", progress: 45}
            YunwuProvider->>YunwuProvider: Map status: "processing" → "processing"
            YunwuProvider->>Node: onProgress(45)
            YunwuProvider-->>SoraService: {status: "processing", progress: 45}
            Note over SoraService: Wait 10 seconds
        else Task completed
            YunwuAPI-->>ProxyServer: {status: "completed", detail: {generations: [{url: "https://..."}]}}
            ProxyServer-->>YunwuProvider: {status: "completed", ...}
            YunwuProvider->>YunwuProvider: Extract videoUrl from nested structure
            YunwuProvider-->>SoraService: {status: "completed", progress: 100, videoUrl: "https://..."}
            SoraService-->>Node: videoUrl
        end
    end
```

**Status Normalization:**

Different providers return status in different formats. The YunwuProvider maps these:

```typescript
// services/soraProviders/yunwuProvider.ts:194-204
const statusMap: Record<string, 'queued' | 'processing' | 'completed' | 'error'> = {
  'pending': 'queued',
  'processing': 'processing',
  'in_progress': 'processing',  // Yunwu API uses in_progress
  'completed': 'completed',
  'succeeded': 'completed',
  'failed': 'error',
  'error': 'error',
};

const mappedStatus = statusMap[apiStatus] || 'processing';
```

**Sources:** [services/soraService.ts:197-273](), [services/soraProviders/yunwuProvider.ts:136-244](), [server/index.js:493-625]()

## Model Configuration System

The platform supports dynamic model configuration through a JSON file that defines available platforms, models, and sub-models.

**Configuration Structure:**

```mermaid
graph TB
    ConfigFile["server/model-config.json"]
    
    subgraph "Configuration Hierarchy"
        Platform["Platform<br/>{id, code, name, baseUrl}"]
        Model["Model<br/>{id, code, name, checkEndpoint}"]
        SubModel["SubModel<br/>{id, code, name, enabled}"]
    end
    
    subgraph "Frontend Services"
        ModelConfig["modelConfig.ts<br/>getUserDefaultModel()"]
        SoraModelConfig["soraModelConfig.ts<br/>getSoraModelName()"]
    end
    
    subgraph "Backend API"
        AdminAPI["/api/admin/config<br/>GET config<br/>POST/PUT/DELETE CRUD"]
        AdminUI["server/public/index.html<br/>Web UI for model management"]
    end
    
    ConfigFile -.loaded by.-> AdminAPI
    AdminAPI --> AdminUI
    ModelConfig -.reads.-> ConfigFile
    SoraModelConfig -.reads.-> ConfigFile
    
    Platform -->|contains| Model
    Model -->|contains| SubModel
```

**Model Selection Flow:**

```typescript
// services/soraModelConfig.ts
export function getSoraModelName(provider: string, hd: boolean): string {
  switch (provider) {
    case 'yunwu':
      return hd ? 'veo3.1-fast' : 'veo3.1-fast-components';
    case 'sutu':
      return hd ? 'sora2pro' : 'sora2';
    case 'dayuapi':
      return 'sora-turbo';
    // ... other providers
    default:
      return 'sora-2';
  }
}
```

The model config file supports:
- Multiple platforms (Yunwu, Sutu, Dayuapi, etc.)
- Hierarchical model organization (Model → SubModel)
- Enable/disable flags at each level
- Platform-specific endpoints and settings
- Default model selection

**Sources:** [server/model-config.json:1-291](), [server/public/index.html:1-988]()

---

