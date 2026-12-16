<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 6 Data Persistence · fetched 2026-12-14 -->

# Data Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts](apps/webuiapps/src/lib/__tests__/chatHistoryStorage.test.ts)
- [apps/webuiapps/src/lib/chatHistoryStorage.ts](apps/webuiapps/src/lib/chatHistoryStorage.ts)
- [apps/webuiapps/vite.config.ts](apps/webuiapps/vite.config.ts)

</details>



OpenRoom implements a dual-layer persistence strategy that combines filesystem-based storage with browser localStorage caching. All data is stored in the `~/.openroom/` directory on the host filesystem, with localStorage serving as both a cache for faster access and an offline fallback mechanism. Custom Vite plugins act as the backend API layer, intercepting HTTP requests and performing file I/O operations.

For information about how the AI agent interacts with stored data, see [Tool Execution System](#5.2). For details about how session paths isolate data between different character-mod combinations, see [Session-based Storage](#6.1).

---

## Storage Architecture Overview

The persistence layer is implemented as a set of custom Vite plugins that expose REST-like API endpoints to the frontend. Each plugin handles a specific data domain (configuration, characters, mods, session files) and performs file operations on the host filesystem.

### Dual-Layer Persistence Strategy

```mermaid
graph TB
    subgraph Frontend["Frontend Layer"]
        Components["React Components"]
        Hooks["State Management Hooks"]
    end
    
    subgraph Cache["Browser Cache Layer"]
        LS["localStorage"]
        LSConfig["llm-config cache"]
        LSChars["characters cache"]
        LSMods["mods cache"]
        LSChat["chat history cache"]
    end
    
    subgraph VitePlugins["Vite Plugin API Layer"]
        LLMConfigAPI["/api/llm-config<br/>llmConfigPlugin()"]
        CharsAPI["/api/characters<br/>jsonFilePlugin()"]
        ModsAPI["/api/mods<br/>jsonFilePlugin()"]
        SessionAPI["/api/session-data<br/>sessionDataPlugin()"]
        ResetAPI["/api/session-reset<br/>sessionDataPlugin()"]
    end
    
    subgraph Filesystem["Host Filesystem"]
        OpenRoomDir["~/.openroom/"]
        ConfigJSON["config.json"]
        CharsJSON["characters.json"]
        ModsJSON["mods.json"]
        SessionsDir["sessions/{charId}/{modId}/"]
        ChatJSON["chat.json"]
        AppsDir["apps/"]
        MemoriesDir["memories/"]
    end
    
    Components --> Hooks
    Hooks -->|"fetch()"| VitePlugins
    Hooks <-->|"Read/Write"| Cache
    
    VitePlugins <-->|"fs.readFileSync()<br/>fs.writeFileSync()"| Filesystem
    
    Cache -.->|"Fallback on<br/>API failure"| Components
    
    OpenRoomDir --> ConfigJSON
    OpenRoomDir --> CharsJSON
    OpenRoomDir --> ModsJSON
    OpenRoomDir --> SessionsDir
    SessionsDir --> ChatJSON
    SessionsDir --> AppsDir
    SessionsDir --> MemoriesDir
    
    LLMConfigAPI --> ConfigJSON
    CharsAPI --> CharsJSON
    ModsAPI --> ModsJSON
    SessionAPI --> SessionsDir
    ResetAPI --> SessionsDir
```

**Sources:** [apps/webuiapps/vite.config.ts:14-17](), [apps/webuiapps/vite.config.ts:393-399]()

---

## Filesystem Directory Structure

All persistent data is stored under the `~/.openroom/` directory in the user's home directory. The structure is organized hierarchically to separate configuration data from session-specific data.

### Directory Layout

| Path | Purpose | Managed By |
|------|---------|------------|
| `~/.openroom/config.json` | LLM and image generation configuration | `llmConfigPlugin()` |
| `~/.openroom/characters.json` | Character collection definitions | `jsonFilePlugin('characters', ...)` |
| `~/.openroom/mods.json` | Mod (story) collection definitions | `jsonFilePlugin('mods', ...)` |
| `~/.openroom/sessions/{charId}/{modId}/chat.json` | Chat history for specific character-mod session | `sessionDataPlugin()` |
| `~/.openroom/sessions/{charId}/{modId}/apps/` | Application-specific files scoped to session | `sessionDataPlugin()` |
| `~/.openroom/sessions/{charId}/{modId}/memories/` | AI agent memories for session | `sessionDataPlugin()` |
| `~/.openroom/logs/debug-*.log` | Debug logs from browser | `logServerPlugin()` |

**Sources:** [apps/webuiapps/vite.config.ts:14-17]()

---

## Vite Plugin API Architecture

The backend API layer is implemented as custom Vite plugins that intercept HTTP requests during development. Each plugin registers middleware handlers for specific route patterns.

### Plugin Registration and Initialization

```mermaid
graph TB
    ViteCore["Vite Dev Server<br/>Port 3000"]
    
    subgraph PluginFactory["Plugin Factory Functions"]
        llmConfigPlugin["llmConfigPlugin()<br/>Returns Plugin"]
        sessionDataPlugin["sessionDataPlugin()<br/>Returns Plugin"]
        jsonFilePlugin["jsonFilePlugin(name, apiPath, filePath)<br/>Generic factory"]
        logServerPlugin["logServerPlugin()<br/>Returns Plugin"]
        llmProxyPlugin["llmProxyPlugin()<br/>Returns Plugin"]
    end
    
    subgraph PluginInstances["Plugin Instances"]
        LLMConfig["llm-config plugin<br/>Route: /api/llm-config"]
        SessionData["session-data plugin<br/>Routes: /api/session-data<br/>/api/session-reset"]
        Characters["characters plugin<br/>Route: /api/characters"]
        Mods["mods plugin<br/>Route: /api/mods"]
        LogServer["log-server plugin<br/>Route: /api/log"]
        LLMProxy["llm-proxy plugin<br/>Route: /api/llm-proxy"]
    end
    
    ViteConfig["vite.config.ts<br/>plugins array"]
    
    ViteConfig --> llmConfigPlugin
    ViteConfig --> sessionDataPlugin
    ViteConfig --> jsonFilePlugin
    ViteConfig --> logServerPlugin
    ViteConfig --> llmProxyPlugin
    
    llmConfigPlugin --> LLMConfig
    sessionDataPlugin --> SessionData
    jsonFilePlugin --> Characters
    jsonFilePlugin --> Mods
    logServerPlugin --> LogServer
    llmProxyPlugin --> LLMProxy
    
    LLMConfig --> ViteCore
    SessionData --> ViteCore
    Characters --> ViteCore
    Mods --> ViteCore
    LogServer --> ViteCore
    LLMProxy --> ViteCore
```

**Sources:** [apps/webuiapps/vite.config.ts:393-399](), [apps/webuiapps/vite.config.ts:20-69](), [apps/webuiapps/vite.config.ts:76-234]()

### Plugin Middleware Pattern

Each plugin implements a `configureServer` hook that registers Express-style middleware:

| Plugin Method | Signature | Purpose |
|---------------|-----------|---------|
| `configureServer(server)` | `(server: ViteDevServer) => void` | Registers middleware during Vite startup |
| `server.middlewares.use(route, handler)` | `(route: string, handler: RequestHandler) => void` | Adds route handler to middleware stack |

The handler receives `(req, res)` and must:
1. Parse the request (query params, body, headers)
2. Perform file operations using Node.js `fs` module
3. Send response with appropriate status code and content type

**Sources:** [apps/webuiapps/vite.config.ts:23-67](), [apps/webuiapps/vite.config.ts:79-232]()

---

## Configuration Persistence

Three types of configuration data are persisted as JSON files in the `~/.openroom/` directory:

### LLM Configuration Plugin

The `llmConfigPlugin()` handles LLM and image generation configuration at `/api/llm-config`.

**API Endpoints:**

| Method | Route | File Path | Operation |
|--------|-------|-----------|-----------|
| GET | `/api/llm-config` | `~/.openroom/config.json` | Read configuration, returns `{}` if not exists |
| POST | `/api/llm-config` | `~/.openroom/config.json` | Write configuration (validates JSON) |

**Implementation Details:**

```mermaid
sequenceDiagram
    participant Frontend
    participant Plugin as "llmConfigPlugin middleware"
    participant FS as "Node.js fs module"
    participant Disk as "~/.openroom/config.json"
    
    Note over Frontend,Disk: GET /api/llm-config
    Frontend->>Plugin: fetch('/api/llm-config')
    Plugin->>FS: fs.existsSync(LLM_CONFIG_FILE)
    alt File exists
        Plugin->>FS: fs.readFileSync(LLM_CONFIG_FILE, 'utf-8')
        FS->>Disk: Read file
        Disk-->>FS: JSON content
        FS-->>Plugin: JSON string
        Plugin-->>Frontend: 200 OK + JSON
    else File not exists
        Plugin-->>Frontend: 200 OK + "{}"
    end
    
    Note over Frontend,Disk: POST /api/llm-config
    Frontend->>Plugin: fetch('/api/llm-config', {method: 'POST', body: JSON})
    Plugin->>Plugin: Accumulate request body chunks
    Plugin->>Plugin: JSON.parse(body) - Validate
    Plugin->>FS: fs.mkdirSync('~/.openroom', {recursive: true})
    Plugin->>FS: fs.writeFileSync(LLM_CONFIG_FILE, body, 'utf-8')
    FS->>Disk: Write file
    Plugin-->>Frontend: 200 OK + {"ok": true}
```

**Sources:** [apps/webuiapps/vite.config.ts:14](), [apps/webuiapps/vite.config.ts:20-69]()

### Generic JSON File Plugin

The `jsonFilePlugin()` factory creates plugins for `characters.json` and `mods.json` using the same pattern:

**Factory Signature:**
```typescript
function jsonFilePlugin(name: string, apiPath: string, filePath: string): Plugin
```

**Usage:**
- `jsonFilePlugin('characters', '/api/characters', CHARACTERS_FILE)` → Manages `~/.openroom/characters.json`
- `jsonFilePlugin('mods', '/api/mods', MODS_FILE)` → Manages `~/.openroom/mods.json`

**API Operations:**
- GET: Read JSON file, return `{}` if not exists
- POST: Validate and write JSON file
- Other methods: 405 Method Not Allowed

**Sources:** [apps/webuiapps/vite.config.ts:16-17](), [apps/webuiapps/vite.config.ts:321-369](), [apps/webuiapps/vite.config.ts:398-399]()

---

## Session-Based Data Isolation

The session data plugin implements a hierarchical storage system where each character-mod combination gets an isolated directory for all session-specific data.

### Session Path Construction

Session paths follow the pattern: `{charId}/{modId}`

The `buildSessionPath()` helper constructs these paths:

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:26-28]()

