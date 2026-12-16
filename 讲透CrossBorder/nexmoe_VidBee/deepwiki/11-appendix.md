<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 11 Appendix · fetched 2026-11-17 -->

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/api/src/lib/downloader.ts](apps/api/src/lib/downloader.ts)
- [apps/api/src/server.ts](apps/api/src/server.ts)
- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/web/Dockerfile](apps/web/Dockerfile)
- [apps/web/package.json](apps/web/package.json)
- [packages/downloader-core/src/downloader-core.ts](packages/downloader-core/src/downloader-core.ts)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This appendix provides comprehensive reference material for VidBee developers and system administrators. It consolidates environment variables, API endpoints, binary resolution logic, and other technical details that are referenced throughout the codebase but not covered in depth elsewhere.

For information about specific subsystems, see:
- Download engine configuration: [Core Systems - Download Engine](#3.1)
- API architecture: [Web Platform Architecture](#2.3)
- Development setup: [Development Guide](#5)

---

## Environment Variables Reference

VidBee uses environment variables for runtime configuration across desktop, API, and web applications. The following tables document all supported environment variables grouped by scope.

### Core Download Engine Variables

These variables control the `DownloaderCore` behavior in both desktop and API applications.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VIDBEE_DOWNLOAD_DIR` | string | `~/Downloads/VidBee` (desktop)<br>`/data/downloads` (docker) | Primary download destination directory |
| `DOWNLOAD_DIR` | string | None | Fallback if `VIDBEE_DOWNLOAD_DIR` unset |
| `VIDBEE_MAX_CONCURRENT` | integer | `3` | Maximum concurrent download tasks |
| `YTDLP_PATH` | string | Auto-resolved | Absolute path to `yt-dlp` binary |
| `FFMPEG_PATH` | string | Auto-resolved | Directory containing `ffmpeg` and `ffprobe` binaries |
| `YTDLP_JS_RUNTIME` | string | `deno` | JavaScript runtime for yt-dlp (`deno`, `node`, `bun`, `quickjs`, `none`) |
| `YTDLP_JS_RUNTIME_PATH` | string | Auto-resolved | Absolute path to JavaScript runtime binary |

### API Server Variables

These variables configure the Fastify API server instance.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VIDBEE_API_HOST` | string | `0.0.0.0` | API server bind address |
| `VIDBEE_API_PORT` | integer | `3100` | API server listen port |
| `VIDBEE_HISTORY_STORE_PATH` | string | `{DOWNLOAD_DIR}/.vidbee/vidbee.db` | SQLite database file path for history |
| `NODE_ENV` | string | `development` | Environment mode (`development` or `production`) |

### Web Client Variables

These variables configure the TanStack Start web application.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `VITE_API_URL` | string | `http://localhost:3100` | Base URL for API server RPC and SSE connections |
| `VIDBEE_WEB_PORT` | integer | `3000` | Web client development server port |

### Docker Deployment Variables

When deploying with Docker Compose, the following variables are commonly configured.

| Variable | Container | Description |
|----------|-----------|-------------|
| `VIDBEE_API_HOST` | `api` | Set to `0.0.0.0` for container access |
| `VIDBEE_API_PORT` | `api` | Internal API port (exposed via Docker) |
| `VIDBEE_DOWNLOAD_DIR` | `api` | Mount point for downloads volume |
| `VIDBEE_HISTORY_STORE_PATH` | `api` | Mount point for database volume |
| `VITE_API_URL` | `web` | API URL as seen by client browser |

**Sources:**
- [apps/api/src/lib/downloader.ts:6-19]()
- [packages/downloader-core/src/downloader-core.ts:211-224]()
- [packages/downloader-core/src/downloader-core.ts:226-287]()
- [packages/downloader-core/src/downloader-core.ts:289-338]()
- [README.md:90-131]()
- [apps/web/Dockerfile:10-11]()

---

## Binary Path Resolution

VidBee requires two external binaries to function: `yt-dlp` (video downloader) and `ffmpeg`/`ffprobe` (media processing). The resolution logic follows a priority order to locate these binaries across development and production environments.

### yt-dlp Resolution Priority

```mermaid
graph TB
    START["resolveYtDlpPath()"]
    ENV["Check YTDLP_PATH env var"]
    BUNDLED["Search bundled resources"]
    PATH["Search system PATH"]
    ERROR["Throw: yt-dlp not found"]
    SUCCESS["Return resolved path"]
    
    START --> ENV
    ENV -->|exists| SUCCESS
    ENV -->|not found| BUNDLED
    BUNDLED -->|found| SUCCESS
    BUNDLED -->|not found| PATH
    PATH -->|found| SUCCESS
    PATH -->|not found| ERROR
```

**Resolution Steps:**

1. **Environment Variable**: Check `YTDLP_PATH` environment variable
2. **Bundled Resources**: Search in Desktop application resource directories:
   - `{cwd}/resources/`
   - `{cwd}/apps/desktop/resources/`
   - `{process.resourcesPath}/app.asar.unpacked/resources/`
   - Platform-specific binary names:
     - Windows: `yt-dlp.exe`
     - macOS: `yt-dlp_macos`
     - Linux: `yt-dlp_linux`
3. **System PATH**: Execute `which yt-dlp` (Unix) or `where yt-dlp` (Windows)
4. **Error**: Throw exception if no binary found

### FFmpeg Resolution Priority

```mermaid
graph TB
    START["resolveFfmpegLocation()"]
    ENV["Check FFMPEG_PATH env var"]
    YTDLP_DIR["Check yt-dlp directory"]
    BUNDLED["Search bundled resources"]
    PATH["Search system PATH"]
    MAC["macOS: Check /opt/homebrew/bin, /usr/local/bin"]
    UNDEFINED["Return undefined"]
    SUCCESS["Return directory path"]
    
    START --> ENV
    ENV -->|exists & valid| SUCCESS
    ENV -->|not found| YTDLP_DIR
    YTDLP_DIR -->|ffmpeg + ffprobe found| SUCCESS
    YTDLP_DIR -->|not found| BUNDLED
    BUNDLED -->|found| SUCCESS
    BUNDLED -->|not found| PATH
    PATH -->|found| SUCCESS
    PATH -->|not found| MAC
    MAC -->|platform = darwin & found| SUCCESS
    MAC -->|not found or other platform| UNDEFINED
```

**Resolution Steps:**

1. **Environment Variable**: Check `FFMPEG_PATH` (can be directory or binary path)
2. **yt-dlp Directory**: Search in same directory as resolved `yt-dlp` binary
3. **yt-dlp Sibling Directory**: Search in `{ytdlp_dir}/ffmpeg/` subdirectory
4. **Bundled Resources**: Search in `resources/ffmpeg/` directories
5. **System PATH**: Execute `which ffmpeg` to find installation
6. **macOS Common Paths**: Check `/opt/homebrew/bin` and `/usr/local/bin`
7. **Undefined**: Return `undefined` if not found (will cause download error)

**Required Files:**
- `ffmpeg` (or `ffmpeg.exe` on Windows)
- `ffprobe` (or `ffprobe.exe` on Windows)

Both binaries must exist in the same directory for resolution to succeed.

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:157-175]()
- [packages/downloader-core/src/downloader-core.ts:210-224]()
- [packages/downloader-core/src/downloader-core.ts:226-287]()
- [packages/downloader-core/src/downloader-core.ts:122-155]()

---

## JavaScript Runtime Resolution

Some yt-dlp extractors require JavaScript execution for decryption or API interactions. VidBee supports multiple JavaScript runtimes with automatic path resolution.

### Supported Runtimes

| Runtime | Environment Variable Value | Binary Name (Unix) | Binary Name (Windows) |
|---------|---------------------------|-------------------|----------------------|
| Deno (default) | `deno` | `deno` | `deno.exe` |
| Node.js | `node` | `node` | `node.exe` |
| Bun | `bun` | `bun` | `bun.exe` |
| QuickJS | `quickjs` | `qjs` | `qjs.exe` |
| None | `none` | N/A | N/A |

### Configuration

Set `YTDLP_JS_RUNTIME` to specify runtime:
```bash
export YTDLP_JS_RUNTIME=node
```

Optionally provide explicit path with `YTDLP_JS_RUNTIME_PATH`:
```bash
export YTDLP_JS_RUNTIME_PATH=/usr/local/bin/node
```

### yt-dlp Command-Line Integration

Resolved runtime is passed to yt-dlp via `--js-runtimes` argument:
```bash
yt-dlp --js-runtimes deno:/path/to/deno [other args] URL
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:289-338]()
- [packages/downloader-core/src/downloader-core.ts:326-338]()

---

## API Endpoints Reference

The Fastify API server exposes multiple HTTP endpoints for health checks, real-time events, image proxying, RPC operations, and API documentation.

### HTTP Endpoints

```mermaid
graph LR
    CLIENT["Client"]
    
    subgraph "API Server Port 3100"
        HEALTH["/health<br/>GET"]
        EVENTS["/events<br/>GET SSE"]
        IMAGES["/images/proxy<br/>GET"]
        RPC["/rpc/*<br/>POST"]
        DOCS["/docs<br/>GET"]
        OPENAPI["/openapi.json<br/>GET"]
    end
    
    CLIENT -->|"Health check"| HEALTH
    CLIENT -->|"SSE connection"| EVENTS
    CLIENT -->|"Proxy images"| IMAGES
    CLIENT -->|"RPC calls"| RPC
    CLIENT -->|"Swagger UI"| DOCS
    CLIENT -->|"OpenAPI spec"| OPENAPI
```

### Endpoint Details

#### GET /health

Health check endpoint for container orchestration and monitoring.

**Request:** None

**Response:**
```json
{
  "ok": true
}
```

**Status Codes:**
- `200 OK`: Service is healthy

#### GET /events

Server-Sent Events (SSE) endpoint for real-time download updates.

**Request:** None (long-lived connection)

**Response Headers:**
```
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
X-Accel-Buffering: no
```

**Event Types:**

| Event | Data Shape | Description |
|-------|-----------|-------------|
| `task-updated` | `{ task: DownloadTask }` | Download task status/progress changed |
| `queue-updated` | `{ downloads: DownloadTask[] }` | Active/pending queue changed |

**Example Event:**
```
event: task-updated
data: {"task":{"id":"abc123","status":"downloading","progress":{"percent":45}}}

```

#### GET /images/proxy

SSRF-protected image proxy for thumbnails and external images.

**Query Parameters:**
- `url` (required): Remote image URL to proxy

**Security Checks:**
1. URL must use `http://` or `https://` protocol
2. Hostname must not be private IP (RFC 1918) or localhost
3. DNS resolution must not point to private IP ranges
4. Content-Type must be `image/*`
5. Content-Length must be ≤10 MB
6. Follow ≤5 redirects

**Response Headers:**
```
Content-Type: image/[format]
Content-Length: [size]
Cache-Control: public, max-age=3600
ETag: [if present in source]
Last-Modified: [if present in source]
```

**Status Codes:**
- `200 OK`: Image proxied successfully
- `400 Bad Request`: Invalid URL or blocked host
- `413 Payload Too Large`: Image exceeds 10 MB
- `415 Unsupported Media Type`: Response is not an image
- `502 Bad Gateway`: Failed to fetch from remote

#### POST /rpc/*

oRPC endpoint for type-safe RPC operations. See [RPC API System](#3.4) for contract details.

**Path Pattern:** `/rpc/{procedure}.{method}`

**Examples:**
- `/rpc/getVideoInfo` - Fetch video metadata
- `/rpc/createDownload` - Create download task
- `/rpc/listHistory` - Retrieve download history

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:** JSON-encoded procedure input (Zod-validated)

**Response Body:** JSON-encoded procedure output

#### GET /docs

Swagger UI for interactive API documentation.

**Response:** HTML page with embedded Swagger UI

**Features:**
- Interactive request/response testing
- Schema definitions
- Authentication configuration

#### GET /openapi.json

OpenAPI 3.0 specification document.

**Response:**
```json
{
  "openapi": "3.0.0",
  "info": {
    "title": "VidBee API",
    "version": "1.0.0"
  },
  "servers": [
    { "url": "/openapi" }
  ],
  "paths": { ... }
}
```

**Sources:**
- [apps/api/src/server.ts:106-311]()
- [apps/api/src/server.ts:149-151]()
- [apps/api/src/server.ts:153-261]()
- [apps/api/src/server.ts:263-286]()
- [apps/api/src/server.ts:288-304]()

---

## SSRF Protection Implementation

The `/images/proxy` endpoint implements comprehensive Server-Side Request Forgery (SSRF) protection to prevent attackers from accessing internal network resources.

### Blocked IP Ranges

```mermaid
graph TB
    URL["Parse URL"]
    HOSTNAME["Extract hostname"]
    VALIDATE["Validate hostname"]
    
    subgraph "IPv4 Checks"
        IPV4_10["10.0.0.0/8<br/>Private"]
        IPV4_127["127.0.0.0/8<br/>Loopback"]
        IPV4_169["169.254.0.0/16<br/>Link-Local"]
        IPV4_172["172.16.0.0/12<br/>Private"]
        IPV4_192["192.168.0.0/16<br/>Private"]
    end
    
    subgraph "IPv6 Checks"
        IPV6_LOOP["::1<br/>Loopback"]
        IPV6_ULA["fc00::/7<br/>Unique Local"]
        IPV6_LINK["fe80::/10<br/>Link-Local"]
    end
    
    subgraph "Hostname Checks"
        LOCALHOST["localhost variants"]
        ZERO["0.0.0.0"]
    end
    
    DNS["DNS Resolution"]
    BLOCK["Block Request"]
    ALLOW["Proxy Request"]
    
    URL --> HOSTNAME
    HOSTNAME --> VALIDATE
    VALIDATE --> LOCALHOST
    VALIDATE --> ZERO
    VALIDATE --> IPV4_10
    VALIDATE --> IPV4_127
    VALIDATE --> IPV4_169
    VALIDATE --> IPV4_172
    VALIDATE --> IPV4_192
    VALIDATE --> IPV6_LOOP
    VALIDATE --> IPV6_ULA
    VALIDATE --> IPV6_LINK
    VALIDATE --> DNS
    
    LOCALHOST --> BLOCK
    ZERO --> BLOCK
    IPV4_10 --> BLOCK
    IPV4_127 --> BLOCK
    IPV4_169 --> BLOCK
    IPV4_172 --> BLOCK
    IPV4_192 --> BLOCK
    IPV6_LOOP --> BLOCK
    IPV6_ULA --> BLOCK
    IPV6_LINK --> BLOCK
    
    DNS -->|"Resolves to private IP"| BLOCK
    DNS -->|"Resolves to public IP"| ALLOW
```

### Implementation Functions

**IPv4 Private Range Check:**
```typescript
// apps/api/src/server.ts:18-41
const isPrivateIpv4 = (ip: string): boolean
```

Checks: `10.*`, `127.*`, `169.254.*`, `172.16-31.*`, `192.168.*`

**IPv6 Private Range Check:**
```typescript
// apps/api/src/server.ts:43-55
const isPrivateIpv6 = (ip: string): boolean
```

Checks: `::1`, `fc00::/7`, `fd00::/8`, `fe80::/10`

**Hostname Validation:**
```typescript
// apps/api/src/server.ts:57-91
const isBlockedHost = async (url: URL): Promise<boolean>
```

Performs DNS resolution and checks all returned A/AAAA records.

**Sources:**
- [apps/api/src/server.ts:15-104]()
- [apps/api/src/server.ts:153-261]()

---

## Supported Sites

VidBee supports video and audio downloads from 1000+ websites worldwide through the yt-dlp engine. The complete, up-to-date list is maintained by the yt-dlp project.

### Site Support Categories

| Category | Examples | Extractor Count |
|----------|----------|-----------------|
| **Video Platforms** | YouTube, Vimeo, Dailymotion | 200+ |
| **Social Media** | TikTok, Instagram, Twitter/X, Facebook | 50+ |
| **Live Streaming** | Twitch, Livestream, YouTube Live | 30+ |
| **Educational** | Coursera, edX, Khan Academy | 20+ |
| **News & Media** | BBC, CNN, Reuters | 100+ |
| **Adult Content** | [Various platforms] | 100+ |
| **Regional Platforms** | Bilibili (China), Nico Nico (Japan) | 500+ |

### Determining Site Support

VidBee delegates all site compatibility to yt-dlp's extractors. To check if a site is supported:

1. **Official List**: Visit [https://vidbee.org/supported-sites/](https://vidbee.org/supported-sites/)
2. **yt-dlp Documentation**: Check [yt-dlp supported sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)
3. **Command-Line Test**: Run `yt-dlp --list-extractors` to see all available extractors

### Extractor Key Usage

Each download task stores the `extractorKey` field indicating which yt-dlp extractor processed the URL:

```typescript
// From VideoInfo type
extractorKey?: string  // e.g., "youtube", "tiktok", "twitter"
```

This is used for:
- Playlist URL resolution for non-HTTP entry URLs
- Debugging download issues
- Filtering history by platform

**Sources:**
- [README.md:46-64]()
- [packages/downloader-core/src/downloader-core.ts:418-425]()

---

## Common yt-dlp Arguments

VidBee constructs yt-dlp command-line arguments dynamically based on download type and user settings. The following tables document common argument patterns.

### Universal Arguments

Always included in every yt-dlp invocation:

| Argument | Value | Purpose |
|----------|-------|---------|
| `--no-warnings` | N/A | Suppress non-critical warnings |
| `--no-check-certificate` | N/A | Skip SSL certificate verification (for problematic sites) |
| `--prefer-free-formats` | N/A | Prefer non-DRM formats when available |
| `--newline` | N/A | Output progress on newlines for parsing |
| `--ffmpeg-location` | `{ffmpeg_dir}` | Directory containing ffmpeg/ffprobe |
| `--js-runtimes` | `{runtime}:{path}` | JavaScript runtime for extractors |

### Video Download Arguments

| Argument | Condition | Purpose |
|----------|-----------|---------|
| `-f` | Always | Format selector (e.g., `bestvideo+bestaudio`) |
| `--merge-output-format` | Always | Container format (e.g., `mkv`) |
| `-P` | Always | Download directory path |
| `-o` | Always | Output filename template |
| `--download-sections` | Clip specified | Time range (e.g., `*00:10-00:30`) |
| `--cookies` | Cookies file provided | Path to cookies file |
| `--proxy` | Proxy configured | HTTP/SOCKS proxy URL |
| `--geo-bypass` | Enabled | Bypass geographic restrictions |

### Audio Download Arguments

| Argument | Condition | Purpose |
|----------|-----------|---------|
| `-x` | Always | Extract audio only |
| `--audio-format` | Always | Output format (e.g., `mp3`, `m4a`) |
| `--audio-quality` | Always | Quality (e.g., `0` for best, `5` for medium) |
| `-f` | Format IDs provided | Specific audio format selection |

### Playlist Arguments

| Argument | Condition | Purpose |
|----------|-----------|---------|
| `--flat-playlist` | Info only | Don't download, just extract metadata |
| `-J` | Info only | Output JSON metadata |
| `--playlist-start` | Range specified | Start index (1-based) |
| `--playlist-end` | Range specified | End index (1-based) |

### Info Extraction Arguments

For `getVideoInfo()` and `getPlaylistInfo()` calls:

| Argument | Purpose |
|----------|---------|
| `--skip-download` | Don't download, only extract info |
| `-J` | Output JSON format |
| `--flat-playlist` | For playlists: don't fetch individual videos |

**Argument Construction Code:**
- Video downloads: [packages/downloader-core/src/yt-dlp-args.ts]() (function `buildDownloadArgs`)
- Video info: [packages/downloader-core/src/yt-dlp-args.ts]() (function `buildVideoInfoArgs`)
- Playlist info: [packages/downloader-core/src/yt-dlp-args.ts]() (function `buildPlaylistInfoArgs`)

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:827-866]()
- [packages/downloader-core/src/downloader-core.ts:597-638]()
- [packages/downloader-core/src/downloader-core.ts:641-678]()

---

## Database Schema

VidBee uses SQLite with Drizzle ORM for persisting download history and RSS subscriptions. The schema is defined in `packages/db` and shared between desktop and API applications.

### Download History Table

**Table Name:** `download_history`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | TEXT | PRIMARY KEY | Download task UUID |
| `url` | TEXT | NOT NULL | Source URL |
| `title` | TEXT | | Video/audio title |
| `thumbnail` | TEXT | | Thumbnail image URL |
| `type` | TEXT | NOT NULL | `video` or `audio` |
| `status` | TEXT | NOT NULL | `completed`, `error`, or `cancelled` |
| `created_at` | INTEGER | NOT NULL | Unix timestamp (milliseconds) |
| `started_at` | INTEGER | | Download start timestamp |
| `completed_at` | INTEGER | | Download completion timestamp |
| `duration` | INTEGER | | Media duration (seconds) |
| `saved_file_name` | TEXT | | Final output filename |
| `download_path` | TEXT | | Download directory path |
| `error` | TEXT | | Error message if status=error |
| `playlist_id` | TEXT | | Playlist group identifier |
| `playlist_title` | TEXT | | Playlist name |
| `playlist_index` | INTEGER | | Position in playlist (1-based) |
| `playlist_size` | INTEGER | | Total playlist entry count |

**Indexes:**
- `completed_at DESC` - For history list queries
- `playlist_id` - For playlist grouping

### Subscriptions Tables

**Table Name:** `subscriptions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | TEXT | PRIMARY KEY | Subscription UUID |
| `url` | TEXT | NOT NULL UNIQUE | RSS feed URL |
| `title` | TEXT | | Feed title |
| `enabled` | INTEGER | NOT NULL DEFAULT 1 | Enable/disable auto-download |
| `created_at` | INTEGER | NOT NULL | Creation timestamp |
| `last_checked_at` | INTEGER | | Last feed check timestamp |

**Table Name:** `subscription_items`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | TEXT | PRIMARY KEY | Item UUID |
| `subscription_id` | TEXT | NOT NULL | Foreign key to subscriptions |
| `guid` | TEXT | NOT NULL | RSS item GUID |
| `url` | TEXT | NOT NULL | Video URL |
| `title` | TEXT | | Video title |
| `published_at` | INTEGER | | Publication timestamp |
| `downloaded` | INTEGER | NOT NULL DEFAULT 0 | Download status flag |

**Indexes:**
- `subscription_id` - For feed item queries
- `guid` - For duplicate detection

**Sources:**
- [packages/db/]() (Drizzle ORM schema definitions)
- [apps/api/src/lib/history-store.ts]() (API history implementation)
- [apps/desktop/src/main/lib/history-manager.ts]() (Desktop history implementation)

---

## Configuration Files

VidBee accepts uploaded configuration files for advanced yt-dlp features like authentication and site-specific options.

### Supported File Types

| Type | Purpose | yt-dlp Argument | Max Size |
|------|---------|-----------------|----------|
| **Cookies File** | Session authentication | `--cookies {path}` | 1 MB |
| **Config File** | Custom yt-dlp arguments | `--config-location {path}` | 100 KB |

### Cookies File Format

Netscape HTTP Cookie File format (same as used by browsers):

```
# Netscape HTTP Cookie File
.youtube.com	TRUE	/	TRUE	0	CONSENT	YES+
.youtube.com	TRUE	/	FALSE	1735689600	PREF	tz=America.New_York
```

**Use Cases:**
- Download age-restricted content
- Access subscription-only videos
- Bypass rate limits

**Acquisition Methods:**
1. Browser extension (e.g., "Get cookies.txt")
2. Manual export from browser DevTools
3. yt-dlp's `--cookies-from-browser` during initial setup

### Config File Format

Standard yt-dlp configuration file (one argument per line):

```
# Video quality preferences
-f bestvideo[height<=1080]+bestaudio/best[height<=1080]

# Rate limiting
--limit-rate 5M

# Subtitle preferences
--write-subs
--sub-langs en,ja

# Filename template
-o "%(uploader)s - %(title)s.%(ext)s"
```

**File Upload API:**
- Web: Settings page file upload component
- Desktop: IPC service for file path submission

**Storage:**
- Temporary files written to system temp directory
- Passed to yt-dlp via `--cookies` or `--config-location`
- Cleaned up after download completion

**Sources:**
- [apps/api/src/lib/rpc-router.ts]() (file upload handling)
- [apps/desktop/src/main/services/]() (desktop IPC services)

---

## Task Status Lifecycle

Download tasks transition through a defined set of states during their lifecycle. Understanding these transitions is critical for UI state management.

### Status State Machine

```mermaid
stateDiagram-v2
    [*] --> pending: createDownload()
    pending --> downloading: processQueue()
    pending --> cancelled: cancelDownload()
    
    downloading --> completed: exit code 0
    downloading --> error: exit code != 0
    downloading --> cancelled: controller.abort()
    
    completed --> [*]
    error --> [*]
    cancelled --> [*]
```

### Status Definitions

| Status | Description | Terminal | Progress | Actions Available |
|--------|-------------|----------|----------|-------------------|
| `pending` | Queued, waiting for slot | No | 0% | Cancel |
| `downloading` | Active download in progress | No | 0-100% | Cancel |
| `completed` | Successfully downloaded | Yes | 100% | Remove from history |
| `error` | Failed with error | Yes | Variable | Retry, Remove |
| `cancelled` | User-cancelled | Yes | 0% | Remove from history |

### Terminal Status Handling

Tasks with terminal status (`completed`, `error`, `cancelled`) are:
1. Moved from `tasks` map to `history` map in `DownloaderCore`
2. Persisted to SQLite database via `HistoryStore` or `HistoryManager`
3. Emitted via `history-updated` event
4. Removed from active queue in `queue-updated` event

**Persistence Code:**
```typescript
// apps/api/src/lib/downloader.ts:28-35
const terminalStatuses = new Set<DownloadTask['status']>(['completed', 'error', 'cancelled'])

downloaderCore.on('task-updated', (task: DownloadTask) => {
  if (!terminalStatuses.has(task.status)) {
    return
  }
  historyStore.save(task)
})
```

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:387-388]()
- [packages/downloader-core/src/downloader-core.ts:552-571]()
- [apps/api/src/lib/downloader.ts:28-35]()

---

## Progress Payload Structure

The `DownloaderCore` emits `task-updated` events with progress information parsed from yt-dlp's stdout. Understanding this structure is essential for building progress UI components.

### Progress Object Schema

```typescript
interface DownloadProgress {
  percent: number          // 0-100, clamped
  currentSpeed?: string    // e.g., "2.5MiB/s"
  eta?: string            // e.g., "00:15"
  downloaded?: string     // e.g., "50.0MiB"
  total?: string          // e.g., "100.0MiB"
}
```

### yt-dlp Output Parsing

yt-dlp emits progress on stdout in this format:
```
[download]  45.2% of 100.00MiB at 2.5MiB/s ETA 00:15
```

The `yt-dlp-wrap-plus` library parses this into structured events:

```typescript
process.on('progress', (payload: ProgressPayload) => {
  this.updateTask(id, {
    progress: {
      percent: clampPercent(payload.percent),
      currentSpeed: payload.currentSpeed,
      eta: payload.eta,
      downloaded: payload.downloaded,
      total: payload.total
    }
  })
})
```

### Progress Update Frequency

- Real-time: Updates emitted as yt-dlp writes to stdout (typically 1-2 times per second)
- Clamping: `percent` is clamped to [0, 100] range to handle yt-dlp quirks
- SSE Broadcasting: Each progress update triggers SSE `task-updated` event to all connected web clients

**Sources:**
- [packages/downloader-core/src/downloader-core.ts:100-106]()
- [packages/downloader-core/src/downloader-core.ts:340-351]()
- [packages/downloader-core/src/downloader-core.ts:892-903]()

---

## Docker Container Images

VidBee publishes pre-built Docker images to GitHub Container Registry (GHCR) for both API and web services.

### Image Tags

| Image | Tag | Architecture | Size (approx) |
|-------|-----|--------------|---------------|
| `ghcr.io/nexmoe/vidbee-api` | `latest` | amd64, arm64 | 1.2 GB |
| `ghcr.io/nexmoe/vidbee-web` | `latest` | amd64, arm64 | 400 MB |

### API Container Specification

**Base Image:** `node:22-alpine`

**Exposed Ports:** `3100`

**Required Volumes:**
- `/data/downloads` - Download output directory
- `/data/vidbee` - SQLite database storage

**Environment Variables:**
- `VIDBEE_API_HOST=0.0.0.0` (required for container networking)
- `VIDBEE_API_PORT=3100`
- `VIDBEE_DOWNLOAD_DIR=/data/downloads`
- `VIDBEE_HISTORY_STORE_PATH=/data/vidbee/vidbee.db`

**Health Check:**
```bash
curl -f http://localhost:3100/health || exit 1
```

### Web Container Specification

**Base Image:** `node:22-alpine`

**Exposed Ports:** `3000`

**Build Arguments:**
- `VITE_API_URL` - Baked into build at compile time

**Runtime Environment:**
- None (statically compiled)

### Docker Compose Example

Complete deployment with persistent volumes:

```yaml
version: '3.8'

services:
  api:
    image: ghcr.io/nexmoe/vidbee-api:latest
    container_name: vidbee-api
    environment:
      VIDBEE_API_HOST: 0.0.0.0
      VIDBEE_API_PORT: 3100
      VIDBEE_DOWNLOAD_DIR: /data/downloads
      VIDBEE_HISTORY_STORE_PATH: /data/vidbee/vidbee.db
    ports:
      - "3100:3100"
    volumes:
      - vidbee-downloads:/data/downloads
      - vidbee-data:/data/vidbee
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3100/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  web:
    image: ghcr.io/nexmoe/vidbee-web:latest
    container_name: vidbee-web
    depends_on:
      - api
    ports:
      - "3000:3000"
    restart: unless-stopped

volumes:
  vidbee-downloads:
    driver: local
  vidbee-data:
    driver: local
```

**Sources:**
- [README.md:88-117]()
- [apps/web/Dockerfile:1-28]()
- [docker-compose.yml]()

---

