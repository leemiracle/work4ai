<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 12 External API Interface · fetched 2026-11-19 -->

# External API Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scripts/popclip/Config.plist](.scripts/popclip/Config.plist)
- [.scripts/popclip/Pot.png](.scripts/popclip/Pot.png)
- [.scripts/popclip/Pot.sh](.scripts/popclip/Pot.sh)
- [.scripts/popclip/build.sh](.scripts/popclip/build.sh)
- [.scripts/snipdo/build.sh](.scripts/snipdo/build.sh)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_KR.md](README_KR.md)
- [src-tauri/src/server.rs](src-tauri/src/server.rs)
- [src/hooks/index.jsx](src/hooks/index.jsx)
- [src/hooks/useVoice.jsx](src/hooks/useVoice.jsx)
- [src/services/recognize/baidu/index.jsx](src/services/recognize/baidu/index.jsx)
- [src/services/translate/cambridge_dict/Config.jsx](src/services/translate/cambridge_dict/Config.jsx)
- [src/services/translate/cambridge_dict/index.jsx](src/services/translate/cambridge_dict/index.jsx)
- [src/services/translate/cambridge_dict/info.ts](src/services/translate/cambridge_dict/info.ts)
- [src/services/tts/lingva/Config.jsx](src/services/tts/lingva/Config.jsx)
- [src/services/tts/lingva/index.jsx](src/services/tts/lingva/index.jsx)

</details>



The External API Interface provides a comprehensive HTTP API that allows external applications to interact with Pot Desktop's translation, OCR, and configuration features. This enables seamless integration with third-party software (like SnipDo or PopClip), automated workflows, and custom shell scripts.

## Overview and Architecture

Pot Desktop includes an HTTP server implemented using the `tiny_http` crate. It listens on `127.0.0.1:port`, where the default port is `60828` [src-tauri/src/server.rs:9-15](). The server is initialized via `start_server()` which spawns a dedicated background thread [src-tauri/src/server.rs:16-31]().

### Architecture Flow: Code Entity Mapping

The following diagram maps the HTTP request lifecycle from external trigger to internal Rust backend functions.

```mermaid
graph TD
    subgraph "External Space"
        ExternalApp["External Tool<br/>(curl/SnipDo/PopClip)"]
    end

    subgraph "Rust Backend (src-tauri/src/server.rs)"
        Server["tiny_http::Server"]
        Handler["http_handle(request: Request)"]
        Router{URL Matcher}
    end

    subgraph "Window Actions (src-tauri/src/window.rs)"
        ST["selection_translate()"]
        IT["input_translate()"]
        OR["ocr_recognize()"]
        OT["ocr_translate()"]
        CW["config_window()"]
        TT["text_translate(content)"]
    end

    ExternalApp -->|"HTTP Request"| Server
    Server --> Handler
    Handler --> Router
    
    Router -->|"/selection_translate"| ST
    Router -->|"/input_translate"| IT
    Router -->|"/ocr_recognize"| OR
    Router -->|"/ocr_translate"| OT
    Router -->|"/config"| CW
    Router -->|"/translate"| TT
```
Sources: [src-tauri/src/server.rs:8-50](), [src-tauri/src/server.rs:52-90]()

## API Endpoints

The Pot Desktop API supports the following endpoints as defined in the `http_handle` function [src-tauri/src/server.rs:34-50]():

| Endpoint | Method | Internal Function | Description |
|----------|--------|-------------------|-------------|
| `/` | POST | `text_translate()` | Translates text provided in the request body [src-tauri/src/server.rs:57-62]() |
| `/translate` | POST | `text_translate()` | Alias for `/` [src-tauri/src/server.rs:39]() |
| `/config` | GET | `config_window()` | Opens the application settings window [src-tauri/src/server.rs:52-55]() |
| `/selection_translate` | GET | `selection_translate()` | Triggers translation of currently selected system text [src-tauri/src/server.rs:64-67]() |
| `/input_translate` | GET | `input_translate()` | Opens the manual input translation window [src-tauri/src/server.rs:69-72]() |
| `/ocr_recognize` | GET | `ocr_recognize()` | Triggers OCR recognition on a new screenshot [src-tauri/src/server.rs:74-81]() |
| `/ocr_translate` | GET | `ocr_translate()` | Triggers OCR followed by translation [src-tauri/src/server.rs:83-90]() |

### Screenshot Parameter Handling
Endpoints for OCR support a `screenshot` query parameter to toggle between built-in capture and external file usage:
*   `?screenshot=false`: Calls `recognize_window()` or `image_translate()`, which typically looks for an existing file in the cache [src-tauri/src/server.rs:75-76](), [src-tauri/src/server.rs:84-85]().
*   `?screenshot=true` (or default): Calls `ocr_recognize()` or `ocr_translate()`, triggering the built-in screenshot utility [src-tauri/src/server.rs:78](), [src-tauri/src/server.rs:87]().

Sources: [src-tauri/src/server.rs:34-50](), [src-tauri/src/server.rs:74-90]()

## Usage Examples

### Shell Integration (curl)
To translate specific text via the command line:
```bash
curl -X POST -d "Hello world" "127.0.0.1:60828/translate"
```
To trigger a selection translation (simulating a hotkey):
```bash
curl "127.0.0.1:60828/selection_translate"
```

### External Screenshot Tools (Linux/Wayland)
On Wayland environments where built-in screenshots may fail, external tools can save to the Pot cache path and then notify the API:

```mermaid
sequenceDiagram
    participant User
    participant Tool as "External Tool (grim/slurp)"
    participant Cache as "pot_screenshot_cut.png"
    participant API as "Pot HTTP Server"
    
    User->>Tool: Execute Capture
    Tool->>Cache: Save to ~/.cache/com.pot-app.desktop/
    User->>API: GET /ocr_recognize?screenshot=false
    API->>Cache: Read Image Data
    API-->>User: Show Recognize Window
```
Sources: [README.md:324-342](), [README_EN.md:332-338]()

## Integration with External Tools

### PopClip (macOS)
The codebase includes scripts for PopClip integration. The `Pot.sh` script executes a curl command to the local API [ .scripts/popclip/Pot.sh](). The configuration defines the extension metadata and action [ .scripts/popclip/Config.plist:1-36]().

### SnipDo (Windows)
The `pot.pbar` extension is built using a PowerShell script (`pot.ps1`) that targets the local HTTP interface [ .scripts/snipdo/build.sh:1]().

## Implementation Details

### Server Lifecycle
The server port is retrieved from the internal configuration store using the key `server_port`. If not found, it defaults to `60828` [src-tauri/src/server.rs:9-14](). If the server fails to bind (e.g., port already in use), a system notification is shown to the user [src-tauri/src/server.rs:19-26]().

### Request Handling
All successful requests return a simple "ok" string with an HTTP 200 status via the `response_ok` helper [src-tauri/src/server.rs:92-95]().

```mermaid
graph LR
    subgraph "server.rs"
        start_server["start_server()"] --> thread["thread::spawn"]
        thread --> loop["incoming_requests() loop"]
        loop --> handle["http_handle()"]
        handle --> resp["response_ok()"]
    end
    
    subgraph "config.rs"
        get_port["get('server_port')"]
    end
    
    start_server -.-> get_port
```
Sources: [src-tauri/src/server.rs:8-32](), [src-tauri/src/server.rs:92-95]()

---