```typescript
export function buildSessionPath(charId: string, modId: string): string {
  return `${charId}/${modId}`;
}
```

### Session Data Plugin API

The `sessionDataPlugin()` exposes two routes for session file operations:

| Route | Methods | Purpose |
|-------|---------|---------|
| `/api/session-data?path={sessionPath}/...` | GET, POST, DELETE | File operations within session directory |
| `/api/session-data?path={sessionPath}/...&action=list` | GET | List directory contents |
| `/api/session-reset?path={sessionPath}` | DELETE | Recursively delete entire session directory |

### Session File Operations Flow

```mermaid
graph TB
    Request["HTTP Request<br/>?path=charId/modId/apps/file.json"]
    
    ParseURL["Parse URL<br/>Extract 'path' query param"]
    
    Sanitize["Sanitize Path<br/>Remove special chars<br/>Replace '..' with ''<br/>Result: safePath"]
    
    BuildPath["Build Filesystem Path<br/>join(SESSIONS_DIR, safePath)"]
    
    subgraph Operations["Operation by HTTP Method"]
        GET["GET: Read File<br/>Return binary for images/videos<br/>Return text for others"]
        POST["POST: Write File<br/>Create directories if needed<br/>Handle binary/text based on Content-Type"]
        DELETE["DELETE: Remove File<br/>fs.unlinkSync(filePath)"]
        LIST["GET + action=list:<br/>List Directory<br/>Return array of {path, type, size}"]
    end
    
    Response["HTTP Response<br/>200 OK or 500 Error"]
    
    Request --> ParseURL
    ParseURL --> Sanitize
    Sanitize --> BuildPath
    BuildPath --> Operations
    Operations --> Response
```

