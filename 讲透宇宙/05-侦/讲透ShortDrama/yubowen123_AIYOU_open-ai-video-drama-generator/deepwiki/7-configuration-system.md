<!-- source: DeepWiki mcp.deepwiki.com · repo yubowen123/AIYOU_open-ai-video-drama-generator · page 7 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- App.tsx
- components/Node.tsx
- components/SettingsPanel.tsx
- services/ossService.ts
- services/soraConfigService.ts

</details>



The Configuration System manages all application settings, API credentials, storage preferences, and user defaults across three persistence layers: LocalStorage (for configuration), IndexedDB (for media caching), and cloud storage (for asset hosting). This system provides a flexible, multi-provider architecture that supports multiple AI service providers and storage backends with automatic fallback mechanisms.

For information about the state management layer that uses these configurations, see [State Management](#2.2). For details about specific AI service integrations, see [AI Service Integration](#4).

---

## Multi-Tiered Configuration Architecture

The configuration system uses a layered approach where each storage tier serves a specific purpose:

### Configuration Storage Layers

```mermaid
graph TB
    subgraph "Application Layer"
        App["App.tsx<br/>Configuration Consumer"]
        SettingsPanel["SettingsPanel.tsx<br/>Configuration Editor"]
        SoraSettingsTab["SoraSettingsTab<br/>Video Provider Editor"]
    end
    
    subgraph "Configuration Services"
        SoraConfigService["soraConfigService.ts<br/>getSoraStorageConfig()<br/>getOSSConfig()<br/>getProviderApiKey()"]
        ModelConfig["modelConfig.ts<br/>getUserDefaultModel()"]
        StoryboardConfig["storyboardConfig.ts<br/>getGridConfig()"]
    end
    
    subgraph "LocalStorage Schema"
        LLMConfig["LLM Configuration<br/>GEMINI_API_KEY<br/>LLM_API_PROVIDER<br/>YUNWU_API_KEY<br/>CUSTOM_API_URL<br/>CUSTOM_API_KEY"]
        
        SoraConfig["Sora Configuration<br/>sora_storage_config<br/>{ provider, apiKey, sutuApiKey,<br/>yunwuApiKey, dayuapiApiKey,<br/>kieApiKey, yijiapiApiKey,<br/>videoPlatformKeys }"]
        
        OSSConfig["OSS Configuration<br/>sora_oss_config<br/>{ provider, bucket, region,<br/>accessKey, secretKey,<br/>imgbbApiKey }"]
        
        ModelsConfig["Model Lists<br/>sora_models<br/>YUNWU_MODELS<br/>YUNWU_DEFAULT_MODEL"]
        
        UserDefaults["User Defaults<br/>fileStorageConfig<br/>Default models per category"]
    end
    
    subgraph "IndexedDB Cache"
        ImageCache["Image Cache<br/>Generated images<br/>Cropped frames"]
        VideoCache["Video Cache<br/>DISABLED for Sora<br/>Uses direct URLs"]
    end
    
    subgraph "Cloud Storage"
        TencentCOS["Tencent COS<br/>uploadToTencentCOS()"]
        ImgBB["ImgBB<br/>uploadToImgBB()"]
        AliyunOSS["Aliyun OSS<br/>uploadToAliyunOSS()"]
        LocalUpload["Local Storage<br/>uploadToLocal()"]
    end
    
    App --> SoraConfigService
    SettingsPanel --> LLMConfig
    SettingsPanel --> SoraConfig
    SoraSettingsTab --> OSSConfig
    SoraSettingsTab --> ModelsConfig
    
    SoraConfigService --> SoraConfig
    SoraConfigService --> OSSConfig
    SoraConfigService --> ModelsConfig
    
    ModelConfig --> UserDefaults
    StoryboardConfig --> UserDefaults
    
    App --> ImageCache
    App -.disabled.-> VideoCache
    
    SoraConfigService --> TencentCOS
    SoraConfigService --> ImgBB
    SoraConfigService --> AliyunOSS
    SoraConfigService --> LocalUpload
```

**Sources:** [App.tsx:1-1000](), [components/SettingsPanel.tsx:1-590](), [services/soraConfigService.ts:1-479](), [services/ossService.ts:1-640]()

---

## LocalStorage Configuration Schema

All configuration is stored in browser LocalStorage with structured JSON schemas. The system uses specific keys for different configuration domains:

### LLM Provider Configuration Keys

| Key | Type | Description | Example |
|-----|------|-------------|---------|
| `GEMINI_API_KEY` | string | Google Gemini API Key | `"AIzaSy..."` |
| `LLM_API_PROVIDER` | `LLMProviderType` | Active provider: `gemini` \| `yunwu` \| `custom` | `"gemini"` |
| `YUNWU_API_KEY` | string | Yunwu API Key | `"sk-..."` |
| `YUNWU_MODELS` | string[] (JSON) | Available Yunwu models (600+) | `["gpt-4", ...]` |
| `YUNWU_DEFAULT_MODEL` | string | Default Yunwu model | `"gpt-4o"` |
| `CUSTOM_API_URL` | string | Custom API endpoint | `"https://api.custom.com"` |
| `CUSTOM_API_KEY` | string | Custom API key | `"sk-..."` |

**Sources:** [components/SettingsPanel.tsx:40-65]()

### Sora Storage Configuration Schema

The `sora_storage_config` key stores a `SoraStorageConfig` object:

```typescript
{
  provider: 'sutu' | 'yunwu' | 'dayuapi' | 'kie' | 'yijiapi',
  apiKey: string,           // Legacy field, now uses provider-specific keys
  sutuApiKey: string,       // Sutu API Key
  yunwuApiKey: string,      // Yunwu API Key
  dayuapiApiKey: string,    // Dayuapi API Key
  kieApiKey: string,        // KIE AI API Key
  yijiapiApiKey: string,    // Yijiapi API Key
  videoPlatformKeys: {      // Keys for video generation platforms
    [platformCode: string]: string
  }
}
```

**Sources:** [services/soraConfigService.ts:9-12](), [services/soraConfigService.ts:158-184]()

### OSS Configuration Schema

The `sora_oss_config` key stores an `OSSConfig` object:

```typescript
{
  provider: 'tencent' | 'aliyun' | 'imgbb',
  bucket: string,           // Bucket name (COS/OSS)
  region: string,           // Region (e.g., 'ap-beijing')
  accessKey: string,        // Access Key ID
  secretKey: string,        // Secret Key
  imgbbApiKey?: string,     // ImgBB API Key (if provider is imgbb)
  imgbbExpiration?: number  // ImgBB image expiration (seconds)
}
```

**Sources:** [services/soraConfigService.ts:186-227]()

### Sora Models Configuration

The `sora_models` key stores an array of `SoraModel` objects. If not configured, defaults to `DEFAULT_SORA_MODELS`:

```typescript
{
  id: string,                    // e.g., 'sora-2-yijia'
  name: string,                  // Display name
  duration: number,              // Video duration (seconds)
  aspectRatio: '16:9' | '9:16', // Aspect ratio
  resolution: string,            // e.g., '1280x720' or '1920x1080'
  description: string,           // Model description
  price: number,                 // Cost per generation
  endpointType: string,          // 'openai-video' or 'openai'
  provider: string,              // 'sora-2'
  billingType: string,           // '按次计费'
  tags: string[],                // ['视频', '横屏', 'Pro']
  isDefault?: boolean            // Default model flag
}
```

**Sources:** [services/soraConfigService.ts:18-156](), [services/soraConfigService.ts:231-243]()

---

## LLM Provider Configuration

The LLM provider system supports three backends with a unified configuration interface:

### Provider Selection Flow

```mermaid
graph TB
    User["User Action<br/>SettingsPanel"]
    
    SelectProvider["Select Provider<br/>gemini | yunwu | custom"]
    
    EnterKey["Enter API Key<br/>+ Optional Config"]
    
    ValidateKey["validateApiKey()<br/>SettingsPanel:67-110"]
    
    subgraph "Validation Endpoints"
        GeminiAPI["Gemini API<br/>generativelanguage.googleapis.com<br/>/v1beta/models"]
        YunwuAPI["Yunwu API<br/>yunwu.ai<br/>/v1beta/models"]
        CustomAPI["Custom API<br/>{customApiUrl}<br/>/v1beta/models"]
    end
    
    SaveConfig["Save to LocalStorage<br/>handleSaveApiKey()<br/>SettingsPanel:112-149"]
    
    DispatchEvent["Dispatch Event<br/>llmProviderUpdated"]
    
    ReloadServices["Services Reload<br/>geminiService.ts listens<br/>for provider changes"]
    
    User --> SelectProvider
    SelectProvider --> EnterKey
    EnterKey --> ValidateKey
    
    ValidateKey -->|provider=gemini| GeminiAPI
    ValidateKey -->|provider=yunwu| YunwuAPI
    ValidateKey -->|provider=custom| CustomAPI
    
    GeminiAPI --> SaveConfig
    YunwuAPI --> SaveConfig
    CustomAPI --> SaveConfig
    
    SaveConfig --> DispatchEvent
    DispatchEvent --> ReloadServices
```

**Sources:** [components/SettingsPanel.tsx:67-149]()

### API Key Validation Logic

The validation process checks API key validity by querying the provider's model list endpoint:

**Gemini Provider Validation:**
```
GET https://generativelanguage.googleapis.com/v1beta/models?key={apiKey}
```

**Yunwu Provider Validation:**
```
GET https://yunwu.ai/v1beta/models?key={apiKey}
```

**Custom Provider Validation:**
```
GET {customApiUrl}/v1beta/models?key={apiKey}
```

If the response is `200 OK`, the key is valid. Error responses are parsed and displayed to the user.

**Sources:** [components/SettingsPanel.tsx:67-110]()

### Provider-Specific Model Fetching

For Yunwu provider, the system can fetch the complete model list (600+ models):

```typescript
// Yunwu uses OpenAI-compatible endpoint for full model list
const response = await fetch('https://yunwu.ai/v1/models', {
  headers: { 'Authorization': `Bearer ${apiKey}` }
});
```

This returns all available models which are stored in `YUNWU_MODELS` localStorage key.

**Sources:** [components/SettingsPanel.tsx:174-236]()

### llmProviderUpdated Event System

When configuration changes are saved, a custom event is dispatched:

```typescript
window.dispatchEvent(new CustomEvent('llmProviderUpdated'));
```

This event triggers services (like `geminiService.ts`) to reload their provider configuration and reinitialize connections.

**Sources:** [components/SettingsPanel.tsx:146](), [components/SettingsPanel.tsx:171]()

---

## Video Provider Configuration

The video generation system supports multiple Sora API providers with independent API key management:

### Sora Provider Registry

```mermaid
graph LR
    SoraConfigService["soraConfigService.ts<br/>getSoraProvider()<br/>getProviderApiKey()"]
    
    subgraph "Provider Types"
        Sutu["Sutu Provider<br/>sutuApiKey<br/>Legacy: apiKey"]
        Yunwu["Yunwu Provider<br/>yunwuApiKey"]
        Dayuapi["Dayuapi Provider<br/>dayuapiApiKey"]
        Kie["KIE AI Provider<br/>kieApiKey"]
        Yijiapi["Yijiapi Provider<br/>yijiapiApiKey"]
    end
    
    LocalStorage["localStorage<br/>sora_storage_config"]
    
    SoraConfigService --> Sutu
    SoraConfigService --> Yunwu
    SoraConfigService --> Dayuapi
    SoraConfigService --> Kie
    SoraConfigService --> Yijiapi
    
    Sutu --> LocalStorage
    Yunwu --> LocalStorage
    Dayuapi --> LocalStorage
    Kie --> LocalStorage
    Yijiapi --> LocalStorage
```

**Sources:** [services/soraConfigService.ts:274-346]()

### Provider API Key Management Functions

The service provides unified functions for managing provider-specific keys:

| Function | Purpose |
|----------|---------|
| `getSoraProvider()` | Returns current provider (`sutu` \| `yunwu` \| `dayuapi` \| `kie` \| `yijiapi`) |
| `saveSoraProvider(provider)` | Sets active provider |
| `getProviderApiKey()` | Returns API key for current provider |
| `saveProviderApiKey(provider, key)` | Saves API key for specific provider |

**Example usage:**

```typescript
// Get current provider
const provider = getSoraProvider(); // 'sutu'

// Get its API key
const apiKey = getProviderApiKey(); // Returns sutuApiKey

// Switch to different provider
saveSoraProvider('yunwu');
saveProviderApiKey('yunwu', 'new-yunwu-key');
```

**Sources:** [services/soraConfigService.ts:277-346]()

### Sora Model Configuration

The system maintains a registry of Sora 2 models with detailed specifications:

**Model Structure:**
- **Basic Models (720p):** 10s/15s duration, both 16:9 and 9:16 ratios
- **Pro Models (1080p):** 10s/15s/25s duration, both aspect ratios

Each model includes:
- `id`: Unique identifier (e.g., `sora-2-yijia`)
- `duration`: Video length in seconds
- `aspectRatio`: `16:9` or `9:16`
- `resolution`: Output resolution (`1280x720` or `1920x1080`)
- `price`: Cost per generation
- `endpointType`: API endpoint type (`openai-video` or `openai`)

The default model list contains 9 pre-configured models ranging from ¥0.19 to ¥2.20 per generation.

**Sources:** [services/soraConfigService.ts:18-156]()

### Video Platform API Keys

For the storyboard video generator node, platform-specific keys are stored separately:

```typescript
// Save platform key
saveVideoPlatformApiKey('kling', 'kling-api-key');

// Retrieve platform key
const klingKey = getVideoPlatformApiKey('kling');

// Check if configured
const hasKey = hasVideoPlatformApiKey('kling'); // boolean
```

These keys are stored in the `videoPlatformKeys` object within `sora_storage_config`.

**Sources:** [services/soraConfigService.ts:436-478]()

---

## OSS Configuration and Storage

The system supports three cloud storage providers with automatic fallback to local storage:

### OSS Provider Configuration Flow

```mermaid
graph TB
    GetOSSConfig["getOSSConfig()<br/>soraConfigService:189-215"]
    
    CheckConfig{"Config Valid?<br/>Has required fields?"}
    
    TencentCOS["Tencent COS<br/>Requires: bucket, region,<br/>accessKey, secretKey"]
    
    AliyunOSS["Aliyun OSS<br/>Requires: bucket, region,<br/>accessKey, secretKey"]
    
    ImgBB["ImgBB<br/>Requires: imgbbApiKey<br/>or accessKey"]
    
    ReturnNull["Return null<br/>Triggers local fallback"]
    
    ReturnConfig["Return OSSConfig"]
    
    UploadService["uploadFileToOSS()<br/>ossService:596-639"]
    
    GetOSSConfig --> CheckConfig
    
    CheckConfig -->|provider=tencent| TencentCOS
    CheckConfig -->|provider=aliyun| AliyunOSS
    CheckConfig -->|provider=imgbb| ImgBB
    CheckConfig -->|invalid| ReturnNull
    
    TencentCOS -->|valid| ReturnConfig
    AliyunOSS -->|valid| ReturnConfig
    ImgBB -->|valid| ReturnConfig
    
    TencentCOS -->|invalid| ReturnNull
    AliyunOSS -->|invalid| ReturnNull
    ImgBB -->|empty key| ReturnNull
    
    ReturnConfig --> UploadService
    ReturnNull --> UploadService
```

**Sources:** [services/soraConfigService.ts:186-227](), [services/ossService.ts:596-639]()

### OSS Validation Logic

The `getOSSConfig()` function validates configuration before returning:

**Tencent/Aliyun Validation:**
```typescript
if (!config.accessKey || !config.secretKey || !config.bucket || !config.region) {
  console.warn(`[SoraConfig] ${config.provider} 配置不完整，降级为本地存储`);
  return null;
}
```

**ImgBB Validation:**
```typescript
const apiKey = config.imgbbApiKey || config.accessKey;
if (!apiKey || apiKey.trim() === '') {
  console.warn('[SoraConfig] ImgBB API Key 为空，降级为本地存储');
  return null;
}
```

**Sources:** [services/soraConfigService.ts:196-209]()

### Upload Service Architecture

```mermaid
graph TB
    UploadFile["uploadFileToOSS(file, fileName, config)<br/>ossService:596-639"]
    
    ConvertBlob{"Is String?<br/>base64 or URL"}
    
    FetchBlob["fetch() to Blob<br/>ossService:605-616"]
    
    CheckImage{"Is Image?<br/>isImageBlob()"}
    
    ConvertPNG["convertImageToPNG()<br/>Canvas re-encode<br/>ossService:46-88"]
    
    RouteProvider{"config.provider"}
    
    ImgBBUpload["uploadToImgBB()<br/>API: api.imgbb.com<br/>ossService:214-261"]
    
    TencentUpload["uploadToTencentCOS()<br/>Backend proxy: /api/upload-oss<br/>ossService:100-142"]
    
    AliyunUpload["uploadToAliyunOSS()<br/>Direct upload with HMAC-SHA1<br/>ossService:147-191"]
    
    UploadFile --> ConvertBlob
    ConvertBlob -->|Yes| FetchBlob
    ConvertBlob -->|No| CheckImage
    FetchBlob --> CheckImage
    
    CheckImage -->|Yes, not imgbb| ConvertPNG
    CheckImage -->|No or imgbb| RouteProvider
    ConvertPNG --> RouteProvider
    
    RouteProvider -->|imgbb| ImgBBUpload
    RouteProvider -->|tencent| TencentUpload
    RouteProvider -->|aliyun| AliyunUpload
```

**Sources:** [services/ossService.ts:596-639]()

### Image Format Conversion

To ensure compatibility with Sora API (which rejects WebP and some formats), images are converted to PNG:

```typescript
async function convertImageToPNG(blob: Blob): Promise<Blob> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => {
      const canvas = document.createElement('canvas');
      canvas.width = img.naturalWidth || img.width;
      canvas.height = img.naturalHeight || img.height;
      
      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0);
      
      canvas.toBlob((pngBlob) => {
        resolve(pngBlob);
      }, 'image/png');
    };
  });
}
```

This conversion is **skipped for ImgBB** (which accepts multiple formats) but **applied for Tencent COS and Aliyun OSS**.

**Sources:** [services/ossService.ts:46-88](), [services/ossService.ts:618-629]()

### Local Storage Fallback

When OSS is not configured, the system falls back to local server storage:

```typescript
async function uploadToLocal(
  file: Blob | string,
  fileName: string,
  projectId: string = 'default',
  episodeId: string = 'default',
  type: 'image' | 'video' = 'image'
): Promise<string>
```

This uploads to `http://localhost:3002/api/upload-local` and returns a localhost URL.

**Sources:** [services/ossService.ts:540-591]()

### OSS Connection Testing

The service provides a test function to validate credentials:

```typescript
testOSSConnection(config: OSSConfig, onProgress?: (message: string) => void)
  : Promise<{ success: boolean; url?: string; error?: string }>
```

This:
1. Generates a 100×100 test image with gradient background
2. Uploads to OSS with filename `oss-test-{timestamp}.png`
3. Verifies the uploaded file is accessible (HEAD request)
4. Returns success status and URL

**Sources:** [services/ossService.ts:456-528]()

---

## IndexedDB Caching Strategy

The system uses IndexedDB for caching generated media, with specific policies:

### Cache Usage Policy

| Media Type | Cache Strategy | Reason |
|------------|----------------|--------|
| **Images** | ✅ Cached in IndexedDB | Small size, frequent reuse in UI |
| **Videos (Sora)** | ❌ **DISABLED** | Large files cause main thread blocking |
| **Audio** | ✅ Cached in IndexedDB | Moderate size, workflow reuse |

**Sora Video Caching Disabled:**

```typescript
async function saveVideoToDatabase(
  videoUrl: string, 
  taskId: string, 
  taskNumber: number, 
  soraPrompt: string
): Promise<string> {
  // 直接返回 taskId，不保存到 IndexedDB 避免阻塞主线程
  return taskId;
}
```

The application uses direct URLs from video providers instead of caching large video files.

**Sources:** [App.tsx:79-82]()

### Cache Checking Functions

Helper functions check cache before regenerating:

```typescript
checkImageNodeCache(nodeId: string): Promise<string | null>
checkVideoNodeCache(nodeId: string): Promise<string | null>
checkAudioNodeCache(nodeId: string): Promise<string | null>
```

These query IndexedDB by node ID and return cached URLs if available.

**Sources:** [App.tsx:23]()

---

## Sync Middleware and Cloud Persistence

The application supports optional cloud synchronization with backend database:

### Sync Architecture

```mermaid
graph TB
    EditorStore["EditorStore<br/>Zustand State<br/>nodes, connections, groups"]
    
    SyncMiddleware["syncMiddleware<br/>initSync()<br/>setSyncProjectId()<br/>setOnlineStatus()"]
    
    CheckAPI["isApiAvailable()<br/>api.ts"]
    
    BackendAPI["Backend API<br/>localhost:3001<br/>/api/projects"]
    
    LocalState["LocalStorage<br/>Fallback state"]
    
    ProjectDB["PostgreSQL/SQLite<br/>projects table<br/>nodes, connections"]
    
    EditorStore --> SyncMiddleware
    SyncMiddleware --> CheckAPI
    
    CheckAPI -->|Online| BackendAPI
    CheckAPI -->|Offline| LocalState
    
    BackendAPI --> ProjectDB
    
    SyncMiddleware -.auto-sync.-> BackendAPI
```

**Sources:** [App.tsx:40-41](), [App.tsx:241-312]()

### Initialization Flow

On application startup, the sync system:

1. **Checks API availability** via `initSync()`
2. **Loads projects** from backend via `getProjects()`
3. **Creates default project** if none exist via `createProject()`
4. **Sets sync project ID** via `setSyncProjectId(projectId)`
5. **Loads project data** via `getProject(projectId)`
6. **Populates canvas** with nodes/connections/groups

If backend is unavailable:
- Sets `onlineStatus` to `false`
- Displays empty canvas
- User can work locally (no sync)

**Sources:** [App.tsx:241-312]()

### Configuration Storage Reconnection

For local file storage configuration:

```typescript
const checkStorageConfig = () => {
  const savedConfig = JSON.parse(localStorage.getItem('fileStorageConfig') || '{}');
  if (savedConfig.enabled && savedConfig.rootPath) {
    setStorageReconnectNeeded(true); // Show UI badge
  }
};
```

This checks if user has previously configured local file storage and indicates reconnection is needed.

**Sources:** [App.tsx:315-327]()

---

## Configuration Service APIs

### Core Configuration Functions

**LLM Configuration:**
- `localStorage.getItem('GEMINI_API_KEY')`
- `localStorage.getItem('LLM_API_PROVIDER')`
- `localStorage.getItem('YUNWU_API_KEY')`

**Sora Configuration:**
- `getSoraStorageConfig(): SoraStorageConfig`
- `saveSoraStorageConfig(config: SoraStorageConfig): void`
- `getSoraProvider(): SoraProviderType`
- `saveSoraProvider(provider: SoraProviderType): void`
- `getProviderApiKey(): string | null`
- `saveProviderApiKey(provider, apiKey): void`

**OSS Configuration:**
- `getOSSConfig(): OSSConfig | null`
- `saveOSSConfig(config: OSSConfig): void`
- `testOSSConnection(config, onProgress): Promise<Result>`

**Sora Models:**
- `getSoraModels(): SoraModel[]`
- `getSoraModelById(modelId): SoraModel | undefined`

**Video Platforms:**
- `getVideoPlatformApiKey(platformCode): string | null`
- `saveVideoPlatformApiKey(platformCode, apiKey): void`
- `hasVideoPlatformApiKey(platformCode): boolean`

**Sources:** [services/soraConfigService.ts:158-478]()

---

## Configuration Best Practices

### API Key Security

1. **Browser-local storage only:** No keys are transmitted to backend except during API calls to service providers
2. **Validation before save:** All keys validated by querying provider's model list endpoint
3. **Provider isolation:** Each provider uses dedicated localStorage keys
4. **Empty key checks:** OSS config returns `null` if API key is empty, triggering local fallback

### Multi-Provider Strategy

1. **Unified interfaces:** `getProviderApiKey()` abstracts provider differences
2. **Backward compatibility:** Sutu provider supports legacy `apiKey` field
3. **Independent configuration:** Each provider can be configured independently
4. **Runtime switching:** Change active provider without losing other provider configurations

### Storage Fallback Chain

The system implements graceful degradation:

```
Cloud Storage (OSS) → Local Server Storage → IndexedDB Cache → In-memory URLs
```

Each layer can independently fail without breaking the application.

**Sources:** [services/soraConfigService.ts:189-215](), [services/ossService.ts:540-591]()

---

