<!-- source: DeepWiki mcp.deepwiki.com · repo YILS-LIN/short-video-factory · page 4 Core Infrastructure · fetched 2026-11-17 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [electron/ffmpeg/index.ts](electron/ffmpeg/index.ts)
- [electron/ffmpeg/types.ts](electron/ffmpeg/types.ts)
- [electron/ipc.ts](electron/ipc.ts)
- [electron/tts/index.ts](electron/tts/index.ts)

</details>



## Purpose and Scope

This document describes the foundational systems that enable video generation in the AI Short Video Factory application. These infrastructure components operate in the Electron main process and provide core capabilities including video processing, speech synthesis, data persistence, and localization.

The core infrastructure consists of four primary systems:

1. **FFmpeg Integration** - Video and audio processing engine
2. **Edge TTS Integration** - Speech synthesis and caption generation
3. **Database Layer** - SQLite-based configuration and data persistence
4. **Internationalization System** - Multi-language support across processes

For information about how these systems are coordinated during video generation, see [Video Generation Pipeline](#3). For details on the IPC communication layer that exposes these services to the renderer process, see [Inter-Process Communication](#2.4).

---

## Infrastructure Overview

### Architecture and Component Relationships

**Component Dependency Graph**

```mermaid
graph TB
    subgraph "Main Process Infrastructure"
        IPC["ipc.ts<br/>IPC Handler Registry"]
        
        subgraph "Video Processing"
            FFmpeg["ffmpeg/index.ts<br/>renderVideo()<br/>executeFFmpeg()"]
            FFmpegStatic["ffmpeg-static<br/>Native Binary"]
            FFmpegTypes["ffmpeg/types.ts<br/>RenderVideoParams<br/>ExecuteFFmpegResult"]
        end
        
        subgraph "Speech Synthesis"
            TTS["tts/index.ts<br/>edgeTtsSynthesizeToFile()<br/>edgeTtsGetVoiceList()"]
            EdgeTTSLib["lib/edge-tts<br/>EdgeTTS Class"]
            TempFiles["getTempTtsVoiceFilePath()"]
        end
        
        subgraph "Data Persistence"
            SQLite["sqlite.ts<br/>sqQuery()<br/>sqInsert()<br/>sqUpdate()"]
            DBFile[("app.db<br/>SQLite Database")]
        end
        
        subgraph "Localization"
            I18nMain["i18n (Main)<br/>Menu Translations"]
            LocaleFiles["locales/*/common.json"]
        end
        
        subgraph "File System"
            FileOps["fs/path modules<br/>Directory Operations"]
            TempDir["Temp Directory<br/>app.getPath('temp')"]
            UserData["User Data<br/>app.getPath('userData')"]
        end
    end
    
    IPC -->|"render-video"| FFmpeg
    IPC -->|"edge-tts-synthesize-to-file"| TTS
    IPC -->|"sqlite-query/insert/update"| SQLite
    
    FFmpeg -->|spawn| FFmpegStatic
    FFmpeg -->|uses| FFmpegTypes
    FFmpeg -->|reads audio from| TempFiles
    
    TTS -->|uses| EdgeTTSLib
    TTS -->|writes to| TempDir
    TTS -->|exports| TempFiles
    
    SQLite -->|reads/writes| DBFile
    DBFile -->|stored in| UserData
    
    I18nMain -->|loads| LocaleFiles
    
    TempFiles -->|cleanup on| FileOps
```

**Sources:** [electron/ipc.ts:1-121](), [electron/ffmpeg/index.ts:1-244](), [electron/tts/index.ts:1-74]()

### IPC Handler Registration

The `initIPC()` function in [electron/ipc.ts:23-121]() registers all infrastructure handlers that expose main process capabilities to the renderer:

| Handler Channel | Target Function | Purpose |
|-----------------|----------------|---------|
| `sqlite-query` | `sqQuery()` | Execute SELECT queries |
| `sqlite-insert` | `sqInsert()` | Insert new records |
| `sqlite-update` | `sqUpdate()` | Update existing records |
| `sqlite-delete` | `sqDelete()` | Delete records |
| `sqlite-bulk-insert-or-update` | `sqBulkInsertOrUpdate()` | Batch operations |
| `edge-tts-get-voice-list` | `edgeTtsGetVoiceList()` | Retrieve available voices |
| `edge-tts-synthesize-to-base64` | `edgeTtsSynthesizeToBase64()` | Synthesize to Base64 string |
| `edge-tts-synthesize-to-file` | `edgeTtsSynthesizeToFile()` | Synthesize to file with captions |
| `render-video` | `renderVideo()` | Execute FFmpeg rendering |
| `select-folder` | `dialog.showOpenDialog()` | Native folder picker |
| `list-files-from-folder` | `fs.promises.readdir()` | List directory contents |
| `open-external` | `shell.openExternal()` | Open URLs in browser |

**Sources:** [electron/ipc.ts:24-120]()

---

## FFmpeg Integration

### Binary Management and Path Resolution

The FFmpeg binary is managed through the `ffmpeg-static` package. The path resolution logic handles both development and production environments:

```typescript
const ffmpegPath: string = VITE_DEV_SERVER_URL
  ? require('ffmpeg-static')
  : (require('ffmpeg-static') as string).replace('app.asar', 'app.asar.unpacked')
```

In development mode, the binary is loaded directly from `node_modules`. In production, Electron packages the app into an `app.asar` archive, but native binaries must remain unpacked. The path transformation at [electron/ffmpeg/index.ts:12-14]() ensures the binary is accessed from `app.asar.unpacked`.

**Binary Validation**

On Windows, the `validateExecutables()` function at [electron/ffmpeg/index.ts:218-231]() verifies:
- Binary file exists at the resolved path
- Execute permissions are set (Unix-like systems only)

**Cross-Platform Considerations**

| Platform | Binary Format | Special Handling |
|----------|---------------|------------------|
| Windows | `ffmpeg.exe` | No execute permission check |
| macOS | Universal binary (arm64+x64) | Created via `lipo-ffmpeg.js` script |
| Linux | ELF binary | Standard permissions required |

**Sources:** [electron/ffmpeg/index.ts:10-14](), [electron/ffmpeg/index.ts:218-231]()

### Video Rendering Pipeline

**FFmpeg Command Construction Flow**

```mermaid
sequenceDiagram
    participant Caller as "IPC Handler"
    participant RenderVideo as "renderVideo()"
    participant CmdBuilder as "Command Builder"
    participant FilterGen as "Filter Generator"
    participant Execute as "executeFFmpeg()"
    participant FFmpegBin as "ffmpeg-static"
    participant FS as "File System"
    
    Caller->>RenderVideo: RenderVideoParams + callbacks
    
    Note over RenderVideo: Parameter Validation
    RenderVideo->>RenderVideo: Check outputPath directory exists
    RenderVideo->>RenderVideo: generateUniqueFileName()
    
    Note over RenderVideo,CmdBuilder: Input Configuration
    RenderVideo->>CmdBuilder: Add video inputs (-i)
    RenderVideo->>CmdBuilder: Add voice audio (-i)
    RenderVideo->>CmdBuilder: Add BGM audio (-i, optional)
    
    Note over FilterGen: Filter Complex Generation
    RenderVideo->>FilterGen: Build video filters
    FilterGen->>FilterGen: trim + setpts + scale + pad
    FilterGen->>FilterGen: concat videos
    FilterGen->>FilterGen: add subtitles
    FilterGen->>FilterGen: volume adjustments
    FilterGen->>FilterGen: amix audio streams
    
    RenderVideo->>CmdBuilder: Add -filter_complex
    RenderVideo->>CmdBuilder: Add -map outputs
    RenderVideo->>CmdBuilder: Add encoding params
    
    RenderVideo->>Execute: executeFFmpeg(args, options)
    Execute->>FFmpegBin: spawn(ffmpegPath, args)
    
    loop Progress Updates
        FFmpegBin->>Execute: stdout data
        Execute->>Execute: parseProgress()
        Execute->>Caller: onProgress(percent)
    end
    
    FFmpegBin->>FS: Write output video
    FFmpegBin->>Execute: close event (code 0)
    Execute->>Caller: ExecuteFFmpegResult
    
    RenderVideo->>FS: Cleanup temp audio/subtitle files
```

**Sources:** [electron/ffmpeg/index.ts:26-158](), [electron/ffmpeg/index.ts:160-216]()

### Filter Complex Architecture

The `renderVideo()` function builds a sophisticated FFmpeg filter graph at [electron/ffmpeg/index.ts:72-108](). The filter pipeline consists of five stages:

**1. Video Segment Processing** [electron/ffmpeg/index.ts:76-85]()

For each video input, applies the following filter chain:
```
[N:v]trim=start=X:end=Y,setpts=PTS-STARTPTS,scale=W:H:force_original_aspect_ratio=decrease,pad=W:H:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p,setsar=1[vN]
```

| Filter | Purpose |
|--------|---------|
| `trim` | Extract time range `[start, end]` |
| `setpts=PTS-STARTPTS` | Reset timestamps to start at 0 |
| `scale` | Resize maintaining aspect ratio |
| `pad` | Add letterboxing to match output size |
| `fps=30` | Normalize frame rate |
| `format=yuv420p` | Ensure compatible color space |
| `setsar=1` | Set square aspect ratio |

**2. Video Concatenation** [electron/ffmpeg/index.ts:88]()

```
[v0][v1][v2]...concat=n=N:v=1:a=0[vconcat]
```
Joins all processed video segments into a single stream.

**3. Output Normalization** [electron/ffmpeg/index.ts:91]()

```
[vconcat]fps=30,format=yuv420p,setpts=PTS-STARTPTS[vout]
```
Reapplies frame rate and color space settings after concatenation.

**4. Subtitle Overlay** [electron/ffmpeg/index.ts:94]()

```
[vout]subtitles=path/to/file.srt[with_subs]
```
Burns subtitle captions from the SRT file generated by Edge TTS. Colons in the path are escaped as `\\:` to prevent filter syntax errors.

**5. Audio Mixing** [electron/ffmpeg/index.ts:97-105]()

Voice audio volume is amplified by 2x, BGM volume is reduced to 0.5x, then mixed:
```
[N:a]volume=2[voice]
[N+1:a]volume=0.5[bgm]
[voice][bgm]amix=inputs=2:duration=longest[aout]
```

**Encoding Parameters**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-c:v libx264` | H.264 codec | Maximum compatibility |
| `-preset medium` | Encoding speed | Balance quality/speed |
| `-crf 23` | Quality level | Standard quality (~95% perceptual) |
| `-r 30` | Frame rate | 30 fps output |
| `-c:a aac` | Audio codec | AAC for compatibility |
| `-b:a 128k` | Audio bitrate | Standard quality stereo |
| `-fps_mode cfr` | Constant frame rate | Consistent playback |
| `-progress pipe:1` | Progress output | Enable progress monitoring |

**Sources:** [electron/ffmpeg/index.ts:72-136]()

### Progress Tracking and Cancellation

**Progress Parsing**

The `parseProgress()` function at [electron/ffmpeg/index.ts:233-243]() extracts time information from FFmpeg's stderr output. It searches for patterns like:

```
time=00:00:05.00
```

And converts to seconds: `hours * 3600 + minutes * 60 + seconds`

The `executeFFmpeg()` function at [electron/ffmpeg/index.ts:183-188]() processes stdout data and invokes the progress callback, capping values at 99% until completion.

**Abort Signal Support**

Rendering can be cancelled via an `AbortSignal` passed in options. The signal listener at [electron/ffmpeg/index.ts:210-214]() kills the FFmpeg child process with `SIGTERM` when triggered.

The IPC handler at [electron/ipc.ts:106-120]() creates an `AbortController` and listens for the `cancel-render-video` event to abort in-progress renders.

**Sources:** [electron/ffmpeg/index.ts:160-216](), [electron/ffmpeg/index.ts:233-243](), [electron/ipc.ts:106-120]()

### Type Definitions

**RenderVideoParams Interface**

Located at [electron/ffmpeg/types.ts:1-9]():

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `videoFiles` | `string[]` | Yes | Absolute paths to video inputs |
| `timeRanges` | `[string, string][]` | Yes | `[start, end]` tuples in seconds |
| `audioFiles.voice` | `string` | No | Path to voice audio (defaults to temp TTS file) |
| `audioFiles.bgm` | `string` | No | Path to background music |
| `subtitleFile` | `string` | No | Path to SRT file (defaults to temp TTS SRT) |
| `outputSize` | `{width, height}` | Yes | Output video dimensions |
| `outputPath` | `string` | Yes | Destination path for rendered video |
| `outputDuration` | `string` | No | Maximum duration (FFmpeg `-t` format) |

**ExecuteFFmpegResult Interface**

Located at [electron/ffmpeg/types.ts:11-15]():

| Field | Type | Description |
|-------|------|-------------|
| `stdout` | `string` | Standard output (progress data) |
| `stderr` | `string` | Standard error (FFmpeg logs) |
| `code` | `number` | Exit code (0 = success) |

**Sources:** [electron/ffmpeg/types.ts:1-15]()

---

## Edge TTS Integration

### Temporary File Management

**File Path Generation**

The TTS module creates temporary files with a timestamp-based naming scheme to avoid conflicts:

```typescript
const setupTime = new Date().getTime()

export function getTempTtsVoiceFilePath() {
  return path.join(getAppTempPath(), `temp-tts-voice-${setupTime}.mp3`).replace(/\\/g, '/')
}
```

The `setupTime` constant at [electron/tts/index.ts:14]() captures the module initialization time. The function at [electron/tts/index.ts:16-18]() generates paths like:

```
/path/to/temp/short-video-factory/temp-tts-voice-1234567890.mp3
```

Path separators are normalized to forward slashes for cross-platform compatibility.

**Cleanup Lifecycle**

```mermaid
graph TB
    AppStart["Application Start"]
    CreateTemp["Create temp-tts-voice-{timestamp}.mp3"]
    CreateSRT["Create temp-tts-voice-{timestamp}.srt"]
    Render["FFmpeg Render"]
    RenderCleanup["renderVideo() cleanup"]
    AppQuit["Application Quit"]
    BeforeQuit["before-quit event"]
    FinalCleanup["clearCurrentTtsFiles()"]
    
    AppStart -->|"TTS module loads"| CreateTemp
    CreateTemp -->|"edgeTtsSynthesizeToFile()"| CreateSRT
    CreateSRT --> Render
    
    Render -->|"Success"| RenderCleanup
    Render -->|"Error"| RenderCleanup
    RenderCleanup -->|"Unlink files"| CleanupDone["Files Removed"]
    
    AppStart --> AppQuit
    AppQuit --> BeforeQuit
    BeforeQuit --> FinalCleanup
    FinalCleanup -->|"Unlink if exist"| FinalDone["Final Cleanup"]
    
    style CreateTemp fill:#e3f2fd
    style CreateSRT fill:#e3f2fd
    style RenderCleanup fill:#fff3e0
    style FinalCleanup fill:#ffebee
```

Temporary files are cleaned in two scenarios:

1. **Post-Render Cleanup** at [electron/ffmpeg/index.ts:146-151]() - After successful/failed render
2. **Application Quit** at [electron/tts/index.ts:31-33]() - `before-quit` event handler

**Sources:** [electron/tts/index.ts:14-33](), [electron/ffmpeg/index.ts:146-151]()

### Voice Synthesis Operations

**EdgeTTS Class Integration**

The module instantiates a singleton `EdgeTTS` class at [electron/tts/index.ts:13]():

```typescript
const edgeTts = new EdgeTTS()
```

This class is imported from `electron/lib/edge-tts` and provides the low-level Edge TTS API interface.

**Synthesis to Base64**

The `edgeTtsSynthesizeToBase64()` function at [electron/tts/index.ts:39-43]() performs in-memory synthesis:

```typescript
export async function edgeTtsSynthesizeToBase64(params: EdgeTtsSynthesizeCommonParams) {
  const { text, voice, options } = params
  const result = await edgeTts.synthesize(text, voice, options)
  return result.toBase64()
}
```

Used for preview/testing without writing files.

**Synthesis to File with Captions**

The `edgeTtsSynthesizeToFile()` function at [electron/tts/index.ts:45-73]() provides comprehensive file output:

**Processing Steps:**

1. **Synthesize Audio** - Call `edgeTts.synthesize(text, voice, options)`
2. **Determine Output Path** - Use provided path or default to temp location
3. **Cleanup Existing** - Remove old file if exists
4. **Create Directory** - Ensure output directory exists
5. **Write Audio File** - Call `result.toFile(outputPath)`
6. **Generate SRT Captions** (if `withCaption=true`)
   - Extract caption data via `result.getCaptionSrtString()`
   - Write `.srt` file alongside audio with same base name
7. **Extract Metadata** - Parse audio buffer to get duration
8. **Return Result** - `{ duration: number }`

**Caption Generation**

When `withCaption` is true [electron/tts/index.ts:60-67](), the function:

1. Calls `result.getCaptionSrtString()` to get SRT-formatted captions
2. Constructs SRT path by replacing `.mp3` extension with `.srt`
3. Writes the caption file

The subtitle file path is automatically discovered by `renderVideo()` at [electron/ffmpeg/index.ts:41-48]() using the same naming convention.

**Duration Extraction**

The `music-metadata` package parses the MP3 buffer at [electron/tts/index.ts:69-72]():

```typescript
const metadata = await parseBuffer(result.getBuffer())
return {
  duration: metadata.format.duration,
}
```

This duration is returned to the renderer process for video segment calculation.

**Sources:** [electron/tts/index.ts:35-73](), [electron/ffmpeg/index.ts:41-48]()

### Voice List Retrieval

The `edgeTtsGetVoiceList()` function at [electron/tts/index.ts:35-37]() delegates to the EdgeTTS instance:

```typescript
export function edgeTtsGetVoiceList() {
  return edgeTts.getVoices()
}
```

This returns an array of voice objects containing:
- Voice name (e.g., `zh-CN-XiaoxiaoNeural`)
- Display name
- Gender
- Locale
- Sample rate

The IPC handler at [electron/ipc.ts:95]() exposes this via the `edge-tts-get-voice-list` channel.

**Sources:** [electron/tts/index.ts:35-37](), [electron/ipc.ts:95]()

---

## Database Layer

### SQLite Integration Points

The database layer provides persistent storage for application configuration through a set of IPC handlers registered at [electron/ipc.ts:24-33]().

**Database Operation IPC Handlers**

```mermaid
graph LR
    subgraph "Renderer Process"
        Store["Pinia Store<br/>useAppStore()"]
        Components["Vue Components"]
    end
    
    subgraph "IPC Bridge"
        QueryHandler["sqlite-query"]
        InsertHandler["sqlite-insert"]
        UpdateHandler["sqlite-update"]
        DeleteHandler["sqlite-delete"]
        BulkHandler["sqlite-bulk-insert-or-update"]
    end
    
    subgraph "Main Process"
        QueryFn["sqQuery()"]
        InsertFn["sqInsert()"]
        UpdateFn["sqUpdate()"]
        DeleteFn["sqDelete()"]
        BulkFn["sqBulkInsertOrUpdate()"]
    end
    
    subgraph "Storage"
        DB[("app.db<br/>SQLite Database")]
    end
    
    Store -->|"IPC invoke"| QueryHandler
    Store -->|"IPC invoke"| InsertHandler
    Store -->|"IPC invoke"| UpdateHandler
    Components -->|"IPC invoke"| DeleteHandler
    Components -->|"IPC invoke"| BulkHandler
    
    QueryHandler --> QueryFn
    InsertHandler --> InsertFn
    UpdateHandler --> UpdateFn
    DeleteHandler --> DeleteFn
    BulkHandler --> BulkFn
    
    QueryFn -->|"SELECT"| DB
    InsertFn -->|"INSERT"| DB
    UpdateFn -->|"UPDATE"| DB
    DeleteFn -->|"DELETE"| DB
    BulkFn -->|"INSERT/UPDATE"| DB
```

**Sources:** [electron/ipc.ts:24-33]()

### Database Operations

**Handler Registration**

The IPC handlers bridge renderer requests to SQLite operations:

| Channel | Handler Function | SQL Operation |
|---------|------------------|---------------|
| `sqlite-query` | `sqQuery(params)` | `SELECT` statements |
| `sqlite-insert` | `sqInsert(params)` | `INSERT` statements |
| `sqlite-update` | `sqUpdate(params)` | `UPDATE` statements |
| `sqlite-delete` | `sqDelete(params)` | `DELETE` statements |
| `sqlite-bulk-insert-or-update` | `sqBulkInsertOrUpdate(params)` | Batch `INSERT OR REPLACE` |

All handlers are registered at [electron/ipc.ts:24-33]() and import functions from the `sqlite` module.

### Persisted Configuration

The database stores application state that must persist across sessions:

**Configuration Categories**

| Category | Stored Data | Usage |
|----------|-------------|-------|
| **LLM Configuration** | API endpoint, model name, API key, system prompts | Text generation settings |
| **TTS Configuration** | Voice ID, speech rate, pitch, volume | Speech synthesis parameters |
| **Render Configuration** | Output size, format, default paths | Video rendering preferences |
| **UI State** | Language selection, window position, theme | User interface settings |
| **Asset Configuration** | Default video/audio folder paths | Asset management |

**Database Location**

The SQLite database file `app.db` is stored in the Electron user data directory, accessible via `app.getPath('userData')`. This ensures data persists across application updates.

**Sources:** [electron/ipc.ts:24-33]()

---

## Internationalization System

### Dual-Process i18n Architecture

The application implements separate i18n instances for the main and renderer processes to handle their respective responsibilities.

**i18n Instance Distribution**

```mermaid
graph TB
    subgraph "Main Process i18n"
        MainI18n["electron/i18n<br/>i18next Backend"]
        MainMenu["buildMenu()<br/>Native Menu"]
        MainDialogs["dialog.showOpenDialog()<br/>System Dialogs"]
        
        MainI18n -->|"t('menu.file')"| MainMenu
        MainI18n -->|"t('dialog.selectFolder')"| MainDialogs
    end
    
    subgraph "Renderer Process i18n"
        RendererI18n["src/i18n.ts<br/>i18next Frontend"]
        I18NextVue["I18NextVue Plugin"]
        VueComponents["Vue Components"]
        
        RendererI18n --> I18NextVue
        I18NextVue -->|"$t('common.save')"| VueComponents
    end
    
    subgraph "Translation Files"
        ZhCN["locales/zh-CN/common.json"]
        EnUS["locales/en/common.json"]
    end
    
    subgraph "State Persistence"
        Store["useAppStore<br/>locale setting"]
        DB[("SQLite Database")]
        Store <--> DB
    end
    
    subgraph "Synchronization"
        IPCChange["IPC: i18n-changeLanguage"]
        LayoutSelector["Language Selector<br/>Layout Component"]
        
        LayoutSelector -->|"User changes language"| Store
        Store -->|"Notify main"| IPCChange
        IPCChange -->|"Reload menu"| MainI18n
        IPCChange -->|"Update renderer"| RendererI18n
    end
    
    ZhCN --> MainI18n
    ZhCN --> RendererI18n
    EnUS --> MainI18n
    EnUS --> RendererI18n
```

**Sources:** [electron/ipc.ts:1-121]() (IPC bridge), based on architecture diagram

### Translation File Structure

Translation files are organized by locale in the `locales/` directory:

```
locales/
├── zh-CN/
│   └── common.json
└── en/
    └── common.json
```

**Locale File Importance Scores**

| File | Importance | Primary Language |
|------|------------|------------------|
| `locales/zh-CN/common.json` | 11.25 | Chinese (Simplified) |
| `locales/en/common.json` | 9.25 | English |

The higher importance score for Chinese reflects its role as the default language.

### Language Synchronization

**Synchronization Flow**

When a user changes language through the UI:

1. **Layout Component** - User selects language in `src/layout/default.vue`
2. **Store Update** - `useAppStore` updates `locale` setting
3. **Database Persist** - Store saves locale to SQLite
4. **IPC Notification** - Sends `i18n-changeLanguage` event to main process
5. **Main Process Update** - Reloads menu translations and rebuilds native menu
6. **Renderer Update** - Updates all Vue component translations
7. **Dialog Update** - Future system dialogs use new language

This bidirectional synchronization ensures consistency between native menus and web content.

### Namespace Organization

Both processes use the `common` namespace for shared translations. The namespace structure supports:

- **UI Labels** - Button text, field labels, tooltips
- **Menu Items** - File, Edit, View, Help menu entries
- **Error Messages** - Validation errors, system errors
- **Status Messages** - Success notifications, progress updates
- **Dialog Content** - Confirmation prompts, folder selection titles

The `common` namespace is loaded by both i18n instances to ensure consistent terminology across the application.

**Sources:** Based on architecture diagrams and [electron/ipc.ts:1-121]()

---

## File System Operations

### Directory Structure

**Application Paths**

The infrastructure components interact with several standard Electron application directories:

| Path Type | Access Method | Purpose | Used By |
|-----------|---------------|---------|---------|
| **User Data** | `app.getPath('userData')` | SQLite database, persistent config | Database layer |
| **Temp Directory** | `app.getPath('temp')` | Temporary TTS audio and SRT files | TTS module |
| **Downloads** | `app.getPath('downloads')` | Default output location | Render module |
| **App Root** | `process.env.APP_ROOT` | Application base directory | Build system |

### File Operations

**Folder Selection**

The `select-folder` IPC handler at [electron/ipc.ts:66-81]() provides native folder picker dialogs:

```typescript
ipcMain.handle('select-folder', async (event, params?: SelectFolderParams) => {
  const win = BrowserWindow.fromWebContents(event.sender)
  const result = await dialog.showOpenDialog(win, {
    properties: ['openDirectory'],
    title: params?.title || '选择文件夹',
    defaultPath: params?.defaultPath || app.getPath('downloads'),
  })
  if (!result.canceled && result.filePaths.length > 0) {
    return result.filePaths[0] // Return absolute path
  }
  return null
})
```

**Directory Listing**

The `list-files-from-folder` handler at [electron/ipc.ts:84-92]() reads directory contents:

```typescript
ipcMain.handle('list-files-from-folder', async (_event, params: ListFilesFromFolderParams) => {
  const files = await fs.promises.readdir(params.folderPath, { withFileTypes: true })
  return files
    .filter((file) => file.isFile())
    .map((file) => ({
      name: file.name,
      path: path.join(params.folderPath, file.name).replace(/\\/g, '/'),
    }))
})
```

Returns an array of `{name, path}` objects with normalized paths.

**External Link Handling**

The `open-external` handler at [electron/ipc.ts:61-63]() opens URLs in the default browser:

```typescript
ipcMain.handle('open-external', (_event, params: OpenExternalParams) => {
  shell.openExternal(params.url)
})
```

This is used for documentation links and external resources.

**Sources:** [electron/ipc.ts:61-92]()

### Cross-Platform Path Normalization

All infrastructure modules normalize file paths for cross-platform compatibility:

**Path Separator Normalization**

Windows uses backslashes (`\`) while Unix-like systems use forward slashes (`/`). The infrastructure consistently converts to forward slashes:

```typescript
.replace(/\\/g, '/')
```

This pattern appears in:
- [electron/tts/index.ts:17]() - Temp TTS file paths
- [electron/ffmpeg/index.ts:48]() - Subtitle file paths
- [electron/ipc.ts:90]() - Directory listing paths

**Special Character Escaping**

FFmpeg filter syntax requires escaping colons in file paths at [electron/ffmpeg/index.ts:94]():

```typescript
subtitles=${subtitleFile.replace(/\:/g, '\\\\:')}
```

This prevents FFmpeg from misinterpreting colons as filter parameter separators.

**Sources:** [electron/tts/index.ts:16-18](), [electron/ffmpeg/index.ts:48](), [electron/ffmpeg/index.ts:94](), [electron/ipc.ts:84-92]()

---

## Error Handling and Validation

### FFmpeg Error Handling

**Binary Validation**

The `validateExecutables()` function at [electron/ffmpeg/index.ts:218-231]() checks:

1. **Existence Check** - Verifies binary file exists at resolved path
2. **Permission Check** - Validates execute permissions (Unix-like systems)
3. **Platform Exception** - Skips permission check on Windows

Throws descriptive errors if validation fails:
- `FFmpeg not found at: {path}`
- `FFmpeg executables do not have execute permissions`

**Execution Error Handling**

The `executeFFmpeg()` function at [electron/ffmpeg/index.ts:160-216]() handles multiple error scenarios:

| Error Type | Detection | Response |
|------------|-----------|----------|
| **Spawn Failure** | `child.on('error')` | Rejects with "Failed to start FFmpeg" |
| **Non-Zero Exit** | `child.on('close', code !== 0)` | Rejects with exit code and stderr |
| **Abort Signal** | `abortSignal` event | Kills process with SIGTERM |

**Rendering Validation**

The `renderVideo()` function validates parameters at [electron/ffmpeg/index.ts:51-54]():

```typescript
if (!fs.existsSync(path.dirname(params.outputPath))) {
  throw new Error(`输出路径不存在`)
}
```

**Sources:** [electron/ffmpeg/index.ts:51-54](), [electron/ffmpeg/index.ts:160-216](), [electron/ffmpeg/index.ts:218-231]()

### TTS Error Handling

**File System Errors**

The `edgeTtsSynthesizeToFile()` function handles file operations defensively:

1. **Existing File Cleanup** at [electron/tts/index.ts:52-54]() - Removes old file before writing
2. **Directory Creation** at [electron/tts/index.ts:55-57]() - Ensures output directory exists with `recursive: true`
3. **Caption File Cleanup** at [electron/tts/index.ts:63-65]() - Removes existing SRT file before writing

**Cleanup Error Handling**

The `clearCurrentTtsFiles()` function at [electron/tts/index.ts:20-29]() checks existence before unlinking to prevent errors.

**Sources:** [electron/tts/index.ts:20-29](), [electron/tts/index.ts:45-73]()

### IPC Error Propagation

IPC handlers at [electron/ipc.ts:23-121]() propagate errors from infrastructure modules to the renderer process. Errors thrown in handler functions are automatically serialized and rejected in the renderer's `ipcRenderer.invoke()` promise.

**Error Flow:**

1. Renderer invokes IPC channel
2. Handler executes infrastructure function
3. Infrastructure throws error
4. Electron serializes error
5. Renderer receives rejection
6. Vue component displays error via error handling system (see [Shared Components and Error Handling](#5.6))

**Sources:** [electron/ipc.ts:23-121]()

---