**Sources:** [apps/webuiapps/vite.config.ts:76-198]()

### Path Sanitization

The plugin sanitizes all paths to prevent directory traversal attacks:

```typescript
// Only allow alphanumeric, underscore, hyphen, dot, forward slash
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
const filePath = join(SESSIONS_DIR, safePath);
```

**Source:** [apps/webuiapps/vite.config.ts:94-95]()

### Directory Listing Implementation

When `action=list` is specified, the plugin returns directory contents as JSON:

**Response Structure:**
```typescript
{
  files: Array<{
    path: string,      // Full path relative to sessions dir
    type: 0 | 1,       // 0 = file, 1 = directory
    size: number       // Size in bytes (0 for directories)
  }>,
  not_exists: boolean  // true if directory doesn't exist
}
```

**Sources:** [apps/webuiapps/vite.config.ts:98-117]()

### Binary File Support

The plugin detects binary files by extension and serves them with appropriate MIME types:

| Extension | MIME Type |
|-----------|-----------|
| `.png` | `image/png` |
| `.jpg`, `.jpeg` | `image/jpeg` |
| `.gif` | `image/gif` |
| `.webp` | `image/webp` |
| `.svg` | `image/svg+xml` |
| `.mp4` | `video/mp4` |
| `.webm` | `video/webm` |

**Sources:** [apps/webuiapps/vite.config.ts:123-138]()

### Session Reset Operation

The `/api/session-reset` route provides atomic deletion of entire session directories:

**Request:**
```http
DELETE /api/session-reset?path={charId}/{modId}
```

**Implementation:**
```typescript
fs.rmSync(targetDir, { recursive: true, force: true });
```

**Sources:** [apps/webuiapps/vite.config.ts:200-231]()

---

## Chat History Persistence

Chat history is stored per session in `~/.openroom/sessions/{charId}/{modId}/chat.json`. The data structure includes both display messages (UI representation) and chat history (LLM conversation context).

### Chat History Data Structure

```mermaid
classDiagram
    class ChatHistoryData {
        +number version
        +number savedAt
        +DisplayMessage[] messages
        +ChatMessage[] chatHistory
        +string[] suggestedReplies
    }
    
    class DisplayMessage {
        +string id
        +string role
        +string content
        +string imageUrl
    }
    
    class ChatMessage {
        +string role
        +string content
        +ToolCall[] tool_calls
        +string tool_call_id
        +string name
    }
    
    ChatHistoryData --> DisplayMessage : "UI display list"
    ChatHistoryData --> ChatMessage : "LLM context"
```

**Type Definitions:**

| Type | Fields | Purpose |
|------|--------|---------|
| `DisplayMessage` | `id`, `role`, `content`, `imageUrl?` | User-facing message display in chat UI |
| `ChatMessage` | `role`, `content`, `tool_calls?`, `tool_call_id?`, `name?` | LLM API conversation history format |
| `ChatHistoryData` | `version`, `savedAt`, `messages`, `chatHistory`, `suggestedReplies?` | Complete session state snapshot |

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:10-23]()

### Chat History API Functions

The `chatHistoryStorage` module provides async functions for persistence:

```mermaid
graph LR
    subgraph Module["chatHistoryStorage.ts"]
        buildSessionPath["buildSessionPath(charId, modId)<br/>Returns: string"]
        loadChatHistory["loadChatHistory(sessionPath)<br/>Returns: Promise&lt;ChatHistoryData | null&gt;"]
        saveChatHistory["saveChatHistory(sessionPath, messages, chatHistory, suggestedReplies?)<br/>Returns: Promise&lt;void&gt;"]
        clearChatHistory["clearChatHistory(sessionPath)<br/>Returns: Promise&lt;void&gt;"]
    end
    
    subgraph API["Backend API"]
        SessionDataAPI["/api/session-data<br/>?path={sessionPath}/chat/chat.json"]
    end
    
    loadChatHistory -->|"GET"| SessionDataAPI
    saveChatHistory -->|"POST"| SessionDataAPI
    clearChatHistory -->|"DELETE"| SessionDataAPI
```

**Sources:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:26-87]()

### Load Chat History Implementation

The `loadChatHistory()` function fetches data from the backend API:

**Flow:**
1. Construct API URL: `/api/session-data?path={sessionPath}/chat/chat.json`
2. Send GET request
3. If response is OK and version is 1, return parsed data
4. Otherwise return `null`

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:36-49]()

### Save Chat History Implementation

The `saveChatHistory()` function persists the complete session state:

**Flow:**
1. Construct `ChatHistoryData` object with current timestamp
2. Send POST request with JSON body
3. Silently ignore failures (graceful degradation)

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:56-79]()

### Clear Chat History Implementation

The `clearChatHistory()` function removes the chat history file:

**Flow:**
1. Send DELETE request to API
2. Silently ignore failures

**Source:** [apps/webuiapps/src/lib/chatHistoryStorage.ts:81-87]()

---

## LocalStorage Caching Strategy

While the Vite plugins provide the authoritative source of truth on the filesystem, localStorage serves as a browser-side cache and offline fallback mechanism. This dual-layer approach provides:

1. **Performance:** Fast synchronous reads from localStorage for initial page load
2. **Offline Support:** Application continues functioning when API is unavailable
3. **Resilience:** Graceful degradation if filesystem operations fail

### Cache Synchronization Pattern

The typical pattern used throughout the codebase:

1. **Load:** Try API first, fall back to localStorage if unavailable
2. **Save:** Write to both localStorage (synchronous) and API (asynchronous)
3. **Clear:** Remove from both localStorage and API

This pattern ensures that:
- UI remains responsive during API operations
- Data persists across browser restarts
- Changes are eventually consistent with filesystem

**Sources:** Based on patterns observed in [apps/webuiapps/src/lib/chatHistoryStorage.ts]() and overall architecture

---

## Error Handling and Resilience

All persistence operations follow a fail-safe pattern:

### Error Handling Principles

| Scenario | Behavior | Rationale |
|----------|----------|-----------|
| API unavailable on load | Return cached data from localStorage | Offline-first: app should work without backend |
| API unavailable on save | Write to localStorage only | Changes preserved in browser, sync when API returns |
| Invalid JSON in stored data | Return `null` or default value | Prevent crashes from corrupted data |
| Path traversal attempt | Sanitize path, reject invalid chars | Security: prevent filesystem access outside sessions |
| File not found on GET | Return `{}` or empty response | Treat missing data as initialization state |

### Validation and Safety

The plugin layer validates data before persistence:

**JSON Validation:**
```typescript
// Parse before writing to catch malformed JSON
JSON.parse(body);
fs.writeFileSync(filePath, body, 'utf-8');
```

**Path Sanitization:**
```typescript
const safePath = relPath.replace(/[^a-zA-Z0-9_\-./]/g, '_').replace(/\.\./g, '');
```

**Directory Creation:**
```typescript
fs.mkdirSync(dir, { recursive: true });
```

**Sources:** [apps/webuiapps/vite.config.ts:50-53](), [apps/webuiapps/vite.config.ts:94](), [apps/webuiapps/vite.config.ts:161]()

---

## Storage Capacity and Limits

The dual-layer architecture has different constraints:

### Filesystem Storage
- **Limit:** Constrained by disk space (typically gigabytes)
- **Best For:** Large files, long-term persistence, binary assets
- **Location:** `~/.openroom/` directory

### LocalStorage
- **Limit:** ~5-10 MB per origin (browser-dependent)
- **Best For:** Configuration, small state caching, fallback data
- **Considerations:** Can fill up quickly with chat histories and image URLs

The session-based isolation naturally prevents unbounded growth by:
1. Each character-mod combination gets its own directory
2. Users typically interact with one session at a time
3. Session reset operation provides cleanup mechanism

**Sources:** Based on web standards and architecture analysis

---

