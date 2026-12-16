# Page: TikTokDownloader Overview

# TikTokDownloader Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/application/TikTokDownloader.py](src/application/TikTokDownloader.py)

</details>



## Purpose and Scope

TikTokDownloader (also known as DouK-Downloader) is an open-source, HTTP-based data collection and file download tool for the Douyin (抖音) and TikTok platforms. The project provides a complete solution for acquiring content metadata, downloading media files, and persisting collected data in multiple formats. It is built using Python 3.12 and the HTTPX library, offering both interactive and programmatic access methods.

This overview introduces the project's capabilities, architecture, and operational modes. For installation instructions, see [Installation and Setup](#1.1). For detailed architectural information, see [System Architecture](#2). For specific usage patterns, refer to [User Interfaces](#4).

**Sources:** [README.md:1-23](), [README_EN.md:1-23](), [src/application/TikTokDownloader.py:49-56]()

## Project Capabilities

TikTokDownloader provides comprehensive data collection and download functionality across both platforms:

| Capability Category | Douyin (抖音) | TikTok |
|---------------------|---------------|--------|
| **Content Download** | Videos, images, live photos, music, cover images | Videos, images, music, cover images |
| **Batch Operations** | Account posts, likes, favorites, collection folders | Account posts, likes |
| **Live Content** | Stream URL extraction, FFmpeg-based recording | Stream URL extraction, FFmpeg-based recording |
| **Data Collection** | Comments, account details, search results, hot lists | Account details |
| **Content Organization** | Mixes/collections | Mixes/playlists |

Key technical features include:

- **Watermark Removal**: Downloads content without platform watermarks
- **Quality Control**: Automatically selects highest available video resolution
- **Incremental Downloads**: Skips previously downloaded content via ID tracking
- **Concurrent Processing**: Multi-threaded download architecture with configurable workers
- **Data Persistence**: Exports to CSV, XLSX, and SQLite formats
- **Proxy Support**: Configurable HTTP/HTTPS/SOCKS proxy for network requests
- **Authentication Management**: Cookie extraction from clipboard, browsers (Chromium/Firefox/Safari), or manual input

**Sources:** [README.md:24-75](), [README_EN.md:25-76]()

## Dual-Platform Architecture

The system implements symmetric dual-platform support through parallel API implementations and unified data processing:

```mermaid
graph TB
    subgraph "Platform Support"
        DY["Douyin Platform<br/>(抖音)"]
        TK["TikTok Platform"]
    end
    
    subgraph "API Layer"
        API_DY["API Class<br/>[api.py]"]
        API_TK["APITikTok Class<br/>[api_tiktok.py]"]
    end
    
    subgraph "Interface Classes"
        DY_ACCOUNT["Account<br/>[account.py]"]
        DY_DETAIL["Detail<br/>[detail.py]"]
        DY_LIVE["Live<br/>[live.py]"]
        DY_COMMENT["Comment<br/>[comment.py]"]
        DY_SEARCH["Search<br/>[search.py]"]
        
        TK_ACCOUNT["AccountTikTok<br/>[account_tiktok.py]"]
        TK_DETAIL["DetailTikTok<br/>[detail_tiktok.py]"]
        TK_LIVE["LiveTikTok<br/>[live_tiktok.py]"]
    end
    
    subgraph "Data Processing"
        EXTRACT["Extractor<br/>[extractor.py]"]
        NORMALIZE["Data Normalization<br/>SimpleNamespace Objects"]
    end
    
    subgraph "Authentication"
        COOKIE_DY["Cookie Management<br/>msToken + ttwid"]
        COOKIE_TK["Cookie Management<br/>msToken + tt_chain_token"]
        ENCRYPT_DY["ABogus Signing<br/>[a_bogus.py]"]
        ENCRYPT_TK["XBogus/XGnarly Signing<br/>[x_bogus.py, xg.py]"]
    end
    
    DY --> API_DY
    TK --> API_TK
    
    API_DY --> DY_ACCOUNT
    API_DY --> DY_DETAIL
    API_DY --> DY_LIVE
    API_DY --> DY_COMMENT
    API_DY --> DY_SEARCH
    
    API_TK --> TK_ACCOUNT
    API_TK --> TK_DETAIL
    API_TK --> TK_LIVE
    
    DY_ACCOUNT --> EXTRACT
    DY_DETAIL --> EXTRACT
    TK_ACCOUNT --> EXTRACT
    TK_DETAIL --> EXTRACT
    
    EXTRACT --> NORMALIZE
    
    API_DY --> COOKIE_DY
    API_DY --> ENCRYPT_DY
    
    API_TK --> COOKIE_TK
    API_TK --> ENCRYPT_TK
```

The `Parameter` class in [src/config/parameter.py]() maintains separate configuration states for each platform, including platform-specific cookies, headers, and API endpoints. The `Extractor` class in [src/extract/extractor.py]() normalizes platform-specific API responses into unified data structures for downstream processing.

**Sources:** README diagrams (Diagram 1), [src/application/TikTokDownloader.py:390-406]()

## Operational Modes

TikTokDownloader provides four distinct operational modes, each suited for different use cases:

```mermaid
graph LR
    MAIN["TikTokDownloader<br/>[TikTokDownloader.py:49]"]
    
    subgraph "Operational Modes"
        TERMINAL["Terminal Interactive Mode<br/>TikTok Class<br/>[main_terminal.py]"]
        MONITOR["Clipboard Monitor<br/>ClipboardMonitor Class<br/>[main_monitor.py]"]
        API["Web API Server<br/>APIServer Class<br/>[main_server.py]"]
        WEBUI["Web UI Mode<br/>(Currently Disabled)"]
    end
    
    subgraph "Configuration"
        PARAM["Parameter<br/>[parameter.py]"]
        DB["Database<br/>[database.py]"]
        SETTINGS["settings.json<br/>Runtime Configuration"]
    end
    
    MAIN -->|"complete()"| TERMINAL
    MAIN -->|"monitor()"| MONITOR
    MAIN -->|"server()"| API
    MAIN -->|"disable_function()"| WEBUI
    
    MAIN --> PARAM
    MAIN --> DB
    PARAM --> SETTINGS
    
    TERMINAL --> PARAM
    TERMINAL --> DB
    MONITOR --> PARAM
    MONITOR --> DB
    API --> PARAM
    API --> DB
```

### Mode Descriptions

| Mode | Primary Class | Entry Method | Use Case |
|------|---------------|--------------|----------|
| **Terminal Interactive** | `TikTok` | `complete()` | Menu-driven CLI for manual operations with 16+ functions |
| **Clipboard Monitor** | `ClipboardMonitor` | `monitor()` | Background service that auto-detects and processes platform links |
| **Web API** | `APIServer` | `server()` | FastAPI server (port 5555) for programmatic access via HTTP |
| **Web UI** | N/A | `disable_function()` | Browser-based interface (under refactoring) |

Each mode initializes with a shared `Parameter` instance that provides configuration, authentication, and HTTP client management. The `Database` instance provides persistent storage for configuration, download records, and collected data.

**Sources:** [src/application/TikTokDownloader.py:106-143](), [src/application/main_terminal.py](), [src/application/main_monitor.py](), [src/application/main_server.py](), README diagrams (Diagram 3)

## Application Lifecycle

The application follows a structured initialization and runtime lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant App as "TikTokDownloader"
    participant DB as "Database"
    participant Param as "Parameter"
    participant Mode as "Operational Mode"
    
    User->>Main: Execute program
    Main->>App: __init__()
    App->>App: rename_compatible()
    App->>DB: __aenter__()
    App->>DB: read_config_data()
    App->>DB: read_option_data()
    App->>App: set_language()
    
    App->>App: disclaimer()
    
    alt Disclaimer Accepted
        App->>App: check_settings(restart=False)
        App->>Param: __init__(settings, cookie, logger, recorder)
        App->>Param: set_headers_cookie()
        App->>App: start periodic_update_params thread
        
        App->>App: main_menu()
        User->>App: Select mode
        App->>Mode: run()
        Mode->>Param: Use configuration
        Mode->>DB: Read/write data
        Mode-->>App: Complete
        
        App->>Param: close_client()
        App->>App: close()
        App->>DB: __aexit__()
    else Disclaimer Rejected
        App->>DB: __aexit__()
    end
```

Key lifecycle components:

- **Initialization** ([TikTokDownloader.py:57-76]()): Creates console, settings, database, and cookie manager instances
- **Configuration Loading** ([TikTokDownloader.py:82-98]()): Reads persistent configuration from SQLite database
- **Parameter Setup** ([TikTokDownloader.py:387-406]()): Initializes runtime state with settings, authentication, and HTTP clients
- **Background Thread** ([TikTokDownloader.py:417-438]()): Periodically updates authentication tokens (msToken, ttwid) at `COOKIE_UPDATE_INTERVAL`
- **Cleanup** ([TikTokDownloader.py:440-445]()): Closes HTTP clients, stops background thread, removes empty directories

**Sources:** [src/application/TikTokDownloader.py:57-105](), [src/application/TikTokDownloader.py:387-445]()

## Core Component Mapping

The following table maps high-level system components to their primary code entities:

| System Component | Primary Classes | File Paths | Responsibilities |
|------------------|-----------------|------------|------------------|
| **Application Orchestrator** | `TikTokDownloader` | [src/application/TikTokDownloader.py]() | Lifecycle management, mode selection, configuration updates |
| **Configuration Management** | `Parameter`, `Settings` | [src/config/parameter.py](), [src/config/settings.py]() | Runtime state, settings file I/O, validation |
| **Authentication** | `Cookie`, `MsToken`, `TtWid`, `ABogus`, `XBogus` | [src/module/cookie.py](), [src/encrypt/]() | Cookie extraction, token generation, request signing |
| **Data Acquisition** | `API`, `APITikTok`, `Account`, `Detail`, `Live`, etc. | [src/interface/]() | Platform API requests, parameter generation |
| **Data Extraction** | `Extractor` | [src/extract/extractor.py]() | Response parsing, data normalization |
| **Link Processing** | `ExtractorTikTok`, `LinkExtractor` | [src/link/]() | URL pattern matching, ID extraction |
| **Download Management** | `Downloader`, `DownloadRecorder` | [src/downloader/](), [src/manager/recorder.py]() | Multi-threaded downloads, deduplication |
| **Storage** | `RecordManager`, `CSVLogger`, `XLSXLogger`, `SQLLogger` | [src/record/]() | Data export to CSV/XLSX/SQLite |
| **Caching** | `Cache` | [src/manager/cache.py]() | File/folder rename synchronization |
| **Database** | `Database` | [src/manager/database.py]() | SQLite persistence for config, records |

**Sources:** [src/application/TikTokDownloader.py](), [src/config/](), [src/interface/](), [src/extract/](), [src/downloader/](), [src/manager/]()

## Data Flow Overview

The end-to-end data flow follows this pattern:

```mermaid
flowchart TD
    INPUT["User Input<br/>URLs/Account IDs"]
    
    LINK["Link Processing<br/>ExtractorTikTok.run()<br/>LinkExtractor.run()"]
    
    API["API Request<br/>API.request()<br/>APITikTok.request()"]
    
    SIGN["Request Signing<br/>ABogus/XBogus/XGnarly"]
    
    EXTRACT["Data Extraction<br/>Extractor.run()"]
    
    FILTER["Filtering<br/>date ranges<br/>custom rules<br/>file size limits"]
    
    subgraph "Output Paths"
        RECORD["Download Recording<br/>DownloadRecorder.add_id()"]
        DOWNLOAD["File Download<br/>Downloader.run()"]
        STORAGE["Data Export<br/>RecordManager"]
    end
    
    FINAL["Final Output<br/>Media Files + Metadata"]
    
    INPUT --> LINK
    LINK --> API
    API --> SIGN
    SIGN --> EXTRACT
    EXTRACT --> FILTER
    FILTER --> RECORD
    RECORD --> DOWNLOAD
    FILTER --> STORAGE
    DOWNLOAD --> FINAL
    STORAGE --> FINAL
```

This pipeline processes inputs through link extraction, API requests, data normalization, filtering, and parallel output to both file storage and metadata databases. The `Parameter` instance provides configuration at each stage, while the `DownloadRecorder` prevents duplicate downloads across runs.

**Sources:** README diagrams (Diagram 2), [src/application/TikTokDownloader.py](), [src/interface/](), [src/extract/](), [src/downloader/]()

## Version Information

The project maintains version information through constants in [src/application/TikTokDownloader.py:50-53]():

- `VERSION_MAJOR`: Major version number
- `VERSION_MINOR`: Minor version number  
- `VERSION_BETA`: Beta/development flag

The `check_update()` method [TikTokDownloader.py:236-269]() compares local version against GitHub releases to notify users of available updates.

**Sources:** [src/application/TikTokDownloader.py:50-56](), [src/application/TikTokDownloader.py:236-269](), [README.md:13]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This page covers the installation process for DouK-Downloader and the initial configuration required to begin using the application. It provides step-by-step instructions for both pre-compiled executable installation and Python environment setup, along with the mandatory cookie configuration needed for API access.

For deployment strategies including Docker containerization and server deployment, see [Deployment Options](#1.2). For detailed configuration parameters and settings management, see [Configuration System](#2.2). For in-depth authentication mechanisms, see [Authentication and Token Management](#3).

---

## Prerequisites

### System Requirements

| Component | Requirement |
|-----------|------------|
| **Operating System** | Windows 10+, macOS 10.13+, or Linux |
| **Python Version** | 3.12.x (if running from source) |
| **Terminal** | Windows Terminal (recommended for Windows) |
| **Administrator Access** | Required for browser cookie extraction on Windows |
| **Network** | Internet access for platform API requests |

**Note:** The application uses Python 3.12 specifically. Both `pyproject.toml` and `requirements.txt` specify Python 3.12 as the required version.

Sources: [README.md:142](), [README_EN.md:145](), [pyproject.toml:10]()

---

### Dependency Overview

The following table lists the core dependencies and their purposes:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `httpx[socks]` | >=0.28.1 | Async HTTP client with SOCKS proxy support |
| `aiofiles` | >=24.1.0 | Async file I/O operations |
| `aiosqlite` | >=0.21.0 | Async SQLite database access |
| `fastapi` | >=0.120.3 | Web API server framework |
| `uvicorn` | >=0.35.0 | ASGI server for FastAPI |
| `rich` | >=14.1.0 | Terminal formatting and progress display |
| `pydantic` | >=2.11.7 | Data validation and settings management |
| `rookiepy` | >=0.5.6 | Browser cookie extraction |
| `openpyxl` | >=3.1.5 | Excel file generation |
| `lxml` | >=6.0.0 | XML/HTML parsing |
| `emoji` | >=2.14.1 | Emoji handling in filenames |
| `pyperclip` | >=1.9.0 | Clipboard operations |
| `gmssl` | >=3.2.2 | Chinese cryptographic standards |
| `qrcode` | ==8.2 | QR code generation (deprecated feature) |

Sources: [requirements.txt:1-30](), [pyproject.toml:11-25]()

---

## Installation Methods

### Method 1: Pre-compiled Executable Installation

This method is recommended for users who want immediate access without configuring a Python environment.

```mermaid
flowchart TB
    Start["User starts installation"]
    
    Download["Download executable<br/>from Releases/Actions"]
    Extract["Extract compressed archive"]
    
    CheckOS{"Operating<br/>System?"}
    
    MacFix["Execute:<br/>xattr -cr main.app"]
    WindowsRun["Run: main.exe"]
    MacRun["Run: main.app"]
    
    Complete["Installation complete"]
    
    Start --> Download
    Download --> Extract
    Extract --> CheckOS
    
    CheckOS -->|"macOS"| MacFix
    CheckOS -->|"Windows/Linux"| WindowsRun
    
    MacFix --> MacRun
    WindowsRun --> Complete
    MacRun --> Complete
```

**Installation Steps:**

1. **Download the executable package:**
   - Navigate to the [Releases page](https://github.com/JoeanAmier/TikTokDownloader/releases/latest)
   - OR download from [GitHub Actions](https://github.com/JoeanAmier/TikTokDownloader/actions) for latest build
   - Select the appropriate package for your operating system

2. **Extract the archive:**
   - Unzip the downloaded file to your desired location
   - The extracted folder contains the `main` executable and `_internal/` directory

3. **Platform-specific setup:**
   - **macOS:** Run `xattr -cr main.app` in terminal to remove security restrictions (one-time only)
   - **Windows/Linux:** No additional steps required

4. **Launch the application:**
   - Double-click `main` (macOS/Linux) or `main.exe` (Windows)
   - The terminal will open and display the application interface

**File Structure After Extraction:**
```
TikTokDownloader/
├── main or main.exe          # Application executable
└── _internal/
    ├── Volume/               # Data storage directory
    │   ├── settings.json     # Configuration file (created on first run)
    │   └── cache/            # Cache and download records
    └── [runtime libraries]   # Python runtime and dependencies
```

Sources: [README.md:133-138](), [README_EN.md:136-141](), [README.md:310-311]()

---

### Method 2: Python Environment Installation

This method is recommended for developers and users who need to customize the code or run the latest source version.

```mermaid
flowchart TB
    Start["User starts installation"]
    
    CheckPython{"Python 3.12<br/>installed?"}
    InstallPython["Install Python 3.12<br/>from python.org"]
    
    DownloadSource["Download source code<br/>from Releases/Repository"]
    
    CreateVenv["Optional:<br/>python -m venv venv"]
    ActivateVenv["Optional:<br/>Activate virtual environment"]
    
    InstallDeps["pip install -r requirements.txt"]
    
    RunApp["python main.py"]
    
    Complete["Installation complete"]
    
    Start --> CheckPython
    CheckPython -->|"No"| InstallPython
    CheckPython -->|"Yes"| DownloadSource
    InstallPython --> DownloadSource
    
    DownloadSource --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallDeps
    InstallDeps --> RunApp
    RunApp --> Complete
```

**Installation Steps:**

1. **Install Python 3.12:**
   - Download from [python.org](https://www.python.org/)
   - Verify installation: `python --version` should show `3.12.x`

2. **Download source code:**
   - Clone repository: `git clone https://github.com/JoeanAmier/TikTokDownloader.git`
   - OR download ZIP from Releases page

3. **Create virtual environment (optional but recommended):**
   ```bash
   cd TikTokDownloader
   python -m venv venv
   ```

4. **Activate virtual environment:**
   - **Windows PowerShell:** `.\venv\Scripts\activate.ps1`
   - **Windows CMD:** `venv\Scripts\activate`
   - **macOS/Linux:** `source venv/bin/activate`

5. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   **Alternative with mirror (faster in China):**
   ```bash
   pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
   ```

6. **Launch the application:**
   ```bash
   python main.py
   ```

**Directory Structure:**
```
TikTokDownloader/
├── main.py                   # Application entry point
├── requirements.txt          # Dependency specifications
├── pyproject.toml           # Project metadata and dependencies
├── src/                     # Source code modules
├── static/                  # Static resources
├── locale/                  # Internationalization files
└── Volume/                  # Data directory (created on first run)
    ├── settings.json        # Configuration file
    ├── cache/               # Download tracking database
    └── downloads/           # Default download location
```

Sources: [README.md:139-147](), [README_EN.md:142-150](), [pyproject.toml:1-25]()

---

## Initial Configuration

### Application First Run

On first launch, the application performs initial setup through an interactive workflow:

```mermaid
stateDiagram-v2
    [*] --> DisplayDisclaimer
    
    DisplayDisclaimer: Display Disclaimer
    AcceptTerms: Accept Terms
    CheckCookie: Check Cookie Status
    
    DisplayDisclaimer --> AcceptTerms
    AcceptTerms --> CheckCookie
    
    state CheckCookie {
        [*] --> NoCookie
        NoCookie --> CookieSetupMenu
        
        state CookieSetupMenu {
            [*] --> ShowOptions
            ShowOptions --> Option1: Clipboard
            ShowOptions --> Option2: Browser
            ShowOptions --> Option3: QR (Invalid)
            
            Option1 --> ClipboardRead: "Read from clipboard"
            Option2 --> BrowserRead: "Select browser type"
            Option3 --> Deprecated: "Deprecated method"
            
            ClipboardRead --> CookieWritten
            BrowserRead --> CookieWritten
            CookieWritten --> [*]
        }
    }
    
    CheckCookie --> MainMenu: Cookie configured
    MainMenu --> [*]
```

**Interactive Prompts:**

1. **Disclaimer Acceptance:**
   - Application displays the GPL-3.0 license terms
   - User must acknowledge terms to proceed
   - Input required as per prompt

2. **Cookie Configuration:**
   - Application checks for existing cookie in `settings.json`
   - If not found, presents cookie setup options
   - User selects acquisition method (see Cookie Setup section below)

3. **Main Menu Access:**
   - After successful cookie configuration, main menu appears
   - User can now access all application functions

Sources: [README.md:149-167](), [README_EN.md:152-171]()

---

### Cookie Setup

Cookie configuration is **mandatory** for API access to Douyin and TikTok platforms. The application provides three methods for cookie acquisition:

#### Cookie Setup Workflow Diagram

```mermaid
flowchart TB
    Start["Cookie Setup Required"]
    
    Menu["Cookie Setup Menu"]
    
    Method1["Method 1:<br/>Clipboard Read"]
    Method2["Method 2:<br/>Browser Extraction"]
    Method3["Method 3:<br/>QR Code Login<br/>(DEPRECATED)"]
    
    Clipboard_Copy["1. Copy cookie from browser<br/>DevTools (F12) → Network tab"]
    Clipboard_Paste["2. Paste to clipboard"]
    Clipboard_Select["3. Select 'Read from Clipboard'"]
    
    Browser_Select["1. Select 'Read from Browser'"]
    Browser_Input["2. Input browser type:<br/>chromium/chrome/edge/firefox/safari"]
    Browser_Admin["3. Run as admin (Windows)<br/>for Chrome/Edge/Chromium"]
    
    Parse["Cookie parsing via<br/>rookiepy library"]
    
    Write["Write to settings.json<br/>Parameter class"]
    
    Complete["Cookie configured<br/>Ready to use"]
    
    Start --> Menu
    
    Menu --> Method1
    Menu --> Method2
    Menu --> Method3
    
    Method1 --> Clipboard_Copy
    Clipboard_Copy --> Clipboard_Paste
    Clipboard_Paste --> Clipboard_Select
    Clipboard_Select --> Write
    
    Method2 --> Browser_Select
    Browser_Select --> Browser_Input
    Browser_Input --> Browser_Admin
    Browser_Admin --> Parse
    Parse --> Write
    
    Method3 -.->|"No longer functional"| Menu
    
    Write --> Complete
```

#### Method 1: Clipboard Reading (Recommended)

**Advantages:** Platform-independent, no admin rights required, works with any browser

**Steps:**

1. Open the target platform (Douyin/TikTok) in your browser while logged in
2. Open Developer Tools (F12)
3. Navigate to Network tab
4. Refresh the page
5. Click on any request to the platform
6. Find the `Cookie` header in Request Headers
7. Copy the entire cookie string
8. Return to TikTokDownloader
9. Select "从剪贴板读取 Cookie" (Read Cookie from Clipboard)
10. Application automatically reads clipboard and validates cookie format

**Cookie Format Example:**
```
sessionid=...; odin_tt=...; sid_guard=...; uid_tt=...; ...
```

The application uses the `pyperclip` library to read clipboard contents and parses the cookie string into the `settings.json` configuration file.

Sources: [README.md:152-154](), [README_EN.md:155-157](), [requirements.txt:22]()

#### Method 2: Browser Cookie Extraction

**Advantages:** Automatic extraction, no manual copying required

**Requirements:**
- Windows: Administrator privileges for Chromium-based browsers
- Supported browsers: Chromium, Chrome, Edge, Firefox, Safari

**Steps:**

1. Ensure you are logged into the platform in your browser
2. Select "从浏览器读取 Cookie" (Read Cookie from Browser)
3. Enter browser name or number when prompted:
   - `chromium` or `1`
   - `chrome` or `2`
   - `edge` or `3`
   - `firefox` or `4`
   - `safari` or `5`
4. Application uses `rookiepy` library to extract cookies from browser storage
5. Cookies are automatically written to configuration

**Technical Implementation:**
The application uses the `rookiepy` package (version >=0.5.6) to access browser cookie databases. On Windows, Chromium-based browsers require administrator privileges due to cookie encryption with Windows DPAPI (Data Protection API).

Sources: [README.md:156-157](), [README_EN.md:159-160](), [README.md:218](), [requirements.txt:28]()

#### Method 3: QR Code Login (Deprecated)

This method is **no longer functional** and should not be used. The option remains in the interface but will not successfully acquire cookies.

Sources: [README.md:159-163](), [README_EN.md:162-166]()

---

### Settings File Structure

Upon first run or after cookie setup, the application creates `settings.json` in the `_internal/Volume/` (executable) or `Volume/` (source) directory. This file is managed by the `Settings` class.

**Key Configuration Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `cookie` | string | Platform authentication cookie | (empty) |
| `proxy` | string | HTTP/HTTPS/SOCKS proxy URL | `""` |
| `folder_name` | string | Download directory name | `"Download"` |
| `name_format` | string | File naming template | `"nickname_mark_create_time"` |
| `storage_format` | string | Metadata storage format | `""` (CSV/XLSX/SQLite) |
| `folder_mode` | boolean | Organize files by account | `false` |
| `max_workers` | integer | Concurrent download threads | `4` |
| `max_pages` | integer | Maximum API request pages | `0` (unlimited) |
| `earliest` | string | Filter: earliest publish date | `""` |
| `latest` | string | Filter: latest publish date | `""` |

**Example `settings.json`:**
```json
{
  "cookie": "sessionid=xxxxx; odin_tt=xxxxx; ...",
  "proxy": "",
  "folder_name": "Download",
  "name_format": "nickname_mark_create_time",
  "storage_format": "",
  "folder_mode": false,
  "language": "zh_CN",
  "max_workers": 4,
  "max_pages": 0,
  "douyin_platform": true,
  "tiktok_platform": true
}
```

The `Settings` class reads this file on startup and validates all parameters. The `Parameter` class then uses these settings to initialize runtime configuration.

For detailed configuration options, see [Configuration System](#2.2).

Sources: [README.md:214-216](), Configuration System architecture diagrams

---

## Verification and Testing

### Verify Installation

After completing installation and cookie setup, verify the application is working correctly:

**Test Sequence:**

```mermaid
flowchart LR
    Start["Start Application"]
    Menu["Main Menu Displayed"]
    Terminal["Select Terminal Mode"]
    Function["Select 'Batch Download<br/>Link Works'"]
    Input["Input Douyin/TikTok link"]
    Download["File downloads successfully"]
    Success["✓ Installation verified"]
    
    Start --> Menu
    Menu --> Terminal
    Terminal --> Function
    Function --> Input
    Input --> Download
    Download --> Success
```

**Quick Test Steps:**

1. Launch the application
2. From main menu, select `终端交互模式` (Terminal Interactive Mode)
3. Select `批量下载链接作品(通用)` (Batch Download Link Works)
4. Select `手动输入待采集的作品链接` (Manually input work links)
5. Paste a public Douyin video link
6. Press Enter
7. Verify file downloads to configured directory

**Expected Output:**
- Download progress bar appears (via `rich` library)
- File saved to `Download/` directory
- Metadata record created (if storage format configured)
- Success message displayed

Sources: [README.md:165-167](), [README_EN.md:168-170]()

---

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **"Python version mismatch"** | Wrong Python version | Install Python 3.12.x specifically |
| **"ModuleNotFoundError"** | Dependencies not installed | Run `pip install -r requirements.txt` |
| **"Permission denied" (macOS)** | Security restriction on executable | Run `xattr -cr main.app` |
| **"Access denied" browser cookies** | Insufficient privileges (Windows) | Run as Administrator |
| **"Cookie invalid"** | Cookie expired or malformed | Re-acquire cookie using clipboard method |
| **"Proxy connection failed"** | Invalid proxy configuration | Clear `proxy` field in settings.json or fix proxy URL |
| **"UTF-8 encoding error"** | Terminal encoding issue | Use Windows Terminal or set `PYTHONIOENCODING=utf-8` |

**Troubleshooting Cookie Issues:**

The most common setup issue is cookie configuration. Cookies expire periodically and must be refreshed:

- **Symptom:** API requests fail with authentication errors
- **Solution:** Re-run cookie setup process
- **Note:** Cookie only needs updating when expired, not on every run

Sources: [README.md:197-201](), [README.md:218](), [README_EN.md:197-205]()

---

### Post-Installation Steps

After successful installation and verification:

1. **Configure additional settings** (optional):
   - Edit `settings.json` for custom download paths, naming formats, proxy settings
   - See [Configuration System](#2.2) for parameter details

2. **Set up batch operations** (optional):
   - Configure `accounts_urls` for batch account downloads
   - Configure `mix_urls` for batch collection downloads
   - See [Configuration System](#2.2) for URL list configuration

3. **Explore operation modes**:
   - Terminal Interactive Mode - menu-driven interface
   - Web API Mode - programmatic access via FastAPI
   - Clipboard Monitor Mode - automatic link detection
   - See [User Interfaces](#4) for mode details

4. **Review authentication details**:
   - Cookie expiration and renewal
   - Token generation (MsToken, TtWid)
   - Request signing (ABogus, XBogus)
   - See [Authentication and Token Management](#3)

Sources: [README.md:207-221](), Architecture diagrams

---

## Summary

This page covered:

- **Prerequisites**: Python 3.12, system requirements, dependency overview
- **Installation Methods**: Pre-compiled executables and Python environment setup
- **Initial Configuration**: First-run workflow and mandatory cookie setup
- **Verification**: Testing installation and troubleshooting common issues

**Next Steps:**
- For deployment strategies including Docker, see [Deployment Options](#1.2)
- For detailed configuration parameters, see [Configuration System](#2.2)
- For authentication mechanisms, see [Authentication and Token Management](#3)
- For usage instructions, see [User Interfaces](#4)

Sources: [README.md:124-221](), [README_EN.md:127-225](), [pyproject.toml:1-116](), [requirements.txt:1-31]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Manually_build_executable_programs.yml](.github/workflows/Manually_build_executable_programs.yml)
- [.github/workflows/Release_build_executable_program.yml](.github/workflows/Release_build_executable_program.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document describes the various deployment methods available for TikTokDownloader (DouK-Downloader), including standalone executables, Python environment execution, Docker containerization, and automated builds via GitHub Actions. Each deployment option offers different trade-offs between ease of use, customization, and platform compatibility.

For information about initial configuration and setup procedures after deployment, see [Installation and Setup](#1.1). For details about system architecture and component relationships, see [System Architecture](#2).

---

## Deployment Architecture Overview

```mermaid
graph TB
    subgraph "Pre-Built Deployment"
        RELEASES["GitHub Releases<br/>Pre-compiled Binaries"]
        ACTIONS["GitHub Actions<br/>Custom Builds"]
        EXECUTABLE["Standalone Executable<br/>main / main.exe / main.app"]
    end
    
    subgraph "Source Deployment"
        SOURCE["Source Code<br/>GitHub Repository"]
        VENV["Virtual Environment<br/>python -m venv venv"]
        DEPS["Dependencies<br/>pip install -r requirements.txt"]
        PYTHON_RUN["Python Execution<br/>python main.py"]
    end
    
    subgraph "Container Deployment"
        DOCKERFILE["Dockerfile<br/>Multi-stage Build"]
        DOCKERHUB["Docker Hub<br/>joeanamier/tiktok-downloader"]
        GHCR["GitHub Container Registry<br/>ghcr.io/joeanamier/tiktok-downloader"]
        CONTAINER["Docker Container<br/>Volume Mount + Port Mapping"]
    end
    
    RELEASES --> EXECUTABLE
    ACTIONS --> EXECUTABLE
    
    SOURCE --> VENV
    VENV --> DEPS
    DEPS --> PYTHON_RUN
    
    DOCKERFILE --> CONTAINER
    DOCKERHUB --> CONTAINER
    GHCR --> CONTAINER
    
    EXECUTABLE --> RUNTIME["Runtime Execution"]
    PYTHON_RUN --> RUNTIME
    CONTAINER --> RUNTIME
    
    style RELEASES fill:#f9f9f9
    style SOURCE fill:#f9f9f9
    style DOCKERFILE fill:#f9f9f9
```

**Sources:** [README.md:128-191](), [README_EN.md:130-192]()

---

## Standalone Executable Deployment

### Overview

The standalone executable deployment provides a self-contained binary that includes the Python interpreter and all dependencies bundled together. This is the simplest deployment option for end users who do not have Python installed.

### Supported Platforms

| Platform | Architecture | Executable Name | Notes |
|----------|-------------|-----------------|-------|
| Windows 10+ | x64 | `main.exe` | Requires administrator privileges for browser cookie access |
| Windows 11 | ARM64 | `main.exe` | Native ARM support |
| macOS (Intel) | x86_64 | `main.app` | Requires security flag removal on first run |
| macOS (Apple Silicon) | ARM64 | `main.app` | Native ARM support |

### Obtaining Pre-Built Executables

**Option 1: Official Releases**

Download from the [GitHub Releases page](https://github.com/JoeanAmier/TikTokDownloader/releases/latest). Each release includes:
- Compiled binaries for all supported platforms
- Version-tagged naming: `DouK-Downloader_V{version}_{OS}_{arch}.zip`

**Option 2: GitHub Actions Artifacts**

Download from recent [Actions runs](https://github.com/JoeanAmier/TikTokDownloader/actions). These provide:
- Latest builds from `master` or `develop` branches
- Date-stamped naming: `DouK-Downloader_{OS}_{arch}_{date}`
- 90-day retention period

### Deployment Steps

1. **Download and Extract**
   ```bash
   # Extract the archive
   unzip DouK-Downloader_*.zip -d DouK-Downloader
   cd DouK-Downloader
   ```

2. **macOS Security Configuration** (macOS only)
   ```bash
   # Remove quarantine attribute (required on first run)
   xattr -cr main.app
   ```

3. **Execute the Application**
   - **Windows**: Double-click `main.exe` or run from terminal
   - **macOS**: Double-click `main.app` or run `open main.app` from terminal

### Directory Structure

```
DouK-Downloader/
├── main.exe / main.app          # Application executable
├── _internal/                   # Bundled dependencies and runtime
│   ├── Volume/                  # Persistent data (created on first run)
│   │   ├── settings.json        # Configuration file
│   │   ├── cache.db             # Cache database
│   │   └── temp/                # Temporary downloads
│   ├── Python libraries...      # Bundled Python packages
│   └── Runtime files...         # PyInstaller runtime components
├── static/                      # Static resources
└── locale/                      # Internationalization files
```

### Updating Standalone Executables

**Method 1: Preserve Data**
```bash
# Copy Volume directory from old version
cp -r old_version/_internal/Volume new_version/_internal/
```

**Method 2: In-Place Update**
```bash
# Extract new version over old version (do not run first)
unzip -o DouK-Downloader_V*.zip -d existing_installation
```

**Sources:** [README.md:128-138](), [README.md:308-311](), [README_EN.md:130-141](), [README_EN.md:318-321]()

---

## Python Environment Deployment

### System Requirements

- **Python Version**: 3.12 (required, not 3.13+)
- **Operating System**: Windows 10+, macOS 10.15+, Linux (most distributions)
- **Disk Space**: ~500MB for dependencies
- **Memory**: 2GB minimum, 4GB recommended

### Deployment Process

```mermaid
flowchart LR
    CLONE["Clone Repository<br/>git clone"] --> VENV_CREATE["Create Virtual Environment<br/>python -m venv venv"]
    VENV_CREATE --> VENV_ACTIVATE["Activate Environment<br/>source venv/bin/activate"]
    VENV_ACTIVATE --> INSTALL_DEPS["Install Dependencies<br/>pip install -r requirements.txt"]
    INSTALL_DEPS --> RUN["Execute Application<br/>python main.py"]
    
    CLONE -.->|Optional| VENV_CREATE
```

### Step-by-Step Deployment

**1. Obtain Source Code**

```bash
# Option 1: Clone repository
git clone https://github.com/JoeanAmier/TikTokDownloader.git
cd TikTokDownloader

# Option 2: Download and extract release source
wget https://github.com/JoeanAmier/TikTokDownloader/archive/refs/heads/master.zip
unzip master.zip && cd TikTokDownloader-master
```

**2. Create Virtual Environment** (optional but recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
.\venv\Scripts\activate.ps1      # PowerShell
venv\Scripts\activate             # Command Prompt

# Activate on Unix/macOS
source venv/bin/activate
```

**3. Install Dependencies**

```bash
# Install from PyPI (with Chinese mirror for faster downloads)
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# Or install from default PyPI
pip install -r requirements.txt
```

The `requirements.txt` includes critical dependencies:
- `httpx[http2]` - Async HTTP client with HTTP/2 support
- `fastapi[standard]` - Web API framework
- `rich` - Terminal formatting
- `aiosqlite` - Async SQLite operations
- `emoji` - Unicode emoji handling
- `rookie` - Browser cookie extraction
- Platform-specific encryption modules

**4. Execute Application**

```bash
python main.py

# Or with explicit Python version
python3.12 main.py
```

### Virtual Environment Benefits

| Aspect | With venv | Without venv |
|--------|-----------|--------------|
| Dependency Isolation | ✅ Isolated from system packages | ❌ Modifies system Python |
| Version Conflicts | ✅ Prevents conflicts | ⚠️ May conflict with other projects |
| Cleanup | ✅ Delete folder to remove | ⚠️ Manual uninstall required |
| Reproducibility | ✅ Consistent environment | ⚠️ Depends on system state |

### Directory Structure

```
TikTokDownloader/
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
├── src/                         # Source code
│   ├── __init__.py
│   ├── application/             # Application layer
│   ├── custom/                  # Custom utilities
│   ├── encrypt/                 # Encryption modules
│   ├── extract/                 # Data extraction
│   ├── interface/               # API interfaces
│   ├── link/                    # Link processing
│   ├── manager/                 # Managers (cache, recorder)
│   ├── record/                  # Data persistence
│   ├── storage/                 # File storage
│   └── translation/             # i18n support
├── locale/                      # Translation files
├── static/                      # Static resources
├── venv/                        # Virtual environment (if created)
└── Volume/                      # Runtime data (created on first run)
```

**Sources:** [README.md:139-149](), [README_EN.md:142-151]()

---

## Docker Container Deployment

### Container Architecture

```mermaid
graph TB
    subgraph "Build Process"
        DOCKERFILE["Dockerfile<br/>Multi-stage Build"]
        BUILDER["Stage 1: Builder<br/>python:3.12-bullseye<br/>Compile Dependencies"]
        FINAL["Stage 2: Final<br/>python:3.12-slim<br/>Runtime Environment"]
    end
    
    subgraph "Image Sources"
        BUILD_LOCAL["Local Build<br/>docker build"]
        DOCKER_HUB["Docker Hub<br/>joeanamier/tiktok-downloader"]
        GHCR_REGISTRY["GitHub Container Registry<br/>ghcr.io/joeanamier/tiktok-downloader"]
    end
    
    subgraph "Container Runtime"
        CONTAINER_INSTANCE["Container Instance"]
        PORT_MAPPING["Port Mapping<br/>host:5555 → container:5555"]
        VOLUME_MOUNT["Volume Mount<br/>tiktok_downloader_volume:/app/Volume"]
        APP_EXECUTION["Application Execution<br/>python main.py"]
    end
    
    DOCKERFILE --> BUILDER
    BUILDER --> FINAL
    FINAL --> BUILD_LOCAL
    
    BUILD_LOCAL --> CONTAINER_INSTANCE
    DOCKER_HUB --> CONTAINER_INSTANCE
    GHCR_REGISTRY --> CONTAINER_INSTANCE
    
    CONTAINER_INSTANCE --> PORT_MAPPING
    CONTAINER_INSTANCE --> VOLUME_MOUNT
    CONTAINER_INSTANCE --> APP_EXECUTION
```

### Multi-Stage Dockerfile Design

The [Dockerfile:1-48]() implements a two-stage build process to minimize image size:

**Stage 1: Builder** (`python:3.12-bullseye`)
- Full Debian environment with build tools
- Installs system dependencies: `build-essential`
- Compiles Python packages requiring C extensions (uvloop, httptools)
- Installs all dependencies to `/install` prefix

**Stage 2: Final Image** (`python:3.12-slim`)
- Minimal Debian environment (~120MB base)
- Copies compiled dependencies from builder stage
- Copies application code and static resources
- Exposes port 5555 for Web API mode
- Creates `/app/Volume` mount point

### Image Acquisition

**Option 1: Build from Dockerfile**

```bash
# Clone repository
git clone https://github.com/JoeanAmier/TikTokDownloader.git
cd TikTokDownloader

# Build image
docker build -t tiktok-downloader:local .
```

**Option 2: Pull from Docker Hub**

```bash
docker pull joeanamier/tiktok-downloader:latest
```

**Option 3: Pull from GitHub Container Registry**

```bash
docker pull ghcr.io/joeanamier/tiktok-downloader:latest
```

### Container Creation and Configuration

```bash
# Create container with volume mount and port mapping
docker run --name tiktok_downloader \
  -p 5555:5555 \
  -v tiktok_downloader_volume:/app/Volume \
  -it joeanamier/tiktok-downloader

# Explanation of parameters:
# --name: Container name for easy reference
# -p 5555:5555: Map host port 5555 to container port 5555 (Web API)
# -v: Create/mount named volume for persistent data
# -it: Interactive terminal mode
```

### Volume Management

The Docker deployment uses a **named volume** (`tiktok_downloader_volume`) to persist configuration and downloaded content:

```bash
# Inspect volume details
docker volume inspect tiktok_downloader_volume

# Backup volume data
docker run --rm \
  -v tiktok_downloader_volume:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/tiktok_backup.tar.gz /data

# Restore volume data
docker run --rm \
  -v tiktok_downloader_volume:/data \
  -v $(pwd):/backup \
  alpine tar xzf /backup/tiktok_backup.tar.gz -C /
```

### Container Lifecycle Management

| Command | Purpose |
|---------|---------|
| `docker start -i tiktok_downloader` | Start existing container |
| `docker restart -i tiktok_downloader` | Restart container |
| `docker stop tiktok_downloader` | Stop container gracefully |
| `docker logs tiktok_downloader` | View container logs |
| `docker exec -it tiktok_downloader bash` | Access container shell |

### Docker Deployment Limitations

The containerized environment has restricted access to the host system, affecting these features:

| Feature | Status | Reason |
|---------|--------|--------|
| Read Cookie from Browser | ❌ Not Available | Cannot access host browser databases |
| Read Cookie from Clipboard | ✅ Available | Uses manual input instead |
| Terminal Interactive Mode | ✅ Available | `-it` flag provides TTY |
| Web API Mode | ✅ Available | Port 5555 exposed |
| File Downloads | ✅ Available | Stored in volume mount |
| Proxy Configuration | ✅ Available | Configured via settings.json |

### Exposed Ports and Services

The [Dockerfile:41]() exposes port 5555 for the Web API server:

```python
# Accessed endpoints (when Web API mode is enabled):
# http://localhost:5555/docs        - Swagger documentation
# http://localhost:5555/redoc       - ReDoc documentation
# http://localhost:5555/douyin/*    - Douyin API endpoints
# http://localhost:5555/tiktok/*    - TikTok API endpoints
```

**Sources:** [Dockerfile:1-48](), [README.md:172-191](), [README_EN.md:174-192]()

---

## GitHub Actions Build Pipeline

### Build Workflow Architecture

```mermaid
flowchart TB
    subgraph "Workflow Triggers"
        MANUAL["Manual Dispatch<br/>workflow_dispatch"]
        RELEASE["Release Event<br/>types: published"]
    end
    
    subgraph "Build Matrix"
        WIN_X64["windows-latest<br/>Windows x64"]
        WIN_ARM["windows-11-arm<br/>Windows ARM64"]
        MAC_INTEL["macos-15-intel<br/>macOS Intel"]
        MAC_ARM["macos-latest<br/>macOS Apple Silicon"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["Checkout Repository<br/>actions/checkout@v4"]
        SETUP_PY["Setup Python 3.12<br/>actions/setup-python@v5"]
        INSTALL["Install Dependencies<br/>pip install requirements.txt"]
        PYINSTALLER["PyInstaller Build<br/>pyinstaller --icon --add-data"]
        COMPRESS["Create Archive<br/>7z a *.zip"]
    end
    
    subgraph "Artifact Delivery"
        UPLOAD_ARTIFACT["Upload Artifact<br/>actions/upload-artifact@v4"]
        UPLOAD_RELEASE["Upload to Release<br/>softprops/action-gh-release@v2"]
    end
    
    MANUAL --> CHECKOUT
    RELEASE --> CHECKOUT
    
    CHECKOUT --> SETUP_PY
    SETUP_PY --> INSTALL
    
    INSTALL --> WIN_X64
    INSTALL --> WIN_ARM
    INSTALL --> MAC_INTEL
    INSTALL --> MAC_ARM
    
    WIN_X64 --> PYINSTALLER
    WIN_ARM --> PYINSTALLER
    MAC_INTEL --> PYINSTALLER
    MAC_ARM --> PYINSTALLER
    
    PYINSTALLER --> COMPRESS
    
    COMPRESS -->|Manual Build| UPLOAD_ARTIFACT
    COMPRESS -->|Release Build| UPLOAD_RELEASE
```

### Workflow Files

The project includes two GitHub Actions workflows for building executables:

**1. Manual Build Workflow** - [.github/workflows/Manually_build_executable_programs.yml:1-47]()
- Trigger: Manual dispatch via GitHub UI
- Output: Artifacts with 90-day retention
- Naming: `DouK-Downloader_{OS}_{arch}_{date}`

**2. Release Build Workflow** - [.github/workflows/Release_build_executable_program.yml:1-59]()
- Trigger: Automatic on release publication
- Output: Attached to GitHub Release
- Naming: `DouK-Downloader_V{version}_{OS}_{arch}.zip`

### Build Matrix Configuration

Both workflows use the same build matrix strategy:

```yaml
strategy:
  matrix:
    os: 
      - windows-latest      # Windows Server 2022, x64
      - windows-11-arm      # Windows 11 ARM64
      - macos-15-intel      # macOS 15 Sequoia, Intel x86_64
      - macos-latest        # macOS 14/15 Sonoma, Apple Silicon ARM64
```

### PyInstaller Build Commands

**Windows Platforms** - [.github/workflows/Manually_build_executable_programs.yml:30-34]()
```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.ico \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

**macOS Platforms** - [.github/workflows/Manually_build_executable_programs.yml:37-40]()
```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.icns \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

### Fork and Build Your Own

Users can fork the repository and use GitHub Actions to build custom versions:

**Step 1: Fork Repository**
1. Navigate to https://github.com/JoeanAmier/TikTokDownloader
2. Click "Fork" button
3. Result: `https://github.com/{your-username}/TikTokDownloader`

**Step 2: Enable Actions**
1. Go to forked repository → Settings → Actions → General
2. Select "Allow all actions and reusable workflows"
3. Click "Save"

**Step 3: Trigger Build**
1. Navigate to Actions tab
2. Select "构建可执行文件" (Build Executable Files) workflow
3. Click "Run workflow" button
4. Select branch (`master` or `develop`)
5. Click "Run workflow" to start

**Step 4: Download Artifacts**
1. Wait for workflow completion (~10-15 minutes)
2. Navigate to workflow run page
3. Scroll to "Artifacts" section
4. Download platform-specific archives

### Build Resource Requirements

| Resource | Free Tier Quota | Build Usage |
|----------|----------------|-------------|
| Actions Minutes | 2000 min/month | ~10 min per platform |
| Storage | 500 MB | ~200 MB per artifact (90-day retention) |
| Concurrent Jobs | 20 jobs | 4 platforms (matrix parallelism) |

**Sources:** [.github/workflows/Manually_build_executable_programs.yml:1-47](), [.github/workflows/Release_build_executable_program.yml:1-59](), [README.md:222-306](), [README_EN.md:226-316]()

---

## Deployment Comparison Matrix

| Deployment Method | Setup Time | Portability | Customization | Resource Usage | Best For |
|-------------------|------------|-------------|---------------|----------------|----------|
| **Standalone Executable** | < 5 min | ⭐⭐⭐ High | ⭐ Low | 150-200 MB disk | End users, quick testing |
| **Python Environment** | ~15 min | ⭐⭐ Medium | ⭐⭐⭐ High | ~500 MB disk | Development, customization |
| **Docker Container** | ~10 min | ⭐⭐⭐ High | ⭐⭐ Medium | ~300 MB disk, 512 MB RAM | Server deployment, isolation |
| **GitHub Actions Build** | ~15 min | ⭐⭐⭐ High | ⭐⭐⭐ High | Cloud-based | Custom builds, CI/CD |

### Feature Availability by Deployment

```mermaid
graph LR
    subgraph "Executable"
        EXE_TERM["Terminal Mode ✅"]
        EXE_CLIP["Clipboard Monitor ✅"]
        EXE_API["Web API ✅"]
        EXE_BROWSER["Browser Cookies ✅"]
    end
    
    subgraph "Python"
        PY_TERM["Terminal Mode ✅"]
        PY_CLIP["Clipboard Monitor ✅"]
        PY_API["Web API ✅"]
        PY_BROWSER["Browser Cookies ✅"]
        PY_DEBUG["Debug Mode ✅"]
    end
    
    subgraph "Docker"
        DOC_TERM["Terminal Mode ✅"]
        DOC_CLIP["Clipboard Monitor ⚠️"]
        DOC_API["Web API ✅"]
        DOC_BROWSER["Browser Cookies ❌"]
    end
```

### Recommended Deployment Scenarios

**Use Standalone Executable when:**
- Quick testing or evaluation needed
- No Python development environment available
- Minimal configuration required
- Running on personal workstation

**Use Python Environment when:**
- Development or debugging required
- Need to modify source code
- Requires specific dependency versions
- Running on system with Python installed

**Use Docker Container when:**
- Deploying to server environment
- Isolation from host system required
- Running Web API mode continuously
- Need reproducible environment across hosts

**Use GitHub Actions Build when:**
- Creating custom executable builds
- Integrating into CI/CD pipeline
- Building for multiple platforms
- Testing code changes before local execution

**Sources:** [README.md:128-191](), [README_EN.md:130-192]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/application/TikTokDownloader.py](src/application/TikTokDownloader.py)
- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)

</details>



This document provides a high-level overview of the TikTokDownloader system architecture, component relationships, and layered design patterns. The system implements a layered architecture centered on the `TikTokDownloader` class ([src/application/TikTokDownloader.py:49-463]()), which orchestrates three operational modes (`TikTok`, `ClipboardMonitor`, `APIServer`), manages a dual-platform pipeline (Douyin/TikTok), and coordinates subsystems for configuration, authentication, data acquisition, and storage.

## Layered Architecture Overview

The system follows a five-layer architecture with clear separation of concerns and dependency flow from top to bottom.

**Five-Layer System Architecture**
```mermaid
graph TB
    subgraph Layer1["Layer 1: Entry Points"]
        main_py["main.py<br/>async with TikTokDownloader()"]
    end
    
    subgraph Layer2["Layer 2: Application Core"]
        TikTokDownloader["TikTokDownloader<br/>__init__, __aenter__, __aexit__<br/>run(), main_menu()"]
        Settings["Settings<br/>settings.json I/O"]
        Database["Database<br/>SQLite operations"]
        Parameter["Parameter<br/>__init__, close_client()<br/>update_params()"]
        Cookie["Cookie<br/>run(), extract()"]
    end
    
    subgraph Layer3["Layer 3: User Interface Modes"]
        TikTok["TikTok<br/>__init__, run()<br/>16 operation functions"]
        ClipboardMonitor["ClipboardMonitor<br/>start_listener()<br/>check_clipboard()"]
        APIServer["APIServer<br/>run_server()<br/>setup_routes()"]
    end
    
    subgraph Layer4["Layer 4: Data Acquisition"]
        LinkExtractor["LinkExtractor<br/>run(url, type_)"]
        ExtractorTikTok["ExtractorTikTok<br/>run(url, type_)"]
        API["API/APITikTok<br/>request_data()"]
        Account["Account/AccountTikTok"]
        Detail["Detail/DetailTikTok"]
        Mix["Mix/MixTikTok"]
        Live["Live/LiveTikTok"]
        Extractor["Extractor<br/>run(data, recorder)"]
    end
    
    subgraph Layer5["Layer 5: Download & Storage"]
        Downloader["Downloader<br/>run(data, type_)"]
        RecordManager["RecordManager<br/>run(parameter)"]
        DownloadRecorder["DownloadRecorder<br/>has_id(), add_id()"]
        Cache["Cache<br/>has_cache()<br/>update_cache()"]
    end
    
    main_py --> TikTokDownloader
    TikTokDownloader --> Settings
    TikTokDownloader --> Database
    TikTokDownloader --> Parameter
    TikTokDownloader --> Cookie
    
    TikTokDownloader --> TikTok
    TikTokDownloader --> ClipboardMonitor
    TikTokDownloader --> APIServer
    
    TikTok --> LinkExtractor
    TikTok --> ExtractorTikTok
    ClipboardMonitor --> LinkExtractor
    ClipboardMonitor --> ExtractorTikTok
    APIServer --> LinkExtractor
    APIServer --> ExtractorTikTok
    
    LinkExtractor --> API
    ExtractorTikTok --> API
    API --> Account
    API --> Detail
    API --> Mix
    API --> Live
    
    Account --> Extractor
    Detail --> Extractor
    Mix --> Extractor
    Live --> Extractor
    
    Extractor --> Downloader
    Extractor --> RecordManager
    Extractor --> Cache
    
    Downloader --> DownloadRecorder
    
    Parameter --> API
    Parameter --> Downloader
    Parameter --> RecordManager
```

**Layer Responsibilities:**
- **Layer 1 (Entry)**: Application entry via `main.py` async context manager
- **Layer 2 (Core)**: Configuration management (`Parameter`, `Settings`), authentication (`Cookie`), persistence (`Database`), and application orchestration (`TikTokDownloader`)
- **Layer 3 (UI)**: Three operational modes - terminal interactive (`TikTok`), clipboard monitoring (`ClipboardMonitor`), and web API (`APIServer`)
- **Layer 4 (Acquisition)**: Link extraction, API requests, and data normalization
- **Layer 5 (Persistence)**: File downloads, metadata recording, deduplication, and caching

Sources:
- [main.py:1-19]()
- [src/application/TikTokDownloader.py:49-105]()
- [src/application/main_terminal.py:100-141]()
- [src/config/parameter.py:57-240]()

## Dual-Platform Architecture

The system implements symmetric architectural components for Douyin and TikTok platforms, with platform-specific implementations for link extraction, API clients, authentication, and request signing.

**Platform-Specific Component Mapping**
```mermaid
graph TB
    subgraph Input["User Input"]
        URL["URL String"]
    end
    
    subgraph Detection["Platform Detection"]
        LinkCheck{"'douyin' in url<br/>vs<br/>'tiktok' in url"}
    end
    
    subgraph DouyinPipeline["Douyin Pipeline"]
        DYLink["self.links<br/>LinkExtractor"]
        DYClient["self.parameter.client<br/>AsyncClient"]
        DYCookie["self.parameter.cookie_dict<br/>dict"]
        DYHeaders["self.parameter.headers<br/>DATA_HEADERS"]
        DYSignature["self.parameter.ab<br/>ABogus instance"]
        DYAccount["Account(parameter)"]
        DYDetail["Detail(parameter)"]
        DYMix["Mix(parameter)"]
        DYLive["Live(parameter)"]
    end
    
    subgraph TikTokPipeline["TikTok Pipeline"]
        TKLink["self.links_tiktok<br/>ExtractorTikTok"]
        TKClient["self.parameter.client_tiktok<br/>AsyncClient"]
        TKCookie["self.parameter.cookie_dict_tiktok<br/>dict"]
        TKHeaders["self.parameter.headers_tiktok<br/>DATA_HEADERS_TIKTOK"]
        TKSignature["self.parameter.xb<br/>XBogus instance"]
        TKAccount["AccountTikTok(parameter)"]
        TKDetail["DetailTikTok(parameter)"]
        TKMix["MixTikTok(parameter)"]
        TKLive["LiveTikTok(parameter)"]
    end
    
    subgraph SharedProcessing["Shared Processing Layer"]
        ExtractorRun["Extractor.run(data, recorder,<br/>tiktok=True/False)"]
        DownloaderRun["Downloader.run(data, type_,<br/>tiktok=True/False)"]
    end
    
    URL --> LinkCheck
    
    LinkCheck -->|"Douyin"| DYLink
    DYLink --> DYAccount
    DYLink --> DYDetail
    DYLink --> DYMix
    DYLink --> DYLive
    
    DYClient --> DYAccount
    DYCookie --> DYAccount
    DYHeaders --> DYAccount
    DYSignature --> DYAccount
    
    LinkCheck -->|"TikTok"| TKLink
    TKLink --> TKAccount
    TKLink --> TKDetail
    TKLink --> TKMix
    TKLink --> TKLive
    
    TKClient --> TKAccount
    TKCookie --> TKAccount
    TKHeaders --> TKAccount
    TKSignature --> TKAccount
    
    DYAccount --> ExtractorRun
    DYDetail --> ExtractorRun
    DYMix --> ExtractorRun
    DYLive --> ExtractorRun
    
    TKAccount --> ExtractorRun
    TKDetail --> ExtractorRun
    TKMix --> ExtractorRun
    TKLive --> ExtractorRun
    
    ExtractorRun --> DownloaderRun
```

**Platform Component Table**

| Component Type | Douyin | TikTok | Storage Location |
|----------------|--------|--------|------------------|
| Link Extractor | `self.links` (`LinkExtractor`) | `self.links_tiktok` (`ExtractorTikTok`) | [src/application/main_terminal.py:117-118]() |
| HTTP Client | `self.parameter.client` | `self.parameter.client_tiktok` | [src/config/parameter.py:138-156]() |
| Cookie Dict | `self.parameter.cookie_dict` | `self.parameter.cookie_dict_tiktok` | [src/config/parameter.py:489-508]() |
| Headers | `self.parameter.headers` | `self.parameter.headers_tiktok` | [src/config/parameter.py:489-508]() |
| Signature Generator | `self.parameter.ab` (`ABogus`) | `self.parameter.xb` (`XBogus`) | [src/config/parameter.py:179-201]() |
| Account API | `Account(parameter)` | `AccountTikTok(parameter)` | [src/application/main_terminal.py:629-661]() |
| Detail API | `Detail(parameter)` | `DetailTikTok(parameter)` | [src/application/main_terminal.py:1031-1041]() |
| Mix API | `Mix(parameter)` | `MixTikTok(parameter)` | [src/application/main_terminal.py:1682-1689]() |
| Live API | `Live(parameter)` | `LiveTikTok(parameter)` | [src/application/main_terminal.py:1128-1143]() |

Both pipelines converge at `Extractor.run()` and `Downloader.run()`, where a `tiktok` boolean parameter controls platform-specific data extraction and file naming behaviors.

Sources:
- [src/application/main_terminal.py:100-141]()
- [src/config/parameter.py:138-201,489-508]()
- [src/application/main_terminal.py:617-661,1031-1041,1128-1143,1682-1689]()

## Application Lifecycle and Context Management

The application lifecycle is managed through Python's async context manager protocol (`__aenter__`/`__aexit__`), implementing a four-phase lifecycle: initialization, configuration loading, operational execution, and cleanup.

**Application Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant main_py as "main.py<br/>async with"
    participant TD as "TikTokDownloader"
    participant DB as "Database"
    participant Param as "Parameter"
    participant BGThread as "params_task<br/>Thread"
    participant Event as "event_cookie<br/>Event()"
    
    main_py->>TD: TikTokDownloader()
    TD->>TD: __init__()
    Note over TD: console, logger, settings,<br/>database, cookie, parameter=None
    
    main_py->>TD: __aenter__()
    TD->>DB: __aenter__()
    DB-->>TD: SQLite connection ready
    TD->>DB: read_config_data()
    TD->>DB: read_option_data()
    DB-->>TD: config, option dicts
    TD->>TD: set_language(option["Language"])
    TD-->>main_py: self
    
    main_py->>TD: run()
    TD->>TD: project_info()
    TD->>TD: check_config()
    Note over TD: DownloadRecorder, LoggerManager
    TD->>TD: check_settings(restart=False)
    TD->>Param: Parameter(__init__)
    Param->>Param: __check_root()
    Param->>Param: __check_folder_name()
    Param->>Param: __init_client()
    Param-->>TD: parameter instance
    
    TD->>BGThread: Thread(periodic_update_params)
    TD->>BGThread: start()
    activate BGThread
    
    loop Every 900s
        BGThread->>Event: wait(COOKIE_UPDATE_INTERVAL)
        alt event not set
            BGThread->>Param: update_params()
            Param->>Param: __get_token_params()
            Param->>Param: __get_tt_wid_params()
        end
    end
    
    TD->>TD: disclaimer()
    TD->>TD: main_menu()
    Note over TD: User interaction with modes
    
    main_py->>TD: __aexit__()
    TD->>Param: close_client()
    Param->>Param: await client.aclose()
    Param->>Param: await client_tiktok.aclose()
    
    TD->>Event: set()
    deactivate BGThread
    TD->>BGThread: wait for is_alive()=False
    
    TD->>TD: close()
    TD->>DB: __aexit__()
    DB-->>TD: SQLite connection closed
    TD-->>main_py: cleanup complete
```

**Configuration Loading Hierarchy**

| Phase | Source | Data Loaded | Code Reference |
|-------|--------|-------------|----------------|
| 1. Database Config | `Database.read_config_data()` | `Record`, `Logger`, `Disclaimer` flags | [src/application/TikTokDownloader.py:82-89]() |
| 2. Database Options | `Database.read_option_data()` | `Language` setting | [src/application/TikTokDownloader.py:82-89]() |
| 3. Settings File | `Settings.read()` via `Parameter.__init__` | All operational parameters | [src/config/parameter.py:57-105]() |
| 4. Cookie Extraction | `Cookie.run()` or browser extraction | `cookie`, `cookie_tiktok` | [src/application/TikTokDownloader.py:326-463]() |
| 5. Token Generation | `Parameter.update_params()` | `msToken`, `tt_wid` | [src/config/parameter.py:552-585]() |

**Parameter Restart Cycle**

Configuration changes (cookie updates, settings modifications) trigger a restart cycle implemented in `restart_cycle_task()`:

1. `event_cookie.set()` → signal thread termination
2. Wait for `params_task.is_alive() == False`
3. `Parameter.close_client()` → close HTTPX clients
4. Create new `Parameter` instance with updated configuration
5. `event_cookie.clear()` → reset event
6. `params_task.start()` → restart background thread

Sources:
- [main.py:7-19]()
- [src/application/TikTokDownloader.py:57-105,387-445]()
- [src/config/parameter.py:57-203,552-618]()

## Operational Modes

The system provides three operational modes, each implemented as a separate class inheriting from or instantiating the `TikTok` base class. Access is controlled through `main_menu()` which presents 13 options organized into cookie management (4), operational modes (4), and configuration utilities (5).

**Main Menu Function Map**
```mermaid
graph TB
    subgraph MainMenu["main_menu() - 13 Options"]
        O1["1. write_cookie()"]
        O2["2. browser_cookie()"]
        O3["3. write_cookie_tiktok()"]
        O4["4. browser_cookie_tiktok()"]
        O5["5. complete()"]
        O6["6. monitor()"]
        O7["7. server()"]
        O8["8. disable_function()"]
        O9["9. __modify_record()"]
        O10["10. delete_works_ids()"]
        O11["11. __modify_logging()"]
        O12["12. check_update()"]
        O13["13. _switch_language()"]
    end
    
    subgraph CookieOps["Cookie Operations"]
        Cookie["Cookie.run(tiktok)"]
        Browser["Browser(parameter, cookie).run()"]
    end
    
    subgraph Mode1["Terminal Mode: TikTok class"]
        TikTokInit["TikTok(parameter, database)"]
        TikTokRun["run(run_command)"]
        Functions["16 Functions<br/>__function tuple"]
    end
    
    subgraph Mode2["Monitor Mode: ClipboardMonitor class"]
        MonitorInit["ClipboardMonitor(parameter, database)"]
        MonitorRun["run(run_command)"]
        StartListener["start_listener()"]
        CheckClipboard["check_clipboard()"]
        QueueDY["queue_dy<br/>Queue()"]
        QueueTK["queue_tk<br/>Queue()"]
    end
    
    subgraph Mode3["Web API Mode: APIServer class"]
        APIInit["APIServer(parameter, database)"]
        APIRun["run_server(host, port)"]
        FastAPI["FastAPI app"]
        Routes["setup_routes()<br/>25+ endpoints"]
    end
    
    O1 --> Cookie
    O2 --> Browser
    O3 --> Cookie
    O4 --> Browser
    
    O5 --> TikTokInit
    TikTokInit --> TikTokRun
    TikTokRun --> Functions
    
    O6 --> MonitorInit
    MonitorInit --> MonitorRun
    MonitorRun --> StartListener
    StartListener --> CheckClipboard
    CheckClipboard --> QueueDY
    CheckClipboard --> QueueTK
    
    O7 --> APIInit
    APIInit --> APIRun
    APIRun --> FastAPI
    FastAPI --> Routes
```

### Terminal Mode: `TikTok` Class

The `TikTok` class ([src/application/main_terminal.py:100-209]()) implements 16 interactive functions organized in `self.__function`:

**Terminal Mode Function Table**

| Index | Function Name | Platform | Content Type | Code Reference |
|-------|--------------|----------|--------------|----------------|
| 0 | `account_acquisition_interactive()` | Douyin | Account works batch download | [src/application/main_terminal.py:317-326]() |
| 1 | `detail_interactive()` | Douyin | Direct link works download | [src/application/main_terminal.py:879-888]() |
| 2 | `live_interactive()` | Douyin | Live stream URL extraction | [src/application/main_terminal.py:1145-1158]() |
| 3 | `comment_interactive()` | Douyin | Comment data collection | [src/application/main_terminal.py:1267-1276]() |
| 4 | `mix_interactive()` | Douyin | Mix/collection works | [src/application/main_terminal.py:1418-1427]() |
| 5 | `user_interactive()` | Douyin | Account metadata collection | [src/application/main_terminal.py:1819-1825]() |
| 6 | `search_interactive()` | Douyin | Search results collection | [src/application/main_terminal.py:1850-1859]() |
| 7 | `hot_interactive()` | Douyin | Hot list data collection | Not shown in excerpt |
| 8 | `collection_interactive()` | Douyin | Favorite works download | Not shown in excerpt |
| 9 | `collection_music_interactive()` | Douyin | Favorite music download | Not shown in excerpt |
| 10 | `collects_interactive()` | Douyin | Collection folder works | Not shown in excerpt |
| 11 | `account_acquisition_interactive_tiktok()` | TikTok | Account works batch download | [src/application/main_terminal.py:291-300]() |
| 12 | `detail_interactive_tiktok()` | TikTok | Direct link works download | [src/application/main_terminal.py:890-898]() |
| 13 | `mix_interactive_tiktok()` | TikTok | Mix works download | [src/application/main_terminal.py:1429-1438]() |
| 14 | `live_interactive_tiktok()` | TikTok | Live stream URL extraction | [src/application/main_terminal.py:1160-1181]() |
| 15 | `detail_interactive_tiktok_unofficial()` | TikTok | Original quality download (experimental) | [src/application/main_terminal.py:900-911]() |

Each function follows a three-tier input source pattern: config file (`*_batch`), manual input (`*_inquire`), or text file (`*_txt`).

### Monitor Mode: `ClipboardMonitor` Class

The `ClipboardMonitor` class ([src/application/main_monitor.py:15-137]()) implements automatic background processing:

**Monitor Mode Architecture**
```mermaid
graph LR
    subgraph Initialization["Initialization"]
        EventFlag["event_clipboard<br/>Event()"]
        ClipCache["clipboard_cache<br/>str"]
        QD["queue_dy<br/>Queue()"]
        QT["queue_tk<br/>Queue()"]
    end
    
    subgraph MainLoop["Main Loop - start_listener()"]
        Gather["asyncio.gather()"]
        CheckClip["check_clipboard(delay=1)"]
        DealDY["deal_tasks(delay=1)"]
        DealTK["deal_tasks_tiktok(delay=1)"]
    end
    
    subgraph ClipboardCheck["check_clipboard() Loop"]
        Paste["pyperclip.paste()"]
        Compare{"c != clipboard_cache"}
        CheckLink["check_link(text)"]
    end
    
    subgraph LinkProcessing["check_link() - Platform Detection"]
        Split["text.split()"]
        DetectDY{"'douyin' in url"}
        DetectTK{"'tiktok' in url"}
        PutDY["queue_dy.put(url)"]
        PutTK["queue_tk.put(url)"]
    end
    
    subgraph TaskProcessing["deal_tasks() / deal_tasks_tiktok()"]
        QueueGet["queue.get_nowait()"]
        LinkRun["link_object.run(url)"]
        HandleDetail["_handle_detail(ids, tiktok, record)"]
    end
    
    EventFlag --> Gather
    ClipCache --> Gather
    QD --> Gather
    QT --> Gather
    
    Gather --> CheckClip
    Gather --> DealDY
    Gather --> DealTK
    
    CheckClip --> Paste
    Paste --> Compare
    Compare -->|Yes| CheckLink
    CheckLink --> Split
    Split --> DetectDY
    Split --> DetectTK
    DetectDY -->|Yes| PutDY
    DetectTK -->|Yes| PutTK
    
    PutDY --> QD
    PutTK --> QT
    
    DealDY --> QueueGet
    DealTK --> QueueGet
    QueueGet --> LinkRun
    LinkRun --> HandleDetail
```

The monitor runs three concurrent async tasks: clipboard polling (`check_clipboard`), Douyin queue processing (`deal_tasks`), and TikTok queue processing (`deal_tasks_tiktok`). Termination occurs when clipboard content equals "close" or via Ctrl+C.

### Web API Mode: `APIServer` Class

The `APIServer` class ([src/application/main_server.py:54-762]()) extends `TikTok` and exposes FastAPI routes:

**API Endpoint Categories**

| Category | Endpoints | Example Route | Handler Method |
|----------|-----------|---------------|----------------|
| Project Info | 2 | `GET /`, `GET /token` | `index()`, `handle_test()` |
| Settings | 2 | `GET /settings`, `POST /settings` | `get_settings()`, `handle_settings()` |
| Douyin Share | 1 | `POST /douyin/share` | `handle_share()` |
| Douyin Content | 4 | `POST /douyin/detail`, `/account`, `/mix`, `/live` | `handle_detail()`, `handle_account()`, `handle_mix()`, `handle_live()` |
| Douyin Comments | 2 | `POST /douyin/comment`, `/reply` | `handle_comment()`, `handle_reply()` |
| Douyin Search | 4 | `POST /douyin/search/general`, `/video`, `/user`, `/live` | `handle_search_*()` |
| TikTok Share | 1 | `POST /tiktok/share` | `handle_share_tiktok()` |
| TikTok Content | 4 | `POST /tiktok/detail`, `/account`, `/mix`, `/live` | `handle_detail_tiktok()`, etc. |

All endpoints require token authentication via `token_dependency()` ([src/application/main_server.py:46-51]()), validated by `is_valid_token()` in `src/custom/function.py`. The server runs on `uvicorn` at `SERVER_HOST:SERVER_PORT` (default: 0.0.0.0:5555).

Sources:
- [src/application/TikTokDownloader.py:106-134,271-374]()
- [src/application/main_terminal.py:100-209,291-300,317-326,879-911,1145-1181,1267-1276,1418-1438,1819-1859]()
- [src/application/main_monitor.py:15-137]()
- [src/application/main_server.py:54-762]()

## Data Acquisition Pipeline

The data acquisition pipeline implements a six-stage flow with precise method chaining from URL input to file storage and metadata recording.

**End-to-End Pipeline with Method Calls**
```mermaid
graph TB
    subgraph Stage1["Stage 1: Input & Link Extraction"]
        Input["URL String"]
        LinkExtractorRun["LinkExtractor.run(url, type_)<br/>ExtractorTikTok.run(url, type_)"]
        IDList["list[str]<br/>IDs extracted"]
    end
    
    subgraph Stage2["Stage 2: API Request Construction"]
        APIClass["Account(parameter, cookie, proxy, sec_user_id)<br/>Detail(parameter, cookie, proxy, detail_id)<br/>Mix(parameter, cookie, proxy, mix_id)<br/>Live(parameter, cookie, proxy, web_rid)"]
        TokenUpdate["parameter.update_params()"]
        ABogusGen["parameter.ab.get_value(params, data, platform)"]
        XBogusGen["parameter.xb.get_x_bogus(params, ua)"]
    end
    
    subgraph Stage3["Stage 3: Network Request"]
        HTTPRequest["parameter.client.get(url, params, headers)<br/>parameter.client_tiktok.get(url, params, headers)"]
        JSONParse["response.json()"]
        RawData["dict | list[dict]"]
    end
    
    subgraph Stage4["Stage 4: Data Extraction"]
        ExtractorRun["Extractor.run(data, recorder, type_, tiktok)"]
        TypeSwitch{"type_ parameter"}
        BatchExtract["source_date_filter()<br/>extract_batch_video()<br/>extract_batch_image()"]
        DetailExtract["extract_batch()"]
        UserExtract["extract_user_data()"]
        CommentExtract["extract_comment_data()"]
        LiveExtract["extract_live_data()"]
    end
    
    subgraph Stage5["Stage 5: Cache Check & Recording"]
        CacheCheck["Cache.has_cache(id_)"]
        RecordWrite["recorder.save(data)"]
        DownloadRecorder["DownloadRecorder.has_id(id_)"]
        FilteredList["list[dict]<br/>filtered & validated"]
    end
    
    subgraph Stage6["Stage 6: Download & Storage"]
        DownloaderRun["Downloader.run(data, type_, tiktok)"]
        ExtractURLs["extract_download_info(item)"]
        RequestFile["request_file(url, name, format_)"]
        TempPath["_internal/temp/filename"]
        IntegrityCheck["os.path.getsize(path) > 0"]
        FinalMove["move to root/folder/filename"]
    end
    
    Input --> LinkExtractorRun
    LinkExtractorRun --> IDList
    
    IDList --> APIClass
    APIClass --> TokenUpdate
    TokenUpdate --> ABogusGen
    TokenUpdate --> XBogusGen
    ABogusGen --> HTTPRequest
    XBogusGen --> HTTPRequest
    
    HTTPRequest --> JSONParse
    JSONParse --> RawData
    
    RawData --> ExtractorRun
    ExtractorRun --> TypeSwitch
    TypeSwitch -->|"batch"| BatchExtract
    TypeSwitch -->|"detail"| DetailExtract
    TypeSwitch -->|"user"| UserExtract
    TypeSwitch -->|"comment"| CommentExtract
    TypeSwitch -->|"live"| LiveExtract
    
    BatchExtract --> CacheCheck
    DetailExtract --> CacheCheck
    UserExtract --> RecordWrite
    CommentExtract --> RecordWrite
    LiveExtract --> RecordWrite
    
    CacheCheck --> DownloadRecorder
    DownloadRecorder --> RecordWrite
    RecordWrite --> FilteredList
    
    FilteredList --> DownloaderRun
    DownloaderRun --> ExtractURLs
    ExtractURLs --> RequestFile
    RequestFile --> TempPath
    TempPath --> IntegrityCheck
    IntegrityCheck -->|"Pass"| FinalMove
    IntegrityCheck -->|"Fail"| RequestFile
```

**Pipeline Stage Details**

### Stage 1: Link Extraction
- **Input**: URL string from user input, clipboard, or config file
- **Method**: `LinkExtractor.run(url, type_)` or `ExtractorTikTok.run(url, type_)`
- **Output**: `list[str]` of platform-specific IDs (sec_user_id, detail_id, mix_id, web_rid)
- **Code**: [src/application/main_terminal.py:435-428,939-950]()

### Stage 2: API Request Construction
- **Class Selection**: Based on content type - `Account`, `Detail`, `Mix`, `Live`, etc.
- **Token Generation**: `parameter.update_params()` → `MsToken.get_real_ms_token()`, `TtWid.get_tt_wid()`
- **Signature**: `ABogus.get_value()` for Douyin, `XBogus.get_x_bogus()` for TikTok
- **Code**: [src/config/parameter.py:552-585]()

### Stage 3: Network Request
- **HTTP Client**: `parameter.client` (Douyin) or `parameter.client_tiktok` (TikTok)
- **Request**: `client.get(url, params=params, headers=headers)`
- **Response**: JSON deserialization to `dict` or `list[dict]`
- **Code**: [src/config/parameter.py:138-156]()

### Stage 4: Data Extraction
- **Method**: `Extractor.run(data, recorder, type_="batch"|"detail"|"user"|"comment"|"live", tiktok=True|False)`
- **Type Routing**:
  - `"batch"`: `extract_batch_video()` or `extract_batch_image()`
  - `"detail"`: `extract_batch()` with single-item handling
  - `"user"`: `extract_user_data()`
  - `"comment"`: `extract_comment_data()`
  - `"live"`: `extract_live_data()`
- **Output**: Normalized `list[dict]` with standardized field names
- **Code**: [src/application/main_terminal.py:766-781]()

### Stage 5: Cache & Recording
- **Cache Check**: `Cache.has_cache(id_)` → `dict | None` (returns existing mark/nickname)
- **Download Check**: `DownloadRecorder.has_id(id_)` → `bool` (skip if already downloaded)
- **Metadata Write**: `recorder.save(data)` → CSV/XLSX/SQLite based on `storage_format`
- **Code**: [src/application/main_terminal.py:753-765]()

### Stage 6: Download & Storage
- **Method**: `Downloader.run(data, type_="batch"|"detail"|"live", tiktok=True|False)`
- **URL Extraction**: `extract_download_info(item)` → list of (url, name, format) tuples
- **Concurrent Download**: Semaphore-controlled thread pool, `request_file(url, name, format_)`
- **Two-Phase Commit**:
  1. Download to `_internal/temp/filename`
  2. Integrity check: `os.path.getsize(path) > 0`
  3. Move to `root/folder_name/filename` (organized by mark/mode)
- **Code**: [src/application/main_terminal.py:851-877]()

**Method Call Chain Example (Account Download)**
```
TikTok.account_acquisition_interactive()
  → __secondary_menu()
    → account_detail_batch()
      → deal_account_detail(sec_user_id)
        → _get_account_data(sec_user_id)
          → Account(parameter, sec_user_id).run()
            → [API request with token/signature]
        → _batch_process_detail(data)
          → Extractor.run(data, recorder, type_="batch")
            → extract_batch_video()
          → download_detail_batch(data)
            → Downloader.run(data, "batch")
              → [Concurrent file downloads]
```

Sources:
- [src/application/main_terminal.py:317-326,354-416,538-615,714-803,851-877,1021-1089]()
- [src/config/parameter.py:138-156,552-585]()

## Configuration System

The `Parameter` class centralizes configuration management, handling settings validation, authentication, and runtime updates.

**Configuration Sources and Validation**
```mermaid
graph TB
    subgraph "Configuration Sources"
        SettingsJSON["settings.json<br/>Settings.read()"]
        DatabaseConfig["SQLite Database<br/>config_data/option_data"]
        CookieSource["Cookie Sources<br/>Clipboard/Browser/Manual"]
    end
    
    subgraph "Parameter Class"
        Init["__init__()<br/>src/config/parameter.py"]
        Validation["Validation Layer<br/>__check_* methods"]
        Defaults["Default Values<br/>Fallback Logic"]
    end
    
    subgraph "Managed Resources"
        HTTPClients["client/client_tiktok<br/>HTTPX AsyncClient"]
        Logger["logger<br/>LoggerManager/BaseLogger"]
        Recorder["recorder<br/>DownloadRecorder"]
        BrowserInfo["browser_info<br/>User-Agent/Platform"]
        ABogus["ab<br/>ABogus instance"]
        XBogus["xb<br/>XBogus instance"]
    end
    
    subgraph "Runtime Updates"
        UpdateParams["update_params()<br/>Every 900s"]
        TokenRefresh["MsToken/TtWid refresh"]
        CookieUpdate["Cookie Update Event"]
        Restart["Restart Cycle"]
    end
    
    SettingsJSON --> Init
    DatabaseConfig --> Init
    CookieSource --> Init
    
    Init --> Validation
    Validation --> Defaults
    
    Defaults --> HTTPClients
    Defaults --> Logger
    Defaults --> Recorder
    Defaults --> BrowserInfo
    Defaults --> ABogus
    Defaults --> XBogus
    
    UpdateParams --> TokenRefresh
    CookieUpdate --> Restart
    Restart --> Init
```

### Configuration Validation

The `Parameter` class implements comprehensive validation through `__check_*` methods:

| Parameter | Validation Method | Default Value |
|-----------|------------------|---------------|
| `root` | `__check_root()` | `PROJECT_ROOT` |
| `folder_name` | `__check_folder_name()` | `"Download"` |
| `name_format` | `__check_name_format()` | `["create_time", "type", "nickname", "desc"]` |
| `date_format` | `__check_date_format()` | `"%Y-%m-%d %H:%M:%S"` |
| `split` | `__check_split()` | `"-"` |
| `storage_format` | `__check_storage_format()` | `""` (no storage) |
| `max_retry` | `__check_max_retry()` | `5` |
| `max_pages` | `__check_max_pages()` | `99999` |
| `proxy` | `__check_proxy()` | `None` |

### Runtime Updates

Configuration changes trigger a restart cycle managed by `TikTokDownloader.restart_cycle_task()`:
1. Set `event_cookie` flag to stop background thread
2. Wait for thread termination
3. Close old HTTP clients via `Parameter.close_client()`
4. Create new `Parameter` instance with updated configuration
5. Start new background thread for periodic token refresh

Sources:
- [src/config/parameter.py:57-240,355-490,552-618]()
- [src/application/TikTokDownloader.py:387-445]()

## Storage and Persistence Architecture

The storage architecture implements a multi-layered persistence strategy for both metadata and media files.

**Storage Architecture**
```mermaid
graph TB
    subgraph "Data Sources"
        ExtractedData["Extracted Metadata<br/>Structured Dicts"]
        DownloadedFiles["Downloaded Files<br/>Media Content"]
    end
    
    subgraph "Storage Configuration"
        StorageFormat["storage_format<br/>Parameter setting"]
        FolderMode["folder_mode<br/>Parameter setting"]
        NameFormat["name_format<br/>Parameter setting"]
    end
    
    subgraph "Record Manager"
        RecordManager["RecordManager<br/>src/storage/"]
        DetailSchema["detail schema<br/>35 fields"]
        CommentSchema["comment schema<br/>17 fields"]
        UserSchema["user schema<br/>26 fields"]
        SearchSchema["search schemas<br/>user/live/hot"]
    end
    
    subgraph "Logger Selection"
        LoggerSwitch{"Logger Type"}
        CSVLogger["CSVLogger<br/>.csv files"]
        XLSXLogger["XLSXLogger<br/>.xlsx files"]
        SQLiteLogger["SQLiteLogger<br/>.db files"]
        BaseLogger["BaseTextLogger<br/>No-op"]
    end
    
    subgraph "File System Organization"
        RootPath["root<br/>PROJECT_ROOT or config"]
        FolderStructure["Folder Structure<br/>By Account/Mix/Mark"]
        NamingConvention["File Naming<br/>id_desc_time_nickname"]
        TempFolder["Temp Folder<br/>Integrity Verification"]
    end
    
    subgraph "Database Tables"
        DownloadRecords["download_records<br/>ID Tracking"]
        ConfigData["config_data<br/>Record/Logger/Disclaimer"]
        OptionData["option_data<br/>Language"]
        CacheData["cache_data<br/>Nickname/Mark Mapping"]
    end
    
    subgraph "Deduplication"
        Recorder["DownloadRecorder<br/>src/manager/recorder.py"]
        IDCheck["has_id()<br/>Skip Downloaded"]
        CacheManager["Cache<br/>src/manager/cache.py"]
    end
    
    ExtractedData --> RecordManager
    RecordManager --> DetailSchema
    RecordManager --> CommentSchema
    RecordManager --> UserSchema
    RecordManager --> SearchSchema
    
    StorageFormat --> LoggerSwitch
    LoggerSwitch --> CSVLogger
    LoggerSwitch --> XLSXLogger
    LoggerSwitch --> SQLiteLogger
    LoggerSwitch --> BaseLogger
    
    DetailSchema --> CSVLogger
    DetailSchema --> XLSXLogger
    DetailSchema --> SQLiteLogger
    
    FolderMode --> FolderStructure
    NameFormat --> NamingConvention
    
    DownloadedFiles --> TempFolder
    TempFolder -->|"Integrity Pass"| FolderStructure
    FolderStructure --> NamingConvention
    
    RootPath --> FolderStructure
    
    Recorder --> DownloadRecords
    Recorder --> IDCheck
    IDCheck --> DownloadedFiles
    
    CacheManager --> CacheData
    CacheManager --> NamingConvention
```

### Metadata Storage

The `RecordManager` selects schemas based on data type (detail, comment, user, search) and instantiates the appropriate logger based on `storage_format` configuration:
- **CSV**: Uses `CSVLogger` for comma-separated values
- **XLSX**: Uses `XLSXLogger` for Excel-compatible spreadsheets
- **SQLite**: Uses `SQLiteLogger` for relational database storage
- **None**: Uses `BaseTextLogger` (no-op) when `storage_format` is empty

Each schema defines 17-35 fields capturing comprehensive metadata.

### File Storage

Media files follow a two-stage process:
1. **Temp Storage**: Files are downloaded to a temporary folder for integrity verification
2. **Final Storage**: After verification, files are moved to organized folders based on `folder_mode`:
   - By account nickname
   - By mix mark
   - Flat structure

Files are named using a configurable template (`name_format`) combining ID, description, timestamp, nickname, and type.

### Deduplication

The `DownloadRecorder` maintains a database of downloaded IDs (`download_records` table), enabling incremental downloads that skip previously acquired content via `has_id()` checks. The `Cache` manager maintains nickname/mark mappings (`cache_data` table) and automatically renames files/folders when source metadata changes.

Sources:
- [src/storage/recorder.py:1-100]()
- [src/manager/recorder.py:1-50]()
- [src/manager/cache.py:1-50]()
- [src/config/parameter.py:532-546]()

## Component Reference Table

The following table maps system components to their file locations and primary responsibilities:

**Core Components**

| Component | Location | Key Methods | Responsibility |
|-----------|----------|-------------|----------------|
| `TikTokDownloader` | [src/application/TikTokDownloader.py:49-463]() | `__aenter__()`, `__aexit__()`, `run()`, `main_menu()` | Application orchestrator, lifecycle manager, mode dispatcher |
| `Parameter` | [src/config/parameter.py:57-1181]() | `__init__()`, `update_params()`, `close_client()` | Configuration management, HTTP client initialization, runtime validation |
| `Settings` | [src/config/settings.py]() | `read()`, `update()` | settings.json file I/O operations |
| `Database` | [src/manager/database.py]() | `read_config_data()`, `read_option_data()`, `update_config_data()` | SQLite database operations for config/options/cache/records |
| `Cookie` | [src/module/cookie.py]() | `run(tiktok)`, `extract(cookie, platform)` | Cookie extraction from clipboard/browser, validation |

**User Interface Layer**

| Component | Location | Key Methods | Responsibility |
|-----------|----------|-------------|----------------|
| `TikTok` | [src/application/main_terminal.py:100-2741]() | `run()`, 16 operation functions | Terminal interactive mode, CLI menu system |
| `ClipboardMonitor` | [src/application/main_monitor.py:15-137]() | `start_listener()`, `check_clipboard()`, `deal_tasks()` | Clipboard monitoring, automatic link detection, queue processing |
| `APIServer` | [src/application/main_server.py:54-762]() | `run_server()`, `setup_routes()`, 25+ endpoint handlers | FastAPI server, RESTful API endpoints, token authentication |

**Link Extraction Layer**

| Component | Location | Key Methods | Responsibility |
|-----------|----------|-------------|----------------|
| `LinkExtractor` | [src/link/]() | `run(url, type_)` | Douyin URL parsing, ID extraction via regex |
| `ExtractorTikTok` | [src/link/]() | `run(url, type_)` | TikTok URL parsing, ID extraction via regex |

**API Interface Layer**

| Component | Location | Key Methods | Responsibility |
|-----------|----------|-------------|----------------|
| `Account` | [src/interface/]() | `run()` | Douyin account post/favorite/collection API |
| `AccountTikTok` | [src/interface/]() | `run()` | TikTok account post/favorite API |
| `Detail` | [src/interface/]() | `run()` | Douyin single work detail API |
| `DetailTikTok` | [src/interface/]() | `run()` | TikTok single work detail API |
| `Mix` | [src/interface/]() | `run()` | Douyin mix/collection API |
| `MixTikTok` | [src/interface/]() | `run()` | TikTok playlist API |
| `Live` | [src/interface/]() | `run()` | Douyin live stream data API |
| `LiveTikTok` | [src/interface/]() | `run()` | TikTok live stream data API |
| `Comment` | [src/interface/]() | `run()` | Douyin comment list API |
| `Reply` | [src/interface/]() | `run()` | Douyin comment reply API |
| `Search` | [src/interface/]() | `run()` | Douyin search results API |
| `Hot` | [src/interface/]() | `run()` | Douyin hot list API |

**Data Processing Layer**

| Component | Location | Key Methods | Responsibility |
|-----------|----------|-------------|----------------|
| `Extractor` | [src/extract/extractor.py:43-1090]() | `run(data, recorder, type_, tiktok)`, `extract_batch_video()`, `extract_batch_image()` | Data normalization, field extraction, format conversion |
| `Downloader` | [src/downloader/]() | `run(data, type_, tiktok)`, `request_file()` | Concurrent downloads, integrity checks, file organization |

**Storage Layer**

| Component | Location | Key Methods | Responsibility |
|-----------|----------|-------------|----------------|
| `RecordManager` | [src/storage/]() | `run(parameter, type_)` | Logger factory, schema selection |
| `CSVLogger` | [src/storage/]() | `save()` | CSV file export |
| `XLSXLogger` | [src/storage/]() | `save()` | Excel workbook export |
| `SQLiteLogger` | [src/storage/]() | `save()` | SQLite database export |
| `DownloadRecorder` | [src/manager/]() | `has_id()`, `add_id()`, `delete_ids()` | Download deduplication via database |
| `Cache` | [src/manager/]() | `has_cache()`, `update_cache()` | Nickname/mark caching, file renaming |

**Authentication & Encryption**

| Component | Location | Key Methods | Responsibility |
|-----------|----------|-------------|----------------|
| `MsToken` | [src/encrypt/]() | `get_real_ms_token()` | Douyin msToken generation |
| `TtWid` | [src/encrypt/]() | `get_tt_wid()` | Douyin tt_wid cookie generation |
| `ABogus` | [src/encrypt/]() | `get_value(params, data, platform)` | Douyin a_bogus request signature |
| `XBogus` | [src/encrypt/]() | `get_x_bogus(params, ua)` | TikTok X-Bogus request signature |
| `XGnarly` | [src/encrypt/]() | `get_x_gnarly()` | TikTok X-Gnarly signature (alternative) |

Sources:
- [main.py:1-19]()
- [src/application/TikTokDownloader.py:49-463]()
- [src/application/main_terminal.py:100-2741]()
- [src/application/main_monitor.py:15-137]()
- [src/application/main_server.py:54-762]()
- [src/config/parameter.py:57-1181]()

## Data Models and Storage

TikTokDownloader uses different data models for different types of content and provides multiple storage formats for downloaded data.

**Data Models and Storage**
```mermaid
graph TD
    subgraph "Data Models"
        VideoModel["Video Data"]
        ImageModel["Image Data"]
        UserModel["User Data"]
        CommentModel["Comment Data"]
        LiveModel["Live Data"]
    end
    
    subgraph "Storage Formats"
        CSV["CSV Files"]
        XLSX["XLSX Files"]
        SQLite["SQLite Database"]
        Files["Media Files"]
    end
    
    subgraph "Storage Management"
        RecordManager["Record Manager"]
        Cache["Cache"]
        Database["Database"]
    end
    
    Data["Extracted Data"] --> RecordManager
    RecordManager --> CSV
    RecordManager --> XLSX
    RecordManager --> SQLite
    
    Media["Downloaded Media"] --> Files
    
    VideoModel --> Data
    ImageModel --> Data
    UserModel --> Data
    CommentModel --> Data
    LiveModel --> Data
```

The system supports structured data storage in CSV, XLSX, and SQLite formats, while media files are stored in the filesystem according to configurable naming patterns.

Sources:
- [src/application/main_complete.py:726-743]()
- [src/extract/extractor.py:43-90]()

## Platform Support

TikTokDownloader supports both TikTok (international) and Douyin (Chinese) platforms, with specialized components for each.

**Platform-Specific Components**
```mermaid
graph TD
    subgraph "Common Components"
        Parameter["Parameter"]
        TikTok["TikTok Class"]
        Downloader["Downloader"]
        Extractor["Extractor"]
    end
    
    subgraph "Douyin Components"
        LinkExtractor["LinkExtractor"]
        AccountDouyin["Account"]
        DetailDouyin["Detail"]
        LiveDouyin["Live"]
    end
    
    subgraph "TikTok Components"
        ExtractorTikTok["ExtractorTikTok"]
        AccountTikTok["AccountTikTok"]
        DetailTikTok["DetailTikTok"]
        LiveTikTok["LiveTikTok"]
    end
    
    Parameter --> |"Configures"| Douyin["Douyin Platform"]
    Parameter --> |"Configures"| TikTokPlatform["TikTok Platform"]
    
    Douyin --> LinkExtractor
    Douyin --> AccountDouyin
    Douyin --> DetailDouyin
    Douyin --> LiveDouyin
    
    TikTokPlatform --> ExtractorTikTok
    TikTokPlatform --> AccountTikTok
    TikTokPlatform --> DetailTikTok
    TikTokPlatform --> LiveTikTok
```

The system includes platform-specific implementations for link extraction, data retrieval, and content processing, allowing it to handle the differences between TikTok and Douyin APIs effectively.

Sources:
- [src/application/main_complete.py:16-39]()
- [src/config/parameter.py:128-137]()

## Error Handling and Resilience

TikTokDownloader implements robust error handling mechanisms to ensure reliability and resilience in the face of network issues, API changes, and other potential failures.

**Error Handling Mechanisms**
```mermaid
flowchart TD
    Operation["Operation"] --> |"Execute"| TryCatch["Try-Catch Block"]
    TryCatch --> |"Success"| Continue["Continue Processing"]
    TryCatch --> |"Failure"| ErrorType["Determine Error Type"]
    
    ErrorType --> |"Network Error"| Retry["Retry Operation"]
    ErrorType --> |"Authentication Error"| RefreshAuth["Refresh Authentication"]
    ErrorType --> |"API Error"| LogError["Log Error"]
    ErrorType --> |"File Error"| SkipFile["Skip File"]
    
    Retry --> |"Max Retries Exceeded"| LogError
    RefreshAuth --> |"Authentication Failed"| LogError
    
    LogError --> UserNotify["Notify User"]
    SkipFile --> Continue
```

The system includes retry mechanisms for transient failures, authentication refresh for credential issues, and graceful degradation when non-critical operations fail.

Sources:
- [src/application/main_complete.py:11-14]()
- [main.py:8-15]()

## Summary

TikTokDownloader's architecture is designed with modularity, flexibility, and reliability in mind. The separation of concerns between user interfaces, core logic, data processing, and supporting subsystems allows for maintainable code and extensible functionality. The system handles both TikTok and Douyin platforms through specialized components, supports multiple interfaces for different use cases, and implements robust error handling for reliable operation.

---

# Page: Application Lifecycle

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/application/TikTokDownloader.py](src/application/TikTokDownloader.py)

</details>



## Purpose and Scope

This document describes the complete lifecycle of the TikTokDownloader application from startup to shutdown, including initialization procedures, context management, runtime state management, and cleanup processes. This covers the orchestration performed by the `TikTokDownloader` class and the entry point in `main.py`.

For information about configuration management during the lifecycle, see [Configuration System](#2.2). For details on the operational modes available during runtime, see [User Interfaces](#4).

---

## Entry Point and Bootstrap Process

The application entry point is defined in `main.py`, which uses Python's asyncio framework to manage the asynchronous execution context.

```mermaid
flowchart TD
    START["__main__ Entry Point"] --> ASYNC_RUN["asyncio.run(main())"]
    ASYNC_RUN --> CONTEXT_ENTER["async with TikTokDownloader()"]
    CONTEXT_ENTER --> INIT["TikTokDownloader.__init__()"]
    INIT --> AENTER["TikTokDownloader.__aenter__()"]
    AENTER --> RUN_METHOD["downloader.run()"]
    RUN_METHOD --> EXCEPTION_CHECK{"Exception?"}
    EXCEPTION_CHECK -->|"KeyboardInterrupt or CancelledError"| GRACEFUL_EXIT["Return without error"]
    EXCEPTION_CHECK -->|"No exception"| NORMAL_EXIT["Normal completion"]
    EXCEPTION_CHECK -->|"Other exception"| PROPAGATE["Propagate exception"]
    GRACEFUL_EXIT --> AEXIT["TikTokDownloader.__aexit__()"]
    NORMAL_EXIT --> AEXIT
    PROPAGATE --> AEXIT
    AEXIT --> END["Application terminates"]
```

**Application Entry Flow**

The bootstrap sequence follows a clean async context manager pattern:

1. **Entry Point**: The `if __name__ == "__main__"` block at [main.py:18-19]() invokes `asyncio.run(main())`
2. **Main Function**: The `main()` async function at [main.py:7-15]() establishes the application context
3. **Context Manager**: Uses `async with TikTokDownloader()` to ensure proper resource management
4. **Exception Handling**: Catches `KeyboardInterrupt` and `CancelledError` for graceful shutdown

**Sources:** [main.py:1-20]()

---

## Initialization Phase

The `TikTokDownloader.__init__()` method initializes core application components in a specific order to establish dependencies correctly.

### Initialization Sequence

```mermaid
flowchart LR
    INIT_START["__init__() called"] --> RENAME["rename_compatible()"]
    RENAME --> CONSOLE["ColorfulConsole creation"]
    CONSOLE --> SETTINGS["Settings initialization"]
    SETTINGS --> EVENT["Event() for cookie updates"]
    EVENT --> COOKIE["Cookie manager"]
    COOKIE --> DB["Database() instance"]
    DB --> ATTRS["Initialize attributes:<br/>logger=None<br/>recorder=None<br/>parameter=None<br/>running=True"]
    ATTRS --> INIT_END["Initialization complete"]
```

**Initialization Components and Sequence**

| Order | Component | Variable | Purpose |
|-------|-----------|----------|---------|
| 1 | File migration | N/A | Calls `RenameCompatible.migration_file()` for backwards compatibility |
| 2 | Console | `self.console` | Creates `ColorfulConsole` with debug mode based on `VERSION_BETA` |
| 3 | Settings | `self.settings` | Initializes `Settings` with `PROJECT_ROOT` and console |
| 4 | Cookie event | `self.event_cookie` | Threading `Event()` for periodic update control |
| 5 | Cookie manager | `self.cookie` | Creates `Cookie` manager with settings and console |
| 6 | Database | `self.database` | Creates `Database()` instance (not yet connected) |
| 7 | Runtime state | Various | Sets default values for `logger`, `recorder`, `parameter`, `running`, etc. |

**Sources:** [src/application/TikTokDownloader.py:57-76]()

---

## Context Manager Protocol

The `TikTokDownloader` class implements Python's async context manager protocol through `__aenter__` and `__aexit__` methods, ensuring proper resource acquisition and cleanup.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant TikTok as "TikTokDownloader"
    participant DB as "Database"
    participant Param as "Parameter"
    
    Client->>TikTok: async with TikTokDownloader()
    activate TikTok
    TikTok->>TikTok: __init__()
    TikTok->>TikTok: __aenter__()
    activate TikTok
    TikTok->>DB: __aenter__()
    activate DB
    DB-->>TikTok: Database connected
    deactivate DB
    TikTok->>TikTok: read_config()
    TikTok->>DB: read_config_data()
    DB-->>TikTok: config list
    TikTok->>DB: read_option_data()
    DB-->>TikTok: option list
    TikTok->>TikTok: set_language()
    TikTok-->>Client: self (ready)
    deactivate TikTok
    
    Note over Client,TikTok: Application runs...
    
    Client->>TikTok: exit context
    TikTok->>TikTok: __aexit__()
    activate TikTok
    alt parameter exists
        TikTok->>Param: close_client()
        activate Param
        Param-->>TikTok: clients closed
        deactivate Param
        TikTok->>TikTok: close()
    end
    TikTok->>DB: __aexit__()
    activate DB
    DB-->>TikTok: Database closed
    deactivate DB
    TikTok-->>Client: cleanup complete
    deactivate TikTok
    deactivate TikTok
```

**Context Manager Entry and Exit Flow**

### `__aenter__` Method

The `__aenter__` method at [src/application/TikTokDownloader.py:95-98]() performs resource acquisition:

1. **Database Connection**: Calls `await self.database.__aenter__()` to establish SQLite connection
2. **Configuration Loading**: Calls `await self.read_config()` which:
   - Reads config data via `await self.database.read_config_data()`
   - Reads option data via `await self.database.read_option_data()`
   - Formats both into dictionaries using `__format_config()`
   - Sets language via `set_language(self.option["Language"])`
3. **Return Self**: Returns `self` for use in the `async with` statement

### `__aexit__` Method

The `__aexit__` method at [src/application/TikTokDownloader.py:100-104]() ensures proper cleanup:

1. **Database Cleanup**: Calls `await self.database.__aexit__(exc_type, exc_val, exc_tb)` to close the database connection
2. **Parameter Cleanup**: If `self.parameter` exists:
   - Calls `await self.parameter.close_client()` to close HTTP clients
   - Calls `self.close()` for additional cleanup

**Sources:** [src/application/TikTokDownloader.py:95-104](), [src/application/TikTokDownloader.py:82-93]()

---

## Runtime Lifecycle

Once initialized, the application enters its runtime phase where it processes user interactions and manages background tasks.

### Main Runtime Loop

```mermaid
stateDiagram-v2
    [*] --> project_info: run() called
    project_info --> check_config: Display project info
    check_config --> check_settings: Initialize recorder & logger
    check_settings --> disclaimer: Create Parameter instance
    
    disclaimer --> main_menu: User accepts
    disclaimer --> [*]: User declines
    
    state main_menu {
        [*] --> update_menu
        update_menu --> choose_mode: Display options
        choose_mode --> execute_function: User selects
        execute_function --> update_menu: Function completes
        choose_mode --> [*]: User quits (Q/q)
    }
    
    main_menu --> [*]: self.running = False
```

**Runtime Execution Flow**

The `run()` method at [src/application/TikTokDownloader.py:408-415]() orchestrates the main application flow:

1. **`project_info()`**: Displays project name, repository, documentation, and license information
2. **`check_config()`**: Initializes `DownloadRecorder` and selects `Logger` class based on config
3. **`check_settings(restart=False)`**: Creates the `Parameter` instance with all dependencies
4. **`disclaimer()`**: Shows disclaimer text and requires user acceptance (one-time)
5. **`main_menu()`**: Enters the main interactive loop if disclaimer accepted

### State Management

The application maintains several runtime state variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `self.running` | `bool` | Controls main loop continuation (default: `True`) |
| `self.parameter` | `Parameter` | Runtime configuration and API clients |
| `self.logger` | Logger class | Logging implementation (BaseLogger or LoggerManager) |
| `self.recorder` | `DownloadRecorder` | Tracks downloaded items for deduplication |
| `self.config` | `dict` | Application configuration (Record, Logger, Disclaimer) |
| `self.option` | `dict` | User options (Language) |
| `self.run_command` | Various | Command queue for automated execution |

**Sources:** [src/application/TikTokDownloader.py:408-415](), [src/application/TikTokDownloader.py:219-234](), [src/application/TikTokDownloader.py:271-289]()

---

## Background Task Management

The application manages a background thread for periodic parameter updates, controlled by threading primitives.

```mermaid
graph TB
    CHECK_SETTINGS["check_settings() called"] --> RESTART_CHECK{"restart parameter?"}
    RESTART_CHECK -->|"True"| CLOSE_CLIENT["parameter.close_client()"]
    RESTART_CHECK -->|"False"| CREATE_PARAM["Create new Parameter"]
    CLOSE_CLIENT --> CREATE_PARAM
    
    CREATE_PARAM --> RESTART_CYCLE["restart_cycle_task(restart)"]
    RESTART_CYCLE --> EXISTING_CHECK{"restart == True?"}
    
    EXISTING_CHECK -->|"Yes"| SIGNAL_STOP["event_cookie.set()"]
    SIGNAL_STOP --> WAIT_THREAD["Wait for params_task.is_alive()"]
    WAIT_THREAD --> THREAD_STOPPED["Old thread terminates"]
    
    EXISTING_CHECK -->|"No"| CREATE_THREAD["Create new Thread"]
    THREAD_STOPPED --> CREATE_THREAD
    
    CREATE_THREAD --> CLEAR_EVENT["event_cookie.clear()"]
    CLEAR_EVENT --> START_THREAD["params_task.start()"]
    
    START_THREAD --> THREAD_LOOP["periodic_update_params() loop"]
    THREAD_LOOP --> LOOP_CHECK{"event_cookie.is_set()?"}
    LOOP_CHECK -->|"No"| UPDATE_PARAMS["parameter.update_params()"]
    UPDATE_PARAMS --> WAIT_INTERVAL["event_cookie.wait(COOKIE_UPDATE_INTERVAL)"]
    WAIT_INTERVAL --> LOOP_CHECK
    LOOP_CHECK -->|"Yes"| THREAD_EXIT["Thread exits"]
```

**Periodic Update Thread Lifecycle**

### Thread Creation and Control

The `restart_cycle_task()` method at [src/application/TikTokDownloader.py:427-438]() manages the background thread:

1. **Stop Existing Thread** (if `restart=True`):
   - Sets `self.event_cookie` to signal thread termination
   - Waits in a sleep loop until `params_task.is_alive()` returns `False`

2. **Create New Thread**:
   - Creates a new `Thread(target=self.periodic_update_params)`
   - Clears the `event_cookie` event
   - Starts the thread

### Thread Execution

The `periodic_update_params()` method at [src/application/TikTokDownloader.py:417-425]() defines the thread behavior:

1. Creates an inner async function that:
   - Loops while `event_cookie` is not set
   - Calls `await self.parameter.update_params()` to refresh authentication tokens
   - Waits for `COOKIE_UPDATE_INTERVAL` seconds (or until event is set)

2. Executes the inner function using `asyncio.run()`

This pattern enables automatic token refresh without blocking the main application thread.

**Sources:** [src/application/TikTokDownloader.py:417-438](), [src/application/TikTokDownloader.py:387-406]()

---

## Mode Transitions

The application supports multiple operational modes, each with its own lifecycle.

```mermaid
stateDiagram-v2
    [*] --> MainMenu: Application started
    
    state MainMenu {
        [*] --> AwaitChoice
        AwaitChoice --> FunctionSelected: User input
    }
    
    MainMenu --> TerminalMode: Option selected
    MainMenu --> MonitorMode: Option selected
    MainMenu --> APIServerMode: Option selected
    MainMenu --> UtilityFunction: Option selected
    
    state TerminalMode {
        [*] --> CreateTikTok: TikTok instance
        CreateTikTok --> TikTokRun: example.run()
        TikTokRun --> UpdateRunning: Set self.running
        UpdateRunning --> [*]
    }
    
    state MonitorMode {
        [*] --> CreateMonitor: ClipboardMonitor instance
        CreateMonitor --> MonitorRun: example.run()
        MonitorRun --> StopListener: Keyboard interrupt
        StopListener --> [*]
    }
    
    state APIServerMode {
        [*] --> CreateServer: APIServer instance
        CreateServer --> ServerRun: run_server()
        ServerRun --> ServerStop: Keyboard interrupt
        ServerStop --> SetRunningFalse
        SetRunningFalse --> [*]
    }
    
    state UtilityFunction {
        [*] --> ExecuteUtility: write_cookie()<br/>browser_cookie()<br/>check_update()<br/>etc.
        ExecuteUtility --> [*]
    }
    
    TerminalMode --> MainMenu: Return
    MonitorMode --> MainMenu: Return
    APIServerMode --> MainMenu: Return (or exit)
    UtilityFunction --> MainMenu: Return
    
    MainMenu --> [*]: self.running = False
```

**Mode Execution Patterns**

Each mode follows a consistent pattern defined in the `compatible()` method at [src/application/TikTokDownloader.py:366-374]():

### Terminal Mode (`complete()`)

At [src/application/TikTokDownloader.py:291-301]():
- Creates a `TikTok` instance with `self.parameter` and `self.database`
- Calls `await example.run(self.run_command)`
- Updates `self.running` from the instance
- Handles `KeyboardInterrupt` by setting `self.running = False`

### Monitor Mode (`monitor()` / `monitor_clipboard()`)

At [src/application/TikTokDownloader.py:303-314]():
- Creates a `ClipboardMonitor` instance
- Calls `await example.run(self.run_command)`
- On `KeyboardInterrupt` or `CancelledError`, calls `await example.stop_listener()`

### API Server Mode (`server()`)

At [src/application/TikTokDownloader.py:145-161]():
- Displays API documentation URLs
- Creates `APIServer` instance with `self.parameter` and `self.database`
- Calls `await APIServer.run_server(SERVER_HOST, SERVER_PORT)`
- On `KeyboardInterrupt`, sets `self.running = False`

**Sources:** [src/application/TikTokDownloader.py:145-161](), [src/application/TikTokDownloader.py:291-314](), [src/application/TikTokDownloader.py:366-374]()

---

## Shutdown Process

Application shutdown occurs through the context manager exit protocol, ensuring all resources are properly released.

### Shutdown Sequence Diagram

```mermaid
sequenceDiagram
    participant User as "User/Signal"
    participant Main as "main()"
    participant TikTok as "TikTokDownloader"
    participant Param as "Parameter"
    participant Thread as "params_task Thread"
    participant DB as "Database"
    participant FS as "File System"
    
    User->>Main: KeyboardInterrupt or completion
    Main->>TikTok: __aexit__() triggered
    activate TikTok
    
    TikTok->>DB: __aexit__()
    activate DB
    Note over DB: Close SQLite connection
    DB-->>TikTok: Connection closed
    deactivate DB
    
    alt parameter exists
        TikTok->>Param: close_client()
        activate Param
        Note over Param: Close HTTPX async clients
        Param-->>TikTok: Clients closed
        deactivate Param
        
        TikTok->>TikTok: close()
        activate TikTok
        
        TikTok->>Thread: event_cookie.set()
        Note over Thread: Signal thread to stop
        Thread-->>TikTok: Thread will exit
        
        alt folder_mode enabled
            TikTok->>FS: remove_empty_directories(ROOT)
            TikTok->>FS: remove_empty_directories(root)
            FS-->>TikTok: Empty folders removed
        end
        
        TikTok->>Param: logger.info("正在关闭程序")
        deactivate TikTok
    end
    
    TikTok-->>Main: Cleanup complete
    deactivate TikTok
    Main-->>User: Application terminated
```

**Shutdown Operations**

### Database Cleanup

The database cleanup occurs first at [src/application/TikTokDownloader.py:101]():
- Calls `await self.database.__aexit__(exc_type, exc_val, exc_tb)`
- Closes the SQLite connection
- Ensures all pending writes are committed

### Parameter Cleanup (if exists)

If `self.parameter` is initialized, cleanup proceeds at [src/application/TikTokDownloader.py:102-104]():

1. **HTTP Client Closure**: `await self.parameter.close_client()` closes all HTTPX async clients
2. **Additional Cleanup**: `self.close()` performs final operations

### The `close()` Method

The `close()` method at [src/application/TikTokDownloader.py:440-445]() performs:

1. **Thread Termination**: Sets `self.event_cookie` to signal the periodic update thread to exit
2. **Empty Directory Removal**: If `folder_mode` is enabled:
   - Calls `remove_empty_directories(self.parameter.ROOT)` for main download folder
   - Calls `remove_empty_directories(self.parameter.root)` for additional root folder
3. **Final Logging**: Logs "正在关闭程序" (Closing program) message

### Exception Handling

The context manager properly propagates exceptions through the `exc_type`, `exc_val`, and `exc_tb` parameters, ensuring that:
- `KeyboardInterrupt` and `CancelledError` are handled gracefully at [main.py:11-14]()
- Other exceptions are propagated after cleanup
- Resources are always released regardless of exit reason

**Sources:** [src/application/TikTokDownloader.py:100-104](), [src/application/TikTokDownloader.py:440-445](), [main.py:7-15]()

---

## Configuration Reloading

The application supports runtime configuration changes through the `check_settings()` method, which reinitializes the `Parameter` instance.

### Configuration Reload Flow

```mermaid
flowchart TD
    TRIGGER["Configuration change<br/>(cookie, settings, etc.)"] --> CHECK_SETTINGS["check_settings(restart=True)"]
    
    CHECK_SETTINGS --> CLOSE_CHECK{"restart == True?"}
    CLOSE_CHECK -->|"Yes"| CLOSE_CLIENT["parameter.close_client()"]
    CLOSE_CHECK -->|"No"| CREATE_PARAM
    CLOSE_CLIENT --> CREATE_PARAM["Create new Parameter instance"]
    
    CREATE_PARAM --> MIGRATE["MigrateFolder().compatible()"]
    MIGRATE --> SET_HEADERS["parameter.set_headers_cookie()"]
    SET_HEADERS --> RESTART_TASK["restart_cycle_task(restart)"]
    
    RESTART_TASK --> SAVE_CMD{"restart == False?"}
    SAVE_CMD -->|"Yes"| COPY_CMD["self.run_command = parameter.run_command.copy()"]
    SAVE_CMD -->|"No"| SET_CLEANER
    COPY_CMD --> SET_CLEANER["parameter.CLEANER.set_rule()"]
    
    SET_CLEANER --> COMPLETE["Configuration reloaded"]
```

**Configuration Reload Operations**

The `check_settings()` method at [src/application/TikTokDownloader.py:387-406]() performs:

1. **Client Closure** (if `restart=True`): Closes existing HTTP clients to prevent resource leaks
2. **Parameter Recreation**: Creates a new `Parameter` instance with:
   - Settings from `self.settings`
   - Cookie manager
   - Logger class
   - Console
   - All settings from `self.settings.read()`
   - Download recorder
3. **Folder Migration**: Runs `MigrateFolder().compatible()` for backwards compatibility
4. **Header Setup**: Calls `parameter.set_headers_cookie()` to configure authentication headers
5. **Background Task Restart**: Calls `restart_cycle_task(restart)` to manage the periodic update thread
6. **Command Preservation** (if `restart=False`): Copies `run_command` for preserved execution state
7. **Text Cleaner Setup**: Configures `parameter.CLEANER` with `TEXT_REPLACEMENT` rules

This pattern allows the application to update authentication, proxy settings, or other configuration without full restart.

**Sources:** [src/application/TikTokDownloader.py:387-406](), [src/application/TikTokDownloader.py:326-345](), [src/application/TikTokDownloader.py:447-462]()

---

## Lifecycle State Summary

The following table summarizes the key lifecycle states and their characteristics:

| State | Key Variables | Active Components | Cleanup Required |
|-------|--------------|-------------------|------------------|
| **Pre-initialization** | None | N/A | No |
| **Initialized** | `console`, `settings`, `database`, `cookie` | Console, Settings | Database not connected |
| **Context Entered** | All + `config`, `option` | Database connection active | Yes - database |
| **Runtime Ready** | All + `parameter`, `logger`, `recorder` | Background thread, HTTP clients | Yes - all resources |
| **Mode Executing** | All + mode-specific instances | Mode handler (TikTok/Monitor/Server) | Mode-specific cleanup |
| **Shutting Down** | All decreasing | Thread signaled, clients closing | In progress |
| **Terminated** | None | None | Completed |

**Sources:** [src/application/TikTokDownloader.py:57-104](), [src/application/TikTokDownloader.py:408-445]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/TikTokDownloader.py](src/application/TikTokDownloader.py)
- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/interface/template.py](src/interface/template.py)

</details>



## Purpose and Scope

This document describes the configuration management system implemented in the `Parameter` class, which serves as the central configuration manager for the entire application. The `Parameter` class handles loading, validating, and managing all operational parameters from multiple sources including `settings.json`, SQLite database, and cookie stores. For information about the application lifecycle that orchestrates the Parameter class, see [Application Lifecycle](#2.1). For details on cookie acquisition and authentication, see [Cookie Management](#3.1).

**Sources:** [src/config/parameter.py:1-1200]()

---

## Parameter Class Architecture

The `Parameter` class [src/config/parameter.py:40-1200]() acts as the single source of truth for all application configuration. It consolidates settings from multiple sources, validates all inputs with fallback defaults, and provides runtime configuration updates.

### Core Responsibilities

| Responsibility | Implementation | Key Methods |
|---|---|---|
| Configuration Loading | Accepts parameters from Settings, Cookie, Logger | `__init__` [src/config/parameter.py:57-243]() |
| Validation | Validates each parameter with `__check_*` methods | `__CHECK` dictionary [src/config/parameter.py:213-239]() |
| HTTP Client Management | Creates and manages HTTPX clients with proxy | `create_client` usage [src/config/parameter.py:194-201]() |
| Token Generation | Manages msToken and tt_wid for authentication | `update_params` [src/config/parameter.py:552-618]() |
| Runtime Updates | Allows configuration changes during execution | `set_settings_data` [src/config/parameter.py:846-882]() |
| Browser Fingerprinting | Configures User-Agent and platform parameters | `__set_browser_info` [src/config/parameter.py:1007-1045]() |

**Sources:** [src/config/parameter.py:40-243]()

---

## Configuration Sources

The Parameter class aggregates configuration from four primary sources:

```mermaid
graph TB
    subgraph "Configuration Sources"
        SettingsJSON["settings.json<br/>File Storage"]
        Database["SQLite Database<br/>config_data table"]
        CookieInput["Cookie Input<br/>Dict or String"]
        RuntimeUpdate["Runtime Updates<br/>set_settings_data"]
    end
    
    subgraph "Parameter Initialization"
        ParameterInit["Parameter.__init__"]
        SettingsObject["Settings Object"]
        CookieObject["Cookie Object"]
    end
    
    subgraph "Validation Layer"
        CheckMethods["__check_* Methods"]
        DefaultValues["Default Fallback Values"]
    end
    
    subgraph "Parameter Attributes"
        ConfigAttrs["Configuration Attributes<br/>root, folder_name, name_format,<br/>desc_length, date_format, etc."]
        CookieAttrs["Cookie Attributes<br/>cookie_dict, cookie_str,<br/>cookie_dict_tiktok"]
        ClientAttrs["Client Attributes<br/>client, client_tiktok,<br/>proxy, proxy_tiktok"]
        HeaderAttrs["Header Attributes<br/>headers, headers_download,<br/>headers_tiktok"]
    end
    
    SettingsJSON --> SettingsObject
    Database --> SettingsObject
    SettingsObject --> ParameterInit
    CookieInput --> CookieObject
    CookieObject --> ParameterInit
    
    ParameterInit --> CheckMethods
    CheckMethods --> DefaultValues
    DefaultValues --> ConfigAttrs
    DefaultValues --> CookieAttrs
    DefaultValues --> ClientAttrs
    DefaultValues --> HeaderAttrs
    
    RuntimeUpdate --> CheckMethods
```

### Configuration Parameters

The Parameter class accepts 30+ configuration parameters during initialization [src/config/parameter.py:57-102](). Key parameter categories:

| Category | Parameters | Purpose |
|---|---|---|
| Storage | `root`, `folder_name`, `name_format`, `storage_format` | Control file storage location and structure |
| Download | `download`, `max_size`, `chunk`, `max_retry` | Control download behavior |
| Network | `proxy`, `proxy_tiktok`, `timeout` | Configure network settings |
| Authentication | `cookie`, `cookie_tiktok` | Platform authentication |
| Naming | `desc_length`, `name_length`, `date_format`, `split` | File naming conventions |
| Content | `music`, `dynamic_cover`, `static_cover` | Media type downloads |
| Pagination | `max_pages` | Limit data collection scope |
| Browser | `browser_info`, `browser_info_tiktok` | Fingerprint configuration |

**Sources:** [src/config/parameter.py:57-102](), [src/config/parameter.py:125-202]()

---

## Validation System

Every configuration parameter passes through a validation method that checks validity and applies defaults when necessary. The validation system uses a dictionary mapping [src/config/parameter.py:213-239]() to associate parameter names with their validation functions.

### Validation Flow

```mermaid
graph TD
    Input["Parameter Input<br/>from Settings/Database/Runtime"]
    
    ValidateRoot["__check_root<br/>Validate file path"]
    ValidateFolderName["__check_folder_name<br/>Filter illegal chars"]
    ValidateNameFormat["__check_name_format<br/>Check NAME_KEYS"]
    ValidateDateFormat["__check_date_format<br/>Test strftime"]
    ValidateSplit["__check_split<br/>Check illegal chars"]
    ValidateProxy["__check_proxy<br/>Test connectivity"]
    ValidateNumber["__check_number_value<br/>Range validation"]
    ValidateStorage["__check_storage_format<br/>Check RecordManager keys"]
    
    DefaultRoot["PROJECT_ROOT<br/>Fallback"]
    DefaultFolder["'Download'<br/>Fallback"]
    DefaultFormat["['create_time', 'type',<br/>'nickname', 'desc']"]
    DefaultDate["'%Y-%m-%d %H:%M:%S'<br/>Fallback"]
    DefaultSplit["'-'<br/>Fallback"]
    NoProxy["None<br/>No proxy"]
    DefaultRange["Minimum/Default Value"]
    EmptyStorage["''<br/>No storage"]
    
    Output["Validated Attribute<br/>Set on Parameter instance"]
    
    Input --> ValidateRoot
    ValidateRoot -->|Invalid| DefaultRoot
    ValidateRoot -->|Valid| Output
    DefaultRoot --> Output
    
    Input --> ValidateFolderName
    ValidateFolderName -->|Invalid| DefaultFolder
    ValidateFolderName -->|Valid| Output
    DefaultFolder --> Output
    
    Input --> ValidateNameFormat
    ValidateNameFormat -->|Invalid keys| DefaultFormat
    ValidateNameFormat -->|Valid| Output
    DefaultFormat --> Output
    
    Input --> ValidateDateFormat
    ValidateDateFormat -->|ValueError| DefaultDate
    ValidateDateFormat -->|Valid| Output
    DefaultDate --> Output
    
    Input --> ValidateSplit
    ValidateSplit -->|Illegal chars| DefaultSplit
    ValidateSplit -->|Valid| Output
    DefaultSplit --> Output
    
    Input --> ValidateProxy
    ValidateProxy -->|Test fails| NoProxy
    ValidateProxy -->|Test succeeds| Output
    NoProxy --> Output
    
    Input --> ValidateNumber
    ValidateNumber -->|Out of range| DefaultRange
    ValidateNumber -->|Valid| Output
    DefaultRange --> Output
    
    Input --> ValidateStorage
    ValidateStorage -->|Invalid| EmptyStorage
    ValidateStorage -->|Valid| Output
    EmptyStorage --> Output
```

### Key Validation Methods

**Root Path Validation** [src/config/parameter.py:355-376]()
- Checks if path is a valid directory
- Attempts to create directory if parent exists
- Falls back to `PROJECT_ROOT` from [src/custom/internal.py:3]()

**Name Format Validation** [src/config/parameter.py:391-402]()
- Validates against `NAME_KEYS` tuple: `("id", "desc", "create_time", "nickname", "uid", "mark", "type")` [src/config/parameter.py:41-49]()
- Default: `["create_time", "type", "nickname", "desc"]`

**Proxy Validation** [src/config/parameter.py:440-489]()
- Tests proxy connectivity with actual HTTP request
- Targets `https://www.douyin.com/?recommend=1` for Douyin [src/config/parameter.py:443]()
- Targets `https://www.tiktok.com/explore` for TikTok [src/config/parameter.py:436]()
- Handles `TimeoutException`, `RequestError`, `HTTPStatusError`

**Number Range Validation** [src/config/parameter.py:1104-1120]()
- Generic method for numeric parameters
- Used by `chunk`, `max_retry`, `timeout`, `truncate`, `name_length`, `desc_length`
- Example: `chunk` must be ≥ 128KB, defaults to 2MB [src/config/parameter.py:496-502]()

**Storage Format Validation** [src/config/parameter.py:532-546]()
- Checks against `RecordManager.DataLogger.keys()` (CSV, XLSX, SQLite)
- Empty string means no data storage to files

**Sources:** [src/config/parameter.py:213-239](), [src/config/parameter.py:355-546](), [src/config/parameter.py:1080-1120]()

---

## Cookie and Authentication Configuration

The Parameter class manages authentication for both Douyin and TikTok platforms through cookies and dynamically generated tokens.

### Cookie Processing

```mermaid
graph LR
    subgraph "Cookie Input"
        CookieDict["cookie: dict<br/>{key: value}"]
        CookieStr["cookie: str<br/>'key=value; key2=value2'"]
    end
    
    subgraph "Cookie Validation"
        CheckCookie["__check_cookie"]
        CheckCookieTikTok["__check_cookie_tiktok"]
    end
    
    subgraph "Cookie Storage"
        CookieDictAttr["cookie_dict: dict"]
        CookieStrAttr["cookie_str: str"]
        CookieDictTikTokAttr["cookie_dict_tiktok: dict"]
        CookieStrTikTokAttr["cookie_str_tiktok: str"]
    end
    
    subgraph "Cookie State"
        CheckState["__check_cookie_state"]
        CookieStateAttr["cookie_state: bool"]
        CookieTikTokStateAttr["cookie_tiktok_state: bool"]
    end
    
    CookieDict --> CheckCookie
    CookieStr --> CheckCookie
    CheckCookie --> CookieDictAttr
    CheckCookie --> CookieStrAttr
    
    CookieDict --> CheckCookieTikTok
    CookieStr --> CheckCookieTikTok
    CheckCookieTikTok --> CookieDictTikTokAttr
    CheckCookieTikTok --> CookieStrTikTokAttr
    
    CookieDictAttr --> CheckState
    CookieStrAttr --> CheckState
    CheckState --> CookieStateAttr
    
    CookieDictTikTokAttr --> CheckState
    CookieStrTikTokAttr --> CheckState
    CheckState --> CookieTikTokStateAttr
```

**Cookie Validation** [src/config/parameter.py:267-274]()
- Accepts either `dict` or `str` format
- Separates into `cookie_dict` and `cookie_str` attributes
- Both Douyin and TikTok cookies processed identically [src/config/parameter.py:257-298]()

**Cookie State Check** [src/config/parameter.py:142-143]()
- Sets `cookie_state` and `cookie_tiktok_state` boolean flags
- Used to determine if platform functionality is available

**Sources:** [src/config/parameter.py:138-143](), [src/config/parameter.py:257-298](), [src/config/parameter.py:936-950]()

---

## Runtime Parameter Updates

The Parameter class supports dynamic configuration updates without restarting the application through two primary mechanisms: parameter updates and cookie/token refreshes.

### Parameter Update Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Param as "Parameter"
    participant Check as "Validation Methods"
    participant Client as "HTTPX Clients"
    participant API as "API Classes"
    
    App->>Param: set_settings_data(data)
    Param->>Param: set_urls_params()
    Param->>Param: set_cookie()
    Param->>Check: Validate new cookies
    Param->>Param: set_browser_info()
    Param->>Param: set_proxy()
    Param->>Client: close_client()
    Client-->>Param: Clients closed
    Param->>Client: create_client()
    Client-->>Param: New clients created
    Param->>Param: set_general_params()
    Param->>Check: __CHECK[key](value)
    Check-->>Param: Validated values
    Param->>Param: update_params()
    Param->>API: Get msToken
    API-->>Param: Token received
    Param->>API: Get tt_wid
    API-->>Param: tt_wid received
    Param->>Param: Update headers with cookies
    Param-->>App: Configuration updated
```

**Configuration Update Method** [src/config/parameter.py:846-882]()
- Accepts dictionary of new settings
- Processes URLs, cookies, browser info, proxy separately
- Updates general parameters through validation dictionary
- Triggers parameter refresh with new tokens

**General Parameter Updates** [src/config/parameter.py:952-955]()
- Iterates through `__CHECK` dictionary [src/config/parameter.py:213-239]()
- Applies validation function for each parameter
- Updates instance attributes with validated values

**Cookie Updates** [src/config/parameter.py:936-950]()
- Re-validates cookies with `__check_cookie` methods
- Updates cookie state flags
- Refreshes download headers for TikTok [src/config/parameter.py:712-721]()
- Triggers UIFID parameter update [src/config/parameter.py:796-805]()

**Sources:** [src/config/parameter.py:846-882](), [src/config/parameter.py:936-955]()

---

## Token Management and Periodic Updates

The Parameter class implements automatic token refresh to maintain valid authentication sessions. This is coordinated by the application lifecycle (see [Application Lifecycle](#2.1)).

### Token Update Methods

**Primary Token Update** [src/config/parameter.py:552-618]()
- Executes for both Douyin and TikTok when cookies exist
- Generates new `msToken` via `__get_token_params()` [src/config/parameter.py:723-759]()
- Generates new `tt_wid` via `__get_tt_wid_params()` [src/config/parameter.py:325-333]()
- Updates `API.params["msToken"]` and `APITikTok.params["msToken"]`
- Merges tokens into headers via `__update_cookie()` [src/config/parameter.py:671-685]()

**Offline Token Update** [src/config/parameter.py:620-669]()
- Used when network token generation fails
- Extracts `msToken` from existing cookies
- Douyin: attempts real token generation, falls back to local value
- TikTok: uses local `msToken` from cookies directly

### Token Generation Process

```mermaid
graph TB
    subgraph "Douyin Token Generation"
        DouyinCheck{"Cookie exists?"}
        DouyinMS["MsToken.get_real_ms_token"]
        DouyinMSFallback["Extract from cookie_dict/cookie_str"]
        DouyinTT["TtWid.get_tt_wid"]
        DouyinUpdate["Update API.params['msToken']"]
    end
    
    subgraph "TikTok Token Generation"
        TikTokCheck{"Cookie exists?"}
        TikTokMS["Extract MsToken from cookie"]
        TikTokTT["TtWidTikTok.get_tt_wid"]
        TikTokTWC["Use twc_tiktok parameter"]
        TikTokUpdate["Update APITikTok.params['msToken']"]
    end
    
    subgraph "Header Updates"
        AddCookie["__add_cookie<br/>Merge tokens into cookie"]
        UpdateHeaders["__update_cookie<br/>Set Cookie header"]
        HeadersData["headers<br/>headers_download"]
        HeadersTikTok["headers_tiktok<br/>headers_download_tiktok"]
    end
    
    DouyinCheck -->|Yes| DouyinMS
    DouyinMS -->|Success| DouyinUpdate
    DouyinMS -->|Fail| DouyinMSFallback
    DouyinMSFallback --> DouyinUpdate
    DouyinCheck -->|Yes| DouyinTT
    DouyinTT --> DouyinUpdate
    DouyinUpdate --> AddCookie
    AddCookie --> UpdateHeaders
    UpdateHeaders --> HeadersData
    
    TikTokCheck -->|Yes| TikTokMS
    TikTokMS --> TikTokUpdate
    TikTokCheck -->|Yes| TikTokTT
    TikTokTWC --> TikTokTT
    TikTokTT --> TikTokUpdate
    TikTokUpdate --> AddCookie
    UpdateHeaders --> HeadersTikTok
```

**Douyin Token Details:**
- `msToken`: Generated via `MsToken.get_real_ms_token()` with network request [src/config/parameter.py:739-749]()
- Fallback: extracts existing `msToken` from `cookie_dict` or `cookie_str` [src/config/parameter.py:751-759]()
- `tt_wid`: Generated via `TtWid.get_tt_wid()` [src/config/parameter.py:326-331]()
- Uses `PARAMS_HEADERS` and `proxy` configuration [src/config/parameter.py:327-330]()

**TikTok Token Details:**
- `msToken`: Directly extracted from cookies, no generation [src/config/parameter.py:762-794]()
- Warning logged if `msToken` not found in cookies [src/config/parameter.py:771-775]()
- `tt_wid`: Generated via `TtWidTikTok.get_tt_wid()` [src/config/parameter.py:336-352]()
- Uses `twc_tiktok` parameter or extracts from cookies [src/config/parameter.py:339-346]()

**Sources:** [src/config/parameter.py:552-669](), [src/config/parameter.py:723-794](), [src/config/parameter.py:325-352]()

---

## HTTP Client Configuration

The Parameter class creates and manages HTTPX async clients for both Douyin and TikTok with independent proxy and timeout settings.

### Client Initialization

```mermaid
graph LR
    subgraph "Proxy Configuration"
        ProxyInput["proxy: str | None"]
        ProxyTikTokInput["proxy_tiktok: str | None"]
        CheckProxy["__check_proxy"]
        CheckProxyTikTok["__check_proxy_tiktok"]
        ProxyTest["Test URL connectivity"]
    end
    
    subgraph "Client Creation"
        CreateClient["create_client"]
        TimeoutParam["timeout parameter"]
        ProxyParam["proxy parameter"]
        Client["client: AsyncClient"]
        ClientTikTok["client_tiktok: AsyncClient"]
    end
    
    subgraph "Client Lifecycle"
        CloseClient["close_client"]
        RecreateClient["Recreate clients"]
    end
    
    ProxyInput --> CheckProxy
    CheckProxy --> ProxyTest
    ProxyTest -->|Success| ProxyParam
    ProxyTest -->|Fail| ProxyParam
    
    ProxyTikTokInput --> CheckProxyTikTok
    CheckProxyTikTok --> ProxyTest
    
    TimeoutParam --> CreateClient
    ProxyParam --> CreateClient
    CreateClient --> Client
    CreateClient --> ClientTikTok
    
    Client --> CloseClient
    ClientTikTok --> CloseClient
    CloseClient --> RecreateClient
```

**Client Creation** [src/config/parameter.py:194-201]()
- Uses `create_client()` utility function from `src/tools`
- Creates separate clients for Douyin and TikTok
- Clients are async-compatible HTTPX instances

**Proxy Validation** [src/config/parameter.py:440-489]()
- Tests proxy with synchronous `httpx.get()` request
- 10-second timeout from `TIMEOUT` constant [src/custom/internal.py:42]()
- Returns `None` if test fails (timeout, request error, HTTP error)
- Logs warning with failure reason

**Client Closure** [src/config/parameter.py:999-1001]()
- Async method `close_client()` closes both clients
- Called during proxy updates [src/config/parameter.py:966]()
- Ensures clean resource cleanup before creating new clients

**Timeout Configuration** [src/config/parameter.py:524-530]()
- Validated with `__check_timeout()` method
- Default: 10 seconds, minimum: 2 seconds
- Applied to both Douyin and TikTok clients

**Sources:** [src/config/parameter.py:188-201](), [src/config/parameter.py:429-489](), [src/config/parameter.py:999-1001]()

---

## Header Configuration

The Parameter class manages multiple sets of HTTP headers for different request types and platforms.

### Header Types and Management

| Header Set | Purpose | Cookie Source | Platform |
|---|---|---|---|
| `headers` | Data API requests | `cookie_dict` or `cookie_str` | Douyin |
| `headers_download` | File downloads | `cookie_dict` or `cookie_str` | Douyin |
| `headers_params` | Token generation | Not set from cookies | Douyin |
| `headers_qrcode` | QR code login | Not set from cookies | Douyin |
| `headers_tiktok` | Data API requests | `cookie_dict_tiktok` or `cookie_str_tiktok` | TikTok |
| `headers_download_tiktok` | File downloads | `tt_chain_token` or full cookie | TikTok |
| `headers_params_tiktok` | Token generation | Not set from cookies | TikTok |

**Header Initialization** [src/config/parameter.py:117-123]()
- Loaded from constants in `src/custom/internal.py`
- `DATA_HEADERS` [src/custom/internal.py:64-69]()
- `DOWNLOAD_HEADERS` [src/custom/internal.py:73-78]()
- `PARAMS_HEADERS` [src/custom/internal.py:54-60]()
- `QRCODE_HEADERS` [src/custom/internal.py:82-87]()

**Cookie Header Updates** [src/config/parameter.py:687-703]()
- `set_headers_cookie()` merges cookies into headers
- Dict cookies converted to string via `cookie_dict_to_str()`
- Applied to data and download headers for both platforms

**Download Header Special Handling:**
- Douyin: Sets minimal cookie `"dy_swidth=1536; dy_sheight=864"` [src/config/parameter.py:710]()
- TikTok: Prioritizes `tt_chain_token` if available [src/config/parameter.py:713-719]()

**Sources:** [src/config/parameter.py:117-123](), [src/config/parameter.py:687-721](), [src/custom/internal.py:54-87]()

---

## Browser Fingerprint Configuration

The Parameter class accepts browser fingerprint information to customize User-Agent and platform-specific API parameters, enabling more realistic requests that avoid anti-bot detection.

### Browser Information Processing

```mermaid
graph TB
    subgraph "Input Sources"
        BrowserInfo["browser_info: dict<br/>Douyin fingerprint"]
        BrowserInfoTikTok["browser_info_tiktok: dict<br/>TikTok fingerprint"]
    end
    
    subgraph "Merge Process"
        MergeBrowserInfo["merge_browser_info<br/>Combine with defaults"]
        DefaultInfo["Default empty dict"]
    end
    
    subgraph "Douyin Configuration"
        SetBrowserInfo["__set_browser_info"]
        UpdateUA["Update User-Agent<br/>headers, headers_download,<br/>headers_params, headers_qrcode"]
        UpdateAPIParams["Update API.params<br/>pc_libra_divert, browser_language,<br/>browser_platform, browser_name,<br/>browser_version, engine_name,<br/>engine_version, os_name, os_version"]
        UpdateABogus["ABogus(ua, browser_platform)"]
    end
    
    subgraph "TikTok Configuration"
        SetBrowserInfoTikTok["__set_browser_info_tiktok"]
        UpdateUATikTok["Update User-Agent<br/>headers_tiktok,<br/>headers_download_tiktok,<br/>headers_params_tiktok"]
        UpdateAPIParamsTikTok["Update APITikTok.params<br/>app_language, browser_language,<br/>browser_name, browser_platform,<br/>browser_version, language, os,<br/>priority_region, region, tz_name,<br/>webcast_language, device_id"]
    end
    
    BrowserInfo --> MergeBrowserInfo
    DefaultInfo --> MergeBrowserInfo
    MergeBrowserInfo --> SetBrowserInfo
    
    SetBrowserInfo --> UpdateUA
    SetBrowserInfo --> UpdateAPIParams
    SetBrowserInfo --> UpdateABogus
    
    BrowserInfoTikTok --> MergeBrowserInfo
    MergeBrowserInfo --> SetBrowserInfoTikTok
    
    SetBrowserInfoTikTok --> UpdateUATikTok
    SetBrowserInfoTikTok --> UpdateAPIParamsTikTok
```

**Douyin Browser Info** [src/config/parameter.py:1007-1045]()
- Updates User-Agent for 4 header sets if provided [src/config/parameter.py:1012-1021]()
- Falls back to `USERAGENT` constant [src/custom/internal.py:48]()
- Sets 9 API parameters from fingerprint data [src/config/parameter.py:1025-1039]():
  - `pc_libra_divert`, `browser_language`, `browser_platform`
  - `browser_name`, `browser_version`
  - `engine_name`, `engine_version`
  - `os_name`, `os_version`
- Reinitializes `ABogus` signature generator with new User-Agent and platform [src/config/parameter.py:1040-1045]()

**TikTok Browser Info** [src/config/parameter.py:1047-1078]()
- Updates User-Agent for 3 header sets if provided [src/config/parameter.py:1052-1060]()
- Sets 10 API parameters from fingerprint data [src/config/parameter.py:1061-1078]():
  - `app_language`, `browser_language`, `browser_name`
  - `browser_platform`, `browser_version`
  - `language`, `os`
  - `priority_region`, `region`, `tz_name`
  - `webcast_language`, `device_id`

**Runtime Updates** [src/config/parameter.py:983-993]()
- `set_browser_info()` accepts new browser info dicts
- Merges with existing info using `merge_browser_info()` [src/config/parameter.py:977-981]()
- Applies updates via `__set_browser_info()` methods

**Sources:** [src/config/parameter.py:177-186](), [src/config/parameter.py:983-993](), [src/config/parameter.py:1007-1078]()

---

## Settings Persistence

The Parameter class provides methods to export current configuration state and restore it from saved data.

### Configuration Export

**Export Method** [src/config/parameter.py:811-844]()
- `get_settings_data()` returns dictionary of all configurable parameters
- Converts `SimpleNamespace` URL objects to dicts via `vars()`
- Converts `Path` objects to strings via `str(path.resolve())`
- Concatenates list values with spaces (e.g., `name_format`, `run_command`)

**Exported Parameters:**
```python
{
    "accounts_urls": [...],           # List of account URL configs
    "accounts_urls_tiktok": [...],    # TikTok account URLs
    "mix_urls": [...],                # Mix/collection URLs
    "mix_urls_tiktok": [...],         # TikTok mix URLs
    "owner_url": {...},               # Owner account URL
    "owner_url_tiktok": None,         # TikTok owner URL
    "root": "path/to/storage",        # Storage root path
    "folder_name": "Download",        # Download folder name
    "name_format": "create_time type nickname desc",
    "desc_length": 64,                # Description truncation
    "name_length": 128,               # Filename length limit
    "date_format": "%Y-%m-%d %H:%M:%S",
    "split": "-",                     # Name component separator
    "folder_mode": False,             # Organize by account
    "music": False,                   # Download music
    "truncate": 50,                   # Console display truncation
    "storage_format": "XLSX",         # CSV/XLSX/SQLite
    "cookie": {...} or "...",         # Douyin cookies
    "cookie_tiktok": {...} or "...",  # TikTok cookies
    "dynamic_cover": False,           # Download dynamic covers
    "static_cover": False,            # Download static covers
    "proxy": "http://...",            # Douyin proxy
    "proxy_tiktok": "http://...",     # TikTok proxy
    "twc_tiktok": "...",              # TikTok TWC parameter
    "download": True,                 # Enable downloads
    "max_size": 0,                    # Max file size (0=unlimited)
    "chunk": 2097152,                 # Download chunk size (bytes)
    "max_retry": 5,                   # Download retry limit
    "max_pages": 99999,               # Pagination limit
    "run_command": "...",             # Post-download command
    "ffmpeg": "/path/to/ffmpeg"       # FFmpeg path
}
```

**Sources:** [src/config/parameter.py:811-844]()

---

## Folder and Cache Management

The Parameter class initializes essential directories during setup.

**Folder Initialization** [src/config/parameter.py:1003-1005]()
- `__generate_folders()` called during initialization [src/config/parameter.py:203]()
- Calls `compatible()` method (compatibility handling)
- Creates `Cache` directory at `PROJECT_ROOT/Cache` [src/config/parameter.py:106]()
- Uses `mkdir(exist_ok=True)` to avoid errors if exists

**Cache Directory:**
- Defined as: `self.cache = PROJECT_ROOT.joinpath("Cache")` [src/config/parameter.py:106]()
- `PROJECT_ROOT` from [src/custom/internal.py:3]() points to `Volume/` directory
- Used by other components for temporary data storage

**Sources:** [src/config/parameter.py:105-106](), [src/config/parameter.py:203](), [src/config/parameter.py:1003-1005](), [src/custom/internal.py:3-4]()

---

## Default Constants and Static Values

The configuration system relies on constants defined in the `src/custom/` module for default values and standard configurations.

**Project Constants** [src/custom/internal.py:3-16]()
- `PROJECT_ROOT`: Base storage directory (`Volume/`)
- `VERSION_MAJOR`, `VERSION_MINOR`, `VERSION_BETA`: Version info
- `PROJECT_NAME`: Application display name

**Network Constants** [src/custom/internal.py:41-42]()
- `RETRY`: 5 (default retry attempts)
- `TIMEOUT`: 10 (default timeout in seconds)

**Static Configuration** [src/custom/static.py:1-27]()
- `MAX_WORKERS`: 4 (concurrent download tasks)
- `SERVER_HOST`: "0.0.0.0" (server bind address)
- `SERVER_PORT`: 5555 (server port)
- `COOKIE_UPDATE_INTERVAL`: 900 seconds (15 minutes)
- `TEXT_REPLACEMENT`: Dict for illegal character replacement
- Color scheme constants: `MASTER`, `PROMPT`, `GENERAL`, `PROGRESS`, `ERROR`, `WARNING`, `INFO`, `DEBUG`

**Default Headers:**
- User-Agent from `USERAGENT` constant [src/custom/internal.py:48]()
- Referer URLs for Douyin and TikTok [src/custom/internal.py:52-53]()
- Pre-configured header templates for different request types [src/custom/internal.py:54-87]()

**Sources:** [src/custom/internal.py:3-42](), [src/custom/internal.py:48-87](), [src/custom/static.py:1-27]()

---

# Page: Dual-Platform Architecture

# Dual-Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)
- [src/interface/template.py](src/interface/template.py)

</details>



This document describes how DouK-Downloader implements support for both Douyin (抖音) and TikTok platforms using a symmetric architecture with platform-specific adapters. The system maintains separate but parallel implementations that share common interfaces while accommodating platform-specific requirements.

For information about the configuration system that manages platform settings, see [Configuration System](#2.2). For details about authentication tokens and request signing, see [Authentication and Token Management](#3).

## Overview

DouK-Downloader implements a dual-platform architecture that supports both Douyin and TikTok through:

- **Parallel Configuration**: Separate settings, cookies, proxies, and browser fingerprints for each platform
- **Symmetric API Classes**: Base `API` class for Douyin and `APITikTok` subclass with platform-specific overrides
- **Platform-Aware Components**: All major subsystems (downloader, extractor, interface) accept platform flags
- **Unified Interfaces**: Common method signatures with platform selection via boolean flags or separate implementations

The architecture enables users to operate either platform independently or both simultaneously, with runtime platform selection controlled by configuration flags.

```mermaid
graph TB
    subgraph "Configuration Layer"
        PARAM[Parameter Class]
        DOUYIN_CONFIG["Douyin Configuration<br/>cookie, proxy, browser_info"]
        TIKTOK_CONFIG["TikTok Configuration<br/>cookie_tiktok, proxy_tiktok, browser_info_tiktok"]
    end
    
    subgraph "API Layer"
        API_BASE[API Base Class<br/>domain: douyin.com<br/>ABogus encryption]
        API_TIKTOK[APITikTok Class<br/>domain: tiktok.com<br/>XBogus + XGnarly]
    end
    
    subgraph "Extraction Layer"
        EXTRACTOR[Extractor Class]
        EXTRACT_DY["__extract_batch()<br/>__extract_detail_info()<br/>__extract_account_info()"]
        EXTRACT_TK["__extract_batch_tiktok()<br/>__extract_detail_info_tiktok()<br/>__extract_account_info_tiktok()"]
    end
    
    subgraph "Download Layer"
        DOWNLOADER[Downloader Class]
        CLIENT_DY[client: AsyncClient<br/>headers: DATA_HEADERS]
        CLIENT_TK[client_tiktok: AsyncClient<br/>headers_tiktok: DATA_HEADERS_TIKTOK]
    end
    
    PARAM --> DOUYIN_CONFIG
    PARAM --> TIKTOK_CONFIG
    
    DOUYIN_CONFIG --> API_BASE
    TIKTOK_CONFIG --> API_TIKTOK
    
    API_BASE --> EXTRACT_DY
    API_TIKTOK --> EXTRACT_TK
    
    EXTRACT_DY --> EXTRACTOR
    EXTRACT_TK --> EXTRACTOR
    
    EXTRACTOR --> DOWNLOADER
    DOWNLOADER --> CLIENT_DY
    DOWNLOADER --> CLIENT_TK
```

**Sources:** [src/config/parameter.py:48-253](), [src/interface/template.py:27-592](), [src/extract/extractor.py:43-90](), [src/downloader/download.py:44-95]()

## Configuration Architecture

The `Parameter` class in `src/config/parameter.py` maintains parallel configuration structures for both platforms. Each platform has dedicated attributes for cookies, proxies, HTTP clients, headers, and browser fingerprints.

### Platform-Specific Configuration Attributes

| Configuration Category | Douyin Attribute | TikTok Attribute |
|------------------------|------------------|------------------|
| Cookie (dict) | `cookie_dict` | `cookie_dict_tiktok` |
| Cookie (string) | `cookie_str` | `cookie_str_tiktok` |
| Cookie State | `cookie_state` | `cookie_tiktok_state` |
| Proxy | `proxy` | `proxy_tiktok` |
| HTTP Client | `client` | `client_tiktok` |
| Request Headers | `headers` | `headers_tiktok` |
| Download Headers | `headers_download` | `headers_download_tiktok` |
| Params Headers | `headers_params` | `headers_params_tiktok` |
| Browser Info | `browser_info` | `browser_info_tiktok` |
| URL Lists | `accounts_urls`, `mix_urls` | `accounts_urls_tiktok`, `mix_urls_tiktok` |
| Platform Enable Flag | `douyin_platform` | `tiktok_platform` |

The platform enable flags (`douyin_platform`, `tiktok_platform`) control whether each platform's functionality is active. When a platform is disabled, its update routines are skipped and warnings are logged about potential functionality limitations.

**Sources:** [src/config/parameter.py:65-211](), [src/config/settings.py:21-121]()

### Configuration Initialization Flow

```mermaid
flowchart TD
    INIT["Parameter.__init__()"]
    
    INIT --> CHECK_COOKIE["__check_cookie(cookie)"]
    INIT --> CHECK_COOKIE_TK["__check_cookie_tiktok(cookie_tiktok)"]
    
    CHECK_COOKIE --> COOKIE_STATE["cookie_state = __check_cookie_state()"]
    CHECK_COOKIE_TK --> COOKIE_STATE_TK["cookie_tiktok_state = __check_cookie_state(True)"]
    
    INIT --> PROXY_CHECK["__check_proxy(proxy, 'https://www.douyin.com')"]
    INIT --> PROXY_CHECK_TK["__check_proxy_tiktok(proxy_tiktok)"]
    
    PROXY_CHECK --> CREATE_CLIENT["client = create_client(timeout, proxy)"]
    PROXY_CHECK_TK --> CREATE_CLIENT_TK["client_tiktok = create_client(timeout, proxy_tiktok)"]
    
    INIT --> BROWSER_INFO["__set_browser_info(browser_info)"]
    INIT --> BROWSER_INFO_TK["__set_browser_info_tiktok(browser_info_tiktok)"]
    
    BROWSER_INFO --> API_PARAMS["API.params['browser_language'] = ..."]
    BROWSER_INFO_TK --> API_PARAMS_TK["APITikTok.params['browser_language'] = ..."]
```

**Sources:** [src/config/parameter.py:65-211](), [src/config/parameter.py:276-307](), [src/config/parameter.py:438-498](), [src/config/parameter.py:1016-1087]()

## API Layer Architecture

The API layer implements platform support through inheritance. The base `API` class provides Douyin functionality, while `APITikTok` extends it with TikTok-specific overrides.

### API Class Structure

```mermaid
classDiagram
    class API {
        +domain: str = "https://www.douyin.com/"
        +params: dict
        +client: AsyncClient
        +headers: dict
        +ab: ABogus
        +__init__(params, cookie, proxy)
        +generate_params() dict
        +run(referer, single_page, ...) list
        +request_data(url, params, method) dict
        +deal_url_params(params, method) str
    }
    
    class APITikTok {
        +domain: str = "https://www.tiktok.com/"
        +params: dict
        +client: AsyncClient
        +headers: dict
        +xb: XBogus
        +xg: XGnarly
        +__init__(params, cookie, proxy)
        +request_data(url, params, encryption=8) dict
        +deal_url_params(params, number=8) str
    }
    
    API <|-- APITikTok
```

**Sources:** [src/interface/template.py:27-493](), [src/interface/template.py:495-592]()

### Platform-Specific Domains and Parameters

The API classes define platform-specific base domains and default parameters:

**Douyin (API class):**
- Domain: `https://www.douyin.com/`
- Parameters: `device_platform="webapp"`, `aid="6383"`, `channel="channel_pc_web"`
- Encryption: ABogus signature appended via `a_bogus` parameter

**TikTok (APITikTok class):**
- Domain: `https://www.tiktok.com/`
- Parameters: `device_platform="web_pc"`, `aid="1988"`, `channel="tiktok_web"`
- Encryption: XBogus and XGnarly signatures appended via `X-Bogus` and `X-Gnarly` parameters

**Sources:** [src/interface/template.py:28-63](), [src/interface/template.py:496-530]()

### API Client and Headers Initialization

The `APITikTok` constructor overrides the parent class to use TikTok-specific clients and headers:

```python
# APITikTok.__init__ overrides
self.xb = params.xb          # XBogus encoder
self.xg = params.xg          # XGnarly encoder
self.headers = params.headers_tiktok.copy()
self.client = params.client_tiktok
```

This ensures that all requests made through `APITikTok` instances use the correct HTTP client (with TikTok proxy settings), headers (with TikTok User-Agent and cookies), and encryption utilities.

**Sources:** [src/interface/template.py:532-546]()

### Request Signing Differences

The `deal_url_params()` method implements platform-specific URL parameter signing:

**Douyin Implementation (`API.deal_url_params`):**
```python
def deal_url_params(self, params: dict, method="GET") -> str:
    if params:
        params = urlencode(params, quote_via=quote)
        params += f"&a_bogus={self.ab.get_value(params, method)}"
        return params
    return ""
```

**TikTok Implementation (`APITikTok.deal_url_params`):**
```python
def deal_url_params(self, params: dict, number=8) -> str:
    if params:
        params = urlencode(params, quote_via=quote)
        xb = self.xb.get_x_bogus(params, number, self.headers.get("User-Agent"))
        xg = self.xg.generate(params, user_agent=self.headers.get("User-Agent"))
        params += f"&X-Bogus={xb}&X-Gnarly={xg}"
        return params
    return ""
```

Douyin uses a single `a_bogus` parameter generated by the `ABogus` class, while TikTok requires both `X-Bogus` (from `XBogus`) and `X-Gnarly` (from `XGnarly`) parameters.

**Sources:** [src/interface/template.py:424-437](), [src/interface/template.py:572-591](), [src/config/parameter.py:117-119]()

## Data Extraction Architecture

The `Extractor` class uses parallel extraction methods to handle platform-specific JSON response structures. Each extraction step has both Douyin and TikTok implementations.

### Extraction Method Pairs

```mermaid
graph LR
    subgraph "Douyin Methods"
        BATCH["__extract_batch()"]
        DETAIL["__extract_detail_info()"]
        ACCOUNT["__extract_account_info()"]
        VIDEO["__extract_video_info()"]
        IMAGE["__extract_image_info()"]
        STATS["__extract_statistics()"]
        TAGS["__extract_tags()"]
        COVER["__extract_cover()"]
    end
    
    subgraph "TikTok Methods"
        BATCH_TK["__extract_batch_tiktok()"]
        DETAIL_TK["__extract_detail_info_tiktok()"]
        ACCOUNT_TK["__extract_account_info_tiktok()"]
        VIDEO_TK["__extract_video_info_tiktok()"]
        IMAGE_TK["__extract_image_info_tiktok()"]
        STATS_TK["__extract_statistics_tiktok()"]
        TAGS_TK["__extract_tags_tiktok()"]
        COVER_TK["__extract_cover_tiktok()"]
    end
    
    BATCH -.parallel.-> BATCH_TK
    DETAIL -.parallel.-> DETAIL_TK
    ACCOUNT -.parallel.-> ACCOUNT_TK
    VIDEO -.parallel.-> VIDEO_TK
    IMAGE -.parallel.-> IMAGE_TK
    STATS -.parallel.-> STATS_TK
    TAGS -.parallel.-> TAGS_TK
    COVER -.parallel.-> COVER_TK
```

**Sources:** [src/extract/extractor.py:219-249](), [src/extract/extractor.py:305-367](), [src/extract/extractor.py:789-835]()

### Platform-Specific Data Paths

The extractor uses different attribute chains to access data in platform-specific JSON structures:

| Data Element | Douyin Path | TikTok Path |
|--------------|-------------|-------------|
| Work ID | `aweme_id` | `id` |
| Description | `desc` | `desc` |
| Create Time | `create_time` | `createTime` |
| Author UID | `author.uid` | `author.id` |
| Author sec_uid | `author.sec_uid` | `author.secUid` |
| Author Nickname | `author.nickname` | `author.nickname` |
| Author UniqueID | `author.unique_id` | `author.uniqueId` |
| Video URL | `video.bit_rate[*].play_addr.url_list[VIDEO_INDEX]` | `video.bitrateInfo[*].PlayAddr.UrlList[VIDEO_TIKTOK_INDEX]` |
| Image URLs | `images[*].url_list[IMAGE_INDEX]` | `imagePost.images[*].imageURL.urlList[IMAGE_TIKTOK_INDEX]` |
| Statistics | `statistics.digg_count` | `stats.diggCount` |
| Music Author | `music.author` | `music.authorName` |
| Music URL | `music.play_url.url_list[MUSIC_INDEX]` | `music.playUrl` |
| Cover (Dynamic) | `video.dynamic_cover.url_list[*]` | `video.dynamicCover` |
| Cover (Static) | `video.cover.url_list[*]` | `video.cover` |

These path differences necessitate separate extraction methods. The `extract_params` and `extract_params_tiktok` class attributes define these mappings.

**Sources:** [src/extract/extractor.py:61-74](), [src/extract/extractor.py:305-367](), [src/extract/extractor.py:566-653]()

### Platform Classification Flow

The extraction system routes data through platform-specific methods based on the `tiktok` boolean flag:

```mermaid
flowchart TD
    RUN["Extractor.run(data, recorder, type_, tiktok)"]
    
    RUN --> CHECK_TYPE{"type_ == 'batch' ?"}
    CHECK_TYPE -->|Yes| BATCH["__batch(data, recorder, tiktok, ...)"]
    CHECK_TYPE -->|No| OTHER["Other type handlers"]
    
    BATCH --> CLASSIFY["__platform_classify_detail(data, container, tiktok)"]
    
    CLASSIFY --> CHECK_PLATFORM{"tiktok == True ?"}
    
    CHECK_PLATFORM -->|Yes| LOOP_TK["Loop through data items"]
    CHECK_PLATFORM -->|No| LOOP_DY["Loop through data items"]
    
    LOOP_TK --> EXTRACT_TK["__extract_batch_tiktok(container, item)"]
    LOOP_DY --> EXTRACT_DY["__extract_batch(container, item)"]
    
    EXTRACT_TK --> DETAIL_TK["__extract_detail_info_tiktok()"]
    EXTRACT_TK --> ACCOUNT_TK["__extract_account_info_tiktok()"]
    EXTRACT_TK --> MUSIC_TK["__extract_music(tiktok=True)"]
    
    EXTRACT_DY --> DETAIL_DY["__extract_detail_info()"]
    EXTRACT_DY --> ACCOUNT_DY["__extract_account_info()"]
    EXTRACT_DY --> MUSIC_DY["__extract_music(tiktok=False)"]
```

**Sources:** [src/extract/extractor.py:152-162](), [src/extract/extractor.py:164-202](), [src/extract/extractor.py:969-990]()

### Statistics Key Mapping

Statistics are stored with different key names on each platform. The extractor maintains mapping tuples and uses enumeration to translate between them:

```python
statistics_keys = (
    "digg_count",      # Douyin keys
    "comment_count",
    "collect_count",
    "share_count",
    "play_count",
)

statistics_keys_tiktok = (
    "diggCount",       # TikTok keys
    "commentCount",
    "collectCount",
    "shareCount",
    "playCount",
)
```

The TikTok extraction method uses `enumerate()` to map TikTok keys to normalized Douyin keys:

```python
def __extract_statistics_tiktok(self, item: dict, data: SimpleNamespace):
    data = self.safe_extract(data, "stats")
    for i, j in enumerate(self.statistics_keys_tiktok):
        item[self.statistics_keys[i]] = self.safe_extract(data, j, -1)
```

This ensures that all extracted data uses consistent key names regardless of source platform.

**Sources:** [src/extract/extractor.py:44-57](), [src/extract/extractor.py:747-767]()

## Download System Integration

The `Downloader` class maintains separate HTTP clients and headers for each platform, selecting the appropriate ones based on runtime flags.

### Platform-Aware Download Configuration

The downloader initializes with both platform configurations:

```python
def __init__(self, params: "Parameter", server_mode: bool = False):
    self.client: "AsyncClient" = params.client
    self.client_tiktok: "AsyncClient" = params.client_tiktok
    self.headers = params.headers_download
    self.headers_tiktok = params.headers_download_tiktok
    self.proxy = params.proxy
    self.proxy_tiktok = params.proxy_tiktok
```

The `run()` method accepts a `tiktok` flag that propagates through all download operations:

```python
async def run(self, data, type_: str, tiktok=False, **kwargs):
    match type_:
        case "batch":
            await self.run_batch(data, tiktok, **kwargs)
        case "detail":
            await self.run_general(data, tiktok, **kwargs)
        case "live":
            await self.run_live(data, tiktok, **kwargs)
```

**Sources:** [src/downloader/download.py:56-95](), [src/downloader/download.py:150-171]()

### Client and Header Selection

The `request_file()` method uses the `tiktok` flag to select the appropriate client and headers:

```python
async def request_file(self, url, temp, actual, show, id_, suffix, 
                       count, progress, headers=None, tiktok=False, ...):
    async with semaphore or self.semaphore:
        client = self.client_tiktok if tiktok else self.client
        headers = self.__adapter_headers(headers, tiktok)
        # ... download logic
```

The `__adapter_headers()` method implements the selection logic:

```python
def __adapter_headers(self, headers: dict, tiktok: bool) -> dict:
    return (headers or self.headers_tiktok if tiktok else self.headers).copy()
```

This pattern ensures downloads use the correct proxy, User-Agent, cookies, and other platform-specific settings.

**Sources:** [src/downloader/download.py:583-684](), [src/downloader/download.py:738-745]()

### Live Stream Platform Routing

Live stream downloads route FFmpeg commands through platform-specific proxies:

```python
def __download_live(self, commands: list, tiktok: bool):
    self.ffmpeg.download(
        commands,
        self.proxy_tiktok if tiktok else self.proxy,
        self.headers["User-Agent"],
    )
```

**Sources:** [src/downloader/download.py:280-289]()

## Parameter Update System

The `Parameter` class implements parallel update routines that refresh authentication tokens and cookies for each enabled platform.

### Online Parameter Update Flow

```mermaid
flowchart TD
    UPDATE["update_params()"]
    
    UPDATE --> CHECK_DY{"douyin_platform == True ?"}
    UPDATE --> CHECK_TK{"tiktok_platform == True ?"}
    
    CHECK_DY -->|Yes| HAS_COOKIE_DY{"Has Douyin cookie ?"}
    CHECK_DY -->|No| SKIP_DY["Skip Douyin updates"]
    
    HAS_COOKIE_DY -->|Yes| GET_MS_DY["__get_token_params()"]
    HAS_COOKIE_DY -->|No| WARN_DY["Log warning"]
    
    GET_MS_DY --> GET_TW_DY["__get_tt_wid_params()"]
    GET_TW_DY --> SET_PARAMS_DY["API.params['msToken'] = ..."]
    SET_PARAMS_DY --> UPDATE_COOKIE_DY["__update_cookie(params, headers, ...)"]
    
    CHECK_TK -->|Yes| HAS_COOKIE_TK{"Has TikTok cookie ?"}
    CHECK_TK -->|No| SKIP_TK["Skip TikTok updates"]
    
    HAS_COOKIE_TK -->|Yes| GET_MS_TK["__get_token_params_tiktok()"]
    HAS_COOKIE_TK -->|No| WARN_TK["Log warning"]
    
    GET_MS_TK --> GET_TW_TK["__get_tt_wid_params_tiktok()"]
    GET_TW_TK --> SET_PARAMS_TK["APITikTok.params['msToken'] = ..."]
    SET_PARAMS_TK --> UPDATE_COOKIE_TK["__update_cookie(params, headers_tiktok, ...)"]
```

**Sources:** [src/config/parameter.py:561-627](), [src/config/parameter.py:732-803]()

### Platform-Specific Token Generation

Token generation methods are duplicated for each platform with different endpoints and parameters:

**Douyin Token Generation:**
```python
async def __get_token_params(self) -> dict:
    if d := await MsToken.get_real_ms_token(
        self.logger,
        self.headers_params,
        proxy=self.proxy,
    ):
        return d
    # Fallback to local cookie value
```

**TikTok Token Generation:**
```python
async def __get_token_params_tiktok(self) -> dict:
    if m := (self.cookie_dict_tiktok.get(MsTokenTikTok.NAME)
             or self.get_cookie_value(self.cookie_str_tiktok, MsTokenTikTok.NAME)):
        return {MsTokenTikTok.NAME: m}
    self.logger.warning("TikTok cookie 缺少 msToken 键值对")
    return {}
```

Similarly, `TtWid` generation is split into `__get_tt_wid_params()` and `__get_tt_wid_params_tiktok()`.

**Sources:** [src/config/parameter.py:732-803](), [src/config/parameter.py:334-362]()

## Platform Comparison Summary

The following table summarizes the key architectural differences between platform implementations:

| Aspect | Douyin | TikTok |
|--------|--------|--------|
| **Base Class** | `API` | `APITikTok` (extends `API`) |
| **Domain** | `douyin.com` | `tiktok.com` |
| **App ID** | `6383` | `1988` |
| **Device Platform** | `webapp` | `web_pc` |
| **Encryption** | `ABogus` → `a_bogus` param | `XBogus` → `X-Bogus` param<br/>`XGnarly` → `X-Gnarly` param |
| **MsToken Class** | `MsToken` | `MsTokenTikTok` |
| **TtWid Class** | `TtWid` | `TtWidTikTok` |
| **JSON Field Naming** | `snake_case` (e.g., `digg_count`) | `camelCase` (e.g., `diggCount`) |
| **Image Path** | `images[*].url_list[*]` | `imagePost.images[*].imageURL.urlList[*]` |
| **Video Path** | `video.bit_rate[*].play_addr.url_list[*]` | `video.bitrateInfo[*].PlayAddr.UrlList[*]` |
| **Statistics Path** | `statistics.*` | `stats.*` |
| **Music URL Path** | `music.play_url.url_list[*]` | `music.playUrl` |
| **Work ID Field** | `aweme_id` | `id` |
| **Timestamp Field** | `create_time` (seconds) | `createTime` (seconds) |
| **Config Suffix** | Base attribute names | `_tiktok` suffix |

**Sources:** [src/interface/template.py:27-592](), [src/extract/extractor.py:44-74](), [src/config/parameter.py:126-195]()

## Platform Enable Flags

The system provides global on/off switches for each platform via configuration:

```python
# In Parameter.__init__
self.douyin_platform = self.check_bool_true(douyin_platform)
self.tiktok_platform = self.check_bool_true(tiktok_platform)
```

When a platform is disabled, its parameter update routines are skipped:

```python
async def update_params(self) -> None:
    if self.douyin_platform:
        # Update Douyin parameters
    if self.tiktok_platform:
        # Update TikTok parameters
```

This allows users to disable platforms they don't use, reducing unnecessary network requests and potential errors from missing credentials.

**Sources:** [src/config/parameter.py:179-184](), [src/config/parameter.py:561-627](), [src/config/settings.py:91-92]()

## Browser Fingerprint Separation

Each platform maintains separate browser fingerprint information that feeds into API parameters:

**Douyin Browser Info:**
- Sets `API.params` values: `pc_libra_divert`, `browser_language`, `browser_platform`, `browser_name`, `browser_version`, `engine_name`, `engine_version`, `os_name`, `os_version`
- Updates `ABogus` instance with User-Agent and platform

**TikTok Browser Info:**
- Sets `APITikTok.params` values: `app_language`, `browser_language`, `browser_name`, `browser_platform`, `browser_version`, `language`, `os`, `priority_region`, `region`, `tz_name`, `webcast_language`, `device_id`
- No direct encryption object updates (uses separate XBogus/XGnarly instances)

```python
def __set_browser_info(self, info: dict[str, str]) -> None:
    if ua := info.get("User-Agent"):
        for i in (self.headers, self.headers_download, 
                  self.headers_params, self.headers_qrcode):
            i["User-Agent"] = ua
    for i in ("pc_libra_divert", "browser_language", ...):
        if v := info.get(i):
            API.params[i] = v
    self.ab = ABogus(ua, info.get("browser_platform"))

def __set_browser_info_tiktok(self, info: dict) -> None:
    if ua := info.get("User-Agent"):
        for i in (self.headers_tiktok, self.headers_download_tiktok, 
                  self.headers_params_tiktok):
            i["User-Agent"] = ua
    for i in ("app_language", "browser_language", ...):
        if v := info.get(i):
            APITikTok.params[i] = v
```

**Sources:** [src/config/parameter.py:1016-1087](), [src/config/settings.py:93-120]()

---

# Page: Authentication and Token Management

# Authentication and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/encrypt/device_id.py](src/encrypt/device_id.py)
- [src/encrypt/msToken.py](src/encrypt/msToken.py)
- [src/encrypt/ttWid.py](src/encrypt/ttWid.py)
- [src/encrypt/webID.py](src/encrypt/webID.py)
- [src/interface/template.py](src/interface/template.py)

</details>



This page documents the authentication and token management mechanisms used in TikTokDownloader to interact with TikTok and Douyin APIs. The system consists of cookie management, automatic token generation, periodic token refresh, and request signing components that work together to maintain authenticated sessions.

## Overview

TikTokDownloader implements a multi-layered authentication system for accessing Douyin and TikTok APIs. The system coordinates cookie management, token generation, periodic refresh (every 900 seconds), and cryptographic request signing across platform-specific implementations.

**Authentication System Architecture**

```mermaid
flowchart TB
    subgraph "Configuration Layer"
        SettingsJSON["settings.json"]
        CookieStr["cookie / cookie_tiktok"]
        BrowserInfo["browser_info / browser_info_tiktok"]
    end
    
    subgraph "Parameter Class (src/config/parameter.py)"
        ParamInit["Parameter.__init__()"]
        CookieDict["self.cookie_dict<br/>self.cookie_dict_tiktok"]
        Headers["self.headers<br/>self.headers_tiktok"]
        ABogusObj["self.ab: ABogus"]
        XBogusObj["self.xb: XBogus"]
        XGnarlyObj["self.xg: XGnarly"]
    end
    
    subgraph "Token Generation (src/encrypt/)"
        MsTokenCls["MsToken.get_real_ms_token()"]
        TtWidCls["TtWid.get_tt_wid()"]
        MsTokenTikTokCls["MsTokenTikTok"]
        TtWidTikTokCls["TtWidTikTok"]
    end
    
    subgraph "API Base Classes (src/interface/template.py)"
        APICls["API.deal_url_params()<br/>Douyin"]
        APITikTokCls["APITikTok.deal_url_params()<br/>TikTok"]
        APICls2["API.request_data()"]
        APITikTokCls2["APITikTok.request_data()"]
    end
    
    subgraph "Periodic Refresh"
        UpdateParams["Parameter.update_params()"]
        UpdateParamsOffline["Parameter.update_params_offline()"]
    end
    
    SettingsJSON --> ParamInit
    CookieStr --> CookieDict
    BrowserInfo --> ABogusObj
    
    ParamInit --> ABogusObj
    ParamInit --> XBogusObj
    ParamInit --> XGnarlyObj
    
    CookieDict --> UpdateParams
    UpdateParams --> MsTokenCls
    UpdateParams --> TtWidCls
    UpdateParams --> MsTokenTikTokCls
    UpdateParams --> TtWidTikTokCls
    
    MsTokenCls --> Headers
    TtWidCls --> Headers
    
    Headers --> APICls
    Headers --> APITikTokCls
    ABogusObj --> APICls
    XBogusObj --> APITikTokCls
    XGnarlyObj --> APITikTokCls
    
    APICls --> APICls2
    APITikTokCls --> APITikTokCls2
```

Sources: [src/config/parameter.py:48-249](), [src/interface/template.py:27-63](), [src/interface/template.py:495-530](), [src/encrypt/msToken.py:22-26](), [src/encrypt/ttWid.py:17-23]()

## Authentication Components

The authentication system consists of four primary layers implemented across multiple modules:

| Layer | Code Entity | Location | Purpose |
|-------|-------------|----------|---------|
| **Cookie Management** | `Parameter.__check_cookie()` | [src/config/parameter.py:276-283]() | Parse and validate cookie strings/dicts |
| **Token Generation** | `Parameter.update_params()` | [src/config/parameter.py:561-627]() | Generate msToken and ttwid tokens |
| **Request Signing** | `API.deal_url_params()` | [src/interface/template.py:424-437]() | Append a_bogus signature (Douyin) |
| **Request Signing** | `APITikTok.deal_url_params()` | [src/interface/template.py:572-591]() | Append X-Bogus and X-Gnarly (TikTok) |
| **Header Management** | `Parameter.set_headers_cookie()` | [src/config/parameter.py:696-712]() | Update HTTP headers with cookies |

Sources: [src/config/parameter.py:48-712](), [src/interface/template.py:27-591]()

## Cookie Management

The `Cookie` class provides multiple methods for obtaining and managing authentication cookies. Cookie updates trigger a full application restart cycle to refresh all authentication components.

### Cookie Acquisition Methods

TikTokDownloader supports four methods for obtaining cookies:

| Method | Function | Description | Platform |
|--------|----------|-------------|----------|
| **Clipboard** | `TikTokDownloader.write_cookie()` | Read cookie string from clipboard | Douyin |
| **Browser** | `TikTokDownloader.browser_cookie()` | Extract cookie from browser storage | Douyin |
| **Clipboard** | `TikTokDownloader.write_cookie_tiktok()` | Read cookie string from clipboard | TikTok |
| **Browser** | `TikTokDownloader.browser_cookie_tiktok()` | Extract cookie from browser storage | TikTok |

Sources: [src/application/TikTokDownloader.py:326-462](), [src/module/cookie.py](), [src/tools/browser.py]()

### Cookie Class Implementation

**Cookie Processing Flow**

```mermaid
flowchart LR
    subgraph "Input Sources"
        Clipboard["Clipboard Content"]
        Browser["Browser Storage<br/>(Chrome/Edge/Firefox)"]
    end
    
    subgraph "Cookie Module"
        CookieRun["Cookie.run()"]
        CookieExtract["Cookie.extract()"]
        CheckState["Cookie.__check_state()"]
        SaveCookie["Cookie.save_cookie()"]
    end
    
    subgraph "Validation"
        ParseStr["Parse Cookie String"]
        CheckSession["Check sessionid_ss"]
        FormatDict["Format as Dictionary"]
    end
    
    subgraph "Storage"
        SettingsJSON["settings.json<br/>(cookie/cookie_tiktok)"]
    end
    
    subgraph "Application Restart"
        RestartCycle["TikTokDownloader.check_settings()"]
        ParamClose["Parameter.close_client()"]
        ParamNew["new Parameter instance"]
        ThreadRestart["Restart Background Thread"]
    end
    
    Clipboard --> CookieRun
    Browser --> CookieRun
    CookieRun --> CookieExtract
    CookieExtract --> ParseStr
    ParseStr --> CheckSession
    CheckSession --> CheckState
    CheckState --> FormatDict
    FormatDict --> SaveCookie
    SaveCookie --> SettingsJSON
    
    SettingsJSON --> RestartCycle
    RestartCycle --> ParamClose
    ParamClose --> ParamNew
    ParamNew --> ThreadRestart
```

Sources: [src/module/cookie.py](), [src/application/TikTokDownloader.py:387-406](), [src/config/settings.py]()

### Cookie Validation in Parameter Class

The `Parameter` class handles cookie validation and storage through dual-format support:

**Cookie Processing Methods:**

| Method | Location | Input Type | Output |
|--------|----------|------------|--------|
| `Parameter.__check_cookie()` | [src/config/parameter.py:276-283]() | `dict` or `str` | `tuple[dict, str]` |
| `Parameter.__check_cookie_tiktok()` | [src/config/parameter.py:266-274]() | `dict` or `str` | `tuple[dict, str]` |
| `Parameter.__check_cookie_state()` | [src/config/parameter.py:1121-1130]() | Returns `bool` | Login validation |

Cookies are stored in dual format:
- **Dictionary format**: `self.cookie_dict` / `self.cookie_dict_tiktok` - For programmatic access
- **String format**: `self.cookie_str` / `self.cookie_str_tiktok` - For HTTP headers

The initialization at [src/config/parameter.py:147-152]() processes both formats and validates login state.

Sources: [src/config/parameter.py:147-152](), [src/config/parameter.py:266-283](), [src/config/parameter.py:1121-1130]()

## Token Generation

TikTokDownloader generates multiple security tokens required by TikTok and Douyin APIs. All tokens are refreshed automatically every 900 seconds by a background thread.

### Token Types and Generation

| Token | Class | API Endpoint | Platform | Purpose |
|-------|-------|--------------|----------|---------|
| `msToken` | `MsToken` | `https://mssdk.bytedance.com/web/common` | Douyin | Session tracking token |
| `msToken` | `MsTokenTikTok` | `https://mssdk-ttp2.tiktokw.us/web/report` | TikTok | Session tracking token |
| `ttwid` | `TtWid` | `https://ttwid.bytedance.com/ttwid/union/register/` | Douyin | Device fingerprint |
| `ttwid` | `TtWidTikTok` | `https://www.tiktok.com/ttwid/check/` | TikTok | Device fingerprint |
| `web_id` | `WebId` | `https://mcs.zijieapi.com/webid` | Douyin | Web client identifier |
| `device_id` | `DeviceId` | `https://www.tiktok.com/explore` | TikTok | Device identifier (19 digits) |

Sources: [src/encrypt/msToken.py:22-26](), [src/encrypt/msToken.py:147-149](), [src/encrypt/ttWid.py:18-23](), [src/encrypt/ttWid.py:56-69](), [src/encrypt/webID.py:15-18](), [src/encrypt/device_id.py:13-16]()

### MsToken Generation

The `MsToken` class provides multiple generation strategies with platform-specific implementations:

**MsToken Class Methods:**

| Method | Location | HTTP Request | Response Extraction |
|--------|----------|--------------|---------------------|
| `get_fake_ms_token()` | [src/encrypt/msToken.py:80-87]() | None | Random 156-char string |
| `get_real_ms_token()` | [src/encrypt/msToken.py:110-126]() | POST to `mssdk.bytedance.com` | Extract from `Set-Cookie` |
| `get_long_ms_token()` | [src/encrypt/msToken.py:128-143]() | POST with predefined TOKEN | Extract from `Set-Cookie` |

**Implementation Details:**

```python
# Class constants at [src/encrypt/msToken.py:23-26]()
NAME = "msToken"
API = "https://mssdk.bytedance.com/web/common"
DATA = {"magic": 538969122, "version": 1, "dataType": 8, ...}
TOKEN = "9cguMjz4GIfQV50B_D49quM-cEyIvWMwWi0gj1bf-4YprIjt29Z..."
```

The `MsTokenTikTok` subclass uses different endpoints:
- API: `https://mssdk-ttp2.tiktokw.us/web/report` ([src/encrypt/msToken.py:148]())
- Adds X-Bogus signature to requests at [src/encrypt/msToken.py:220-226]()

Both implementations call the internal method `MsToken._get_ms_token()` at [src/encrypt/msToken.py:89-108]() which uses `TtWid.extract()` to parse the `Set-Cookie` header.

Sources: [src/encrypt/msToken.py:22-143](), [src/encrypt/msToken.py:146-233]()

### TtWid Generation

The `TtWid` token is extracted from the `Set-Cookie` header after making a POST request to ByteDance's registration endpoint:

**TtWid Extraction Process**

```mermaid
flowchart LR
    subgraph "Request"
        PostData["POST Data<br/>(region, aid, service)"]
        Headers["HTTP Headers"]
        API["ByteDance API"]
    end
    
    subgraph "Response Processing"
        SetCookie["Set-Cookie Header"]
        SimpleCookie["http.cookies.SimpleCookie"]
        Extract["TtWid.extract()"]
    end
    
    subgraph "Result"
        TtWidDict["{'ttwid': 'value'}"]
    end
    
    PostData --> API
    Headers --> API
    API --> SetCookie
    SetCookie --> SimpleCookie
    SimpleCookie --> Extract
    Extract --> TtWidDict
```

Sources: [src/encrypt/ttWid.py:25-54]()

The extraction method `TtWid.extract()` at [src/encrypt/ttWid.py:44-53]() uses Python's `http.cookies.SimpleCookie` to parse the `Set-Cookie` header and retrieve the `ttwid` value.

**Platform Differences:**

| Platform | API URL | Request Data |
|----------|---------|--------------|
| Douyin | `https://ttwid.bytedance.com/ttwid/union/register/` | `aid=1768, region=cn, service=www.ixigua.com` |
| TikTok | `https://www.tiktok.com/ttwid/check/` | `aid=1988, service=www.tiktok.com` |

Sources: [src/encrypt/ttWid.py:17-94]()

### WebID and DeviceID Generation

**WebId Generation** (Douyin only):

The `WebId` class generates a unique web client identifier by sending user-agent and referer information to the ByteDance API:

```python
# Request payload includes:
{
    "app_id": 6383,
    "url": "https://www.douyin.com/",
    "user_agent": "{User-Agent}",
    "referer": "https://www.douyin.com/",
    "user_unique_id": ""
}
```

The API returns a `web_id` field in JSON format at [src/encrypt/webID.py:20-44]().

**DeviceId Generation** (TikTok only):

The `DeviceId` class extracts a 19-digit device identifier from TikTok's HTML response using regex pattern matching:

```python
DEVICE_ID = compile(r'"wid":"(\d{19})"')
```

The method `DeviceId.get_device_id()` at [src/encrypt/device_id.py:18-38]() fetches `https://www.tiktok.com/explore` and extracts both the device ID and cookies from the response.

Sources: [src/encrypt/webID.py:15-45](), [src/encrypt/device_id.py:13-39]()

## Request Signing

TikTokDownloader implements platform-specific signature algorithms to bypass anti-bot protections. These signatures are appended to API request URLs as query parameters.

### Signature Algorithms Overview

| Algorithm | Class | Parameter | Platform | Implementation |
|-----------|-------|-----------|----------|----------------|
| a_bogus | `ABogus` | `a_bogus` | Douyin | SM3 hash + RC4 encryption |
| X-Bogus | `XBogus` / `XBogusTikTok` | `X-Bogus` | TikTok | MD5 hash + XOR operations |

Sources: [src/encrypt/aBogus.py](), [src/encrypt/xBogus.py]()

### ABogus Signature (Douyin)

The `ABogus` class implements a multi-stage cryptographic algorithm to generate the `a_bogus` parameter:

**ABogus Generation Pipeline**

```mermaid
flowchart TB
    subgraph "Input Data"
        URLParams["URL Query Parameters"]
        Method["HTTP Method<br/>(GET/POST)"]
        UserAgent["User-Agent String"]
        Platform["Platform Info<br/>(Windows/Mac/Linux)"]
    end
    
    subgraph "Stage 1: Data Processing"
        ParseParams["ABogus.generate_params_code()<br/>Parse URL parameters"]
        ParseMethod["ABogus.generate_method_code()<br/>Convert method to array"]
        ParseUA["ABogus.generate_ua_code()<br/>Convert UA to char codes"]
        BrowserInfo["ABogus.generate_browser_info()<br/>Browser fingerprint"]
    end
    
    subgraph "Stage 2: Cryptographic Operations"
        SM3Hash["ABogus.sm3_to_array()<br/>SM3 cryptographic hash"]
        ArrayOps["Array transformations<br/>(list_1, list_2, list_3, list_4)"]
        Compression["ABogus.compress()<br/>Data compression"]
    end
    
    subgraph "Stage 3: Encryption"
        RC4Key["Generate RC4 Key"]
        RC4Encrypt["ABogus.rc4_encrypt()<br/>RC4 stream cipher"]
        Base64["Base64-like encoding"]
    end
    
    subgraph "Output"
        ABogusValue["a_bogus parameter<br/>(~160 characters)"]
    end
    
    URLParams --> ParseParams
    Method --> ParseMethod
    UserAgent --> ParseUA
    Platform --> BrowserInfo
    
    ParseParams --> SM3Hash
    ParseMethod --> SM3Hash
    ParseUA --> SM3Hash
    BrowserInfo --> SM3Hash
    
    SM3Hash --> ArrayOps
    ArrayOps --> Compression
    Compression --> RC4Key
    RC4Key --> RC4Encrypt
    RC4Encrypt --> Base64
    Base64 --> ABogusValue
```

Sources: [src/encrypt/aBogus.py:18-618]()

**Key Methods:**

- `ABogus.get_value()` at [src/encrypt/aBogus.py:597-618](): Main entry point that orchestrates the entire process
- `ABogus.sm3_to_array()` at [src/encrypt/aBogus.py:530-536](): Applies SM3 cryptographic hash (using `gmssl` library)
- `ABogus.rc4_encrypt()` at [src/encrypt/aBogus.py:580-595](): Implements RC4 stream cipher encryption
- `ABogus.generate_browser_info()` at [src/encrypt/aBogus.py:553-578](): Creates browser fingerprint string

**Algorithm Characteristics:**

- Uses SM3 (Chinese cryptographic hash standard) via `gmssl` library
- Implements custom RC4 encryption with key derivation
- Generates ~160 character output string
- Includes timestamp and random number components for uniqueness

Sources: [src/encrypt/aBogus.py:18-618]()

### XBogus and XGnarly Signatures (TikTok)

TikTok requests require two signature parameters appended by `APITikTok.deal_url_params()`:

**Signature Integration in APITikTok:**

```python
# From [src/interface/template.py:572-591]()
def deal_url_params(self, params: dict, number=8, **kwargs) -> str:
    if params:
        params = urlencode(params, quote_via=quote)
        xb = self.xb.get_x_bogus(params, number, self.headers.get("User-Agent", USERAGENT))
        xg = self.xg.generate(params, user_agent=self.headers.get("User-Agent", USERAGENT))
        params += f"&X-Bogus={xb}&X-Gnarly={xg}"
        return params
    return ""
```

**Signature Classes:**

| Class | Attribute | Method Called | Result Parameter |
|-------|-----------|---------------|------------------|
| `XBogus` | `self.xb` | `get_x_bogus(params, number, ua)` | `X-Bogus` |
| `XGnarly` | `self.xg` | `generate(params, user_agent=ua)` | `X-Gnarly` |

Both signature objects are initialized in `Parameter.__init__()`:
```python
# From [src/config/parameter.py:117-119]()
self.ab = ABogus()
self.xb = XBogus()
self.xg = XGnarly()
```

The `APITikTok` class inherits from `API` and overrides `deal_url_params()` to use TikTok-specific signatures, while `API` uses only ABogus for Douyin requests at [src/interface/template.py:424-437]().

Sources: [src/interface/template.py:532-591](), [src/config/parameter.py:117-119]()

### Request Signing Integration

Signatures are appended to API request URLs in the `request_data()` method flow:

**API Request Processing Flow:**

```mermaid
flowchart TB
    subgraph "API Subclass Request"
        InterfaceCall["Interface calls<br/>AccountDetail/Search/etc"]
        RunMethod["API.run() or APITikTok.run()"]
        RequestData["API.request_data()<br/>APITikTok.request_data()"]
    end
    
    subgraph "Signature Generation"
        DealURLParams["API.deal_url_params()<br/>APITikTok.deal_url_params()"]
        ABogusCall["self.ab.get_value(params, method)"]
        XBogusCall["self.xb.get_x_bogus(params, number, ua)"]
        XGnarlyCall["self.xg.generate(params, user_agent=ua)"]
    end
    
    subgraph "HTTP Request Execution"
        SelectMethod{"Method?"}
        GetRequest["request_data_get()"]
        PostRequest["request_data_post()"]
        ClientRequest["self.client.get()<br/>self.client.post()"]
    end
    
    subgraph "Response"
        ReturnJSON["response.json()"]
    end
    
    InterfaceCall --> RunMethod
    RunMethod --> RequestData
    RequestData --> DealURLParams
    
    DealURLParams -->|"API (Douyin)"| ABogusCall
    DealURLParams -->|"APITikTok"| XBogusCall
    DealURLParams -->|"APITikTok"| XGnarlyCall
    
    ABogusCall --> SelectMethod
    XBogusCall --> SelectMethod
    XGnarlyCall --> SelectMethod
    
    SelectMethod -->|"GET"| GetRequest
    SelectMethod -->|"POST"| PostRequest
    
    GetRequest --> ClientRequest
    PostRequest --> ClientRequest
    ClientRequest --> ReturnJSON
```

Key implementation details:
- `API.request_data()` at [src/interface/template.py:241-297]() calls `deal_url_params()` before making requests
- `API.deal_url_params()` at [src/interface/template.py:424-437]() appends `a_bogus` for Douyin
- `APITikTok.deal_url_params()` at [src/interface/template.py:572-591]() appends `X-Bogus` and `X-Gnarly` for TikTok
- Both use `urlencode()` with `quote_via=quote` before signature generation

Sources: [src/interface/template.py:241-297](), [src/interface/template.py:424-437](), [src/interface/template.py:548-591]()

## Periodic Token Refresh

TikTokDownloader implements automatic token refresh to maintain valid sessions without user intervention. A background thread continuously regenerates tokens at fixed intervals.

### Background Thread Implementation

**Token Refresh Architecture**

```mermaid
flowchart TB
    subgraph "Application Startup"
        InitParam["Parameter initialization"]
        StartThread["TikTokDownloader.restart_cycle_task()"]
        CreateThread["Create Thread<br/>target=periodic_update_params"]
    end
    
    subgraph "Background Thread"
        ThreadLoop["Infinite Loop"]
        CheckEvent["Check event_cookie.is_set()"]
        UpdateParams["Parameter.update_params()"]
        Sleep900["sleep(900 seconds)"]
    end
    
    subgraph "Token Update"
        GenMsToken["MsToken.get_real_ms_token()"]
        GenTtWid["TtWid.get_tt_wid()"]
        UpdateHeaders["Update HTTP Headers"]
    end
    
    subgraph "Shutdown/Restart"
        EventSet["event_cookie.set()"]
        ThreadExit["Thread exits loop"]
        WaitThread["Main thread waits"]
        RestartThread["Restart with new Parameter"]
    end
    
    InitParam --> StartThread
    StartThread --> CreateThread
    CreateThread --> ThreadLoop
    
    ThreadLoop --> CheckEvent
    CheckEvent -->|Not set| UpdateParams
    CheckEvent -->|Is set| ThreadExit
    
    UpdateParams --> GenMsToken
    GenMsToken --> GenTtWid
    GenTtWid --> UpdateHeaders
    UpdateHeaders --> Sleep900
    Sleep900 --> ThreadLoop
    
    EventSet --> ThreadExit
    ThreadExit --> WaitThread
    WaitThread --> RestartThread
```

Sources: [src/application/TikTokDownloader.py:417-438](), [src/config/parameter.py]()

### Implementation Details

The background thread is managed by three key methods in `TikTokDownloader`:

**Thread Management Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `periodic_update_params()` | Runs the infinite refresh loop | [src/application/TikTokDownloader.py:417-425]() |
| `restart_cycle_task()` | Starts/restarts the background thread | [src/application/TikTokDownloader.py:427-438]() |
| `close()` | Signals thread to stop via event | [src/application/TikTokDownloader.py:440-445]() |

**Token Update Interval:**

```python
COOKIE_UPDATE_INTERVAL = 900  # seconds (15 minutes)
```

The refresh interval is defined in [src/custom/internal.py]() as 900 seconds (15 minutes).

**Thread Lifecycle:**

1. **Startup**: Thread created in `check_settings()` at [src/application/TikTokDownloader.py:400-402]()
2. **Runtime**: Continuously calls `Parameter.update_params()` every 900 seconds
3. **Restart**: On cookie/config changes, thread is signaled to stop via `event_cookie.set()`
4. **Shutdown**: Main thread waits for background thread to exit before cleanup

Sources: [src/application/TikTokDownloader.py:417-445](), [src/custom/internal.py]()

### Parameter Update Process

The `Parameter.update_params()` method at [src/config/parameter.py:561-627]() refreshes tokens for both platforms:

**Token Refresh Implementation:**

```python
# Douyin token refresh [src/config/parameter.py:562-589]()
async def update_params(self) -> None:
    if self.douyin_platform:
        if any((self.cookie_dict, self.cookie_str)):
            ms_token = await self.__get_token_params()
            tt_wid = await self.__get_tt_wid_params()
            API.params["msToken"] = ms_token.get(MsToken.NAME, "")
            await self.__update_cookie((ms_token, tt_wid), 
                                       (self.headers, self.headers_download),
                                       self.cookie_dict, self.cookie_str)
    
    # TikTok token refresh [src/config/parameter.py:594-627]()
    if self.tiktok_platform:
        if any((self.cookie_dict_tiktok, self.cookie_str_tiktok)):
            ms_token = await self.__get_token_params_tiktok()
            tt_wid = await self.__get_tt_wid_params_tiktok()
            APITikTok.params["msToken"] = ms_token.get(MsTokenTikTok.NAME, "")
            await self.__update_cookie((ms_token, tt_wid),
                                       (self.headers_tiktok, self.headers_download_tiktok),
                                       self.cookie_dict_tiktok, self.cookie_str_tiktok)
```

**Token Generation Methods Called:**

| Method | Location | API Called | Token Extracted |
|--------|----------|------------|-----------------|
| `__get_token_params()` | [src/config/parameter.py:732-768]() | `MsToken.get_real_ms_token()` | `msToken` |
| `__get_tt_wid_params()` | [src/config/parameter.py:334-342]() | `TtWid.get_tt_wid()` | `ttwid` |
| `__get_token_params_tiktok()` | [src/config/parameter.py:770-803]() | Uses existing cookie value | `msToken` |
| `__get_tt_wid_params_tiktok()` | [src/config/parameter.py:344-362]() | `TtWidTikTok.get_tt_wid()` | `ttwid` |

The `__update_cookie()` method at [src/config/parameter.py:680-694]() merges new tokens into headers and updates the `Cookie` header string.

Sources: [src/config/parameter.py:561-627](), [src/config/parameter.py:680-768]()

## Complete Authentication Flow

The following sequence diagram shows the complete authentication flow from initial cookie acquisition through ongoing token refresh:

**End-to-End Authentication Sequence**

```mermaid
sequenceDiagram
    participant User
    participant TikTokDownloader
    participant Cookie
    participant Settings
    participant Parameter
    participant BgThread as "Background Thread"
    participant TokenGen as "Token Generators"
    participant API
    
    User->>TikTokDownloader: Start application
    TikTokDownloader->>User: Show cookie acquisition menu
    
    alt Clipboard Method
        User->>Cookie: Paste cookie string
    else Browser Method
        User->>Cookie: Select browser
        Cookie->>Cookie: Extract from browser storage
    end
    
    Cookie->>Cookie: extract() & validate
    Cookie->>Cookie: Check sessionid_ss for login state
    Cookie->>Settings: save_cookie()
    Settings->>Settings: Write to settings.json
    
    Cookie->>TikTokDownloader: Cookie acquisition complete
    TikTokDownloader->>TikTokDownloader: check_settings(restart=True)
    TikTokDownloader->>Parameter: Create Parameter instance
    
    Parameter->>Settings: Read configuration
    Parameter->>Cookie: Read cookie dictionary
    Parameter->>TokenGen: Initial token generation
    
    TokenGen->>TokenGen: MsToken.get_real_ms_token()
    TokenGen->>TokenGen: TtWid.get_tt_wid()
    TokenGen->>TokenGen: WebId.get_web_id() (Douyin)
    TokenGen->>TokenGen: DeviceId.get_device_id() (TikTok)
    TokenGen-->>Parameter: All tokens generated
    
    Parameter->>Parameter: set_headers_cookie()
    Parameter-->>TikTokDownloader: Parameter ready
    
    TikTokDownloader->>BgThread: restart_cycle_task()
    BgThread->>BgThread: Start periodic_update_params()
    
    loop Every 900 seconds
        BgThread->>Parameter: update_params()
        Parameter->>TokenGen: Refresh msToken & ttwid
        TokenGen-->>Parameter: New tokens
        Parameter->>Parameter: Update headers
    end
    
    User->>TikTokDownloader: Request content download
    TikTokDownloader->>API: Make authenticated request
    Note over API: Request includes:<br/>- Cookie header<br/>- msToken, ttwid params<br/>- a_bogus/X-Bogus signature
    API-->>TikTokDownloader: Content data
    TikTokDownloader-->>User: Downloaded content
```

Sources: [src/application/TikTokDownloader.py:326-462](), [src/module/cookie.py](), [src/config/parameter.py](), [src/config/settings.py]()

## Authentication Dependencies

The authentication system requires several external libraries:

| Library | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `gmssl` | >=3.2.2 | SM3 cryptographic hashing | ABogus signature generation |
| `httpx[socks]` | >=0.28.1 | Async HTTP client with proxy support | All token generation requests |
| `qrcode` | >=8.0 | QR code generation | QR code login (experimental) |
| `browser-cookie3` | >=0.19.1 | Browser cookie extraction | Browser cookie acquisition method |

Sources: [requirements.txt](), [src/encrypt/aBogus.py](), [src/tools/browser.py](), [src/module/register.py]()

## Configuration Storage

Authentication credentials and tokens are stored across multiple locations:

| Data Type | Storage Location | Access Method | Persistence |
|-----------|------------------|---------------|-------------|
| **Cookie** | `settings.json` | `Settings.read()` / `Settings.update()` | Permanent until updated |
| **Cookie (runtime)** | `Parameter.cookie_dict` / `cookie_str` | Direct attribute access | Session lifetime |
| **msToken** | `API.params["msToken"]` | Class attribute dict | Updated every 900s |
| **msToken (TikTok)** | `APITikTok.params["msToken"]` | Class attribute dict | Updated every 900s |
| **ttwid** | `Parameter.headers["Cookie"]` | Merged into Cookie header | Updated every 900s |
| **Browser Info** | `settings.json` `browser_info` / `browser_info_tiktok` | Loaded at [src/config/parameter.py:186-195]() | Permanent |
| **ABogus/XBogus** | `Parameter.ab` / `xb` / `xg` | Object instances | Session lifetime |

**Settings.json Structure:**

```json
{
  "cookie": "sessionid_ss=...; ttwid=...; msToken=...",
  "cookie_tiktok": "sessionid_ss=...; msToken=...",
  "browser_info": {
    "User-Agent": "Mozilla/5.0...",
    "browser_platform": "Win32",
    "browser_name": "Chrome",
    "browser_version": "139.0.0.0"
  },
  "browser_info_tiktok": {...}
}
```

Default configuration defined at [src/config/settings.py:21-121]().

Sources: [src/config/settings.py:19-176](), [src/config/parameter.py:111-195](), [src/interface/template.py:31-63](), [src/interface/template.py:499-530]()

## Conclusion

TikTokDownloader's authentication system implements a sophisticated approach to handle the complex security requirements of TikTok and Douyin APIs. By managing cookies, generating security tokens, and signing requests, the system enables reliable access to content while navigating the platforms' anti-bot measures.

The modularity of the authentication system allows for supporting both platforms (TikTok and Douyin) with platform-specific implementations of the same core concepts.

---

# Page: Cookie Management

# Cookie Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/TikTokDownloader.py](src/application/TikTokDownloader.py)
- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/interface/template.py](src/interface/template.py)

</details>



## Purpose and Scope

This document describes the cookie acquisition, storage, validation, and update mechanisms used to authenticate with Douyin and TikTok platforms. Cookie management is a critical component of the authentication system that enables API access and content downloads.

For information about token generation (MsToken, TtWid, WebId, DeviceId), see [Token Generation](#3.2). For details on request signing with ABogus and XBogus, see [Request Signing](#3.3). For the overall authentication architecture, see [Authentication and Token Management](#3).

---

## Cookie Acquisition Architecture

The system supports multiple methods for acquiring authentication cookies, with separate handling for Douyin and TikTok platforms.

### Cookie Acquisition Flow

```mermaid
graph TB
    User["User Initiates Cookie Setup"]
    Menu["Main Menu<br/>TikTokDownloader.main_menu()"]
    
    User --> Menu
    
    subgraph "Douyin Cookie Methods"
        Clipboard1["Clipboard Input<br/>write_cookie()"]
        Browser1["Browser Extraction<br/>browser_cookie()"]
    end
    
    subgraph "TikTok Cookie Methods"
        Clipboard2["Clipboard Input<br/>write_cookie_tiktok()"]
        Browser2["Browser Extraction<br/>browser_cookie_tiktok()"]
    end
    
    Menu --> Clipboard1
    Menu --> Browser1
    Menu --> Clipboard2
    Menu --> Browser2
    
    Clipboard1 --> CookieClass["Cookie Class<br/>Cookie.run()"]
    Clipboard2 --> CookieClass
    
    Browser1 --> BrowserClass["Browser Class<br/>Browser.run()"]
    Browser2 --> BrowserClass
    
    CookieClass --> Extract["Cookie.extract()"]
    BrowserClass --> Extract
    
    Extract --> Validation["Cookie Validation<br/>Parameter.__check_cookie_state()"]
    
    Validation --> Storage["Storage Layer"]
    
    subgraph "Storage Layer"
        SettingsFile["settings.json<br/>cookie / cookie_tiktok"]
        ParamCookieDict["Parameter.cookie_dict<br/>Parameter.cookie_dict_tiktok"]
        ParamCookieStr["Parameter.cookie_str<br/>Parameter.cookie_str_tiktok"]
    end
    
    Storage --> SettingsFile
    Storage --> ParamCookieDict
    Storage --> ParamCookieStr
    
    ParamCookieDict --> HeaderUpdate["Header Update<br/>set_headers_cookie()"]
    ParamCookieStr --> HeaderUpdate
    
    HeaderUpdate --> APIReady["API Client Ready"]
```

**Sources:** [src/application/TikTokDownloader.py:326-346](), [src/application/TikTokDownloader.py:447-462](), [src/config/parameter.py:276-283]()

---

## Cookie Acquisition Methods

### Clipboard-Based Cookie Input

The `write_cookie()` and `write_cookie_tiktok()` methods provide a manual clipboard-based cookie acquisition workflow.

**Workflow:**
1. Display cookie acquisition tutorial URL
2. Prompt user to copy cookie content to clipboard
3. Read clipboard content via `Cookie.run(tiktok: bool)`
4. Extract and validate cookie data
5. Update settings and parameter state

```mermaid
sequenceDiagram
    participant U as User
    participant TD as TikTokDownloader
    participant C as Cookie
    participant S as Settings
    participant P as Parameter
    
    U->>TD: Select Cookie Input Option
    TD->>U: Display Tutorial URL
    TD->>U: Prompt for Clipboard Ready
    U->>U: Copy Cookie to Clipboard
    U->>TD: Press Enter
    TD->>C: run(tiktok=False/True)
    C->>C: Read Clipboard Content
    C->>C: extract(cookie_data, platform)
    C->>S: Update settings.json
    TD->>TD: check_settings()
    TD->>P: Initialize with New Cookie
    P->>P: __check_cookie()
    P->>P: __check_cookie_state()
    P->>P: set_headers_cookie()
```

**Key Methods:**
- `TikTokDownloader.write_cookie()` - Entry point for Douyin cookie input
- `TikTokDownloader.write_cookie_tiktok()` - Entry point for TikTok cookie input
- `TikTokDownloader.__write_cookie(tiktok: bool)` - Common implementation for both platforms

**Sources:** [src/application/TikTokDownloader.py:326-346]()

### Browser Cookie Extraction

The `browser_cookie()` and `browser_cookie_tiktok()` methods enable automatic cookie extraction from installed web browsers.

**Supported Browsers:**
- Chromium-based (Chrome, Edge, Brave, Opera)
- Firefox
- Safari (macOS only)

```mermaid
graph LR
    User["User Selection"]
    Browser["Browser Class"]
    
    subgraph "Browser Detection"
        Chromium["Chromium Reader<br/>Chrome/Edge/Brave/Opera"]
        Firefox["Firefox Reader"]
        Safari["Safari Reader<br/>macOS Only"]
    end
    
    User --> Browser
    Browser --> Chromium
    Browser --> Firefox
    Browser --> Safari
    
    Chromium --> Extract["Cookie Extraction"]
    Firefox --> Extract
    Safari --> Extract
    
    Extract --> CookieClass["Cookie.extract()"]
    CookieClass --> ParamUpdate["Parameter Update"]
```

**Browser Selection Flow:**
1. Present list of detected browsers
2. User selects browser or enters selection via run_command
3. Browser class extracts cookies from browser's storage
4. Cookies validated and stored

**Sources:** [src/application/TikTokDownloader.py:447-462](), [src/tools/__init__.py]() (Browser class implied)

### Cookie Data Format

Cookies can be stored in two formats within the `Parameter` class:

| Format | Attribute | Type | Example |
|--------|-----------|------|---------|
| Dictionary | `cookie_dict` | `dict` | `{"sessionid": "xxx", "msToken": "yyy"}` |
| String | `cookie_str` | `str` | `"sessionid=xxx; msToken=yyy"` |

**Format Detection Logic:**

```mermaid
graph TD
    Input["Cookie Input"]
    Check{"Type Check"}
    
    Input --> Check
    
    Check -->|isinstance dict| DictPath["cookie_dict = input<br/>cookie_str = ''"]
    Check -->|isinstance str| StrPath["cookie_dict = {}<br/>cookie_str = input"]
    Check -->|Other| ErrorPath["Log Warning<br/>Return ({}, '')"]
    
    DictPath --> Storage["Parameter Storage"]
    StrPath --> Storage
    ErrorPath --> Storage
```

The `Parameter.__check_cookie()` method handles format normalization:
- If input is `dict`: stores as `cookie_dict`, empty `cookie_str`
- If input is `str`: stores as `cookie_str`, empty `cookie_dict`
- If invalid: logs warning, returns empty values

**Sources:** [src/config/parameter.py:276-283]()

---

## Cookie Storage and State Management

### Settings File Storage

Cookies are persisted in the `settings.json` configuration file with dedicated fields for each platform:

| Field | Platform | Description |
|-------|----------|-------------|
| `cookie` | Douyin | Main Douyin cookie (dict or string) |
| `cookie_tiktok` | TikTok | Main TikTok cookie (dict or string) |

**Default Configuration:**

```mermaid
classDiagram
    class Settings {
        +Path path
        +dict default
        +read() dict
        +update(settings) None
        -__check(data) dict
    }
    
    class SettingsJSON {
        cookie: "" or dict
        cookie_tiktok: "" or dict
        browser_info: dict
        browser_info_tiktok: dict
    }
    
    Settings --> SettingsJSON : reads/writes
```

The `Settings` class manages the lifecycle:
1. **Read**: Load from `settings.json`, create default if missing
2. **Validate**: Check for missing parameters, auto-add defaults
3. **Update**: Write modified settings back to file with UTF-8 encoding

**Sources:** [src/config/settings.py:19-233](), [src/config/settings.py:75-76]()

### Runtime Cookie State

The `Parameter` class maintains multiple cookie-related state variables:

```mermaid
graph TB
    subgraph "Parameter Cookie State - Douyin"
        CD["cookie_dict: dict"]
        CS["cookie_str: str"]
        CST["cookie_state: bool"]
    end
    
    subgraph "Parameter Cookie State - TikTok"
        CDT["cookie_dict_tiktok: dict"]
        CST2["cookie_str_tiktok: str"]
        CSTT["cookie_tiktok_state: bool"]
    end
    
    subgraph "HTTP Headers"
        HD["headers['Cookie']"]
        HDD["headers_download['Cookie']"]
        HDT["headers_tiktok['Cookie']"]
        HDDT["headers_download_tiktok['Cookie']"]
    end
    
    CD --> HD
    CS --> HD
    CD --> HDD
    CS --> HDD
    
    CDT --> HDT
    CST2 --> HDT
    CDT --> HDDT
    CST2 --> HDDT
```

**Cookie State Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `cookie_dict` | `dict` | Douyin cookie as dictionary |
| `cookie_str` | `str` | Douyin cookie as string |
| `cookie_state` | `bool` | Validity flag for Douyin cookie |
| `cookie_dict_tiktok` | `dict` | TikTok cookie as dictionary |
| `cookie_str_tiktok` | `str` | TikTok cookie as string |
| `cookie_tiktok_state` | `bool` | Validity flag for TikTok cookie |

**Sources:** [src/config/parameter.py:147-155]()

### Cookie Validation

Cookie validity is determined by checking for a specific state key managed by the `Cookie` class:

```mermaid
graph TD
    Start["Cookie Validation Request"]
    Method["__check_cookie_state(tiktok=False)"]
    
    Start --> Method
    
    Method --> Platform{"Platform?"}
    
    Platform -->|Douyin| CheckD["Check cookie_dict<br/>for STATE_KEY"]
    Platform -->|TikTok| CheckT["Check cookie_dict_tiktok<br/>for STATE_KEY"]
    
    CheckD --> OrCheckD["OR Check cookie_str<br/>for STATE_KEY"]
    CheckT --> OrCheckT["OR Check cookie_str_tiktok<br/>for STATE_KEY"]
    
    OrCheckD --> ReturnD["Return bool"]
    OrCheckT --> ReturnT["Return bool"]
```

The validation logic:
```python
def __check_cookie_state(self, tiktok=False) -> bool:
    if tiktok:
        return (self.cookie_object.STATE_KEY in self.cookie_dict_tiktok) or \
               (self.cookie_object.STATE_KEY in self.cookie_str_tiktok)
    return (self.cookie_object.STATE_KEY in self.cookie_dict) or \
           (self.cookie_object.STATE_KEY in self.cookie_str)
```

**Sources:** [src/config/parameter.py:1148-1155]()

---

## Cookie Updates and Lifecycle

### Periodic Token Updates

The system runs a background thread that periodically refreshes authentication tokens derived from cookies:

```mermaid
sequenceDiagram
    participant Main as TikTokDownloader
    participant Thread as params_task Thread
    participant Param as Parameter
    participant MsToken as MsToken
    participant TtWid as TtWid
    
    Main->>Main: check_settings()
    Main->>Main: restart_cycle_task()
    Main->>Thread: Start Thread
    
    loop Every COOKIE_UPDATE_INTERVAL
        Thread->>Param: update_params()
        
        alt Douyin Platform Enabled
            Param->>MsToken: get_real_ms_token()
            MsToken-->>Param: New MsToken
            Param->>TtWid: get_tt_wid()
            TtWid-->>Param: New TtWid
            Param->>Param: __update_cookie()
            Param->>Param: Update headers
        end
        
        alt TikTok Platform Enabled
            Param->>MsToken: get_real_ms_token_tiktok()
            MsToken-->>Param: New MsToken
            Param->>TtWid: get_tt_wid_tiktok()
            TtWid-->>Param: New TtWid
            Param->>Param: __update_cookie()
            Param->>Param: Update headers
        end
        
        Thread->>Thread: Wait COOKIE_UPDATE_INTERVAL
    end
```

**Update Interval:**
- Defined by `COOKIE_UPDATE_INTERVAL` constant in `src/custom/__init__.py`
- Thread controlled by `Event` object (`event_cookie`)
- Lifecycle: Start → Periodic Update → Stop on shutdown

**Thread Management Methods:**

| Method | Purpose |
|--------|---------|
| `periodic_update_params()` | Thread target function, runs update loop |
| `restart_cycle_task(restart=True)` | Stop existing thread, start new one |
| `close()` | Set event to stop thread |

**Sources:** [src/application/TikTokDownloader.py:417-438](), [src/config/parameter.py:561-627]()

### Cookie Header Management

Cookies are propagated to HTTP request headers through dedicated methods:

```mermaid
graph TB
    CookieData["Cookie Data<br/>cookie_dict / cookie_str"]
    
    subgraph "Header Update Methods"
        SHC["set_headers_cookie()"]
        UDHD["__update_download_headers()"]
        UDHDT["__update_download_headers_tiktok()"]
    end
    
    CookieData --> SHC
    
    SHC --> ConvertDict["Convert dict to string<br/>cookie_dict_to_str()"]
    ConvertDict --> UpdateHeaders["Update Headers"]
    
    subgraph "Target Headers - Douyin"
        H1["headers['Cookie']"]
        H2["headers_download['Cookie']"]
    end
    
    subgraph "Target Headers - TikTok"
        H3["headers_tiktok['Cookie']"]
        H4["headers_download_tiktok['Cookie']"]
    end
    
    UpdateHeaders --> H1
    UpdateHeaders --> H2
    UpdateHeaders --> H3
    UpdateHeaders --> H4
    
    UDHD --> H2
    UDHDT --> H4
```

**Header Update Flow:**

1. **Initial Setup** (`set_headers_cookie()`):
   - Called during `Parameter` initialization
   - Converts `cookie_dict` to string format via `cookie_dict_to_str()`
   - Assigns cookie string to all relevant headers

2. **Download Headers** (platform-specific):
   - Douyin: Sets minimal cookies for downloads
   - TikTok: Extracts `tt_chain_token` if available

**Key Implementation:**

```python
def set_headers_cookie(self) -> None:
    if self.cookie_dict:
        cookie = cookie_dict_to_str(self.cookie_dict)
        self.headers["Cookie"] = cookie
        self.headers_download["Cookie"] = cookie
    elif self.cookie_str:
        self.headers["Cookie"] = self.cookie_str
        self.headers_download["Cookie"] = self.cookie_str
    # Similar logic for TikTok...
```

**Sources:** [src/config/parameter.py:696-731]()

---

## Cookie Update Pipeline

The complete cookie update process integrates token generation and header management:

```mermaid
graph TB
    Start["Application Startup"]
    
    Start --> CheckSettings["check_settings()"]
    CheckSettings --> InitParam["Initialize Parameter"]
    
    InitParam --> ParseCookie["__check_cookie()"]
    ParseCookie --> ValidateCookie["__check_cookie_state()"]
    ValidateCookie --> SetUifId["set_uif_id()"]
    
    SetUifId --> SetHeaders["set_headers_cookie()"]
    SetHeaders --> StartThread["restart_cycle_task()"]
    
    StartThread --> ThreadLoop["Background Thread Loop"]
    
    subgraph "Periodic Update (COOKIE_UPDATE_INTERVAL)"
        ThreadLoop --> UpdateParams["update_params()"]
        
        UpdateParams --> GetMsToken["__get_token_params()"]
        GetMsToken --> GetTtWid["__get_tt_wid_params()"]
        
        GetTtWid --> AddCookie["__add_cookie(parameters)"]
        
        AddCookie --> UpdateCookie["__update_cookie()"]
        UpdateCookie --> ConvertToStr["cookie_dict_to_str()"]
        ConvertToStr --> UpdateHeaders["Update All Headers"]
        
        UpdateHeaders --> Wait["Wait Interval"]
        Wait --> UpdateParams
    end
    
    Shutdown["Application Shutdown"]
    Shutdown --> StopThread["event_cookie.set()"]
    StopThread --> CloseClient["parameter.close_client()"]
```

**Update Methods:**

| Method | Parameters Generated | Platform |
|--------|---------------------|----------|
| `__get_token_params()` | `{MsToken.NAME: value}` | Douyin |
| `__get_tt_wid_params()` | `{TtWid.NAME: value}` | Douyin |
| `__get_token_params_tiktok()` | `{MsTokenTikTok.NAME: value}` | TikTok |
| `__get_tt_wid_params_tiktok()` | `{TtWidTikTok.NAME: value}` | TikTok |

**Cookie Merge Logic:**

The `__add_cookie()` method merges new tokens into existing cookies:
- For `dict` format: Uses dictionary union operator (`|=`)
- For `str` format: Concatenates with `"; "` separator
- Logs each parameter addition for debugging

**Sources:** [src/config/parameter.py:309-342](), [src/config/parameter.py:561-627](), [src/config/parameter.py:732-803]()

---

## Integration with Authentication Components

### Cookie and Token Relationship

```mermaid
graph TB
    subgraph "Cookie Layer"
        Cookie["Cookie String/Dict"]
        BaseTokens["Base Tokens<br/>sessionid, odin_tt"]
    end
    
    subgraph "Token Generation Layer"
        MsToken["MsToken<br/>MsToken.get_real_ms_token()"]
        TtWid["TtWid<br/>TtWid.get_tt_wid()"]
        WebId["WebId/DeviceId<br/>From browser_info"]
    end
    
    subgraph "Request Signing Layer"
        ABogus["ABogus<br/>Douyin Request Signing"]
        XBogus["XBogus<br/>TikTok Request Signing"]
    end
    
    subgraph "API Layer"
        APIClass["API / APITikTok<br/>HTTPX Clients"]
        Headers["HTTP Headers"]
    end
    
    Cookie --> MsToken
    Cookie --> TtWid
    Cookie --> WebId
    
    MsToken --> APIClass
    TtWid --> APIClass
    WebId --> APIClass
    
    Cookie --> Headers
    MsToken --> Headers
    TtWid --> Headers
    
    Headers --> ABogus
    Headers --> XBogus
    
    ABogus --> APIClass
    XBogus --> APIClass
```

**Authentication Flow:**

1. **Cookie Acquisition**: User provides base authentication cookie
2. **Token Generation**: System generates MsToken, TtWid from environment
3. **Cookie Merging**: New tokens merged into cookie dict/string
4. **Header Injection**: Complete cookie set to HTTP headers
5. **Request Signing**: ABogus/XBogus use headers for signature generation
6. **API Requests**: Signed headers sent with API calls

**Sources:** [src/config/parameter.py:561-627](), [src/interface/template.py:66-94]()

---

## Cookie Utility Functions

### Cookie String Parsing

The `Parameter.get_cookie_value()` static method extracts specific key-value pairs from cookie strings:

```mermaid
graph TD
    Input["Cookie String<br/>'name=John; age=30; city=NYC'"]
    
    Input --> Split["Split by ';'"]
    Split --> Parse["Parse Key-Value Pairs"]
    
    Parse --> Store["Store in Dict"]
    Store --> Lookup["Lookup by Key"]
    
    Lookup --> ReturnKey{"return_key?"}
    
    ReturnKey -->|True| KeyValue["Return 'key=value'"]
    ReturnKey -->|False| ValueOnly["Return 'value'"]
    
    Lookup --> NotFound["Key Not Found?"]
    NotFound --> EmptyStr["Return ''"]
```

**Usage Examples:**

```python
# Extract value only
value = Parameter.get_cookie_value("sessionid=abc; msToken=xyz", "sessionid")
# Returns: "abc"

# Extract key-value pair
pair = Parameter.get_cookie_value("sessionid=abc; msToken=xyz", "sessionid", return_key=True)
# Returns: "sessionid=abc"
```

**Sources:** [src/config/parameter.py:1157-1183]()

### Cookie Format Conversion

The `cookie_dict_to_str()` utility function converts dictionary cookies to string format:

```python
# Imported from src/tools/__init__.py
cookie_dict_to_str({"sessionid": "abc", "msToken": "xyz"})
# Returns: "sessionid=abc; msToken=xyz"
```

**Sources:** [src/config/parameter.py:36]() (import statement)

---

## Cookie State Checking

### State Key Validation

The `Cookie` class defines a `STATE_KEY` that determines cookie validity:

```mermaid
graph LR
    CookieObj["Cookie.STATE_KEY"]
    
    CheckDict["Check in cookie_dict"]
    CheckStr["Check in cookie_str"]
    
    CookieObj --> CheckDict
    CookieObj --> CheckStr
    
    CheckDict --> Result["cookie_state = True/False"]
    CheckStr --> Result
```

If `STATE_KEY` is present in either the dictionary or string representation, the cookie is considered valid.

**Validation Timing:**
- During `Parameter` initialization
- After cookie updates via clipboard or browser
- Before API operations (warnings logged if invalid)

**Warning Messages:**

When cookies are missing or invalid:
- Douyin: "配置文件 cookie 参数未设置，抖音平台功能可能无法正常使用"
- TikTok: "配置文件 cookie_tiktok 参数未设置，TikTok 平台功能可能无法正常使用"

**Sources:** [src/config/parameter.py:1148-1155](), [src/config/parameter.py:591-593](), [src/config/parameter.py:622-627]()

---

## Browser-Specific Cookie Handling

### Browser Information Integration

The `Parameter` class maintains browser metadata that influences cookie behavior:

| Parameter | Douyin | TikTok |
|-----------|--------|--------|
| Browser Info Object | `browser_info` | `browser_info_tiktok` |
| User-Agent | Propagated to headers | Propagated to headers |
| Platform Flags | `browser_platform` | `browser_platform` |
| WebId | Stored in `browser_info` | Stored as `device_id` |

**Browser Info Flow:**

```mermaid
sequenceDiagram
    participant S as Settings
    participant P as Parameter
    participant H as Headers
    participant API as API Class
    
    S->>P: browser_info / browser_info_tiktok
    P->>P: __set_browser_info()
    P->>H: Update User-Agent
    P->>API: Update API.params
    P->>API: Initialize ABogus/XBogus
    
    Note over P,API: User-Agent influences<br/>request signatures
```

**Browser Info Methods:**

| Method | Purpose |
|--------|---------|
| `__set_browser_info(info)` | Apply Douyin browser metadata |
| `__set_browser_info_tiktok(info)` | Apply TikTok browser metadata |
| `merge_browser_info(browser_info, new_info)` | Merge browser metadata updates |
| `set_browser_info(browser_info, browser_info_tiktok)` | Public setter for both platforms |

**Sources:** [src/config/parameter.py:186-195](), [src/config/parameter.py:1016-1088]()

---

## Error Handling and Recovery

### Cookie Validation Failures

When cookie validation fails, the system employs graceful degradation:

```mermaid
graph TD
    Start["API Operation Request"]
    
    Start --> CheckCookie["Check Cookie State"]
    
    CheckCookie --> Valid{"Valid?"}
    
    Valid -->|Yes| Proceed["Proceed with API Call"]
    Valid -->|No| LogWarn["Log Warning Message"]
    
    LogWarn --> Attempt["Attempt Operation Anyway"]
    
    Attempt --> APICall["API Request"]
    
    APICall --> Success{"Success?"}
    
    Success -->|Yes| Return["Return Data"]
    Success -->|No| Error["API Error<br/>Likely Auth Failure"]
    
    Error --> UserAction["User Must Re-acquire Cookie"]
```

**Error Scenarios:**

1. **Missing Cookie**: Warning logged, operations attempted with empty cookie
2. **Invalid Cookie Format**: Logs warning, returns empty cookie values
3. **Expired Cookie**: API calls fail, user must re-acquire via menu

**Sources:** [src/config/parameter.py:561-627]()

### Cookie Update Failures

If periodic token updates fail:

```python
async def __get_token_params(self) -> dict:
    if d := await MsToken.get_real_ms_token(...):
        self.logger.info(f"抖音 MsToken 请求值: {d[MsToken.NAME]}", False)
        return d
    else:
        # Fallback to existing cookie value
        ms_token = self.cookie_dict.get(MsToken.NAME) or \
                   self.get_cookie_value(self.cookie_str, MsToken.NAME)
        self.logger.info(f"抖音 MsToken 本地值: {ms_token}", False)
        return {MsToken.NAME: ms_token}
```

The system falls back to existing cookie values rather than failing completely.

**Sources:** [src/config/parameter.py:732-768]()

---

## Summary Table

### Cookie Management Components

| Component | File | Key Classes/Functions | Purpose |
|-----------|------|----------------------|---------|
| Cookie Input | `src/application/TikTokDownloader.py` | `write_cookie()`, `write_cookie_tiktok()` | Clipboard-based cookie acquisition |
| Browser Extraction | `src/application/TikTokDownloader.py` | `browser_cookie()`, `browser_cookie_tiktok()` | Automatic browser cookie reading |
| Cookie Validation | `src/config/parameter.py` | `__check_cookie()`, `__check_cookie_state()` | Format checking and validity verification |
| Cookie Storage | `src/config/settings.py` | `Settings.read()`, `Settings.update()` | Persistent storage in settings.json |
| Cookie Updates | `src/config/parameter.py` | `update_params()`, `periodic_update_params()` | Token refresh and header updates |
| Header Management | `src/config/parameter.py` | `set_headers_cookie()`, `__update_cookie()` | HTTP header injection |
| Cookie Parsing | `src/config/parameter.py` | `get_cookie_value()` | String parsing utility |

**Sources:** [src/application/TikTokDownloader.py](), [src/config/parameter.py](), [src/config/settings.py]()

---

# Page: Token Generation

# Token Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/encrypt/device_id.py](src/encrypt/device_id.py)
- [src/encrypt/msToken.py](src/encrypt/msToken.py)
- [src/encrypt/ttWid.py](src/encrypt/ttWid.py)
- [src/encrypt/webID.py](src/encrypt/webID.py)
- [src/interface/template.py](src/interface/template.py)

</details>



## Purpose and Scope

This document explains the token generation mechanisms used to authenticate and maintain sessions with Douyin and TikTok APIs. Token generation is a prerequisite for all API requests and involves obtaining multiple authentication tokens required by each platform's anti-bot protection systems.

For cookie management and user authentication, see [Cookie Management](#3.1). For request signature generation (a_bogus/X-Bogus), see [Request Signing](#3.3).

---

## Token Types Overview

The system generates four distinct token types, with different requirements per platform:

| Token Type | Platform | Purpose | Lifespan | Generation Method |
|------------|----------|---------|----------|-------------------|
| `msToken` | Both | Session authentication | ~15 minutes | API request with encrypted payload |
| `ttwid` | Both | Device tracking identifier | Persistent | API request, extracted from Set-Cookie |
| `web_id` | Douyin only | Web client identifier | Persistent | API request, returned in JSON |
| `device_id` | TikTok only | Device identifier (wid) | Persistent | HTML page scraping with regex |

**Sources:** [src/encrypt/msToken.py:1-264](), [src/encrypt/ttWid.py:1-113](), [src/encrypt/webID.py:1-55](), [src/encrypt/device_id.py:1-78]()

---

## Platform-Specific Token Requirements

```mermaid
graph TB
    subgraph "Douyin Token Requirements"
        DY_msToken["msToken<br/>Session auth"]
        DY_ttwid["ttwid<br/>Device tracking"]
        DY_webid["web_id<br/>Web client ID"]
    end
    
    subgraph "TikTok Token Requirements"
        TK_msToken["msToken<br/>Session auth"]
        TK_ttwid["ttwid<br/>Device tracking"]
        TK_deviceid["device_id<br/>Device ID (wid)"]
    end
    
    subgraph "Shared Components"
        APIRequests["API Requests<br/>All endpoints"]
    end
    
    DY_msToken --> APIRequests
    DY_ttwid --> APIRequests
    DY_webid --> APIRequests
    
    TK_msToken --> APIRequests
    TK_ttwid --> APIRequests
    TK_deviceid --> APIRequests
    
    style DY_msToken fill:#f9f9f9
    style DY_ttwid fill:#f9f9f9
    style DY_webid fill:#f9f9f9
    style TK_msToken fill:#f9f9f9
    style TK_ttwid fill:#f9f9f9
    style TK_deviceid fill:#f9f9f9
```

**Sources:** [src/encrypt/msToken.py:22-145](), [src/encrypt/ttWid.py:17-93](), [src/encrypt/webID.py:15-44](), [src/encrypt/device_id.py:13-38]()

---

## Class Hierarchy and Module Organization

The token generation system uses a class-based architecture with platform-specific subclasses:

```mermaid
graph TB
    subgraph "msToken Module"
        MsToken["MsToken<br/>src/encrypt/msToken.py"]
        MsTokenTikTok["MsTokenTikTok<br/>extends MsToken"]
        MsToken --> MsTokenTikTok
    end
    
    subgraph "ttwid Module"
        TtWid["TtWid<br/>src/encrypt/ttWid.py"]
        TtWidTikTok["TtWidTikTok<br/>extends TtWid"]
        TtWid --> TtWidTikTok
    end
    
    subgraph "Douyin-Only Modules"
        WebId["WebId<br/>src/encrypt/webID.py"]
    end
    
    subgraph "TikTok-Only Modules"
        DeviceId["DeviceId<br/>src/encrypt/device_id.py"]
    end
    
    subgraph "Dependencies"
        XBogusTikTok["XBogusTikTok<br/>Request signing"]
        request_params["request_params<br/>HTTP client wrapper"]
    end
    
    MsTokenTikTok -.->|uses| XBogusTikTok
    MsToken -.->|uses| request_params
    TtWid -.->|uses| request_params
    WebId -.->|uses| request_params
    DeviceId -.->|uses| request_params
```

**Sources:** [src/encrypt/msToken.py:19-234](), [src/encrypt/ttWid.py:14-93](), [src/encrypt/webID.py:12-44](), [src/encrypt/device_id.py:13-55]()

---

## Douyin Token Generation

### msToken Generation for Douyin

The `MsToken` class provides three token generation strategies:

```mermaid
graph LR
    Input["Token Request"]
    
    subgraph "Generation Strategies"
        FakeToken["get_fake_ms_token()<br/>Random 156-char string"]
        RealToken["get_real_ms_token()<br/>API with empty/custom token"]
        LongToken["get_long_ms_token()<br/>API with predefined TOKEN"]
    end
    
    subgraph "API Request Flow"
        BuildPayload["Build DATA payload<br/>magic=538969122<br/>strData=encrypted"]
        AddTimestamp["Add tspFromClient<br/>int(time() * 1000)"]
        PostRequest["POST to<br/>mssdk.bytedance.com/web/common"]
        ExtractCookie["Extract from Set-Cookie<br/>TtWid.extract()"]
    end
    
    Input --> FakeToken
    Input --> RealToken
    Input --> LongToken
    
    RealToken --> BuildPayload
    LongToken --> BuildPayload
    BuildPayload --> AddTimestamp
    AddTimestamp --> PostRequest
    PostRequest --> ExtractCookie
    ExtractCookie --> Output["msToken dict"]
```

**Implementation Details:**

- **API Endpoint:** `https://mssdk.bytedance.com/web/common` [src/encrypt/msToken.py:25]()
- **Fake Token:** Generates random string from alphanumeric characters [src/encrypt/msToken.py:81-87]()
- **Real Token:** Posts encrypted payload with timestamp, extracts from response cookies [src/encrypt/msToken.py:90-109]()
- **Long Token:** Uses hardcoded TOKEN constant (`9cguMjz4GIfQV50B_D49quM...`) for stable sessions [src/encrypt/msToken.py:75-143]()

**Sources:** [src/encrypt/msToken.py:22-144]()

### ttwid Generation for Douyin

```mermaid
graph LR
    Request["get_tt_wid() call"]
    
    subgraph "Request Construction"
        BuildData["Build JSON DATA<br/>region=cn, aid=1768<br/>service=www.ixigua.com"]
        Headers["Add headers<br/>from Parameter"]
    end
    
    subgraph "API Interaction"
        PostAPI["POST to<br/>ttwid.bytedance.com/ttwid/union/register/"]
        ReceiveResponse["Receive response<br/>with Set-Cookie header"]
    end
    
    subgraph "Token Extraction"
        ParseCookie["Parse Set-Cookie<br/>SimpleCookie()"]
        ExtractTtwid["Extract 'ttwid' value"]
    end
    
    Request --> BuildData
    BuildData --> Headers
    Headers --> PostAPI
    PostAPI --> ReceiveResponse
    ReceiveResponse --> ParseCookie
    ParseCookie --> ExtractTtwid
    ExtractTtwid --> Output["ttwid dict"]
```

**Implementation Details:**

- **API Endpoint:** `https://ttwid.bytedance.com/ttwid/union/register/` [src/encrypt/ttWid.py:19]()
- **Request Data:** Fixed JSON with region="cn", aid=1768, service="www.ixigua.com" [src/encrypt/ttWid.py:20-23]()
- **Extraction:** Uses `http.cookies.SimpleCookie` to parse Set-Cookie header [src/encrypt/ttWid.py:44-53]()

**Sources:** [src/encrypt/ttWid.py:17-54]()

### web_id Generation for Douyin

```mermaid
graph LR
    Request["get_web_id() call"]
    
    subgraph "Request Construction"
        ExtractUA["Extract User-Agent<br/>from headers"]
        BuildJSON["Build JSON payload<br/>app_id=6383<br/>url=douyin.com<br/>user_agent"]
        AddParams["Add URL params<br/>aid=6383<br/>sdk_version=5.1.18_zip"]
    end
    
    subgraph "API Interaction"
        PostAPI["POST to<br/>mcs.zijieapi.com/webid"]
        ParseJSON["Parse JSON response"]
        ExtractWebID["Extract 'web_id' field"]
    end
    
    Request --> ExtractUA
    ExtractUA --> BuildJSON
    BuildJSON --> AddParams
    AddParams --> PostAPI
    PostAPI --> ParseJSON
    ParseJSON --> ExtractWebID
    ExtractWebID --> Output["web_id string"]
```

**Implementation Details:**

- **API Endpoint:** `https://mcs.zijieapi.com/webid` [src/encrypt/webID.py:17]()
- **URL Parameters:** aid=6383, sdk_version=5.1.18_zip, device_platform=web [src/encrypt/webID.py:18]()
- **POST Data:** JSON containing app_id, url, user_agent, referer [src/encrypt/webID.py:29-32]()
- **Response Format:** JSON with `web_id` field [src/encrypt/webID.py:43]()

**Sources:** [src/encrypt/webID.py:15-44]()

---

## TikTok Token Generation

### msToken Generation for TikTok

TikTok's msToken generation differs from Douyin by requiring X-Bogus signature:

```mermaid
graph TB
    Request["get_real_ms_token() call"]
    
    subgraph "Request Preparation"
        CheckToken{"token provided?"}
        BuildParams["params = {msToken: token}"]
        AddCookie["Add Cookie header<br/>msToken=token"]
        GenerateXBogus["Generate X-Bogus<br/>XBogusTikTok().get_x_bogus()"]
        AddXBogus["Add X-Bogus to params<br/>URL-encoded"]
    end
    
    subgraph "API Request"
        PostAPI["POST to<br/>mssdk-ttp2.tiktokw.us/web/report"]
        BuildData["DATA with magic=538969122<br/>different strData"]
        AddTimestamp["tspFromClient=timestamp"]
    end
    
    subgraph "Extraction"
        ExtractCookie["Extract from Set-Cookie<br/>TtWid.extract()"]
    end
    
    Request --> CheckToken
    CheckToken -->|Yes| BuildParams
    BuildParams --> AddCookie
    AddCookie --> GenerateXBogus
    GenerateXBogus --> AddXBogus
    AddXBogus --> PostAPI
    CheckToken -->|No| PostAPI
    PostAPI --> BuildData
    BuildData --> AddTimestamp
    AddTimestamp --> ExtractCookie
    ExtractCookie --> Output["msToken dict"]
```

**Key Differences from Douyin:**

1. **API Endpoint:** `https://mssdk-ttp2.tiktokw.us/web/report` [src/encrypt/msToken.py:148]()
2. **X-Bogus Required:** When token is provided, X-Bogus signature must be calculated [src/encrypt/msToken.py:221-226]()
3. **Cookie Header:** Token must be included in Cookie header for signing [src/encrypt/msToken.py:220]()
4. **Different DATA:** Different encrypted strData payload [src/encrypt/msToken.py:149-203]()

**Sources:** [src/encrypt/msToken.py:146-233]()

### ttwid Generation for TikTok

```mermaid
graph LR
    Request["get_tt_wid() call"]
    
    subgraph "Request Construction"
        BuildData["Build JSON DATA<br/>aid=1988<br/>service=www.tiktok.com<br/>union=False"]
        AddCookie["Add Cookie header<br/>existing cookie string"]
        SetContentType["Content-Type:<br/>application/x-www-form-urlencoded"]
    end
    
    subgraph "API Interaction"
        PostAPI["POST to<br/>www.tiktok.com/ttwid/check/"]
        ParseResponse["Parse Set-Cookie header"]
        ExtractTtwid["Extract 'ttwid' value"]
    end
    
    Request --> BuildData
    BuildData --> AddCookie
    AddCookie --> SetContentType
    SetContentType --> PostAPI
    PostAPI --> ParseResponse
    ParseResponse --> ExtractTtwid
    ExtractTtwid --> Output["ttwid dict"]
```

**Implementation Details:**

- **API Endpoint:** `https://www.tiktok.com/ttwid/check/` [src/encrypt/ttWid.py:57]()
- **Request Data:** JSON with aid=1988, service="www.tiktok.com", union=False [src/encrypt/ttWid.py:58-69]()
- **Cookie Parameter:** Accepts existing cookie string to maintain session [src/encrypt/ttWid.py:76-88]()
- **Content-Type:** Explicitly set to application/x-www-form-urlencoded [src/encrypt/ttWid.py:87]()

**Sources:** [src/encrypt/ttWid.py:56-93]()

### device_id Generation for TikTok

TikTok's device_id uses HTML scraping rather than API calls:

```mermaid
graph TB
    Request["get_device_id() call"]
    
    subgraph "HTTP Request"
        GetExplore["GET<br/>www.tiktok.com/explore"]
        ReceiveHTML["Receive HTML response"]
        ExtractCookies["Extract cookies from<br/>response.cookies"]
    end
    
    subgraph "Device ID Extraction"
        RegexSearch["Regex search in HTML<br/>pattern: '\"wid\":\"(\\d{19})\"'"]
        ExtractID["Extract 19-digit wid"]
    end
    
    subgraph "Cookie Processing"
        BuildCookieString["Build cookie string<br/>key=value; key=value"]
    end
    
    Request --> GetExplore
    GetExplore --> ReceiveHTML
    ReceiveHTML --> RegexSearch
    ReceiveHTML --> ExtractCookies
    RegexSearch --> ExtractID
    ExtractCookies --> BuildCookieString
    ExtractID --> Output["device_id, cookie tuple"]
    BuildCookieString --> Output
```

**Implementation Details:**

- **URL:** `https://www.tiktok.com/explore` [src/encrypt/device_id.py:15]()
- **Regex Pattern:** `r'"wid":"(\d{19})"'` - matches 19-digit device ID [src/encrypt/device_id.py:16]()
- **Return Value:** Tuple of (device_id, cookie_string) [src/encrypt/device_id.py:24-38]()
- **Batch Support:** `get_device_ids()` method for generating multiple IDs [src/encrypt/device_id.py:41-55]()

**Sources:** [src/encrypt/device_id.py:13-55]()

---

## Token Lifecycle and Refresh

### Periodic Token Refresh

The system implements automatic token refresh through a background thread mechanism:

```mermaid
graph TB
    subgraph "Application Lifecycle"
        Startup["Application __aenter__<br/>Initialization"]
        CreateParams["Create Parameter object<br/>Initial token generation"]
        StartThread["Start background thread<br/>__update_params()"]
    end
    
    subgraph "Background Refresh Loop"
        Sleep["sleep(900)<br/>15-minute interval"]
        CheckRunning{"self.running?"}
        GenerateMsToken["MsToken.get_real_ms_token()"]
        GenerateTtWid["TtWid.get_tt_wid()"]
        UpdateParams["Update Parameter.params"]
    end
    
    subgraph "Configuration Changes"
        CookieUpdate["Cookie update event"]
        ConfigChange["Settings change event"]
        TriggerRestart["Trigger restart cycle"]
        StopThread["Stop background thread"]
        RecreateParams["Recreate Parameter object"]
    end
    
    Startup --> CreateParams
    CreateParams --> StartThread
    StartThread --> Sleep
    Sleep --> CheckRunning
    CheckRunning -->|Yes| GenerateMsToken
    GenerateMsToken --> GenerateTtWid
    GenerateTtWid --> UpdateParams
    UpdateParams --> Sleep
    CheckRunning -->|No| Exit["Thread exits"]
    
    CookieUpdate --> TriggerRestart
    ConfigChange --> TriggerRestart
    TriggerRestart --> StopThread
    StopThread --> RecreateParams
    RecreateParams --> StartThread
```

**Refresh Interval:** 900 seconds (15 minutes) ensures tokens remain valid before expiration.

**Thread Safety:** The background thread checks `self.running` flag before each refresh cycle.

**Restart Triggers:** Cookie updates or configuration changes force immediate Parameter recreation and thread restart.

**Sources:** Based on Diagram 4 from high-level system overview

---

## Common Patterns and Utilities

### Async Request Pattern

All token generation methods follow a consistent async pattern:

```python
async def get_token(
    logger: Union[BaseLogger, LoggerManager, Logger],
    headers: dict,
    proxy: str = None,
    **kwargs,
) -> dict | None
```

**Parameters:**
- `logger`: Logging instance for error reporting and debugging
- `headers`: HTTP headers including User-Agent
- `proxy`: Optional proxy URL (required for TikTok from restricted regions)
- `**kwargs`: Additional parameters passed to `request_params()`

**Return Value:** Dictionary with token key-value pair, or `None` on failure

**Sources:** [src/encrypt/msToken.py:90-126](), [src/encrypt/ttWid.py:26-42](), [src/encrypt/webID.py:21-44]()

### Token Extraction Utility

The `TtWid.extract()` static method provides shared cookie extraction logic:

```python
@staticmethod
def extract(logger, headers, key: str) -> dict | None:
    if c := headers.get("Set-Cookie"):
        cookie_jar = cookies.SimpleCookie()
        cookie_jar.load(c)
        if v := cookie_jar.get(key):
            return {key: v.value}
    logger.error(f"获取 {key} 参数失败！")
```

This utility is reused by both `MsToken._get_ms_token()` and `TtWid.get_tt_wid()` for consistent cookie parsing.

**Sources:** [src/encrypt/ttWid.py:44-53](), [src/encrypt/msToken.py:107]()

---

## Error Handling and Logging

All token generation methods implement consistent error handling:

1. **Request Failures:** Return `None` when API request fails
2. **Extraction Failures:** Log error message using internationalized string (i18n)
3. **HTTP Errors:** Rely on `request_params()` for HTTP status code handling

**Example Error Messages:**
- `"获取 msToken 参数失败！"` (Failed to get msToken parameter)
- `"获取 ttwid 参数失败！"` (Failed to get ttwid parameter)
- `"获取 webid 参数失败！"` (Failed to get webid parameter)

**Sources:** [src/encrypt/msToken.py:108](), [src/encrypt/ttWid.py:42](), [src/encrypt/webID.py:44]()

---

## Usage Examples

### Testing Token Generation

Each module includes a standalone test function demonstrating usage:

**Douyin Tokens:**
```python
# src/encrypt/msToken.py:236-247
print("抖音", await MsToken.get_real_ms_token(Logger(), PARAMS_HEADERS, proxy=None))
print("抖音", await MsToken.get_long_ms_token(Logger(), PARAMS_HEADERS, proxy=None))

# src/encrypt/ttWid.py:96-99
print("抖音", await TtWid.get_tt_wid(Logger(), PARAMS_HEADERS, proxy=None))

# src/encrypt/webID.py:47-50
print(await WebId.get_web_id(Logger(), PARAMS_HEADERS, proxy=None))
```

**TikTok Tokens:**
```python
# src/encrypt/msToken.py:249-259
print("TikTok", await MsTokenTikTok.get_real_ms_token(
    Logger(), PARAMS_HEADERS_TIKTOK, proxy="http://127.0.0.1:10809"
))

# src/encrypt/ttWid.py:101-108
print("TikTok", await TtWidTikTok.get_tt_wid(
    Logger(), PARAMS_HEADERS_TIKTOK, cookie="ttwid=", proxy="http://localhost:10809"
))

# src/encrypt/device_id.py:58-67
print(await DeviceId.get_device_id(
    Logger(), PARAMS_HEADERS_TIKTOK, proxy="http://127.0.0.1:10809"
))
```

**Sources:** [src/encrypt/msToken.py:236-263](), [src/encrypt/ttWid.py:96-112](), [src/encrypt/webID.py:47-54](), [src/encrypt/device_id.py:58-77]()

---

# Page: Request Signing

# Request Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/interface/template.py](src/interface/template.py)
- [src/testers/logger.py](src/testers/logger.py)
- [src/testers/params.py](src/testers/params.py)

</details>



## Purpose and Scope

This document describes the request signing system used to authenticate API requests to Douyin and TikTok platforms. Request signing involves generating cryptographic signatures that are appended to API request URLs to verify request authenticity and prevent unauthorized access.

For information about cookie-based authentication, see [Cookie Management](#3.1). For token generation (MsToken, TtWid), see [Token Generation](#3.2). This page focuses specifically on the URL parameter signing mechanisms.

## Overview

The TikTokDownloader system implements platform-specific request signing algorithms that generate cryptographic signatures required by Douyin and TikTok APIs. These signatures are added as URL query parameters to every API request:

| Platform | Signature Parameters | Algorithm Classes | Purpose |
|----------|---------------------|-------------------|---------|
| Douyin | `a_bogus` | `ABogus` | Anti-bot signature verification |
| TikTok | `X-Bogus`, `X-Gnarly` | `XBogus`, `XGnarly` | Dual-layer signature verification |

The signing process occurs automatically before each API request, integrating seamlessly with the request pipeline described in [API Request System](#5.2).

## Signing Architecture

```mermaid
graph TB
    subgraph "Parameter Initialization"
        PARAM_INIT["Parameter.__init__"]
        AB_INIT["ABogus()"]
        XB_INIT["XBogus()"]
        XG_INIT["XGnarly()"]
    end
    
    subgraph "Browser Context"
        USER_AGENT["User-Agent String"]
        BROWSER_PLATFORM["Browser Platform<br/>Win32/MacIntel"]
        BROWSER_INFO["Browser Info Dict<br/>browser_info/browser_info_tiktok"]
    end
    
    subgraph "API Request Classes"
        API_CLASS["API class<br/>Douyin requests"]
        API_TIKTOK_CLASS["APITikTok class<br/>TikTok requests"]
    end
    
    subgraph "Signing Process"
        DEAL_PARAMS_DY["API.deal_url_params"]
        DEAL_PARAMS_TK["APITikTok.deal_url_params"]
        AB_GET_VALUE["ab.get_value(params, method)"]
        XB_GET_VALUE["xb.get_x_bogus(params, number, ua)"]
        XG_GENERATE["xg.generate(params, user_agent)"]
    end
    
    subgraph "Request Output"
        SIGNED_URL_DY["URL + a_bogus parameter"]
        SIGNED_URL_TK["URL + X-Bogus + X-Gnarly"]
    end
    
    PARAM_INIT --> AB_INIT
    PARAM_INIT --> XB_INIT
    PARAM_INIT --> XG_INIT
    
    BROWSER_INFO --> USER_AGENT
    BROWSER_INFO --> BROWSER_PLATFORM
    
    USER_AGENT --> AB_INIT
    BROWSER_PLATFORM --> AB_INIT
    USER_AGENT --> XB_GET_VALUE
    USER_AGENT --> XG_GENERATE
    
    AB_INIT --> API_CLASS
    XB_INIT --> API_TIKTOK_CLASS
    XG_INIT --> API_TIKTOK_CLASS
    
    API_CLASS --> DEAL_PARAMS_DY
    API_TIKTOK_CLASS --> DEAL_PARAMS_TK
    
    DEAL_PARAMS_DY --> AB_GET_VALUE
    DEAL_PARAMS_TK --> XB_GET_VALUE
    DEAL_PARAMS_TK --> XG_GENERATE
    
    AB_GET_VALUE --> SIGNED_URL_DY
    XB_GET_VALUE --> SIGNED_URL_TK
    XG_GENERATE --> SIGNED_URL_TK
```

**Sources:** [src/config/parameter.py:117-119](), [src/config/parameter.py:1049-1054](), [src/interface/template.py:424-437](), [src/interface/template.py:572-591]()

## Encryption Utility Classes

### ABogus - Douyin Signature

The `ABogus` class generates the `a_bogus` signature parameter required for Douyin API requests. This signature is computed based on the complete URL query string and request method.

**Initialization:**

The `ABogus` instance is created during `Parameter` initialization with optional browser context:

[src/config/parameter.py:117]()
```python
self.ab = ABogus()
```

The `ABogus` object can be reconfigured with browser-specific parameters when browser info is set:

[src/config/parameter.py:1049-1054]()
```python
self.ab = ABogus(
    ua,
    info.get(
        "browser_platform",
    ),
)
```

**Parameters:**
- `ua` (str): User-Agent string from browser info
- `browser_platform` (str): Platform identifier (e.g., "Win32", "MacIntel")

**Usage:**

The `get_value()` method generates the signature:

[src/interface/template.py:435]()
```python
params += f"&a_bogus={self.ab.get_value(params, method)}"
```

**Method Signature:**
- `get_value(params: str, method: str) -> str`
  - `params`: URL-encoded query string
  - `method`: HTTP method ("GET" or "POST")
  - Returns: Signature string

### XBogus - TikTok Primary Signature

The `XBogus` class generates the `X-Bogus` signature parameter for TikTok API requests. This is the primary signature mechanism for TikTok.

**Initialization:**

[src/config/parameter.py:118]()
```python
self.xb = XBogus()
```

**Usage:**

[src/interface/template.py:583-585]()
```python
xb = self.xb.get_x_bogus(
    params, number, self.headers.get("User-Agent", USERAGENT)
)
```

**Method Signature:**
- `get_x_bogus(params: str, number: int, user_agent: str) -> str`
  - `params`: URL-encoded query string
  - `number`: Encryption version/variant (typically 8)
  - `user_agent`: User-Agent header value
  - Returns: X-Bogus signature string

### XGnarly - TikTok Secondary Signature

The `XGnarly` class generates the `X-Gnarly` signature parameter, providing an additional layer of verification for TikTok requests.

**Initialization:**

[src/config/parameter.py:119]()
```python
self.xg = XGnarly()
```

**Usage:**

[src/interface/template.py:586-588]()
```python
xg = self.xg.generate(
    params, user_agent=self.headers.get("User-Agent", USERAGENT)
)
```

**Method Signature:**
- `generate(params: str, user_agent: str) -> str`
  - `params`: URL-encoded query string
  - `user_agent`: User-Agent header value
  - Returns: X-Gnarly signature string

**Sources:** [src/config/parameter.py:22-30](), [src/interface/template.py:27-24]()

## Request Signing Flow

```mermaid
sequenceDiagram
    participant Client as "API Client Code"
    participant API as "API/APITikTok"
    participant DealParams as "deal_url_params()"
    participant ABogus as "ABogus"
    participant XBogus as "XBogus"
    participant XGnarly as "XGnarly"
    participant HTTP as "HTTP Request"
    
    Client->>API: request_data(url, params)
    API->>DealParams: deal_url_params(params, method/number)
    
    alt Douyin Platform
        DealParams->>DealParams: urlencode(params)
        DealParams->>ABogus: get_value(params, method)
        ABogus-->>DealParams: a_bogus signature
        DealParams->>DealParams: params += "&a_bogus={signature}"
    else TikTok Platform
        DealParams->>DealParams: urlencode(params)
        DealParams->>XBogus: get_x_bogus(params, number, ua)
        XBogus-->>DealParams: X-Bogus signature
        DealParams->>XGnarly: generate(params, user_agent)
        XGnarly-->>DealParams: X-Gnarly signature
        DealParams->>DealParams: params += "&X-Bogus={xb}&X-Gnarly={xg}"
    end
    
    DealParams-->>API: signed_params_string
    API->>HTTP: GET/POST url?{signed_params_string}
```

**Sources:** [src/interface/template.py:241-297](), [src/interface/template.py:424-437](), [src/interface/template.py:572-591]()

## Integration with API Requests

### Douyin API Request Signing

The `API` base class implements Douyin request signing through the `deal_url_params()` method:

[src/interface/template.py:424-437]()

The signing process follows these steps:

1. **URL Encoding**: Parameters are encoded using `urlencode()` with `quote_via=quote`
2. **Signature Generation**: The encoded string is passed to `ABogus.get_value()` along with the HTTP method
3. **Parameter Appending**: The signature is appended as `&a_bogus={value}`
4. **Return**: The complete signed parameter string is returned

**Example Flow:**
```
Input params: {"device_platform": "webapp", "aid": "6383", ...}
URL encoded: "device_platform=webapp&aid=6383&..."
Signature: ABogus.get_value("device_platform=webapp&aid=6383&...", "GET")
Output: "device_platform=webapp&aid=6383&...&a_bogus=ABC123XYZ"
```

### TikTok API Request Signing

The `APITikTok` class overrides `deal_url_params()` to implement dual-signature signing:

[src/interface/template.py:572-591]()

The TikTok signing process:

1. **URL Encoding**: Parameters are encoded using `urlencode()`
2. **X-Bogus Generation**: `XBogus.get_x_bogus()` is called with:
   - Encoded parameters
   - Encryption number (typically 8)
   - User-Agent header
3. **X-Gnarly Generation**: `XGnarly.generate()` is called with:
   - Encoded parameters
   - User-Agent header
4. **Dual Appending**: Both signatures are appended as `&X-Bogus={xb}&X-Gnarly={xg}`
5. **Return**: The complete signed parameter string is returned

**Example Flow:**
```
Input params: {"aid": "1988", "app_language": "en", ...}
URL encoded: "aid=1988&app_language=en&..."
X-Bogus: "XBOGUS123ABC"
X-Gnarly: "XGNARLY456DEF"
Output: "aid=1988&app_language=en&...&X-Bogus=XBOGUS123ABC&X-Gnarly=XGNARLY456DEF"
```

**Sources:** [src/interface/template.py:424-437](), [src/interface/template.py:572-591]()

## Browser Context Integration

### Browser Info Configuration

Signing algorithms require browser fingerprint data to generate valid signatures. This data is configured through `browser_info` and `browser_info_tiktok` settings:

**Douyin Browser Info Structure:**

[src/config/settings.py:93-105]()

Key parameters used by `ABogus`:
- `User-Agent`: Browser user agent string
- `browser_platform`: Platform identifier (Win32, MacIntel, Linux x86_64)

**TikTok Browser Info Structure:**

[src/config/settings.py:106-120]()

Key parameters used by `XBogus` and `XGnarly`:
- `User-Agent`: Browser user agent string

### Dynamic Browser Info Updates

The `Parameter` class applies browser info to signing utilities:

**Douyin:**

[src/config/parameter.py:1016-1054]()

When browser info is updated, a new `ABogus` instance is created with the User-Agent and platform parameters. This ensures signatures match the current browser fingerprint.

**TikTok:**

[src/config/parameter.py:1056-1087]()

For TikTok, browser info updates the headers and API parameters, which are then passed to `XBogus` and `XGnarly` during signing.

**Sources:** [src/config/parameter.py:186-195](), [src/config/parameter.py:1016-1087](), [src/config/settings.py:93-120]()

## Request Method Handling

```mermaid
graph LR
    subgraph "API Request Methods"
        REQUEST_DATA["request_data()"]
    end
    
    subgraph "Parameter Signing"
        DEAL_PARAMS["deal_url_params()"]
        ENCRYPTION_PARAM["encryption parameter"]
    end
    
    subgraph "Douyin Signing"
        GET_METHOD["method='GET'"]
        POST_METHOD["method='POST'"]
        AB_SIGN["ABogus.get_value(params, method)"]
    end
    
    subgraph "TikTok Signing"
        NUMBER_8["number=8"]
        XB_SIGN["XBogus.get_x_bogus()"]
        XG_SIGN["XGnarly.generate()"]
    end
    
    REQUEST_DATA --> DEAL_PARAMS
    DEAL_PARAMS --> ENCRYPTION_PARAM
    
    ENCRYPTION_PARAM -->|"API class"| GET_METHOD
    ENCRYPTION_PARAM -->|"API class"| POST_METHOD
    GET_METHOD --> AB_SIGN
    POST_METHOD --> AB_SIGN
    
    ENCRYPTION_PARAM -->|"APITikTok class"| NUMBER_8
    NUMBER_8 --> XB_SIGN
    NUMBER_8 --> XG_SIGN
```

### Method Parameter in Douyin Requests

The `ABogus` signature algorithm differentiates between GET and POST requests through the `method` parameter:

[src/interface/template.py:248-297]()

The `request_data()` method passes the encryption type to `deal_url_params()`, which defaults to the HTTP method ("GET" or "POST"):

[src/interface/template.py:424-437]()

### Number Parameter in TikTok Requests

TikTok requests use a `number` parameter (typically 8) instead of the HTTP method string:

[src/interface/template.py:548-570]()

The default value of 8 is passed as the `encryption` parameter, which is then used as the `number` parameter in `XBogus.get_x_bogus()`:

[src/interface/template.py:572-591]()

**Sources:** [src/interface/template.py:241-297](), [src/interface/template.py:424-437](), [src/interface/template.py:548-591]()

## Testing Integration

The test parameter system also integrates request signing:

[src/testers/params.py:16-50]()

Test configuration includes:
- `ABogus` instance at line 36
- `XBogus` instance at line 37
- Headers configuration at lines 30-34

This enables signature testing without requiring the full `Parameter` initialization flow.

**Sources:** [src/testers/params.py:16-50]()

## Summary

The request signing system provides transparent, automatic signature generation for all API requests:

| Component | Responsibility |
|-----------|---------------|
| `ABogus` | Generate `a_bogus` signatures for Douyin requests |
| `XBogus` | Generate `X-Bogus` signatures for TikTok requests |
| `XGnarly` | Generate `X-Gnarly` signatures for TikTok requests |
| `API.deal_url_params()` | Apply Douyin signatures to request URLs |
| `APITikTok.deal_url_params()` | Apply TikTok dual-signatures to request URLs |

The signing process integrates seamlessly with the API request pipeline, requiring no manual intervention from application code. Browser context (User-Agent, platform) is automatically incorporated into signature generation to ensure authenticity.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)

</details>



TikTokDownloader provides multiple user interfaces to interact with its core functionality, allowing users to choose the interface that best suits their needs and workflow. This document describes the four available interfaces and how they connect to the core system components.

For information about the core functionality and components that power these interfaces, see [Core Components](#2.1). For details about authentication mechanisms used across all interfaces, see [Authentication Mechanisms](#2.3).

## Interface Architecture

TikTokDownloader is designed around a modular architecture where different user interfaces access the same core functionality. The application entry point in `main.py` initializes the `TikTokDownloader` class, which then launches the selected interface mode.

```mermaid
graph TD
    User([User]) --> |"Interacts with"| Interfaces
    
    subgraph "Interface Modes"
        Terminal["Terminal Interactive Mode"]
        WebUI["Web UI Mode"]
        WebAPI["Web API Mode"]
        Monitor["Background Monitor Mode"]
    end
    
    main.py --> |"Initializes"| TikTokDownloader["TikTokDownloader Class"]
    TikTokDownloader --> |"Runs selected mode"| Interfaces
    
    subgraph "Core System"
        TikTok["TikTok Class"]
        Parameter["Parameter Class"]
        Extractor["Extractor"]
        Downloader["Downloader"]
        RecordManager["Record Manager"]
    end
    
    Interfaces --> TikTok
    Interfaces --> Parameter
    
    TikTok --> Extractor
    TikTok --> Downloader
    TikTok --> RecordManager
```

Sources: [main.py:1-19]()

## Terminal Interactive Mode

The Terminal Interactive Mode provides a text-based command-line interface for direct user interaction. This is the default mode when running the application without specific arguments.

### Operation Flow

```mermaid
sequenceDiagram
    actor User
    participant Terminal as "Terminal Interface"
    participant TikTokDownloader as "TikTokDownloader"
    participant TikTok as "TikTok Class"
    participant Downloader as "Downloader"
    
    User->>Terminal: Select operation
    Terminal->>TikTokDownloader: Process selection
    TikTokDownloader->>TikTok: Execute operation
    TikTok->>Downloader: Request download
    Downloader-->>TikTok: Download results
    TikTok-->>TikTokDownloader: Operation results
    TikTokDownloader-->>Terminal: Format results
    Terminal-->>User: Display results
```

### Features

- Menu-driven interface with hierarchical navigation
- Support for all core functionality including:
  - Batch downloading of account posts, liked videos, collections
  - Downloading content from individual links
  - Managing cookies and authentication
  - Configuring download parameters
- Progress indicators with detailed status messages
- Error handling with user-friendly feedback
- Direct command-line control for advanced users

### Usage Structure

The terminal interface presents a hierarchical menu structure:

1. Main menu (mode selection)
2. Operation type (e.g., batch download, single link)
3. Specific parameters (e.g., account ID, URL)
4. Configuration options (e.g., quality settings, output format)

This structure allows users to navigate through options and easily select their desired operation.

Sources: [README.md:68-79]()

## Web UI Mode

The Web UI Mode provides a graphical interface accessed through a web browser, making it more intuitive for users who prefer visual interaction.

### Architecture

```mermaid
graph TD
    User([User]) --> |"Accesses"| WebBrowser["Web Browser"]
    WebBrowser --> |"HTTP Request"| WebServer["Web Server"]
    
    subgraph "Web UI Implementation"
        WebServer --> StaticFiles["Static Files (HTML/CSS/JS)"]
        WebServer --> BackendRoutes["Backend Routes"]
        
        BackendRoutes --> TikTokDownloader["TikTokDownloader"]
        StaticFiles --> |"AJAX Requests"| BackendRoutes
    end
    
    TikTokDownloader --> TikTok["TikTok Class"]
    TikTok --> |"Downloads"| ContentFiles["Content Files"]
```

### Features

- Form-based interface for entering URLs and configuration
- Visual progress indicators and status updates
- Configuration management through UI forms
- Cookie handling with browser integration option
- Results display with thumbnails and metadata
- Mobile-friendly responsive design
- Real-time status updates during download operations

The Web UI runs on a local web server, allowing access via web browser while maintaining the security of local operation. It can also be configured for LAN access to allow remote control within a trusted network.

Sources: [README.md:80-86]()

## Web API Mode

The Web API Mode provides a RESTful interface for programmatic access to TikTokDownloader functionality, enabling integration with other systems and automation of downloads.

### Architecture

```mermaid
graph TD
    Client([API Client]) --> |"HTTP Request"| APIServer["API Server"]
    
    subgraph "Web API Implementation"
        APIServer --> APIRoutes["API Routes"]
        APIRoutes --> TikTokDownloader["TikTokDownloader"]
    end
    
    TikTokDownloader --> TikTok["TikTok Class"]
    TikTok --> |"Results"| APIRoutes
    APIRoutes --> |"JSON Response"| Client
```

### API Endpoints

The API provides endpoints for different operations:

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|---------------|
| `/api/download` | POST | Download content from URL | `url`, `options` |
| `/api/account` | POST | Download account content | `account_id`, `type` |
| `/api/live` | GET | Get live stream info | `room_id` |
| `/api/comment` | GET | Get comment data | `post_id` |

All endpoints return structured JSON responses with appropriate status codes and error messages when applicable.

### Example Response

```json
{
  "status": "success",
  "data": {
    "title": "Example Video",
    "author": "username",
    "download_url": "/downloads/video_12345.mp4",
    "cover_image": "/images/cover_12345.jpg",
    "statistics": {
      "likes": 1000,
      "comments": 50,
      "shares": 25
    }
  }
}
```

Sources: [README.md:87-90]()

## Background Monitor Mode

The Background Monitor Mode operates as a service, periodically checking for new content from specified sources and automatically downloading it without user intervention.

### Operation Flow

```mermaid
graph TD
    Timer([Scheduler]) --> |"Triggers"| Monitor["Background Monitor"]
    
    subgraph "Monitor Implementation"
        Monitor --> AccountsCheck["Check Accounts"]
        Monitor --> LiveCheck["Check Live Streams"]
        
        AccountsCheck --> NewContentFound["New Content Detection"]
        LiveCheck --> StreamDetection["Stream Detection"]
        
        NewContentFound --> Download["Download Content"]
        StreamDetection --> StreamDownload["Download Stream"]
    end
    
    Monitor --> TikTokDownloader["TikTokDownloader"]
    TikTokDownloader --> TikTok["TikTok Class"]
    
    Download --> TikTok
    StreamDownload --> TikTok
```

### Features

- Automatic monitoring of specified accounts or hashtags
- Configurable check intervals
- Download of new content as it appears
- Support for monitoring multiple sources simultaneously
- Logging of monitoring activities and download results
- Filtering options to download only specific types of content
- Incremental downloading with detection of already processed content

This mode is particularly useful for archiving content from frequently updated accounts or capturing live streams without constant manual intervention.

Sources: [README.md:46-47]()

## Interface Selection and Configuration

Users select which interface to use when starting the application. The TikTokDownloader class initializes the appropriate mode based on this selection:

```mermaid
graph TD
    Start([Start]) --> |"Run main.py"| TikTokDownloader["TikTokDownloader"]
    TikTokDownloader --> InterfaceSelection["Interface Selection"]
    
    InterfaceSelection --> |"Option 1"| Terminal["Terminal Mode"]
    InterfaceSelection --> |"Option 2"| WebUI["Web UI Mode"]
    InterfaceSelection --> |"Option 3"| WebAPI["Web API Mode"]
    InterfaceSelection --> |"Option 4"| Monitor["Monitor Mode"]
    
    Terminal --> TikTok["TikTok Core Functionality"]
    WebUI --> TikTok
    WebAPI --> TikTok
    Monitor --> TikTok
```

Each interface can be further configured through settings in the `settings.json` file, allowing customization of behavior, appearance, and operational parameters.

## Deployment Options

TikTokDownloader supports several deployment configurations:

1. **Local Execution**: Running directly on the user's machine
2. **Docker Container**: Containerized deployment via Docker
3. **LAN Access**: Configured to allow access from other devices on the local network
4. **Private Server**: Deployed to a private server for continuous operation
5. **Public Server**: Deployed with authentication for broader access

For more information about deployment options, see [Deployment Options](#1.2).

Sources: [README.md:145-165]()

## Common Interface Capabilities

While each interface presents a different user experience, they all provide access to these core capabilities:

1. **Content Download**: All interfaces enable downloading videos, images, and other content
2. **Account Operations**: Access to account-based features like downloading posts or liked videos
3. **Live Stream Handling**: Capabilities for detecting and downloading live streams
4. **Configuration Management**: Ways to adjust system settings and parameters
5. **Authentication**: Methods for managing cookies and user authentication
6. **Progress Reporting**: Feedback on operation progress and completion status

These capabilities are implemented in the core system components and exposed through each interface in a manner appropriate to that interface's interaction model.

Sources: [README.md:22-66]()

---

# Page: Terminal Interface

# Terminal Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)

</details>



The Terminal Interface provides an interactive command-line experience for TikTokDownloader, allowing users to download content from TikTok and Douyin platforms through a text-based menu system. This document describes how to use the terminal interface, its available commands, options, and workflows. For information about other interfaces such as the Web UI, see [Web UI](#3.2) or the Web API, see [Web API](#3.3).

## Overview

The Terminal Interface is one of the primary ways to interact with TikTokDownloader. It offers a comprehensive set of features for downloading various types of content including videos, images, user data, comments, and more from both TikTok and Douyin platforms.

```mermaid
flowchart TB
    User["User"]-->|"Launches"|Main["main.py"]
    Main-->TikTokDownloader["TikTokDownloader Class"]
    TikTokDownloader-->|"Option 6:
    终端交互模式"|Complete["complete() Method"]
    Complete-->|"Creates"|TikTok["TikTok Class"]
    TikTok-->|"Main Menu"|Options["Available Functions"]
    Options-->AccountDownload["Account Works"]
    Options-->LinkDownload["Link Works"]
    Options-->LiveStream["Live Streams"]
    Options-->Comments["Comment Data"]
    Options-->MixDownload["Mix/Collection Works"]
    Options-->UserData["User Data"]
    Options-->SearchData["Search Results"]
    Options-->HotData["Hot Rankings"]
    Options-->Favorites["Favorite Works"]
```

Sources: [main.py:1-19](), [src/application/TikTokDownloader.py:287-298](), [src/application/main_complete.py:101-235]()

## Launching the Terminal Interface

The Terminal Interface can be started by running `main.py` and selecting the "终端交互模式" (Terminal Interactive Mode) option from the main menu, which is option 6 in the menu.

```mermaid
sequenceDiagram
    actor User as "User"
    participant Main as "main.py"
    participant TikTokDownloader as "TikTokDownloader"
    participant TikTok as "TikTok Class"
    participant Interfaces as "Function Menus"
    
    User->>Main: Run python main.py
    Main->>TikTokDownloader: Create instance
    TikTokDownloader->>User: Display main menu
    User->>TikTokDownloader: Select "终端交互模式" (Option 6)
    TikTokDownloader->>TikTok: Create instance
    TikTok->>Interfaces: Initialize function menus
    Interfaces->>User: Display function options
    User->>Interfaces: Select function
    Interfaces->>TikTok: Execute selected function
    TikTok-->>User: Display results or request input
```

Sources: [main.py:1-19](), [src/application/TikTokDownloader.py:287-298]()

## Menu Structure

The Terminal Interface is organized as a hierarchical menu system:

1. **Main Function Menu**: The primary options to access different capabilities
2. **Secondary Menus**: Sub-options for specific tasks
3. **Input Screens**: Where users enter URLs, IDs, or make selections

### Main Function Menu

The main function menu provides access to all the major features of TikTokDownloader through a numbered list of options:

```
TikTokDownloader 功能选项:
1. 批量下载账号作品(抖音)
2. 批量下载链接作品(抖音)
3. 获取直播推流地址(抖音)
4. 采集作品评论数据(抖音)
5. 批量下载合集作品(抖音)
6. 采集账号详细数据(抖音)
7. 采集搜索结果数据(抖音)
8. 采集抖音热榜数据(抖音)
9. 批量下载收藏作品(抖音)
10. 批量下载收藏音乐(抖音)
11. 批量下载收藏夹作品(抖音)
12. 批量下载账号作品(TikTok)
13. 批量下载链接作品(TikTok)
14. 批量下载合集作品(TikTok)
15. 获取直播推流地址(TikTok)
```

Sources: [src/application/main_complete.py:135-198]()

## Core Functionalities

### Batch Download of Account Works

This functionality allows users to download all works (videos or images) from a specified Douyin or TikTok account.

```mermaid
flowchart TD
    Start["Account Download Selected"]-->Source["Select Account Source"]
    Source-->|"Option 1"|Config["Use accounts_urls from Config"]
    Source-->|"Option 2"|Manual["Manual Input"]
    Source-->|"Option 3"|TextFile["Read from Text File"]
    
    Config-->Extract["Extract sec_user_id"]
    Manual-->Extract
    TextFile-->Extract
    
    Extract-->|"Success"|Process["Process Account Data"]
    Extract-->|"Failure"|Error["Error: Invalid URL"]
    
    Process-->Filter["Apply Date/Condition Filters"]
    Filter-->Download["Download Content"]
    Download-->Complete["Complete"]
    
    subgraph "Processing Details"
        Process-->GetAccountInfo["Get Account Info"]
        GetAccountInfo-->FetchWorks["Fetch User Works"]
        FetchWorks-->ExtractMediaData["Extract Media Data"]
    end
```

Sources: [src/application/main_complete.py:277-312](), [src/application/main_complete.py:340-404]()

### Downloading Works from Links

This function allows downloading content (videos or images) from Douyin or TikTok by providing the link(s) to the works.

```mermaid
flowchart TD
    Start["Link Download Selected"]-->Source["Select Link Source"]
    Source-->|"Option 1"|Manual["Manual Input"]
    Source-->|"Option 2"|TextFile["Read from Text File"]
    
    Manual-->Extract["Extract work IDs"]
    TextFile-->Extract
    
    Extract-->|"Success"|Process["Process Work Data"]
    Extract-->|"Failure"|Error["Error: Invalid URL"]
    
    Process-->Download["Download Content"]
    Download-->Complete["Complete"]
    
    subgraph "Processing Details"
        Process-->FetchWorkData["Fetch Work Data"]
        FetchWorkData-->ExtractMediaURLs["Extract Media URLs"]
    end
```

Sources: [src/application/main_complete.py:852-871](), [src/application/main_complete.py:891-953]()

### Obtaining Live Stream URLs

This function retrieves the streaming URLs for live broadcasts on Douyin or TikTok.

```mermaid
flowchart TD
    Start["Live Stream Selected"]-->Input["Input Live Stream URL"]
    Input-->Extract["Extract room_id/web_rid"]
    Extract-->|"Success"|FetchData["Fetch Live Stream Data"]
    Extract-->|"Failure"|Error["Error: Invalid URL"]
    
    FetchData-->|"Live Active"|DisplayInfo["Display Stream Info"]
    FetchData-->|"Live Ended"|ShowEndedMessage["Show 'Live Ended' Message"]
    
    DisplayInfo-->ShowURLs["Show FLV/M3U8 URLs"]
    ShowURLs-->DownloadPrompt["Prompt for Download"]
    DownloadPrompt-->|"Yes"|SelectQuality["Select Quality"]
    DownloadPrompt-->|"No"|End["End"]
    
    SelectQuality-->DownloadStream["Download Stream"]
```

Sources: [src/application/main_complete.py:1038-1166]()

### Collecting Comment Data

This function collects and exports comments from Douyin or TikTok works.

```mermaid
flowchart TD
    Start["Comment Collection Selected"]-->Source["Select Work Source"]
    Source-->|"Option 1"|Manual["Manual Input"]
    Source-->|"Option 2"|TextFile["Read from Text File"]
    
    Manual-->Extract["Extract work IDs"]
    TextFile-->Extract
    
    Extract-->|"Success"|Process["Process Comment Data"]
    Extract-->|"Failure"|Error["Error: Invalid URL"]
    
    Process-->Storage["Store Comment Data"]
    Storage-->Complete["Complete"]
    
    subgraph "Processing Details"
        Process-->FetchComments["Fetch Comments"]
        FetchComments-->ExtractUserInfo["Extract User Info"]
        FetchComments-->ExtractCommentText["Extract Comment Text"]
        FetchComments-->ExtractMediaAttachments["Extract Media Attachments"]
    end
```

Sources: [src/application/main_complete.py:1173-1253]()

### Mix/Collection Download

This function downloads all works from a mix (collection) on Douyin or TikTok.

```mermaid
flowchart TD
    Start["Mix Download Selected"]-->Source["Select Mix Source"]
    Source-->|"Option 1"|Config["Use mix_urls from Config"]
    Source-->|"Option 2"|Collection["Get Current Account Collection List"]
    Source-->|"Option 3"|Manual["Manual Input"]
    Source-->|"Option 4"|TextFile["Read from Text File"]
    
    Config-->Extract["Extract mix_id"]
    Collection-->Extract
    Manual-->Extract
    TextFile-->Extract
    
    Extract-->|"Success"|Process["Process Mix Data"]
    Extract-->|"Failure"|Error["Error: Invalid URL/ID"]
    
    Process-->Download["Download Content"]
    Download-->Complete["Complete"]
    
    subgraph "Processing Details"
        Process-->FetchMixInfo["Fetch Mix Info"]
        FetchMixInfo-->GetWorkList["Get Work List"]
        GetWorkList-->ProcessBatch["Process Batch"]
    end
```

Sources: [src/application/main_complete.py:1254-1488]()

### User Data Collection

This function collects detailed information about Douyin users.

```mermaid
flowchart TD
    Start["User Data Collection Selected"]-->Source["Select User Source"]
    Source-->|"Option 1"|Config["Use accounts_urls from Config"]
    Source-->|"Option 2"|Manual["Manual Input"]
    Source-->|"Option 3"|TextFile["Read from Text File"]
    
    Config-->Extract["Extract sec_user_id"]
    Manual-->Extract
    TextFile-->Extract
    
    Extract-->|"Success"|Process["Process User Data"]
    Extract-->|"Failure"|Error["Error: Invalid URL"]
    
    Process-->Storage["Store User Data"]
    Storage-->Complete["Complete"]
    
    subgraph "Processing Details"
        Process-->FetchUserInfo["Fetch User Information"]
        FetchUserInfo-->ExtractProfileData["Extract Profile Data"]
        FetchUserInfo-->ExtractStatistics["Extract Statistics"]
    end
```

Sources: [src/application/main_complete.py:1174-1246]()

## Input Methods and Data Sources

The Terminal Interface provides multiple ways to input data:

### 1. Configuration Parameters

Many functions can use pre-configured parameters from the settings file:

- `accounts_urls` - List of Douyin account URLs to process
- `accounts_urls_tiktok` - List of TikTok account URLs to process
- `mix_urls` - List of Douyin mix/collection URLs to process
- `mix_urls_tiktok` - List of TikTok mix/collection URLs to process

### 2. Manual Input

Users can manually enter URLs or IDs during runtime:

```
请输入账号主页链接: https://www.douyin.com/user/MS4wLjABAAAAaYgGvEfKrRAXK6jq5x9LfhJV4nX-Rn-8BbY9MwYc9vs
```

### 3. Text File Input

Users can prepare a text file with multiple URLs/IDs and provide the file path:

```
请输入包含链接的文本文档路径: /path/to/urls.txt
```

Sources: [src/application/main_complete.py:264-276](), [src/application/main_complete.py:462-489]()

## Data Processing Flow

When a user selects a function and provides input, the Terminal Interface follows a standard processing flow:

```mermaid
sequenceDiagram
    participant User
    participant TikTok as "TikTok Class"
    participant Links as "LinkExtractor"
    participant API as "API Interfaces"
    participant Extractor
    participant Downloader
    participant RecordManager
    
    User->>TikTok: Select function & provide input
    TikTok->>Links: Extract IDs/sec_user_ids
    Links-->>TikTok: Return extracted IDs
    
    TikTok->>API: Request data using IDs
    API-->>TikTok: Return raw data
    
    TikTok->>Extractor: Process raw data
    Extractor-->>TikTok: Return structured data
    
    alt Download enabled
        TikTok->>Downloader: Download media
        Downloader->>API: Request media files
        API-->>Downloader: Return media files
        Downloader-->>TikTok: Download complete
    end
    
    alt Storage enabled
        TikTok->>RecordManager: Store metadata
        RecordManager-->>TikTok: Storage complete
    end
    
    TikTok-->>User: Display results
```

Sources: [src/application/main_complete.py:684-776](), [src/extract/extractor.py:152-202]()

## Platform Support

The Terminal Interface supports both Douyin (the Chinese version) and TikTok (the international version) platforms. The functions are separated by platform, with each having its own set of options and parameters.

### Douyin Functions (Options 1-11)

These functions work with the Chinese version of the app and require Douyin cookies for some operations.

### TikTok Functions (Options 12-15)

These functions work with the international version of the app and require TikTok cookies for some operations.

Each platform has separate cookie settings, proxy configurations, and API interfaces.

Sources: [src/application/main_complete.py:135-198](), [src/config/parameter.py:131-137]()

## Function Details and Examples

### Batch Downloading Account Works

This function downloads all works (videos/images) from a specified account.

**Workflow:**
1. Select the account source (config, manual input, or text file)
2. Extract the `sec_user_id` from the provided URL
3. Retrieve the account's works (supports filtering by date)
4. Download media files to the configured directory

**Example input:**
```
https://www.douyin.com/user/MS4wLjABAAAAaYgGvEfKrRAXK6jq5x9LfhJV4nX-Rn-8BbY9MwYc9vs
```

Sources: [src/application/main_complete.py:277-312](), [src/application/main_complete.py:340-404]()

### Downloading Live Streams

This function displays and optionally downloads live streams from Douyin or TikTok.

**Workflow:**
1. Input the live stream URL
2. Extract the room ID or web_rid from the URL
3. Fetch the live stream information and display it
4. Show available streaming URLs with different qualities
5. Optionally download the live stream if FFmpeg is available

**Example output:**
```
直播标题: [Title of the stream]
主播昵称: [Streamer's nickname]
在线观众: [Viewer count]
观看次数: [Total views]

FLV 推流地址: 
1 origin [FLV URL]
2 sd1 [FLV URL]
3 sd2 [FLV URL]

M3U8 推流地址: 
1 origin [M3U8 URL]
2 sd1 [M3U8 URL]
3 sd2 [M3U8 URL]
```

Sources: [src/application/main_complete.py:1038-1166]()

## Configuration Options

The Terminal Interface uses the following key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `download` | Whether to download media files | `True` |
| `storage_format` | Format for storing metadata (CSV, XLSX, SQLite) | `""` (None) |
| `folder_mode` | Whether to create separate folders for each user | `True` |
| `name_format` | Format for naming downloaded files | `create_time type nickname desc` |
| `cookie` | Cookie for Douyin API access | `{}` |
| `cookie_tiktok` | Cookie for TikTok API access | `{}` |
| `proxy` | Proxy for Douyin requests | `None` |
| `proxy_tiktok` | Proxy for TikTok requests | `None` |
| `max_pages` | Maximum number of pages to fetch | `99999` |
| `earliest`/`latest` | Date range filter for content | Based on input |

These parameters can be configured in the settings file or specified in the command parameters.

Sources: [src/config/parameter.py:70-112](), [src/config/parameter.py:703-733]()

## Navigation and Control

Users can navigate the Terminal Interface using these controls:

- Enter a number to select the corresponding option
- Enter 'Q' to quit the current menu or go back to the previous menu
- Use keyboard interrupts (Ctrl+C) to exit the program

The interface also provides a progress display for batch operations and allows suspending between tasks.

Sources: [src/application/main_complete.py:314-338](), [src/application/TikTokDownloader.py:368-376]()

## Error Handling

The Terminal Interface provides robust error handling for various scenarios:

- Invalid URLs or IDs
- Network connection issues
- Authentication failures
- API rate limiting
- File system errors

Each error is logged and displayed to the user with appropriate messages.

```mermaid
flowchart TD
    Start["User Action"]-->TryCatch["Try-Catch Block"]
    TryCatch-->|"Success"|Continue["Continue Operation"]
    TryCatch-->|"Error"|HandleError["Error Handler"]
    
    HandleError-->CheckType["Check Error Type"]
    CheckType-->|"Network Error"|Retry["Retry Operation"]
    CheckType-->|"Authentication Error"|RecAuth["Recommend Authentication"]
    CheckType-->|"Invalid Input"|RequestInput["Request New Input"]
    CheckType-->|"Other Error"|LogError["Log Error and Continue"]
    
    Retry-->|"Max Retries Reached"|Abort["Abort Operation"]
    Retry-->|"Success"|Continue
    RecAuth-->Exit["Exit Current Function"]
    RequestInput-->|"New Input"|TryCatch
    RequestInput-->|"No Input/Q"|Exit
    LogError-->NextItem["Move to Next Item"]
```

Sources: [src/application/main_complete.py:400-404](), [src/application/main_complete.py:425-432]()

## Behind the Scenes: Code Structure

The Terminal Interface is primarily implemented in the `TikTok` class in `src/application/main_complete.py`. This class manages the interactive session with the user, processes their inputs, and coordinates with other components to fulfill requests.

The key methods in the `TikTok` class include:

- `__init__`: Initializes the interface with necessary components
- `__function_*` methods: Define the menu options for different functionalities
- `*_interactive` methods: Handle user interaction for specific features
- `deal_*` methods: Process specific types of data
- `download_detail_batch`: Manages the batch download process

The class works closely with these components:

- `LinkExtractor`: Extracts IDs from URLs
- `Downloader`: Downloads media files
- `Extractor`: Extracts and processes data
- `RecordManager`: Manages data recording

Sources: [src/application/main_complete.py:101-235](), [src/application/main_complete.py:684-776]()

## Conclusion

The Terminal Interface provides a comprehensive, text-based way to interact with TikTokDownloader. It offers a full range of features for downloading and collecting data from both Douyin and TikTok platforms. The interface is designed to be straightforward to use while providing flexibility in how content is processed and stored.

For other interface options, refer to:
- [Web UI](#3.2): For a graphical web-based interface
- [Web API](#3.3): For programmatic access
- [Background Monitoring](#3.4): For continuous monitoring of new content

---

# Page: Web API

# Web API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Release_Notes.md](docs/Release_Notes.md)
- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)
- [src/models/__init__.py](src/models/__init__.py)
- [src/models/detail.py](src/models/detail.py)
- [src/models/response.py](src/models/response.py)
- [src/models/search.py](src/models/search.py)
- [src/models/settings.py](src/models/settings.py)
- [src/models/share.py](src/models/share.py)

</details>



The Web API provides programmatic access to all TikTokDownloader functionality through a RESTful HTTP interface built with FastAPI. This interface enables external applications to integrate content downloading, data extraction, and metadata collection capabilities without using the interactive terminal interface.

For interactive command-line operations, see [Terminal Interface](#4.1). For automated clipboard monitoring, see [Clipboard Monitor](#4.3).

## Purpose and Scope

The `APIServer` class in [src/application/main_server.py:54-762]() exposes HTTP endpoints for:

- Douyin operations (account data, detail fetching, comments, search, live streams)
- TikTok operations (account data, detail fetching, mixes, live streams)
- Configuration management (settings updates, retrieval)
- URL resolution (short link expansion)

The API returns structured JSON responses and optionally supports token-based authentication for public deployments.

**Sources:** [src/application/main_server.py:1-762]()

## Server Architecture

### Core Components

```mermaid
graph TB
    subgraph "APIServer Class"
        SERVER[APIServer<br/>Extends TikTok]
        FASTAPI[FastAPI Instance<br/>self.server]
        ROUTES[Route Handlers<br/>setup_routes]
    end
    
    subgraph "Base Functionality"
        TIKTOK[TikTok Class<br/>Terminal Functions]
        LINKS[LinkExtractor<br/>self.links]
        LINKS_TK[ExtractorTikTok<br/>self.links_tiktok]
        EXTRACTOR[Extractor<br/>self.extractor]
        DOWNLOADER[Downloader<br/>self.downloader]
    end
    
    subgraph "Authentication"
        TOKEN_DEP["token_dependency()<br/>Header Validation"]
        VALID_TOKEN["is_valid_token()"]
    end
    
    subgraph "Request Models"
        DETAIL_MODEL[Detail]
        ACCOUNT_MODEL[Account]
        MIX_MODEL[Mix]
        SEARCH_MODEL[GeneralSearch<br/>VideoSearch<br/>UserSearch<br/>LiveSearch]
        SETTINGS_MODEL[Settings]
    end
    
    subgraph "Response Models"
        DATA_RESP[DataResponse]
        URL_RESP[UrlResponse]
    end
    
    SERVER --> FASTAPI
    FASTAPI --> ROUTES
    SERVER --> TIKTOK
    TIKTOK --> LINKS
    TIKTOK --> LINKS_TK
    TIKTOK --> EXTRACTOR
    TIKTOK --> DOWNLOADER
    
    ROUTES --> TOKEN_DEP
    TOKEN_DEP --> VALID_TOKEN
    
    ROUTES --> DETAIL_MODEL
    ROUTES --> ACCOUNT_MODEL
    ROUTES --> MIX_MODEL
    ROUTES --> SEARCH_MODEL
    ROUTES --> SETTINGS_MODEL
    
    ROUTES --> DATA_RESP
    ROUTES --> URL_RESP
```

**Diagram: APIServer Component Architecture**

The `APIServer` class inherits from `TikTok` [src/application/main_server.py:54](), gaining access to all terminal mode functionality including link extraction, data fetching, and download management. It initializes with `server_mode=True` [src/application/main_server.py:59](), which modifies behavior for API usage (e.g., disabling progress bars).

**Sources:** [src/application/main_server.py:54-66](), [src/application/main_terminal.py:100-141]()

### Server Initialization and Configuration

The server starts through the `run_server` method [src/application/main_server.py:82-101]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `host` | `SERVER_HOST` | Network interface to bind (default: "0.0.0.0" for LAN access) |
| `port` | `SERVER_PORT` | Port number (default: 5555) |
| `log_level` | `"info"` | Uvicorn logging verbosity |

The FastAPI application is configured with:
- **Debug mode**: Enabled when `VERSION_BETA=True` [src/application/main_server.py:89]()
- **Title**: "DouK-Downloader" [src/application/main_server.py:90]()
- **Version**: Dynamically set from `__VERSION__` [src/application/main_server.py:91]()

**Sources:** [src/application/main_server.py:82-101](), [src/custom/__init__.py:11-12]()

## Authentication System

### Token-Based Validation

```mermaid
graph LR
    REQUEST["HTTP Request"] --> HEADER["Extract 'token' Header"]
    HEADER --> VALIDATE["token_dependency()"]
    VALIDATE --> CHECK["is_valid_token()"]
    CHECK -->|Valid| ENDPOINT["Execute Endpoint"]
    CHECK -->|Invalid| ERROR["HTTPException 403"]
    
    ERROR --> RESP_FAIL["{'detail': '验证失败！'}"]
    ENDPOINT --> RESP_SUCCESS["DataResponse/UrlResponse"]
```

**Diagram: Authentication Flow**

The `token_dependency` function [src/application/main_server.py:46-51]() implements FastAPI dependency injection for authentication:

1. Extracts `token` from HTTP headers
2. Validates using `is_valid_token()` from [src/custom/function.py]()
3. Raises `HTTPException` with status 403 if validation fails
4. Allows request to proceed if valid

By default, `is_valid_token()` returns `True` (no authentication required). For public deployments, implement custom validation logic in [src/custom/function.py:14]().

**Sources:** [src/application/main_server.py:46-51](), [src/custom/__init__.py:14]()

### Token Testing Endpoint

The `/token` endpoint [src/application/main_server.py:114-131]() allows clients to verify token validity without performing actual operations:

```
GET /token
Headers:
  token: <your-token>

Response:
{
  "message": "验证成功！",
  "data": null,
  "params": null,
  "time": "2024-01-15 10:30:45"
}
```

**Sources:** [src/application/main_server.py:114-131]()

## Endpoint Categories

### Endpoint Overview

```mermaid
graph TB
    subgraph "Project Endpoints"
        ROOT["/  GET<br/>Redirect to GitHub"]
        TOKEN["/token  GET<br/>Test Token"]
    end
    
    subgraph "Configuration Endpoints"
        SETTINGS_GET["/settings  GET<br/>Get Settings"]
        SETTINGS_POST["/settings  POST<br/>Update Settings"]
    end
    
    subgraph "Douyin Endpoints"
        DY_SHARE["/douyin/share  POST<br/>Resolve Short URL"]
        DY_DETAIL["/douyin/detail  POST<br/>Get Detail Data"]
        DY_ACCOUNT["/douyin/account  POST<br/>Get Account Data"]
        DY_MIX["/douyin/mix  POST<br/>Get Mix Data"]
        DY_LIVE["/douyin/live  POST<br/>Get Live Data"]
        DY_COMMENT["/douyin/comment  POST<br/>Get Comment Data"]
        DY_REPLY["/douyin/reply  POST<br/>Get Reply Data"]
        DY_SEARCH_GEN["/douyin/search/general  POST<br/>General Search"]
        DY_SEARCH_VID["/douyin/search/video  POST<br/>Video Search"]
        DY_SEARCH_USER["/douyin/search/user  POST<br/>User Search"]
        DY_SEARCH_LIVE["/douyin/search/live  POST<br/>Live Search"]
    end
    
    subgraph "TikTok Endpoints"
        TK_SHARE["/tiktok/share  POST<br/>Resolve Short URL"]
        TK_DETAIL["/tiktok/detail  POST<br/>Get Detail Data"]
        TK_ACCOUNT["/tiktok/account  POST<br/>Get Account Data"]
        TK_MIX["/tiktok/mix  POST<br/>Get Mix Data"]
        TK_LIVE["/tiktok/live  POST<br/>Get Live Data"]
    end
```

**Diagram: Complete API Endpoint Map**

All endpoints are defined in the `setup_routes` method [src/application/main_server.py:103-645]().

**Sources:** [src/application/main_server.py:103-645]()

### Douyin Endpoints

#### Share URL Resolution

**Endpoint:** `POST /douyin/share`

Resolves Douyin short links (e.g., `v.douyin.com/xxx`) to full URLs by following redirects.

**Request Model:** [src/models/share.py:4-7]()

```python
{
  "text": "https://v.douyin.com/iRNBho6q/",  # Required
  "proxy": "http://127.0.0.1:7890"           # Optional
}
```

**Implementation:** [src/application/main_server.py:178-191]()

**Sources:** [src/application/main_server.py:164-191](), [src/models/share.py:4-7]()

#### Detail Data Extraction

**Endpoint:** `POST /douyin/detail`

Fetches metadata for a single Douyin video by its `detail_id` (also called `aweme_id`).

**Request Model:** [src/models/detail.py:4-6]()

```python
{
  "cookie": "",              # Optional: Douyin cookie string
  "proxy": "",               # Optional: HTTP/SOCKS proxy
  "source": false,           # Optional: Return raw API response
  "detail_id": "7328819149889506596"  # Required
}
```

**Response includes:** Video URL, cover images, author info, statistics (likes, comments, shares), description, create time, music info.

**Implementation:** [src/application/main_server.py:209-212](), delegating to `handle_detail` [src/application/main_server.py:660-677]()

**Sources:** [src/application/main_server.py:193-212](), [src/models/detail.py:4-6](), [src/models/base.py:1-11]()

#### Account Data Collection

**Endpoint:** `POST /douyin/account`

Retrieves posts, likes, or favorites from a Douyin account.

**Request Model:** [src/models/account.py:4-19]()

```python
{
  "cookie": "",                    # Optional
  "proxy": "",                     # Optional
  "source": false,                 # Optional
  "sec_user_id": "MS4w...",       # Required: Account sec_uid
  "tab": "post",                   # Optional: "post"|"favorite"|"collection"
  "earliest": "2023-01-01",       # Optional: YYYY-MM-DD format
  "latest": "2023-12-31",         # Optional: YYYY-MM-DD format
  "pages": 10,                     # Optional: Max API requests
  "cursor": 0,                     # Optional: Pagination cursor
  "count": 20                      # Optional: Items per page
}
```

**Tab Options:**
- `"post"`: Published videos
- `"favorite"`: Liked videos (requires logged-in cookie)
- `"collection"`: Favorited videos (requires logged-in cookie)

**Implementation:** [src/application/main_server.py:236-239](), delegating to `handle_account` [src/application/main_server.py:679-700]()

**Sources:** [src/application/main_server.py:214-239](), [src/models/account.py:4-19]()

#### Mix/Collection Data

**Endpoint:** `POST /douyin/mix`

Extracts all videos from a Douyin mix (collection/playlist).

**Request Model:** [src/models/mix.py:4-10]()

```python
{
  "cookie": "",                    # Optional
  "proxy": "",                     # Optional
  "source": false,                 # Optional
  "mix_id": "7300861564419998765", # Option 1: Mix ID directly
  "detail_id": "7328819149889506596",  # Option 2: Video in mix
  "cursor": 0,                     # Optional
  "count": 20                      # Optional
}
```

Either `mix_id` or `detail_id` must be provided. If `detail_id` is given, the system first resolves it to the containing mix.

**Implementation:** [src/application/main_server.py:262-284]()

**Sources:** [src/application/main_server.py:241-284](), [src/models/mix.py:4-10]()

#### Live Stream Data

**Endpoint:** `POST /douyin/live`

Retrieves live stream information including FLV/M3U8 URLs for different quality levels.

**Request Model:** [src/models/live.py:4-11]()

```python
{
  "cookie": "",              # Optional
  "proxy": "",               # Optional
  "source": false,           # Optional
  "web_rid": "7328819149889506596"  # Required: Live room web_rid
}
```

**Response includes:** Stream URLs (FLV/HLS), streamer nickname, viewer count, title, live status.

**Implementation:** [src/application/main_server.py:302-322]()

**Sources:** [src/application/main_server.py:286-322](), [src/models/live.py:4-11]()

#### Comment and Reply Data

**Endpoint:** `POST /douyin/comment`

Collects comments from a video, with optional reply fetching.

**Request Model:** [src/models/comment.py:4-16]()

```python
{
  "cookie": "",              # Optional
  "proxy": "",               # Optional
  "source": false,           # Optional
  "detail_id": "7328819149889506596",  # Required
  "pages": 5,                # Optional: Max requests
  "cursor": 0,               # Optional
  "count": 20,               # Optional: Comments per page
  "count_reply": 3,          # Optional: Replies per comment
  "reply": false             # Optional: Fetch all replies
}
```

**Endpoint:** `POST /douyin/reply`

Fetches replies to a specific comment.

**Request Model:** [src/models/reply.py:4-11]()

```python
{
  "cookie": "",              # Optional
  "proxy": "",               # Optional
  "source": false,           # Optional
  "detail_id": "7328819149889506596",    # Required
  "comment_id": "7329041234567890123",   # Required
  "pages": 5,                # Optional
  "cursor": 0,               # Optional
  "count": 20                # Optional
}
```

**Implementation:** [src/application/main_server.py:345-360](), [src/application/main_server.py:382-394]()

**Sources:** [src/application/main_server.py:324-394](), [src/models/comment.py:4-16](), [src/models/reply.py:4-11]()

#### Search Endpoints

Four search types are supported, each with platform-specific filtering options:

**1. General Search:** `POST /douyin/search/general`

**Request Model:** [src/models/search.py:38-80]()

```python
{
  "keyword": "search term",     # Required
  "offset": 0,                  # Optional: Starting page
  "count": 10,                  # Optional: Results per page (≥5)
  "pages": 1,                   # Optional: Total pages (>0)
  "sort_type": 0,               # Optional: 0=综合 1=最新 2=最热
  "publish_time": 0,            # Optional: 0=不限 1=一天内 7=一周内 180=半年内
  "duration": 0,                # Optional: 0=不限 1=1分钟内 2=1-5分钟 3=5分钟+
  "search_range": 0,            # Optional: 0=不限 1=标题 2=描述 3=标题+描述
  "content_type": 0             # Optional: 0=不限 1=视频 2=图文
}
```

**2. Video Search:** `POST /douyin/search/video`

Similar to general search but without `content_type` parameter [src/models/search.py:82-114]()

**3. User Search:** `POST /douyin/search/user`

**Request Model:** [src/models/search.py:116-137]()

```python
{
  "keyword": "user name",
  "offset": 0,
  "count": 10,
  "pages": 1,
  "douyin_user_fans": 0,    # 0=不限 1=1千以下 2=1千-5万 3=5万-10万 4=10万-50万 5=50万+
  "douyin_user_type": 0     # 0=不限 1=普通用户 2=认证用户 3=企业认证
}
```

**4. Live Search:** `POST /douyin/search/live`

Basic search without filtering [src/models/search.py:139-141]()

**Implementation:** All search endpoints delegate to `handle_search` [src/application/main_server.py:646-658]()

**Sources:** [src/application/main_server.py:396-507](), [src/models/search.py:15-141]()

### TikTok Endpoints

TikTok endpoints mirror Douyin functionality with platform-specific adaptations:

| Douyin Endpoint | TikTok Endpoint | Differences |
|----------------|-----------------|-------------|
| `/douyin/share` | `/tiktok/share` | Uses `ExtractorTikTok` instead of `LinkExtractor` |
| `/douyin/detail` | `/tiktok/detail` | Same structure, different API backend |
| `/douyin/account` | `/tiktok/account` | Uses `secUid` instead of `sec_user_id` |
| `/douyin/mix` | `/tiktok/mix` | Only accepts `mix_id` (no `detail_id` option) |
| `/douyin/live` | `/tiktok/live` | Uses `room_id` instead of `web_rid` |

**TikTok Account Request:** [src/models/account.py:22-37]()

```python
{
  "sec_user_id": "MS4wLjABAA...",  # TikTok uses "secUid"
  "tab": "post",                    # "post" or "favorite"
  # ... other parameters same as Douyin
}
```

**TikTok Mix Request:** [src/models/mix.py:13-19]()

```python
{
  "mix_id": "7300861564419998765",  # Required (no detail_id option)
  # ... other parameters same as Douyin
}
```

**TikTok Live Request:** [src/models/live.py:14-21]()

```python
{
  "room_id": "7328819149889506596",  # Required (different from web_rid)
  # ... other parameters same as Douyin
}
```

**Implementation:** All TikTok endpoints set `tiktok=True` when calling shared handler functions [src/application/main_server.py:557](), [src/application/main_server.py:583](), [src/application/main_server.py:605](), [src/application/main_server.py:637-644]()

**Sources:** [src/application/main_server.py:509-644](), [src/models/account.py:22-37](), [src/models/mix.py:13-19](), [src/models/live.py:14-21]()

### Configuration Endpoints

#### Get Settings

**Endpoint:** `GET /settings`

Returns complete current configuration from `settings.json`.

**Response Model:** [src/models/settings.py:65-113]()

Returns all configured parameters including account URLs, folder settings, download options, cookies, proxy settings, and browser info.

**Implementation:** [src/application/main_server.py:154-162]()

**Sources:** [src/application/main_server.py:154-162](), [src/models/settings.py:65-113]()

#### Update Settings

**Endpoint:** `POST /settings`

Updates configuration parameters. Only provided fields are updated; others remain unchanged.

**Request Model:** Same as GET response, but all fields are optional [src/models/settings.py:65-113]()

```python
{
  "download": true,           # Enable/disable downloads
  "chunk": 2048,              # Download chunk size in KB
  "max_retry": 5,             # Max download retries
  "proxy": "http://127.0.0.1:7890",  # Update proxy
  # ... any other settings to update
}
```

**Implementation:** [src/application/main_server.py:133-152]()

Updates are persisted to `settings.json` via `set_settings_data` [src/config/parameter.py]().

**Sources:** [src/application/main_server.py:133-152](), [src/models/settings.py:65-113]()

## Request and Response Models

### Request Model Hierarchy

```mermaid
graph TB
    BASE[APIModel<br/>BaseModel]
    BASE_SEARCH[BaseSearch<br/>APIModel]
    
    BASE --> DETAIL[Detail]
    BASE --> DETAIL_TK[DetailTikTok]
    BASE --> ACCOUNT[Account]
    BASE --> ACCOUNT_TK[AccountTiktok]
    BASE --> MIX[Mix]
    BASE --> MIX_TK[MixTikTok]
    BASE --> LIVE[Live]
    BASE --> LIVE_TK[LiveTikTok]
    BASE --> COMMENT[Comment]
    BASE --> REPLY[Reply]
    
    BASE_SEARCH --> GEN_SEARCH[GeneralSearch]
    BASE_SEARCH --> VID_SEARCH[VideoSearch]
    BASE_SEARCH --> USER_SEARCH[UserSearch]
    BASE_SEARCH --> LIVE_SEARCH[LiveSearch]
    
    BASE -.-> SHORT[ShortUrl]
    BASE -.-> SETTINGS[Settings]
```

**Diagram: Pydantic Model Inheritance**

All API request models inherit from `APIModel` [src/models/base.py:4-11](), which extends Pydantic's `BaseModel` with common optional fields:

```python
class APIModel(BaseModel):
    cookie: str = ""
    proxy: str = ""
    source: bool = False
```

- **`cookie`**: Platform-specific authentication cookie
- **`proxy`**: HTTP/HTTPS/SOCKS proxy for the request
- **`source`**: If `True`, returns raw API response instead of normalized data

Search models inherit from `BaseSearch` [src/models/search.py:15-36](), which adds:
- **`keyword`**: Search term (required, validated non-empty)
- **`pages`**: Maximum pages to fetch (>0)
- **`offset`**: Starting page offset (≥0)
- **`count`**: Results per page (≥5)

**Sources:** [src/models/base.py:4-11](), [src/models/search.py:15-36](), [src/models/__init__.py:1-36]()

### Response Models

#### DataResponse

Standard response format for all data-fetching endpoints [src/models/response.py:6-16]():

```python
{
  "message": "获取数据成功！",       # Human-readable status message
  "data": {...} or [{...}],          # Single dict or list of dicts
  "params": {...},                   # Echo of request parameters
  "time": "2024-01-15 10:30:45"     # Response timestamp (computed)
}
```

The `time` field is a computed property [src/models/response.py:11-15]() that automatically generates the current timestamp.

**Sources:** [src/models/response.py:6-16]()

#### UrlResponse

Response format for URL resolution endpoints [src/models/response.py:18-28]():

```python
{
  "message": "请求链接成功！",
  "url": "https://www.douyin.com/video/...",  # Resolved URL or null
  "params": {...},
  "time": "2024-01-15 10:30:45"
}
```

**Sources:** [src/models/response.py:18-28]()

### Response Generation Pattern

```mermaid
graph LR
    HANDLER["Endpoint Handler"] --> CHECK{"Data<br/>Retrieved?"}
    CHECK -->|Yes| SUCCESS["success_response()"]
    CHECK -->|No| FAIL["failed_response()"]
    
    SUCCESS --> DATA_RESP["DataResponse<br/>message='获取数据成功！'<br/>data={...}"]
    FAIL --> DATA_RESP_FAIL["DataResponse<br/>message='获取数据失败！'<br/>data=null"]
```

**Diagram: Response Generation Flow**

Helper methods standardize response creation:

**`success_response`** [src/application/main_server.py:702-712]():
```python
def success_response(extract, data: dict | list[dict], message: str = None):
    return DataResponse(
        message=message or _("获取数据成功！"),
        data=data,
        params=extract.model_dump(),
    )
```

**`failed_response`** [src/application/main_server.py:714-723]():
```python
def failed_response(extract, message: str = None):
    return DataResponse(
        message=message or _("获取数据失败！"),
        data=None,
        params=extract.model_dump(),
    )
```

**Sources:** [src/application/main_server.py:702-723]()

## Data Processing Pipeline

### API Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI
    participant TokenDep as token_dependency
    participant Handler as Endpoint Handler
    participant Core as TikTok Core
    participant API as Platform API
    participant Extractor
    
    Client->>FastAPI: POST /douyin/detail
    FastAPI->>TokenDep: Validate token header
    TokenDep->>FastAPI: ✓ Valid
    FastAPI->>Handler: Extract Pydantic model
    Handler->>Core: deal_account_detail()
    Core->>API: Account API request
    API->>Core: Raw JSON response
    Core->>Extractor: Normalize data
    Extractor->>Core: Structured dict
    Core->>Handler: Return data
    Handler->>FastAPI: DataResponse
    FastAPI->>Client: JSON response
```

**Diagram: Complete API Request Sequence**

### Source Data Mode

When `source=true` in request parameters, the API returns raw platform responses without normalization:

**Normal Mode** (default):
1. Fetch raw API data
2. Pass through `Extractor.run()` for normalization
3. Apply date filtering, custom rules
4. Return standardized data structure

**Source Mode** (`source=true`):
1. Fetch raw API data
2. Return immediately without processing
3. Client receives original platform JSON structure

Implementation example in `handle_detail` [src/application/main_server.py:667-677]():

```python
if data := await self._handle_detail(
    [extract.detail_id],
    tiktok,
    record,
    True,
    extract.source,  # Pass source flag
    extract.cookie,
    extract.proxy,
):
    return self.success_response(extract, data[0])
```

**Sources:** [src/application/main_server.py:660-677]()

## Server Configuration

### Environment Variables and Constants

Configuration constants are defined in [src/custom/__init__.py]():

| Constant | Default Value | Purpose |
|----------|---------------|---------|
| `SERVER_HOST` | `"0.0.0.0"` | Bind address (LAN access enabled) |
| `SERVER_PORT` | `5555` | Server port |
| `VERSION_BETA` | `False` | Enable debug mode |

**LAN Access:** The default `0.0.0.0` binding allows access from any network interface. For localhost-only, set to `"127.0.0.1"`.

**Sources:** [src/custom/__init__.py:11-13]()

### Startup Configuration

The server is launched through `run_server` [src/application/main_server.py:82-101]():

```python
async def run_server(self, host=SERVER_HOST, port=SERVER_PORT, log_level="info"):
    self.server = FastAPI(
        debug=VERSION_BETA,
        title="DouK-Downloader",
        version=__VERSION__,
    )
    self.setup_routes()
    config = Config(
        self.server,
        host=host,
        port=port,
        log_level=log_level,
    )
    server = Server(config)
    await server.serve()
```

**Log Levels:** `"critical"`, `"error"`, `"warning"`, `"info"`, `"debug"`, `"trace"`

**Sources:** [src/application/main_server.py:82-101]()

### Integration with Main Application

The API server is instantiated in the main application flow:

```mermaid
graph TD
    MAIN["main.py<br/>Application Entry"] --> INIT["Initialize Parameter<br/>Initialize Database"]
    INIT --> SELECT{"User Selection"}
    SELECT -->|Option 3| API["APIServer Instance"]
    SELECT -->|Option 1| TERM["TikTok Terminal"]
    SELECT -->|Option 2| CLIP["ClipboardMonitor"]
    
    API --> CREATE["APIServer()<br/>server_mode=True"]
    CREATE --> RUN["run_server()"]
    RUN --> UVICORN["Uvicorn Server<br/>Port 5555"]
```

**Diagram: API Server Initialization in Application Context**

The `APIServer` is initialized with `server_mode=True` [src/application/main_server.py:59](), which:
- Disables interactive console prompts
- Disables progress bars in API module [src/interface/template.py]()
- Returns data structures instead of writing to disk

**Sources:** [src/application/main_server.py:54-66](), [src/application/main_terminal.py:108-116]()

## Integration with Core Components

### Inherited Functionality

```mermaid
graph TB
    subgraph "APIServer Methods"
        API_DETAIL["handle_detail()"]
        API_ACCOUNT["handle_account()"]
        API_SEARCH["handle_search()"]
        API_LIVE["handle_live()"]
    end
    
    subgraph "TikTok Class Methods<br/>Inherited"
        DEAL_DETAIL["deal_account_detail()"]
        DEAL_MIX["deal_mix_detail()"]
        DEAL_SEARCH["deal_search_data()"]
        GET_LIVE["get_live_data()"]
        GET_LIVE_TK["get_live_data_tiktok()"]
        HANDLE_DETAIL["_handle_detail()"]
    end
    
    subgraph "Core Components"
        ACCOUNT["Account Interface"]
        ACCOUNT_TK["AccountTikTok Interface"]
        DETAIL["Detail Interface"]
        DETAIL_TK["DetailTikTok Interface"]
        EXTRACTOR_OBJ["Extractor Instance"]
        DOWNLOADER_OBJ["Downloader Instance"]
    end
    
    API_DETAIL --> HANDLE_DETAIL
    API_ACCOUNT --> DEAL_DETAIL
    API_SEARCH --> DEAL_SEARCH
    API_LIVE --> GET_LIVE
    API_LIVE --> GET_LIVE_TK
    
    DEAL_DETAIL --> ACCOUNT
    DEAL_DETAIL --> ACCOUNT_TK
    HANDLE_DETAIL --> DETAIL
    HANDLE_DETAIL --> DETAIL_TK
    HANDLE_DETAIL --> EXTRACTOR_OBJ
    DEAL_DETAIL --> EXTRACTOR_OBJ
    DEAL_SEARCH --> EXTRACTOR_OBJ
```

**Diagram: APIServer Integration with Core Processing Methods**

The `APIServer` leverages all terminal mode functionality through inheritance:

**Link Processing:**
- `self.links` [src/application/main_terminal.py:117]() - Douyin link extractor
- `self.links_tiktok` [src/application/main_terminal.py:118]() - TikTok link extractor

**Data Acquisition:**
- `deal_account_detail()` [src/application/main_terminal.py:538-615]() - Fetches and processes account data
- `deal_mix_detail()` - Fetches mix/collection data
- `deal_search_data()` - Performs search operations
- `get_live_data()` [src/application/main_terminal.py:1120-1135]() - Fetches live stream info
- `_handle_detail()` [src/application/main_terminal.py:1057-1090]() - Processes video details

**Data Processing:**
- `self.extractor` [src/application/main_terminal.py:123]() - Normalizes raw API responses
- `self.downloader` [src/application/main_terminal.py:119-122]() - Manages file downloads (disabled in API mode)

**Sources:** [src/application/main_server.py:54-66](), [src/application/main_terminal.py:100-141]()

### API Mode Behavioral Differences

When `api=True` is passed to processing methods [src/application/main_terminal.py:547](), [src/application/main_terminal.py:609]():

1. **No file downloads**: The `Downloader` is not invoked
2. **No progress logging**: `RecordManager` operates in blank mode [src/application/main_terminal.py:755-757]()
3. **Direct data return**: Extracted data is returned as Python dicts instead of being written to storage
4. **No cache updates**: Cache manager is not invoked [src/application/main_terminal.py:783-790]()

This allows the API to return data structures for external processing while the same core methods are used in terminal mode for full download workflows.

**Sources:** [src/application/main_terminal.py:714-803]()

## OpenAPI Documentation

FastAPI automatically generates interactive API documentation accessible at runtime:

**Swagger UI:** `http://host:port/docs`
- Interactive interface for testing endpoints
- Auto-generated from Pydantic models and endpoint decorators

**ReDoc:** `http://host:port/redoc`
- Alternative documentation interface
- Cleaner presentation of endpoint details

**OpenAPI Schema:** `http://host:port/openapi.json`
- Machine-readable API specification
- Used by code generators and API clients

All endpoint descriptions, parameter details, and examples in the decorators [src/application/main_server.py:104-109](), [src/application/main_server.py:164-177]() are rendered in the documentation interface.

**Sources:** [src/application/main_server.py:103-645]()

---

# Page: Clipboard Monitor

# Clipboard Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)

</details>



The Clipboard Monitor is an automated background processing mode that continuously monitors the system clipboard for Douyin and TikTok work links, automatically extracts content identifiers, and downloads associated media files without user intervention. This mode eliminates the need for manual link input by detecting and processing links as they are copied to the clipboard.

For interactive command-line operations, see [Terminal Interface](#4.1). For programmatic access, see [Web API](#4.2).

---

## Architecture Overview

The Clipboard Monitor implements an event-driven architecture with asynchronous task queues for parallel processing of platform-specific links.

```mermaid
graph TB
    subgraph "Initialization"
        ClipboardMonitor["ClipboardMonitor"]
        TikTok["TikTok (base class)"]
        Parameter["Parameter"]
        Database["Database"]
    end
    
    subgraph "Control Layer"
        EventClipboard["event_clipboard: Event"]
        ClipboardCache["clipboard_cache: str"]
    end
    
    subgraph "Processing Queues"
        QueueDY["queue_dy: Queue<br/>Douyin Links"]
        QueueTK["queue_tk: Queue<br/>TikTok Links"]
    end
    
    subgraph "Core Tasks"
        CheckClipboard["check_clipboard()<br/>Monitors clipboard changes"]
        CheckLink["check_link()<br/>Platform detection"]
        DealTasks["deal_tasks()<br/>Douyin processor"]
        DealTasksTikTok["deal_tasks_tiktok()<br/>TikTok processor"]
    end
    
    subgraph "Link Extraction"
        LinksExtractor["LinkExtractor<br/>Douyin"]
        LinksTikTok["ExtractorTikTok<br/>TikTok"]
    end
    
    subgraph "Download Pipeline"
        HandleDetail["_handle_detail()"]
        Downloader["Downloader"]
        RecordManager["RecordManager"]
    end
    
    ClipboardMonitor --> TikTok
    ClipboardMonitor --> EventClipboard
    ClipboardMonitor --> ClipboardCache
    ClipboardMonitor --> QueueDY
    ClipboardMonitor --> QueueTK
    
    ClipboardMonitor --> CheckClipboard
    ClipboardMonitor --> DealTasks
    ClipboardMonitor --> DealTasksTikTok
    
    CheckClipboard --> CheckLink
    CheckLink --> QueueDY
    CheckLink --> QueueTK
    
    DealTasks --> QueueDY
    DealTasks --> LinksExtractor
    DealTasks --> HandleDetail
    
    DealTasksTikTok --> QueueTK
    DealTasksTikTok --> LinksTikTok
    DealTasksTikTok --> HandleDetail
    
    HandleDetail --> Downloader
    HandleDetail --> RecordManager
    
    EventClipboard -.->|"controls"| CheckClipboard
    EventClipboard -.->|"controls"| DealTasks
    EventClipboard -.->|"controls"| DealTasksTikTok
```

**Sources**: [src/application/main_monitor.py:1-151](), [README.md:72]()

---

## Core Components

### ClipboardMonitor Class

The `ClipboardMonitor` class extends `TikTok` and implements the clipboard monitoring functionality.

| Component | Type | Purpose |
|-----------|------|---------|
| `event_clipboard` | `asyncio.Event` | Controls lifecycle of monitoring tasks |
| `clipboard_cache` | `str` | Stores last clipboard content to detect changes |
| `queue_dy` | `asyncio.Queue` | Queue for Douyin links pending processing |
| `queue_tk` | `asyncio.Queue` | Queue for TikTok links pending processing |

**Initialization**: [src/application/main_monitor.py:15-30]()

```python
def __init__(
    self,
    parameter: "Parameter",
    database: "Database",
    server_mode: bool = True,
):
    super().__init__(parameter, database, server_mode)
    self.event_clipboard = Event()
    self.clipboard_cache = ""
    self.queue_dy = Queue()
    self.queue_tk = Queue()
```

The constructor initializes control mechanisms (`event_clipboard`, `clipboard_cache`) and creates separate asynchronous queues for each platform, enabling concurrent processing.

**Sources**: [src/application/main_monitor.py:15-30]()

---

## Execution Flow

The monitor operates through three concurrent asynchronous tasks orchestrated by `asyncio.gather()`.

```mermaid
sequenceDiagram
    participant User
    participant run
    participant start_listener
    participant check_clipboard
    participant check_link
    participant queue_dy
    participant queue_tk
    participant deal_tasks
    participant deal_tasks_tiktok
    
    User->>run: Start monitor
    run->>start_listener: Initialize
    start_listener->>start_listener: Copy("") to clear clipboard
    start_listener->>start_listener: event_clipboard.clear()
    
    par Concurrent Tasks
        start_listener->>check_clipboard: Spawn task
        start_listener->>deal_tasks: Spawn task
        start_listener->>deal_tasks_tiktok: Spawn task
    end
    
    loop Every 1 second
        check_clipboard->>check_clipboard: c = paste()
        alt c == "close"
            check_clipboard->>start_listener: stop_listener()
        else c != clipboard_cache
            check_clipboard->>check_clipboard: clipboard_cache = c
            check_clipboard->>check_link: create_task(check_link(c))
        end
    end
    
    check_link->>check_link: links = text.split()
    loop For each link
        alt "douyin" in link
            check_link->>queue_dy: put(link)
        else "tiktok" in link
            check_link->>queue_tk: put(link)
        end
    end
    
    loop While not event_clipboard.is_set()
        deal_tasks->>queue_dy: get_nowait()
        deal_tasks->>deal_tasks: Extract ID via LinkExtractor
        deal_tasks->>deal_tasks: _handle_detail()
    end
    
    loop While not event_clipboard.is_set()
        deal_tasks_tiktok->>queue_tk: get_nowait()
        deal_tasks_tiktok->>deal_tasks_tiktok: Extract ID via ExtractorTikTok
        deal_tasks_tiktok->>deal_tasks_tiktok: _handle_detail()
    end
```

**Sources**: [src/application/main_monitor.py:32-56](), [src/application/main_monitor.py:62-73]()

### Task Coordination

The `start_listener()` method launches three concurrent tasks using `asyncio.gather()`:

1. **`check_clipboard()`**: Polls clipboard at 1-second intervals
2. **`deal_tasks()`**: Processes Douyin queue
3. **`deal_tasks_tiktok()`**: Processes TikTok queue

[src/application/main_monitor.py:35-56]()

```python
async def start_listener(self, delay: int | float = 1):
    self.console.info(
        _("程序会自动检测并提取剪贴板中的抖音和 TikTok 作品链接...")
    )
    copy("")
    self.event_clipboard.clear()
    await gather(
        self.check_clipboard(delay=delay),
        self.deal_tasks(delay=delay),
        self.deal_tasks_tiktok(delay=delay),
    )
```

**Sources**: [src/application/main_monitor.py:35-56]()

---

## Clipboard Monitoring

### Change Detection Mechanism

The `check_clipboard()` method implements polling-based change detection with caching to avoid duplicate processing.

```mermaid
flowchart TD
    Start["check_clipboard() starts"]
    Wait["sleep(delay=1s)"]
    Poll["c = paste()"]
    CheckClose{"c.lower()<br/>== 'close'?"}
    StopListener["stop_listener()"]
    CheckCache{"c !=<br/>clipboard_cache?"}
    UpdateCache["clipboard_cache = c"]
    CreateTask["create_task(check_link(c))"]
    CheckEvent{"event_clipboard<br/>.is_set()?"}
    End["Task terminates"]
    
    Start --> Poll
    Poll --> CheckClose
    CheckClose -->|Yes| StopListener
    StopListener --> End
    CheckClose -->|No| CheckCache
    CheckCache -->|Yes| UpdateCache
    UpdateCache --> CreateTask
    CreateTask --> Wait
    CheckCache -->|No| Wait
    Wait --> CheckEvent
    CheckEvent -->|No| Poll
    CheckEvent -->|Yes| End
```

[src/application/main_monitor.py:62-73]()

The method uses `pyperclip.paste()` to read clipboard content and compares against `clipboard_cache`. If content differs, it spawns an asynchronous task via `create_task()` to process the new content without blocking the polling loop.

**Special Control**: Setting clipboard to `"close"` triggers `stop_listener()`, which sets `event_clipboard` to terminate all tasks.

**Sources**: [src/application/main_monitor.py:62-73](), [src/application/main_monitor.py:58-60]()

---

## Link Detection and Routing

The `check_link()` method performs platform detection and queue routing.

[src/application/main_monitor.py:75-86]()

```python
async def check_link(self, text: str):
    links = text.split()
    for i in links:
        if "douyin" in i:
            self.console.debug(f"处理抖音链接: {i}")
            await self.queue_dy.put(i)
        elif "tiktok" in i:
            self.console.debug(f"处理 TikTok 链接: {i}")
            await self.queue_tk.put(i)
```

### Detection Algorithm

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | `text.split()` | Splits clipboard content by whitespace to extract individual links |
| 2 | `"douyin" in link` | Simple substring matching for Douyin platform |
| 3 | `"tiktok" in link` | Simple substring matching for TikTok platform |
| 4 | `await queue_dy.put(link)` | Enqueues Douyin links to `queue_dy` |
| 5 | `await queue_tk.put(link)` | Enqueues TikTok links to `queue_tk` |

This approach supports multiple links in a single clipboard operation (e.g., pasting multiple links separated by spaces/newlines).

**Sources**: [src/application/main_monitor.py:75-86]()

---

## Queue Processing

Both platforms use the same processing pattern implemented by `_deal_tasks()`, called by platform-specific wrappers.

### Platform-Specific Wrappers

[src/application/main_monitor.py:88-110]()

```python
async def deal_tasks(self, delay: int | float = 1):
    await self._deal_tasks(
        self.parameter.douyin_platform,
        self.queue_dy,
        self.links,
        False,
        delay,
    )

async def deal_tasks_tiktok(self, delay: int | float = 1):
    await self._deal_tasks(
        self.parameter.tiktok_platform,
        self.queue_tk,
        self.links_tiktok,
        True,
        delay,
    )
```

### Unified Processing Logic

```mermaid
flowchart TD
    Start["_deal_tasks() starts"]
    CheckEnable{"enable<br/>parameter?"}
    Return["Return immediately"]
    InitLogger["Initialize RecordManager<br/>blank=True"]
    CheckCondition{"event_clipboard.is_set()<br/>OR queue.qsize() > 0?"}
    TryGet["queue.get_nowait()"]
    ExtractID["link_object.run(url)"]
    CheckID{"ID extraction<br/>successful?"}
    LogWarning["logger.warning()"]
    HandleDetail["_handle_detail(id, tiktok, record)"]
    Sleep["sleep(delay)"]
    End["Task terminates"]
    
    Start --> CheckEnable
    CheckEnable -->|No| Return
    CheckEnable -->|Yes| InitLogger
    InitLogger --> CheckCondition
    CheckCondition -->|No| End
    CheckCondition -->|Yes| TryGet
    TryGet --> ExtractID
    ExtractID --> CheckID
    CheckID -->|No| LogWarning
    CheckID -->|Yes| HandleDetail
    LogWarning --> Sleep
    HandleDetail --> Sleep
    Sleep --> CheckCondition
```

[src/application/main_monitor.py:112-136]()

**Key Features**:

1. **Enable Check**: Respects `self.parameter.douyin_platform` and `self.parameter.tiktok_platform` flags to conditionally enable processing
2. **Queue Draining**: Continues processing queue even after `event_clipboard.is_set()` to ensure all enqueued items are handled
3. **Non-blocking Get**: Uses `queue.get_nowait()` with `suppress(QueueEmpty)` to avoid blocking
4. **Link Extraction**: Delegates to platform-specific extractors (`self.links` or `self.links_tiktok`)
5. **Download Pipeline**: Calls `_handle_detail()` inherited from `TikTok` base class

**Sources**: [src/application/main_monitor.py:112-136]()

---

## Integration with Download Pipeline

The monitor integrates with the shared download infrastructure through the `TikTok` base class.

```mermaid
graph LR
    subgraph "ClipboardMonitor"
        DealTasks["_deal_tasks()"]
    end
    
    subgraph "TikTok Base Class"
        HandleDetail["_handle_detail()"]
        Extractor["Extractor"]
        Downloader["Downloader"]
        RecordManager["RecordManager"]
    end
    
    subgraph "Storage Layer"
        Logger["BaseLogger/CSVLogger/<br/>XLSXLogger/SQLiteLogger"]
        FileSystem["File System"]
    end
    
    DealTasks -->|"Inherited method"| HandleDetail
    HandleDetail -->|"Extract metadata"| Extractor
    HandleDetail -->|"Download files"| Downloader
    HandleDetail -->|"Record metadata"| RecordManager
    RecordManager --> Logger
    Downloader --> FileSystem
```

### RecordManager Initialization

[src/application/main_monitor.py:122]()

```python
root, params, logger = self.record.run(self.parameter, blank=True)
async with logger(root, console=self.console, **params) as record:
    # ... processing loop
```

The `blank=True` parameter disables automatic folder naming for batch operations, as clipboard monitor downloads are treated as individual operations rather than batch downloads.

### _handle_detail() Method

Inherited from [src/application/main_terminal.py:1441-1504](), this method:

1. Validates work IDs
2. Calls platform-specific API clients (`Detail` or `DetailTikTok`)
3. Extracts metadata via `Extractor.run()`
4. Records data via `RecordManager`
5. Initiates downloads via `Downloader.run()`

**Sources**: [src/application/main_monitor.py:122-136](), [src/application/main_terminal.py:1441-1504]()

---

## Control and Termination

The monitor provides multiple termination methods to ensure graceful shutdown.

### Termination Triggers

| Method | Trigger | Implementation |
|--------|---------|----------------|
| Keyboard Interrupt | User presses `Ctrl+C` | Handled by Python's signal mechanism |
| Clipboard Command | User copies `"close"` to clipboard | Detected in `check_clipboard()` at [src/application/main_monitor.py:68-69]() |
| Programmatic | External code calls `stop_listener()` | Sets `event_clipboard` at [src/application/main_monitor.py:60]() |

### Shutdown Sequence

[src/application/main_monitor.py:58-60]()

```python
async def stop_listener(self):
    self.console.debug("停止监听剪贴板！")
    self.event_clipboard.set()
```

Setting `event_clipboard` terminates all three concurrent tasks:

1. **`check_clipboard()`**: Exits polling loop at [src/application/main_monitor.py:67]()
2. **`deal_tasks()`**: Exits after draining `queue_dy` at [src/application/main_monitor.py:124]()
3. **`deal_tasks_tiktok()`**: Exits after draining `queue_tk` at [src/application/main_monitor.py:124]()

**Sources**: [src/application/main_monitor.py:58-73](), [src/application/main_monitor.py:124]()

---

## Configuration

The monitor respects configuration parameters from the `Parameter` object.

### Platform Enable Flags

[src/application/main_monitor.py:93](), [src/application/main_monitor.py:105]()

- **`self.parameter.douyin_platform`**: Boolean flag to enable/disable Douyin processing
- **`self.parameter.tiktok_platform`**: Boolean flag to enable/disable TikTok processing

If a platform is disabled, the corresponding `_deal_tasks()` invocation returns immediately without processing the queue.

### Polling Interval

The `delay` parameter (default: `1` second) controls:

- Clipboard polling frequency in `check_clipboard()`
- Queue processing delay in `deal_tasks()` and `deal_tasks_tiktok()`

This can be adjusted when calling `start_listener(delay=...)`.

### Inherited Configuration

As a subclass of `TikTok`, the monitor inherits all configuration from [src/application/main_terminal.py:103-141](), including:

- Download settings (`self.parameter.chunk`, `self.parameter.max_size`)
- Storage formats (`self.parameter.storage_format`)
- Folder organization (`self.parameter.folder_mode`, `self.parameter.name_format`)
- Proxy settings (`self.parameter.proxy`, `self.parameter.proxy_tiktok`)
- Cookie settings (for authenticated requests)

**Sources**: [src/application/main_monitor.py:93](), [src/application/main_monitor.py:105](), [src/application/main_terminal.py:103-141]()

---

## Usage

### Starting the Monitor

The monitor is typically invoked through the main menu system at [src/application/TikTokDownloader.py:125-127]():

```python
async def run_monitor(self):
    async with ClipboardMonitor(
        self.parameter,
        self.database,
    ) as monitor:
        await monitor.run(self.run_command)
```

### User Workflow

1. **Launch**: Select Monitor Mode from main menu (option typically shown in terminal interface)
2. **Monitor Active**: Console displays message: "程序会自动检测并提取剪贴板中的抖音和 TikTok 作品链接..." (Program will automatically detect and extract Douyin and TikTok work links from clipboard...)
3. **Copy Links**: User copies Douyin or TikTok links to clipboard from any source
4. **Automatic Processing**: Links are automatically detected, IDs extracted, and downloads initiated
5. **Termination**: Copy `"close"` to clipboard or press `Ctrl+C`

### Multiple Links

The monitor supports batch processing by copying multiple links separated by whitespace:

```
https://www.douyin.com/video/1234567890
https://www.tiktok.com/@user/video/9876543210
https://www.douyin.com/video/1111111111
```

Each link is independently queued and processed concurrently.

**Sources**: [src/application/main_monitor.py:35-56](), [README.md:40-42]()

---

## Relationship to Other Modes

The Clipboard Monitor is one of three operational modes:

| Mode | Launch Method | Input Method | Use Case |
|------|---------------|--------------|----------|
| **Clipboard Monitor** ([#4.3](#4.3)) | `run_monitor()` | Automatic clipboard detection | Background automation, minimal user interaction |
| **Terminal Interface** ([#4.1](#4.1)) | `run_terminal()` | Interactive CLI prompts | Manual control, batch operations via config files |
| **Web API** ([#4.2](#4.2)) | `run_server()` | HTTP requests to FastAPI endpoints | Programmatic access, integration with external systems |

All three modes share the same data acquisition pipeline ([#5](#5)), download infrastructure ([#6](#6)), and storage layer ([#7](#7)).

**Sources**: [README.md:80-100](), High-level diagrams

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)

</details>



## Purpose and Scope

This document describes the Web UI operational mode of DouK-Downloader, a graphical web-based interface for interacting with the application. **Note: The Web UI mode is currently disabled and under refactoring.** The codebase has been restructured, and this mode has not yet been updated to work with the new architecture.

For information about the RESTful API interface, see [Web API](#4.2). For information about command-line interaction, see [Terminal Interface](#4.1). For information about automated clipboard processing, see [Clipboard Monitor](#4.3).

**Sources:** [README.md:90-92](), [README_EN.md:91-94]()

---

## Current Status

The Web UI mode is **not operational** in the current version of DouK-Downloader. While the feature is listed in the project's capabilities and appears in the main menu, it is currently disabled pending completion of refactoring work to align it with the restructured codebase.

### Status Summary

| Aspect | Status |
|--------|--------|
| **Feature Availability** | Disabled |
| **Code Status** | Requires update for refactored architecture |
| **Timeline** | To be reopened after future development |
| **Recommended Alternative** | Use Web API mode at `http://127.0.0.1:5555` |

**Sources:** [README.md:90-92](), [README_EN.md:91-94]()

---

## Web UI in System Architecture

The following diagram shows how the Web UI fits into the overall application architecture and its relationship to other operational modes:

```mermaid
graph TB
    subgraph "Entry Points"
        MainPy["main.py"]
        Docker["Docker Container"]
    end
    
    subgraph "Core Orchestrator"
        TikTokDownloader["TikTokDownloader Class"]
    end
    
    subgraph "Operational Modes"
        Terminal["Terminal Mode<br/>Interactive CLI"]
        Monitor["Monitor Mode<br/>Clipboard Automation"]
        WebAPI["Web API Mode<br/>FastAPI Server<br/>Port 5555"]
        WebUI["Web UI Mode<br/>DISABLED<br/>Under Refactoring"]
    end
    
    subgraph "Backend Services"
        Pipeline["Data Acquisition Pipeline"]
        Storage["Storage Layer"]
    end
    
    MainPy --> TikTokDownloader
    Docker --> MainPy
    
    TikTokDownloader --> Terminal
    TikTokDownloader --> Monitor
    TikTokDownloader --> WebAPI
    TikTokDownloader -.->|"Disabled"| WebUI
    
    Terminal --> Pipeline
    Monitor --> Pipeline
    WebAPI --> Pipeline
    WebUI -.->|"Would use"| Pipeline
    
    Pipeline --> Storage
    
    style WebUI fill:#lightgray,stroke-dasharray: 5 5
```

**Diagram: Web UI Position in Application Architecture**

The Web UI mode was designed as one of four operational modes orchestrated by the `TikTokDownloader` class. Unlike the Web API mode which exposes RESTful endpoints for programmatic access, the Web UI was intended to provide a graphical browser-based interface for human users.

**Sources:** [README.md:90-92](), Diagram 1 from system overview

---

## Conceptual Design

### Intended Functionality

The Web UI mode was designed to provide a browser-based graphical interface offering similar functionality to the Terminal mode but with improved usability for users who prefer GUI interactions over command-line interfaces.

```mermaid
graph LR
    subgraph "User Access"
        Browser["Web Browser"]
    end
    
    subgraph "Web UI Layer (Disabled)"
        Frontend["HTML/CSS/JavaScript<br/>User Interface"]
        WebServer["Web Server<br/>HTTP Handler"]
    end
    
    subgraph "Application Core"
        TikTokDownloader["TikTokDownloader<br/>Orchestrator"]
        Functions["Download Functions<br/>Account/Link/Live/Search"]
    end
    
    Browser -->|"HTTP Requests"| Frontend
    Frontend --> WebServer
    WebServer -.->|"Would invoke"| TikTokDownloader
    TikTokDownloader -.-> Functions
    
    style Frontend fill:#lightgray,stroke-dasharray: 5 5
    style WebServer fill:#lightgray,stroke-dasharray: 5 5
```

**Diagram: Conceptual Web UI Architecture**

Expected features would include:
- Form-based input for URLs and configuration parameters
- Visual display of download progress
- Browsable lists of downloaded content
- Configuration management through web forms
- Account and collection management interfaces

**Sources:** [README.md:45](), [README.md:90-92]()

---

## Comparison with Web API Mode

It is important to distinguish the Web UI mode from the Web API mode, as they serve different purposes despite both being web-based:

| Feature | Web UI Mode | Web API Mode |
|---------|-------------|--------------|
| **Purpose** | Human-friendly graphical interface | Programmatic RESTful API access |
| **Interface Type** | HTML/CSS/JavaScript frontend | JSON request/response endpoints |
| **Current Status** | Disabled | Fully operational |
| **Port** | Unknown (disabled) | Port 5555 |
| **Access Method** | Browser UI | HTTP client (curl, httpx, etc.) |
| **Documentation** | N/A (disabled) | Auto-generated at `/docs` and `/redoc` |
| **Target Audience** | End users | Developers/automation scripts |

While the Web UI mode is disabled, users requiring web-based access should use the **Web API mode** which is fully functional and documented.

**Sources:** [README.md:94-101](), [README_EN.md:96-103]()

---

## Web API as Current Alternative

### Accessing the Web API

Since the Web UI is unavailable, users should use the Web API mode for remote or web-based access:

1. Start the application and select Web API mode from the main menu
2. The server starts on `http://127.0.0.1:5555`
3. Access interactive documentation at:
   - Swagger UI: `http://127.0.0.1:5555/docs`
   - ReDoc: `http://127.0.0.1:5555/redoc`

### Available Endpoints

The Web API provides comprehensive access to all platform operations:

```mermaid
graph TB
    subgraph "Web API Endpoints"
        DouyinDetail["/douyin/detail<br/>Single work details"]
        DouyinAccount["/douyin/account<br/>Account works"]
        DouyinLive["/douyin/live<br/>Live stream URLs"]
        DouyinComment["/douyin/comment<br/>Comment data"]
        DouyinSearch["/douyin/search/*<br/>Search endpoints"]
        
        TikTokDetail["/tiktok/detail<br/>Single work details"]
        TikTokAccount["/tiktok/account<br/>Account works"]
        TikTokLive["/tiktok/live<br/>Live stream URLs"]
    end
    
    subgraph "Client Access"
        HTTPClient["HTTP Client<br/>httpx, requests, curl"]
        Documentation["Interactive Docs<br/>/docs or /redoc"]
    end
    
    HTTPClient --> DouyinDetail
    HTTPClient --> DouyinAccount
    HTTPClient --> DouyinLive
    HTTPClient --> DouyinComment
    HTTPClient --> DouyinSearch
    HTTPClient --> TikTokDetail
    HTTPClient --> TikTokAccount
    HTTPClient --> TikTokLive
    
    Documentation -.->|"Browse"| DouyinDetail
```

**Diagram: Web API Endpoint Structure**

**Sources:** [README.md:94-122](), [README_EN.md:96-124]()

---

## Future Development

### Expected Timeline

The Web UI mode is planned for re-implementation after the core refactoring work is complete. The specific timeline is not published, as development priorities focus on:

1. Maintaining stable Terminal, Web API, and Monitor modes
2. Ensuring dual-platform (Douyin/TikTok) compatibility
3. Updating authentication and anti-bot mechanisms
4. Optimizing the data acquisition pipeline

### Potential Implementation Approach

When re-implemented, the Web UI will likely need to:

```mermaid
graph TB
    subgraph "Frontend Layer"
        HTML["HTML Templates"]
        CSS["CSS Styling"]
        JS["JavaScript<br/>Async Operations"]
    end
    
    subgraph "Backend Integration"
        WebServer["Web Server<br/>Framework TBD"]
        APIBridge["API Bridge<br/>Internal API Calls"]
    end
    
    subgraph "Core Application"
        TikTokDownloader["TikTokDownloader<br/>Async Context Manager"]
        Parameter["Parameter<br/>Configuration"]
        Pipeline["Data Acquisition<br/>Pipeline"]
    end
    
    HTML --> WebServer
    CSS --> WebServer
    JS --> WebServer
    
    WebServer --> APIBridge
    APIBridge --> TikTokDownloader
    TikTokDownloader --> Parameter
    TikTokDownloader --> Pipeline
```

**Diagram: Potential Future Web UI Architecture**

Key technical requirements:
- Integration with async context manager lifecycle (`__aenter__` / `__aexit__`)
- Support for the refactored `Parameter` configuration system
- Compatibility with the dual-platform (Douyin/TikTok) architecture
- Real-time progress updates for downloads
- Session management and authentication state

**Sources:** Diagram 4 from system overview, [README.md:90-92]()

---

## User Guidance

### Recommended Workflow

Until the Web UI is re-enabled, users should choose an operational mode based on their needs:

| Use Case | Recommended Mode | Reference |
|----------|-----------------|-----------|
| Interactive manual downloads | **Terminal Mode** | See [Terminal Interface](#4.1) |
| Automated clipboard monitoring | **Monitor Mode** | See [Clipboard Monitor](#4.3) |
| Remote/programmatic access | **Web API Mode** | See [Web API](#4.2) |
| Script automation | **Web API Mode** | See [Web API](#4.2) |
| LAN/remote GUI access | **Web API + custom UI** | See [Web API](#4.2) |

### Building Custom UI on Web API

Users requiring a graphical interface can build custom frontends using the Web API:

Example using Python and httpx:
```python
from httpx import post

headers = {"token": ""}
data = {
    "detail_id": "0123456789",
    "pages": 2,
}
api = "http://127.0.0.1:5555/douyin/comment"
response = post(api, json=data, headers=headers)
```

This approach allows developers to create custom web UIs, desktop applications, or mobile apps that leverage the full Web API functionality.

**Sources:** [README.md:102-122](), [README_EN.md:104-124]()

---

## Technical Notes

### Main Menu Entry

Despite being disabled, the Web UI option still appears in the main menu system. Selecting it will likely display a message indicating the feature is unavailable or under development.

### Docker Deployment

The Web UI mode, when re-enabled, would need to work within Docker containers. The current Docker setup exposes port 5555 for the Web API, and the Web UI would potentially share this port or use an alternative port configuration.

**Sources:** [README.md:170-190](), [README_EN.md:173-192]()

---

## Migration Notes

### For Previous Users

If you previously used the Web UI in older versions of DouK-Downloader:

1. **Configuration compatibility**: Settings stored in `settings.json` remain compatible; your configuration will work with alternative modes
2. **Cookie management**: Cookie extraction and management can be performed through the Terminal mode
3. **Download history**: Existing download records in the SQLite database remain valid
4. **File organization**: The storage structure has not changed; existing downloaded files remain accessible

### Feature Parity

Most Web UI features are available through alternative modes:

- **Account management**: Use Terminal mode option 5 (Terminal Interactive Mode)
- **Bulk downloads**: Use Terminal mode with configuration files
- **Real-time monitoring**: Use Monitor mode (option 6)
- **Remote access**: Use Web API mode (option 7) with custom client
- **Configuration editing**: Edit `settings.json` directly or use Terminal mode options 9-13

**Sources:** [README.md:132-167](), Diagram 5 from system overview

---

# Page: Data Acquisition Pipeline

# Data Acquisition Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)
- [src/link/extractor.py](src/link/extractor.py)
- [src/link/requester.py](src/link/requester.py)

</details>



## Purpose and Scope

This document describes the complete data acquisition pipeline in TikTokDownloader, covering the flow from URL input through API requests, data extraction, filtering, and file downloads. The pipeline processes content from both Douyin and TikTok platforms through a unified six-stage architecture.

For details on specific pipeline stages, see:
- Link extraction and ID parsing: [Link Extraction](#5.1)
- API request execution and retry logic: [API Request System](#5.2)  
- JSON parsing and metadata extraction: [Data Extraction](#5.3)
- Supported content types: [Content Types](#5.4)
- File download operations: [Content Downloading](#6)
- Storage and persistence: [Data Management](#7)

---

## Pipeline Architecture

The data acquisition pipeline consists of six sequential stages that transform user input URLs into downloaded files with structured metadata. Each stage is implemented by dedicated components that handle platform-specific variations between Douyin and TikTok.

### Pipeline Flow Diagram

```mermaid
graph TD
    Input["User Input<br/>(URLs/Links)"]
    LinkExtract["Link Processing<br/>Extractor/ExtractorTikTok"]
    Requester["URL Resolution<br/>Requester"]
    IDExtract["ID Extraction<br/>Regex Patterns"]
    
    APILayer["API Request Layer<br/>(See Page 5.2)"]
    
    JSONParse["JSON Response<br/>Parser"]
    ExtractorClass["Data Extraction<br/>Extractor.run()"]
    Filtering["Filtering<br/>Date/Condition/Cache"]
    
    ClassifyContent["Content Classification<br/>__classifying_detail()"]
    
    DownloadManager["Download Management<br/>Downloader.run()"]
    
    RecordMgr["Persistence<br/>RecordManager"]
    
    Input --> LinkExtract
    LinkExtract --> Requester
    Requester --> IDExtract
    IDExtract --> APILayer
    
    APILayer --> JSONParse
    JSONParse --> ExtractorClass
    ExtractorClass --> Filtering
    Filtering --> ClassifyContent
    
    ClassifyContent --> DownloadManager
    DownloadManager --> RecordMgr
    
    style LinkExtract fill:#f9f9f9
    style ExtractorClass fill:#f9f9f9
    style DownloadManager fill:#f9f9f9
    style RecordMgr fill:#f9f9f9
```

**Sources:** [src/link/extractor.py](), [src/link/requester.py](), [src/extract/extractor.py](), [src/downloader/download.py](), [src/storage/manager.py]()

---

## Stage 1: Link Processing and ID Extraction

The first stage converts user-provided URLs into platform-specific identifiers. The system supports multiple URL formats including direct links, share links, and embedded modal IDs.

### Link Extractor Classes

| Class | Platform | File | Key Methods |
|-------|----------|------|-------------|
| `Extractor` | Douyin | [src/link/extractor.py:13-164]() | `run()`, `detail()`, `user()`, `mix()`, `live()` |
| `ExtractorTikTok` | TikTok | [src/link/extractor.py:166-256]() | `run()`, `detail()`, `user()`, `mix()`, `live()` |
| `Requester` | Both | [src/link/requester.py:16-142]() | `run()`, `request_url()` |

The `Requester` class [src/link/requester.py:30-48]() resolves shortened URLs by following HTTP redirects, extracting the final destination URL for pattern matching.

### URL Pattern Matching

```mermaid
graph LR
    Input["URL Input"]
    Requester["Requester.run()<br/>Follow Redirects"]
    Patterns["Regex Patterns"]
    
    DetailPattern["detail_link<br/>detail_share<br/>detail_search<br/>detail_discover"]
    UserPattern["account_link<br/>account_share"]
    MixPattern["mix_link<br/>mix_share"]
    LivePattern["live_link<br/>live_link_self<br/>live_link_share"]
    
    ExtractID["Extracted IDs<br/>List[str]"]
    
    Input --> Requester
    Requester --> Patterns
    
    Patterns --> DetailPattern
    Patterns --> UserPattern
    Patterns --> MixPattern
    Patterns --> LivePattern
    
    DetailPattern --> ExtractID
    UserPattern --> ExtractID
    MixPattern --> ExtractID
    LivePattern --> ExtractID
```

The system defines comprehensive regex patterns for both platforms [src/link/extractor.py:16-52]() (Douyin) and [src/link/extractor.py:167-181]() (TikTok). Each pattern targets a specific URL format and extracts relevant identifiers:

- **Detail IDs**: 19-digit work identifiers (`\d{19}`)
- **User IDs**: `sec_uid` parameters or path segments
- **Mix IDs**: Collection/playlist identifiers
- **Live IDs**: Room/webcast identifiers

**Sources:** [src/link/extractor.py:1-256](), [src/link/requester.py:1-142]()

---

## Stage 2: API Request Execution

Once IDs are extracted, the system constructs authenticated API requests to fetch content data. This stage is covered in detail in [API Request System](#5.2), which documents the API class hierarchy, token generation, signature computation, and request execution.

Key components include:
- HTTP client initialization via `create_client()` [src/tools/session.py:17-39]()
- Async request execution with proxy support [src/tools/session.py:42-116]()
- Retry logic for failed requests [src/tools/retry.py:10-38]()
- Error capture decorators [src/tools/capture.py:18-62]()

**Sources:** [src/tools/session.py](), [src/tools/retry.py](), [src/tools/capture.py]()

---

## Stage 3: Data Extraction and Transformation

The `Extractor` class transforms raw JSON API responses into structured dictionaries with normalized field names. This stage performs content classification, metadata extraction, and URL generation.

### Extractor Entry Point

The `Extractor.run()` method [src/extract/extractor.py:152-162]() dispatches to specialized extraction methods based on content type:

```python
type = {
    "batch": self.__batch,       # Batch downloads (accounts, mixes)
    "detail": self.__detail,     # Individual works
    "comment": self.__comment,   # Comments and replies
    "live": self.__live,         # Live streams
    "user": self.__user,         # User profiles
    "search": self.__search,     # Search results
    "hot": self.__hot,           # Hot board trends
    "music": self.__music,       # Music collections
}
```

### Content Classification Flow

```mermaid
graph TD
    JSONData["JSON Response<br/>List[dict]"]
    GenObject["generate_data_object()<br/>dict -> SimpleNamespace"]
    
    BatchExtract["__extract_batch()<br/>or __extract_batch_tiktok()"]
    
    DetailInfo["__extract_detail_info()<br/>ID, desc, timestamps"]
    ClassifyWork["__classifying_detail()"]
    
    CheckImages["Check images field"]
    
    ImagePath["__extract_image_info()<br/>type='图集' or '实况'"]
    VideoPath["__extract_video_info()<br/>type='视频'"]
    
    AccountInfo["__extract_account_info()<br/>UID, nickname, signature"]
    MusicInfo["__extract_music()<br/>Author, title, URL"]
    Statistics["__extract_statistics()<br/>Likes, comments, shares"]
    
    OutputDict["Structured dict<br/>all_data list"]
    
    JSONData --> GenObject
    GenObject --> BatchExtract
    BatchExtract --> DetailInfo
    DetailInfo --> ClassifyWork
    
    ClassifyWork --> CheckImages
    CheckImages -->|Has images| ImagePath
    CheckImages -->|No images| VideoPath
    
    BatchExtract --> AccountInfo
    BatchExtract --> MusicInfo
    BatchExtract --> Statistics
    
    ImagePath --> OutputDict
    VideoPath --> OutputDict
    AccountInfo --> OutputDict
    MusicInfo --> OutputDict
    Statistics --> OutputDict
```

### Platform-Specific Extraction

The system maintains dual extraction paths for Douyin and TikTok due to different JSON structures:

| Method | Douyin | TikTok | Purpose |
|--------|--------|--------|---------|
| Detail Info | `__extract_detail_info()` [src/extract/extractor.py:305-320]() | `__extract_detail_info_tiktok()` [src/extract/extractor.py:322-337]() | Basic work metadata |
| Video Download | `__extract_video_download()` [src/extract/extractor.py:504-564]() | `__extract_video_download_tiktok()` [src/extract/extractor.py:595-653]() | Video URL selection |
| Account Info | `__extract_account_info()` [src/extract/extractor.py:789-805]() | `__extract_account_info_tiktok()` [src/extract/extractor.py:807-819]() | User metadata |
| Statistics | `__extract_statistics()` [src/extract/extractor.py:747-754]() | `__extract_statistics_tiktok()` [src/extract/extractor.py:756-767]() | Engagement metrics |

### Data Filtering Pipeline

After extraction, data passes through multiple filters [src/extract/extractor.py:164-202]():

1. **Required Fields Check**: `__clean_extract_data()` removes incomplete records
2. **Deduplication**: `__record_data()` marks previously downloaded content
3. **Date Range Filter**: `__date_filter()` applies earliest/latest constraints  
4. **Custom Conditions**: `__condition_filter()` applies user-defined rules via `condition_filter()`
5. **Cache Check**: Compares against recorder to skip existing downloads

**Sources:** [src/extract/extractor.py:1-2666]()

---

## Stage 4: Content Type Classification

The extraction stage classifies content into three primary types based on available fields:

### Classification Logic

```mermaid
graph TD
    CheckField["Check data fields"]
    
    HasImages{"Has 'images' field?"}
    CheckVideo{"Image has video?"}
    
    TypeLivePhoto["Type = '实况'<br/>Live Photo"]
    TypeImageSet["Type = '图集'<br/>Image Set"]
    TypeVideo["Type = '视频'<br/>Video"]
    
    ExtractImages["Extract image URLs<br/>images[].url_list"]
    ExtractVideos["Extract video URLs<br/>images[].video"]
    ExtractVideoURL["Extract video URL<br/>video.bit_rate[]"]
    
    CheckField --> HasImages
    
    HasImages -->|Yes| CheckVideo
    HasImages -->|No| TypeVideo
    
    CheckVideo -->|Yes| TypeLivePhoto
    CheckVideo -->|No| TypeImageSet
    
    TypeLivePhoto --> ExtractVideos
    TypeImageSet --> ExtractImages
    TypeVideo --> ExtractVideoURL
```

### Content Type Details

| Type | Chinese | Detection Logic | Download URLs Field | Handler Method |
|------|---------|----------------|---------------------|----------------|
| Video | 视频 | No `images` field | `video.bit_rate[].play_addr.url_list` | `__extract_video_info()` [src/extract/extractor.py:476-492]() |
| Image Set | 图集 | Has `images`, no video sub-field | `images[].url_list[IMAGE_INDEX]` | `__extract_image_info()` [src/extract/extractor.py:406-442]() |
| Live Photo | 实况 | Has `images` with video sub-field | `images[].video` URLs | `__extract_image_info()` [src/extract/extractor.py:406-442]() |

Each work record stores a `downloads` field containing either:
- Single video URL string (videos)
- List of image/video URLs (image sets, live photos)

For detailed content type support, see [Content Types](#5.4).

**Sources:** [src/extract/extractor.py:339-502]()

---

## Stage 5: Download Execution

The `Downloader` class manages concurrent file downloads with integrity verification, progress tracking, and automatic retry. Downloads execute in two phases: temporary storage followed by atomic move to final location.

### Downloader Initialization

The `Downloader` constructor [src/downloader/download.py:56-94]() receives configuration from `Parameter` object:

```python
Downloader(
    params: Parameter,
    server_mode: bool = False,  # Disables progress bars
)
```

Key configuration attributes:
- `semaphore`: Limits concurrent downloads to `MAX_WORKERS` [src/downloader/download.py:45]()
- `max_retry`: Download retry attempts
- `chunk`: Download chunk size for streaming
- `recorder`: Tracks downloaded IDs for deduplication
- `cache`: Temporary storage path for incomplete downloads

### Download Workflow

```mermaid
graph TD
    RunMethod["Downloader.run()<br/>Entry point"]
    
    TypeSwitch{"type_ parameter"}
    
    BatchMode["run_batch()<br/>Account/Mix content"]
    DetailMode["run_general()<br/>Individual works"]
    MusicMode["run_music()<br/>Music files"]
    LiveMode["run_live()<br/>FFmpeg streams"]
    
    BatchProcess["batch_processing()<br/>Iterate work items"]
    
    CheckRecorder{"recorder.has_id()?"}
    CheckExists{"file.exists()?"}
    
    SkipDownload["Skip download<br/>Add to skipped set"]
    
    BuildTasks["Build task tuples<br/>(url, temp_path, actual_path, ...)"]
    
    DownloaderChart["downloader_chart()<br/>Execute concurrent tasks"]
    
    RequestFile["request_file()<br/>HTTP stream download"]
    
    Semaphore["Acquire semaphore"]
    StreamResponse["client.stream('GET', url)"]
    DownloadFile["download_file()<br/>Write to temp cache"]
    SaveFile["save_file()<br/>move(cache, actual)"]
    UpdateRecorder["recorder.update_id()"]
    
    RunMethod --> TypeSwitch
    
    TypeSwitch -->|batch| BatchMode
    TypeSwitch -->|detail| DetailMode
    TypeSwitch -->|music| MusicMode
    TypeSwitch -->|live| LiveMode
    
    BatchMode --> BatchProcess
    DetailMode --> BatchProcess
    
    BatchProcess --> CheckRecorder
    CheckRecorder -->|Yes| SkipDownload
    CheckRecorder -->|No| CheckExists
    CheckExists -->|Yes| SkipDownload
    CheckExists -->|No| BuildTasks
    
    BuildTasks --> DownloaderChart
    DownloaderChart --> RequestFile
    
    RequestFile --> Semaphore
    Semaphore --> StreamResponse
    StreamResponse --> DownloadFile
    DownloadFile --> SaveFile
    SaveFile --> UpdateRecorder
```

### Concurrent Download Management

The `downloader_chart()` method [src/downloader/download.py:351-370]() orchestrates parallel downloads:

```python
async def downloader_chart(
    tasks: list[tuple],  # (url, temp_path, actual_path, show, id, suffix)
    count: SimpleNamespace,  # Statistics tracking
    progress: Progress,  # Rich progress bar
    semaphore: Semaphore = None,  # Optional custom semaphore
):
    with progress:
        tasks = [
            self.request_file(*task, count=count, progress=progress, semaphore=semaphore)
            for task in tasks
        ]
        await gather(*tasks)
```

Each task executes `request_file()` [src/downloader/download.py:583-684]() which:
1. Acquires semaphore slot [src/downloader/download.py:599]()
2. Checks for partial download and sets `Range` header [src/downloader/download.py:612-615]()
3. Streams response in chunks [src/downloader/download.py:616-628]()
4. Writes to temporary cache file [src/downloader/download.py:686-725]()
5. Verifies integrity and moves to final location [src/downloader/download.py:720]()
6. Updates recorder database [src/downloader/download.py:723]()

### Retry and Error Handling

The `@Retry.retry` decorator [src/downloader/download.py:583]() wraps `request_file()`, retrying up to `max_retry` times on failure. Common error scenarios:

- **416 Range Not Satisfiable**: Deletes cache and retries [src/downloader/download.py:621-622]()
- **Network Errors**: Logs warning and returns `False` to trigger retry [src/downloader/download.py:659-661]()
- **Stream Interruption**: Removes task from progress bar [src/downloader/download.py:709-718]()
- **Integrity Failure**: Implicit retry through decorator

**Sources:** [src/downloader/download.py:1-979]()

---

## Stage 6: Metadata Persistence

The final stage records extracted metadata to user-selected storage formats. The `RecordManager` class [src/storage/manager.py:17-650]() provides schema definitions and logger instantiation.

### Storage Format Selection

```mermaid
graph LR
    RecordMgr["RecordManager.run()"]
    
    SchemaSelect["Select schema<br/>detail/comment/user/search/hot"]
    
    FormatSwitch{"storage_format<br/>parameter"}
    
    CSVLogger["CSVLogger<br/>.csv files"]
    XLSXLogger["XLSXLogger<br/>.xlsx files"]
    SQLLogger["SQLLogger<br/>.db files"]
    BaseLogger["BaseTextLogger<br/>No-op (blank=True)"]
    
    RecordMgr --> SchemaSelect
    SchemaSelect --> FormatSwitch
    
    FormatSwitch -->|csv| CSVLogger
    FormatSwitch -->|xlsx| XLSXLogger
    FormatSwitch -->|sql| SQLLogger
    FormatSwitch -->|other| BaseLogger
```

### Schema Definitions

The `RecordManager` defines field schemas as tuples [src/storage/manager.py:20-540]():

```python
(field_key: str, display_name: str, sql_type: str)
```

| Schema | Fields | File Location | Usage |
|--------|--------|---------------|-------|
| `detail` | 32 fields | [src/storage/manager.py:20-173]() | Video/image/live photo metadata |
| `comment` | 17 fields | [src/storage/manager.py:174-257]() | Comment and reply data |
| `user` | 26 fields | [src/storage/manager.py:258-384]() | Account profile information |
| `search_user` | 12 fields | [src/storage/manager.py:385-446]() | Search result user data |
| `search_live` | 10 fields | [src/storage/manager.py:447-498]() | Search result live stream data |
| `hot` | 8 fields | [src/storage/manager.py:499-540]() | Hot board trending topics |

### Detail Schema Fields

Key fields in the most commonly used `detail` schema:

| Field Key | Display Name | Type | Source Extraction |
|-----------|--------------|------|-------------------|
| `id` | 作品ID | TEXT | `aweme_id` or `id` |
| `desc` | 作品描述 | TEXT | `desc` field, cleaned |
| `type` | 作品类型 | TEXT | "视频", "图集", "实况" |
| `nickname` | 账号昵称 | TEXT | `author.nickname` |
| `create_time` | 发布时间 | TEXT | Formatted `create_time` |
| `downloads` | 下载地址 | TEXT | Video URL or image list JSON |
| `digg_count` | 点赞数量 | INTEGER | `statistics.digg_count` |
| `play_count` | 播放数量 | INTEGER | `statistics.play_count` |
| `music_url` | 音乐链接 | TEXT | `music.play_url.url_list[]` |

For complete field mappings between JSON responses and schema fields, see [Data Extraction](#5.3).

**Sources:** [src/storage/manager.py:1-650]()

---

## Complete Pipeline Code Flow

### Example: Batch Download Flow

This example traces a batch account download from URL input to final storage:

```mermaid
sequenceDiagram
    participant User
    participant Extractor
    participant Requester
    participant API as API Client
    participant Extract as Extractor
    participant Download as Downloader
    participant Recorder
    participant Storage as RecordManager

    User->>Extractor: run(url, type="user")
    Extractor->>Requester: run(url)
    Requester->>Requester: Follow redirects
    Requester-->>Extractor: Resolved URL
    Extractor->>Extractor: account_link.finditer()
    Extractor-->>User: ["sec_user_id_xxx"]
    
    User->>API: Request user posts
    API-->>User: List[dict] JSON response
    
    User->>Extract: run(data, recorder, type="batch")
    Extract->>Extract: __batch() -> __extract_batch()
    Extract->>Extract: __classifying_detail()
    Extract->>Extract: __extract_video_info() or __extract_image_info()
    Extract->>Extract: __date_filter(), __condition_filter()
    Extract-->>User: List[dict] structured data
    
    User->>Download: run(data, type="batch")
    Download->>Download: batch_processing()
    Download->>Recorder: has_id(work_id)?
    Recorder-->>Download: False (not downloaded)
    Download->>Download: Build task tuples
    Download->>Download: downloader_chart()
    Download->>Download: request_file() [concurrent]
    Download->>Download: download_file() -> temp cache
    Download->>Download: save_file() -> final location
    Download->>Recorder: update_id(work_id)
    
    User->>Storage: RecordManager.run()
    Storage->>Storage: Select logger (CSV/XLSX/SQL)
    Storage-->>User: Logger instance
    User->>Storage: logger.save(data)
```

### Key Component Responsibilities

| Component | Primary Responsibility | Key Methods |
|-----------|------------------------|-------------|
| `Extractor` | URL pattern matching and ID extraction | `run()`, `detail()`, `user()`, `mix()` [src/link/extractor.py:65-148]() |
| `Requester` | HTTP redirect resolution | `run()`, `request_url()` [src/link/requester.py:30-94]() |
| `Extractor` (data) | JSON parsing and metadata extraction | `run()`, `__batch()`, `__detail()` [src/extract/extractor.py:152-1014]() |
| `Downloader` | Concurrent file downloads | `run()`, `request_file()`, `download_file()` [src/downloader/download.py:150-725]() |
| `RecordManager` | Schema management and logger selection | `run()` [src/storage/manager.py:618-640]() |

**Sources:** [src/link/extractor.py](), [src/link/requester.py](), [src/extract/extractor.py](), [src/downloader/download.py](), [src/storage/manager.py]()

---

## Error Handling and Retry Strategy

The pipeline implements multi-layer error recovery:

### Decorator-Based Error Capture

```mermaid
graph TD
    Method["Pipeline Method"]
    RetryDec["@Retry.retry<br/>or @Retry.retry_lite"]
    CaptureDec["@capture_error_request<br/>or @capture_error_params"]
    
    Execute["Execute logic"]
    
    CatchError{"Exception?"}
    
    ErrorTypes["HTTPStatusError<br/>NetworkError<br/>TimeoutException<br/>RequestError<br/>JSONDecodeError"]
    
    LogError["Log error message"]
    ReturnNone["Return None"]
    
    RetryLogic{"Retry attempts<br/>remaining?"}
    Wait["wait() async sleep"]
    
    Method --> RetryDec
    RetryDec --> CaptureDec
    CaptureDec --> Execute
    
    Execute --> CatchError
    CatchError -->|Yes| ErrorTypes
    CatchError -->|No| ReturnSuccess["Return result"]
    
    ErrorTypes --> LogError
    LogError --> ReturnNone
    ReturnNone --> RetryLogic
    
    RetryLogic -->|Yes| Wait
    RetryLogic -->|No| FinalFail["Return None/False"]
    Wait --> Execute
```

### Retry Configuration

| Decorator | Retry Count | Scope | Source |
|-----------|-------------|-------|--------|
| `@Retry.retry` | `self.max_retry` | Instance methods with retry counter | [src/tools/retry.py:11-25]() |
| `@Retry.retry_lite` | `RETRY` constant | Lightweight static methods | [src/tools/retry.py:28-38]() |
| `@capture_error_request` | N/A (logs only) | Request methods | [src/tools/capture.py:43-62]() |
| `@capture_error_params` | N/A (logs only) | Parameter validation | [src/tools/capture.py:18-40]() |

The `Downloader.request_file()` method [src/downloader/download.py:583]() combines both decorators for robust download handling with automatic retry on transient failures.

**Sources:** [src/tools/retry.py:1-67](), [src/tools/capture.py:1-63]()

---

## Platform-Specific Variations

The pipeline maintains separate code paths for Douyin and TikTok throughout the extraction and download stages:

### Dual-Platform Handling

| Stage | Douyin Implementation | TikTok Implementation | Selection Logic |
|-------|----------------------|----------------------|-----------------|
| Link Extraction | `Extractor` class | `ExtractorTikTok` class | Instantiated based on platform parameter |
| Data Extraction | `__extract_batch()` | `__extract_batch_tiktok()` | Dispatcher in `__platform_classify_detail()` [src/extract/extractor.py:965-986]() |
| HTTP Client | `params.client` | `params.client_tiktok` | Accessed via `tiktok` boolean flag |
| Request Headers | `params.headers` | `params.headers_tiktok` | Selected in `__adapter_headers()` [src/downloader/download.py:738-745]() |
| Proxy | `params.proxy` | `params.proxy_tiktok` | Selected based on `tiktok` flag [src/downloader/download.py:287]() |

The `tiktok` boolean parameter propagates through method signatures to control platform-specific behavior without code duplication in core logic.

**Sources:** [src/link/extractor.py](), [src/extract/extractor.py:965-986](), [src/downloader/download.py:738-745]()

---

# Page: Link Extraction

# Link Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/link/extractor.py](src/link/extractor.py)
- [src/link/requester.py](src/link/requester.py)

</details>



## Purpose and Scope

The Link Extraction system is responsible for processing user-provided URLs and text input to extract meaningful platform-specific identifiers (IDs) that can be used for API requests. This module handles pattern matching against various URL formats, resolving shortened URLs through HTTP redirects, and extracting content identifiers from multiple link types including account pages, video/photo posts, mixes/collections, and live streams.

This page covers the link processing and ID extraction logic. For information about making API requests with extracted IDs, see [API Request System](#5.2). For data normalization after API responses, see [Data Extraction](#5.3).

---

## System Architecture

The link extraction system consists of two primary components working together:

| Component | Class | File | Purpose |
|-----------|-------|------|---------|
| **URL Processor** | `Requester` | `src/link/requester.py` | Resolves URLs through HTTP HEAD/GET requests, follows redirects, extracts final URLs |
| **Pattern Matcher** | `Extractor` / `ExtractorTikTok` | `src/link/extractor.py` | Applies regex patterns to extract IDs from resolved URLs |

### Link Extraction Flow

```mermaid
graph TB
    INPUT["User Input<br/>(URLs/Text)"]
    REGEX_FIND["Requester.URL.finditer()<br/>Extract all URLs from text"]
    RESOLVE["Requester.request_url()<br/>HTTP HEAD request"]
    REDIRECT["Follow redirects<br/>Get final URL"]
    PATTERN["Extractor.run()<br/>Route by type_"]
    
    subgraph "Type-Specific Extraction"
        DETAIL["detail()<br/>Extract video/photo IDs"]
        USER["user()<br/>Extract sec_user_id"]
        MIX["mix()<br/>Extract mix/collection IDs"]
        LIVE["live()<br/>Extract room IDs"]
    end
    
    REGEX_MATCH["Pattern matching<br/>Regex groups"]
    ID_LIST["List of extracted IDs"]
    
    INPUT --> REGEX_FIND
    REGEX_FIND --> RESOLVE
    RESOLVE --> REDIRECT
    REDIRECT --> PATTERN
    
    PATTERN --> DETAIL
    PATTERN --> USER
    PATTERN --> MIX
    PATTERN --> LIVE
    
    DETAIL --> REGEX_MATCH
    USER --> REGEX_MATCH
    MIX --> REGEX_MATCH
    LIVE --> REGEX_MATCH
    
    REGEX_MATCH --> ID_LIST
    
    style REGEX_FIND fill:#f9f9f9
    style PATTERN fill:#f9f9f9
    style REGEX_MATCH fill:#f9f9f9
```

**Sources:** [src/link/extractor.py:54-86](), [src/link/requester.py:30-48]()

---

## URL Resolution

The `Requester` class handles URL resolution and redirect following before pattern matching occurs.

### Requester Class

The `Requester` is initialized with an HTTPX client and platform-specific headers. It extracts all URLs from input text using a regex pattern and resolves each one sequentially.

```mermaid
graph LR
    INIT["Requester.__init__()<br/>params, client, headers"]
    RUN["run(text, proxy)<br/>Process all URLs"]
    FIND["URL.finditer(text)<br/>Find all URL patterns"]
    REQ["request_url(url)<br/>Resolve single URL"]
    
    subgraph "Request Methods"
        HEAD["request_url_head()<br/>AsyncClient.head()"]
        HEAD_PROXY["request_url_head_proxy()<br/>httpx.head() with proxy"]
        GET["request_url_get()<br/>AsyncClient.get()"]
        GET_PROXY["request_url_get_proxy()<br/>httpx.get() with proxy"]
    end
    
    RESPONSE["Return final URL<br/>After redirects"]
    
    INIT --> RUN
    RUN --> FIND
    FIND --> REQ
    
    REQ --> HEAD
    REQ --> HEAD_PROXY
    REQ --> GET
    REQ --> GET_PROXY
    
    HEAD --> RESPONSE
    HEAD_PROXY --> RESPONSE
    GET --> RESPONSE
    GET_PROXY --> RESPONSE
```

**Key Features:**
- **URL Pattern:** Matches HTTP/HTTPS URLs using regex: `r"(https?://[^\s\"<>\\^`{|}，。；！？、【】《》]+)"` [src/link/requester.py:16]()
- **Redirect Following:** Automatically follows HTTP redirects to resolve shortened URLs (e.g., douyin.com/v.douyin.com short links) [src/link/requester.py:113]()
- **Proxy Support:** Conditionally uses proxy for requests based on configuration [src/link/requester.py:59-75]()
- **Retry Logic:** Decorated with `@Retry.retry` and `@capture_error_request` for error handling [src/link/requester.py:50-51]()
- **Wait Delays:** Inserts delays between requests via `await wait()` to prevent rate limiting [src/link/requester.py:47]()

**Sources:** [src/link/requester.py:15-143]()

---

## Pattern Matching System

Both `Extractor` (Douyin) and `ExtractorTikTok` (TikTok) classes use compiled regex patterns to extract IDs from resolved URLs.

### Douyin Pattern Catalog

The `Extractor` class defines multiple regex patterns for different Douyin link types:

| Pattern Name | Regex | Example Match | Extracted Group |
|--------------|-------|---------------|-----------------|
| `account_link` | `r"https://www\.douyin\.com/user/([A-Za-z0-9_-]+)"` | `https://www.douyin.com/user/MS4wLjABAAAA...` | `sec_user_id` (group 1) |
| `account_share` | `r"https://www\.iesdouyin\.com/share/user/(\S*?)\?"` | Share link format | User identifier |
| `detail_link` | `r"https://www\.douyin\.com/(?:video\|note\|slides)/([0-9]{19})"` | `https://www.douyin.com/video/7123456789012345678` | 19-digit ID |
| `detail_share` | `r"https://www\.iesdouyin\.com/share/(?:video\|note\|slides)/([0-9]{19})"` | Share URL format | 19-digit ID |
| `detail_search` | `r"https://www\.douyin\.com/search/\S+?modal_id=(\d{19})"` | Search result modal | 19-digit ID |
| `detail_discover` | `r"https://www\.douyin\.com/discover\S*?modal_id=(\d{19})"` | Discover page modal | 19-digit ID |
| `mix_link` | `r"https://www\.douyin\.com/collection/(\d{19})"` | Collection URL | Collection ID |
| `mix_share` | `r"https://www\.iesdouyin\.com/share/mix/detail/(\d{19})"` | Mix share URL | Mix ID |
| `live_link` | `r"https://live\.douyin\.com/([0-9]+)"` | Live stream URL | Room ID |
| `live_link_self` | `r"https://www\.douyin\.com/follow\?webRid=(\d+)"` | Follow page live | `webRid` |
| `live_link_share` | `r"https://webcast\.amemv\.com/douyin/webcast/reflow/\S+"` | Webcast share URL | Full URL (extract from HTML) |
| `channel_link` | `r"https://www\.douyin\.com/channel/\d+?\?modal_id=(\d{19})"` | Channel modal | 19-digit ID |

**Sources:** [src/link/extractor.py:14-52]()

### TikTok Pattern Catalog

The `ExtractorTikTok` class uses different patterns for TikTok's URL structure:

| Pattern Name | Regex | Example Match | Extracted Group |
|--------------|-------|---------------|-----------------|
| `account_link` | `r"https://www\.tiktok\.com/@[^\s/]+"` | `https://www.tiktok.com/@username` | Full URL (extract secUid from HTML) |
| `detail_link` | `r"https://www\.tiktok\.com/@[^\s/]+/(?:video\|photo)/(\d{19})"` | `https://www.tiktok.com/@user/video/7123456789012345678` | 19-digit ID |
| `mix_link` | `r"https://www\.tiktok\.com/@\S+/(?:playlist\|collection)/(.+?)-(\d{19})"` | Playlist/collection URL | Title (group 1), ID (group 2) |
| `live_link` | `r"https://www\.tiktok\.com/@[^\s/]+/live"` | Live stream URL | Full URL (extract roomId from HTML) |

**Additional HTML Extraction Patterns:**

- `SEC_UID`: `r'"verified":(?:false|true),"secUid":"([a-zA-Z0-9_-]+)"'` [src/link/extractor.py:167]()
- `ROOD_ID`: `r'"roomId":"(\d+)"'` [src/link/extractor.py:168]()
- `MIX_ID`: `r'"canonical":"\S+?(\d{19})"'` [src/link/extractor.py:169]()
- `WEB_RID`: `r"\\\"webRid\\\":\\\"(\d+?)\\\""` [src/link/extractor.py:14]()

**Sources:** [src/link/extractor.py:166-181]()

---

## Extractor Classes

### Extractor (Douyin)

```mermaid
graph TB
    CLASS["Extractor<br/>(Douyin)"]
    INIT["__init__(params, tiktok=False)<br/>Initialize Requester"]
    RUN["run(text, type_, proxy)<br/>Entry point"]
    
    subgraph "Type Handlers"
        DETAIL_FUNC["detail(urls)<br/>__extract_detail()"]
        USER_FUNC["user(urls)<br/>account_link + account_share"]
        MIX_FUNC["mix(urls)<br/>Returns (bool, list)"]
        LIVE_FUNC["live(urls)<br/>3 link types + HTML extraction"]
    end
    
    EXTRACT_INFO["extract_info(pattern, urls, index)<br/>Static method"]
    GET_HTML["get_html_data(url, pattern, index)<br/>Fetch & extract from HTML"]
    
    CLASS --> INIT
    CLASS --> RUN
    
    RUN --> DETAIL_FUNC
    RUN --> USER_FUNC
    RUN --> MIX_FUNC
    RUN --> LIVE_FUNC
    
    DETAIL_FUNC --> EXTRACT_INFO
    USER_FUNC --> EXTRACT_INFO
    MIX_FUNC --> EXTRACT_INFO
    LIVE_FUNC --> EXTRACT_INFO
    LIVE_FUNC --> GET_HTML
    
    style CLASS fill:#f9f9f9
    style RUN fill:#f9f9f9
```

**Key Methods:**

1. **`run(text, type_, proxy)`** [src/link/extractor.py:65-86]()
   - Entry point that routes to type-specific handlers
   - First resolves URLs via `Requester.run()`, then applies pattern matching
   - Supported types: `"detail"`, `"user"`, `"mix"`, `"live"`, `""`

2. **`detail(urls)`** [src/link/extractor.py:101-105]()
   - Delegates to `__extract_detail()` which checks 6 different patterns
   - Returns combined list from: `detail_link`, `detail_share`, `account_link` (modal_id), `detail_search`, `detail_discover`, `channel_link`

3. **`user(urls)`** [src/link/extractor.py:107-113]()
   - Extracts sec_user_id from account pages
   - Combines results from `account_link` and `account_share` patterns

4. **`mix(urls)`** [src/link/extractor.py:115-123]()
   - Returns `(bool, list)` tuple
   - First checks if input is detail URL (returns `False, [detail_ids]`)
   - Otherwise extracts mix IDs (returns `True, [mix_ids]`)

5. **`live(urls)`** [src/link/extractor.py:125-135]()
   - Async method handling 3 live link types
   - For `live_link_share`, fetches HTML and extracts `webRid` using `get_html_data()`

6. **`extract_info(pattern, urls, index)`** [src/link/extractor.py:160-163]()
   - Static utility method applying regex `finditer()` and extracting capture groups
   - Returns list of extracted strings from specified group index

**Sources:** [src/link/extractor.py:13-164]()

### ExtractorTikTok

```mermaid
graph TB
    CLASS["ExtractorTikTok<br/>(TikTok)"]
    INIT["__init__(params)<br/>super().__init__(params, tiktok=True)"]
    RUN["run(text, type_, proxy)<br/>Entry point"]
    
    subgraph "Type Handlers"
        DETAIL_FUNC["detail(urls)<br/>__extract_detail()"]
        USER_FUNC["user(urls)<br/>Extract secUid from HTML"]
        MIX_FUNC["mix(urls)<br/>Returns (bool, [ids], [titles])"]
        LIVE_FUNC["live(urls)<br/>Extract roomId from HTML"]
    end
    
    GET_HTML["get_html_data(url, pattern, index)<br/>Inherited from Extractor"]
    EXTRACT_INFO["extract_info(pattern, urls, index)<br/>Inherited static method"]
    
    CLASS --> INIT
    CLASS --> RUN
    
    RUN --> DETAIL_FUNC
    RUN --> USER_FUNC
    RUN --> MIX_FUNC
    RUN --> LIVE_FUNC
    
    DETAIL_FUNC --> EXTRACT_INFO
    USER_FUNC --> GET_HTML
    MIX_FUNC --> EXTRACT_INFO
    MIX_FUNC --> GET_HTML
    LIVE_FUNC --> GET_HTML
    
    style CLASS fill:#f9f9f9
    style RUN fill:#f9f9f9
```

**Key Differences from Douyin Extractor:**

1. **Async User Extraction** [src/link/extractor.py:222-228]()
   - `user()` is async and requires HTML fetching
   - Extracts `secUid` from page HTML using `SEC_UID` pattern
   - Filters out empty results

2. **Mix with Titles** [src/link/extractor.py:238-247]()
   - Returns 3-tuple: `(True, [mix_ids], [titles])`
   - Extracts both IDs and URL-decoded collection/playlist names
   - Combines detail-page-extracted IDs with direct mix link IDs

3. **HTML-Based Live Extraction** [src/link/extractor.py:249-255]()
   - All live URLs require HTML fetching to extract `roomId`
   - Uses `ROOD_ID` pattern to find room identifier

4. **Simplified Detail Extraction** [src/link/extractor.py:230-236]()
   - Only uses `detail_link` pattern (no separate share/search patterns needed)

**Sources:** [src/link/extractor.py:166-256]()

---

## ID Extraction Methods

### Static ID Extraction

The `extract_info()` static method provides a reusable pattern for applying regex patterns:

```mermaid
graph LR
    INPUT["urls: str<br/>Input text"]
    FINDITER["pattern.finditer(urls)<br/>Find all matches"]
    GROUP["i.group(index)<br/>Extract capture group"]
    FILTER["Filter empty strings<br/>[i for i in ... if i]"]
    OUTPUT["list[str]<br/>Extracted IDs"]
    
    INPUT --> FINDITER
    FINDITER --> GROUP
    GROUP --> FILTER
    FILTER --> OUTPUT
    
    style FINDITER fill:#f9f9f9
    style GROUP fill:#f9f9f9
```

**Algorithm:**
1. Apply `pattern.finditer(urls)` to find all regex matches
2. For each match, extract the specified capture group using `.group(index)`
3. Filter out any empty strings
4. Return list of extracted identifiers

**Sources:** [src/link/extractor.py:160-163]()

### HTML-Based Extraction

For certain link types (TikTok accounts, TikTok live, Douyin share links), IDs are embedded in the HTML page source rather than the URL itself. The `get_html_data()` method handles this:

```mermaid
graph TB
    INPUT["url: str<br/>Target URL"]
    REQUEST["requester.request_url(url, 'text')<br/>Fetch HTML content"]
    HTML["html: str<br/>Page source"]
    SEARCH["pattern.search(html)<br/>Apply regex to HTML"]
    MATCH{"Match<br/>found?"}
    EXTRACT["data.group(index)<br/>Extract capture group"]
    EMPTY["Return ''"]
    OUTPUT["str<br/>Extracted ID"]
    
    INPUT --> REQUEST
    REQUEST --> HTML
    HTML --> SEARCH
    SEARCH --> MATCH
    MATCH -->|Yes| EXTRACT
    MATCH -->|No| EMPTY
    EXTRACT --> OUTPUT
    EMPTY --> OUTPUT
    
    style REQUEST fill:#f9f9f9
    style SEARCH fill:#f9f9f9
```

**Use Cases:**

| Platform | Link Type | Pattern Used | Extracted Value |
|----------|-----------|--------------|-----------------|
| Douyin | Live share (`webcast.amemv.com`) | `WEB_RID` | `webRid` |
| TikTok | Account page | `SEC_UID` | `secUid` |
| TikTok | Live stream | `ROOD_ID` | `roomId` |
| TikTok | Detail page (for mix) | `MIX_ID` | Mix ID from canonical URL |

**Sources:** [src/link/extractor.py:88-99](), [src/link/extractor.py:125-135](), [src/link/extractor.py:222-255]()

---

## Specialized Extraction Methods

### Account Link Processing

For TikTok accounts, `extract_sec_user_id()` parses URL query parameters to extract both username and `sec_user_id`:

```python
# Input: ["https://www.tiktok.com/@username?sec_user_id=MS4wLjABAAAA..."]
# Output: [["username", "MS4wLjABAAAA..."]]
```

**Algorithm:**
1. Parse URL using `urlparse()`
2. Extract query parameters with `parse_qs()`
3. Get username from path: `url.path.split("/")[-1]`
4. Get `sec_user_id` from query params: `query_params.get("sec_user_id", [""])[0]`
5. Return list of `[username, sec_user_id]` pairs

**Sources:** [src/link/extractor.py:149-158]()

### Mix Detection Logic

The Douyin `mix()` method implements intelligent routing to handle ambiguous URLs:

```mermaid
graph TB
    INPUT["mix(urls)"]
    CHECK_DETAIL{"Contains<br/>detail IDs?"}
    EXTRACT_DETAIL["__extract_detail(urls)"]
    EXTRACT_MIX["Extract from mix_link + mix_share"]
    DETAIL_RESULT["Return (False, [detail_ids])"]
    MIX_RESULT["Return (True, [mix_ids])"]
    EMPTY_RESULT["Return (None, [])"]
    
    INPUT --> CHECK_DETAIL
    CHECK_DETAIL -->|Yes| EXTRACT_DETAIL
    CHECK_DETAIL -->|No| EXTRACT_MIX
    EXTRACT_DETAIL --> DETAIL_RESULT
    EXTRACT_MIX --> MIX_RESULT
    EXTRACT_MIX --> EMPTY_RESULT
    
    style CHECK_DETAIL fill:#f9f9f9
```

**Return Values:**
- `(False, [detail_ids])` - Input contained detail/video URLs, not mix URLs
- `(True, [mix_ids])` - Successfully extracted mix/collection IDs
- `(None, [])` - No valid mix or detail IDs found

This allows callers to distinguish between "user provided detail links by mistake" vs. "valid mix links found" vs. "no valid input".

**Sources:** [src/link/extractor.py:115-123]()

---

## Integration with Data Pipeline

The link extraction system serves as the entry point for the data acquisition pipeline:

```mermaid
graph LR
    INPUT["User Input<br/>URLs/Text"]
    EXTRACTOR["Extractor.run()<br/>or ExtractorTikTok.run()"]
    IDS["Extracted IDs<br/>list[str]"]
    API["API Request Layer<br/>(See section 5.2)"]
    DATA["Normalized Data<br/>(See section 5.3)"]
    
    INPUT --> EXTRACTOR
    EXTRACTOR --> IDS
    IDS --> API
    API --> DATA
    
    style EXTRACTOR fill:#f9f9f9
    style API fill:#f9f9f9
```

**Typical Usage Flow:**
1. User provides URLs via terminal input, clipboard, API request, or configuration file
2. `Extractor.run()` or `ExtractorTikTok.run()` processes the text
3. Extracted IDs are passed to platform-specific API interface classes
4. API interfaces construct requests using the IDs
5. Responses are normalized by the `Extractor` data processing class

The separation between link extraction (this module) and API requests (section 5.2) enables flexible input handling - the system can accept shortened URLs, share links, direct links, or even raw IDs.

**Sources:** [src/link/extractor.py:54-86](), [src/link/extractor.py:189-214]()

---

# Page: API Request System

# API Request System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/search.py](src/interface/search.py)
- [src/interface/template.py](src/interface/template.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/tools/error.py](src/tools/error.py)

</details>



The API Request System is responsible for executing HTTP requests to Douyin and TikTok platform APIs, handling request signing, pagination, response parsing, and retry logic. This system provides a unified interface for all API interactions while accommodating platform-specific differences in authentication, endpoints, and parameter structures.

For information about data extraction and parsing from API responses, see [Data Extraction](#5.3). For details on link processing and ID extraction before API requests, see [Link Extraction](#5.1).

---

## Class Hierarchy and Platform Architecture

The API Request System implements a dual-class hierarchy to support both Douyin and TikTok platforms. All API implementations inherit from one of two base classes:

```mermaid
graph TD
    BaseAPI["API<br/>(Douyin Base Class)<br/>src/interface/template.py:27-490"]
    BaseTikTok["APITikTok<br/>(TikTok Base Class)<br/>src/interface/template.py:492-584"]
    
    Detail["Detail<br/>src/interface/detail.py"]
    Search["Search<br/>src/interface/search.py"]
    Hot["Hot<br/>src/interface/hot.py"]
    Info["Info<br/>src/interface/info.py"]
    Account["Account<br/>(not shown)"]
    Mix["Mix<br/>(not shown)"]
    Comment["Comment<br/>(not shown)"]
    Live["Live<br/>(not shown)"]
    
    DetailTK["DetailTikTok<br/>src/interface/detail_tiktok.py"]
    AccountTK["AccountTikTok<br/>(not shown)"]
    MixTK["MixTikTok<br/>(not shown)"]
    LiveTK["LiveTikTok<br/>(not shown)"]
    
    BaseAPI --> Detail
    BaseAPI --> Search
    BaseAPI --> Hot
    BaseAPI --> Info
    BaseAPI --> Account
    BaseAPI --> Mix
    BaseAPI --> Comment
    BaseAPI --> Live
    
    BaseTikTok --> DetailTK
    BaseTikTok --> AccountTK
    BaseTikTok --> MixTK
    BaseTikTok --> LiveTK
    
    style BaseAPI fill:#f9f9f9
    style BaseTikTok fill:#f9f9f9
```

**Platform Differentiation:**

| Aspect | API (Douyin) | APITikTok (TikTok) |
|--------|--------------|-------------------|
| Domain | `https://www.douyin.com/` | `https://www.tiktok.com/` |
| Headers | `params.headers` | `params.headers_tiktok` |
| HTTP Client | `params.client` | `params.client_tiktok` |
| Signature | `a_bogus` parameter | `X-Bogus` parameter |
| Signature Generator | `params.ab.get_value()` | `params.xb.get_x_bogus()` |

Sources: [src/interface/template.py:27-64](), [src/interface/template.py:492-527](), [src/interface/template.py:529-541]()

---

## Initialization and Configuration

Both `API` and `APITikTok` classes accept a `Parameter` or `Params` object during initialization, which provides all necessary configuration:

```mermaid
graph LR
    Parameter["Parameter/Params<br/>Configuration Object"]
    
    API["API Instance"]
    
    Headers["headers<br/>Request Headers"]
    Logger["log<br/>Logger Instance"]
    ABogus["ab<br/>a_bogus Generator"]
    XBogus["xb<br/>X-Bogus Generator"]
    Console["console<br/>Rich Console"]
    Client["client<br/>AsyncClient"]
    MaxRetry["max_retry<br/>Retry Count"]
    Timeout["timeout<br/>Request Timeout"]
    
    Parameter --> Headers
    Parameter --> Logger
    Parameter --> ABogus
    Parameter --> XBogus
    Parameter --> Console
    Parameter --> Client
    Parameter --> MaxRetry
    Parameter --> Timeout
    
    Headers --> API
    Logger --> API
    ABogus --> API
    XBogus --> API
    Console --> API
    Client --> API
    MaxRetry --> API
    Timeout --> API
```

**Initialization Parameters:**

```python
# From template.py:66-90
def __init__(
    self,
    params: Union["Parameter", "Params"],
    cookie: str = "",
    proxy: str = None,
    *args,
    **kwargs,
):
    self.headers = params.headers.copy()
    self.log = params.logger
    self.ab = params.ab  # a_bogus generator for Douyin
    self.xb = params.xb  # X-Bogus generator for TikTok
    self.console = params.console
    self.api = ""  # Set by subclass
    self.proxy = proxy
    self.max_retry = params.max_retry
    self.timeout = params.timeout
    self.cookie = cookie
    self.client: AsyncClient = params.client
    self.pages = 99999  # Max pages for pagination
    self.cursor = 0  # Cursor for pagination
    self.response = []  # Accumulated response data
    self.finished = False  # Pagination complete flag
    self.text = ""  # Human-readable API name
```

Sources: [src/interface/template.py:66-90](), [src/interface/template.py:529-541]()

---

## Request Execution Workflow

The API Request System uses a three-tier execution model:

```mermaid
graph TB
    RunEntry["run()<br/>Entry Point<br/>template.py:104-149"]
    
    SingleOrBatch{"single_page<br/>Parameter"}
    
    RunSingle["run_single()<br/>Single Page Request<br/>template.py:151-176"]
    RunBatch["run_batch()<br/>Paginated Requests<br/>template.py:178-213"]
    
    RequestData["request_data()<br/>HTTP Method Router<br/>template.py:242-298"]
    
    MethodProxy{"method + proxy"}
    
    GetNoProxy["request_data_get()<br/>GET without Proxy<br/>template.py:300-322"]
    GetProxy["request_data_get_proxy()<br/>GET with Proxy<br/>template.py:324-350"]
    PostNoProxy["request_data_post()<br/>POST without Proxy<br/>template.py:352-370"]
    PostProxy["request_data_post_proxy()<br/>POST with Proxy<br/>template.py:372-394"]
    
    Response["__return_response()<br/>Parse JSON Response<br/>template.py:396-407"]
    
    CheckResponse["check_response()<br/>Validate and Extract Data<br/>template.py:215-237"]
    
    AppendResponse["append_response()<br/>Accumulate Results<br/>template.py:479-489"]
    
    RunEntry --> SingleOrBatch
    SingleOrBatch -->|True| RunSingle
    SingleOrBatch -->|False| RunBatch
    
    RunSingle --> RequestData
    RunBatch --> RequestData
    
    RequestData --> MethodProxy
    MethodProxy -->|"GET, no proxy"| GetNoProxy
    MethodProxy -->|"GET, with proxy"| GetProxy
    MethodProxy -->|"POST, no proxy"| PostNoProxy
    MethodProxy -->|"POST, with proxy"| PostProxy
    
    GetNoProxy --> Response
    GetProxy --> Response
    PostNoProxy --> Response
    PostProxy --> Response
    
    Response --> CheckResponse
    CheckResponse --> AppendResponse
    
    RunBatch -.->|"Loop until finished"| RequestData
```

**Workflow Details:**

1. **Entry Point (`run()`)**: Accepts configuration parameters and routes to single-page or batch execution based on `single_page` flag.

2. **Single Page Execution (`run_single()`)**: Executes one API request and validates the response.

3. **Batch Execution (`run_batch()`)**: Executes multiple API requests in a loop with progress tracking until `self.finished` is `True` or `self.pages` limit is reached.

4. **Request Routing (`request_data()`)**: Dispatches to the appropriate HTTP method (GET/POST) and proxy configuration.

5. **HTTP Execution**: Four separate methods handle GET/POST with/without proxy combinations, all decorated with `@Retry.retry` and `@capture_error_request`.

6. **Response Processing**: Parses JSON, validates structure, extracts data based on `data_key`, and accumulates results.

Sources: [src/interface/template.py:104-149](), [src/interface/template.py:151-213](), [src/interface/template.py:242-298]()

---

## Parameter Generation and Request Signing

Each API request requires platform-specific parameters and anti-bot signatures. The system generates these in two stages:

### Stage 1: Base Parameters

Base parameters are defined as class attributes and contain browser fingerprint information:

```python
# Douyin base parameters (template.py:31-63)
params = {
    "device_platform": "webapp",
    "aid": "6383",
    "channel": "channel_pc_web",
    "update_version_code": "170400",
    "pc_client_type": "1",
    "pc_libra_divert": "Windows",
    "support_h265": "1",
    "support_dash": "1",
    "version_code": "290100",
    "version_name": "29.1.0",
    "cookie_enabled": "true",
    "screen_width": "1536",
    "screen_height": "864",
    "browser_language": "zh-CN",
    "browser_platform": "Win32",
    "browser_name": "Chrome",
    "browser_version": "139.0.0.0",
    # ... additional parameters
    "msToken": "",  # Generated at runtime
}
```

```python
# TikTok base parameters (template.py:496-527)
params = {
    "WebIdLastTime": int(time()),
    "aid": "1988",
    "app_language": "en",
    "app_name": "tiktok_web",
    "browser_language": "zh-SG",
    "browser_name": "Mozilla",
    "browser_online": "true",
    "browser_platform": "Win32",
    "device_id": "",
    "device_platform": "web_pc",
    # ... additional parameters
    "msToken": "",  # Generated at runtime
}
```

### Stage 2: API-Specific Parameters

Each API subclass implements `generate_params()` to add endpoint-specific parameters:

**Example: Detail API**
```python
# From detail.py:26-33
def generate_params(self) -> dict:
    return self.params | {
        "aweme_id": self.detail_id,
        "version_code": "190500",
        "version_name": "19.5.0",
    }
```

**Example: Search API**
```python
# From search.py:250-277
def _generate_params_general(self) -> dict:
    params = self.params | {
        "pc_search_top_1_params": '{"enable_ai_search_top_1":1}',
        "search_channel": self.channel.channel,
        "enable_history": "1",
        "keyword": self.keyword,
        "search_source": "tab_search",
        "offset": self.offset,
        "count": self.count,
        # ... additional parameters
    }
    if self.search_id:
        params |= {"search_id": self.search_id}
    if self.filter_selected:
        params |= {
            "filter_selected": quote(self.filter_selected),
            "is_filter_search": "1",
        }
    return params
```

### Stage 3: Anti-Bot Signature

Before sending the request, parameters are URL-encoded and signed with platform-specific anti-bot signatures:

```mermaid
graph LR
    Params["Parameter Dictionary"]
    URLEncode["urlencode()<br/>URL Encode Parameters"]
    Sign{"Platform?"}
    ABogus["ab.get_value()<br/>Generate a_bogus<br/>template.py:436"]
    XBogus["xb.get_x_bogus()<br/>Generate X-Bogus<br/>template.py:579"]
    FinalURL["Final URL with Signature"]
    
    Params --> URLEncode
    URLEncode --> Sign
    Sign -->|Douyin| ABogus
    Sign -->|TikTok| XBogus
    ABogus --> FinalURL
    XBogus --> FinalURL
```

**Douyin Signature:**
```python
# From template.py:425-438
def deal_url_params(self, params: dict, method="GET", **kwargs) -> str:
    if params:
        params = urlencode(params, quote_via=quote)
        params += f"&a_bogus={self.ab.get_value(params, method)}"
        return params
    return ""
```

**TikTok Signature:**
```python
# From template.py:567-584
def deal_url_params(self, params: dict, number=8, **kwargs) -> str:
    if params:
        params = urlencode(params, quote_via=quote)
        params += f"&X-Bogus={
            self.xb.get_x_bogus(
                params, number, self.headers.get('User-Agent', USERAGENT)
            )
        }"
        return params
    return ""
```

Sources: [src/interface/template.py:31-63](), [src/interface/template.py:496-527](), [src/interface/template.py:425-438](), [src/interface/template.py:567-584](), [src/interface/detail.py:26-33](), [src/interface/search.py:250-277]()

---

## HTTP Request Execution

The system implements four HTTP request methods to handle all combinations of HTTP method (GET/POST) and proxy usage:

### GET Requests Without Proxy

```python
# From template.py:300-322
@Retry.retry
@capture_error_request
async def request_data_get(
    self,
    url: str,
    params: str,
    headers: dict,
    finished=False,
    **kwargs,
):
    self.__record_request_messages(url, params, None, headers, **kwargs)
    response = await self.client.get(
        f"{url}?{params}",
        headers=headers,
        **kwargs,
    )
    return await self.__return_response(response)
```

### GET Requests With Proxy

Uses synchronous `httpx.get()` instead of the async client for proxy support:

```python
# From template.py:324-350
@Retry.retry
@capture_error_request
async def request_data_get_proxy(
    self,
    url: str,
    params: str,
    headers: dict,
    finished=False,
    **kwargs,
):
    self.__record_request_messages(url, params, None, headers, **kwargs)
    response = get(  # Synchronous httpx.get
        f"{url}?{params}",
        headers=headers,
        proxy=self.proxy,
        follow_redirects=True,
        verify=False,
        timeout=self.timeout,
        **kwargs,
    )
    return await self.__return_response(response)
```

### POST Requests

POST methods follow similar patterns, passing a `data` dictionary in addition to URL parameters:

```python
# From template.py:352-370 (without proxy)
response = await self.client.post(
    f"{url}?{params}",
    data=data,
    headers=headers,
    **kwargs,
)

# From template.py:372-394 (with proxy)
response = post(  # Synchronous httpx.post
    f"{url}?{params}",
    data=data,
    headers=headers,
    proxy=self.proxy,
    follow_redirects=True,
    verify=False,
    timeout=self.timeout,
    **kwargs,
)
```

### Request Logging

All request methods call `__record_request_messages()` to log request details (with Cookie desensitization):

```python
# From template.py:409-423
def __record_request_messages(
    self,
    url: str,
    params: str | None,
    data: dict | None,
    headers: dict,
    **kwargs,
):
    self.log.info(f"URL: {url}", False)
    self.log.info(f"Params: {params}", False)
    self.log.info(f"Data: {data}", False)
    # Cookie desensitization
    desensitize = {k: v for k, v in headers.items() if k != "Cookie"}
    self.log.info(f"Headers: {desensitize}", False)
    self.log.info(f"Other: {kwargs}", False)
```

### Response Processing

All request methods return JSON-parsed responses through `__return_response()`:

```python
# From template.py:396-407
async def __return_response(self, response):
    self.log.info(f"Response URL: {response.url}", False)
    self.log.info(f"Response Code: {response.status_code}", False)
    self.log.info(f"Response Headers: {dict(response.headers)}", False)
    response.raise_for_status()  # Raises HTTPStatusError for 4xx/5xx
    await wait()  # Rate limiting delay
    return response.json()
```

Sources: [src/interface/template.py:300-407]()

---

## Pagination and Cursor Management

The API Request System supports cursor-based pagination for endpoints that return large datasets:

```mermaid
graph TB
    Start["Start Batch Execution"]
    
    CheckFinished{"self.finished?"}
    CheckPages{"self.pages > 0?"}
    
    ExecuteRequest["Execute API Request<br/>with current cursor"]
    
    ParseResponse["Parse JSON Response"]
    
    ExtractData["Extract data[data_key]"]
    
    UpdateCursor["Update self.cursor<br/>from response[cursor]"]
    
    UpdateFinished["Update self.finished<br/>from response[has_more]"]
    
    AppendData["Append data to self.response"]
    
    DecrementPages["Decrement self.pages"]
    
    ProgressUpdate["Update Progress Bar"]
    
    CallbackCheck{"Callback defined?"}
    CallbackExecute["Execute callback()"]
    
    End["Return self.response"]
    
    Start --> CheckFinished
    CheckFinished -->|False| CheckPages
    CheckPages -->|True| ExecuteRequest
    CheckFinished -->|True| End
    CheckPages -->|False| End
    
    ExecuteRequest --> ParseResponse
    ParseResponse --> ExtractData
    ExtractData --> UpdateCursor
    UpdateCursor --> UpdateFinished
    UpdateFinished --> AppendData
    AppendData --> DecrementPages
    DecrementPages --> ProgressUpdate
    ProgressUpdate --> CallbackCheck
    CallbackCheck -->|Yes| CallbackExecute
    CallbackCheck -->|No| CheckFinished
    CallbackExecute --> CheckFinished
```

### Pagination State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `self.cursor` | `int` | Current pagination cursor position |
| `self.pages` | `int` | Maximum pages to fetch (default: 99999) |
| `self.finished` | `bool` | Flag indicating pagination completion |
| `self.response` | `list` | Accumulated response data across all pages |

### Response Validation and State Update

The `check_response()` method validates each API response and updates pagination state:

```python
# From template.py:215-237
def check_response(
    self,
    data_dict: dict,
    data_key: str,
    error_text="",
    cursor="cursor",
    has_more="has_more",
    *args,
    **kwargs,
):
    try:
        if not (d := data_dict[data_key]):
            self.log.warning(error_text)
            self.finished = True
        else:
            self.cursor = data_dict[cursor]  # Update cursor
            self.append_response(d)
            self.finished = not data_dict[has_more]  # Update finished flag
    except KeyError:
        self.log.error(
            _("数据解析失败，请告知作者处理: {data}").format(data=data_dict)
        )
        self.finished = True
```

### API-Specific Cursor Handling

Different APIs use different response field names for pagination. Subclasses can override the default field names:

**Standard Pagination (Most APIs):**
- `cursor`: Numeric offset for the next page
- `has_more`: Boolean indicating more data availability

**Search API Pagination:**
```python
# From search.py:357-393
def check_response(self, data_dict: dict, ...):
    # ...
    self.offset = data_dict[cursor]  # Uses "offset" instead of "cursor"
    self.search_id = data_dict["log_pb"]["impr_id"]  # Extract search_id
    # ...
    self.finished = not data_dict[has_more]
```

The `search_id` is then included in subsequent requests to maintain search session context.

Sources: [src/interface/template.py:178-213](), [src/interface/template.py:215-237](), [src/interface/search.py:357-393]()

---

## Progress Tracking

For batch operations, the API Request System provides progress tracking using the Rich library:

### Progress Object Initialization

The progress display mode is configured at the class level:

```python
# From template.py:449-477
@classmethod
def init_progress_object(cls, server_mode: bool = False) -> None:
    if server_mode:
        cls.progress_object = cls.__fake_progress_object
    else:
        cls.progress_object = cls.__general_progress_object

def __general_progress_object(self):
    return Progress(
        TextColumn(
            "[progress.description]{task.description}",
            style=PROGRESS,
            justify="left",
        ),
        "•",
        BarColumn(),
        "•",
        TimeElapsedColumn(),
        console=self.console,
        transient=True,
        expand=True,
    )

@staticmethod
def __fake_progress_object(*args, **kwargs):
    return FakeProgress()  # No-op for server mode
```

### Progress Display in Batch Execution

```python
# From template.py:192-213
async def run_batch(self, ...):
    with self.progress_object() as progress:
        task_id = progress.add_task(
            _("正在获取{text}数据").format(text=self.text),
            total=None,  # Indeterminate progress
        )
        while not self.finished and self.pages > 0:
            progress.update(task_id)
            await self.run_single(...)
            self.pages -= 1
            if callback:
                await callback()
```

**Progress Modes:**

| Mode | Condition | Behavior |
|------|-----------|----------|
| Interactive | `server_mode=False` | Displays Rich progress bar with elapsed time |
| Server | `server_mode=True` | Uses `FakeProgress` (no-op) to avoid terminal interference |

Sources: [src/interface/template.py:178-213](), [src/interface/template.py:449-477]()

---

## Error Handling and Retry Mechanisms

The API Request System implements multiple layers of error handling:

### Retry Decorator

All HTTP request methods are decorated with `@Retry.retry`, which automatically retries failed requests:

```python
# From template.py:300-322
@Retry.retry
@capture_error_request
async def request_data_get(self, url: str, params: str, headers: dict, ...):
    # Request implementation
```

The `Retry` class (not shown in provided files but referenced) implements exponential backoff and respects `self.max_retry` configuration.

### Error Capture Decorator

The `@capture_error_request` decorator (from `src/tools/capture.py`, not provided) logs and handles exceptions during request execution.

### HTTP Status Validation

Response status codes are validated using `response.raise_for_status()`:

```python
# From template.py:402
response.raise_for_status()  # Raises HTTPStatusError for 4xx/5xx
```

### Response Structure Validation

The `check_response()` method validates the JSON structure and handles missing keys:

```python
# From template.py:224-237
try:
    if not (d := data_dict[data_key]):
        self.log.warning(error_text)
        self.finished = True
    else:
        self.cursor = data_dict[cursor]
        self.append_response(d)
        self.finished = not data_dict[has_more]
except KeyError:
    self.log.error(
        _("数据解析失败，请告知作者处理: {data}").format(data=data_dict)
    )
    self.finished = True
```

### Custom Exceptions

The system defines `DownloaderError` for internal logic errors:

```python
# From error.py:4-13
class DownloaderError(Exception):
    def __init__(self, message: str = ""):
        self.message = message or _("项目代码错误")
        super().__init__(self.message)
```

**Error Handling Flow:**

```mermaid
graph TD
    Request["Execute HTTP Request"]
    
    RetryDecorator["@Retry.retry<br/>Exponential Backoff"]
    CaptureDecorator["@capture_error_request<br/>Log Exception"]
    
    HTTPError{"HTTP Status<br/>Error?"}
    RaiseStatus["raise_for_status()<br/>Raise HTTPStatusError"]
    
    ParseJSON["Parse JSON Response"]
    
    Validate["check_response()<br/>Validate Structure"]
    
    KeyError{"KeyError?"}
    
    Success["Return Data"]
    LogError["Log Error<br/>Set finished=True"]
    
    RetryCheck{"Retry<br/>Count?"}
    RetryWait["Wait with<br/>Exponential Backoff"]
    
    Request --> RetryDecorator
    RetryDecorator --> CaptureDecorator
    CaptureDecorator --> HTTPError
    
    HTTPError -->|Yes| RaiseStatus
    HTTPError -->|No| ParseJSON
    
    RaiseStatus --> RetryCheck
    RetryCheck -->|"< max_retry"| RetryWait
    RetryWait --> Request
    RetryCheck -->|">= max_retry"| LogError
    
    ParseJSON --> Validate
    Validate --> KeyError
    KeyError -->|Yes| LogError
    KeyError -->|No| Success
```

Sources: [src/interface/template.py:300-322](), [src/interface/template.py:396-407](), [src/interface/template.py:224-237](), [src/tools/error.py:4-13]()

---

## API-Specific Implementations

Each API endpoint has a dedicated class that inherits from `API` or `APITikTok` and implements endpoint-specific logic:

### Detail API (Single Item Retrieval)

Retrieves metadata for a single video/post:

```python
# From detail.py:13-33
class Detail(API):
    def __init__(self, params, cookie="", proxy=None, detail_id=...):
        super().__init__(params, cookie, proxy)
        self.detail_id = detail_id
        self.api = f"{self.domain}aweme/v1/web/aweme/detail/"
        self.text = _("作品")

    def generate_params(self) -> dict:
        return self.params | {
            "aweme_id": self.detail_id,
            "version_code": "190500",
            "version_name": "19.5.0",
        }
```

**Response Structure:**
- `data_key`: `"aweme_detail"`
- Returns single dict (not list)
- Always uses `single_page=True`

### Search API (Multi-Channel Search)

Supports four search channels with channel-specific parameters:

```python
# From search.py:15-52
class Search(API):
    search_params = (
        SimpleNamespace(
            note=_("综合搜索"),
            api=f"{API.domain}aweme/v1/web/general/search/single/",
            channel="aweme_general",
            type="general",
            key="data",
        ),
        SimpleNamespace(
            note=_("视频搜索"),
            api=f"{API.domain}aweme/v1/web/search/item/",
            channel="aweme_video_web",
            type="video",
            key="data",
        ),
        SimpleNamespace(
            note=_("用户搜索"),
            api=f"{API.domain}aweme/v1/web/discover/search/",
            channel="aweme_user_web",
            type="user",
            key="user_list",
        ),
        SimpleNamespace(
            note=_("直播搜索"),
            api=f"{API.domain}aweme/v1/web/live/search/",
            channel="aweme_live",
            type="live",
            key="data",
        ),
    )
```

**Channel Configuration:**

| Channel | API Endpoint | data_key | Additional Features |
|---------|-------------|----------|-------------------|
| 0 (General) | `/aweme/v1/web/general/search/single/` | `data` | Filter options (sort, time, duration, range, content type) |
| 1 (Video) | `/aweme/v1/web/search/item/` | `data` | Filter options (sort, time, duration, range) |
| 2 (User) | `/aweme/v1/web/discover/search/` | `user_list` | Fan count filter, user type filter |
| 3 (Live) | `/aweme/v1/web/live/search/` | `data` | Basic search only |

### Hot Board API (Multi-Board Retrieval)

Retrieves trending content from multiple boards in a single run:

```python
# From hot.py:68-101
async def run(self, referer="https://www.douyin.com/discover", ...):
    self.time = f"{datetime.now():%Y_%m_%d_%H_%M_%S}"
    self.set_referer(referer)
    for index, space in enumerate(self.board_params):
        self.index = index
        self.text = _("{space_name}数据").format(space_name=space.name)
        await self.run_single(
            data_key,
            "",
            cursor,
            has_more,
            params=self.generate_params,
            # ...
            index=index,
        )
    return self.time, self.response
```

Returns tuple of `(timestamp, response_list)` where `response_list` contains data from all boards.

### Info API (Batch User Profile Retrieval)

Retrieves brief user profiles using POST method:

```python
# From info.py:12-74
class Info(API):
    def __init__(self, params, cookie="", proxy=None, sec_user_id=...):
        super().__init__(params, cookie, proxy)
        self.api = f"{self.domain}aweme/v1/web/im/user/info/"
        self.sec_user_id = sec_user_id
        # ...

    def __generate_data(self) -> dict:
        if isinstance(self.sec_user_id, str):
            self.sec_user_id = [self.sec_user_id]
        value = f"[{','.join(f'"{i}"' for i in self.sec_user_id)}]"
        return {
            "sec_user_ids": value,
        }
```

Accepts single or multiple `sec_user_id` values and sends them as POST data.

### TikTok Detail API

Equivalent to Douyin's Detail API but with TikTok-specific endpoint and parameters:

```python
# From detail_tiktok.py:13-31
class DetailTikTok(APITikTok):
    def __init__(self, params, cookie="", proxy=None, detail_id=...):
        super().__init__(params, cookie, proxy)
        self.detail_id = detail_id
        self.api = f"{self.domain}/api/item/detail/"
        self.text = _("作品")

    def generate_params(self) -> dict:
        return self.params | {
            "itemId": self.detail_id,  # Note: different parameter name
        }
```

**Response Structure:**
- `data_key`: `None` (uses hardcoded path in `check_response()`)
- Extracts from `data_dict["itemInfo"]["itemStruct"]`

Sources: [src/interface/detail.py:13-33](), [src/interface/search.py:15-52](), [src/interface/hot.py:68-101](), [src/interface/info.py:12-74](), [src/interface/detail_tiktok.py:13-31]()

---

## Configuration and Browser Fingerprinting

The API Request System uses extensive browser fingerprinting to mimic legitimate web client requests. These parameters are configured in `settings.json` and loaded by the `Parameter` class:

### Browser Information Configuration

```json
{
  "browser_info": {
    "User-Agent": "Mozilla/5.0 ...",
    "pc_libra_divert": "Windows",
    "browser_language": "zh-CN",
    "browser_platform": "Win32",
    "browser_name": "Chrome",
    "browser_version": "139.0.0.0",
    "engine_name": "Blink",
    "engine_version": "139.0.0.0",
    "os_name": "Windows",
    "os_version": "10",
    "webid": ""
  },
  "browser_info_tiktok": {
    "User-Agent": "Mozilla/5.0 ...",
    "app_language": "zh-Hans",
    "browser_language": "zh-CN",
    "browser_name": "Mozilla",
    "browser_platform": "Win32",
    "browser_version": "5.0 ...",
    "language": "zh-Hans",
    "os": "windows",
    "priority_region": "CN",
    "region": "US",
    "tz_name": "Asia/Shanghai",
    "webcast_language": "zh-Hans",
    "device_id": ""
  }
}
```

### Request Configuration

Additional request-related settings:

| Setting | Default | Purpose |
|---------|---------|---------|
| `timeout` | `10` | Request timeout in seconds |
| `max_retry` | `5` | Maximum retry attempts |
| `max_pages` | `0` | Maximum pages to fetch (0 = unlimited) |
| `chunk` | `1024 * 1024 * 2` | Download chunk size (2MB) |
| `proxy` | `""` | Douyin proxy URL |
| `proxy_tiktok` | `""` | TikTok proxy URL |

These settings are read from `settings.json` and passed to API instances through the `Parameter` object.

Sources: [src/config/settings.py:93-120](), [src/config/settings.py:84-87]()

---

## Summary of Key Components

| Component | File | Key Classes/Methods | Purpose |
|-----------|------|-------------------|---------|
| Base Classes | `src/interface/template.py` | `API`, `APITikTok` | Foundation for all API implementations |
| Request Execution | `src/interface/template.py` | `run()`, `run_single()`, `run_batch()` | Orchestrate API request flow |
| HTTP Methods | `src/interface/template.py` | `request_data_get()`, `request_data_post()` | Execute HTTP requests with retry |
| Parameter Signing | `src/interface/template.py` | `deal_url_params()` | Add anti-bot signatures |
| Response Validation | `src/interface/template.py` | `check_response()`, `append_response()` | Parse and validate responses |
| Detail Retrieval | `src/interface/detail.py` | `Detail` | Single video/post metadata |
| Search | `src/interface/search.py` | `Search` | Multi-channel search with filters |
| Hot Boards | `src/interface/hot.py` | `Hot` | Trending content retrieval |
| User Info | `src/interface/info.py` | `Info` | Batch user profile retrieval |
| TikTok Detail | `src/interface/detail_tiktok.py` | `DetailTikTok` | TikTok video metadata |
| Error Handling | `src/tools/error.py` | `DownloaderError` | Custom exceptions |
| Progress Tracking | `src/tools/__init__.py` | `FakeProgress` | Progress display abstractions |

Sources: [src/interface/template.py](), [src/interface/detail.py](), [src/interface/search.py](), [src/interface/hot.py](), [src/interface/info.py](), [src/interface/detail_tiktok.py](), [src/tools/error.py](), [src/tools/__init__.py]()

---

# Page: Data Extraction

# Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)

</details>



## Purpose and Scope

The Data Extraction subsystem transforms raw JSON responses from platform APIs into structured, validated data dictionaries ready for storage and download operations. The `Extractor` class ([src/extract/extractor.py]()) serves as the central component, implementing platform-specific parsing logic for both Douyin and TikTok, handling multiple content types (posts, comments, users, live streams, searches), and applying user-defined filters before data persistence.

For information about the API request system that provides raw JSON data to the extractor, see [API Request System](#5.2). For information about how extracted data is used for file downloads, see [Content Downloading](#6). For information about metadata storage after extraction, see [Storage Formats](#7.1).

---

## System Overview

```mermaid
graph TD
    subgraph "Input"
        APIResponse["API JSON Response<br/>list[dict]"]
        ExtractionParams["Extraction Parameters<br/>type, tiktok, filters"]
    end
    
    subgraph "Extractor Class"
        TypeDispatch["Type Dispatch<br/>self.type dict"]
        BatchExtract["__batch()<br/>Batch Downloads"]
        DetailExtract["__detail()<br/>Single Posts"]
        CommentExtract["__comment()<br/>Comments"]
        LiveExtract["__live()<br/>Live Streams"]
        UserExtract["__user()<br/>User Profiles"]
        SearchExtract["__search()<br/>Search Results"]
        HotExtract["__hot()<br/>Hot Board"]
        MusicExtract["__music()<br/>Music Collections"]
    end
    
    subgraph "Platform Processing"
        DouyinMethods["Douyin Methods<br/>__extract_batch<br/>__extract_detail_info<br/>__extract_video_info"]
        TikTokMethods["TikTok Methods<br/>__extract_batch_tiktok<br/>__extract_detail_info_tiktok<br/>__extract_video_info_tiktok"]
    end
    
    subgraph "Data Processing"
        SimpleNamespace["generate_data_object()<br/>dict to SimpleNamespace"]
        SafeExtract["safe_extract()<br/>Nested Attribute Access"]
        Filters["Filtering<br/>__date_filter<br/>__condition_filter<br/>__clean_extract_data"]
    end
    
    subgraph "Output"
        StructuredData["Structured Data<br/>list[dict]"]
        RecordManager["RecordManager<br/>Schema Validation"]
    end
    
    APIResponse --> TypeDispatch
    ExtractionParams --> TypeDispatch
    
    TypeDispatch --> BatchExtract
    TypeDispatch --> DetailExtract
    TypeDispatch --> CommentExtract
    TypeDispatch --> LiveExtract
    TypeDispatch --> UserExtract
    TypeDispatch --> SearchExtract
    TypeDispatch --> HotExtract
    TypeDispatch --> MusicExtract
    
    BatchExtract --> DouyinMethods
    BatchExtract --> TikTokMethods
    DetailExtract --> DouyinMethods
    DetailExtract --> TikTokMethods
    
    DouyinMethods --> SimpleNamespace
    TikTokMethods --> SimpleNamespace
    SimpleNamespace --> SafeExtract
    SafeExtract --> Filters
    
    Filters --> StructuredData
    StructuredData --> RecordManager
    
    style TypeDispatch fill:#f9f9f9
    style SimpleNamespace fill:#f9f9f9
    style Filters fill:#f9f9f9
```

**Sources:** [src/extract/extractor.py:43-162](), [src/storage/manager.py:17-649]()

---

## Core Class: Extractor

The `Extractor` class implements a type-based dispatch system that routes raw API responses to specialized extraction methods based on content type.

### Initialization and Type Dispatch

[src/extract/extractor.py:76-89]()

```mermaid
graph LR
    Extractor["Extractor.__init__"]
    TypeDict["self.type dict"]
    
    Batch["'batch': __batch"]
    Detail["'detail': __detail"]
    Comment["'comment': __comment"]
    Live["'live': __live"]
    User["'user': __user"]
    Search["'search': __search"]
    Hot["'hot': __hot"]
    Music["'music': __music"]
    
    Extractor --> TypeDict
    TypeDict --> Batch
    TypeDict --> Detail
    TypeDict --> Comment
    TypeDict --> Live
    TypeDict --> User
    TypeDict --> Search
    TypeDict --> Hot
    TypeDict --> Music
```

The `run()` method ([src/extract/extractor.py:152-162]()) serves as the entry point, accepting:
- `data`: List of raw JSON dictionaries from API
- `recorder`: Storage backend for persistence
- `type_`: Content type identifier ("batch", "detail", "comment", etc.)
- `tiktok`: Boolean flag for platform-specific processing
- `**kwargs`: Additional parameters (filters, mode, identifiers)

**Sources:** [src/extract/extractor.py:43-162]()

---

## Data Transformation Pipeline

### JSON to SimpleNamespace Conversion

The extractor uses `SimpleNamespace` objects for safe nested attribute access:

[src/extract/extractor.py:113-127]()

```mermaid
graph TD
    RawDict["Raw Dict<br/>{author: {nickname: 'user'}}"]
    GenDataObj["generate_data_object()"]
    SimpleNS["SimpleNamespace<br/>data.author.nickname"]
    
    Dict["dict<br/>Recursive Check"]
    List["list<br/>Recursive Check"]
    Primitive["Primitive Value<br/>Return as-is"]
    
    RawDict --> GenDataObj
    GenDataObj --> Dict
    Dict -->|"isinstance(element, dict)"| SimpleNS
    GenDataObj --> List
    List -->|"isinstance(element, list)"| SimpleNS
    GenDataObj --> Primitive
    
    style GenDataObj fill:#f9f9f9
```

**Sources:** [src/extract/extractor.py:113-127]()

### Safe Attribute Extraction

The `safe_extract()` static method ([src/extract/extractor.py:129-150]()) provides robust nested attribute access with fallback defaults:

| Feature | Implementation |
|---------|----------------|
| **Dot Notation** | `"author.nickname"` → `data.author.nickname` |
| **Array Indexing** | `"images[0]"` → `data.images[0]` |
| **Mixed Access** | `"video.bit_rate[0].FPS"` → Complex nested extraction |
| **Default Values** | Returns specified default if any attribute missing |

**Example Usage:**
```python
# Extract nested video URL with array indexing
url = self.safe_extract(data, "video.play_addr.url_list[0]", default="")

# Extract with fallback integer
count = self.safe_extract(data, "statistics.digg_count", default=-1)
```

**Sources:** [src/extract/extractor.py:129-150]()

---

## Content Type Extraction

### Detail Extraction (Posts/Videos)

Detail extraction handles the most complex content type, processing posts, videos, image galleries, and live photos.

```mermaid
graph TD
    BatchMethod["__batch() / __detail()"]
    Container["SimpleNamespace Container<br/>all_data, template, cache"]
    
    Platform{"tiktok<br/>flag?"}
    ExtractBatch["__extract_batch()<br/>Douyin"]
    ExtractBatchTK["__extract_batch_tiktok()<br/>TikTok"]
    
    DetailInfo["__extract_detail_info()<br/>ID, desc, create_time"]
    AccountInfo["__extract_account_info()<br/>uid, nickname, signature"]
    Classify["__classifying_detail()<br/>Content Type Detection"]
    
    ImageType{"Has<br/>images?"}
    VideoExtract["__extract_video_info()<br/>duration, download URL"]
    ImageExtract["__extract_image_info()<br/>multiple URLs"]
    LivePhotoExtract["__extract_image_info()<br/>suffix='mp4'"]
    
    Statistics["__extract_statistics()<br/>digg/comment/share counts"]
    Music["__extract_music()<br/>music_url"]
    Tags["__extract_tags()<br/>hashtags"]
    Extra["__extract_extra_info()<br/>anchor_info JSON"]
    
    BatchMethod --> Container
    Container --> Platform
    Platform -->|"False"| ExtractBatch
    Platform -->|"True"| ExtractBatchTK
    
    ExtractBatch --> DetailInfo
    ExtractBatchTK --> DetailInfo
    DetailInfo --> AccountInfo
    AccountInfo --> Classify
    
    Classify --> ImageType
    ImageType -->|"Yes + video"| LivePhotoExtract
    ImageType -->|"Yes only"| ImageExtract
    ImageType -->|"No"| VideoExtract
    
    VideoExtract --> Statistics
    ImageExtract --> Statistics
    LivePhotoExtract --> Statistics
    Statistics --> Music
    Music --> Tags
    Tags --> Extra
    
    style Platform fill:#f9f9f9
    style ImageType fill:#f9f9f9
```

**Sources:** [src/extract/extractor.py:164-250](), [src/extract/extractor.py:305-366]()

#### Content Classification Logic

[src/extract/extractor.py:339-366]()

| Condition | Type Assigned | Downloads Field |
|-----------|---------------|-----------------|
| `data.images` exists + `images[*].video` exists | 实况 (Live Photo) | List of MP4 URLs |
| `data.images` exists only | 图集 (Image Gallery) | List of image URLs |
| No images | 视频 (Video) | Single video URL |

#### Video Download URL Selection

The extractor selects the highest quality video URL from available bitrates ([src/extract/extractor.py:504-564]()):

```python
# Algorithm: Sort by (max_dimension, FPS, bitrate, data_size)
bit_rate.sort(key=lambda x: (max(x[3], x[4]), x[0], x[1], x[2]))
# Return highest quality: height, width, url
return (bit_rate[-1][-3], bit_rate[-1][-2], bit_rate[-1][-1][VIDEO_INDEX])
```

**Sources:** [src/extract/extractor.py:339-366](), [src/extract/extractor.py:476-564]()

### Comment Extraction

Comments include nested reply structures and multimedia attachments.

[src/extract/extractor.py:1015-1074]()

**Extracted Fields:**
- `cid`: Comment ID
- `text`: Comment text content
- `image`: Attached image URL (from `image_list[*].origin_url.url_list[*]`)
- `sticker`: Sticker URL (from `sticker.static_url.url_list[*]`)
- `reply_to_reply_id`: Parent comment ID for nested replies
- `reply_comment_total`: Number of replies to this comment
- `digg_count`: Like count

**Reply ID Extraction:**
The class method `extract_reply_ids()` ([src/extract/extractor.py:1076-1098]()) identifies comments with replies for recursive fetching:

```python
if container.cache["reply_comment_total"] > 0:
    container.reply_ids.append(container.cache["cid"])
```

**Sources:** [src/extract/extractor.py:1015-1098]()

### User Profile Extraction

[src/extract/extractor.py:1174-1249]()

Extracts comprehensive user metadata including:

| Category | Fields |
|----------|--------|
| **Identity** | `uid`, `sec_uid`, `unique_id`, `short_id`, `nickname` |
| **Demographics** | `gender`, `user_age`, `city`, `province`, `country`, `ip_location` |
| **Statistics** | `follower_count`, `following_count`, `total_favorited`, `aweme_count` |
| **Media** | `avatar` (from `avatar_larger.url_list[*]`), `cover` (background image) |
| **Verification** | `verify` (custom verification), `enterprise` (business account) |

**Sources:** [src/extract/extractor.py:1174-1249]()

### Live Stream Extraction

[src/extract/extractor.py:1100-1172]()

```mermaid
graph LR
    LiveData["API Response"]
    Platform{"tiktok?"}
    
    DouyinLive["__extract_live_data()<br/>Douyin Format"]
    TikTokLive["__extract_live_data_tiktok()<br/>TikTok Format"]
    
    DouyinFields["status<br/>title<br/>flv_pull_url dict<br/>hls_pull_url_map dict<br/>cover<br/>user_count_str"]
    
    TikTokFields["id_str<br/>title<br/>like_count<br/>user_count<br/>flv_pull_url dict<br/>display_id"]
    
    LiveData --> Platform
    Platform -->|"False"| DouyinLive
    Platform -->|"True"| TikTokLive
    DouyinLive --> DouyinFields
    TikTokLive --> TikTokFields
```

**Stream URL Dictionaries:**
Both platforms return stream URLs as dictionaries (converted from `SimpleNamespace` via `vars()`):
- `flv_pull_url`: FLV format streams with quality keys
- `hls_pull_url_map`: HLS format streams (Douyin only)

**Sources:** [src/extract/extractor.py:1100-1172]()

### Search Results Extraction

Search extraction handles four result types via `tab` parameter ([src/extract/extractor.py:1251-1387]()):

```mermaid
graph TD
    SearchMethod["__search()"]
    TabRouter{"tab<br/>parameter"}
    
    General["tab in {0, 1}<br/>__search_general()"]
    User["tab == 2<br/>__search_user()"]
    Live["tab == 3<br/>__search_live()"]
    
    GeneralClassify["__search_result_classify()<br/>Multiple Result Types"]
    
    AwemeInfo["aweme_info<br/>Single Post"]
    MixInfo["aweme_mix_info.mix_items<br/>Mix Posts"]
    CardInfo["card_info.attached_info.aweme_list<br/>Card Posts"]
    UserList["user_list[*].items<br/>User Posts"]
    
    SearchMethod --> TabRouter
    TabRouter --> General
    TabRouter --> User
    TabRouter --> Live
    
    General --> GeneralClassify
    GeneralClassify --> AwemeInfo
    GeneralClassify --> MixInfo
    GeneralClassify --> CardInfo
    GeneralClassify --> UserList
    
    style TabRouter fill:#f9f9f9
```

**Sources:** [src/extract/extractor.py:1251-1387]()

---

## Platform-Specific Extraction

### Douyin vs TikTok Differences

The extractor maintains parallel extraction methods for each platform due to structural differences in API responses:

```mermaid
graph TB
    subgraph "Douyin Methods"
        DYBatch["__extract_batch()"]
        DYDetail["__extract_detail_info()"]
        DYVideo["__extract_video_info()"]
        DYImage["__extract_image_info()"]
        DYAccount["__extract_account_info()"]
        DYStats["__extract_statistics()"]
        DYTags["__extract_tags()"]
        
        DYFields["Field Names<br/>aweme_id<br/>create_time<br/>sec_uid<br/>uid<br/>digg_count<br/>video_tag"]
    end
    
    subgraph "TikTok Methods"
        TKBatch["__extract_batch_tiktok()"]
        TKDetail["__extract_detail_info_tiktok()"]
        TKVideo["__extract_video_info_tiktok()"]
        TKImage["__extract_image_info_tiktok()"]
        TKAccount["__extract_account_info_tiktok()"]
        TKStats["__extract_statistics_tiktok()"]
        TKTags["__extract_tags_tiktok()"]
        
        TKFields["Field Names<br/>id<br/>createTime<br/>secUid<br/>author.id<br/>diggCount<br/>textExtra"]
    end
    
    DYBatch --> DYDetail
    DYDetail --> DYVideo
    DYDetail --> DYImage
    DYBatch --> DYAccount
    DYBatch --> DYStats
    DYBatch --> DYTags
    DYDetail --> DYFields
    
    TKBatch --> TKDetail
    TKDetail --> TKVideo
    TKDetail --> TKImage
    TKBatch --> TKAccount
    TKBatch --> TKStats
    TKBatch --> TKTags
    TKDetail --> TKFields
```

**Sources:** [src/extract/extractor.py:219-250](), [src/extract/extractor.py:305-366](), [src/extract/extractor.py:789-819]()

### Key Platform Differences

| Aspect | Douyin | TikTok |
|--------|--------|--------|
| **Post ID** | `aweme_id` | `id` |
| **Timestamp** | `create_time` (seconds) | `createTime` (seconds) |
| **User ID** | `author.uid` / `author.sec_uid` | `author.id` / `author.secUid` |
| **Statistics** | `statistics.digg_count` | `stats.diggCount` |
| **Music** | `music.play_url.url_list[*]` | `music.playUrl` (direct URL) |
| **Video Bitrate** | `video.bit_rate[*]` | `video.bitrateInfo[*]` |
| **Image Posts** | `images[*].url_list[*]` | `imagePost.images[*].imageURL.urlList[*]` |
| **Tags** | `video_tag[*].tag_name` | `textExtra[*].hashtagName` |

**Sources:** [src/extract/extractor.py:61-74](), [src/extract/extractor.py:322-366](), [src/extract/extractor.py:566-653]()

---

## Data Filtering and Validation

### Date Range Filtering

Two filtering methods exist for different stages of processing:

**1. Post-Extraction Filtering** ([src/extract/extractor.py:1425-1435]()):
```python
def __date_filter(container: SimpleNamespace):
    result = []
    for item in container.all_data:
        create_time = datetime.fromtimestamp(item["create_timestamp"]).date()
        if container.earliest <= create_time <= container.latest:
            result.append(item)
    container.all_data = result
```

**2. Pre-Extraction Filtering** ([src/extract/extractor.py:1437-1473]()):
Used to filter data before expensive extraction operations:
```python
def source_date_filter(self, data: list[dict], earliest, latest, tiktok=False):
    # Filters on raw JSON using "create_time" or "createTime"
    # Returns filtered list before full extraction
```

**Sources:** [src/extract/extractor.py:1425-1473]()

### Custom Condition Filtering

[src/extract/extractor.py:204-210]()

The `__condition_filter()` method applies user-defined filter functions from `src/custom/__init__.py`:

```python
def __condition_filter(container: SimpleNamespace):
    result = [i for i in container.all_data if condition_filter(i)]
    container.all_data = result
```

The `condition_filter` function allows users to implement custom filtering logic based on any extracted field.

**Sources:** [src/extract/extractor.py:204-210](), [src/custom/__init__.py:30]()

### Data Cleaning and Validation

**Clean Extract Data** ([src/extract/extractor.py:1507-1510]()):
Removes invalid entries based on required key presence:
```python
def __clean_extract_data(data: list[dict], key: str) -> list[dict]:
    return [i for i in data if i.get(key)]
```

**Required Keys by Type:**
- Detail: `id` (post ID must exist)
- Comment: `cid` (comment ID must exist)  
- User: `sec_uid` (user secure ID must exist)

**Sources:** [src/extract/extractor.py:58-60](), [src/extract/extractor.py:1507-1510]()

---

## Schema Integration with RecordManager

The `RecordManager` class ([src/storage/manager.py:17-649]()) defines comprehensive schemas that the `Extractor` populates.

### Detail Schema

The detail schema contains 35 fields ([src/storage/manager.py:20-173]()):

```mermaid
graph TD
    subgraph "Basic Information"
        Type["type<br/>作品类型"]
        ID["id<br/>作品ID"]
        Desc["desc<br/>作品描述"]
        CreateTime["create_time<br/>发布时间"]
    end
    
    subgraph "Author Information"
        UID["uid<br/>UID"]
        SecUID["sec_uid<br/>SEC_UID"]
        Nickname["nickname<br/>账号昵称"]
        Signature["signature<br/>账号签名"]
        UserAge["user_age<br/>年龄"]
    end
    
    subgraph "Media Information"
        Duration["duration<br/>视频时长"]
        Height["height<br/>视频高度"]
        Width["width<br/>视频宽度"]
        Downloads["downloads<br/>下载地址"]
        StaticCover["static_cover<br/>静态封面"]
        DynamicCover["dynamic_cover<br/>动态封面"]
    end
    
    subgraph "Engagement Statistics"
        DiggCount["digg_count<br/>点赞数量"]
        CommentCount["comment_count<br/>评论数量"]
        CollectCount["collect_count<br/>收藏数量"]
        ShareCount["share_count<br/>分享数量"]
        PlayCount["play_count<br/>播放数量"]
    end
    
    subgraph "Music Information"
        MusicAuthor["music_author<br/>音乐作者"]
        MusicTitle["music_title<br/>音乐标题"]
        MusicURL["music_url<br/>音乐链接"]
    end
```

**Sources:** [src/storage/manager.py:20-173](), [src/storage/manager.py:542-559]()

### Comment Schema

17 fields for comment data ([src/storage/manager.py:174-257]()):

| Field | Description | Type |
|-------|-------------|------|
| `cid` | Comment ID | TEXT |
| `text` | Comment content | TEXT |
| `image` | Comment image URL | TEXT |
| `sticker` | Comment sticker URL | TEXT |
| `digg_count` | Like count | INTEGER |
| `reply_comment_total` | Reply count | INTEGER |
| `reply_id` | Reply ID | TEXT |
| `reply_to_reply_id` | Parent reply ID | TEXT |
| `ip_label` | IP location | TEXT |

**Sources:** [src/storage/manager.py:174-257]()

### User Schema

26 fields for user profiles ([src/storage/manager.py:258-384]()):

| Category | Fields |
|----------|--------|
| **Counts** | `aweme_count`, `total_favorited`, `favoriting_count`, `follower_count`, `following_count` |
| **Location** | `country`, `province`, `city`, `district`, `ip_location` |
| **Verification** | `verify`, `enterprise` |
| **Media** | `avatar`, `cover` |

**Sources:** [src/storage/manager.py:258-384]()

---

## Preprocessing and Metadata Extraction

### Account and Mix Information Extraction

The `preprocessing_data()` method ([src/extract/extractor.py:837-927]()) extracts account or mix metadata before batch processing:

```mermaid
graph TD
    PreprocessInput["preprocessing_data()<br/>data, mode, mark, IDs"]
    
    DataType{"data<br/>type?"}
    
    DictPath["dict<br/>Account API Response"]
    ListPath["list<br/>Post Data"]
    
    UserInfo["get_user_info() /<br/>get_user_info_tiktok()"]
    ValidateUID["Validate sec_uid<br/>matches user_id"]
    
    ModeRouter{"mode"}
    
    PostMode["mode == 'post'<br/>Extract from author"]
    MixMode["mode == 'mix'<br/>Extract from mix_info"]
    CollectsMode["mode == 'collects'<br/>Use collect_name"]
    
    SelectItem["__select_item()<br/>Find matching item by ID"]
    ExtractPretreat["__extract_pretreatment_data()<br/>Extract id, name, mark"]
    
    FilterName["CLEANER.filter_name()<br/>Sanitize names"]
    
    Output["Return: (id, name, mark)"]
    
    PreprocessInput --> DataType
    DataType -->|"dict"| DictPath
    DataType -->|"list"| ListPath
    
    DictPath --> UserInfo
    UserInfo --> ValidateUID
    ValidateUID --> FilterName
    
    ListPath --> ModeRouter
    ModeRouter --> PostMode
    ModeRouter --> MixMode
    ModeRouter --> CollectsMode
    
    PostMode --> SelectItem
    MixMode --> SelectItem
    CollectsMode --> FilterName
    
    SelectItem --> ExtractPretreat
    ExtractPretreat --> FilterName
    FilterName --> Output
    
    style DataType fill:#f9f9f9
    style ModeRouter fill:#f9f9f9
```

**Sources:** [src/extract/extractor.py:837-963]()

### Extract Parameters Configuration

Platform-specific parameter mappings ([src/extract/extractor.py:61-74]()):

```python
extract_params_tiktok = {
    "sec_uid": "author.secUid",
    "mix_id": "playlistId",
    "uid": "author.id",
    "nickname": "author.nickname",
    "mix_title": "playlistId",  # TikTok doesn't return mix title
}

extract_params = {
    "sec_uid": "author.sec_uid",
    "mix_id": "mix_info.mix_id",
    "uid": "author.uid",
    "nickname": "author.nickname",
    "mix_title": "mix_info.mix_name",
}
```

**Sources:** [src/extract/extractor.py:61-74]()

---

## Text Processing and Cleaning

### Description Cleaning

[src/extract/extractor.py:284-294]()

The extractor applies two-stage description processing:

1. **Extract Description:** Retrieves `desc` field from data
2. **Clean Description:** Applies `CLEANER.filter()` and `CLEANER.clear_spaces()` ([src/extract/extractor.py:293-294]()):

```python
def __clean_description(self, desc: str) -> str:
    return self.cleaner.clear_spaces(self.cleaner.filter(desc))
```

The `CLEANER` object (from `Parameter`) removes illegal filename characters and normalizes whitespace.

**Sources:** [src/extract/extractor.py:284-294]()

### Name Sanitization

The `CLEANER.filter_name()` method sanitizes user-provided names for filesystem compatibility:

```python
name = self.cleaner.filter_name(
    self.safe_extract(data, "nickname", "已注销账号"),
    default="无效账号昵称",
)
```

Applied to:
- Account nicknames
- Mix titles
- Custom marks
- File/folder names

**Sources:** [src/extract/extractor.py:821-835](), [src/extract/extractor.py:864-871]()

---

## Time Conversion Utilities

### Douyin Time Conversion

[src/extract/extractor.py:655-658]()

Converts milliseconds to HH:MM:SS format:
```python
def time_conversion(time_: int) -> str:
    second = time_ // 1000
    return f"{second // 3600:0>2d}:{second % 3600 // 60:0>2d}:{second % 3600 % 60:0>2d}"
```

### TikTok Time Conversion

[src/extract/extractor.py:660-664]()

Converts seconds to HH:MM:SS format:
```python
def time_conversion_tiktok(seconds: int) -> str:
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))
```

### Date Formatting

[src/extract/extractor.py:296-303]()

Converts Unix timestamps to configured date format:
```python
def __format_date(self, data: int) -> str:
    return strftime(self.date_format, localtime(data or None))
```

The `date_format` is configured in `Parameter` (default: `"%Y-%m-%d %H:%M:%S"`).

**Sources:** [src/extract/extractor.py:296-303](), [src/extract/extractor.py:655-664]()

---

## Integration with Download Pipeline

### Data Flow to Downloader

The `Extractor` prepares data structures consumed by the `Downloader` class:

```mermaid
graph LR
    ExtractorOutput["Extractor Output<br/>list[dict]"]
    
    subgraph "Required Fields for Download"
        ID["id<br/>Deduplication check"]
        Type["type<br/>图集/视频/实况"]
        Downloads["downloads<br/>URL or list[URL]"]
        Desc["desc<br/>Filename generation"]
        Nickname["nickname<br/>Folder organization"]
        MusicURL["music_url<br/>Optional music download"]
        Covers["static_cover<br/>dynamic_cover<br/>Optional cover download"]
    end
    
    DownloaderBatch["Downloader.run_batch()"]
    
    ExtractorOutput --> ID
    ExtractorOutput --> Type
    ExtractorOutput --> Downloads
    ExtractorOutput --> Desc
    ExtractorOutput --> Nickname
    ExtractorOutput --> MusicURL
    ExtractorOutput --> Covers
    
    ID --> DownloaderBatch
    Type --> DownloaderBatch
    Downloads --> DownloaderBatch
    Desc --> DownloaderBatch
    Nickname --> DownloaderBatch
    MusicURL --> DownloaderBatch
    Covers --> DownloaderBatch
```

**Sources:** [src/extract/extractor.py:164-202](), [src/downloader/download.py:291-349]()

### Content Type Dispatch in Downloader

[src/downloader/download.py:320-345]()

The `Downloader` uses the `type` field extracted by `Extractor` to route downloads:

```python
if (t := item["type"]) == "图集":
    await self.download_image(**params, type_="图集", skipped=count.skipped_image)
elif t == "视频":
    await self.download_video(**params, type_="视频", skipped=count.skipped_video)
elif t == "实况":
    await self.download_image(suffix="mp4", type_="实况", **params, skipped=count.skipped_live)
```

**Sources:** [src/downloader/download.py:320-345]()

---

## Error Handling and Logging

### Extraction Failure Handling

[src/extract/extractor.py:98-100]()

```python
try:
    return {"nickname": data["nickname"], "sec_uid": data["sec_uid"], "uid": data["uid"]}
except (KeyError, TypeError):
    self.log.error(_("提取账号信息失败: {data}").format(data=data))
    return {}
```

Common error scenarios:
- Missing required keys in API response
- Type mismatches in nested structures
- Invalid attribute chains in `safe_extract()`

### Extraction Success Logging

[src/extract/extractor.py:1480-1483]()

```python
def __extract_item_records(self, data: list[dict]):
    for i in data:
        self.log.info(f"{i['type']} {i['id']} 数据提取成功", False)
```

Logs successful extraction of each item with type and ID for tracking.

**Sources:** [src/extract/extractor.py:98-100](), [src/extract/extractor.py:1480-1483]()

---

## Specialized Extraction Methods

### Mix and Collection Information

**Extract Mix Collections** ([src/extract/extractor.py:1485-1494]()):
```python
@classmethod
def extract_mix_collect_info(cls, data: list[dict]) -> list[dict]:
    data = cls.generate_data_object(data)
    return [
        {"title": Extractor.safe_extract(i, "mix_name"), "id": Extractor.safe_extract(i, "mix_id")}
        for i in data
    ]
```

**Extract User Collections** ([src/extract/extractor.py:1496-1505]()):
```python
@classmethod
def extract_collects_info(cls, data: list[dict]) -> list[dict]:
    data = cls.generate_data_object(data)
    return [
        {"name": Extractor.safe_extract(i, "collects_name"), "id": Extractor.safe_extract(i, "collects_id_str")}
        for i in data
    ]
```

These methods extract collection metadata for display in UI/CLI selection menus.

**Sources:** [src/extract/extractor.py:1485-1505]()

### Extract Mix ID from Post

[src/extract/extractor.py:1475-1478]()

```python
@classmethod
def extract_mix_id(cls, data: dict) -> str:
    data = cls.generate_data_object(data)
    return cls.safe_extract(data, "mix_info.mix_id")
```

Used to identify which mix a post belongs to for organization purposes.

**Sources:** [src/extract/extractor.py:1475-1478]()

---

## Summary Statistics

### Count Logging

[src/extract/extractor.py:212-217]()

```python
def __summary_detail(self, data: list[dict]):
    self.log.info(_("筛选处理后作品数量: {count}").format(count=len(data)))
```

Reports the final count of items after all filtering operations.

**Sources:** [src/extract/extractor.py:212-217]()

---

## Configuration Constants

### Index Constants

The extractor uses index constants from `src/custom/__init__.py` to select preferred quality/format from array responses:

| Constant | Purpose |
|----------|---------|
| `IMAGE_INDEX` | Image URL selection from `url_list` |
| `IMAGE_TIKTOK_INDEX` | TikTok image URL selection |
| `VIDEO_INDEX` | Video URL selection (Douyin) |
| `VIDEO_TIKTOK_INDEX` | Video URL selection (TikTok) |
| `MUSIC_INDEX` | Music URL selection |
| `STATIC_COVER_INDEX` | Static cover image selection |
| `DYNAMIC_COVER_INDEX` | Dynamic cover image selection |
| `AVATAR_LARGER_INDEX` | Avatar URL selection |
| `LIVE_COVER_INDEX` | Live stream cover selection |
| `COMMENT_IMAGE_INDEX` | Comment image selection |

These indices typically select the first (index 0) or last item in URL arrays depending on quality preferences.

**Sources:** [src/extract/extractor.py:8-30]()

---

# Page: Content Types

# Content Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)
- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/search.py](src/interface/search.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/tools/error.py](src/tools/error.py)

</details>



This document details the different types of content that can be acquired from Douyin and TikTok platforms through the data acquisition pipeline. For information about how content is extracted and processed after retrieval, see [Data Extraction](#5.3). For information about how downloaded media files are managed, see [Content Downloading](#6).

The system supports nine primary content categories, each with dedicated API classes and specialized data schemas. Content types are implemented as subclasses of the `API` or `APITikTok` base templates, following platform-specific architectural patterns described in [Dual-Platform Architecture](#2.3).

---

## Content Type Architecture

The following diagram maps each supported content type to its implementing API class and primary data structure:

```mermaid
graph TB
    subgraph "Content Categories"
        Works["Individual Works"]
        Accounts["Account Content"]
        Collections["Collection Content"]
        Social["Social Interactions"]
        Discovery["Discovery & Search"]
        Trending["Trending Content"]
    end
    
    subgraph "Douyin API Classes"
        Detail["Detail<br/>src/interface/detail.py"]
        Info["Info<br/>src/interface/info.py"]
        Collection["Collection<br/>src/interface/collection.py"]
        Collects["Collects<br/>src/interface/collects.py"]
        CollectsDetail["CollectsDetail"]
        CollectsMix["CollectsMix"]
        CollectsSeries["CollectsSeries"]
        CollectsMusic["CollectsMusic"]
        Comment["Comment<br/>src/interface/comment.py"]
        Reply["Reply"]
        Search["Search<br/>src/interface/search.py"]
        Hot["Hot<br/>src/interface/hot.py"]
    end
    
    subgraph "TikTok API Classes"
        DetailTikTok["DetailTikTok<br/>src/interface/detail_tiktok.py"]
        CommentTikTok["CommentTikTok<br/>src/interface/comment_tiktok.py"]
        ReplyTikTok["ReplyTikTok"]
    end
    
    Works --> Detail
    Works --> DetailTikTok
    
    Accounts --> Info
    
    Collections --> Collection
    Collections --> Collects
    Collects --> CollectsDetail
    Collects --> CollectsMix
    Collects --> CollectsSeries
    Collects --> CollectsMusic
    
    Social --> Comment
    Social --> Reply
    Social --> CommentTikTok
    Social --> ReplyTikTok
    
    Discovery --> Search
    
    Trending --> Hot
```

**Sources**: [src/interface/detail.py:1-101](), [src/interface/info.py:1-92](), [src/interface/collection.py:1-121](), [src/interface/collects.py:1-331](), [src/interface/comment.py:1-365](), [src/interface/search.py:1-424](), [src/interface/hot.py:1-139](), [src/interface/detail_tiktok.py:1-99](), [src/interface/comment_tiktok.py:1-107]()

---

## Individual Works

Individual works (videos or image sets) are the atomic content unit in both platforms. The `Detail` and `DetailTikTok` classes retrieve metadata for a single work using its unique identifier.

### Douyin Works

The `Detail` class fetches work metadata from the endpoint `aweme/v1/web/aweme/detail/` using an `aweme_id` parameter:

```mermaid
graph LR
    Input["aweme_id"]
    Detail["Detail Class"]
    API["API Endpoint<br/>aweme/v1/web/aweme/detail/"]
    Response["aweme_detail<br/>Single Dict"]
    
    Input --> Detail
    Detail --> API
    API --> Response
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `detail_id` | str | The unique work identifier (aweme_id) |
| `params` | Parameter/Params | Configuration object |
| `cookie` | str | Authentication cookie |
| `proxy` | str | Optional proxy configuration |

The response is stored directly as a dictionary (not a list) at [src/interface/detail.py:79](), containing comprehensive metadata about the work including media URLs, author information, engagement statistics, and content descriptors.

**Sources**: [src/interface/detail.py:13-84]()

### TikTok Works

The `DetailTikTok` class implements the same functionality for TikTok using endpoint `/api/item/detail/` with an `itemId` parameter:

```mermaid
graph LR
    Input["itemId"]
    DetailTikTok["DetailTikTok Class"]
    API["API Endpoint<br/>/api/item/detail/"]
    Response["itemInfo.itemStruct<br/>Single Dict"]
    
    Input --> DetailTikTok
    DetailTikTok --> API
    API --> Response
```

The TikTok implementation follows identical parameter patterns but extracts data from a nested structure at `data_dict["itemInfo"]["itemStruct"]` [src/interface/detail_tiktok.py:74]().

**Sources**: [src/interface/detail_tiktok.py:13-82]()

---

## Account Content

Account content includes brief account information and collections of works associated with user accounts.

### Account Information

The `Info` class retrieves abbreviated account data for one or multiple accounts simultaneously using the `im/user/info/` endpoint:

| Feature | Implementation |
|---------|----------------|
| **Endpoint** | `aweme/v1/web/im/user/info/` |
| **Method** | POST |
| **Input** | Single `sec_user_id` or list/tuple of IDs |
| **Output** | List of account dictionaries |

The class automatically converts single string inputs to lists [src/interface/info.py:69-71]() and supports batch retrieval by formatting multiple IDs as a JSON array string [src/interface/info.py:71]().

**Sources**: [src/interface/info.py:12-75]()

### User Collections

The `Collection` class fetches works that a user has favorited, using pagination with cursor-based navigation:

```mermaid
graph TD
    Collection["Collection Class<br/>aweme/v1/web/aweme/listcollection/"]
    Params["Parameters:<br/>count, cursor"]
    Method["Method: POST"]
    Response["aweme_list<br/>Paginated Works"]
    
    Params --> Collection
    Method --> Collection
    Collection --> Response
```

The class uses POST method [src/interface/collection.py:42]() with a JSON body containing `count` and `cursor` parameters [src/interface/collection.py:73-79](), differing from most other APIs that use GET with URL parameters.

**Sources**: [src/interface/collection.py:11-104]()

---

## Collection Content

Collections represent curated groups of content organized by users or the platform. The system supports four distinct collection types through specialized classes.

### Collection Type Hierarchy

```mermaid
graph TB
    Collects["Collects<br/>User's Collection List"]
    CollectsDetail["CollectsDetail<br/>Works in a Collection"]
    CollectsMix["CollectsMix<br/>Favorite Mixes"]
    CollectsSeries["CollectsSeries<br/>Favorite Series"]
    CollectsMusic["CollectsMusic<br/>Favorite Music"]
    
    Collects -->|"collects_id"| CollectsDetail
    
    style Collects fill:#f9f9f9
    style CollectsDetail fill:#f9f9f9
    style CollectsMix fill:#f9f9f9
    style CollectsSeries fill:#f9f9f9
    style CollectsMusic fill:#f9f9f9
```

### Collections List

`Collects` retrieves the user's list of created collections:

| Property | Value |
|----------|-------|
| API Endpoint | `aweme/v1/web/collects/list/` |
| Data Key | `collects_list` |
| Text Label | "收藏夹" (Favorites) |
| Default Count | 10 per page |

**Sources**: [src/interface/collects.py:12-68]()

### Collections Detail

`CollectsDetail` fetches works within a specific collection, inheriting from both `Collection` and `API`:

| Property | Value |
|----------|-------|
| API Endpoint | `aweme/v1/web/collects/video/list/` |
| Required Parameter | `collects_id` |
| Data Key | `aweme_list` |
| Pages Control | `pages` parameter or `params.max_pages` |

The class generates parameters including the `collects_id` [src/interface/collects.py:94-100]() and uses the parent `Collection` class's request logic.

**Sources**: [src/interface/collects.py:70-133]()

### Favorite Mixes

`CollectsMix` retrieves mixes (playlists) that the user has favorited:

| Property | Value |
|----------|-------|
| API Endpoint | `aweme/v1/web/mix/listcollection/` |
| Data Key | `mix_infos` |
| Default Count | 12 per page |

**Sources**: [src/interface/collects.py:135-193]()

### Favorite Series

`CollectsSeries` extends `CollectsMix` to retrieve favorited short drama series:

| Property | Value |
|----------|-------|
| API Endpoint | `aweme/v1/web/series/collections/` |
| Data Key | `series_infos` |
| Text Label | "收藏短剧" (Favorite Series) |

**Sources**: [src/interface/collects.py:195-247]()

### Favorite Music

`CollectsMusic` extends `CollectsMix` to retrieve favorited music collections:

| Property | Value |
|----------|-------|
| API Endpoint | `aweme/v1/web/music/listcollection/` |
| Data Key | `mc_list` |
| Default Count | 20 per page |

**Sources**: [src/interface/collects.py:249-301]()

---

## Social Interactions

Social interaction content includes comments and replies, supporting nested conversation structures.

### Comment System Architecture

```mermaid
graph TB
    Comment["Comment Class<br/>Fetch Top-Level Comments"]
    Reply["Reply Class<br/>Fetch Comment Replies"]
    CommentTikTok["CommentTikTok"]
    ReplyTikTok["ReplyTikTok"]
    
    Comment -->|"reply_ids"| Reply
    CommentTikTok -->|"reply_ids"| ReplyTikTok
    
    Comment -.->|"Inherits"| CommentTikTok
    Reply -.->|"Inherits"| ReplyTikTok
```

### Douyin Comments

The `Comment` class fetches top-level comments for a work:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `detail_id` | str | required | Work ID (aweme_id) |
| `pages` | int | `params.max_pages` | Maximum pages to fetch |
| `cursor` | int | 0 | Pagination cursor |
| `count` | int | 20 | Comments per page |
| `count_reply` | int | 3 | Replies per comment |
| `reply` | bool | False | Whether to fetch replies |

When `reply=True`, the class automatically extracts reply IDs from each page [src/interface/comment.py:159]() and instantiates `Reply` objects to fetch nested replies [src/interface/comment.py:161-173]().

**Sources**: [src/interface/comment.py:12-203]()

### Douyin Replies

The `Reply` class fetches replies to a specific comment:

| Property | Value |
|----------|-------|
| API Endpoint | `aweme/v1/web/comment/list/reply/` |
| Required Parameters | `item_id`, `comment_id` |
| Data Key | `comments` |

The class accepts `progress` and `task_id` parameters [src/interface/comment.py:216-217]() to integrate with the parent `Comment` object's progress tracking.

**Sources**: [src/interface/comment.py:205-342]()

### TikTok Comments

`CommentTikTok` and `ReplyTikTok` implement the same functionality for TikTok with platform-specific endpoints:

| Class | Endpoint | Key Parameters |
|-------|----------|----------------|
| `CommentTikTok` | `api/comment/list/` | `aweme_id`, `count`, `cursor` |
| `ReplyTikTok` | `api/comment/list/reply/` | `item_id`, `comment_id`, `count`, `cursor` |

Both classes inherit from their Douyin counterparts and `APITikTok` [src/interface/comment_tiktok.py:13](), [src/interface/comment_tiktok.py:45]().

**Sources**: [src/interface/comment_tiktok.py:13-84]()

---

## Discovery & Search

The `Search` class provides comprehensive search functionality across four distinct search channels with channel-specific filtering options.

### Search Channel Configuration

```mermaid
graph TB
    Search["Search Class"]
    
    subgraph "Search Channels"
        General["General Search<br/>aweme_general<br/>综合搜索"]
        Video["Video Search<br/>aweme_video_web<br/>视频搜索"]
        User["User Search<br/>aweme_user_web<br/>用户搜索"]
        Live["Live Search<br/>aweme_live<br/>直播搜索"]
    end
    
    Search --> General
    Search --> Video
    Search --> User
    Search --> Live
    
    General --> Filters1["sort_type<br/>publish_time<br/>duration<br/>search_range<br/>content_type"]
    Video --> Filters2["sort_type<br/>publish_time<br/>duration<br/>search_range"]
    User --> Filters3["douyin_user_fans<br/>douyin_user_type"]
    Live --> Filters4["keyword only"]
```

The search channels are defined as `SimpleNamespace` objects [src/interface/search.py:16-52]() mapping channel indices to API endpoints, channel names, and response data keys.

**Sources**: [src/interface/search.py:16-52]()

### Search Filters

Each search channel supports different filter combinations. The `Search` class constructor accepts parameters for all filters and selectively applies them based on the channel:

#### General Search Filters

| Filter | Values | Description |
|--------|--------|-------------|
| `sort_type` | 0: 综合排序, 1: 最多点赞, 2: 最新发布 | Sort order |
| `publish_time` | 0: 不限, 1: 一天内, 7: 一周内, 180: 半年内 | Time range |
| `duration` | 0: 不限, 1: 0-1分钟, 2: 1-5分钟, 3: 5+分钟 | Video length |
| `search_range` | 0: 不限, 1: 最近看过, 2: 还未看过, 3: 关注的人 | Scope |
| `content_type` | 0: 不限, 1: 视频, 2: 图文 | Media type |

When any general search filters are set, the class generates a `filter_selected` JSON string [src/interface/search.py:208-230]() encoded into URL parameters.

**Sources**: [src/interface/search.py:71-104](), [src/interface/search.py:208-230]()

#### User Search Filters

| Filter | Values | Description |
|--------|--------|-------------|
| `douyin_user_fans` | 0: 不限, 1: <1000, 2: 1k-1w, 3: 1w-10w, 4: 10w-100w, 5: >100w | Follower count |
| `douyin_user_type` | 0: 不限, 1: 普通用户, 2: 企业认证, 3: 个人认证 | Account type |

User search filters are encoded into a `search_filter_value` JSON string [src/interface/search.py:232-248]().

**Sources**: [src/interface/search.py:105-132](), [src/interface/search.py:232-248]()

### Search Parameter Generation

The class maintains four separate parameter generation methods mapped to channels [src/interface/search.py:176-181]():

| Method | Channel | Special Parameters |
|--------|---------|-------------------|
| `_generate_params_general` | 0 | `filter_selected`, `pc_search_top_1_params` |
| `_generate_params_video` | 1 | Individual filter parameters |
| `_generate_params_user` | 2 | `search_filter_value` |
| `_generate_params_live` | 3 | Basic keyword search only |

All methods include a `search_id` parameter after the first page [src/interface/search.py:270-271](), extracted from `data_dict["log_pb"]["impr_id"]` [src/interface/search.py:377]().

**Sources**: [src/interface/search.py:250-356]()

### Search Response Processing

The `check_response` method handles different data structures for each search type:

```mermaid
graph TD
    Response["API Response"]
    CheckType{"Search Type?"}
    General["general/video/user<br/>Append data directly"]
    Live["live<br/>Extract 'lives' field"]
    
    Response --> CheckType
    CheckType -->|"general/video/user"| General
    CheckType -->|"live"| Live
```

Live search results require extraction of the nested `lives` field [src/interface/search.py:382-385]() before appending to the response.

**Sources**: [src/interface/search.py:357-393]()

---

## Trending Content

The `Hot` class retrieves trending content from multiple hot boards (榜单). Unlike other content types, it iterates through multiple board types in a single execution.

### Hot Board Types

```mermaid
graph LR
    Hot["Hot Class"]
    
    Board0["抖音热榜<br/>type=0"]
    Board1["娱乐榜<br/>type=2, sub_type=2"]
    Board2["社会榜<br/>type=2, sub_type=4"]
    Board3["挑战榜<br/>type=2, sub_type=hotspot_challenge"]
    
    Hot --> Board0
    Hot --> Board1
    Hot --> Board2
    Hot --> Board3
```

Board configurations are defined as `SimpleNamespace` objects [src/interface/hot.py:16-37]():

| Index | Name | type | sub_type |
|-------|------|------|----------|
| 0 | 抖音热榜 | 0 | "" |
| 1 | 娱乐榜 | 2 | 2 |
| 2 | 社会榜 | 2 | 4 |
| 3 | 挑战榜 | 2 | "hotspot_challenge" |

### Hot Board Execution

The `run` method iterates through all boards sequentially [src/interface/hot.py:85-100]():

```python
for index, space in enumerate(self.board_params):
    self.index = index
    self.text = f"{space.name}数据"
    await self.run_single(...)
```

Each board's data is stored as a tuple `(index, word_list)` [src/interface/hot.py:118](), allowing consumers to distinguish between board types. The method also generates a timestamp for the collection [src/interface/hot.py:83]().

**Sources**: [src/interface/hot.py:15-123]()

---

## Content Type Data Schemas

Different content types produce data with distinct field structures. The `RecordManager` system (described in [Storage Formats](#7.1)) selects appropriate schemas based on content type:

| Content Type | Schema Name | Field Count | Key Fields |
|--------------|-------------|-------------|------------|
| Works (detail) | `detail` | 35 | id, desc, create_time, author, statistics |
| Comments | `comment` | 17 | cid, text, create_time, user, digg_count |
| User Info | `user` | 26 | sec_user_id, nickname, follower_count |
| Search Results | `search_general`, `search_user`, `search_live` | Varies | Depends on search type |

The schema selection occurs in the `Extractor` class when processing raw API responses, ensuring appropriate metadata fields are captured for each content type.

**Sources**: [src/interface/search.py:53-58]()

---

## Platform-Specific Content Type Support

The following table summarizes content type availability across platforms:

| Content Type | Douyin Support | TikTok Support | Notes |
|--------------|----------------|----------------|-------|
| Individual Works | ✓ `Detail` | ✓ `DetailTikTok` | Full parity |
| Account Info | ✓ `Info` | ✗ | Douyin only |
| User Collections | ✓ `Collection` | ✗ | Douyin only |
| Favorites/Mixes/Series/Music | ✓ `Collects*` | ✗ | Douyin only |
| Comments & Replies | ✓ `Comment`, `Reply` | ✓ `CommentTikTok`, `ReplyTikTok` | Full parity |
| Search | ✓ `Search` | ✗ | Douyin only |
| Hot Boards | ✓ `Hot` | ✗ | Douyin only |

TikTok support is limited to core content types (works and comments) due to platform API availability. The dual-platform architecture allows independent content type implementations per platform as described in [Dual-Platform Architecture](#2.3).

**Sources**: [src/interface/detail.py:1-101](), [src/interface/detail_tiktok.py:1-99](), [src/interface/comment.py:1-365](), [src/interface/comment_tiktok.py:1-107]()

---

# Page: API Interface Classes

# API Interface Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interface/account.py](src/interface/account.py)
- [src/interface/account_tiktok.py](src/interface/account_tiktok.py)
- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/info_tiktok.py](src/interface/info_tiktok.py)
- [src/interface/mix.py](src/interface/mix.py)
- [src/interface/search.py](src/interface/search.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/tools/error.py](src/tools/error.py)

</details>



This page documents the specialized API interface classes that extend the base `API` and `APITikTok` templates to interact with specific platform endpoints. These classes implement the data acquisition layer for different content types including accounts, details, mixes, searches, and hot lists.

For information about the base API request system and template classes, see [5.2](#5.2). For data extraction and normalization of API responses, see [5.3](#5.3). For an overview of supported content types, see [5.4](#5.4).

---

## Interface Class Hierarchy

The API interface classes follow a dual-platform inheritance pattern where Douyin-specific classes inherit from `API` and TikTok-specific classes inherit from `APITikTok`. Each specialized class implements endpoint-specific logic for parameter generation, response parsing, and pagination control.

```mermaid
graph TB
    subgraph "Base Templates"
        API["API<br/>src/interface/template.py<br/>Douyin Base Class"]
        APITikTok["APITikTok<br/>src/interface/template.py<br/>TikTok Base Class"]
    end
    
    subgraph "Douyin Interface Classes"
        Account["Account<br/>src/interface/account.py<br/>Account Posts & Favorites"]
        Detail["Detail<br/>src/interface/detail.py<br/>Single Work Details"]
        Mix["Mix<br/>src/interface/mix.py<br/>Collection/Mix Works"]
        Search["Search<br/>src/interface/search.py<br/>Search Operations"]
        Hot["Hot<br/>src/interface/hot.py<br/>Hot List Data"]
        Info["Info<br/>src/interface/info.py<br/>Account Brief Info"]
    end
    
    subgraph "TikTok Interface Classes"
        AccountTikTok["AccountTikTok<br/>src/interface/account_tiktok.py<br/>Account Posts & Favorites"]
        DetailTikTok["DetailTikTok<br/>src/interface/detail_tiktok.py<br/>Single Work Details"]
        InfoTikTok["InfoTikTok<br/>src/interface/info_tiktok.py<br/>Account Brief Info"]
    end
    
    API --> Account
    API --> Detail
    API --> Mix
    API --> Search
    API --> Hot
    API --> Info
    
    APITikTok --> AccountTikTok
    APITikTok --> DetailTikTok
    APITikTok --> InfoTikTok
    
    Account -.inherits.-> AccountTikTok
```

**Sources:** [src/interface/account.py:1-284](), [src/interface/account_tiktok.py:1-155](), [src/interface/detail.py:1-101](), [src/interface/detail_tiktok.py:1-99](), [src/interface/mix.py:1-109](), [src/interface/search.py:1-426](), [src/interface/hot.py:1-139](), [src/interface/info.py:1-92](), [src/interface/info_tiktok.py:1-95]()

---

## Common Interface Patterns

All API interface classes follow standardized patterns for initialization, execution, parameter generation, and response validation. Understanding these patterns is essential for extending or modifying interface implementations.

### Core Class Structure

| Component | Purpose | Common Implementation |
|-----------|---------|----------------------|
| `__init__` | Initialize interface with target identifiers and pagination settings | Store `sec_user_id`, `detail_id`, `mix_id`, etc.; set `cursor`, `count`, `api` endpoint |
| `run()` | Execute API requests (single page or batch) | Set referer, call `run_single()` or `run_batch()`, return formatted response |
| `generate_params()` | Build API query parameters | Merge base `self.params` with endpoint-specific parameters |
| `check_response()` | Validate and process API response | Extract data using configured keys, update cursor, check pagination status |

### Execution Flow Pattern

```mermaid
flowchart TD
    Init["__init__()<br/>Initialize with target ID,<br/>pagination settings"]
    Run["run()<br/>Main entry point"]
    SetReferer["set_referer()<br/>Set HTTP Referer header"]
    ChooseMode{"single_page<br/>parameter"}
    RunSingle["run_single()<br/>Fetch one page"]
    RunBatch["run_batch()<br/>Fetch multiple pages"]
    GenParams["generate_params()<br/>Build query parameters"]
    Request["_request()<br/>HTTP request via httpx"]
    CheckResp["check_response()<br/>Validate & parse response"]
    UpdateCursor["Update cursor<br/>for next page"]
    CheckFinished{"finished<br/>flag?"}
    Return["Return response<br/>+ metadata"]
    
    Init --> Run
    Run --> SetReferer
    SetReferer --> ChooseMode
    ChooseMode -->|True| RunSingle
    ChooseMode -->|False| RunBatch
    RunSingle --> GenParams
    RunBatch --> GenParams
    GenParams --> Request
    Request --> CheckResp
    CheckResp --> UpdateCursor
    UpdateCursor --> CheckFinished
    CheckFinished -->|False| GenParams
    CheckFinished -->|True| Return
```

**Sources:** [src/interface/account.py:43-97](), [src/interface/detail.py:35-63](), [src/interface/search.py:183-206]()

---

## Account Interface Classes

Account interfaces retrieve user-generated content including published works and favorited/liked items. They support pagination, date filtering, and automatic cursor management for batch operations.

### Account (Douyin)

The `Account` class handles Douyin account posts and favorites with advanced date-range filtering and early-stop optimization.

**Key Features:**
- Dual endpoint support: `/aweme/v1/web/aweme/post/` for posts, `/aweme/v1/web/aweme/favorite/` for favorites
- Date range filtering via `earliest` and `latest` parameters
- Early stop optimization: terminates pagination when content predates `earliest` date
- Flexible date formats: absolute dates (`"2024/01/01"`) or relative days (`30` for 30 days ago)

**Configuration:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `sec_user_id` | str | Target account identifier |
| `tab` | str | Content type: `"post"` or `"favorite"` |
| `earliest` | str/int/float | Minimum publication date filter |
| `latest` | str/int/float | Maximum publication date filter |
| `pages` | int | Maximum pages to fetch (default: `max_pages` from config) |
| `cursor` | int | Starting cursor position (timestamp in milliseconds) |
| `count` | int | Items per page (default: 18) |

**Implementation Details:**

```mermaid
graph LR
    CheckType["check_type()<br/>Select API endpoint"]
    CheckDates["check_earliest()<br/>check_latest()<br/>Parse & validate dates"]
    GenerateParams["generate_post_params()<br/>generate_favorite_params()"]
    RunBatch["run_batch()<br/>Paginated requests"]
    EarlyStop["early_stop()<br/>Check if cursor < earliest"]
    SummaryWorks["summary_works()<br/>Log statistics"]
    
    CheckType --> CheckDates
    CheckDates --> GenerateParams
    GenerateParams --> RunBatch
    RunBatch --> EarlyStop
    EarlyStop --> SummaryWorks
```

**Date Handling:**

[src/interface/account.py:211-239]() implements flexible date parsing:
- Absolute dates: `"2024/01/01"` → `datetime.strptime(value, "%Y/%m/%d").date()`
- Relative dates: `30` → `date.today() - timedelta(days=30)`
- Default latest: `date.today()`
- Default earliest: `date(2016, 9, 20)` (Douyin launch date)

**Early Stop Mechanism:**

[src/interface/account.py:154-161]() implements cursor-based early termination:
```python
async def early_stop(self):
    if (not self.favorite 
        and self.earliest > datetime.fromtimestamp(max(int(self.cursor) / 1000, 0)).date()):
        self.finished = True
```

This optimization prevents unnecessary API calls when the cursor timestamp (milliseconds) converts to a date earlier than `earliest`.

**Sources:** [src/interface/account.py:12-284]()

### AccountTikTok

The `AccountTikTok` class extends `Account` for TikTok platform compatibility, using identical logic with platform-specific endpoints.

**Differences from Account:**
- Inherits from both `Account` and `APITikTok` via multiple inheritance
- Uses TikTok endpoints: `/api/post/item_list/` and `/api/favorite/item_list/`
- Parameter key differences: `secUid` (camelCase) vs `sec_user_id` (snake_case)
- Default `count`: 16 vs 18

**Parameter Generation:**

[src/interface/account_tiktok.py:126-135]() shows TikTok-specific parameters:
```python
def generate_post_params(self) -> dict:
    return self.params | {
        "secUid": self.sec_user_id,
        "count": self.count,
        "cursor": self.cursor,
        "coverFormat": "2",
        "post_item_list_request_type": "0",
        "needPinnedItemIds": "true",
        "video_encoding": "mp4",
    }
```

**Sources:** [src/interface/account_tiktok.py:11-155]()

---

## Detail Interface Classes

Detail interfaces fetch metadata and download information for individual works/items using their unique identifiers.

### Detail (Douyin)

The `Detail` class retrieves comprehensive information for a single Douyin work.

**Endpoint:** `{domain}aweme/v1/web/aweme/detail/`

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `detail_id` | str | Unique work identifier (aweme_id) |

**Key Characteristics:**
- Always single-page operation (`single_page=True` default)
- Response stored directly (not in list): `self.response = d`
- Used as dependency by other interfaces (e.g., `Mix` class uses `Detail` to extract `mix_id`)

**Response Handling:**

[src/interface/detail.py:65-83]() shows direct response assignment:
```python
def check_response(self, data_dict: dict, data_key: str, ...):
    try:
        if not (d := data_dict[data_key]):
            self.log.warning(error_text)
        else:
            self.response = d  # Direct assignment, not append
    except KeyError:
        self.log.error(_("数据解析失败，请告知作者处理: {data}").format(data=data_dict))
```

**Sources:** [src/interface/detail.py:13-101]()

### DetailTikTok

The `DetailTikTok` class provides identical functionality for TikTok platform.

**Endpoint:** `{domain}/api/item/detail/`

**Parameter Differences:**
- Uses `itemId` instead of `aweme_id`
- Response path: `data_dict["itemInfo"]["itemStruct"]` vs `data_dict["aweme_detail"]`

**Sources:** [src/interface/detail_tiktok.py:13-99]()

---

## Mix Interface Class

The `Mix` class handles Douyin collection/mix content, which are curated groups of works organized by users.

### Mix Workflow

```mermaid
flowchart LR
    Init["Initialize Mix<br/>mix_id or detail_id"]
    CheckMixId{"mix_id<br/>provided?"}
    GetMixId["__get_mix_id()<br/>Use Detail to fetch mix_id"]
    ExtractMixId["Extractor.extract_mix_id()<br/>Parse from detail response"]
    GenerateParams["generate_params()<br/>Add mix_id, cursor, count"]
    RunBatch["run_batch()<br/>Paginate through mix items"]
    
    Init --> CheckMixId
    CheckMixId -->|No| GetMixId
    CheckMixId -->|Yes| GenerateParams
    GetMixId --> ExtractMixId
    ExtractMixId --> GenerateParams
    GenerateParams --> RunBatch
```

**Mix ID Resolution:**

[src/interface/mix.py:88-90]() demonstrates automatic mix ID extraction:
```python
async def __get_mix_id(self):
    if not self.mix_id:
        self.mix_id = Extractor.extract_mix_id(await self.detail.run())
```

The class creates an internal `Detail` instance [src/interface/mix.py:36-41]() to fetch work details when only `detail_id` is provided, then extracts the `mix_id` from the work metadata.

**Endpoint:** `{domain}aweme/v1/web/mix/aweme/`

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `mix_id` | str | Direct mix identifier (if known) |
| `detail_id` | str | Work ID to extract mix_id from (alternative) |
| `cursor` | int | Pagination cursor |
| `count` | int | Items per page (default: 12) |

**Sources:** [src/interface/mix.py:15-109]()

---

## Search Interface Class

The `Search` class implements comprehensive search functionality across multiple content types (general, video, user, live) with extensive filtering options.

### Search Channels

The `Search` class supports four distinct search modes via the `channel` parameter:

```mermaid
graph TB
    SearchClass["Search Class"]
    
    subgraph "Channel 0: General Search"
        General["search_params[0]<br/>API: /aweme/v1/web/general/search/single/<br/>Channel: aweme_general<br/>Key: data"]
        GeneralFilters["Filters: sort_type, publish_time,<br/>duration, search_range, content_type"]
    end
    
    subgraph "Channel 1: Video Search"
        Video["search_params[1]<br/>API: /aweme/v1/web/search/item/<br/>Channel: aweme_video_web<br/>Key: data"]
        VideoFilters["Filters: sort_type, publish_time,<br/>duration, search_range"]
    end
    
    subgraph "Channel 2: User Search"
        User["search_params[2]<br/>API: /aweme/v1/web/discover/search/<br/>Channel: aweme_user_web<br/>Key: user_list"]
        UserFilters["Filters: douyin_user_fans,<br/>douyin_user_type"]
    end
    
    subgraph "Channel 3: Live Search"
        Live["search_params[3]<br/>API: /aweme/v1/web/live/search/<br/>Channel: aweme_live<br/>Key: data"]
        LiveFilters["Filters: None"]
    end
    
    SearchClass --> General
    SearchClass --> Video
    SearchClass --> User
    SearchClass --> Live
    
    General --> GeneralFilters
    Video --> VideoFilters
    User --> UserFilters
    Live --> LiveFilters
```

**Channel Configuration:**

[src/interface/search.py:16-70]() defines channel metadata using `SimpleNamespace`:
```python
search_params = (
    SimpleNamespace(
        note=_("综合搜索"),
        api=f"{API.domain}aweme/v1/web/general/search/single/",
        channel="aweme_general",
        type="general",
        key="data",
    ),
    # ... other channels
)
```

### Filter Options

**General & Video Search Filters:**

| Filter | Values | Description |
|--------|--------|-------------|
| `sort_type` | `0`: Comprehensive, `1`: Most Liked, `2`: Newest | Result ordering |
| `publish_time` | `0`: Unlimited, `1`: 1 day, `7`: 1 week, `180`: 6 months | Time range |
| `duration` | `0`: Unlimited, `1`: <1min, `2`: 1-5min, `3`: >5min | Video length |
| `search_range` | `0`: Unlimited, `1`: Recently viewed, `2`: Not viewed, `3`: Following | Scope filter |
| `content_type` | `0`: Unlimited, `1`: Video, `2`: Photo | Media type |

**User Search Filters:**

| Filter | Values | Description |
|--------|--------|-------------|
| `douyin_user_fans` | `0`: Unlimited, `1`: <1k, `2`: 1k-1w, `3`: 1w-10w, `4`: 10w-100w, `5`: >100w | Follower count |
| `douyin_user_type` | `0`: Unlimited, `1`: Common, `2`: Enterprise, `3`: Personal | Account type |

### Filter Serialization

[src/interface/search.py:208-248]() implements JSON serialization for filters:

**General Search:**
```python
def generate_filter_selected(self) -> str | None:
    if any((self.sort_type, self.publish_time, self.duration, self.search_range, self.content_type)):
        return dumps({
            "sort_type": f"{self.sort_type}",
            "publish_time": f"{self.publish_time}",
            "filter_duration": f"{self.duration}",
            "search_range": f"{self.search_range}",
            "content_type": f"{self.content_type}",
        }, separators=(",", ":"))
    return None
```

**User Search:**
```python
def generate_search_filter_value(self) -> str | None:
    if any((self.douyin_user_fans, self.douyin_user_type)):
        return dumps({
            "douyin_user_fans": self.douyin_user_fans,
            "douyin_user_type": self.douyin_user_type,
        }, separators=(",", ":"))
    return None
```

### Parameter Generation Strategy

The `Search` class uses a dispatch pattern for channel-specific parameter generation:

[src/interface/search.py:176-181]() shows the function mapping:
```python
self.params_func = {
    0: self._generate_params_general,
    1: self._generate_params_video,
    2: self._generate_params_user,
    3: self._generate_params_live,
}.get(channel)
```

Each generator method builds channel-appropriate parameters:
- **General/Video:** [src/interface/search.py:250-321]() - Include all filtering parameters
- **User:** [src/interface/search.py:323-332]() - Extends live params with `search_filter_value`
- **Live:** [src/interface/search.py:334-355]() - Basic search parameters only

### Search ID Tracking

[src/interface/search.py:367-393]() implements search session tracking:
```python
def check_response(self, data_dict: dict, data_key: str, ...):
    # ...
    self.offset = data_dict[cursor]
    self.search_id = data_dict["log_pb"]["impr_id"]  # Track search session
    # ...
```

The `search_id` is extracted from the response and included in subsequent pagination requests, enabling the platform to maintain search context across pages.

**Sources:** [src/interface/search.py:15-426]()

---

## Hot Interface Class

The `Hot` class retrieves trending content from Douyin's hot lists without requiring authentication (empty cookie).

### Hot List Boards

```mermaid
graph LR
    HotClass["Hot Class"]
    
    Board0["Board 0: Douyin Hot List<br/>type=0, sub_type=''<br/>Main trending board"]
    Board1["Board 1: Entertainment<br/>type=2, sub_type=2<br/>Entertainment content"]
    Board2["Board 2: Society<br/>type=2, sub_type=4<br/>Social topics"]
    Board3["Board 3: Challenge<br/>type=2, sub_type='hotspot_challenge'<br/>Trending challenges"]
    
    HotClass --> Board0
    HotClass --> Board1
    HotClass --> Board2
    HotClass --> Board3
```

**Board Configuration:**

[src/interface/hot.py:16-37]() defines board types:
```python
board_params = (
    SimpleNamespace(name=_("抖音热榜"), type=0, sub_type=""),
    SimpleNamespace(name=_("娱乐榜"), type=2, sub_type=2),
    SimpleNamespace(name=_("社会榜"), type=2, sub_type=4),
    SimpleNamespace(name=_("挑战榜"), type=2, sub_type="hotspot_challenge"),
)
```

### Multi-Board Execution

[src/interface/hot.py:68-101]() iterates through all boards in a single `run()` call:
```python
async def run(self, ...):
    self.time = f"{datetime.now():%Y_%m_%d_%H_%M_%S}"
    self.set_referer(referer)
    for index, space in enumerate(self.board_params):
        self.index = index
        self.text = _("{space_name}数据").format(space_name=space.name)
        await self.run_single(
            data_key,
            "",
            cursor,
            has_more,
            params=self.generate_params,
            ...
        )
    return self.time, self.response
```

**Key Characteristics:**
- No authentication required: `self.headers = self.headers | {"Cookie": ""}` [src/interface/hot.py:48-50]()
- Returns timestamp for organizing results
- Response format: `[(index, word_list), ...]` tuples for each board
- Single-page operation per board (hot lists are static snapshots)

**Sources:** [src/interface/hot.py:15-139]()

---

## Info Interface Classes

Info interfaces retrieve brief account metadata without fetching full work lists, optimized for quick profile lookups.

### Info (Douyin)

The `Info` class supports batch queries for multiple accounts in a single request.

**Endpoint:** `{domain}aweme/v1/web/im/user/info/` (instant messaging user info endpoint)

**Batch Operation:**

[src/interface/info.py:66-74]() demonstrates batch parameter generation:
```python
def __generate_data(self) -> dict:
    if isinstance(self.sec_user_id, str):
        self.sec_user_id = [self.sec_user_id]
    value = f"[{','.join(f'"{i}"' for i in self.sec_user_id)}]"
    return {
        "sec_user_ids": value,
    }
```

**Request Method:**

Unlike most interfaces using GET, `Info` uses POST [src/interface/info.py:43-53]():
```python
async def run_single(self, ...):
    await super().run_single(
        "",
        params=lambda: self.static_params,
        data=self.__generate_data,
        method="POST",
    )
```

**Response Modes:**

[src/interface/info.py:31-41]() supports two return formats:
- `first=True`: Returns single dict `response[0]` or `{}`
- `first=False`: Returns full list `response`

**Sources:** [src/interface/info.py:12-92]()

### InfoTikTok

The `InfoTikTok` class provides similar functionality for TikTok with simpler interface.

**Endpoint:** `{domain}api/user/detail/`

**Key Differences:**
- Supports both `unique_id` (username) and `sec_user_id` parameters
- Single account per request (no batch support)
- GET method with URL parameters instead of POST body

**Parameter Generation:**

[src/interface/info_tiktok.py:67-76]() shows TikTok-specific parameters:
```python
def generate_params(self) -> dict:
    return self.params | {
        "abTestVersion": "[object Object]",
        "appType": "t",
        "secUid": self.sec_user_id,
        "uniqueId": self.unique_id,
        "user": "[object Object]",
    }
```

**Sources:** [src/interface/info_tiktok.py:12-95]()

---

## Response Validation Patterns

All interface classes implement `check_response()` methods following platform-specific validation patterns.

### Common Validation Pattern

```mermaid
flowchart TD
    CheckResp["check_response()"]
    TryBlock["try: Extract data_dict[data_key]"]
    DataExists{"Data<br/>exists?"}
    UpdateState["Update cursor, search_id, etc.<br/>Append to self.response"]
    CheckMore{"has_more<br/>flag?"}
    SetFinished["self.finished = True"]
    LogWarning["Log warning<br/>(empty/private account)"]
    KeyError["except KeyError:<br/>Log error with full response"]
    
    CheckResp --> TryBlock
    TryBlock --> DataExists
    TryBlock --> KeyError
    DataExists -->|Yes| UpdateState
    DataExists -->|No| LogWarning
    LogWarning --> SetFinished
    UpdateState --> CheckMore
    CheckMore -->|False| SetFinished
    CheckMore -->|True| CheckResp
    KeyError --> SetFinished
```

### Account Response Validation

[src/interface/account.py:241-266]() shows typical validation logic:
```python
def check_response(self, data_dict: dict, data_key: str, ...):
    try:
        if not (d := data_dict[data_key]):
            self.log.warning(error_text)  # Private account or empty
            self.finished = True
        else:
            self.cursor = data_dict[cursor]
            self.append_response(d)
            self.finished = not data_dict[has_more]
    except KeyError:
        if data_dict.get("status_code") == 0:
            self.log.warning(_("配置文件 cookie 参数未登录，数据获取已提前结束"))
        else:
            self.log.error(_("数据解析失败，请告知作者处理: {data}").format(data=data_dict))
        self.finished = True
```

### Search Response Validation

[src/interface/search.py:357-393]() handles search-specific response types:
```python
def check_response(self, data_dict: dict, data_key: str, ...):
    try:
        if not isinstance(d := data_dict[data_key], list):
            self.log.warning(error_text)
            self.finished = True
        elif len(d) == 0:
            if not self.response:
                self.response.append([])  # Preserve empty result indicator
            self.finished = True
        else:
            self.offset = data_dict[cursor]
            self.search_id = data_dict["log_pb"]["impr_id"]
            match self.type:
                case "general" | "video" | "user":
                    self.append_response(d)
                case "live":
                    self.append_response_video(d, "lives")
                # ...
            self.finished = not data_dict[has_more]
    except KeyError:
        self.log.error(_("数据解析失败，请告知作者处理: {data}").format(data=data_dict))
        self.finished = True
```

**Key Differences:**
- Search validates list type explicitly
- Handles nested data structures (live search: `d["lives"]`)
- Preserves empty results for first-page failures

**Sources:** [src/interface/account.py:241-266](), [src/interface/search.py:357-393](), [src/interface/detail.py:65-83](), [src/interface/hot.py:103-122]()

---

## Interface Class Summary

The following table summarizes key characteristics of each interface class:

| Class | Platform | Endpoint Pattern | Primary Use Case | Key Features |
|-------|----------|------------------|------------------|--------------|
| `Account` | Douyin | `/aweme/v1/web/aweme/post/`<br/>`/aweme/v1/web/aweme/favorite/` | User content retrieval | Date filtering, early stop, dual endpoints |
| `AccountTikTok` | TikTok | `/api/post/item_list/`<br/>`/api/favorite/item_list/` | User content retrieval | Inherits Account logic, TikTok parameters |
| `Detail` | Douyin | `/aweme/v1/web/aweme/detail/` | Single work metadata | Direct response, used by other classes |
| `DetailTikTok` | TikTok | `/api/item/detail/` | Single work metadata | Nested response path |
| `Mix` | Douyin | `/aweme/v1/web/mix/aweme/` | Collection content | Auto mix_id extraction via Detail |
| `Search` | Douyin | 4 distinct endpoints | Multi-channel search | Extensive filters, session tracking |
| `Hot` | Douyin | `/aweme/v1/web/hot/search/list/` | Trending content | No auth, multi-board, timestamped |
| `Info` | Douyin | `/aweme/v1/web/im/user/info/` | Quick profile lookup | Batch support, POST method |
| `InfoTikTok` | TikTok | `/api/user/detail/` | Quick profile lookup | Single account, username support |

**Design Principles:**
1. **Consistent Inheritance:** All Douyin classes inherit from `API`, TikTok classes from `APITikTok`
2. **Parameter Encapsulation:** Each class owns its parameter generation logic
3. **Response Specialization:** Custom `check_response()` for platform-specific data structures
4. **Cursor Management:** Automatic pagination state tracking in base template
5. **Error Resilience:** Graceful handling of KeyError, empty responses, auth failures

**Sources:** All interface files listed above

---

# Page: Content Downloading

# Content Downloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)

</details>



This document provides an overview of the content downloading system in DouK-Downloader. The download manager orchestrates concurrent file downloads, implements deduplication, ensures file integrity, and organizes downloaded content into structured storage. For details on specific download types, see [Download Management](#6.1), [Media Types](#6.2), [Live Stream Downloads](#6.3), [User Content and Collections](#6.4), and [Search and Hot Content](#6.5). For information about data extraction before downloading, see [Data Extraction](#5.3).

---

## System Architecture

The download system is centered around the `Downloader` class, which manages all file download operations including videos, images, music, covers, and live streams. The system uses concurrent downloads controlled by a semaphore, implements a two-phase commit pattern for file integrity, and provides automatic deduplication through a download recorder.

```mermaid
graph TB
    subgraph "Downloader Class"
        INIT["__init__()<br/>Initialization"]
        RUN["run()<br/>Entry Point"]
        RUN_BATCH["run_batch()<br/>Batch Downloads"]
        RUN_GENERAL["run_general()<br/>Single Downloads"]
        RUN_MUSIC["run_music()<br/>Music Downloads"]
        RUN_LIVE["run_live()<br/>Live Stream Downloads"]
        BATCH_PROC["batch_processing()<br/>Process Multiple Items"]
        REQUEST["request_file()<br/>HTTP Download + Retry"]
        DOWNLOAD_FILE["download_file()<br/>Stream to Disk"]
    end
    
    subgraph "Concurrency Control"
        SEMAPHORE["Semaphore<br/>MAX_WORKERS<br/>Limit Concurrent Downloads"]
        GATHER["asyncio.gather()<br/>Execute Tasks Concurrently"]
    end
    
    subgraph "Storage Management"
        TEMP["cache/<br/>Temporary Storage"]
        ACTUAL["root/<br/>Final Storage"]
        MOVE["shutil.move()<br/>Atomic File Move"]
    end
    
    subgraph "Deduplication"
        RECORDER["recorder.has_id()<br/>Check Downloaded"]
        IS_EXISTS["Path.exists()<br/>Check File Exists"]
        UPDATE_ID["recorder.update_id()<br/>Mark Downloaded"]
    end
    
    subgraph "Progress Tracking"
        PROGRESS["Progress<br/>rich.progress"]
        TASK_ID["add_task()<br/>Create Progress Task"]
        UPDATE_TASK["update()<br/>Update Progress"]
    end
    
    INIT --> RUN
    RUN --> RUN_BATCH
    RUN --> RUN_GENERAL
    RUN --> RUN_MUSIC
    RUN --> RUN_LIVE
    
    RUN_BATCH --> BATCH_PROC
    RUN_GENERAL --> BATCH_PROC
    RUN_MUSIC --> GATHER
    
    BATCH_PROC --> GATHER
    GATHER --> REQUEST
    REQUEST --> SEMAPHORE
    REQUEST --> DOWNLOAD_FILE
    
    DOWNLOAD_FILE --> TEMP
    DOWNLOAD_FILE --> PROGRESS
    DOWNLOAD_FILE --> TASK_ID
    DOWNLOAD_FILE --> UPDATE_TASK
    DOWNLOAD_FILE --> MOVE
    
    MOVE --> ACTUAL
    MOVE --> UPDATE_ID
    
    RECORDER --> IS_EXISTS
    IS_EXISTS --> REQUEST
```

**Sources:** [src/downloader/download.py:44-979]()

---

## Download Flow Pipeline

The download process follows a structured pipeline from data extraction to final storage, with multiple quality checks and error recovery mechanisms at each stage.

```mermaid
flowchart LR
    subgraph "Input Stage"
        DATA["Extracted Data<br/>from Extractor"]
        TYPE_CHECK{"Download Type?"}
    end
    
    subgraph "Preparation Stage"
        GEN_NAME["generate_detail_name()<br/>Generate File Name"]
        DEAL_FOLDER["deal_folder_path()<br/>Create Temp/Final Paths"]
        CHECK_SKIP{"is_skip()<br/>Already Downloaded<br/>or File Exists?"}
    end
    
    subgraph "Download Stage"
        CREATE_TASK["Create Download Task<br/>Tuple of URL/Paths/Metadata"]
        SEMAPHORE_WAIT["Wait for Semaphore Slot<br/>MAX_WORKERS Limit"]
        HTTP_STREAM["HTTPX Stream Request<br/>GET with Range Header"]
        CHECK_STATUS{"Status Code<br/>200/206?"}
        EXTRACT_CONTENT["_extract_content()<br/>Get Length/Type"]
        SIZE_CHECK{"Check File Size<br/>Against max_size"}
    end
    
    subgraph "Write Stage"
        ADD_PROGRESS["add_task()<br/>Create Progress Bar"]
        OPEN_CACHE["Open Cache File<br/>mode='ab' for Resume"]
        ITER_CHUNKS["aiter_bytes(chunk)<br/>Stream Data"]
        WRITE_CHUNK["Write Chunk<br/>Update Progress"]
        REMOVE_PROGRESS["remove_task()"]
    end
    
    subgraph "Finalize Stage"
        INTEGRITY{"File Complete?"}
        MOVE_FILE["shutil.move()<br/>Cache to Final"]
        UPDATE_RECORD["recorder.update_id()<br/>Mark Downloaded"]
        ADD_COUNT["add_count()<br/>Statistics"]
    end
    
    subgraph "Error Handling"
        RETRY{"Retry<br/>max_retry?"}
        DELETE_CACHE["Delete Cache File<br/>on CacheError"]
        LOG_ERROR["Log Error"]
    end
    
    DATA --> TYPE_CHECK
    TYPE_CHECK -->|"batch/detail"| GEN_NAME
    TYPE_CHECK -->|"music"| GEN_NAME
    TYPE_CHECK -->|"live"| LIVE["FFmpeg Processing"]
    
    GEN_NAME --> DEAL_FOLDER
    DEAL_FOLDER --> CHECK_SKIP
    CHECK_SKIP -->|"Yes"| SKIP["Skip Download<br/>Add to skipped set"]
    CHECK_SKIP -->|"No"| CREATE_TASK
    
    CREATE_TASK --> SEMAPHORE_WAIT
    SEMAPHORE_WAIT --> HTTP_STREAM
    HTTP_STREAM --> CHECK_STATUS
    CHECK_STATUS -->|"416"| DELETE_CACHE
    CHECK_STATUS -->|"Error"| RETRY
    CHECK_STATUS -->|"OK"| EXTRACT_CONTENT
    
    EXTRACT_CONTENT --> SIZE_CHECK
    SIZE_CHECK -->|"Too Large"| SKIP
    SIZE_CHECK -->|"OK"| ADD_PROGRESS
    
    ADD_PROGRESS --> OPEN_CACHE
    OPEN_CACHE --> ITER_CHUNKS
    ITER_CHUNKS --> WRITE_CHUNK
    WRITE_CHUNK -->|"More Data"| ITER_CHUNKS
    WRITE_CHUNK -->|"Complete"| REMOVE_PROGRESS
    WRITE_CHUNK -->|"Error"| RETRY
    
    REMOVE_PROGRESS --> INTEGRITY
    INTEGRITY -->|"Pass"| MOVE_FILE
    INTEGRITY -->|"Fail"| RETRY
    
    MOVE_FILE --> UPDATE_RECORD
    UPDATE_RECORD --> ADD_COUNT
    
    RETRY -->|"Yes"| HTTP_STREAM
    RETRY -->|"Exhausted"| LOG_ERROR
    DELETE_CACHE --> RETRY
```

**Sources:** [src/downloader/download.py:150-725](), [src/downloader/download.py:583-684]()

---

## Core Components

### Downloader Class

The `Downloader` class ([src/downloader/download.py:44-979]()) is the central component responsible for all download operations. It manages configuration, client connections, progress tracking, and file operations.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `semaphore` | `Semaphore(MAX_WORKERS)` | Controls concurrent download limit |
| `client` | `AsyncClient` | HTTPX client for Douyin platform |
| `client_tiktok` | `AsyncClient` | HTTPX client for TikTok platform |
| `recorder` | `Recorder` | Tracks downloaded item IDs for deduplication |
| `cache` | `Path` | Temporary storage folder for in-progress downloads |
| `root` | `Path` | Final storage location for completed downloads |
| `max_size` | `int` | Maximum file size limit in bytes |
| `chunk` | `int` | Chunk size for streaming downloads |
| `max_retry` | `int` | Maximum retry attempts for failed downloads |

**Entry Point Methods:**

The `run()` method ([src/downloader/download.py:150-170]()) dispatches to specialized handlers based on download type:

```python
match type_:
    case "batch":      # Batch downloads from accounts/mixes
    case "detail":     # Single work downloads from links
    case "music":      # Music file downloads
    case "live":       # Live stream downloads
```

**Sources:** [src/downloader/download.py:44-95](), [src/downloader/download.py:150-170]()

### Concurrency Control

Downloads are limited by a class-level `Semaphore` initialized with `MAX_WORKERS` ([src/downloader/download.py:45]()):

```python
semaphore = Semaphore(MAX_WORKERS)
```

Each download task acquires the semaphore before executing ([src/downloader/download.py:599]()):

```python
async with semaphore or self.semaphore:
    # Perform download
```

Multiple download tasks are executed concurrently using `asyncio.gather()` ([src/downloader/download.py:370]()):

```python
tasks = [self.request_file(*task, ...) for task in tasks]
await gather(*tasks)
```

**Sources:** [src/downloader/download.py:45](), [src/downloader/download.py:351-370](), [src/downloader/download.py:599]()

### Deduplication System

The system prevents redundant downloads through two mechanisms:

1. **Download Recorder:** Tracks item IDs that have been successfully downloaded ([src/downloader/download.py:385-387]()):
   ```python
   async def is_downloaded(self, id_: str) -> bool:
       return await self.recorder.has_id(id_)
   ```

2. **File Existence Check:** Verifies if the target file already exists ([src/downloader/download.py:388-390]()):
   ```python
   @staticmethod
   def is_exists(path: Path) -> bool:
       return path.exists()
   ```

Combined check before download ([src/downloader/download.py:392-393]()):
```python
async def is_skip(self, id_: str, path: Path) -> bool:
    return await self.is_downloaded(id_) or self.is_exists(path)
```

**Sources:** [src/downloader/download.py:385-393](), [src/downloader/download.py:465-478]()

### Progress Tracking

The system provides real-time download progress using the `rich` library's `Progress` component ([src/downloader/download.py:111-148]()):

**General Downloads:** Display download percentage, size, and time remaining ([src/downloader/download.py:111-129]())

**Live Stream Downloads:** Display transfer speed and elapsed time ([src/downloader/download.py:131-148]())

Each download creates a task in the progress bar ([src/downloader/download.py:698-702]()):
```python
task_id = progress.add_task(
    beautify_string(show, self.truncate),
    total=content or None,
    completed=position,
)
```

Progress updates occur as chunks are downloaded ([src/downloader/download.py:707]()):
```python
progress.update(task_id, advance=len(chunk))
```

**Sources:** [src/downloader/download.py:111-148](), [src/downloader/download.py:698-708]()

---

## Two-Phase Commit Pattern

Downloads use a two-phase commit pattern to ensure file integrity. Files are first written to a temporary location, then atomically moved to their final destination only after complete and successful download.

```mermaid
stateDiagram-v2
    [*] --> CreatePaths: deal_folder_path()
    
    CreatePaths --> TempStorage: cache.joinpath(name)
    CreatePaths --> FinalStorage: root.joinpath(name)
    
    TempStorage --> CheckCache: Check Resume Position
    CheckCache --> DownloadStream: Open mode='ab'
    
    DownloadStream --> WriteChunks: aiter_bytes(chunk)
    WriteChunks --> WriteChunks: Write + Update Progress
    WriteChunks --> VerifyComplete: Stream Ended
    
    VerifyComplete --> Move: Integrity OK
    VerifyComplete --> RetryDownload: RequestError/StreamError
    VerifyComplete --> DeleteCache: CacheError (416 Status)
    
    Move --> FinalStorage: shutil.move()
    FinalStorage --> UpdateRecorder: recorder.update_id()
    UpdateRecorder --> [*]: Download Complete
    
    RetryDownload --> CheckRetries: max_retry?
    CheckRetries --> DownloadStream: Attempts Remaining
    CheckRetries --> LogError: Exhausted
    LogError --> [*]: Download Failed
    
    DeleteCache --> RetryDownload: Clean Start
```

**Temporary Storage Path Generation** ([src/downloader/download.py:372-383]()):
```python
def deal_folder_path(self, root: Path, name: str, folder_mode=False):
    root = self.create_detail_folder(root, name, folder_mode)
    root.mkdir(exist_ok=True)
    cache = self.cache.joinpath(name)        # Temporary path
    actual = root.joinpath(name)             # Final path
    return cache, actual
```

**Atomic File Move** ([src/downloader/download.py:720-724]()):
```python
self.save_file(cache, actual)
self.log.info(_("{show} 文件下载成功").format(show=show))
await self.recorder.update_id(id_)
```

Where `save_file()` performs the atomic move ([src/downloader/download.py:845-846]()):
```python
@staticmethod
def save_file(cache: Path, actual: Path):
    move(cache.resolve(), actual.resolve())
```

**Sources:** [src/downloader/download.py:372-383](), [src/downloader/download.py:686-725](), [src/downloader/download.py:845-846]()

---

## File Naming and Organization

### Naming Convention

File names are generated by the `generate_detail_name()` method ([src/downloader/download.py:802-810]()), which combines configurable fields from the extracted data:

```python
def generate_detail_name(self, data: dict) -> str:
    return beautify_string(
        self.cleaner.filter_name(
            self.split.join(data[i] for i in self.name_format),
            data["id"],
        ),
        length=self.name_length,
    )
```

The `name_format` parameter ([src/config/parameter.py]()) determines which fields to include (e.g., `["nickname", "desc", "create_time"]`).

Music files use a specialized naming method ([src/downloader/download.py:812-827]()):
```python
def generate_music_name(self, data: dict) -> str:
    return beautify_string(
        self.cleaner.filter_name(
            self.split.join(data[i] for i in ("author", "title", "id")),
            default=str(time())[:10],
        ),
        length=self.name_length,
    )
```

**Sources:** [src/downloader/download.py:802-827]()

### Folder Organization

The system supports two folder organization modes controlled by the `folder_mode` parameter:

**Mode 1: Flat Storage** (`folder_mode=False`)
- All files stored directly in the root folder
- Simpler structure for small collections

**Mode 2: Hierarchical Storage** (`folder_mode=True`) 
- Files organized into subfolders by type
- Creates individual folders for each work ([src/downloader/download.py:829-835]()):

```python
@staticmethod
def create_detail_folder(root: Path, name: str, folder_mode=False):
    return root.joinpath(name) if folder_mode else root
```

**Storage Folder Generation** ([src/downloader/download.py:777-800]()):

| Mode | Folder Name Pattern | Example |
|------|---------------------|---------|
| `post` | `UID{id}_{name}_发布作品` | `UID123456_用户名_发布作品/` |
| `favorite` | `UID{id}_{name}_喜欢作品` | `UID123456_用户名_喜欢作品/` |
| `mix` | `MID{id}_{name}_合集作品` | `MID789_合集标题_合集作品/` |
| `collection` | `UID{id}_{name}_收藏作品` | `UID123456_用户名_收藏作品/` |
| `collects` | `CID{id}_{name}_收藏夹作品` | `CID999_收藏夹名_收藏夹作品/` |
| `detail` | `{folder_name}` | Configurable folder name |

**Sources:** [src/downloader/download.py:777-835]()

---

## Download Types and Routing

The `run()` method routes download requests to specialized handlers:

```mermaid
graph TD
    RUN["run(data, type_, tiktok, **kwargs)"]
    
    RUN --> BATCH["run_batch()<br/>Batch account/mix downloads"]
    RUN --> GENERAL["run_general()<br/>Single work downloads"]
    RUN --> MUSIC["run_music()<br/>Music collection downloads"]
    RUN --> LIVE["run_live()<br/>Live stream downloads"]
    
    BATCH --> STORAGE_FOLDER["storage_folder()<br/>Generate folder by mode"]
    BATCH --> DATA_CLASS["data_classification()<br/>Extract ID/name from mode"]
    BATCH --> BATCH_PROC["batch_processing()"]
    
    GENERAL --> STORAGE_FOLDER_G["storage_folder(mode='detail')"]
    GENERAL --> BATCH_PROC
    
    MUSIC --> ROOT_MUSIC["root.joinpath('Music')"]
    MUSIC --> GEN_MUSIC_NAME["generate_music_name()"]
    MUSIC --> DOWNLOAD_MUSIC["download_music()"]
    MUSIC --> DOWNLOADER_CHART["downloader_chart()"]
    
    LIVE --> GEN_LIVE_CMD["generate_live_commands()"]
    LIVE --> FFMPEG["ffmpeg.download()"]
    
    BATCH_PROC --> DL_IMAGE["download_image()<br/>Images/Live Photos"]
    BATCH_PROC --> DL_VIDEO["download_video()<br/>Videos"]
    BATCH_PROC --> DL_MUSIC_BATCH["download_music()<br/>Background music"]
    BATCH_PROC --> DL_COVER["download_cover()<br/>Cover images"]
    
    DL_IMAGE --> TASKS_LIST["Append to tasks list"]
    DL_VIDEO --> TASKS_LIST
    DL_MUSIC_BATCH --> TASKS_LIST
    DL_COVER --> TASKS_LIST
    
    TASKS_LIST --> DOWNLOADER_CHART
    
    DOWNLOADER_CHART --> GATHER["asyncio.gather(*tasks)"]
    GATHER --> REQUEST_FILE["request_file()<br/>HTTP download with retry"]
```

**Sources:** [src/downloader/download.py:150-257]()

---

## Content Type Detection and Handling

The system automatically detects file types from HTTP response headers and adjusts file extensions accordingly.

### Content-Type Mapping

The `CONTENT_TYPE_MAP` dictionary ([src/downloader/download.py:46-54]()) maps MIME types to file extensions:

```python
CONTENT_TYPE_MAP = {
    "image/png": "png",
    "image/jpeg": "jpeg",
    "image/webp": "webp",
    "video/mp4": "mp4",
    "video/quicktime": "mov",
    "audio/mp4": "m4a",
    "audio/mpeg": "mp3",
}
```

### Type Extraction

Content type and length are extracted from response headers ([src/downloader/download.py:917-932]()):

```python
def _extract_content(self, headers: dict, suffix: str):
    suffix = (
        self.__extract_type(headers.get("Content-Type"))
        or suffix
    )
    length = headers.get("Content-Length", 0)
    return int(length), suffix
```

Unknown content types are logged for future support ([src/downloader/download.py:956-958]()):

```python
def __unknown_type(self, content: str):
    self.log.warning(_("未收录的文件类型：{content}").format(content=content))
    return ""
```

**Sources:** [src/downloader/download.py:46-54](), [src/downloader/download.py:917-958]()

---

## Error Handling and Retry Logic

### Retry Decorator

The `request_file()` method uses the `@Retry.retry` decorator ([src/downloader/download.py:583]()) to automatically retry failed downloads up to `max_retry` times.

### Error Categories

The download system handles multiple error types ([src/downloader/download.py:659-684]()):

| Exception Type | Cause | Action |
|----------------|-------|--------|
| `RequestError` | Network connectivity issues | Log warning, return `False` to trigger retry |
| `HTTPStatusError` | Non-2xx status codes | Log warning with TikTok-specific guidance |
| `StreamError` | Connection interrupted during stream | Log warning, delete partial download, return `False` |
| `CacheError` | 416 Range Not Satisfiable | Delete cache file, retry from start |
| `Exception` | Unexpected errors | Log full error details including URL and headers |

### Integrity Checks

**Initial Size Check** ([src/downloader/download.py:960-978]()):
```python
def _download_initial_check(self, length: int, unknown_size: bool, show: str):
    if not length and not unknown_size:
        self.log.warning(_("{show} 响应内容为空").format(show=show))
        return -1  # Trigger retry
    if all((self.max_size, length, length > self.max_size)):
        self.log.info(_("{show} 文件大小超出限制，跳过下载").format(show=show))
        return 0   # Skip download
    return 1       # Continue download
```

**Stream Integrity** ([src/downloader/download.py:709-719]()):
```python
except (RequestError, StreamError) as e:
    progress.remove_task(task_id)
    self.log.warning(_("{show} 下载中断，错误信息：{error}").format(...))
    await self.recorder.delete_id(id_)
    return False
```

**Sources:** [src/downloader/download.py:583-684](), [src/downloader/download.py:709-719](), [src/downloader/download.py:960-978]()

---

## Resume Download Capability

The system supports resuming interrupted downloads using HTTP Range headers.

### Resume Position Detection

The current file size determines the resume position ([src/downloader/download.py:934-936]()):

```python
@staticmethod
def __get_resume_byte_position(file: Path) -> int:
    return file.stat().st_size if file.is_file() else 0
```

### Range Header Update

The `Range` header is set to resume from the existing position ([src/downloader/download.py:938-949]()):

```python
def __update_headers_range(self, headers: dict, file: Path, length: int = 0):
    position = self.__get_resume_byte_position(file)
    headers["Range"] = f"bytes={position}-"
    return position
```

### Append Mode Writing

The cache file is opened in append binary mode to continue writing ([src/downloader/download.py:704]()):

```python
async with open(cache, "ab") as f:
    async for chunk in response.aiter_bytes(self.chunk):
        await f.write(chunk)
```

The progress bar starts from the resume position ([src/downloader/download.py:698-702]()):

```python
task_id = progress.add_task(
    beautify_string(show, self.truncate),
    total=content or None,
    completed=position,  # Start from resume position
)
```

**Sources:** [src/downloader/download.py:612-650](), [src/downloader/download.py:704-707](), [src/downloader/download.py:934-949]()

---

## Statistics and Logging

### Download Statistics

The system tracks download counts by content type using a `SimpleNamespace` container ([src/downloader/download.py:292-299]()):

```python
count = SimpleNamespace(
    downloaded_image=set(),
    skipped_image=set(),
    downloaded_video=set(),
    skipped_video=set(),
    downloaded_live=set(),
    skipped_live=set(),
)
```

Counts are updated after successful downloads ([src/downloader/download.py:747-754]()):

```python
@staticmethod
def add_count(show: str, id_: str, count: SimpleNamespace):
    if show.startswith(f"【{_('图集')}】"):
        count.downloaded_image.add(id_)
    elif show.startswith(f"【{_('视频')}】"):
        count.downloaded_video.add(id_)
    elif show.startswith(f"【{_('实况')}】"):
        count.downloaded_live.add(id_)
```

Summary statistics are logged after batch completion ([src/downloader/download.py:852-882]()):

```python
def statistics_count(self, count: SimpleNamespace):
    self.log.info(_("下载视频作品 {downloaded_video_count} 个").format(...))
    self.log.info(_("跳过视频作品 {skipped_count} 个").format(...))
    self.log.info(_("下载图集作品 {downloaded_image_count} 个").format(...))
    self.log.info(_("跳过图集作品 {skipped_count} 个").format(...))
    # ...
```

### Request/Response Logging

Detailed request information is logged (with cookie desensitization) ([src/downloader/download.py:727-736]()):

```python
def __record_request_messages(self, show: str, url: str, headers: dict):
    self.log.info(f"{show} URL: {url}", False)
    # Desensitize headers, don't record Cookie
    desensitize = {k: v for k, v in headers.items() if k != "Cookie"}
    self.log.info(f"{show} Headers: {desensitize}", False)
```

Response details are logged ([src/downloader/download.py:884-896]()):

```python
def _record_response(self, response, show: str, length: int):
    self.log.info(f"{show} Response URL: {response.url}", False)
    self.log.info(f"{show} Response Code: {response.status_code}", False)
    self.log.info(f"{show} Response Headers: {response.headers}", False)
    self.log.info(f"{show} 文件大小 {format_size(length)}", False)
```

**Sources:** [src/downloader/download.py:292-349](), [src/downloader/download.py:727-736](), [src/downloader/download.py:747-754](), [src/downloader/download.py:852-896]()

---

# Page: Download Management

# Download Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/custom/__init__.py](src/custom/__init__.py)
- [src/custom/function.py](src/custom/function.py)
- [src/custom/internal.py](src/custom/internal.py)
- [src/custom/static.py](src/custom/static.py)
- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)

</details>



This document describes the download management system implemented by the `Downloader` class, which orchestrates concurrent file downloads with progress tracking, integrity checking, and deduplication. The system handles multiple media types (videos, images, music, covers, live streams) across both Douyin and TikTok platforms using a multi-threaded architecture with semaphore-based concurrency control.

For information about data extraction before downloading, see [Data Extraction](#5.3). For file organization and storage backends, see [File Organization](#7.4) and [Storage Formats](#7.1).

## Architecture Overview

The `Downloader` class serves as the central orchestrator for all file download operations. It manages concurrent downloads through an asyncio-based architecture with semaphore control, integrates with the download recorder for deduplication, and implements a two-phase commit pattern for file integrity.

```mermaid
graph TB
    subgraph "Downloader Class Initialization"
        INIT["Downloader.__init__"]
        PARAM["Parameter Instance"]
        CLIENT["client: AsyncClient"]
        CLIENT_TK["client_tiktok: AsyncClient"]
        HEADERS["headers_download"]
        HEADERS_TK["headers_download_tiktok"]
        RECORDER["recorder: RecordManager"]
        CACHE["cache: Path"]
        FFMPEG["ffmpeg: FFmpeg"]
    end
    
    subgraph "Entry Points"
        RUN["run(data, type_, tiktok)"]
        RUN_BATCH["run_batch()"]
        RUN_GENERAL["run_general()"]
        RUN_MUSIC["run_music()"]
        RUN_LIVE["run_live()"]
    end
    
    subgraph "Core Processing"
        BATCH_PROC["batch_processing()"]
        DOWNLOAD_CHART["downloader_chart()"]
        REQUEST_FILE["request_file()"]
        DOWNLOAD_FILE["download_file()"]
    end
    
    subgraph "Media Type Handlers"
        DL_IMAGE["download_image()"]
        DL_VIDEO["download_video()"]
        DL_MUSIC["download_music()"]
        DL_COVER["download_cover()"]
        LIVE_CMD["generate_live_commands()"]
    end
    
    subgraph "Support Functions"
        IS_DOWNLOADED["is_downloaded(id_)"]
        IS_EXISTS["is_exists(path)"]
        IS_SKIP["is_skip(id_, path)"]
        DEAL_FOLDER["deal_folder_path()"]
        GEN_NAME["generate_detail_name()"]
    end
    
    PARAM --> INIT
    CLIENT --> INIT
    CLIENT_TK --> INIT
    HEADERS --> INIT
    HEADERS_TK --> INIT
    RECORDER --> INIT
    CACHE --> INIT
    FFMPEG --> INIT
    
    RUN --> RUN_BATCH
    RUN --> RUN_GENERAL
    RUN --> RUN_MUSIC
    RUN --> RUN_LIVE
    
    RUN_BATCH --> BATCH_PROC
    RUN_GENERAL --> BATCH_PROC
    RUN_MUSIC --> DOWNLOAD_CHART
    
    BATCH_PROC --> DL_IMAGE
    BATCH_PROC --> DL_VIDEO
    BATCH_PROC --> DL_MUSIC
    BATCH_PROC --> DL_COVER
    BATCH_PROC --> DOWNLOAD_CHART
    
    DL_IMAGE --> IS_DOWNLOADED
    DL_IMAGE --> IS_EXISTS
    DL_VIDEO --> IS_SKIP
    
    DOWNLOAD_CHART --> REQUEST_FILE
    REQUEST_FILE --> DOWNLOAD_FILE
    
    RUN_LIVE --> LIVE_CMD
    RUN_LIVE --> FFMPEG
```

**Sources:** [src/downloader/download.py:44-95](), [src/downloader/download.py:150-170]()

## Core Components

### Downloader Class

The `Downloader` class is defined at [src/downloader/download.py:44]() and initialized with a `Parameter` instance. It extracts all necessary configuration, clients, and utilities from the parameter object.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `semaphore` | `Semaphore` | Class-level semaphore initialized with `MAX_WORKERS` for concurrency control |
| `client` / `client_tiktok` | `AsyncClient` | Platform-specific HTTPX async clients for downloads |
| `headers` / `headers_tiktok` | `dict` | Platform-specific download headers |
| `recorder` | `RecordManager` | Tracks downloaded IDs for deduplication |
| `cache` | `Path` | Temporary download directory (`_internal/temp`) |
| `root` | `Path` | Final storage root directory |
| `folder_mode` | `bool` | Whether to organize files into subfolders |
| `max_size` | `int` | Maximum file size limit (bytes) |
| `chunk` | `int` | Download chunk size for streaming |
| `max_retry` | `int` | Maximum retry attempts for failed downloads |

**Sources:** [src/downloader/download.py:56-94]()

### Semaphore-Based Concurrency Control

The concurrency model uses an asyncio `Semaphore` to limit simultaneous downloads:

```mermaid
graph LR
    SEM["Semaphore.semaphore<br/>MAX_WORKERS=4"]
    TASK1["request_file<br/>Task 1"]
    TASK2["request_file<br/>Task 2"]
    TASK3["request_file<br/>Task 3"]
    TASK4["request_file<br/>Task 4"]
    TASK5["request_file<br/>Task 5<br/>(Waiting)"]
    TASK6["request_file<br/>Task 6<br/>(Waiting)"]
    
    SEM -.->|"Acquired (1/4)"| TASK1
    SEM -.->|"Acquired (2/4)"| TASK2
    SEM -.->|"Acquired (3/4)"| TASK3
    SEM -.->|"Acquired (4/4)"| TASK4
    SEM -.->|"Blocked"| TASK5
    SEM -.->|"Blocked"| TASK6
```

The class-level semaphore at [src/downloader/download.py:45]() ensures that at most `MAX_WORKERS` (default: 4, defined in [src/custom/static.py:2]()) downloads execute concurrently. Each `request_file()` call acquires the semaphore at [src/downloader/download.py:599](), releasing it when complete.

**Sources:** [src/downloader/download.py:45](), [src/downloader/download.py:599](), [src/custom/static.py:2]()

### Download Types

The `run()` method at [src/downloader/download.py:150-170]() routes to different download handlers based on the `type_` parameter:

| Type | Handler Method | Purpose |
|------|----------------|---------|
| `"batch"` | `run_batch()` | Batch download user posts, favorites, mixes, collections |
| `"detail"` | `run_general()` | Download individual works by URL |
| `"music"` | `run_music()` | Download music collection |
| `"live"` | `run_live()` | Download live streams via FFmpeg |

**Sources:** [src/downloader/download.py:150-170]()

## Download Pipeline

The complete download pipeline implements a two-phase commit pattern with deduplication, progress tracking, and integrity verification:

```mermaid
flowchart TD
    START["Data Input<br/>list[dict] with metadata"]
    
    subgraph "Preparation Phase"
        STORAGE["storage_folder()<br/>Determine target folder"]
        BATCH["batch_processing()<br/>Process each item"]
        GEN_NAME["generate_detail_name()<br/>Create filename"]
        DEAL_FOLDER["deal_folder_path()<br/>temp & actual paths"]
    end
    
    subgraph "Deduplication Check"
        IS_DL{"is_downloaded(id_)<br/>Check recorder"}
        IS_EXIST{"is_exists(path)<br/>Check filesystem"}
        SKIP["Skip download<br/>Add to skipped set"]
    end
    
    subgraph "Task Preparation"
        CREATE_TASKS["Append to tasks list<br/>(url, temp, actual, show, id_, suffix)"]
        CLASSIFY{"Classify media type"}
        ADD_IMAGE["download_image()<br/>Image/Live tasks"]
        ADD_VIDEO["download_video()<br/>Video tasks"]
        ADD_MUSIC["download_music()<br/>Music tasks"]
        ADD_COVER["download_cover()<br/>Cover tasks"]
    end
    
    subgraph "Concurrent Execution"
        CHART["downloader_chart()<br/>gather(*tasks)"]
        SEMAPHORE["Acquire semaphore<br/>MAX_WORKERS limit"]
        REQUEST["request_file()<br/>@Retry.retry"]
        STREAM["HTTPX stream GET<br/>Resume support"]
        INTEGRITY{"Response OK?<br/>Size check"}
    end
    
    subgraph "Download Phase"
        DOWNLOAD["download_file()<br/>Async write chunks"]
        PROGRESS["Update Progress bar<br/>Rich Progress"]
        TEMP["Write to cache path<br/>_internal/temp"]
    end
    
    subgraph "Commit Phase"
        MOVE["save_file()<br/>move(cache, actual)"]
        RECORD["recorder.update_id(id_)<br/>Mark as downloaded"]
        COUNT["Add to count<br/>downloaded_* sets"]
        STATS["statistics_count()<br/>Log summary"]
    end
    
    START --> STORAGE
    STORAGE --> BATCH
    BATCH --> GEN_NAME
    GEN_NAME --> DEAL_FOLDER
    DEAL_FOLDER --> IS_DL
    
    IS_DL -->|"Yes"| SKIP
    IS_DL -->|"No"| IS_EXIST
    IS_EXIST -->|"Yes"| SKIP
    IS_EXIST -->|"No"| CLASSIFY
    
    CLASSIFY --> ADD_IMAGE
    CLASSIFY --> ADD_VIDEO
    CLASSIFY --> ADD_MUSIC
    CLASSIFY --> ADD_COVER
    
    ADD_IMAGE --> CREATE_TASKS
    ADD_VIDEO --> CREATE_TASKS
    ADD_MUSIC --> CREATE_TASKS
    ADD_COVER --> CREATE_TASKS
    
    CREATE_TASKS --> CHART
    CHART --> SEMAPHORE
    SEMAPHORE --> REQUEST
    REQUEST --> STREAM
    STREAM --> INTEGRITY
    
    INTEGRITY -->|"Pass"| DOWNLOAD
    INTEGRITY -->|"Fail"| REQUEST
    
    DOWNLOAD --> PROGRESS
    PROGRESS --> TEMP
    TEMP --> MOVE
    MOVE --> RECORD
    RECORD --> COUNT
    COUNT --> STATS
```

**Sources:** [src/downloader/download.py:291-349](), [src/downloader/download.py:351-370](), [src/downloader/download.py:584-684](), [src/downloader/download.py:686-725]()

### Batch Processing Flow

The `batch_processing()` method at [src/downloader/download.py:291-349]() implements the main orchestration logic:

1. **Count Initialization**: Creates a `SimpleNamespace` with sets to track downloaded and skipped items by type (image, video, live) [src/downloader/download.py:292-299]()

2. **Task Building**: Iterates through data items, generating filenames and creating download tasks:
   - Beautifies descriptions with `beautify_string()` [src/downloader/download.py:302-305]()
   - Generates filename using `generate_detail_name()` [src/downloader/download.py:306]()
   - Creates temp/actual path pairs with `deal_folder_path()` [src/downloader/download.py:307-311]()

3. **Type Classification**: Dispatches to media-specific handlers based on `item["type"]`:
   - `"图集"` (Image Album) → `download_image()` [src/downloader/download.py:321-325]()
   - `"视频"` (Video) → `download_video()` [src/downloader/download.py:327-331]()
   - `"实况"` (Live Photo) → `download_image()` with `suffix="mp4"` [src/downloader/download.py:333-338]()

4. **Auxiliary Downloads**: Always attempts music and cover downloads [src/downloader/download.py:341-345]()

5. **Concurrent Execution**: Calls `downloader_chart()` to execute all tasks concurrently [src/downloader/download.py:346-348]()

6. **Statistics**: Logs download summary with `statistics_count()` [src/downloader/download.py:349]()

**Sources:** [src/downloader/download.py:291-349]()

## File Management

### Naming Conventions

File names are generated through a multi-stage process:

```mermaid
graph LR
    DATA["Item dict<br/>id, desc, nickname, etc."]
    FORMAT["name_format list<br/>e.g., ['create_time', 'nickname', 'desc']"]
    SPLIT["split character<br/>e.g., '_'"]
    
    JOIN["split.join(data[i] for i in name_format)"]
    FILTER["cleaner.filter_name()<br/>Remove illegal chars"]
    BEAUTIFY["beautify_string()<br/>Truncate to name_length"]
    
    TEMP_NAME["temp path<br/>cache/filename.suffix"]
    ACTUAL_NAME["actual path<br/>root/folder/filename.suffix"]
    
    DATA --> FORMAT
    FORMAT --> SPLIT
    SPLIT --> JOIN
    JOIN --> FILTER
    FILTER --> BEAUTIFY
    BEAUTIFY --> TEMP_NAME
    BEAUTIFY --> ACTUAL_NAME
```

The `generate_detail_name()` method at [src/downloader/download.py:802-810]() builds filenames by:
1. Joining configured fields from `name_format` with `split` separator
2. Filtering illegal characters via `cleaner.filter_name()`, falling back to `id` if empty
3. Beautifying to max length `name_length`

For music files, `generate_music_name()` at [src/downloader/download.py:812-827]() uses author, title, and ID fields.

**Sources:** [src/downloader/download.py:802-827]()

### Folder Organization

Storage folders are determined by mode and `folder_mode` setting:

**Storage Folder Patterns** (from `storage_folder()` at [src/downloader/download.py:777-800]()):

| Mode | Folder Name Pattern |
|------|---------------------|
| `"post"` | `UID{id_}_{name}_发布作品` |
| `"favorite"` | `UID{id_}_{name}_喜欢作品` |
| `"mix"` | `MID{id_}_{name}_合集作品` |
| `"collection"` | `UID{id_}_{name}_收藏作品` |
| `"collects"` | `CID{id_}_{name}_收藏夹作品` |
| `"detail"` | `folder_name` (from config) |

**Folder Mode** (from `create_detail_folder()` at [src/downloader/download.py:830-835]()):
- When `folder_mode=True`: Each item gets its own subfolder named after the filename
- When `folder_mode=False`: All files stored flat in the root folder

**Sources:** [src/downloader/download.py:777-835]()

### Two-Phase Commit Pattern

The download system implements atomic file writes through a two-phase commit pattern to prevent partial/corrupted files:

```mermaid
sequenceDiagram
    participant D as download_file()
    participant C as Cache Path<br/>_internal/temp
    participant A as Actual Path<br/>root/folder
    participant R as recorder
    
    Note over D: Phase 1: Download
    D->>C: Open cache path in append mode
    D->>C: Write chunks iteratively
    D->>C: Update progress bar
    Note over C: File partially downloaded
    
    alt Download Success
        Note over D,A: Phase 2: Commit
        D->>C: Close file
        D->>A: move(cache, actual)
        D->>R: recorder.update_id(id_)
        Note over A: File atomically moved
    else Download Failure
        D->>R: recorder.delete_id(id_)
        Note over C: Cache file remains<br/>for resume
    end
```

**Implementation Details:**

1. **Temporary Download** [src/downloader/download.py:704-708]():
   - Opens cache path in append binary mode (`"ab"`)
   - Streams chunks from response
   - Updates progress bar after each chunk

2. **Resume Support** [src/downloader/download.py:612-615](), [src/downloader/download.py:938-949]():
   - Checks existing cache file size with `__get_resume_byte_position()`
   - Sets `Range` header to resume from byte position
   - Handles `416 Range Not Satisfiable` by deleting cache and retrying

3. **Atomic Move** [src/downloader/download.py:720](), [src/downloader/download.py:845-846]():
   - Uses `shutil.move()` to atomically transfer file from cache to actual path
   - Ensures file only appears in final location when complete

4. **Recorder Update** [src/downloader/download.py:723]():
   - Marks ID as downloaded only after successful move
   - On failure, deletes ID from recorder [src/downloader/download.py:718]()

**Sources:** [src/downloader/download.py:686-725](), [src/downloader/download.py:845-846](), [src/downloader/download.py:938-949]()

## Concurrency and Progress Tracking

### Concurrent Download Execution

The `downloader_chart()` method at [src/downloader/download.py:351-370]() orchestrates concurrent downloads:

```python
# Pseudocode representation
with Progress() as progress:
    tasks = [
        request_file(*task, progress=progress, semaphore=semaphore)
        for task in tasks
    ]
    await gather(*tasks)
```

Each task tuple contains: `(url, temp_path, actual_path, display_name, id_, suffix)`. The `gather()` call executes all tasks concurrently, each respecting the semaphore limit.

**Sources:** [src/downloader/download.py:351-370]()

### Progress Bar Implementation

The system uses Rich's `Progress` class with different configurations for different download types:

**General Downloads** [src/downloader/download.py:111-129]():
- `TextColumn`: Display name (left-justified)
- `SpinnerColumn`: Animated spinner
- `BarColumn`: 20-character progress bar
- Percentage display
- `DownloadColumn`: Current/total size in binary units
- `TimeRemainingColumn`: Estimated time remaining

**Live Stream Downloads** [src/downloader/download.py:131-148]():
- Similar to general, but uses `TransferSpeedColumn` and `TimeElapsedColumn` instead
- No total size (unknown for live streams)

**Server Mode**: Returns `FakeProgress` object that implements no-op methods [src/downloader/download.py:100-109]()

**Progress Update Flow:**
1. Create task with `progress.add_task()` [src/downloader/download.py:698-702]()
2. Update per chunk with `progress.update(task_id, advance=len(chunk))` [src/downloader/download.py:707]()
3. Remove on completion/failure with `progress.remove_task(task_id)` [src/downloader/download.py:708](), [src/downloader/download.py:713]()

**Sources:** [src/downloader/download.py:96-148](), [src/downloader/download.py:698-713]()

## Deduplication System

The download system integrates tightly with the recorder to avoid re-downloading files:

```mermaid
graph TB
    subgraph "Deduplication Checks"
        CHECK1["is_downloaded(id_)<br/>Query recorder DB"]
        CHECK2["is_exists(path)<br/>Check filesystem"]
        CHECK3["is_skip(id_, path)<br/>Combined check"]
    end
    
    subgraph "Download Flow"
        IMG["download_image()"]
        VID["download_video()"]
        MUS["download_music()"]
    end
    
    subgraph "Recorder Integration"
        HAS_ID["recorder.has_id(id_)"]
        UPDATE_ID["recorder.update_id(id_)"]
        DELETE_ID["recorder.delete_id(id_)"]
    end
    
    IMG --> CHECK1
    IMG --> CHECK2
    VID --> CHECK3
    MUS --> CHECK2
    
    CHECK1 --> HAS_ID
    CHECK3 --> CHECK1
    CHECK3 --> CHECK2
    
    HAS_ID -.->|"After success"| UPDATE_ID
    HAS_ID -.->|"After failure"| DELETE_ID
```

**Implementation:**

- **`is_downloaded()`** [src/downloader/download.py:385-386](): Async wrapper for `recorder.has_id()`
- **`is_exists()`** [src/downloader/download.py:388-390](): Checks `Path.exists()`
- **`is_skip()`** [src/downloader/download.py:392-393](): Combines both checks with OR logic

**Usage Patterns:**

1. **Image Downloads** [src/downloader/download.py:418-424]():
   - Checks recorder for ID on first image
   - If found, breaks loop and skips all images in album
   - For subsequent images, only checks file existence

2. **Video Downloads** [src/downloader/download.py:465-478]():
   - Uses combined `is_skip()` check
   - Single file per video, so both checks are equivalent

3. **Music Downloads** [src/downloader/download.py:504-508]():
   - Only checks file existence (controlled by `check_deal_music()`)
   - Music can be shared across works, so ID-based deduplication inappropriate

**Sources:** [src/downloader/download.py:385-393](), [src/downloader/download.py:418-478](), [src/downloader/download.py:504-521]()

## Error Handling and Retry Logic

### Retry Mechanism

The `request_file()` method uses the `@Retry.retry` decorator at [src/downloader/download.py:583]() to automatically retry failed downloads. The retry behavior is controlled by `max_retry` parameter (default: 5).

**Exception Handling:**

| Exception Type | Handling | Recovery |
|----------------|----------|----------|
| `RequestError` | Log warning, return `False` | Triggers retry |
| `HTTPStatusError` | Log warning + TikTok device_id hint | Triggers retry |
| `CacheError` | Delete temp file, log error | Triggers retry |
| `StreamError` (during download) | Remove progress, delete recorder ID | Marks as failed |
| Generic `Exception` | Log detailed error with URL/headers | Triggers retry |

**Sources:** [src/downloader/download.py:659-684](), [src/downloader/download.py:709-719]()

### Download Validation

The `_download_initial_check()` method at [src/downloader/download.py:960-978]() performs pre-download validation:

```mermaid
flowchart TD
    START["Response received"]
    CHECK_SIZE{"Content-Length > 0<br/>OR unknown_size=True?"}
    CHECK_MAX{"max_size set AND<br/>length > max_size?"}
    
    RETRY["Return -1<br/>Trigger retry"]
    SKIP["Return 0<br/>Skip download"]
    PROCEED["Return 1<br/>Continue download"]
    
    START --> CHECK_SIZE
    CHECK_SIZE -->|"No"| RETRY
    CHECK_SIZE -->|"Yes"| CHECK_MAX
    CHECK_MAX -->|"Yes"| SKIP
    CHECK_MAX -->|"No"| PROCEED
```

**Return Values:**
- `-1`: Empty response, retry download
- `0`: File size exceeds limit, skip download
- `1`: Validation passed, proceed with download

**Sources:** [src/downloader/download.py:960-978]()

### Content Type Detection

The `CONTENT_TYPE_MAP` at [src/downloader/download.py:46-54]() maps MIME types to file extensions:

| Content-Type | Extension |
|--------------|-----------|
| `image/png` | `png` |
| `image/jpeg` | `jpeg` |
| `image/webp` | `webp` |
| `video/mp4` | `mp4` |
| `video/quicktime` | `mov` |
| `audio/mp4` | `m4a` |
| `audio/mpeg` | `mp3` |

The `_extract_content()` method at [src/downloader/download.py:917-932]() extracts content length and type from response headers, using `__extract_type()` to map MIME type to extension or log unknown types.

**Sources:** [src/downloader/download.py:46-54](), [src/downloader/download.py:917-958]()

## Live Stream Downloads

Live streams are handled separately using FFmpeg integration:

```mermaid
graph LR
    subgraph "Live Stream Flow"
        DATA["Live data tuples<br/>(info, flv_url, m3u8_url)"]
        GEN["generate_live_commands()<br/>Create FFmpeg commands"]
        ROOT["Live folder<br/>root/Live/"]
        NAME["Generate filename<br/>title_nickname_timestamp.mp4"]
        CMD["Command tuple<br/>(m3u8_url, output_path)"]
    end
    
    subgraph "FFmpeg Execution"
        DL["__download_live()"]
        FFMPEG["ffmpeg.download()<br/>External process"]
        PROXY["Select proxy<br/>proxy_tiktok or proxy"]
        UA["User-Agent header"]
    end
    
    DATA --> GEN
    GEN --> ROOT
    ROOT --> NAME
    NAME --> CMD
    CMD --> DL
    DL --> FFMPEG
    DL --> PROXY
    DL --> UA
```

**Implementation Details:**

1. **Command Generation** [src/downloader/download.py:259-278]():
   - Creates `Live` folder in root directory
   - Generates filename: `{title}_{nickname}_{timestamp}.mp4`
   - Sanitizes filename with `cleaner.filter_name()`, falls back to Unix timestamp
   - Builds command tuples with M3U8 URL and output path

2. **FFmpeg Invocation** [src/downloader/download.py:280-289]():
   - Passes commands to `ffmpeg.download()`
   - Selects appropriate proxy based on platform
   - Provides User-Agent header
   - Runs as independent process (closing app doesn't interrupt)

**Note:** Live streams bypass the normal download pipeline and semaphore control, running through FFmpeg directly.

**Sources:** [src/downloader/download.py:241-289]()

## Integration Points

### Parameter Integration

The `Downloader` class receives all configuration through the `Parameter` instance:

| Parameter Attribute | Usage in Downloader |
|---------------------|---------------------|
| `cleaner` | Filename sanitization |
| `client` / `client_tiktok` | HTTP requests |
| `headers_download` / `headers_download_tiktok` | Request headers |
| `logger` | Logging operations |
| `console` | Rich console output |
| `root` | Storage root directory |
| `folder_name` | Detail download folder |
| `name_format` | Filename field order |
| `desc_length` / `name_length` | String truncation limits |
| `split` | Filename field separator |
| `folder_mode` | Subfolder organization flag |
| `music` / `dynamic_cover` / `static_cover` | Media type download toggles |
| `proxy` / `proxy_tiktok` | Network proxy settings |
| `download` | Master download toggle |
| `max_size` | File size limit |
| `chunk` | Download chunk size |
| `max_retry` | Retry attempt limit |
| `recorder` | Download deduplication |
| `timeout` | Request timeout |
| `ffmpeg` | Live stream downloader |
| `cache` | Temporary storage directory |
| `truncate` | Progress display truncation |

**Sources:** [src/downloader/download.py:56-94]()

### Extractor Integration

The `Downloader` receives data from the `Extractor` class (see [Data Extraction](#5.3)) in the form of dictionaries with normalized fields:

**Required Fields:**
- `id`: Unique identifier for deduplication
- `type`: Media type (图集/视频/实况)
- `downloads`: Download URL(s) - list for images, string for video
- `desc`: Description for filename generation
- `music_url`: Music download URL
- `dynamic_cover` / `static_cover`: Cover image URLs

The `batch_processing()` method expects this normalized structure and dispatches based on the `type` field.

**Sources:** [src/downloader/download.py:291-349]()

### Recorder Integration

The `recorder` (type: `RecordManager`) maintains a database of downloaded IDs:

**Async Methods Used:**
- `has_id(id_)`: Check if ID already downloaded [src/downloader/download.py:386]()
- `update_id(id_)`: Mark ID as downloaded [src/downloader/download.py:723]()
- `delete_id(id_)`: Remove ID on download failure [src/downloader/download.py:718]()

This enables incremental downloads and prevents duplicate downloads across multiple runs.

**Sources:** [src/downloader/download.py:385-393](), [src/downloader/download.py:718](), [src/downloader/download.py:723]()

### Cache Manager Integration

The `cache` attribute (type: `Path`) points to the temporary storage directory (typically `_internal/temp`). This directory serves as the staging area for the two-phase commit pattern.

The `deal_folder_path()` method at [src/downloader/download.py:372-383]() creates both cache and actual paths:
- Cache path: `cache.joinpath(name)` 
- Actual path: `root.joinpath(name)` (with optional subfolder)

**Sources:** [src/downloader/download.py:372-383]()

---

# Page: Media Types

# Media Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)

</details>



## Purpose and Scope

This document details how TikTokDownloader handles different media types during content extraction and download. The system supports four primary media categories: **videos**, **images** (including image galleries and live photos), **music**, and **cover images**. Each type has platform-specific extraction logic and quality selection algorithms.

For information about the download management infrastructure (threading, progress tracking, file handling), see [Download Management](#6.1). For live stream downloads via FFmpeg, see [Live Stream Downloads](#6.3).

---

## Media Type Classification System

The system classifies content into three primary types during extraction: **视频** (video), **图集** (image gallery), and **实况** (live photo). This classification occurs in the `Extractor` class before download processing begins.

### Classification Flow

```mermaid
flowchart TB
    Start["Data Object<br/>(SimpleNamespace)"]
    CheckPlatform{"Platform?"}
    DouyinCheck["__classifying_detail"]
    TikTokCheck["__classifying_detail_tiktok"]
    
    HasImages{"Has 'images'<br/>field?"}
    HasImagesPost{"Has 'imagePost.images'<br/>field?"}
    
    CheckVideo{"Any image has<br/>'video' field?"}
    
    SetLivePhoto["Set type = '实况'<br/>(Live Photo)<br/>Extract mixed content"]
    SetImageGallery["Set type = '图集'<br/>(Image Gallery)<br/>Extract image URLs"]
    SetVideo["Set type = '视频'<br/>(Video)<br/>Extract video URLs"]
    
    Start --> CheckPlatform
    CheckPlatform -->|"Douyin"| DouyinCheck
    CheckPlatform -->|"TikTok"| TikTokCheck
    
    DouyinCheck --> HasImages
    TikTokCheck --> HasImagesPost
    
    HasImages -->|"Yes"| CheckVideo
    HasImages -->|"No"| SetVideo
    
    HasImagesPost -->|"Yes"| SetImageGallery
    HasImagesPost -->|"No"| SetVideo
    
    CheckVideo -->|"Yes"| SetLivePhoto
    CheckVideo -->|"No"| SetImageGallery
```

**Sources:** [src/extract/extractor.py:339-366]()

### Type Determination Logic

The classification is implemented in two platform-specific methods:

**Douyin Platform:**
```python
# Checks if 'images' field exists in data
if images := self.safe_extract(data, "images"):
    # Further checks if any image contains video data (live photos)
    if any(self.safe_extract(i, "video") for i in images):
        type = "实况"  # Live photo
    else:
        type = "图集"  # Image gallery
else:
    type = "视频"  # Video
```

**TikTok Platform:**
```python
# Checks if 'imagePost.images' field exists
if images := self.safe_extract(data, "imagePost.images"):
    type = "图集"  # Image gallery (TikTok doesn't support live photos)
else:
    type = "视频"  # Video
```

**Sources:** [src/extract/extractor.py:339-366]()

---

## Video Downloads

### Quality Selection Algorithm

The system extracts the highest quality video by analyzing the `bit_rate` array (Douyin) or `bitrateInfo` array (TikTok). Each bitrate option contains metadata about resolution, framerate, and file size.

### Video Quality Selection Flow

```mermaid
flowchart TB
    Start["video.bit_rate or<br/>video.bitrateInfo"]
    Extract["Extract tuples:<br/>(FPS, bitrate, size, height, width, url_list)"]
    Sort["Sort by:<br/>1. max(height, width)<br/>2. FPS<br/>3. bitrate<br/>4. size"]
    Select["Select highest<br/>ranked option"]
    Return["Return:<br/>(height, width, url)"]
    Error["AttributeError<br/>caught"]
    Fallback["Extract from<br/>first element"]
    
    Start --> Extract
    Extract --> Sort
    Sort --> Select
    Select --> Return
    Extract -.->|"Exception"| Error
    Error --> Fallback
    Fallback --> Return
```

**Sources:** [src/extract/extractor.py:504-564](), [src/extract/extractor.py:595-653]()

### Implementation Details

**Douyin Video Quality Selection:**

The `__extract_video_download` method processes the `bit_rate` array:

| Field | Description | Usage |
|-------|-------------|-------|
| `FPS` | Frames per second | Secondary sort key |
| `bit_rate` | Bitrate in bps | Tertiary sort key |
| `play_addr.data_size` | File size in bytes | Quaternary sort key |
| `play_addr.height` | Video height | Primary sort (combined with width) |
| `play_addr.width` | Video width | Primary sort (combined with height) |
| `play_addr.url_list[VIDEO_INDEX]` | Download URL array | Final selected URL |

The sorting algorithm prioritizes resolution (maximum of height/width) first, ensuring the highest resolution video is selected even if it has lower FPS or bitrate.

**Sources:** [src/extract/extractor.py:504-564]()

**TikTok Video Quality Selection:**

The `__extract_video_download_tiktok` method uses similar logic with `bitrateInfo`:

| Field | Description |
|-------|-------------|
| `Bitrate` | Video bitrate |
| `PlayAddr.DataSize` | File size |
| `PlayAddr.Height` | Video height |
| `PlayAddr.Width` | Video width |
| `PlayAddr.UrlList[VIDEO_TIKTOK_INDEX]` | Download URL |

**Sources:** [src/extract/extractor.py:595-653]()

### Video Download Process

Once quality is selected, the `download_video` method handles the download:

```mermaid
flowchart LR
    Check["Check download<br/>record & file exists"]
    Skip["Skip download<br/>Add to skipped set"]
    Queue["Add to task queue:<br/>(url, temp_path, actual_path,<br/>display_name, id, suffix)"]
    
    Check -->|"Exists"| Skip
    Check -->|"New"| Queue
```

**Sources:** [src/downloader/download.py:446-488]()

---

## Image Downloads

### Image Gallery (图集)

Regular image galleries contain multiple still images extracted from the `images` array. Each image URL is selected from the `url_list` at a specific index defined by `IMAGE_INDEX` (Douyin) or `IMAGE_TIKTOK_INDEX` (TikTok).

### Live Photos (实况)

Live photos are a hybrid format where each "image" in the gallery may contain video data. The system detects this by checking if any image has a `video` field.

### Image Download Mechanism

```mermaid
flowchart TB
    Start["download_image method"]
    CheckURLs{"downloads array<br/>empty?"}
    LogError["Log extraction<br/>failure"]
    LoopImages["Loop through<br/>image URLs with index"]
    
    CheckRecord{"Already<br/>downloaded?"}
    CheckFile{"File exists?"}
    
    SkipAll["Skip all images<br/>Add ID to skipped set"]
    SkipOne["Skip this image<br/>Continue to next"]
    QueueTask["Queue task:<br/>name_{index}.suffix"]
    
    Start --> CheckURLs
    CheckURLs -->|"Yes"| LogError
    CheckURLs -->|"No"| LoopImages
    
    LoopImages --> CheckRecord
    CheckRecord -->|"Yes"| SkipAll
    CheckRecord -->|"No"| CheckFile
    
    CheckFile -->|"Yes"| SkipOne
    CheckFile -->|"No"| QueueTask
    
    QueueTask --> LoopImages
    SkipOne --> LoopImages
```

**Sources:** [src/downloader/download.py:395-444]()

### Image Naming Convention

Images are saved with sequential suffixes:
- `{name}_1.jpeg` (or `.mp4` for live photos)
- `{name}_2.jpeg`
- `{name}_3.jpeg`
- etc.

The suffix parameter determines the file extension: `"jpeg"` for regular images, `"mp4"` for live photos.

**Sources:** [src/downloader/download.py:404-443]()

### Live Photo Processing

The `__classify_slides_item` method distinguishes between image and video content within slides:

```python
def __classify_slides_item(self, item: SimpleNamespace) -> str:
    if self.safe_extract(item, "video"):
        # Extract video URL from the slide
        return self.__extract_video_download(item)[-1]
    # Extract image URL
    return self.safe_extract(item, f"url_list[{IMAGE_INDEX}]")
```

**Sources:** [src/extract/extractor.py:494-502]()

---

## Music Downloads

### Music Extraction

The system extracts background music metadata and download URLs from both Douyin and TikTok content. Music can be downloaded either as part of regular content or from music collection endpoints.

### Music Data Structure

```mermaid
graph TB
    subgraph "Douyin Music Object"
        DY_Music["music field"]
        DY_Author["author"]
        DY_Title["title"]
        DY_URL["play_url.url_list[MUSIC_INDEX]"]
    end
    
    subgraph "TikTok Music Object"
        TK_Music["music field"]
        TK_Author["authorName"]
        TK_Title["title"]
        TK_URL["playUrl"]
    end
    
    subgraph "Extracted Data"
        music_author["music_author"]
        music_title["music_title"]
        music_url["music_url"]
    end
    
    DY_Author --> music_author
    TK_Author --> music_author
    DY_Title --> music_title
    TK_Title --> music_title
    DY_URL --> music_url
    TK_URL --> music_url
```

**Sources:** [src/extract/extractor.py:722-745]()

### Music Download Control

The `download_music` method respects configuration switches:

| Parameter | Purpose |
|-----------|---------|
| `self.music` | Global music download toggle (from settings) |
| `switch` | Override parameter for forced music download |
| `key` | Dictionary key for music URL (default: `"music_url"`) |

**Music download decision logic:**
```python
def check_deal_music(self, url: str, path: Path, switch=False) -> bool:
    return all((switch or self.music, url, not self.is_exists(path)))
```

Music is downloaded only if:
1. Either `switch=True` OR `self.music=True`
2. URL is not empty
3. File doesn't already exist

**Sources:** [src/downloader/download.py:574-581](), [src/downloader/download.py:490-521]()

### Music Collection Downloads

For dedicated music collection downloads (favorite music), the `run_music` method processes a different data structure with `download` field as the URL key:

```python
async def run_music(self, data: list[dict], **kwargs):
    root = self.root.joinpath("Music")
    for i in data:
        name = self.generate_music_name(i)
        # Uses 'download' key instead of 'music_url'
        self.download_music(..., key="download", switch=True, ...)
```

**Sources:** [src/downloader/download.py:212-239]()

---

## Cover Images

### Cover Types

The system supports two cover image types:

1. **Static Cover** (`static_cover`): JPEG still image from video thumbnail
2. **Dynamic Cover** (`dynamic_cover`): Animated WebP/GIF preview

### Cover Extraction

```mermaid
graph LR
    subgraph "Douyin Covers"
        DY_Static["video.cover.url_list[STATIC_COVER_INDEX]"]
        DY_Dynamic["video.dynamic_cover.url_list[DYNAMIC_COVER_INDEX]"]
    end
    
    subgraph "TikTok Covers"
        TK_Static["video.cover"]
        TK_Dynamic["video.dynamicCover"]
    end
    
    subgraph "Item Data"
        static_cover["static_cover field"]
        dynamic_cover["dynamic_cover field"]
    end
    
    DY_Static --> static_cover
    TK_Static --> static_cover
    DY_Dynamic --> dynamic_cover
    TK_Dynamic --> dynamic_cover
```

**Sources:** [src/extract/extractor.py:690-720]()

### Cover Download Logic

The `download_cover` method checks configuration flags before queuing downloads:

```python
# Static cover check
if all((
    self.static_cover,  # Config flag
    url := item["static_cover"],  # URL exists
    not self.is_exists(path),  # File doesn't exist
)):
    tasks.append((url, temp_path, actual_path, "【封面】name", id_, "jpeg"))

# Dynamic cover check
if all((
    self.dynamic_cover,  # Config flag
    url := item["dynamic_cover"],  # URL exists
    not self.is_exists(path),  # File doesn't exist
)):
    tasks.append((url, temp_path, actual_path, "【动图】name", id_, "webp"))
```

**Sources:** [src/downloader/download.py:523-572]()

### Cover File Naming

Covers use the same base filename as the main content:
- Static: `{name}.jpeg`
- Dynamic: `{name}.webp`

This allows easy association between content and its covers in the file system.

**Sources:** [src/downloader/download.py:540-571]()

---

## File Type Detection

### CONTENT_TYPE_MAP

The `Downloader` class maintains a mapping of MIME types to file extensions for dynamic type detection:

```python
CONTENT_TYPE_MAP = {
    "image/png": "png",
    "image/jpeg": "jpeg",
    "image/webp": "webp",
    "video/mp4": "mp4",
    "video/quicktime": "mov",
    "audio/mp4": "m4a",
    "audio/mpeg": "mp3",
}
```

**Sources:** [src/downloader/download.py:46-54]()

### Type Detection Flow

```mermaid
flowchart TB
    Start["HTTP Response Headers"]
    Extract["_extract_content method"]
    CheckHeader{"Content-Type<br/>header exists?"}
    Lookup["Look up in<br/>CONTENT_TYPE_MAP"]
    Found{"Mapping<br/>found?"}
    LogWarning["Log warning:<br/>未收录的文件类型"]
    UseSuffix["Use provided<br/>suffix parameter"]
    UpdateSuffix["Update suffix<br/>from mapping"]
    Return["Return (length, suffix)"]
    
    Start --> Extract
    Extract --> CheckHeader
    CheckHeader -->|"Yes"| Lookup
    CheckHeader -->|"No"| UseSuffix
    Lookup --> Found
    Found -->|"Yes"| UpdateSuffix
    Found -->|"No"| LogWarning
    LogWarning --> UseSuffix
    UpdateSuffix --> Return
    UseSuffix --> Return
```

**Sources:** [src/downloader/download.py:917-958]()

### Extension Resolution

The `_extract_content` method combines header-based detection with fallback logic:

```python
def _extract_content(self, headers: dict, suffix: str) -> tuple[int, str]:
    # Try to extract from Content-Type header
    suffix = self.__extract_type(headers.get("Content-Type")) or suffix
    # Extract file size
    length = headers.get("Content-Length", 0)
    return int(length), suffix
```

If the `Content-Type` header is missing or unrecognized, the system falls back to the `suffix` parameter passed during task creation (e.g., `"mp4"`, `"jpeg"`).

**Sources:** [src/downloader/download.py:917-932]()

---

## Download Type Routing

### Batch Processing Type Dispatch

The `batch_processing` method routes content to appropriate download handlers based on type classification:

```mermaid
flowchart LR
    TypeCheck{"item['type']"}
    ImageGallery["download_image<br/>suffix='jpeg'<br/>type='图集'"]
    Video["download_video<br/>suffix='mp4'<br/>type='视频'"]
    LivePhoto["download_image<br/>suffix='mp4'<br/>type='实况'"]
    Music["download_music<br/>(always called)"]
    Cover["download_cover<br/>(always called)"]
    Error["Raise DownloaderError"]
    
    TypeCheck -->|"'图集'"| ImageGallery
    TypeCheck -->|"'视频'"| Video
    TypeCheck -->|"'实况'"| LivePhoto
    TypeCheck -->|"Other"| Error
    
    ImageGallery --> Music
    Video --> Music
    LivePhoto --> Music
    Music --> Cover
```

**Sources:** [src/downloader/download.py:320-345]()

### Type-Specific Parameters

| Content Type | Method | Suffix | Special Handling |
|--------------|--------|--------|------------------|
| 图集 (Gallery) | `download_image` | `jpeg` | Multi-file with `_{index}` suffix |
| 视频 (Video) | `download_video` | `mp4` | Single file |
| 实况 (Live Photo) | `download_image` | `mp4` | Multi-file with video content |
| 音乐 (Music) | `download_music` | `mp3` | Optional based on config |
| 封面 (Cover) | `download_cover` | `jpeg`/`webp` | Two separate files |

**Sources:** [src/downloader/download.py:320-349]()

---

## Summary

The media type system in TikTokDownloader provides:

- **Intelligent classification** distinguishing between videos, images, and live photos
- **Quality-aware selection** prioritizing resolution and framerate for videos
- **Platform abstraction** handling Douyin and TikTok differences transparently
- **Flexible configuration** allowing selective download of music and covers
- **Robust type detection** with MIME type mapping and fallback mechanisms
- **Multi-file support** for image galleries with sequential naming

All downloads are coordinated through the task queue system described in [Download Management](#6.1), with type-specific handling ensuring correct file formats and naming conventions.

---

# Page: Live Stream Downloads

# Live Stream Downloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Close_Stale_Issues_and_PRs.yaml](.github/workflows/Close_Stale_Issues_and_PRs.yaml)
- [.github/workflows/Delete_untagged_images.yml](.github/workflows/Delete_untagged_images.yml)
- [.gitignore](.gitignore)
- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)
- [src/module/__init__.py](src/module/__init__.py)
- [src/module/register.py](src/module/register.py)

</details>



Live stream downloads enable users to capture ongoing live broadcasts from both Douyin and TikTok platforms. Unlike regular video downloads which retrieve static content, live streams require real-time recording via FFmpeg. This page covers the live stream URL acquisition process, FFmpeg integration, and the command generation workflow.

For batch downloading of account posts, mixes, or collections, see [User Content and Collections](#6.4). For regular video/image downloads, see [Media Types](#6.2).

## Overview

The live stream download system operates independently from the standard download pipeline. Rather than using the built-in HTTP client, the system delegates actual recording to an external FFmpeg process. This architecture allows live streams to continue recording even after the main application terminates.

```mermaid
graph TB
    subgraph "Data Acquisition"
        API["API Request<br/>(Live/LiveTikTok)"]
        Extract["Extractor.__live<br/>Data Extraction"]
    end
    
    subgraph "URL Processing"
        LiveData["Live Data<br/>{flv_pull_url, hls_pull_url_map}"]
        URLSelect["URL Selection<br/>(FLV/HLS)"]
    end
    
    subgraph "Command Generation"
        GenCommands["Downloader.generate_live_commands<br/>Create FFmpeg Commands"]
        FileName["File Naming<br/>{title}_{nickname}_{timestamp}"]
        LiveFolder["Live Folder<br/>root/Live/"]
    end
    
    subgraph "FFmpeg Execution"
        FFmpegCaller["Downloader.__download_live<br/>FFmpeg.download"]
        FFmpegProcess["External FFmpeg Process<br/>Independent Execution"]
    end
    
    API --> Extract
    Extract --> LiveData
    LiveData --> URLSelect
    URLSelect --> GenCommands
    GenCommands --> FileName
    FileName --> LiveFolder
    GenCommands --> FFmpegCaller
    FFmpegCaller --> FFmpegProcess
    
    style Extract fill:#f9f9f9
    style GenCommands fill:#f9f9f9
    style FFmpegProcess fill:#f9f9f9
```

**Sources**: [src/downloader/download.py:241-289](), [src/extract/extractor.py:1100-1172]()

## Live Data Extraction

The `Extractor` class processes raw API responses to extract live stream information for both platforms. The extraction differs between Douyin and TikTok due to different API response structures.

### Douyin Live Stream Extraction

```mermaid
graph LR
    subgraph "API Response"
        RawData["data.data[LIVE_DATA_INDEX]<br/>or data.room"]
    end
    
    subgraph "Extracted Fields"
        Status["status<br/>(Live Status)"]
        Owner["owner.nickname<br/>(Broadcaster)"]
        Title["title<br/>(Stream Title)"]
        StreamURLs["stream_url<br/>{flv_pull_url, hls_pull_url_map}"]
        Cover["cover.url_list<br/>(Thumbnail)"]
        Stats["stats<br/>(Viewer Counts)"]
    end
    
    subgraph "Output"
        LiveDict["live_data dict<br/>Complete Metadata"]
    end
    
    RawData --> Status
    RawData --> Owner
    RawData --> Title
    RawData --> StreamURLs
    RawData --> Cover
    RawData --> Stats
    
    Status --> LiveDict
    Owner --> LiveDict
    Title --> LiveDict
    StreamURLs --> LiveDict
    Cover --> LiveDict
    Stats --> LiveDict
```

**Sources**: [src/extract/extractor.py:1120-1150]()

The `__extract_live_data` method processes Douyin live streams:

- **Status**: Integer indicating if the stream is active
- **Nickname**: Broadcaster's account name
- **Title**: Stream title/description
- **Stream URLs**: Dictionary containing FLV and HLS pull URLs
- **Cover**: Thumbnail image URL extracted from `cover.url_list[LIVE_COVER_INDEX]`
- **Statistics**: Total users and current viewer count strings

[src/extract/extractor.py:1120-1150]() implements the extraction logic, converting `SimpleNamespace` objects to dictionaries using `vars()` to preserve URL mappings.

### TikTok Live Stream Extraction

TikTok live stream extraction follows a different structure:

```mermaid
graph LR
    subgraph "TikTok Response"
        TikTokData["data<br/>(Root Level)"]
    end
    
    subgraph "TikTok Fields"
        CreateTime["create_time<br/>(Timestamp)"]
        IDStr["id_str<br/>(Stream ID)"]
        LikeCount["like_count"]
        OwnerTT["owner.nickname<br/>owner.display_id"]
        TitleTT["title"]
        UserCount["user_count"]
        StreamTT["stream_url.flv_pull_url"]
        Message["message<br/>(Status Message)"]
        Prompts["prompts<br/>(System Prompts)"]
    end
    
    subgraph "TikTok Output"
        TikTokDict["live_data dict<br/>TikTok Format"]
    end
    
    TikTokData --> CreateTime
    TikTokData --> IDStr
    TikTokData --> LikeCount
    TikTokData --> OwnerTT
    TikTokData --> TitleTT
    TikTokData --> UserCount
    TikTokData --> StreamTT
    TikTokData --> Message
    TikTokData --> Prompts
    
    CreateTime --> TikTokDict
    IDStr --> TikTokDict
    LikeCount --> TikTokDict
    OwnerTT --> TikTokDict
    TitleTT --> TikTokDict
    UserCount --> TikTokDict
    StreamTT --> TikTokDict
    Message --> TikTokDict
    Prompts --> TikTokDict
```

**Sources**: [src/extract/extractor.py:1152-1172]()

Key differences from Douyin:
- Uses `create_time` timestamp instead of separate date formatting
- Includes `like_count` for stream popularity
- Includes `message` and `prompts` fields for additional context
- Uses `display_id` in addition to nickname
- Stream URLs stored in same format but accessed differently

The `__extract_live_data_tiktok` method at [src/extract/extractor.py:1152-1172]() handles TikTok-specific extraction.

## Download Workflow

The live stream download process follows a distinct path from regular media downloads:

```mermaid
sequenceDiagram
    participant User
    participant Downloader
    participant GenCmd as generate_live_commands
    participant FFmpeg as FFmpeg Instance
    participant System as External Process
    
    User->>Downloader: run(data, type_="live", tiktok)
    Downloader->>Downloader: run_live(data, tiktok)
    
    Note over Downloader: Check download flag
    alt download=False or no data
        Downloader-->>User: Return (skip)
    end
    
    Downloader->>GenCmd: generate_live_commands(data, commands)
    
    loop For each live stream
        GenCmd->>GenCmd: Extract title, nickname
        GenCmd->>GenCmd: Filter filename (cleaner.filter_name)
        GenCmd->>GenCmd: Create timestamp
        GenCmd->>GenCmd: Build file path (Live folder)
        GenCmd->>GenCmd: Append (url, path) to commands
    end
    
    GenCmd-->>Downloader: commands list
    
    Downloader->>User: Log info message
    Note over User: "程序将会调用 ffmpeg 下载直播<br/>关闭 DouK-Downloader 不会中断下载"
    
    Downloader->>FFmpeg: __download_live(commands, tiktok)
    FFmpeg->>FFmpeg: Select proxy (proxy_tiktok or proxy)
    FFmpeg->>FFmpeg: Get User-Agent from headers
    FFmpeg->>System: ffmpeg.download(commands, proxy, user_agent)
    
    Note over System: FFmpeg process runs independently
    
    System-->>User: Recording continues
```

**Sources**: [src/downloader/download.py:241-289]()

### Command Generation

The `generate_live_commands` method at [src/downloader/download.py:259-278]() constructs FFmpeg command parameters:

1. **Create Live Folder**: `root.joinpath("Live")` directory is created if it doesn't exist
2. **Process Each Stream**: For each tuple `(info_dict, flv_url, m3u8_url)` in the data list:
   - Extract `title` and `nickname` from info dictionary
   - Build filename: `{title}_{nickname}_{timestamp}.mp4`
   - Apply `cleaner.filter_name` for filesystem safety
   - Fallback to `{unix_timestamp}_{timestamp}.mp4` if filtering fails
3. **Build Commands**: Append `(url, path)` tuples to command list
4. **Default Suffix**: Uses `"mp4"` as the default container format

The filename structure ensures uniqueness through timestamps and includes broadcaster identification.

### FFmpeg Invocation

The `__download_live` method at [src/downloader/download.py:280-289]() handles FFmpeg execution:

```python
# Simplified representation from src/downloader/download.py:280-289
def __download_live(self, commands: list, tiktok: bool):
    self.ffmpeg.download(
        commands,
        self.proxy_tiktok if tiktok else self.proxy,
        self.headers["User-Agent"],
    )
```

**Platform-Specific Proxies**:
- TikTok streams: Uses `proxy_tiktok` configuration
- Douyin streams: Uses `proxy` configuration
- User-Agent extracted from download headers

**Independent Execution**: The FFmpeg process spawned by `self.ffmpeg.download()` runs independently from the main Python application. Users are explicitly notified at [src/downloader/download.py:254-256]() that closing DouK-Downloader will not interrupt ongoing recordings.

## Dual-Platform Support

The system maintains separate code paths for Douyin and TikTok throughout the live stream pipeline:

| Aspect | Douyin | TikTok |
|--------|--------|--------|
| **Extractor Method** | `__extract_live_data` | `__extract_live_data_tiktok` |
| **Stream URLs** | `flv_pull_url`, `hls_pull_url_map` | `stream_url.flv_pull_url` |
| **Status Field** | `status` (integer) | `message`, `prompts` (strings) |
| **Timestamp** | Not included in live data | `create_time` |
| **Proxy Setting** | `self.proxy` | `self.proxy_tiktok` |
| **Additional Fields** | Viewer stats (`total_user_str`, `user_count_str`) | Like count, display ID |

**Sources**: [src/extract/extractor.py:1100-1172](), [src/downloader/download.py:280-289]()

## File Organization

Live stream recordings are organized differently from regular media downloads:

```mermaid
graph TB
    subgraph "Storage Structure"
        Root["root<br/>(PROJECT_ROOT or config)"]
        LiveFolder["Live/<br/>(Fixed Folder Name)"]
        Files["Files:<br/>{title}_{nickname}_{YYYY-MM-DD HH.MM.SS}.mp4"]
    end
    
    Root --> LiveFolder
    LiveFolder --> Files
    
    subgraph "Filename Components"
        Title["title<br/>(Stream Title)"]
        Nick["nickname<br/>(Broadcaster)"]
        Time["timestamp<br/>(Recording Start)"]
        Ext["mp4<br/>(Container)"]
    end
    
    Title --> Files
    Nick --> Files
    Time --> Files
    Ext --> Files
```

**Sources**: [src/downloader/download.py:265-278]()

**Key Characteristics**:
- **Fixed Location**: All live streams save to `root/Live/` regardless of account or content type
- **No Subfolder Mode**: Unlike batch downloads ([src/downloader/download.py:372-383]()), live streams don't use `folder_mode` parameter
- **Timestamp Format**: `%Y-%m-%d %H.%M.%S` format ensures sortable, unique filenames
- **Fallback Naming**: If title/nickname filtering fails, uses `{unix_timestamp}_{timestamp}.mp4`

The `cleaner.filter_name` method sanitizes filenames by removing filesystem-illegal characters, ensuring cross-platform compatibility. The split character (`self.split`) is inserted between title and nickname components.

## Stream URL Types

Douyin provides multiple streaming protocols, stored as dictionaries:

### FLV Pull URL
Traditional Flash Video format, commonly used for low-latency streaming:

```python
# From src/extract/extractor.py:1132-1137
"flv_pull_url": vars(
    self.safe_extract(
        data,
        "stream_url.flv_pull_url",
        SimpleNamespace(),
    )
)
```

The URL dictionary typically contains quality variants (SD, HD, UHD).

### HLS Pull URL Map
HTTP Live Streaming (HLS) format for adaptive bitrate streaming:

```python
# From src/extract/extractor.py:1139-1144
"hls_pull_url_map": vars(
    self.safe_extract(
        data,
        "stream_url.hls_pull_url_map",
        SimpleNamespace(),
    )
)
```

M3U8 playlist URLs enable clients to select appropriate quality based on bandwidth.

**Sources**: [src/extract/extractor.py:1132-1144]()

## Integration Points

Live stream functionality integrates with the broader download system:

```mermaid
graph TB
    subgraph "Entry Points"
        Terminal["Terminal Mode<br/>(main_complete.py)"]
        WebAPI["Web API<br/>(main_server.py)"]
    end
    
    subgraph "Core Orchestration"
        TikTokDownloader["TikTokDownloader<br/>(Application Class)"]
        Parameter["Parameter<br/>(Config Manager)"]
    end
    
    subgraph "Live Pipeline"
        LiveAPI["Live/LiveTikTok<br/>(API Classes)"]
        ExtractorLive["Extractor.__live<br/>(type_='live')"]
        DownloaderLive["Downloader.run_live<br/>(type_='live')"]
        FFmpegMgr["FFmpeg Manager<br/>(params.ffmpeg)"]
    end
    
    Terminal --> TikTokDownloader
    WebAPI --> TikTokDownloader
    TikTokDownloader --> Parameter
    Parameter --> FFmpegMgr
    TikTokDownloader --> LiveAPI
    LiveAPI --> ExtractorLive
    ExtractorLive --> DownloaderLive
    DownloaderLive --> FFmpegMgr
    
    style ExtractorLive fill:#f9f9f9
    style DownloaderLive fill:#f9f9f9
    style FFmpegMgr fill:#f9f9f9
```

**Sources**: [src/downloader/download.py:241-289](), [src/extract/extractor.py:1100-1172]()

Key integration components:

1. **FFmpeg Manager**: Accessed via `params.ffmpeg` in `Downloader.__init__` at [src/downloader/download.py:89]()
2. **Proxy Configuration**: Platform-specific proxies loaded from `Parameter` at [src/downloader/download.py:81-82]()
3. **Logger**: Live stream operations logged via `params.logger` at [src/downloader/download.py:66]()
4. **File Cleaner**: Filename sanitization via `params.CLEANER` at [src/downloader/download.py:61]()

The `type_="live"` parameter at [src/downloader/download.py:160-170]() routes requests through the live-specific code path, bypassing standard media download logic.

## Error Handling

Unlike regular downloads, live stream recording errors occur in external FFmpeg processes. The main application:

1. **Pre-validation**: Checks `self.download` flag and data presence at [src/downloader/download.py:247-248]()
2. **Empty Data**: Returns early if no live stream data provided
3. **Command Generation**: Uses fallback naming if title/nickname extraction fails at [src/downloader/download.py:268-271]()
4. **User Notification**: Logs info message about FFmpeg independence at [src/downloader/download.py:254-256]()

FFmpeg-level errors (network interruptions, stream end, disk space) are handled by the FFmpeg process itself, not captured by the Python application.

**Sources**: [src/downloader/download.py:241-289]()

---

# Page: User Content and Collections

# User Content and Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)
- [src/interface/account.py](src/interface/account.py)
- [src/interface/account_tiktok.py](src/interface/account_tiktok.py)
- [src/interface/info_tiktok.py](src/interface/info_tiktok.py)
- [src/interface/mix.py](src/interface/mix.py)

</details>



This page documents the system's functionality for batch downloading user-generated content and collections from both Douyin and TikTok platforms. This includes account posts, favorite works, mixes/collections, and specialized collection types like music and favorites folders.

For information about downloading individual works via direct links, see [Media Types](#6.2). For search-based content acquisition, see [Search and Hot Content](#6.5).

## Overview

The system provides comprehensive batch download capabilities for user-associated content organized into several categories:

| Content Type | Douyin | TikTok | Description |
|--------------|--------|--------|-------------|
| Account Posts | ✓ | ✓ | Published works from user profile |
| Account Favorites | ✓ | ✓ | Works liked by the user (requires login) |
| Account Collection | ✓ | ✗ | Works collected/bookmarked by user |
| Mixes | ✓ | ✓ | Curated collections created by users |
| Collects | ✓ | ✗ | User's favorite folders/playlists |
| Collection Music | ✓ | ✗ | User's favorite music tracks |

All batch operations support date range filtering, custom marking, and multiple input methods (configuration file, manual entry, text file).

Sources: [src/application/main_terminal.py:141-209](), [src/interface/account.py:12-42]()

## Content Type Architecture

```mermaid
graph TB
    subgraph "User Content Categories"
        ACC["Account Content<br/>post/favorite/collection tabs"]
        MIX["Mix Content<br/>User-curated collections"]
        COLL["Collects Content<br/>Favorite folders"]
    end
    
    subgraph "Account API Classes"
        ACC_API["Account<br/>src/interface/account.py"]
        ACC_TK["AccountTikTok<br/>src/interface/account_tiktok.py"]
    end
    
    subgraph "Mix API Classes"
        MIX_API["Mix<br/>src/interface/mix.py"]
        MIX_TK["MixTikTok<br/>src/interface/mix_tiktok.py"]
    end
    
    subgraph "Collection API Classes"
        COLL_API["Collection<br/>src/interface/collection.py"]
        COLL_DET["CollectsDetail<br/>src/interface/collects_detail.py"]
        COLL_MIX["CollectsMix<br/>src/interface/collects_mix.py"]
        COLL_MUS["CollectsMusic<br/>src/interface/collects_music.py"]
    end
    
    subgraph "Terminal Interface Functions"
        ACC_INT["account_acquisition_interactive<br/>account_acquisition_interactive_tiktok"]
        MIX_INT["mix_interactive<br/>mix_interactive_tiktok"]
        COLL_INT["collection_interactive<br/>collects_interactive<br/>collection_music_interactive"]
    end
    
    ACC --> ACC_API
    ACC --> ACC_TK
    MIX --> MIX_API
    MIX --> MIX_TK
    COLL --> COLL_API
    COLL --> COLL_DET
    COLL --> COLL_MIX
    COLL --> COLL_MUS
    
    ACC_INT --> ACC_API
    ACC_INT --> ACC_TK
    MIX_INT --> MIX_API
    MIX_INT --> MIX_TK
    COLL_INT --> COLL_API
    COLL_INT --> COLL_DET
```

This diagram maps the high-level content categories to their implementing API classes and terminal interface functions. Each content type has platform-specific implementations and dedicated interface functions.

Sources: [src/application/main_terminal.py:141-187](), [src/interface/account.py:12-14](), [src/interface/mix.py:15]()

## Account Content Processing

### Tab Types and API Endpoints

Account content is organized by tabs that determine which subset of works to retrieve:

**Douyin Endpoints:**
- Post: `https://www.douyin.com/aweme/v1/web/aweme/post/`
- Favorite: `https://www.douyin.com/aweme/v1/web/aweme/favorite/`

**TikTok Endpoints:**
- Post: `https://www.tiktok.com/api/post/item_list/`
- Favorite: `https://www.tiktok.com/api/favorite/item_list/`

The `tab` parameter controls which content type is fetched:

```python
# tab parameter values
"post"       # Published works (default)
"favorite"   # Liked works (requires login)
"collection" # Collected works (Douyin only, requires login)
```

Sources: [src/interface/account.py:13-14](), [src/interface/account_tiktok.py:15-16](), [src/application/main_terminal.py:538-615]()

### Account Processing Workflow

```mermaid
flowchart TD
    START["User initiates account download"]
    
    INPUT_METHOD{"Select Input Method"}
    BATCH["accounts_urls parameter<br/>account_detail_batch"]
    INQUIRE["Manual input<br/>account_detail_inquire"]
    TXT["Text file<br/>account_detail_txt"]
    
    EXTRACT["Extract sec_user_id<br/>check_sec_user_id"]
    
    INFO["Fetch user info<br/>get_user_info_data<br/>Info/InfoTikTok API"]
    
    FETCH["Fetch account data<br/>_get_account_data<br/>Account/AccountTikTok API"]
    
    PARAMS["Apply parameters:<br/>- tab (post/favorite/collection)<br/>- earliest/latest dates<br/>- pages limit<br/>- cursor/count"]
    
    PROCESS["Process batch detail<br/>_batch_process_detail"]
    
    EXTRACT_DATA["Extract & normalize<br/>Extractor.run()"]
    
    CACHE["Update cache<br/>Cache.update_cache()"]
    
    DOWNLOAD["Download files<br/>Downloader.run()"]
    
    START --> INPUT_METHOD
    INPUT_METHOD --> BATCH
    INPUT_METHOD --> INQUIRE
    INPUT_METHOD --> TXT
    
    BATCH --> EXTRACT
    INQUIRE --> EXTRACT
    TXT --> EXTRACT
    
    EXTRACT --> INFO
    INFO --> FETCH
    FETCH --> PARAMS
    PARAMS --> PROCESS
    
    PROCESS --> EXTRACT_DATA
    EXTRACT_DATA --> CACHE
    CACHE --> DOWNLOAD
```

This workflow shows the complete pipeline from user input to downloaded files. The process begins with one of three input methods, extracts account identifiers, fetches user information and content data, then processes through extraction, caching, and downloading stages.

Sources: [src/application/main_terminal.py:354-416](), [src/application/main_terminal.py:538-615](), [src/application/main_terminal.py:714-803]()

### Date Filtering

Account content supports temporal filtering to download only works within a specified date range:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `earliest` | str / int / float | Earliest publish date | 2016-09-20 |
| `latest` | str / int / float | Latest publish date | Today |

**Value Formats:**
- **String**: `"YYYY/MM/DD"` format (e.g., `"2024/01/01"`)
- **Integer/Float**: Days before `latest` date (e.g., `30` = 30 days ago)
- **Empty**: Uses default value

The `Account` class validates and converts these parameters in the `check_earliest()` and `check_latest()` methods, then performs early stopping during pagination if post dates exceed the earliest limit.

Sources: [src/interface/account.py:211-239](), [src/interface/account.py:154-161](), [src/application/main_terminal.py:538-615]()

### Batch Processing Implementation

The `deal_account_detail()` method orchestrates the complete account processing workflow:

```python
async def deal_account_detail(
    index: int,           # Batch index for logging
    sec_user_id: str,     # Account identifier
    mark="",              # Custom folder mark
    tab="post",           # Content type
    earliest="",          # Date filter
    latest="",            # Date filter
    pages: int = None,    # Page limit
    api=False,            # API mode flag
    source=False,         # Return raw data flag
    cookie: str = None,   # Override cookie
    proxy: str = None,    # Override proxy
    tiktok=False,         # Platform flag
)
```

**Processing Steps:**

1. **User Info Retrieval**: Calls `get_user_info_data()` to fetch account nickname, ID, and metadata via `Info` or `InfoTikTok` API class
2. **Content Acquisition**: Invokes platform-specific acquirer (`_get_account_data` or `_get_account_data_tiktok`)
3. **Data Validation**: Checks if any content was returned
4. **Source Return**: If `source=True`, returns raw data filtered by dates
5. **Batch Processing**: Calls `_batch_process_detail()` for extraction, recording, and downloading

Sources: [src/application/main_terminal.py:538-615](), [src/application/main_terminal.py:617-661]()

## Mix and Collection Content

### Mix Content Structure

Mixes (collections on Douyin, playlists on TikTok) are user-curated groupings of works. The system identifies mixes via either:
- **Direct mix_id**: Provided in configuration or input
- **Indirect detail_id**: Extracts mix_id from a work that belongs to the mix

```mermaid
flowchart LR
    INPUT{"Input Type"}
    
    MIX_ID["mix_id parameter"]
    DETAIL_ID["detail_id parameter"]
    
    DETAIL_API["Detail API<br/>Fetch work metadata"]
    EXTRACT_MIX["Extract mix_id<br/>from work metadata"]
    
    MIX_API["Mix/MixTikTok API<br/>Fetch mix works"]
    
    WORKS["Mix Works List"]
    
    INPUT --> MIX_ID
    INPUT --> DETAIL_ID
    
    MIX_ID --> MIX_API
    DETAIL_ID --> DETAIL_API
    DETAIL_API --> EXTRACT_MIX
    EXTRACT_MIX --> MIX_API
    
    MIX_API --> WORKS
```

The `Mix` class automatically resolves detail_id to mix_id when needed using the `Detail` API.

Sources: [src/interface/mix.py:15-91](), [src/application/main_terminal.py:1426-1536]()

### Mix Input Methods

The terminal interface provides four methods for specifying mixes:

| Method | Function | Description |
|--------|----------|-------------|
| Configuration | `mix_batch()` | Uses `mix_urls` parameter from settings.json |
| Collection List | `mix_collection()` | Fetches current logged-in user's mix list |
| Manual Input | `mix_inquire()` | Interactive prompt for mix/work URLs |
| Text File | `mix_txt()` | Reads URLs from text file |

**Configuration Format (mix_urls):**

```python
# settings.json
"mix_urls": [
    {
        "url": "mix_id_or_detail_url",
        "mark": "custom_folder_name",
        "earliest": "2024/01/01",  # Optional
        "latest": "2024/12/31"     # Optional
    }
]
```

The `mix_collection()` method is unique to Douyin and requires a logged-in cookie. It calls the `CollectsMix` API to enumerate all mixes created by the current user.

Sources: [src/application/main_terminal.py:223-233](), [src/application/main_terminal.py:1426-1536]()

### Mix Processing Pipeline

```mermaid
sequenceDiagram
    participant User
    participant TikTok as "TikTok Terminal Class"
    participant LinkExtractor as "LinkExtractor"
    participant Mix as "Mix/MixTikTok API"
    participant Extractor
    participant Downloader
    
    User->>TikTok: mix_interactive()
    TikTok->>TikTok: __secondary_menu()
    TikTok->>LinkExtractor: Extract mix_id/detail_id
    
    alt Has detail_id only
        TikTok->>Mix: Fetch detail to get mix_id
    end
    
    TikTok->>Mix: run(mix_id, cursor, count)
    Mix-->>Mix: Loop through pages
    Mix-->>TikTok: Return works list
    
    TikTok->>TikTok: _batch_process_detail()
    TikTok->>Extractor: run(data, type="batch")
    Extractor-->>TikTok: Normalized data
    
    TikTok->>Downloader: download_detail_batch()
    Downloader-->>User: Downloaded files
```

The mix processing follows the standard batch pipeline but with special handling for mix_id resolution and mix-specific metadata (mix_title, mix_id) passed to the downloader for folder organization.

Sources: [src/application/main_terminal.py:1426-1482](), [src/interface/mix.py:54-91]()

## User Collections (Collects)

### Collects System Overview

Douyin's "Collects" system allows users to organize works into favorite folders (收藏夹). This is distinct from mixes, which are public creator-curated collections. Collects are private user-organized favorites.

**Collection Types:**

| Type | API Class | Function | Description |
|------|-----------|----------|-------------|
| Collects List | `Collection` | `collection_interactive()` | Retrieve user's favorite folders |
| Folder Works | `CollectsDetail` | `collects_interactive()` | Download works from specific folder |
| Mix Collections | `CollectsMix` | `mix_collection()` | User's public mix collections |
| Music Collections | `CollectsMusic` | `collection_music_interactive()` | User's favorite music tracks |

**Authentication Requirement:** All collects operations require a logged-in Douyin cookie, as these are private user data.

Sources: [src/application/main_terminal.py:18-24](), [src/application/main_terminal.py:176-187]()

### Collects Processing Workflow

```mermaid
flowchart TD
    START["User initiates collects download<br/>collects_interactive()"]
    
    CHECK_COOKIE{"Check cookie_state<br/>@check_cookie_state"}
    
    FETCH_LIST["Fetch collects list<br/>deal_collection_detail()"]
    
    COLLECTION_API["Collection API<br/>Get favorite folders"]
    
    CHOOSE["User selects folder<br/>or processes all"]
    
    FETCH_WORKS["Fetch folder works<br/>CollectsDetail API"]
    
    PROCESS["Process batch<br/>_batch_process_detail()"]
    
    EXTRACT["Extract & normalize<br/>mode='collects'"]
    
    CACHE["Update cache<br/>CID prefix"]
    
    DOWNLOAD["Download files<br/>collect_id/collect_name params"]
    
    START --> CHECK_COOKIE
    CHECK_COOKIE -->|Not logged in| END_FAIL["Warning: Cookie required"]
    CHECK_COOKIE -->|Logged in| FETCH_LIST
    
    FETCH_LIST --> COLLECTION_API
    COLLECTION_API --> CHOOSE
    CHOOSE --> FETCH_WORKS
    FETCH_WORKS --> PROCESS
    
    PROCESS --> EXTRACT
    EXTRACT --> CACHE
    CACHE --> DOWNLOAD
```

The collects workflow includes cookie validation via the `@check_cookie_state` decorator, folder enumeration, and special handling for folder-level metadata (collect_id, collect_name) for organized file storage.

Sources: [src/application/main_terminal.py:1557-1652](), [src/application/main_terminal.py:78-97]()

### Music Collections

The `collection_music_interactive()` function provides specialized handling for downloading music tracks from user favorites:

**API Endpoint:** `CollectsMusic` class
**Storage Format:** Music files with metadata
**Folder Prefix:** Uses user's UID similar to account posts

Unlike video works, music collections download audio files directly without video content. The extractor handles music-specific metadata extraction.

Sources: [src/application/main_terminal.py:180-182](), [src/application/main_terminal.py:1653-1678]()

## Input Method Implementations

### Configuration-Based Input

Configuration-based input reads from `settings.json` parameters for automated batch processing:

**Account Configuration:**
```python
"accounts_urls": [
    {
        "url": "https://www.douyin.com/user/...",
        "mark": "creator_name",
        "tab": "post",           # post/favorite/collection
        "earliest": "2024/01/01",
        "latest": "",
        "pages": null
    }
]

"accounts_urls_tiktok": [
    {
        "url": "https://www.tiktok.com/@username",
        "mark": "username",
        "tab": "post",
        "earliest": 30,  # 30 days ago
        "latest": "",
        "pages": null
    }
]
```

**Mix Configuration:**
```python
"mix_urls": [
    {
        "url": "mix_id_or_work_url",
        "mark": "collection_name",
        "earliest": "",
        "latest": ""
    }
]

"mix_urls_tiktok": [
    {
        "url": "https://www.tiktok.com/playlist/...",
        "mark": "playlist_name"
    }
]
```

The batch processors (`account_detail_batch`, `mix_batch`) iterate through these configurations, validating each entry and processing sequentially with suspension intervals between accounts.

Sources: [src/application/main_terminal.py:127-132](), [src/application/main_terminal.py:354-416]()

### Manual Input Method

Manual input provides interactive prompts for single-account or single-mix processing:

**Implementation Pattern:**
```python
async def account_detail_inquire(self):
    while url := self._inquire_input(_("账号主页")):
        links = await self.links.run(url, "user")
        if not links:
            self.logger.warning("提取 sec_user_id 失败")
            continue
        await self.__account_detail_handle(links, tiktok=False)
```

**User Flow:**
1. User enters URL at prompt
2. `LinkExtractor` parses URL and extracts identifier (sec_user_id, mix_id, etc.)
3. Validation: Warns if extraction fails
4. Processing: Calls handler with extracted identifiers
5. Loop continues until user enters 'Q' to quit

The `_inquire_input()` method handles the input loop and quit detection.

Sources: [src/application/main_terminal.py:278-289](), [src/application/main_terminal.py:430-462]()

### Text File Input Method

Text file input enables bulk processing from newline-separated URLs in a text document:

**Workflow:**

```mermaid
flowchart LR
    USER["User provides file path"]
    READ["txt_inquire()<br/>Read file path"]
    EXTRACT["LinkExtractor.run()<br/>Parse all URLs"]
    VALIDATE["Validate extraction<br/>Check for failures"]
    CALLBACK["Execute callback<br/>with ID list"]
    
    USER --> READ
    READ --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE -->|Success| CALLBACK
    VALIDATE -->|Failure| WARN["Warning logged"]
```

**File Format:**
```
https://www.douyin.com/user/MS4wLjABAAAA...
https://www.douyin.com/user/MS4wLjABAAAA...
https://www.tiktok.com/@username
mix_id_123456
detail_id_789012
```

The `_read_from_txt()` method provides a generic implementation used by all text file input functions, accepting callbacks for different content types (accounts, mixes, details, comments).

Sources: [src/application/main_terminal.py:464-500](), [src/application/main_terminal.py:1484-1500]()

## Metadata and Folder Organization

### File Naming Strategy

The system generates structured file and folder names using metadata extracted from content:

**Naming Components:**
- **prefix**: Type indicator (UID, MID, CID)
- **id**: Unique identifier (sec_user_id, mix_id, collect_id)
- **name**: User nickname or mix title
- **mark**: Custom user-defined mark
- **suffix**: Content type descriptor

```python
# Generated names
"UID_{sec_user_id}_{nickname}_{mark}_发布作品"
"UID_{sec_user_id}_{nickname}_{mark}_喜欢作品"
"UID_{sec_user_id}_{nickname}_{mark}_收藏作品"
"MID_{mix_id}_{mix_title}_{mark}_合集作品"
"CID_{collect_id}_{collect_name}_{mark}_收藏夹作品"
```

**Prefix Generation:**
```python
def _generate_prefix(mode: str):
    match mode:
        case "post" | "favorite" | "collection":
            return "UID"
        case "mix":
            return "MID"
        case "collects":
            return "CID"
```

Sources: [src/application/main_terminal.py:805-835](), [src/application/main_terminal.py:750-803]()

### Cache Management for User Content

The `Cache` class maintains consistency between metadata changes and file system state:

**Cache Update:**
```python
await self.cache.update_cache(
    folder_mode,      # Enable/disable subfolders
    prefix,           # UID/MID/CID
    suffix,           # Content type
    id_,              # Unique identifier
    name,             # Nickname/title
    mark,             # Custom mark
)
```

**Operations:**
- **has_cache()**: Check if ID exists in cache
- **update_cache()**: Store/update metadata
- **Rename**: Automatically rename files/folders when nickname or mark changes

The cache uses the identifier prefix (UID/MID/CID) to organize entries and track which files belong to which user or collection.

Sources: [src/application/main_terminal.py:752-790](), [src/manager/cache.py]()

## API Server Endpoints

The Web API exposes user content and collection functionality via RESTful endpoints:

### Douyin Account Endpoint

```
POST /douyin/account
```

**Request Model:**
```python
{
    "cookie": "optional_cookie_override",
    "proxy": "optional_proxy",
    "source": false,
    "sec_user_id": "required_account_id",
    "tab": "post",  # post/favorite/collection
    "earliest": "2024/01/01",
    "latest": "2024/12/31",
    "pages": null,
    "cursor": 0,
    "count": 18
}
```

**Response:**
```python
{
    "message": "获取数据成功！",
    "data": [...],  # Normalized work data
    "params": {...}  # Echo of request parameters
}
```

Sources: [src/application/main_server.py:214-239](), [src/application/main_server.py:679-700]()

### Douyin Mix Endpoint

```
POST /douyin/mix
```

**Request Model:**
```python
{
    "cookie": "optional",
    "proxy": "optional",
    "source": false,
    "mix_id": "mix_identifier",     # Option 1
    "detail_id": "work_identifier",  # Option 2
    "cursor": 0,
    "count": 12
}
```

**Note:** Either `mix_id` or `detail_id` must be provided. If `detail_id` is given, the system automatically extracts the corresponding `mix_id`.

Sources: [src/application/main_server.py:241-284](), [src/application/main_server.py:726-729]()

### TikTok Account Endpoint

```
POST /tiktok/account
```

**Request Model:**
```python
{
    "cookie": "optional",
    "proxy": "optional",
    "source": false,
    "sec_user_id": "required_secUid",
    "tab": "post",  # post/favorite
    "earliest": "",
    "latest": "",
    "pages": null,
    "cursor": 0,
    "count": 16
}
```

**Differences from Douyin:**
- Uses `secUid` instead of `sec_user_id` internally
- No "collection" tab (TikTok limitation)
- Different default count (16 vs 18)

Sources: [src/application/main_server.py:559-584](), [src/interface/account_tiktok.py:126-135]()

### TikTok Mix Endpoint

```
POST /tiktok/mix
```

**Request Model:**
```python
{
    "cookie": "optional",
    "proxy": "optional",
    "source": false,
    "mix_id": "required_playlist_id",
    "cursor": 0,
    "count": 16
}
```

**Note:** TikTok mixes require direct `mix_id`; detail_id extraction is not supported.

Sources: [src/application/main_server.py:586-618](), [src/interface/account_tiktok.py:15-16]()

## Summary Tables

### Function Mapping

| Terminal Function | Platform | Content Type | API Class |
|-------------------|----------|--------------|-----------|
| `account_acquisition_interactive()` | Douyin | Posts/Favorites/Collection | `Account` |
| `account_acquisition_interactive_tiktok()` | TikTok | Posts/Favorites | `AccountTikTok` |
| `mix_interactive()` | Douyin | Mix works | `Mix` |
| `mix_interactive_tiktok()` | TikTok | Playlist works | `MixTikTok` |
| `collection_interactive()` | Douyin | User favorites | `Collection` |
| `collects_interactive()` | Douyin | Favorite folder works | `CollectsDetail` |
| `collection_music_interactive()` | Douyin | Favorite music | `CollectsMusic` |

Sources: [src/application/main_terminal.py:141-209]()

### Configuration Parameters

| Parameter | Type | Description | Location |
|-----------|------|-------------|----------|
| `accounts_urls` | list[dict] | Douyin account configurations | settings.json |
| `accounts_urls_tiktok` | list[dict] | TikTok account configurations | settings.json |
| `mix_urls` | list[dict] | Douyin mix configurations | settings.json |
| `mix_urls_tiktok` | list[dict] | TikTok mix configurations | settings.json |
| `owner_url` | dict | Current logged-in Douyin user | settings.json |
| `owner_url_tiktok` | dict | Current logged-in TikTok user | settings.json |
| `folder_mode` | bool | Enable subfolder organization | settings.json |
| `name_format` | list[str] | File naming template components | settings.json |
| `max_pages` | int | Default pagination limit | settings.json |

Sources: [src/application/main_terminal.py:127-133](), [src/config/parameter.py]()

---

# Page: Search and Hot Content

# Search and Hot Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)
- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/search.py](src/interface/search.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/tools/error.py](src/tools/error.py)

</details>



This page documents the search and hot trending content capabilities of TikTokDownloader. These features allow users to search for content on Douyin (the Chinese version of TikTok) using various parameters and retrieve trending content from different hot boards.

## Overview

TikTokDownloader provides two main functionalities related to content discovery:

1. **Search**: Retrieve content from Douyin based on keywords with multiple filtering options
2. **Hot Content**: Retrieve trending content from different hot boards on Douyin

These features are primarily implemented through the `Search` and `Hot` classes in the interface module, with models defined in the module directory and integrated into the main application through the `TikTok` class.

## Search Functionality

The search system allows querying for different types of Douyin content with customizable parameters.

### Search Types

```mermaid
flowchart TD
    User[["User"]] --> |"Selects search type"| SearchSystem

    subgraph SearchSystem ["Search System"]
        direction LR
        General["GeneralSearch\n(Comprehensive)"] --> SearchAPI
        Video["VideoSearch\n(Videos only)"] --> SearchAPI
        UserS["UserSearch\n(Accounts only)"] --> SearchAPI
        Live["LiveSearch\n(Live streams only)"] --> SearchAPI
        
        SearchAPI["Search API Class"]
    end

    SearchAPI --> |"Requests"| DouyinAPI["Douyin API"]
    DouyinAPI --> |"Returns"| Results["Search Results"]
    Results --> Extractor["Data Extractor"]
    Extractor --> |"Processed data"| UserOutput["User Output"]
```

Sources: [src/interface/search.py:16-53](), [src/module/search_model.py:13-130]()

TikTokDownloader supports four types of search:

1. **General Search (channel=0)**: Comprehensive search across all content types
2. **Video Search (channel=1)**: Search focused specifically on video content
3. **User Search (channel=2)**: Search for user accounts
4. **Live Search (channel=3)**: Search for live streams

Each search type has its own API endpoint and parameter structure defined in the `Search` class.

### Search Parameters

Different search types accept different filtering parameters:

| Parameter | General | Video | User | Live | Description |
|-----------|:-------:|:-----:|:----:|:----:|-------------|
| `keyword` | ✓ | ✓ | ✓ | ✓ | Search term |
| `pages` | ✓ | ✓ | ✓ | ✓ | Number of pages to retrieve (default: 99999) |
| `sort_type` | ✓ | ✓ | | | Sort order (0: comprehensive, 1: most liked, 2: newest) |
| `publish_time` | ✓ | ✓ | | | Filter by publish time (0: any, 1: last day, 7: last week, 180: last 6 months) |
| `duration` | ✓ | ✓ | | | Video duration (0: any, 1: <1 min, 2: 1-5 min, 3: >5 min) |
| `search_range` | ✓ | ✓ | | | View status (0: any, 1: recently viewed, 2: not viewed, 3: followed users) |
| `content_type` | ✓ | | | | Content type (0: any, 1: video, 2: images) |
| `douyin_user_fans` | | | ✓ | | Filter by follower count (0: any, 1: <1K, 2: 1K-10K, 3: 10K-100K, 4: 100K-1M, 5: >1M) |
| `douyin_user_type` | | | ✓ | | User type (0: any, 1: regular, 2: business verified, 3: personal verified) |

Sources: [src/interface/search.py:72-133](), [src/module/search_model.py:28-130]()

### Search Implementation

The search functionality is implemented through the `Search` class in `src/interface/search.py`. This class handles:

1. Building appropriate request parameters based on search type and filters
2. Making API requests to Douyin
3. Processing and returning search results

```mermaid
sequenceDiagram
    participant User
    participant TikTok as "TikTok Class"
    participant SearchClass as "Search Class"
    participant API as "Douyin API"
    participant Extractor

    User->>TikTok: search_interactive()
    TikTok->>TikTok: _search_interactive_X()
    TikTok->>SearchClass: new Search(parameters)
    
    SearchClass->>SearchClass: generate_params()
    SearchClass->>API: HTTP Request
    API-->>SearchClass: API Response
    
    SearchClass->>SearchClass: check_response()
    SearchClass-->>TikTok: search results
    
    TikTok->>Extractor: process search data
    Extractor-->>TikTok: structured data
    TikTok-->>User: display results
```

Sources: [src/application/main_complete.py:1160-1264](), [src/interface/search.py:135-396]()

### Accessing Search Functionality

The search functionality can be accessed through:

1. **Terminal Interactive Mode**: Through the `search_interactive` method in the `TikTok` class.
2. **Programmatic API**: By creating instances of search models and passing them to the `Search` class.

The terminal interactive mode presents users with a menu of search types and allows them to input search parameters.

## Hot Content Functionality

The hot content system retrieves trending content from Douyin's various hot boards.

### Hot Board Types

```mermaid
flowchart TD
    User[["User"]] --> |"Initiates hot content request"| HotSystem

    subgraph HotSystem ["Hot Content System"]
        direction LR
        HotClass["Hot Class"]
        
        subgraph HotBoards ["Hot Boards"]
            Board0["DouyinHot\n(type=0)"]
            Board1["Entertainment\n(type=2, sub_type=2)"]
            Board2["Social\n(type=2, sub_type=4)"]
            Board3["Challenge\n(type=2, sub_type='hotspot_challenge')"]
        end
        
        HotClass --> HotBoards
    end

    HotClass --> |"Requests"| DouyinAPI["Douyin API"]
    DouyinAPI --> |"Returns"| Results["Hot Content Data"]
    Results --> Extractor["Data Extractor"]
    Extractor --> |"Processed data"| UserOutput["User Output"]
```

Sources: [src/interface/hot.py:16-37]()

TikTokDownloader supports retrieving content from four hot boards:

1. **Douyin Hot Board (type=0)**: General trending content
2. **Entertainment Board (type=2, sub_type=2)**: Trending entertainment content
3. **Social Board (type=2, sub_type=4)**: Trending social content
4. **Challenge Board (type=2, sub_type="hotspot_challenge")**: Trending challenges/hashtags

Each board has its own parameters defined in the `Hot` class.

### Hot Content Implementation

The hot content functionality is implemented through the `Hot` class in `src/interface/hot.py`. This class handles:

1. Building appropriate request parameters for each hot board
2. Making API requests to Douyin
3. Processing and returning hot content results

```mermaid
sequenceDiagram
    participant User
    participant TikTok as "TikTok Class"
    participant HotClass as "Hot Class"
    participant API as "Douyin API"
    participant Extractor as "Extractor Class"
    
    User->>TikTok: hot_interactive()
    TikTok->>HotClass: new Hot(parameters)
    
    loop For each hot board
        HotClass->>HotClass: generate_params(board)
        HotClass->>API: HTTP Request
        API-->>HotClass: API Response
        
        HotClass->>HotClass: check_response()
        HotClass->>HotClass: append_response()
    end
    
    HotClass-->>TikTok: hot content results
    TikTok->>Extractor: process hot data
    Extractor-->>TikTok: structured data
    TikTok-->>User: display results
```

Sources: [src/interface/hot.py:74-128](), [src/application/main_complete.py:1267-1315]()

The `Hot` class fetches data from all four hot boards sequentially and combines the results. Each request returns a list of trending items with their metadata.

### Accessing Hot Content Functionality

The hot content functionality can be accessed through:

1. **Terminal Interactive Mode**: Through the `hot_interactive` method in the `TikTok` class.
2. **Programmatic API**: By creating an instance of the `Hot` class and calling its `run` method.

## Data Processing and Extraction

Both search and hot content results are processed by the `Extractor` class to transform the raw API responses into structured data.

```mermaid
flowchart LR
    RawData["Raw API Response"] --> |"Parsed by"| Extractor["Extractor Class"]
    
    subgraph ExtractionMethods ["Extraction Methods"]
        direction TB
        SearchMethod["__search()"]
        HotMethod["__hot()"]
        HelperMethods["Helper Methods"]
    end
    
    Extractor --> ExtractionMethods
    ExtractionMethods --> |"Produces"| StructuredData["Structured Data"]
    
    StructuredData --> |"Used for"| Display["Display to User"]
    StructuredData --> |"Used for"| Download["Content Download"]
    StructuredData --> |"Used for"| Storage["Data Storage"]
```

Sources: [src/extract/extractor.py:43-89]()

The extraction process handles:

1. Parsing video/image metadata
2. Extracting user information
3. Formatting timestamps
4. Extracting engagement metrics (likes, comments, shares)
5. Processing URLs for content download

## Integration with Main Application

The search and hot content functionality is integrated into the main application through the `TikTok` class:

```mermaid
classDiagram
    class TikTok {
        +search_interactive()
        +_search_interactive_general()
        +_search_interactive_video()
        +_search_interactive_user()
        +_search_interactive_live()
        +hot_interactive()
    }
    
    class Search {
        +run()
        -_generate_params_general()
        -_generate_params_video()
        -_generate_params_user()
        -_generate_params_live()
    }
    
    class Hot {
        +run()
        -generate_params()
    }
    
    class Extractor {
        +run()
    }
    
    class SearchModels {
        BaseSearch
        GeneralSearch
        VideoSearch
        UserSearch
        LiveSearch
    }
    
    TikTok --> Search : uses
    TikTok --> Hot : uses
    TikTok --> Extractor : uses
    Search --> SearchModels : validates
```

Sources: [src/application/main_complete.py:1160-1315]()

## Examples of Use

### Example 1: Using Search in Terminal Mode

When users select "采集搜索结果数据(抖音)" from the main menu, the `search_interactive` method is called, which then presents the user with options for different search types. After selecting a search type, users can input search parameters, and the system fetches and processes the results.

### Example 2: Using Hot Content in Terminal Mode

When users select "采集抖音热榜数据(抖音)" from the main menu, the `hot_interactive` method is called, which fetches data from all hot boards, processes it, and displays the results to the user.

## Technical Notes

1. All search and hot content requests require proper authentication headers, including cookies and security tokens.
2. Rate limiting may apply to search and hot content API requests.
3. The search functionality only works with Douyin (Chinese version), not international TikTok.
4. Search results are paginated, with a default limit of 10 items per page.
5. Hot content data is time-sensitive and may change frequently.

Sources: [src/interface/search.py:190-213](), [src/interface/hot.py:74-107]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/search.py](src/interface/search.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/storage/csv.py](src/storage/csv.py)
- [src/storage/sqlite.py](src/storage/sqlite.py)
- [src/storage/text.py](src/storage/text.py)
- [src/storage/xlsx.py](src/storage/xlsx.py)
- [src/tools/error.py](src/tools/error.py)

</details>



This page documents the data management systems in TikTokDownloader, covering data persistence, caching, deduplication, and file organization strategies. The system implements multi-layered storage with deduplication logic, atomic file operations, and automatic metadata synchronization.

For information about how data is extracted from TikTok APIs, see [Data Extraction](#5.3). For configuration settings related to data storage, see [Configuration System](#2.2). For download execution details, see [Content Downloading](#6).

## Overview of Data Management Architecture

The data management system handles four primary functions:

1. **Record Management** (`RecordManager` class) - Stores metadata in CSV, XLSX, or SQLite formats
2. **Download Deduplication** (`recorder` module) - Tracks downloaded content IDs to prevent duplicates
3. **Cache Synchronization** (`Cache` class) - Manages nickname/mark mappings and file renaming
4. **File Organization** (`Downloader` methods) - Implements folder structures and naming conventions

**Data Management System Architecture**

```mermaid
flowchart TD
    Downloader["Downloader"] -->|"is_downloaded(id_)"| RecorderModule["recorder module"]
    Downloader -->|"storage_folder()"| FolderCreation["Folder creation"]
    Downloader -->|"generate_detail_name()"| NameGeneration["File naming"]
    Downloader -->|"deal_folder_path()"| PathHandling["cache + actual paths"]
    PathHandling -->|"temp file"| TempFolder["cache.joinpath()"]
    PathHandling -->|"final file"| ActualFolder["root.joinpath()"]
    
    Downloader -->|"save_data()"| RecordManager["RecordManager"]
    RecordManager -->|"run()"| LoggerFactory["Logger factory"]
    
    subgraph StorageBackends["Storage Backends"]
        LoggerFactory -->|"csv"| CSVLogger["CSVLogger"]
        LoggerFactory -->|"xlsx"| XLSXLogger["XLSXLogger"]
        LoggerFactory -->|"sql"| SQLLogger["SQLLogger"]
    end
    
    subgraph DatabaseTables["SQLite Tables"]
        RecorderModule -->|"has_id()"| DownloadRecordsTable["download_records"]
        CacheClass["Cache"] -->|"has_cache()"| CacheDataTable["cache_data"]
        SQLLogger -->|"_save()"| MetadataTables["DetailData.db, etc."]
    end
    
    CacheClass -->|"update_cache()"| FileRenaming["File/folder rename"]
    Downloader -->|"recorder.update_id()"| RecorderModule
    Downloader -->|"cache.update_cache()"| CacheClass
```

**Sources**: [src/storage/manager.py:618-640](), [src/manager/cache.py:14-54]()

## Deduplication System

The deduplication system uses the `recorder` module to maintain a SQLite `download_records` table, preventing duplicate downloads.

**Download Recorder Flow**

```mermaid
flowchart LR
    Downloader["Downloader"] -->|"is_downloaded(id_)"| RecorderQuery["recorder.has_id(id_)"]
    RecorderQuery -->|"SQL query"| DownloadRecordsTable["download_records table"]
    DownloadRecordsTable -->|"bool"| DedupeDecision{"Already downloaded?"}
    
    DedupeDecision -->|"False"| ExecuteDownload["Download file"]
    DedupeDecision -->|"True"| SkipDownload["Skip, log message"]
    
    ExecuteDownload -->|"Success"| UpdateRecord["recorder.update_id(id_)"]
    UpdateRecord -->|"INSERT"| DownloadRecordsTable
    
    ExecuteDownload -->|"Failure"| DeleteRecord["recorder.delete_id(id_)"]
    DeleteRecord -->|"DELETE"| DownloadRecordsTable
```

### Deduplication Methods

The `Downloader` class implements three deduplication checks:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `is_downloaded(id_)` | Queries `download_records` table | `await recorder.has_id(id_)` |
| `is_exists(path)` | Checks filesystem for file | `path.is_file()` |
| `is_skip(id_, path)` | Combines both checks | `is_downloaded() or is_exists()` |

### Image Gallery Deduplication

Image galleries (`download_image` method) check each image but skip the entire gallery on first match:

```
for index, img in enumerate(item["downloads"], start=1):
    if await self.is_downloaded(id_):
        skipped.add(id_)
        break  # Stop processing remaining images
    elif self.is_exists(path):
        skipped.add(id_)
        continue  # Check next image
```

### Video Deduplication

Videos (`download_video` method) use the combined check:

```
if await self.is_skip(id_, path):
    skipped.add(id_)
    return
```

**Sources**: Referenced from `src/downloader/download.py` deduplication logic

## File Organization

The file organization system uses the `Downloader` class with `Parameter` configuration to control folder structures and naming.

### Folder Structure by Content Type

The `storage_folder()` method generates folders based on content type:

| Mode | Folder Template | Example |
|------|-----------------|---------|
| `post` | `UID{id_}_{name}_发布作品` | `UID123456_张三_发布作品` |
| `favorite` | `UID{id_}_{name}_喜欢作品` | `UID123456_张三_喜欢作品` |
| `mix` | `MID{id_}_{name}_合集作品` | `MID789_合集名_合集作品` |
| `collection` | `UID{id_}_{name}_收藏作品` | `UID123456_张三_收藏作品` |
| `collects` | `CID{id_}_{name}_收藏夹作品` | `CID999_收藏夹_收藏夹作品` |
| `detail` | `parameter.folder_name` | `Download` |

**Sources**: Referenced from `src/downloader/download.py` folder generation logic

### File Naming Process

**File Name Generation Flow**

```mermaid
flowchart LR
    ItemData["item: dict"] -->|"extract"| NameFormatFields["parameter.name_format"]
    NameFormatFields -->|"fields list"| ExtractValues["Extract field values"]
    ExtractValues -->|"join"| SplitChar["parameter.split"]
    SplitChar -->|"filter"| FilterName["cleaner.filter_name()"]
    FilterName -->|"truncate"| TruncateStr["beautify_string()"]
    TruncateStr -->|"return"| FinalFilename["filename string"]
```

The `generate_detail_name()` method:
1. Extracts fields specified in `parameter.name_format` (e.g., `["id", "desc", "create_time", "nickname"]`)
2. Joins values with `parameter.split` (default: `"_"`)
3. Filters invalid characters via `cleaner.filter_name()`
4. Truncates to maximum length via `beautify_string()`

**Sources**: Referenced from `src/downloader/download.py` naming logic

### Folder Mode Configuration

The `parameter.folder_mode` flag controls work organization:

- `folder_mode=False`: Files stored directly in root folder
- `folder_mode=True`: Each work gets a subfolder matching the filename

Implementation:
```
def create_detail_folder(root: Path, name: str, folder_mode=False) -> Path:
    return root.joinpath(name) if folder_mode else root
```

**Sources**: Referenced from `src/downloader/download.py` folder creation logic

### Two-Stage Download Process

**Atomic Download Flow**

```mermaid
sequenceDiagram
    participant D as "Downloader"
    participant T as "cache_folder"
    participant F as "actual_folder"
    
    D->>D: "deal_folder_path(root, name)"
    D->>T: "cache_path = cache.joinpath(name)"
    D->>F: "actual_path = root.joinpath(name)"
    
    D->>T: "Download file to cache_path"
    
    alt "Integrity check passes"
        D->>D: "save_file(cache_path, actual_path)"
        D->>F: "shutil.move(cache_path, actual_path)"
        D->>D: "recorder.update_id(id_)"
    else "Integrity check fails"
        D->>T: "cache_path.unlink()"
        D->>D: "recorder.delete_id(id_)"
    end
```

The two-stage process:
1. `deal_folder_path()` creates both cache and actual paths
2. Files download to temporary `cache` folder
3. Integrity verification occurs on cached file
4. `save_file()` moves file to actual location
5. `recorder.update_id()` marks download complete

**Sources**: Referenced from `src/downloader/download.py` download flow

## Record Management System

The `RecordManager` class defines metadata schemas and instantiates storage loggers based on the `storage_format` configuration parameter.

### Metadata Schemas

`RecordManager` defines schemas for eight data types stored in SQLite:

| Schema | Field Count | Database File | Primary Key |
|--------|-------------|---------------|-------------|
| `detail` | 30 | DetailData.db | `id` |
| `comment` | 17 | CommentData.db | `cid` |
| `user` | 26 | UserData.db | `sec_uid` |
| `mix` | 30 (reuses detail) | MixData.db | `id` |
| `search_general` | 30 (reuses detail) | SearchData.db | `id` |
| `search_user` | 12 | SearchData.db | `sec_uid` |
| `search_live` | 10 | SearchData.db | `web_rid` |
| `hot` | 8 | BoardData.db | `sentence_id` |

**Sources**: [src/storage/manager.py:20-609]()

### Detail Schema (30 Fields)

**DetailData.db Schema**

```mermaid
classDiagram
    class DetailSchema {
        +TEXT type
        +TEXT collection_time
        +TEXT uid
        +TEXT sec_uid
        +TEXT unique_id
        +TEXT id
        +TEXT desc
        +TEXT text_extra
        +TEXT duration
        +INTEGER height
        +INTEGER width
        +TEXT share_url
        +TEXT create_time
        +TEXT uri
        +TEXT nickname
        +INTEGER user_age
        +TEXT signature
        +TEXT downloads
        +TEXT music_author
        +TEXT music_title
        +TEXT music_url
        +TEXT static_cover
        +TEXT dynamic_cover
        +TEXT tag
        +INTEGER digg_count
        +INTEGER comment_count
        +INTEGER collect_count
        +INTEGER share_count
        +INTEGER play_count
        +TEXT extra
    }
```

The detail schema stores work metadata including author info, statistics, media URLs, and music data.

**Sources**: [src/storage/manager.py:20-173]()

### Comment Schema (17 Fields)

| Field | SQL Type | Description |
|-------|----------|-------------|
| `collection_time` | TEXT | Data collection timestamp |
| `cid` | TEXT | Comment ID (PRIMARY KEY) |
| `create_time` | TEXT | Comment creation timestamp |
| `uid` | TEXT | Commenter user ID |
| `sec_uid` | TEXT | Commenter secure user ID |
| `nickname` | TEXT | Commenter nickname |
| `signature` | TEXT | Commenter signature |
| `user_age` | INTEGER | Commenter age |
| `ip_label` | TEXT | IP geolocation label |
| `text` | TEXT | Comment text content |
| `sticker` | TEXT | Sticker/emoji URL |
| `image` | TEXT | Comment image URL |
| `digg_count` | INTEGER | Like count |
| `reply_comment_total` | INTEGER | Total reply count |
| `reply_id` | TEXT | Parent comment ID |
| `reply_to_reply_id` | TEXT | Target comment ID (nested replies) |

**Sources**: [src/storage/manager.py:174-257]()

### RecordManager Factory Pattern

**RecordManager.run() Workflow**

```mermaid
flowchart TD
    RunMethod["RecordManager.run()"] -->|"input"| InputParams["parameter, folder, type_, blank"]
    InputParams -->|"lookup"| LoggerParamsDict["LoggerParams[type_]"]
    LoggerParamsDict -->|"returns"| SchemaData["SimpleNamespace:<br/>db_name, title_line,<br/>title_type, field_keys"]
    
    InputParams -->|"check"| BlankCheck{"blank == True?"}
    BlankCheck -->|"Yes"| NoOpLogger["BaseTextLogger()"]
    BlankCheck -->|"No"| FormatCheck{"parameter.storage_format"}
    
    FormatCheck -->|"'csv'"| CSVLoggerCreate["CSVLogger()"]
    FormatCheck -->|"'xlsx'"| XLSXLoggerCreate["XLSXLogger()"]
    FormatCheck -->|"'sql'"| SQLLoggerCreate["SQLLogger()"]
    FormatCheck -->|"other"| NoOpLogger
    
    RunMethod -->|"return"| OutputTuple["(root: Path, params: SimpleNamespace, logger: BaseTextLogger)"]
```

The `run()` method returns a tuple containing:
- `root`: Storage root directory path
- `params`: Schema definition from `LoggerParams` dict
- `logger`: Instantiated logger instance

**Sources**: [src/storage/manager.py:618-640]()

## Storage Format Implementations

Three storage formats are implemented via a logger hierarchy inheriting from `BaseTextLogger`.

### Logger Class Hierarchy

**Storage Logger Class Structure**

```mermaid
classDiagram
    BaseTextLogger <|-- CSVLogger
    BaseTextLogger <|-- XLSXLogger
    BaseSQLLogger <|-- SQLLogger
    
    class BaseTextLogger {
        +field_keys: list
        +__aenter__() async
        +__aexit__() async
        +save(data) async
        +_save(data) async
        +_rename(root, type_, old, new_) classmethod
        +__rename_file(old_file, new_file) staticmethod
    }
    
    class CSVLogger {
        +file: TextIOWrapper
        +writer: csv.writer
        +path: Path
        +encode: str
        +__aenter__() async
        +__aexit__() async
        +title() async
        +_save(data) async
    }
    
    class XLSXLogger {
        +book: Workbook
        +sheet: Worksheet
        +path: Path
        +__aenter__() async
        +__aexit__() async
        +title()
        +_save(data) async
    }
    
    class BaseSQLLogger {
        +CHECK_SQL: str
        +UPDATE_SQL: str
        +SHEET_NAME: Pattern
    }
    
    class SQLLogger {
        +db: aiosqlite.Connection
        +cursor: aiosqlite.Cursor
        +name: tuple
        +path: Path
        +__aenter__() async
        +__aexit__() async
        +create() async
        +_save(data) async
        +update_sheet() async
    }
```

**Sources**: [src/storage/text.py:23-61](), [src/storage/csv.py:15-57](), [src/storage/xlsx.py:16-64](), [src/storage/sqlite.py:17-111]()

### CSVLogger Implementation

`CSVLogger` writes CSV files with platform-specific encoding for Excel compatibility.

**Encoding Selection**
- Windows: `UTF-8-SIG` (BOM for Excel)
- Unix/Mac: `UTF-8`

```
encode = "UTF-8-SIG" if system() == "Windows" else "UTF-8"
```

**Implementation Details**
- Opens file in append mode: `self.path.open("a", encoding=self.encode, newline="")`
- Uses Python `csv.writer` module
- Checks file size to write header: `if getsize(self.path) == 0`
- `_save()` method calls `self.writer.writerow(data)`

**Sources**: [src/storage/csv.py:15-57]()

### XLSXLogger Implementation

`XLSXLogger` uses `openpyxl` library for Excel workbook management.

**XLSXLogger Lifecycle**

```mermaid
flowchart LR
    AEnter["__aenter__()"] -->|"check"| PathExists{"path.exists()?"}
    PathExists -->|"Yes"| LoadWorkbook["openpyxl.load_workbook()"]
    PathExists -->|"No"| CreateWorkbook["openpyxl.Workbook()"]
    
    LoadWorkbook -->|"get"| ActiveSheet["book.active"]
    CreateWorkbook -->|"get"| ActiveSheet
    ActiveSheet -->|"check A1"| TitleCheck{"A1.value exists?"}
    TitleCheck -->|"No"| WriteTitle["Write title_line to row 1"]
    
    SaveMethod["_save(data)"] -->|"call"| AppendRow["sheet.append(data)"]
    
    AExit["__aexit__()"] -->|"call"| SaveWorkbook["book.save(path)"]
    SaveWorkbook -->|"call"| CloseWorkbook["book.close()"]
```

**Error Handling**

`_save()` catches `IllegalCharacterError` from `openpyxl` when data contains invalid XML characters:
```
except IllegalCharacterError as e:
    self.console.warning("数据包含非法字符，保存数据失败：{error}")
```

**Sources**: [src/storage/xlsx.py:16-64]()

### SQLLogger Implementation

`SQLLogger` manages SQLite tables with `aiosqlite` for async operations.

**Table Creation**

The `create()` method generates CREATE TABLE SQL from schema:
```
CREATE TABLE IF NOT EXISTS {self.name} (
    {', '.join(f'{column} {type}' for column, type in zip(title_line, title_type))}
);
```

**Data Insertion**

`_save()` uses `REPLACE INTO` for upsert behavior:
```
insert_sql = f"REPLACE INTO {self.name} ({', '.join(title_line)}) VALUES ({', '.join(['?' for _ in title_line])});"
await self.cursor.execute(insert_sql, data)
await self.db.commit()
```

**Table Renaming**

`update_sheet()` handles renaming tables when `mark` changes:
1. Parses `self.name` tuple: `(old_sheet, new_sheet)`
2. Checks if old table exists: `SELECT count(*) FROM sqlite_master WHERE type='table' AND name=?`
3. Executes rename: `ALTER TABLE {old_sheet} RENAME TO {new_sheet}`
4. Sanitizes names via `SHEET_NAME` regex pattern

**Sources**: [src/storage/sqlite.py:17-111]()

### Storage Format Selection

`RecordManager` uses `DataLogger` dict to map format strings:

```python
DataLogger = {
    "csv": CSVLogger,
    "xlsx": XLSXLogger,
    "sql": SQLLogger,
}
```

When `blank=True`, returns `BaseTextLogger` (no-op logger that skips writing).

**Sources**: [src/storage/manager.py:611-616]()

### Type Conversion Decorator

`@convert_to_string` in `BaseTextLogger` normalizes data types for text-based formats:

```python
def convert_to_string(function):
    async def _convert_to_string(self, data, *args, **kwargs):
        for index, value in enumerate(data):
            if isinstance(value, (int, float)):
                data[index] = str(value)
            elif isinstance(value, list):
                data[index] = " ".join(value)
        return await function(self, data, *args, **kwargs)
    return _convert_to_string
```

Conversions:
- `int`/`float` → `str`
- `list` → space-separated `str`
- Other types unchanged

**Sources**: [src/storage/text.py:11-20]()

## Caching System

The `Cache` class manages nickname/mark mappings in the `cache_data` SQLite table, renaming files and folders when metadata changes.

### Cache Database Schema

The `cache_data` table in `TikTokDownloader.db`:

| Column | SQL Type | Purpose |
|--------|----------|---------|
| `id` | TEXT PRIMARY KEY | Content ID (user_id, mix_id, collect_id) |
| `name` | TEXT | Creator nickname or collection name |
| `mark` | TEXT | User-defined mark or fallback name |

**Sources**: Referenced from database schema in `src/manager/database.py`

### Cache Operations Flow

**Cache Update Process**

```mermaid
flowchart TD
    UpdateCache["update_cache()"] -->|"call"| HasCache["has_cache(id_)"]
    HasCache -->|"query"| Database["database.read_mapping_data()"]
    Database -->|"returns"| CacheDict["dict or None"]
    
    CacheDict -->|"if exists"| CheckFile["__check_file()"]
    CheckFile -->|"mark changed"| RenameFolder["__rename_folder()"]
    RenameFolder -->|"Path.rename()"| NewFolderPath["UID{id_}_{new_mark}_suffix"]
    
    CheckFile -->|"mark changed<br/>and self.mark"| ScanFiles1["__scan_file(key='mark')"]
    CheckFile -->|"name changed<br/>and self.name"| ScanFiles2["__scan_file(key='name')"]
    
    ScanFiles1 -->|"solo_mode"| RenameWorksFolder["__rename_works_folder()"]
    ScanFiles1 -->|"all modes"| BatchRename["__batch_rename()"]
    ScanFiles2 -->|"all modes"| BatchRename
    
    BatchRename -->|"call"| RenameFile["__rename_file()"]
    RenameFile -->|"str.replace()"| NewFilename["old_name.replace(old, new)"]
    
    UpdateCache -->|"always"| UpdateDB["database.update_mapping_data()"]
```

**Sources**: [src/manager/cache.py:29-98]()

### Cache Initialization

The `Cache` class constructor accepts flags controlling rename behavior:

```
def __init__(self, parameter, database, mark: bool, name: bool):
    self.mark = mark
    self.name = name
```

Configuration:
- `mark=True`: Rename when `mark` field changes
- `name=True`: Rename when `name` field changes
- Both `False`: Only update database, skip file operations

**Sources**: [src/manager/cache.py:14-27]()

### Rename Operations

The cache system performs three levels of renaming:

**1. Root Folder Rename** (`__rename_folder()`)

Changes root folder when `mark` changes:
```
Old: UID123456_旧备注_发布作品
New: UID123456_新备注_发布作品
```
Implementation: `old_folder.rename(new_folder)`

**2. Works Folder Rename** (`__rename_works_folder()`)

When `folder_mode=True`, renames individual work subfolders:
```
Old: UID123456_新备注_发布作品/7123456_旧昵称_2024-01-01
New: UID123456_新备注_发布作品/7123456_新昵称_2024-01-01
```
Triggered by `__scan_file()` in `solo_mode`

**3. File Rename** (`__rename_file()`)

Updates filenames containing old name/mark:
```
Old: 7123456_作品描述_2024-01-01_旧昵称.mp4
New: 7123456_作品描述_2024-01-01_新昵称.mp4
```
Uses `str.replace()`: `old_file.name.replace(keywords, new_value, 1)`

**Sources**: [src/manager/cache.py:100-211]()

### Retry Mechanism

Rename operations use `@Retry.retry_limited` decorator to handle transient errors:

```
@Retry.retry_limited
def __rename(self, old_: Path, new_: Path, type_="文件") -> bool:
    try:
        old_.rename(new_)
        return True
    except PermissionError:
        return False  # Retry
    except FileExistsError:
        return False  # Skip
    except OSError:
        return True   # Do not retry
```

**Exception Handling**
- `PermissionError`: File locked, return `False` to trigger retry
- `FileExistsError`: Duplicate name exists, return `False` to skip
- `OSError`: Unexpected error, return `True` to stop retrying

**Sources**: [src/manager/cache.py:213-243]()


## Error Handling

TikTokDownloader includes specialized error handling for data management operations:

- `TikTokDownloaderError` - Base exception class for all project errors
- `CacheError` - Specific exception for cache-related issues

The caching system includes retry mechanisms for operations that might fail due to temporary issues like file locks:

- `PrivateRetry.retry_limited` decorator for operations with limited retries
- `PrivateRetry.retry_infinite` decorator for operations that should keep retrying indefinitely

Sources: [src/tools/error.py:4-22](), [src/manager/cache.py:213-243](), [src/storage/text.py:53-61]()

## Integration with Core System

The data management system integrates closely with the TikTok core system, providing both storage and retrieval capabilities for downloaded content metadata.

```mermaid
flowchart TD
    Parameter[Parameter Class] -->|Configures| RecordManager[RecordManager]
    Parameter -->|Configures| Cache[Cache System]
    
    TikTok[TikTok Core] -->|Initializes| RecordManager
    TikTok -->|Initializes| Cache
    
    RecordManager -->|Creates| CSVLogger
    RecordManager -->|Creates| XLSXLogger
    RecordManager -->|Creates| SQLLogger
    
    TikTok -->|Saves Detail Data| LoggerDetail[Detail Logger]
    TikTok -->|Saves Comment Data| LoggerComment[Comment Logger]
    TikTok -->|Saves User Data| LoggerUser[User Logger]
    
    LoggerDetail -->|Writes| StorageSystem[(Storage System)]
    LoggerComment -->|Writes| StorageSystem
    LoggerUser -->|Writes| StorageSystem
    
    TikTok -->|Checks/Updates| Cache
    Cache -->|Manages| FileSystem[(File System)]
    Cache -->|Queries/Updates| Database[(Database)]
```

Sources: [src/storage/manager.py:615-630](), [src/manager/cache.py:14-29]()

This comprehensive data management system ensures that TikTokDownloader can efficiently store, track, and update metadata for all downloaded content, providing users with reliable record-keeping and preventing duplicate downloads.

---

# Page: Storage Formats

# Storage Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/storage/csv.py](src/storage/csv.py)
- [src/storage/sqlite.py](src/storage/sqlite.py)
- [src/storage/text.py](src/storage/text.py)
- [src/storage/xlsx.py](src/storage/xlsx.py)

</details>



## Purpose and Scope

This page documents the three storage backends available in DouK-Downloader for persisting metadata: CSV, XLSX, and SQLite. These formats store information about downloaded content including titles, descriptions, statistics, timestamps, and other metadata extracted from platform APIs. For information about file organization and naming conventions for downloaded media files, see [File Organization](#7.4). For the complete database schema and data models, see [Database Schema](#7.3) and [Data Models](#7.5).

**Sources:** [README.md:41](), [README_EN.md:42]()

---

## Storage Format Architecture

The storage system implements a factory pattern where `RecordManager` instantiates the appropriate logger based on the `storage_format` configuration parameter. All three backends share common interfaces through abstract base classes, enabling polymorphic usage throughout the application.

```mermaid
classDiagram
    class RecordManager {
        +create_logger(format) Logger
    }
    
    class BaseTextLogger {
        +field_keys tuple
        +save(data) async
        +_save(data) async
        +_rename(root, type, old, new) str
        +__rename_file(old_file, new_file) bool
    }
    
    class BaseSQLLogger {
        +field_keys tuple
        +save(data) async
        +_save(data) async
        +update_sheet() async
        +SHEET_NAME Pattern
        +UPDATE_SQL str
        +CHECK_SQL str
    }
    
    class CSVLogger {
        -file File
        -writer CSVWriter
        -path Path
        -title_line tuple
        +title() async
        +_save(data) async
    }
    
    class XLSXLogger {
        -book Workbook
        -sheet Worksheet
        -path Path
        -title_line tuple
        +title()
        +_save(data) async
    }
    
    class SQLLogger {
        -db Connection
        -cursor Cursor
        -name tuple
        -path Path
        -title_line tuple
        -title_type tuple
        +create() async
        +_save(data) async
        +update_sheet() async
    }
    
    RecordManager --> CSVLogger : creates
    RecordManager --> XLSXLogger : creates
    RecordManager --> SQLLogger : creates
    
    BaseTextLogger <|-- CSVLogger : inherits
    BaseTextLogger <|-- XLSXLogger : inherits
    BaseSQLLogger <|-- SQLLogger : inherits
```

**Sources:** [src/storage/csv.py:15-57](), [src/storage/xlsx.py:16-64](), [src/storage/sqlite.py:17-111](), [src/storage/text.py:23-62]()

---

## CSV Format

### Implementation

`CSVLogger` provides comma-separated value storage using Python's built-in `csv` module. It implements platform-specific encoding to ensure compatibility with Excel and other spreadsheet applications.

```mermaid
graph TB
    subgraph "CSVLogger Lifecycle"
        INIT["CSVLogger.__init__<br/>Initialize file path<br/>Set encoding based on OS"]
        ENTER["__aenter__<br/>Open file in append mode<br/>Create csv.writer"]
        TITLE["title()<br/>Write header row<br/>if file is empty"]
        SAVE["save(data)<br/>Convert to strings<br/>Write row"]
        EXIT["__aexit__<br/>Close file"]
    end
    
    INIT --> ENTER
    ENTER --> TITLE
    TITLE --> SAVE
    SAVE --> SAVE
    SAVE --> EXIT
```

**Key Features:**

| Feature | Implementation |
|---------|---------------|
| Encoding | UTF-8-SIG (Windows) / UTF-8 (other platforms) |
| File Mode | Append (`"a"`) |
| Header Row | Written only if file is empty (size == 0) |
| Data Conversion | Automatic via `@convert_to_string` decorator |
| File Naming | Handled by `BaseTextLogger._rename()` |

**Sources:** [src/storage/csv.py:15-57]()

### Platform-Specific Encoding

The encoding selection ensures Excel on Windows correctly interprets UTF-8 characters:

[src/storage/csv.py:19]()
```python
encode = "UTF-8-SIG" if system() == "Windows" else "UTF-8"
```

The UTF-8-SIG variant includes a Byte Order Mark (BOM) that signals to Excel that the file is UTF-8 encoded, preventing garbled characters in non-ASCII text.

**Sources:** [src/storage/csv.py:19]()

### File Operations

The CSV logger uses append mode to support incremental data collection without rewriting existing records:

[src/storage/csv.py:42]()
```python
self.file = self.path.open("a", encoding=self.encode, newline="")
```

Title row detection uses file size to determine if headers are needed:

[src/storage/csv.py:50-53]()

**Sources:** [src/storage/csv.py:42-53]()

---

## XLSX Format

### Implementation

`XLSXLogger` provides Excel workbook storage using the `openpyxl` library, offering richer formatting capabilities and better integration with Microsoft Office tools.

```mermaid
graph TB
    subgraph "XLSXLogger Lifecycle"
        INIT["XLSXLogger.__init__<br/>Initialize file path"]
        ENTER["__aenter__<br/>Load existing workbook<br/>or create new Workbook"]
        SHEET["Get active sheet"]
        TITLE["title()<br/>Write header to row 1<br/>if A1 is empty"]
        SAVE["save(data)<br/>Convert to strings<br/>Append row"]
        ILLEGAL["Handle IllegalCharacterError<br/>Log warning"]
        EXIT["__aexit__<br/>Save workbook<br/>Close workbook"]
    end
    
    INIT --> ENTER
    ENTER --> SHEET
    SHEET --> TITLE
    TITLE --> SAVE
    SAVE --> SAVE
    SAVE -.-> ILLEGAL
    SAVE --> EXIT
```

**Key Features:**

| Feature | Implementation |
|---------|---------------|
| Library | openpyxl 3.x |
| File Mode | Load existing or create new |
| Header Row | Written to row 1 if cell A1 is empty |
| Data Conversion | Automatic via `@convert_to_string` decorator |
| Error Handling | Catches `IllegalCharacterError` for invalid control characters |

**Sources:** [src/storage/xlsx.py:16-64]()

### Workbook Management

The XLSX logger loads existing workbooks to support appending data across multiple program runs:

[src/storage/xlsx.py:42-43]()
```python
self.book = load_workbook(self.path) if self.path.exists() else Workbook()
self.sheet = self.book.active
```

This approach preserves existing data and formatting while allowing new records to be added.

**Sources:** [src/storage/xlsx.py:42-43]()

### Error Handling

Excel files have restrictions on characters that can be stored in cells. The logger gracefully handles attempts to write illegal control characters:

[src/storage/xlsx.py:57-63]()
```python
try:
    self.sheet.append(data)
except IllegalCharacterError as e:
    self.console.warning(
        _("数据包含非法字符,保存数据失败:{error}").format(error=e)
    )
```

This prevents crashes while alerting users to problematic data that needs sanitization.

**Sources:** [src/storage/xlsx.py:57-63]()

---

## SQLite Format

### Implementation

`SQLLogger` provides relational database storage using SQLite with async operations via `aiosqlite`. This format offers the most flexibility for querying and analyzing collected data.

```mermaid
graph TB
    subgraph "SQLLogger Lifecycle"
        INIT["SQLLogger.__init__<br/>Initialize DB path<br/>Table name tuple"]
        ENTER["__aenter__<br/>Connect to database<br/>Create cursor"]
        UPDATE["update_sheet()<br/>Check for old table name<br/>Rename if needed"]
        CREATE["create()<br/>CREATE TABLE IF NOT EXISTS<br/>with title_line and title_type"]
        SAVE["save(data)<br/>REPLACE INTO statement<br/>Upsert by primary key"]
        EXIT["__aexit__<br/>Close connection"]
    end
    
    INIT --> ENTER
    ENTER --> UPDATE
    UPDATE --> CREATE
    CREATE --> SAVE
    SAVE --> SAVE
    SAVE --> EXIT
```

**Key Features:**

| Feature | Implementation |
|---------|---------------|
| Library | aiosqlite (async wrapper for sqlite3) |
| Connection | Async context manager |
| Table Creation | `CREATE TABLE IF NOT EXISTS` |
| Data Operation | `REPLACE INTO` (upsert) |
| Schema Migration | Automatic table renaming |
| Name Sanitization | Regex-based cleanup of table names |

**Sources:** [src/storage/sqlite.py:17-111]()

### Table Management

The SQLite logger creates tables dynamically based on the field definitions passed during initialization:

[src/storage/sqlite.py:52-57]()
```python
create_sql = f"""CREATE TABLE IF NOT EXISTS {self.name} ({
    ", ".join([f"{i} {j}" for i, j in zip(self.title_line, self.title_type)])
});"""
await self.cursor.execute(create_sql)
await self.db.commit()
```

This generates SQL like:
```sql
CREATE TABLE IF NOT EXISTS Download_AccountName (
    id TEXT PRIMARY KEY,
    title TEXT,
    create_time INTEGER,
    ...
);
```

**Sources:** [src/storage/sqlite.py:52-57]()

### Upsert Operations

The logger uses SQLite's `REPLACE INTO` statement to implement upsert behavior, allowing records to be updated if they already exist:

[src/storage/sqlite.py:59-64]()
```python
insert_sql = f"""REPLACE INTO {self.name} ({
    ", ".join(self.title_line)
}) VALUES ({", ".join(["?" for _ in self.title_line])});"""
await self.cursor.execute(insert_sql, data)
await self.db.commit()
```

This enables incremental downloads where existing records are updated with fresh statistics while new records are inserted.

**Sources:** [src/storage/sqlite.py:59-64]()

### Table Name Migration

When account nicknames or custom marks change, the logger automatically renames tables to maintain consistency:

[src/storage/sqlite.py:66-96]()

The migration process:
1. Cleans old and new table names using `SHEET_NAME` regex pattern
2. Checks if old table exists using `CHECK_SQL`
3. Executes `UPDATE_SQL` to rename table
4. Handles `OperationalError` exceptions gracefully

**Sources:** [src/storage/sqlite.py:66-96]()

### Name Sanitization

Table names are sanitized to remove characters invalid in SQLite identifiers:

[src/storage/sqlite.py:106-110]()
```python
def __clean_characters(self, text: str | None) -> str | None:
    if isinstance(text, str):
        text = self.SHEET_NAME.sub("_", text)
        text = sub(r"_+", "_", text)
    return text
```

This replaces problematic characters with underscores and collapses consecutive underscores.

**Sources:** [src/storage/sqlite.py:106-110]()

---

## Base Classes

### BaseTextLogger

`BaseTextLogger` provides common functionality for file-based storage formats (CSV and XLSX):

```mermaid
graph LR
    subgraph "BaseTextLogger Responsibilities"
        CONVERT["@convert_to_string<br/>Decorator"]
        SAVE["save(data)<br/>Entry point"]
        RENAME["_rename()<br/>Handle mark updates"]
        RETRY["__rename_file()<br/>Retry logic"]
    end
    
    CONVERT --> SAVE
    SAVE --> RENAME
    RENAME --> RETRY
```

**Data Conversion:**

The `@convert_to_string` decorator transforms all data into string format suitable for text-based storage:

[src/storage/text.py:11-20]()
```python
async def _convert_to_string(self, data: Union["Iterable", list], *args, **kwargs):
    for index, value in enumerate(data):
        if isinstance(value, (int, float)):
            data[index] = str(value)
        elif isinstance(value, list):
            data[index] = " ".join(value)
    return await function(self, data, *args, **kwargs)
```

This ensures numeric values and list fields are properly serialized.

**Sources:** [src/storage/text.py:11-20]()

### File Renaming

When account nicknames or mix marks are updated, files are renamed to maintain consistency:

[src/storage/text.py:42-50]()

The process:
1. Splits the new name by underscore to extract mark component
2. Compares with old mark to determine if rename is needed
3. Constructs old and new file paths
4. Calls `__rename_file()` with retry logic

**Sources:** [src/storage/text.py:42-50]()

### Retry Mechanism

File rename operations use infinite retry with exponential backoff to handle temporary file locks:

[src/storage/text.py:52-61]()
```python
@staticmethod
@Retry.retry_infinite
def __rename_file(old_file: Path, new_file: Path) -> bool:
    if old_file.exists() and not new_file.exists():
        try:
            old_file.rename(new_file)
            return True
        except PermissionError:
            return False
    return True
```

The `@Retry.retry_infinite` decorator handles `PermissionError` exceptions that occur when files are locked by other processes.

**Sources:** [src/storage/text.py:52-61]()

---

## Configuration and Selection

### Storage Format Parameter

The `storage_format` parameter in `settings.json` determines which backend is used:

| Format Value | Logger Class | File Extension |
|--------------|-------------|----------------|
| `"csv"` | `CSVLogger` | `.csv` |
| `"xlsx"` | `XLSXLogger` | `.xlsx` |
| `"sqlite"` | `SQLLogger` | `.db` |

Multiple formats can be specified as a list to enable parallel export to multiple backends simultaneously.

**Sources:** [README.md:41]()

### Common Parameters

All loggers receive the same initialization parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `root` | `Path` | Root directory for storage files |
| `title_line` | `tuple` | Column/field names |
| `field_keys` | `tuple` | Keys to extract from data dictionaries |
| `old` | `str` | Previous account/mix mark for migration |
| `name` | `str` | Base filename (usually `"Download"`) |

For SQLite only:
- `title_type`: SQL data types for each column (e.g., `"TEXT"`, `"INTEGER"`)
- `db_name`: Database filename

**Sources:** [src/storage/csv.py:21-31](), [src/storage/xlsx.py:21-31](), [src/storage/sqlite.py:20-40]()

---

## Usage Patterns

### Async Context Manager

All loggers implement the async context manager protocol for safe resource management:

```python
async with CSVLogger(root, title_line, field_keys, console) as logger:
    await logger.save(data_row)
```

This pattern ensures:
- Files are properly opened/closed
- Database connections are managed
- Resources are released even if exceptions occur

**Sources:** [src/storage/csv.py:41-48](), [src/storage/xlsx.py:41-49](), [src/storage/sqlite.py:42-50]()

### Data Flow

```mermaid
sequenceDiagram
    participant Extractor
    participant RecordManager
    participant Logger
    participant Storage
    
    Extractor->>RecordManager: create_logger(format)
    RecordManager->>Logger: __init__(root, title_line, field_keys)
    
    Extractor->>Logger: async with logger
    Logger->>Storage: Open file/DB connection
    Logger->>Storage: Write title row (if needed)
    
    loop For each data item
        Extractor->>Logger: save(data)
        Logger->>Logger: convert_to_string
        Logger->>Storage: Write/Insert record
    end
    
    Logger->>Storage: Close file/DB connection
```

**Sources:** [src/storage/csv.py:41-57](), [src/storage/xlsx.py:41-64](), [src/storage/sqlite.py:42-64]()

---

## Comparison Matrix

| Feature | CSV | XLSX | SQLite |
|---------|-----|------|--------|
| **File Size** | Smallest | Medium | Largest |
| **Read Performance** | Fast | Slow | Fast with indexes |
| **Query Capability** | Limited | Limited | Full SQL support |
| **Concurrent Access** | File locking issues | File locking issues | Better (WAL mode) |
| **Excel Compatibility** | Good | Native | Requires import |
| **Character Support** | Full UTF-8 | Restricted (no control chars) | Full |
| **Migration Support** | File rename | File rename | Table rename |
| **Atomic Operations** | Row-level | Row-level | Transaction-based |
| **Schema Changes** | N/A (schemaless) | N/A (schemaless) | Requires ALTER TABLE |

**Sources:** [src/storage/csv.py:1-57](), [src/storage/xlsx.py:1-64](), [src/storage/sqlite.py:1-111]()

---

# Page: Caching System

# Caching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/search.py](src/interface/search.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/tools/error.py](src/tools/error.py)

</details>



## Purpose and Scope

The Caching System manages metadata mappings and ensures file system synchronization when source data changes. It maintains a database-backed cache of ID-to-nickname and ID-to-mark associations, enabling deduplication of downloads and automatic renaming of files/folders when content creators update their profiles or collection names. This system prevents redundant downloads by tracking previously acquired content and maintains consistency between stored files and current platform metadata.

For information about the database schema used by the cache, see [Database Schema](#7.3). For details on how the cache integrates with the download workflow, see [Download Management](#6.1). For storage format configuration, see [Storage Formats](#7.1).

---

## Architecture Overview

The caching system consists of three primary components: a cache manager that coordinates operations, a database layer that persists mappings, and a file system synchronizer that renames files/folders when metadata changes.

**High-Level Component Diagram**

```mermaid
graph TB
    subgraph "Cache Manager"
        Cache["Cache Class<br/>src/manager/cache.py"]
        UpdateCache["update_cache()<br/>Primary Entry Point"]
        HasCache["has_cache()<br/>Cache Lookup"]
    end
    
    subgraph "Database Layer"
        DatabaseRead["read_mapping_data()<br/>Retrieve Cache Entry"]
        DatabaseWrite["update_mapping_data()<br/>Persist Mapping"]
        CacheTable["cache_data Table<br/>id, name, mark"]
    end
    
    subgraph "File System Operations"
        CheckFile["__check_file()<br/>Detect Changes"]
        RenameFolder["__rename_folder()<br/>Update Folder Names"]
        ScanFile["__scan_file()<br/>Find Files to Rename"]
        BatchRename["__batch_rename()<br/>Process Multiple Files"]
        RenameFile["__rename_file()<br/>Individual File Rename"]
        RenameCore["__rename()<br/>Atomic Rename with Retry"]
    end
    
    subgraph "External Dependencies"
        ParameterObj["Parameter Object<br/>Config + Logger"]
        DatabaseObj["Database Object<br/>SQLite Interface"]
        FileSystem["File System<br/>Pathlib Operations"]
    end
    
    ParameterObj --> Cache
    DatabaseObj --> Cache
    
    UpdateCache --> HasCache
    HasCache --> DatabaseRead
    DatabaseRead --> CacheTable
    
    UpdateCache --> CheckFile
    CheckFile --> RenameFolder
    CheckFile --> ScanFile
    
    ScanFile --> BatchRename
    BatchRename --> RenameFile
    RenameFolder --> RenameCore
    RenameFile --> RenameCore
    
    RenameCore --> FileSystem
    
    UpdateCache --> DatabaseWrite
    DatabaseWrite --> CacheTable
```

**Sources**: [src/manager/cache.py:1-244]()

---

## Cache Class Structure

The `Cache` class is instantiated with configuration parameters that control its behavior and file system operations.

### Initialization Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `parameter` | `Parameter` | Provides console, logger, and root directory path |
| `database` | `Database` | SQLite database interface for cache persistence |
| `mark` | `bool` | Enable/disable mark-based renaming (collections, mixes) |
| `name` | `bool` | Enable/disable name-based renaming (account nicknames) |

The `mark` and `name` flags control which metadata fields trigger file renaming. When disabled, changes to those fields do not cause file system updates.

**Initialization Code**

```mermaid
graph LR
    Init["Cache.__init__()"] --> AssignConsole["self.console = parameter.console"]
    Init --> AssignLogger["self.log = parameter.logger"]
    Init --> AssignDatabase["self.database = database"]
    Init --> AssignRoot["self.root = parameter.root"]
    Init --> AssignMark["self.mark = mark"]
    Init --> AssignName["self.name = name"]
```

**Sources**: [src/manager/cache.py:14-27]()

---

## Cache Update Workflow

The primary operation is `update_cache()`, which synchronizes the cache database with current metadata and triggers file system updates when mismatches are detected.

### Update Cache Method Signature

```python
async def update_cache(
    self,
    solo_mode: bool,      # Folder organization mode
    prefix: str,          # Folder name prefix (e.g., "作品_")
    suffix: str,          # Folder name suffix (timestamp/identifier)
    id_: str,             # Unique content ID
    name: str,            # Current nickname/account name
    mark: str,            # Current mark/collection name
)
```

**Update Cache Flow Diagram**

```mermaid
graph TD
    Start["update_cache() Called"] --> CheckCache["has_cache(id_)"]
    CheckCache -->|"Cache Hit"| CheckFile["__check_file()"]
    CheckCache -->|"Cache Miss"| UpdateDB["database.update_mapping_data()"]
    
    CheckFile --> CompareData{"Data Changed?"}
    CompareData -->|"Mark Changed"| RenameFolderOp["__rename_folder()"]
    CompareData -->|"Name Changed"| ScanFileOp["__scan_file()"]
    CompareData -->|"No Changes"| UpdateDB
    
    RenameFolderOp --> ConditionalScan{"self.mark == True?"}
    ConditionalScan -->|"Yes"| ScanFileOp
    ConditionalScan -->|"No"| UpdateDB
    
    ScanFileOp --> UpdateDB
    UpdateDB --> LogInfo["self.log.info()"]
    LogInfo --> End["Return"]
```

**Sources**: [src/manager/cache.py:29-54]()

---

## Cache Lookup and Storage

### Cache Lookup Operation

The `has_cache()` method queries the database for existing cache entries:

```python
async def has_cache(self, id_: str) -> dict
```

Returns a dictionary containing:
- `name`: Cached account nickname
- `mark`: Cached collection/mix name
- Empty dict if no cache entry exists

**Sources**: [src/manager/cache.py:56-57]()

### Database Integration

Cache data is persisted to the `cache_data` table with three fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | TEXT | Primary key, content or account ID |
| `name` | TEXT | Account nickname at time of download |
| `mark` | TEXT | Collection/mix name at time of download |

The database methods used:
- `database.read_mapping_data(id_)`: Retrieve cache entry
- `database.update_mapping_data(id_, name, mark)`: Insert or update cache entry

**Sources**: [src/manager/cache.py:48-57]()

---

## File and Folder Renaming Logic

When cached metadata differs from current metadata, the system performs file system synchronization to maintain consistency.

### Change Detection

The `__check_file()` method compares cached values against current values:

```mermaid
graph TD
    CheckFile["__check_file()"] --> ConstructPath["Construct old_folder path<br/>prefix + id_ + cached_mark/name + suffix"]
    ConstructPath --> FolderExists{"Folder exists?"}
    FolderExists -->|"No"| LogSkip["Log folder not found"]
    FolderExists -->|"Yes"| CompareMark{"data['mark'] != mark?"}
    
    CompareMark -->|"Yes"| RenameFolder["__rename_folder()"]
    RenameFolder --> MarkFlag{"self.mark == True?"}
    MarkFlag -->|"Yes"| ScanFileMark["__scan_file(key='mark')"]
    MarkFlag -->|"No"| CheckName
    
    CompareMark -->|"No"| CheckName{"data['name'] != name?"}
    CheckName -->|"Yes + self.name"| ScanFileName["__scan_file(key='name')"]
    CheckName -->|"No"| End["Return"]
    
    ScanFileMark --> End
    ScanFileName --> End
    LogSkip --> End
```

**Sources**: [src/manager/cache.py:59-98]()

### Folder Renaming

When a collection mark changes, the containing folder is renamed:

**Folder Path Format**:
- Old: `{prefix}{id_}_{cached_mark}_{suffix}`
- New: `{prefix}{id_}_{current_mark}_{suffix}`

Example: `作品_1234567890_OldMixName_20240101` → `作品_1234567890_NewMixName_20240101`

**Sources**: [src/manager/cache.py:100-114]()

### File Scanning and Batch Renaming

After folder renaming or when nickname changes, individual files must be updated.

**Solo Mode vs Batch Mode**

| Mode | Folder Structure | Scanning Behavior |
|------|------------------|-------------------|
| `solo_mode=True` | Each work has its own subfolder | Scan subfolder → rename subfolder → scan files in subfolder |
| `solo_mode=False` | All works in single folder | Scan all files directly in root folder |

**File Scanning Logic**

```mermaid
graph TD
    ScanFile["__scan_file()"] --> ConstructRoot["root = prefix + id_ + mark + suffix"]
    ConstructRoot --> GetItems["item_list = root.iterdir()"]
    GetItems --> CheckMode{"solo_mode?"}
    
    CheckMode -->|"True"| IterateFolders["for f in item_list:<br/>if f.is_dir()"]
    IterateFolders --> RenameWorksFolder["__rename_works_folder(f)"]
    RenameWorksFolder --> GetSubFiles["files = f.iterdir()"]
    GetSubFiles --> BatchRenameSubFiles["__batch_rename(f, files)"]
    BatchRenameSubFiles --> NextFolder["Next folder"]
    
    CheckMode -->|"False"| BatchRenameRoot["__batch_rename(root, item_list)"]
    BatchRenameRoot --> End["Return"]
    NextFolder --> End
```

**Sources**: [src/manager/cache.py:137-177]()

### Batch Rename Implementation

The `__batch_rename()` method iterates through files and renames those containing the old metadata value:

```python
def __batch_rename(self, root: Path, files, mark: str, name: str, key: str, data: dict):
    for old_file in files:
        if (s := data[key]) not in old_file.name:
            break  # Early exit if pattern not found
        self.__rename_file(root, old_file, s, mark, name, key)
```

The replacement logic:
- `key="mark"`: Replace `data["mark"]` with current `mark`
- `key="name"`: Replace `data["name"]` with current `name`

**Sources**: [src/manager/cache.py:179-191]()

### Atomic Rename with Retry Logic

The core `__rename()` method performs the actual file system operation with error handling:

**Retry Decorator**: `@Retry.retry_limited` enables automatic retry on transient failures

**Exception Handling Table**

| Exception | Cause | Action | Return |
|-----------|-------|--------|--------|
| `PermissionError` | File locked by another process | Log error, retry | `False` |
| `FileExistsError` | Target name already exists | Log error, abort | `False` |
| `OSError` | Unexpected file system error | Log error, continue | `True` |

**Sources**: [src/manager/cache.py:213-243]()

---

## Deduplication Integration

While the `Cache` class focuses on metadata synchronization, the broader caching system integrates with the Download Recorder for deduplication.

**Deduplication Flow**

```mermaid
graph LR
    ExtractorOutput["Extractor<br/>Extracted Content List"] --> RecorderCheck["Download Recorder<br/>Check if ID exists"]
    RecorderCheck -->|"ID Exists"| SkipDownload["Skip Download<br/>Log cached"]
    RecorderCheck -->|"ID Not Exists"| CacheCheck["Cache.has_cache(id)"]
    CacheCheck -->|"Cache Hit"| UseCache["Use Cached Metadata<br/>Verify Folder Exists"]
    CacheCheck -->|"Cache Miss"| FetchMetadata["Fetch Fresh Metadata<br/>from API"]
    UseCache --> DownloadContent["Download Content"]
    FetchMetadata --> DownloadContent
    DownloadContent --> UpdateCache["Cache.update_cache()"]
    UpdateCache --> RecordDownload["Recorder.add(id)"]
```

The Download Recorder tracks IDs in `download_records` table, while Cache tracks metadata in `cache_data` table. Both work together to avoid redundant API calls and downloads.

**Sources**: [src/manager/cache.py:29-54](), Referenced in diagrams

---

## Error Handling

The caching system defines custom exceptions for error conditions:

### CacheError Exception

```python
class CacheError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message
```

This exception is defined but not currently raised in the `Cache` class implementation. It exists for future error handling scenarios.

**Sources**: [src/tools/error.py:16-22]()

### Rename Operation Errors

File rename operations handle three error types:

1. **PermissionError**: File is locked or in use
   - Logged with console.error()
   - Retry triggered by decorator
   - User must close applications holding file locks

2. **FileExistsError**: Target filename collision
   - Logged with console.error()
   - No retry (name conflict must be manually resolved)
   - Download continues without renaming

3. **OSError**: Unexpected file system errors
   - Logged with console.error()
   - Returns `True` to continue processing
   - Prevents single file failure from halting batch operations

**Sources**: [src/manager/cache.py:213-243]()

---

## Configuration and Usage

The Cache system is instantiated by the application with configuration from the Parameter system:

**Typical Instantiation Pattern**

```python
cache = Cache(
    parameter=parameter,      # Parameter object with console, logger, root
    database=database,        # Database object for SQLite operations
    mark=True,               # Enable mark-based renaming
    name=True,               # Enable name-based renaming
)
```

**Cache Update Example**

```python
await cache.update_cache(
    solo_mode=False,         # Single folder for all works
    prefix="作品_",          # Folder prefix
    suffix="20240315",       # Folder suffix (date)
    id_="1234567890",        # Account or content ID
    name="UserNickname",     # Current nickname
    mark="CollectionName",   # Current collection name
)
```

**Sources**: [src/manager/cache.py:14-54]()

---

## Integration Points

The Cache system integrates with multiple components in the application:

### Component Integration Table

| Component | Integration Point | Purpose |
|-----------|------------------|---------|
| Parameter | `parameter.root` | Root directory for file operations |
| Parameter | `parameter.console` | Console output for error messages |
| Parameter | `parameter.logger` | Structured logging of cache operations |
| Database | `database.read_mapping_data()` | Retrieve cached metadata |
| Database | `database.update_mapping_data()` | Persist metadata changes |
| Downloader | Called after download completion | Update cache with current metadata |
| Extractor | Provides current metadata | Name and mark values for comparison |
| Recorder | Parallel deduplication system | Tracks downloaded IDs separately |

**Sources**: [src/manager/cache.py:1-244]()

---

## Performance Considerations

### Database Operations

- Cache lookups are single-row queries by primary key (fast)
- Updates use UPSERT operations (insert or replace)
- No bulk operations required (one cache entry per account/collection)

### File System Operations

- Folder renames are single operations (atomic at OS level)
- File scans iterate through directory contents (O(n) where n = file count)
- Solo mode requires additional directory traversal (nested folders)
- Retry decorator limits infinite loops on persistent failures

### Optimization Strategies

1. **Lazy Updates**: Cache updates only occur after successful downloads
2. **Conditional Renaming**: `mark` and `name` flags allow disabling unnecessary renames
3. **Early Exit**: Batch rename stops if pattern not found in first file
4. **Atomic Operations**: File renames are single system calls (no data copying)

**Sources**: [src/manager/cache.py:179-243]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/TikTokDownloader.py](src/application/TikTokDownloader.py)
- [src/storage/csv.py](src/storage/csv.py)
- [src/storage/sqlite.py](src/storage/sqlite.py)
- [src/storage/text.py](src/storage/text.py)
- [src/storage/xlsx.py](src/storage/xlsx.py)

</details>



## Purpose and Scope

This document details the database schema and persistence layer used by DouK-Downloader. The system employs multiple database components for different purposes: application configuration storage, download tracking, and content metadata archiving. 

For information about storage format selection and the RecordManager factory pattern, see [Storage Formats](#7.1). For details on cache synchronization and file tracking, see [Caching System](#7.2). For file organization strategies independent of database storage, see [File Organization](#7.4).

The database architecture consists of three distinct persistence systems:

1. **Application Configuration Database** - Stores global settings and user preferences
2. **Download Record Database** - Tracks downloaded content IDs for deduplication
3. **Content Metadata Database** - Archives detailed information about downloaded works

---

## Database Architecture Overview

The following diagram illustrates how the three database systems interact with application components:

```mermaid
graph TB
    subgraph "Application Layer"
        APP["TikTokDownloader"]
        PARAM["Parameter<br/>(Runtime Config)"]
    end
    
    subgraph "Database Components"
        DB["Database<br/>(Config & Options)"]
        RECORDER["DownloadRecorder<br/>(ID Tracking)"]
        LOGGER["RecordManager<br/>(Metadata Storage)"]
    end
    
    subgraph "Persistence Layer"
        CONFIG_DB[("Application DB<br/>settings.db")]
        RECORD_DB[("Download Records<br/>download.db")]
        CONTENT_DB[("Content Metadata<br/>mark_Download.db")]
    end
    
    subgraph "Storage Implementations"
        SQL["SQLLogger<br/>(SQLite)"]
        XLSX["XLSXLogger<br/>(Excel)"]
        CSV["CSVLogger<br/>(CSV)"]
    end
    
    APP --> DB
    APP --> RECORDER
    APP --> PARAM
    PARAM --> LOGGER
    
    DB --> CONFIG_DB
    RECORDER --> RECORD_DB
    LOGGER --> SQL
    LOGGER --> XLSX
    LOGGER --> CSV
    
    SQL --> CONTENT_DB
    
    style DB fill:#74b9ff
    style RECORDER fill:#fd79a8
    style LOGGER fill:#a29bfe
    style CONFIG_DB fill:#ffeaa7
    style RECORD_DB fill:#ffeaa7
    style CONTENT_DB fill:#ffeaa7
```

**Sources:** [src/application/TikTokDownloader.py:1-463]()

---

## Application Configuration Database

The `Database` class manages application-wide configuration and user options in a persistent SQLite database. This database stores settings that control program behavior and user preferences.

### Schema Structure

The configuration database contains two primary tables:

**CONFIG Table:**
```
Column: NAME    (TEXT, Primary Key)
Column: VALUE   (Variable Type)
```

**OPTION Table:**
```
Column: NAME    (TEXT, Primary Key)  
Column: VALUE   (Variable Type)
```

### Configuration Keys

| Key | Purpose | Default | Type |
|-----|---------|---------|------|
| `Disclaimer` | Tracks whether user accepted terms | `0` | Integer (0/1) |
| `Record` | Enables/disables download recording | `1` | Integer (0/1) |
| `Logger` | Enables/disables file logging | `1` | Integer (0/1) |

### Option Keys

| Key | Purpose | Values | Type |
|-----|---------|--------|------|
| `Language` | UI language selection | `zh_CN`, `en_US` | String |

### Database Operations

The `Database` class provides async context manager support and CRUD operations:

```python
# Initialization and lifecycle
async with Database() as db:
    config = await db.read_config_data()  # Returns: [{"NAME": "key", "VALUE": value}, ...]
    options = await db.read_option_data()  # Returns: [{"NAME": "key", "VALUE": value}, ...]
    
    # Update operations
    await db.update_config_data("Record", 1)
    await db.update_option_data("Language", "en_US")
```

The configuration data is read at startup and formatted into dictionaries for runtime use:

[src/application/TikTokDownloader.py:82-89]()

**Sources:** [src/application/TikTokDownloader.py:73-101](), [src/application/TikTokDownloader.py:163-184](), [src/application/TikTokDownloader.py:316-324]()

---

## Download Record Database

The `DownloadRecorder` class maintains a database of downloaded content IDs to enable deduplication and incremental downloads. When `config["Record"]` is enabled, the system tracks all downloaded items.

### Purpose and Behavior

- **Deduplication:** Prevents re-downloading content that already exists
- **Incremental Downloads:** Supports resuming interrupted batch operations
- **ID Management:** Allows manual deletion of tracked IDs for re-downloading

### Recorder Initialization

The recorder is initialized based on the `Record` configuration flag:

[src/application/TikTokDownloader.py:229-233]()

When recording is disabled (`config["Record"] = 0`), download tracking is bypassed, and all content is treated as new.

### Database Operations

```mermaid
flowchart LR
    CHECK["Check if ID exists"]
    DOWNLOAD["Download content"]
    RECORD["Record ID to database"]
    SKIP["Skip download"]
    
    CHECK -->|"Not in DB"| DOWNLOAD
    CHECK -->|"In DB"| SKIP
    DOWNLOAD --> RECORD
```

### ID Deletion

Users can manually remove IDs from the tracking database to enable re-downloading:

[src/application/TikTokDownloader.py:376-385]()

The deletion operation accepts work IDs as input and removes them from the record database, allowing those specific items to be downloaded again.

**Sources:** [src/application/TikTokDownloader.py:229-233](), [src/application/TikTokDownloader.py:376-385]()

---

## Content Metadata Database (SQLite)

The `SQLLogger` class implements SQLite-based storage for detailed content metadata. This is one of three storage format options (CSV, XLSX, SQLite) managed by the `RecordManager` factory.

### SQLLogger Schema

The SQLite implementation creates dynamic tables based on content type and user-defined marks:

```mermaid
erDiagram
    CONTENT_TABLE {
        TEXT id "Primary identifier"
        TEXT desc "Content description"
        TEXT create_time "Creation timestamp"
        TEXT author "Author name"
        TEXT uid "Author unique ID"
        TEXT mark "User-defined label"
        INTEGER downloads "Download count"
        INTEGER shares "Share count"
        INTEGER comments "Comment count"
        INTEGER likes "Like count"
        TEXT music_title "Background music"
        TEXT music_author "Music artist"
        TEXT origin_cover "Cover image URL"
        TEXT dynamic_cover "Animated cover URL"
        TEXT video_url "Video download URL"
        TEXT images_url "Image gallery URLs"
        TEXT download_status "Success/Failed"
    }
```

### Table Creation

The `SQLLogger` uses dynamic table names based on marks and creates tables with flexible schemas:

[src/storage/sqlite.py:52-57]()

The `CREATE TABLE IF NOT EXISTS` statement constructs tables from tuples of column names (`title_line`) and types (`title_type`).

### Initialization Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `root` | Path | Database file directory |
| `db_name` | str | Database filename |
| `title_line` | tuple | Column names |
| `title_type` | tuple | SQL data types per column |
| `field_keys` | tuple | Data field mapping keys |
| `old` | str | Previous table name for migration |
| `name` | str | Current table name (default: "Download") |

[src/storage/sqlite.py:20-40]()

### Insert Operations

Data insertion uses the `REPLACE INTO` statement, which performs upsert operations (update if exists, insert if new):

[src/storage/sqlite.py:59-64]()

This ensures that re-running downloads with updated metadata overwrites existing records rather than creating duplicates.

**Sources:** [src/storage/sqlite.py:1-111]()

---

## Table Naming and Migration

The SQLite implementation includes automatic table renaming when user-defined marks change, preserving historical data while updating organization.

### Table Name Format

Tables follow the naming convention: `{mark}_{base_name}`

- `mark`: User-defined label from settings (sanitized)
- `base_name`: Content type identifier (e.g., "Download")

### Name Sanitization

Table names are cleaned to comply with SQLite naming restrictions:

[src/storage/sqlite.py:103-110]()

The cleaning process:
1. Replaces illegal characters with underscores using regex pattern `SHEET_NAME`
2. Collapses multiple consecutive underscores into single underscores
3. Handles `None` values gracefully

### Automatic Migration

When marks change, the system renames existing tables to match new naming conventions:

```mermaid
flowchart TD
    START["New mark detected"]
    CHECK{"Old table<br/>exists?"}
    RENAME["Execute UPDATE_SQL:<br/>ALTER TABLE old TO new"]
    ERROR{"Rename<br/>success?"}
    USE_NEW["Use new table name"]
    USE_OLD["Fall back to old name"]
    CREATE["Create table with new name"]
    
    START --> CHECK
    CHECK -->|"Yes"| RENAME
    CHECK -->|"No"| CREATE
    RENAME --> ERROR
    ERROR -->|"Success"| USE_NEW
    ERROR -->|"OperationalError"| USE_OLD
    CREATE --> USE_NEW
```

[src/storage/sqlite.py:66-96]()

The migration handles errors gracefully: if renaming fails due to SQLite operational errors, the system retains the old table name and logs the issue, preventing data loss.

**Sources:** [src/storage/sqlite.py:66-111]()

---

## Alternative Storage Formats

While SQLite provides relational database capabilities, the system also supports simpler tabular formats through the same schema interface.

### XLSX (Excel) Storage

The `XLSXLogger` creates Excel workbooks with identical column structures:

[src/storage/xlsx.py:16-64]()

Key characteristics:
- Uses `openpyxl` for Excel file manipulation
- Loads existing workbooks or creates new ones
- Writes title row if file is empty
- Appends data rows using `sheet.append(data)`
- Handles `IllegalCharacterError` for invalid Excel characters

### CSV Storage

The `CSVLogger` writes comma-separated value files:

[src/storage/csv.py:15-57]()

Key characteristics:
- Platform-aware encoding (`UTF-8-SIG` on Windows, `UTF-8` elsewhere)
- Uses Python's `csv.writer` for output
- Appends to existing files
- Writes title row only when file size is 0 bytes

### Schema Consistency

All three formats receive identical data structures through the base class interface:

```python
# Shared parameters across all formats
title_line: tuple   # Column names
field_keys: tuple   # Data field mapping
data: Iterable     # Row data
```

The `BaseTextLogger` class provides common functionality:

[src/storage/text.py:23-41]()

This ensures that switching storage formats requires no changes to data extraction or processing logic.

**Sources:** [src/storage/xlsx.py:16-64](), [src/storage/csv.py:15-57](), [src/storage/text.py:23-62]()

---

## Data Type Mapping

The `title_type` tuple defines SQL data types for each column in SQLite tables. Common mappings include:

| SQL Type | Python Type | Usage |
|----------|-------------|-------|
| `TEXT` | `str` | IDs, descriptions, URLs, names |
| `INTEGER` | `int` | Counts, metrics, flags |
| `REAL` | `float` | Numerical statistics (when needed) |
| `BLOB` | `bytes` | Binary data (rare) |

### Type Conversion

The `BaseTextLogger` includes automatic type conversion for CSV/XLSX formats:

[src/storage/text.py:11-20]()

The `convert_to_string` decorator ensures:
- Numeric values (`int`, `float`) are converted to strings
- List values are joined with spaces
- Consistent string representation across all storage formats

This conversion prevents formatting issues in text-based formats while preserving numeric types in SQLite.

**Sources:** [src/storage/text.py:11-20]()

---

## File Naming and Paths

Database files follow consistent naming patterns tied to user configuration and content organization.

### Path Resolution

All database files are created relative to configured root directories:

```python
# SQLite path construction
self.path = root.joinpath(self.file)  # e.g., /downloads/TikTok_mark_Download.db

# CSV path construction  
self.path = root.joinpath(f"{self.name}.csv")  # e.g., /downloads/TikTok_mark_Download.csv

# XLSX path construction
self.path = root.joinpath(f"{self.name}.xlsx")  # e.g., /downloads/TikTok_mark_Download.xlsx
```

### File Renaming on Mark Change

When user-defined marks change in settings, both SQLite tables and CSV/XLSX files are renamed:

[src/storage/text.py:42-61]()

The `_rename` method:
1. Constructs old filename from previous mark
2. Checks if old file exists and new file doesn't
3. Attempts atomic rename operation
4. Uses infinite retry pattern (`@Retry.retry_infinite`) for `PermissionError`
5. Returns new filename for use

This synchronization ensures database files match current configuration and prevents file proliferation.

**Sources:** [src/storage/sqlite.py:36-37](), [src/storage/csv.py:36-37](), [src/storage/xlsx.py:36-37](), [src/storage/text.py:42-61]()

---

## Context Manager Pattern

All database classes implement Python's async context manager protocol for proper resource management:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DB as "Database/Logger"
    participant File as "Database File"
    
    App->>DB: async with Database()
    activate DB
    DB->>File: Open connection
    DB->>DB: Initialize (create tables, etc.)
    DB-->>App: Return self
    
    App->>DB: Perform operations
    DB->>File: Execute queries
    
    App->>DB: Exit context
    DB->>File: Commit changes
    DB->>File: Close connection
    deactivate DB
```

### SQLite Context Manager

[src/storage/sqlite.py:42-50]()

Operations:
1. `__aenter__`: Opens `aiosqlite` connection, creates cursor, updates table names, creates table if needed
2. `__aexit__`: Closes database connection, ensuring all changes are persisted

### CSV Context Manager

[src/storage/csv.py:41-48]()

Operations:
1. `__aenter__`: Opens file in append mode with appropriate encoding, creates CSV writer, writes title if needed
2. `__aexit__`: Closes file handle

### XLSX Context Manager

[src/storage/xlsx.py:41-49]()

Operations:
1. `__aenter__`: Loads existing workbook or creates new one, activates sheet, writes title if needed
2. `__aexit__`: Saves workbook to disk, closes workbook

This pattern guarantees proper cleanup even when exceptions occur, preventing file corruption and resource leaks.

**Sources:** [src/storage/sqlite.py:42-50](), [src/storage/csv.py:41-48](), [src/storage/xlsx.py:41-49]()

---

## Database Operations Summary

The following table summarizes the primary database operations exposed by each component:

| Component | Operation | Method | Purpose |
|-----------|-----------|--------|---------|
| `Database` | Read Config | `read_config_data()` | Retrieve all configuration settings |
| `Database` | Read Options | `read_option_data()` | Retrieve all user options |
| `Database` | Update Config | `update_config_data(key, value)` | Modify single configuration value |
| `Database` | Update Option | `update_option_data(key, value)` | Modify single option value |
| `DownloadRecorder` | Check ID | Internal | Verify if content ID exists in records |
| `DownloadRecorder` | Add ID | Internal | Record newly downloaded content ID |
| `DownloadRecorder` | Delete IDs | `delete_ids(ids)` | Remove specified IDs from tracking |
| `SQLLogger` | Create Table | `create()` | Initialize database table structure |
| `SQLLogger` | Insert/Update | `save(data)` | Upsert content metadata record |
| `SQLLogger` | Rename Table | `update_sheet()` | Migrate table names on mark changes |
| `CSVLogger` | Append Row | `save(data)` | Write metadata row to CSV file |
| `XLSXLogger` | Append Row | `save(data)` | Write metadata row to Excel sheet |

All async operations follow the context manager pattern for automatic resource cleanup.

**Sources:** [src/application/TikTokDownloader.py:82-89](), [src/application/TikTokDownloader.py:163-183](), [src/application/TikTokDownloader.py:376-385](), [src/storage/sqlite.py:42-64](), [src/storage/csv.py:41-56](), [src/storage/xlsx.py:41-63]()

---

# Page: File Organization

# File Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/downloader/download.py](src/downloader/download.py)
- [src/extract/extractor.py](src/extract/extractor.py)

</details>



This document details the file organization strategy used by DouK-Downloader, including naming conventions, folder structures, temporary storage mechanisms, and file integrity safeguards. For information about data storage formats (CSV/XLSX/SQLite), see [Storage Formats](#7.1). For cache management and file renaming, see [Caching System](#7.2).

## Overview

The file organization system ensures downloaded content is systematically named, organized into logical folder hierarchies, and reliably saved with integrity checks. The system employs a two-phase commit pattern: files are first downloaded to a temporary cache directory, verified for integrity, then atomically moved to their final storage location.

---

## File Naming System

### Naming Convention Architecture

```mermaid
graph TB
    subgraph "Configuration Parameters"
        NAME_FORMAT["name_format<br/>(Parameter.name_format)"]
        SPLIT["split<br/>(Separator Character)"]
        CLEANER["CLEANER<br/>(Name Sanitizer)"]
        DESC_LENGTH["desc_length<br/>(Description Truncation)"]
        NAME_LENGTH["name_length<br/>(Total Name Truncation)"]
    end
    
    subgraph "Name Generation Process"
        DATA["Raw Data Dict"]
        EXTRACT["Extract Fields"]
        JOIN["Join with split"]
        FILTER["cleaner.filter_name()"]
        BEAUTIFY["beautify_string()"]
        FINAL["Final Filename"]
    end
    
    subgraph "Name Types"
        DETAIL["Detail Names<br/>generate_detail_name()"]
        MUSIC["Music Names<br/>generate_music_name()"]
        LIVE["Live Names<br/>generate_live_commands()"]
    end
    
    NAME_FORMAT --> EXTRACT
    DATA --> EXTRACT
    EXTRACT --> JOIN
    SPLIT --> JOIN
    JOIN --> FILTER
    CLEANER --> FILTER
    FILTER --> BEAUTIFY
    DESC_LENGTH --> BEAUTIFY
    NAME_LENGTH --> BEAUTIFY
    BEAUTIFY --> FINAL
    
    DETAIL --> DATA
    MUSIC --> DATA
    LIVE --> DATA
```

**Sources:** [src/downloader/download.py:802-827]()

### Detail File Naming

The `generate_detail_name()` method creates filenames for downloaded works (videos, images, live photos) by:

1. **Extracting fields** specified in `name_format` from the data dictionary
2. **Joining fields** using the `split` separator character
3. **Sanitizing** via `cleaner.filter_name()` to remove invalid filesystem characters
4. **Beautifying** with `beautify_string()` to truncate to `name_length`

**Default Format Components:**
- `nickname` - Account nickname
- `desc` - Work description (truncated to `desc_length`)
- `create_time` - Creation timestamp
- `id` - Unique work identifier

**Example:** `"JohnDoe_Beautiful Sunset_2024-01-15 10-30-00_7123456789"`

**Sources:** [src/downloader/download.py:802-810](), [src/extract/extractor.py:302-320]()

### Music File Naming

The `generate_music_name()` method handles music file naming with a fixed format:

```python
# Fields: author, title, id
# Format: "Artist_Song Title_123456789"
```

If any field is missing, falls back to Unix timestamp.

**Sources:** [src/downloader/download.py:812-827]()

### Live Stream Naming

Live stream recordings use timestamp-based naming in `generate_live_commands()`:

```python
# Format: "{title}_{nickname}_{datetime}.mp4"
# Example: "Cooking Stream_ChefMike_2024-01-15 14.30.00.mp4"
```

**Sources:** [src/downloader/download.py:259-278]()

### Name Sanitization Process

| Stage | Function | Purpose |
|-------|----------|---------|
| Filter | `cleaner.filter_name()` | Remove invalid characters (`<>:"/\|?*`) |
| Fallback | Default parameter | Use ID or timestamp if name invalid |
| Beautify | `beautify_string()` | Truncate to specified length |

**Sources:** [src/downloader/download.py:802-827]()

---

## Folder Structure System

### Folder Hierarchy

```mermaid
graph TB
    ROOT["root<br/>(Parameter.root)"]
    
    ROOT --> POST["Post Works<br/>UID{id}_{name}_发布作品"]
    ROOT --> FAVORITE["Liked Works<br/>UID{id}_{name}_喜欢作品"]
    ROOT --> COLLECTION["Favorites<br/>UID{id}_{name}_收藏作品"]
    ROOT --> MIX["Mix Works<br/>MID{id}_{name}_合集作品"]
    ROOT --> COLLECTS["Collections<br/>CID{id}_{name}_收藏夹作品"]
    ROOT --> DETAIL["Detail Works<br/>{folder_name}"]
    ROOT --> LIVE["Live<br/>Live Streams"]
    ROOT --> MUSIC["Music<br/>Downloaded Music"]
    
    POST --> FOLDER_MODE{"folder_mode?"}
    FAVORITE --> FOLDER_MODE
    COLLECTION --> FOLDER_MODE
    MIX --> FOLDER_MODE
    COLLECTS --> FOLDER_MODE
    DETAIL --> FOLDER_MODE
    
    FOLDER_MODE -->|True| SUBFOLDERS["Subfolders by Work<br/>{work_name}/"]
    FOLDER_MODE -->|False| FLAT["Flat Storage<br/>All files in root"]
    
    SUBFOLDERS --> FILES["Files"]
    FLAT --> FILES
```

**Sources:** [src/downloader/download.py:777-800](), [src/downloader/download.py:830-835]()

### Storage Folder Generation

The `storage_folder()` method creates mode-specific base directories:

| Mode | Folder Pattern | Translation Key |
|------|----------------|-----------------|
| `post` | `UID{id}_{name}_发布作品` | Published works |
| `favorite` | `UID{id}_{name}_喜欢作品` | Liked works |
| `mix` | `MID{id}_{name}_合集作品` | Mix/collection works |
| `collection` | `UID{id}_{name}_收藏作品` | Favorites |
| `collects` | `CID{id}_{name}_收藏夹作品` | Collection folder works |
| `detail` | `{folder_name}` | Single work downloads |

**Sources:** [src/downloader/download.py:777-800]()

### Folder Mode Behavior

The `folder_mode` parameter controls file organization within base directories:

**Enabled (`folder_mode=True`):**
```
UID123_Alice_发布作品/
  ├── Work1_Name/
  │   ├── Work1_Name_1.jpeg
  │   ├── Work1_Name_2.jpeg
  │   └── Work1_Name.mp3
  └── Work2_Name/
      └── Work2_Name.mp4
```

**Disabled (`folder_mode=False`):**
```
UID123_Alice_发布作品/
  ├── Work1_Name_1.jpeg
  ├── Work1_Name_2.jpeg
  ├── Work1_Name.mp3
  └── Work2_Name.mp4
```

**Implementation:** `create_detail_folder()` returns `root.joinpath(name)` if enabled, else `root`.

**Sources:** [src/downloader/download.py:830-835](), [src/downloader/download.py:372-383]()

---

## Temporary Storage Mechanism

### Two-Phase Download Architecture

```mermaid
sequenceDiagram
    participant DL as Downloader
    participant CACHE as Cache Folder<br/>(_internal/temp)
    participant CHECK as Integrity Check
    participant FINAL as Final Storage
    participant REC as Recorder
    
    DL->>DL: deal_folder_path()
    DL->>CACHE: Create temp path
    DL->>FINAL: Create actual path
    
    DL->>CACHE: download_file() to temp
    Note over CACHE: File written with<br/>progress tracking
    
    CACHE->>CHECK: Verify download
    alt Download Complete
        CHECK->>DL: Pass
        DL->>FINAL: save_file() - move()
        Note over FINAL: Atomic transfer
        DL->>REC: Update download record
    else Download Failed
        CHECK->>DL: Fail
        DL->>CACHE: delete() temp file
        DL->>DL: Retry logic
    end
```

**Sources:** [src/downloader/download.py:372-383](), [src/downloader/download.py:686-725](), [src/downloader/download.py:845-846]()

### Cache Folder Management

The cache folder is managed via the `deal_folder_path()` method:

```python
# Returns tuple: (temp_path, actual_path)
cache_path = self.cache.joinpath(name)  # _internal/temp/{filename}
actual_path = root.joinpath(name)       # {storage_folder}/{filename}
```

**Key Properties:**
- Cache folder: `Parameter.cache` (typically `_internal/temp`)
- Creates both temporary and final paths
- Enables atomic file operations
- Cleared on program exit

**Sources:** [src/downloader/download.py:372-383]()

### File Transfer Process

The `save_file()` method performs atomic file moves:

```python
def save_file(cache: Path, actual: Path):
    move(cache.resolve(), actual.resolve())
```

Uses `shutil.move()` for atomic filesystem operations, preventing partial file corruption.

**Sources:** [src/downloader/download.py:845-846]()

---

## File Integrity Mechanisms

### Integrity Safeguards

```mermaid
graph TB
    START["Download Request"]
    
    START --> SIZE_CHECK{"max_size<br/>Check"}
    SIZE_CHECK -->|Too Large| SKIP["Skip Download"]
    SIZE_CHECK -->|OK| RESUME["Resume Check"]
    
    RESUME --> RANGE["__update_headers_range()"]
    RANGE --> POSITION["Get File Position"]
    POSITION --> HEADER["Set Range Header"]
    
    HEADER --> DOWNLOAD["Stream Download"]
    DOWNLOAD --> CHUNK["Chunk Processing"]
    
    CHUNK --> ERROR{"Network<br/>Error?"}
    ERROR -->|Yes| RETRY["@Retry.retry"]
    RETRY --> DELETE["Delete Partial"]
    DELETE --> DOWNLOAD
    
    ERROR -->|No| COMPLETE["Download Complete"]
    COMPLETE --> VERIFY["Content Verification"]
    
    VERIFY --> VALID{"Valid?"}
    VALID -->|No| RETRY
    VALID -->|Yes| MOVE["Atomic Move"]
    
    MOVE --> RECORD["Record ID"]
    RECORD --> DONE["Complete"]
```

**Sources:** [src/downloader/download.py:583-684](), [src/downloader/download.py:686-725]()

### Resume Download Support

The `__update_headers_range()` method implements resumable downloads:

**Mechanism:**
1. Check if partial file exists via `__get_resume_byte_position()`
2. Calculate file size in bytes
3. Set `Range: bytes={position}-` header
4. Server continues from last byte

**Response Handling:**
- Status 206 (Partial Content) - Resume successful
- Status 416 (Range Not Satisfiable) - Delete cache, restart
- Status 200 - Full download

**Sources:** [src/downloader/download.py:934-949]()

### Size Validation

The `_download_initial_check()` method validates file sizes:

```python
def _download_initial_check(self, length: int, unknown_size: bool, show: str) -> int:
    if not length and not unknown_size:
        return -1  # Retry: Empty response
    if all((self.max_size, length, length > self.max_size)):
        return 0   # Skip: Exceeds limit
    return 1       # Continue: Valid size
```

**Return Codes:**
- `1` - Continue download
- `0` - Skip download (exceeds `max_size`)
- `-1` - Retry download (empty response)

**Sources:** [src/downloader/download.py:960-978]()

### Retry Logic

The `@Retry.retry` decorator on `request_file()` provides automatic retry:

**Features:**
- Configurable max retries via `Parameter.max_retry`
- Exponential backoff
- Logs retry attempts
- Handles transient network errors

**Exception Handling:**
- `RequestError` - Network issues
- `HTTPStatusError` - HTTP errors
- `StreamError` - Stream interruptions
- `CacheError` - Corrupted cache files (triggers delete + retry)

**Sources:** [src/downloader/download.py:583-684]()

### Content-Type Detection

The `_extract_content()` method validates and extracts file metadata:

```python
CONTENT_TYPE_MAP = {
    "image/png": "png",
    "image/jpeg": "jpeg",
    "image/webp": "webp",
    "video/mp4": "mp4",
    "video/quicktime": "mov",
    "audio/mp4": "m4a",
    "audio/mpeg": "mp3",
}
```

**Process:**
1. Extract `Content-Type` header
2. Map to file extension
3. Extract `Content-Length` for size validation
4. Log warnings for unknown types

**Sources:** [src/downloader/download.py:46-54](), [src/downloader/download.py:917-958]()

---

## Path Resolution Flow

### Complete Path Generation Process

```mermaid
flowchart TD
    CONFIG["Configuration<br/>- root<br/>- folder_name<br/>- name_format<br/>- folder_mode"]
    
    MODE["Mode Selection<br/>storage_folder()"]
    CONFIG --> MODE
    
    MODE --> BASE["Base Folder<br/>e.g., UID123_Alice_发布作品/"]
    
    DATA["Work Data"]
    DATA --> NAME_GEN["generate_detail_name()<br/>or<br/>generate_music_name()"]
    
    NAME_GEN --> NAME["Sanitized Filename"]
    
    BASE --> FOLDER_CHECK{"folder_mode?"}
    NAME --> FOLDER_CHECK
    
    FOLDER_CHECK -->|True| SUB["Subfolder<br/>root/base/name/"]
    FOLDER_CHECK -->|False| FLAT_DIR["Flat<br/>root/base/"]
    
    SUB --> PATHS["deal_folder_path()"]
    FLAT_DIR --> PATHS
    
    PATHS --> TEMP["Temp Path<br/>cache/name.ext"]
    PATHS --> ACTUAL["Actual Path<br/>storage/name.ext"]
    
    TEMP --> DOWNLOAD["Download Process"]
    DOWNLOAD --> MOVE["save_file()"]
    ACTUAL --> MOVE
    MOVE --> FINAL["Final File Location"]
```

**Sources:** [src/downloader/download.py:372-383](), [src/downloader/download.py:777-835]()

---

## Summary

The file organization system ensures robust, organized storage through:

1. **Flexible Naming** - Customizable templates with sanitization and truncation
2. **Hierarchical Organization** - Mode-based folders with optional subfolder nesting
3. **Atomic Operations** - Two-phase downloads prevent partial file corruption
4. **Integrity Safeguards** - Resume support, size validation, retry logic, and content verification

This architecture supports reliable batch downloads while maintaining clean, organized file hierarchies that can be easily navigated and managed.

**Sources:** [src/downloader/download.py:1-979](), [README.md:68-73]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models/__init__.py](src/models/__init__.py)
- [src/models/detail.py](src/models/detail.py)
- [src/models/response.py](src/models/response.py)
- [src/models/search.py](src/models/search.py)
- [src/models/settings.py](src/models/settings.py)
- [src/models/share.py](src/models/share.py)

</details>



## Purpose and Scope

This document describes the Pydantic data models used throughout the TikTokDownloader application for validation, serialization, and type safety. These models define the structure of configuration data, API request parameters, API responses, and content metadata.

For information about how these models are populated from API responses, see [Data Extraction](#5.3). For details about database persistence of extracted data, see [Database Schema](#7.3). For configuration loading and validation, see [Configuration System](#2.2).

---

## Model Architecture Overview

The codebase implements a layered data model architecture using Pydantic for runtime validation and type safety. Models are organized by functional domain in the `src/models/` directory.

### Model Categories

| Category | Purpose | Key Models |
|----------|---------|------------|
| **Search Parameters** | Validate and structure search API requests | `GeneralSearch`, `VideoSearch`, `UserSearch`, `LiveSearch` |
| **Settings** | Define configuration file structure and validation | `Settings`, `AccountUrl`, `MixUrl`, `OwnerUrl`, `BrowserInfo` |
| **API Responses** | Standardize response format for Web API mode | `DataResponse`, `UrlResponse` |
| **Content Types** | Define API request parameters for content fetching | `Detail`, `Account`, `Comment`, `Reply`, `Mix`, `Live` |
| **Utility Models** | Support auxiliary operations | `ShortUrl` |

### Model Hierarchy

```mermaid
graph TB
    subgraph "Pydantic Base Classes"
        BaseModel["pydantic.BaseModel"]
        APIModel["APIModel<br/>(Custom Base)"]
    end
    
    subgraph "Search Models"
        BaseSearch["BaseSearch"]
        GeneralSearch["GeneralSearch"]
        VideoSearch["VideoSearch"]
        UserSearch["UserSearch"]
        LiveSearch["LiveSearch"]
    end
    
    subgraph "Content Models"
        Detail["Detail"]
        DetailTikTok["DetailTikTok"]
        Account["Account"]
        AccountTiktok["AccountTiktok"]
        Comment["Comment"]
        Reply["Reply"]
        Mix["Mix"]
        MixTikTok["MixTikTok"]
        Live["Live"]
        LiveTikTok["LiveTikTok"]
    end
    
    subgraph "Settings Models"
        Settings["Settings"]
        AccountUrl["AccountUrl"]
        MixUrl["MixUrl"]
        OwnerUrl["OwnerUrl"]
        BrowserInfo["BrowserInfo"]
        TikTokBrowserInfo["TikTokBrowserInfo"]
    end
    
    subgraph "Response Models"
        DataResponse["DataResponse"]
        UrlResponse["UrlResponse"]
    end
    
    subgraph "Utility Models"
        ShortUrl["ShortUrl"]
    end
    
    BaseModel --> APIModel
    BaseModel --> Settings
    BaseModel --> AccountUrl
    BaseModel --> MixUrl
    BaseModel --> OwnerUrl
    BaseModel --> BrowserInfo
    BaseModel --> TikTokBrowserInfo
    BaseModel --> DataResponse
    BaseModel --> UrlResponse
    BaseModel --> ShortUrl
    
    APIModel --> BaseSearch
    APIModel --> Detail
    APIModel --> Account
    APIModel --> Comment
    APIModel --> Reply
    APIModel --> Mix
    APIModel --> Live
    
    BaseSearch --> GeneralSearch
    BaseSearch --> VideoSearch
    BaseSearch --> UserSearch
    BaseSearch --> LiveSearch
    
    Detail --> DetailTikTok
    Account --> AccountTiktok
    Mix --> MixTikTok
    Live --> LiveTikTok
```

**Sources:** [src/models/__init__.py:1-36](), [src/models/search.py:1-141](), [src/models/settings.py:1-114](), [src/models/response.py:1-28](), [src/models/detail.py:1-10]()

---

## Base Model Infrastructure

All API parameter models inherit from a custom `APIModel` base class, which extends `pydantic.BaseModel`. This base class is referenced in [src/models/search.py:5]() and [src/models/detail.py:1]() but not included in the provided files. The base class likely provides common functionality for API request models.

### Model Imports

The central model registry is maintained in [src/models/__init__.py:1-36](), which exports all public models:

```python
from .response import DataResponse, UrlResponse
from .search import GeneralSearch, VideoSearch, UserSearch, LiveSearch
from .settings import Settings
from .share import ShortUrl
from .detail import Detail, DetailTikTok
from .account import Account, AccountTiktok
from .comment import Comment
from .reply import Reply
from .mix import Mix, MixTikTok
from .live import Live, LiveTikTok
```

This centralized import pattern allows consumers to import all models from a single location: `from src.models import GeneralSearch, Settings, ...`

**Sources:** [src/models/__init__.py:1-36]()

---

## Search Parameter Models

Search models define parameters for Douyin's search API endpoints. All search models inherit from `BaseSearch`, which provides common pagination and search parameters.

### BaseSearch Model

The `BaseSearch` class defines core search parameters common to all search types:

| Field | Type | Default | Validation | Description |
|-------|------|---------|------------|-------------|
| `keyword` | `str` | Required | Non-empty | Search query string |
| `pages` | `int` | `1` | `> 0` | Number of result pages to fetch |
| `offset` | `int` | `0` | `≥ 0` | Pagination offset |
| `count` | `int` | `10` | `≥ 5` | Results per page |

The keyword validator [src/models/search.py:30-35]() ensures search queries are not empty:

```python
@field_validator("keyword", mode="before")
@classmethod
def keyword_validator(cls, v):
    if not v:
        raise ValueError(_("keyword 参数无效"))
    return v
```

**Sources:** [src/models/search.py:15-36]()

### Search Model Variants

```mermaid
graph LR
    subgraph "BaseSearch Common Fields"
        keyword["keyword: str<br/>(required)"]
        pages["pages: int<br/>(default: 1)"]
        offset["offset: int<br/>(default: 0)"]
        count["count: int<br/>(default: 10)"]
    end
    
    subgraph "GeneralSearch (channel=0)"
        gs_channel["channel: Literal[0]"]
        gs_sort["sort_type: 0|1|2"]
        gs_publish["publish_time: 0|1|7|180"]
        gs_duration["duration: 0|1|2|3"]
        gs_range["search_range: 0|1|2|3"]
        gs_content["content_type: 0|1|2"]
    end
    
    subgraph "VideoSearch (channel=1)"
        vs_channel["channel: Literal[1]"]
        vs_sort["sort_type: 0|1|2"]
        vs_publish["publish_time: 0|1|7|180"]
        vs_duration["duration: 0|1|2|3"]
        vs_range["search_range: 0|1|2|3"]
    end
    
    subgraph "UserSearch (channel=2)"
        us_channel["channel: Literal[2]"]
        us_fans["douyin_user_fans: 0-5"]
        us_type["douyin_user_type: 0-3"]
    end
    
    subgraph "LiveSearch (channel=3)"
        ls_channel["channel: Literal[3]"]
    end
    
    keyword --> gs_channel
    keyword --> vs_channel
    keyword --> us_channel
    keyword --> ls_channel
```

**Sources:** [src/models/search.py:38-141]()

#### GeneralSearch Model

Used for comprehensive searches across all content types [src/models/search.py:38-68](). Includes filtering parameters:

- `sort_type`: Sort by relevance (0), most liked (1), or most recent (2)
- `publish_time`: Filter by time period (0=all, 1=1 day, 7=1 week, 180=6 months)
- `duration`: Video length filter (0=all, 1=short, 2=medium, 3=long)
- `search_range`: Search scope (0=all, 1=video, 2=user, 3=music)
- `content_type`: Filter by content type (0=all, 1=video, 2=images)

#### VideoSearch Model

Specialized search for video content [src/models/search.py:82-114](). Omits `content_type` field since it's implicitly video-only. Supports same filtering options as `GeneralSearch` except content type.

#### UserSearch Model

Searches for user accounts [src/models/search.py:116-137](). Adds user-specific filters:

- `douyin_user_fans`: Fan count ranges (0=all, 1=0-1k, 2=1k-5k, 3=5k-10k, 4=10k-50k, 5=50k+)
- `douyin_user_type`: Account type (0=all, 1=personal, 2=enterprise, 3=government)

#### LiveSearch Model

Searches for live streams [src/models/search.py:139-141](). Minimal implementation with only base search fields.

### Type Coercion Validators

All search models implement validators to convert string inputs to integers [src/models/search.py:69-79]():

```python
@field_validator("sort_type", "publish_time", "duration", "search_range", "content_type", mode="before")
@classmethod
def val_number(cls, value: str | int) -> int:
    return int(value) if isinstance(value, str) else value
```

This allows API endpoints to accept numeric parameters as either strings or integers, automatically normalizing them to integers.

**Sources:** [src/models/search.py:38-141]()

---

## Settings and Configuration Models

The `Settings` model defines the complete structure of `settings.json` configuration file. It aggregates multiple nested models for different configuration aspects.

### Settings Model Structure

```mermaid
graph TB
    subgraph "Settings Model"
        Settings["Settings"]
    end
    
    subgraph "List Fields (Batch Operations)"
        accounts_urls["accounts_urls: List[AccountUrl]"]
        accounts_urls_tiktok["accounts_urls_tiktok: List[AccountUrl]"]
        mix_urls["mix_urls: List[MixUrl]"]
        mix_urls_tiktok["mix_urls_tiktok: List[MixUrl]"]
    end
    
    subgraph "Nested Model Fields"
        owner_url["owner_url: OwnerUrl"]
        browser_info["browser_info: BrowserInfo"]
        browser_info_tiktok["browser_info_tiktok: TikTokBrowserInfo"]
    end
    
    subgraph "Scalar Configuration Fields"
        root["root: str"]
        folder_name["folder_name: str"]
        name_format["name_format: str"]
        cookie["cookie: str | dict"]
        proxy["proxy: str"]
        download["download: bool"]
        max_size["max_size: int"]
        storage_format["storage_format: str"]
        douyin_platform["douyin_platform: bool"]
        tiktok_platform["tiktok_platform: bool"]
    end
    
    Settings --> accounts_urls
    Settings --> accounts_urls_tiktok
    Settings --> mix_urls
    Settings --> mix_urls_tiktok
    Settings --> owner_url
    Settings --> browser_info
    Settings --> browser_info_tiktok
    Settings --> root
    Settings --> folder_name
    Settings --> name_format
    Settings --> cookie
    Settings --> proxy
    Settings --> download
    Settings --> max_size
    Settings --> storage_format
    Settings --> douyin_platform
    Settings --> tiktok_platform
```

**Sources:** [src/models/settings.py:65-114]()

### AccountUrl Model

Defines batch download configurations for user accounts [src/models/settings.py:6-12]():

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `mark` | `str` | `""` | Custom identifier for organizing downloads |
| `url` | `str` | Required | Account URL or ID |
| `tab` | `str` | `"post"` | Content tab to download (post, like, favorite) |
| `earliest` | `str \| int \| float` | `""` | Filter: earliest creation time |
| `latest` | `str \| int \| float` | `""` | Filter: latest creation time |
| `enable` | `bool` | `True` | Enable/disable this account in batch operations |

The flexible timestamp types (`str | int | float`) allow various date format inputs that are parsed by the application layer.

**Sources:** [src/models/settings.py:6-12]()

### MixUrl Model

Defines batch download configurations for mix/collection content [src/models/settings.py:15-18]():

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `mark` | `str` | `""` | Custom identifier |
| `url` | `str` | Required | Mix/collection URL or ID |
| `enable` | `bool` | `True` | Enable/disable in batch operations |

**Sources:** [src/models/settings.py:15-18]()

### OwnerUrl Model

Stores account owner information for special operations [src/models/settings.py:21-27]():

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `mark` | `str` | `""` | Custom identifier |
| `url` | `str` | Required | Owner account URL |
| `uid` | `str` | `""` | Numeric user ID |
| `sec_uid` | `str` | `""` | Encrypted user ID |
| `nickname` | `str` | `""` | User's display name |

This model is used for operations requiring authenticated user context (e.g., downloading own favorites/collections).

**Sources:** [src/models/settings.py:21-27]()

### Browser Information Models

#### BrowserInfo Model

Stores Douyin-specific browser fingerprint data [src/models/settings.py:29-43]():

```python
class BrowserInfo(BaseModel):
    User_Agent: str = Field(default="", alias="User-Agent")
    pc_libra_divert: str = ""
    browser_language: str = ""
    browser_platform: str = ""
    browser_name: str = ""
    browser_version: str = ""
    engine_name: str = ""
    engine_version: str = ""
    os_name: str = ""
    os_version: str = ""
    webid: str = ""
```

The `User_Agent` field uses Pydantic's field alias to handle the hyphenated header name while maintaining Python naming conventions.

**Sources:** [src/models/settings.py:29-43]()

#### TikTokBrowserInfo Model

Stores TikTok-specific browser fingerprint data [src/models/settings.py:46-63]():

Fields include internationalization parameters (`app_language`, `language`, `region`, `priority_region`, `tz_name`, `webcast_language`) and device identifiers (`device_id`, `webid`).

**Sources:** [src/models/settings.py:46-63]()

### Settings Model Configuration

The `Settings` model includes custom Pydantic configuration [src/models/settings.py:104-113]():

```python
class Config:
    populate_by_name = True
    arbitrary_types_allowed = True
    json_encoders = {
        AccountUrl: lambda v: v.dict(),
        MixUrl: lambda v: v.dict(),
        OwnerUrl: lambda v: v.dict(),
        BrowserInfo: lambda v: v.dict(),
        TikTokBrowserInfo: lambda v: v.dict(),
    }
```

- `populate_by_name`: Allows field population using both field name and alias
- `arbitrary_types_allowed`: Permits custom types in model fields
- `json_encoders`: Defines serialization for nested model types

**Sources:** [src/models/settings.py:65-114]()

---

## API Response Models

Response models standardize the JSON response format for Web API mode (see [Web API](#4.2)). Both response models include computed timestamp fields.

### DataResponse Model

Used for endpoints returning data collections or metadata [src/models/response.py:6-16]():

| Field | Type | Description |
|-------|------|-------------|
| `message` | `str` | Human-readable status message |
| `data` | `dict \| list[dict] \| None` | Response payload (single object, list, or null) |
| `params` | `dict \| None` | Request parameters echo |
| `time` | `str` (computed) | ISO timestamp of response generation |

The `time` field is a computed property that automatically generates timestamps [src/models/response.py:11-15]():

```python
@computed_field
@property
def time(self) -> str:
    """格式化后的时间字符串"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
```

**Sources:** [src/models/response.py:6-16]()

### UrlResponse Model

Specialized response for endpoints returning single URLs (e.g., short URL expansion, live stream URLs) [src/models/response.py:18-27]():

| Field | Type | Description |
|-------|------|-------------|
| `message` | `str` | Status message |
| `url` | `str \| None` | Resolved URL |
| `params` | `dict \| None` | Request parameters |
| `time` | `str` (computed) | Response timestamp |

**Sources:** [src/models/response.py:18-28]()

### Response Model Usage

```mermaid
graph LR
    subgraph "API Endpoints"
        search_endpoint["/api/douyin/search"]
        detail_endpoint["/api/douyin/detail"]
        live_endpoint["/api/douyin/live"]
        shorturl_endpoint["/api/shorturl"]
    end
    
    subgraph "Response Models"
        DataResponse["DataResponse<br/>(data collections)"]
        UrlResponse["UrlResponse<br/>(URL results)"]
    end
    
    subgraph "Response Structure"
        data_json["{<br/>  message: str,<br/>  data: dict|list,<br/>  params: dict,<br/>  time: str<br/>}"]
        url_json["{<br/>  message: str,<br/>  url: str,<br/>  params: dict,<br/>  time: str<br/>}"]
    end
    
    search_endpoint --> DataResponse
    detail_endpoint --> DataResponse
    live_endpoint --> UrlResponse
    shorturl_endpoint --> UrlResponse
    
    DataResponse --> data_json
    UrlResponse --> url_json
```

**Sources:** [src/models/response.py:1-28]()

---

## Content Type Models

Content type models define request parameters for fetching specific content. These models extend `APIModel` base class and are used throughout the data acquisition pipeline (see [Data Acquisition Pipeline](#5)).

### Detail Models

The `Detail` model represents request parameters for fetching single post details [src/models/detail.py:4-6]():

```python
class Detail(APIModel):
    detail_id: str
```

The `DetailTikTok` model extends `Detail` for TikTok platform [src/models/detail.py:8-9]() with identical structure but separate type for platform dispatch.

**Sources:** [src/models/detail.py:1-10]()

### Platform-Specific Model Pairs

The codebase follows a consistent pattern of dual models for Douyin and TikTok platforms:

| Content Type | Douyin Model | TikTok Model | Purpose |
|--------------|--------------|--------------|---------|
| Post Details | `Detail` | `DetailTikTok` | Single post fetching |
| User Accounts | `Account` | `AccountTiktok` | Account data and post lists |
| Mixes/Collections | `Mix` | `MixTikTok` | Collection content fetching |
| Live Streams | `Live` | `LiveTikTok` | Live stream URL extraction |

These dual models enable type-safe platform dispatch throughout the system while maintaining symmetric API interfaces (see [Dual-Platform Architecture](#2.3)).

**Sources:** [src/models/__init__.py:10-36](), [src/models/detail.py:1-10]()

### Comment and Reply Models

`Comment` and `Reply` models (imported in [src/models/__init__.py:12-13]()) define parameters for fetching comment threads. While not shown in provided files, these models likely contain fields like `item_id`, `cursor`, and `count` for pagination.

**Sources:** [src/models/__init__.py:12-13]()

---

## Utility Models

### ShortUrl Model

The `ShortUrl` model defines parameters for short URL expansion [src/models/share.py:4-6]():

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `text` | `str` | Required | Short URL to expand |
| `proxy` | `str` | `""` | Optional proxy for URL resolution |

This model is used by link extraction utilities to resolve platform short links (e.g., `v.douyin.com/*`, `vm.tiktok.com/*`) to full URLs before ID extraction.

**Sources:** [src/models/share.py:1-7]()

---

## Validation and Type Safety

### Field Validation Patterns

The codebase employs several Pydantic validation patterns:

#### 1. Range Validation via Field Constraints

```python
pages: int = Field(1, gt=0)          # Must be > 0
offset: int = Field(0, ge=0)         # Must be ≥ 0
count: int = Field(10, ge=5)         # Must be ≥ 5
```

**Sources:** [src/models/search.py:17-28]()

#### 2. Literal Types for Enumerated Values

```python
channel: Literal[0,] = 0                           # Only 0 allowed
sort_type: Literal[0, 1, 2] = 0                   # One of 0, 1, 2
publish_time: Literal[0, 1, 7, 180] = 0           # Specific values
```

This provides compile-time type checking and runtime validation for fixed value sets.

**Sources:** [src/models/search.py:39-50]()

#### 3. Custom Field Validators

```python
@field_validator("keyword", mode="before")
@classmethod
def keyword_validator(cls, v):
    if not v:
        raise ValueError(_("keyword 参数无效"))
    return v
```

Custom validators run before type coercion (`mode="before"`) or after (`mode="after"`) for complex validation logic.

**Sources:** [src/models/search.py:30-35]()

#### 4. Type Coercion Validators

```python
@field_validator("sort_type", "publish_time", mode="before")
@classmethod
def val_number(cls, value: str | int) -> int:
    return int(value) if isinstance(value, str) else value
```

These validators normalize input types, accepting flexible input while guaranteeing consistent output types.

**Sources:** [src/models/search.py:108-113]()

### Validation Flow

```mermaid
graph TB
    input["Raw Input Data<br/>(dict, JSON, form data)"]
    
    subgraph "Pydantic Validation Pipeline"
        parse["1. Parse Input<br/>(JSON decode)"]
        before_val["2. Before Validators<br/>(mode='before')"]
        type_coerce["3. Type Coercion<br/>(str → int, etc)"]
        after_val["4. After Validators<br/>(mode='after')"]
        field_const["5. Field Constraints<br/>(gt, ge, lt, le)"]
    end
    
    success["Valid Model Instance"]
    error["ValidationError<br/>(with field details)"]
    
    input --> parse
    parse --> before_val
    before_val --> type_coerce
    type_coerce --> after_val
    after_val --> field_const
    
    field_const -->|Valid| success
    field_const -->|Invalid| error
    before_val -->|Invalid| error
    type_coerce -->|Invalid| error
    after_val -->|Invalid| error
```

**Sources:** [src/models/search.py:30-113]()

---

## Model Usage Patterns

### API Endpoint Request Validation

Web API endpoints use models for automatic request validation (see [Web API](#4.2)):

```python
@router.post("/search/general")
async def search_general(params: GeneralSearch):
    # params is guaranteed to be valid GeneralSearch instance
    # All fields validated, types coerced, constraints checked
    pass
```

### Settings File Loading

The `Settings` model validates configuration file structure during application initialization:

```python
# Load and validate settings.json
settings_dict = json.load(settings_file)
settings = Settings(**settings_dict)  # Raises ValidationError if invalid
```

This ensures configuration errors are caught at startup rather than runtime.

### Type-Safe Platform Dispatch

Platform-specific model pairs enable type-safe dispatch:

```python
def fetch_detail(params: Detail) -> dict:
    # Douyin implementation
    pass

def fetch_detail_tiktok(params: DetailTikTok) -> dict:
    # TikTok implementation
    pass

# Type checker ensures correct model for each function
```

**Sources:** [src/models/__init__.py:1-36](), [src/models/detail.py:1-10]()

### Serialization and Deserialization

Models provide automatic JSON serialization:

```python
# Model to JSON
response = DataResponse(message="Success", data=results, params=request_params)
json_str = response.model_dump_json()

# JSON to model
model = Settings.model_validate_json(json_str)
```

Custom JSON encoders in [src/models/settings.py:107-113]() handle nested model serialization for complex configuration structures.

**Sources:** [src/models/settings.py:104-113](), [src/models/response.py:1-28]()

---

## Integration Points

The models integrate with multiple system components:

| Component | Model Usage | Reference |
|-----------|-------------|-----------|
| **Web API** | Request validation, response serialization | [Web API](#4.2) |
| **Configuration System** | Settings validation, structure definition | [Configuration System](#2.2) |
| **API Clients** | Request parameter construction | [API Request System](#5.2) |
| **Link Extractors** | URL parsing and validation | [Link Extraction](#5.1) |
| **Data Extractors** | Response data typing | [Data Extraction](#5.3) |

**Sources:** [src/models/__init__.py:1-36]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/custom/__init__.py](src/custom/__init__.py)
- [src/custom/function.py](src/custom/function.py)
- [src/custom/internal.py](src/custom/internal.py)
- [src/custom/static.py](src/custom/static.py)

</details>



## Purpose and Scope

This document provides technical documentation for the advanced capabilities of DouK-Downloader that extend beyond basic data acquisition and downloading. These features enable fine-grained control over system behavior, including proxy configuration, internationalization support, request throttling, error handling strategies, and extensive configuration options.

For information about:
- Basic configuration management, see [Configuration System](#2.2)
- Authentication mechanisms, see [Authentication and Token Management](#3)
- Download management, see [Content Downloading](#6)
- Data persistence strategies, see [Data Management](#7)

---

## System Overview

The advanced features system is built around three primary modules located in `src/custom/`:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `function.py` | Runtime behavior customization | Request throttling, error handling, custom filtering |
| `static.py` | User-configurable constants | Thread limits, server settings, color schemes |
| `internal.py` | System-level constants | Headers, version info, file signatures |

These modules provide hooks for customizing system behavior without modifying core application logic, enabling users to adapt the system to specific use cases and operational constraints.

**Sources:** [src/custom/function.py:1-68](), [src/custom/static.py:1-58](), [src/custom/internal.py:1-116]()

---

## Advanced Features Architecture

The following diagram illustrates how advanced features integrate with the core system components:

```mermaid
graph TB
    subgraph "Core Application Layer"
        MAIN["TikTokDownloader<br/>Main Orchestrator"]
        PARAM["Parameter<br/>Runtime Configuration"]
        DOWNLOADER["Downloader<br/>File Download Manager"]
        API["API/APITikTok<br/>Request Handlers"]
    end
    
    subgraph "Advanced Features - src/custom/"
        FUNCTION["function.py<br/>Runtime Behavior"]
        STATIC["static.py<br/>User Constants"]
        INTERNAL["internal.py<br/>System Constants"]
    end
    
    subgraph "Function Hooks"
        WAIT["wait()<br/>Request Throttling"]
        SUSPEND["suspend()<br/>Batch Pause"]
        FILTER["condition_filter()<br/>Custom Rules"]
        FAILURE["failure_handling()<br/>Error Strategy"]
        VALIDATE["is_valid_token()<br/>Token Validation"]
    end
    
    subgraph "Static Configuration"
        WORKERS["MAX_WORKERS<br/>Thread Pool Size"]
        SERVER["SERVER_HOST/PORT<br/>API Server Config"]
        COOKIE["COOKIE_UPDATE_INTERVAL<br/>Refresh Timer"]
        COLORS["MASTER/PROMPT/ERROR<br/>UI Color Scheme"]
        SIGNATURES["FILE_SIGNATURES<br/>Type Detection"]
    end
    
    subgraph "Internal Constants"
        HEADERS["PARAMS_HEADERS<br/>DATA_HEADERS<br/>DOWNLOAD_HEADERS"]
        VERSION["VERSION_MAJOR<br/>VERSION_MINOR<br/>VERSION_BETA"]
        INDICES["VIDEO_INDEX<br/>IMAGE_INDEX<br/>MUSIC_INDEX"]
        PATHS["PROJECT_ROOT<br/>REPOSITORY<br/>DOCUMENTATION_URL"]
    end
    
    MAIN --> PARAM
    MAIN --> API
    MAIN --> DOWNLOADER
    
    API --> WAIT
    API --> FILTER
    API --> FAILURE
    
    DOWNLOADER --> WORKERS
    DOWNLOADER --> SIGNATURES
    
    PARAM --> SERVER
    PARAM --> COOKIE
    PARAM --> VALIDATE
    
    API --> HEADERS
    MAIN --> VERSION
    MAIN --> PATHS
    
    WAIT --> FUNCTION
    SUSPEND --> FUNCTION
    FILTER --> FUNCTION
    FAILURE --> FUNCTION
    VALIDATE --> FUNCTION
    
    WORKERS --> STATIC
    SERVER --> STATIC
    COOKIE --> STATIC
    COLORS --> STATIC
    SIGNATURES --> STATIC
    
    HEADERS --> INTERNAL
    VERSION --> INTERNAL
    INDICES --> INTERNAL
    PATHS --> INTERNAL
```

**Sources:** [src/custom/__init__.py:1-73](), [src/custom/function.py:1-68](), [src/custom/static.py:1-58](), [src/custom/internal.py:1-116]()

---

## Request Throttling and Rate Limiting

### Wait Function

The `wait()` function implements request throttling to avoid overwhelming platform APIs and triggering rate limits. Located at [src/custom/function.py:10-19](), it provides three configurable strategies:

```python
async def wait() -> None:
    # Strategy 1: Random delay (default, currently active)
    await sleep(randint(5, 20) * 0.1)  # 0.5-2.0 seconds
    
    # Strategy 2: Fixed delay (commented out)
    # await sleep(1)
    
    # Strategy 3: No delay (commented out)
    # pass
```

This function is called between API requests during data acquisition operations. Users can modify the delay strategy by commenting/uncommenting the appropriate line to match their operational requirements.

**Integration Points:**
- Called by `API` and `APITikTok` classes after each request
- Does not affect file download operations (handled separately by `Downloader`)
- Only throttles metadata acquisition requests

### Suspend Function

The `suspend()` function [src/custom/function.py:42-62]() implements batch processing pause logic for large-scale data collection operations:

```python
async def suspend(count: int, console: "ColorfulConsole") -> None:
    batches = 10  # Process 10 accounts/mixes before pausing
    if not count % batches:
        rest_time = 60 * 5  # Pause for 5 minutes
        console.print(
            _("Program has processed {batches} items, pausing for {rest_time} seconds...").format(
                batches=batches, rest_time=rest_time
            ),
        )
        await sleep(rest_time)
```

**Parameters:**
- `count`: Current number of processed accounts or mixes
- `console`: ColorfulConsole instance for user notification

**Use Cases:**
- Batch downloading account works (mode: account posts/likes/favorites)
- Batch downloading mix collections
- Preventing IP/account restrictions during intensive operations

**Configuration:**
- `batches`: Number of items to process before pausing (default: 10)
- `rest_time`: Pause duration in seconds (default: 300 = 5 minutes)

**Sources:** [src/custom/function.py:10-62](), [README.md:209-210]()

---

## Custom Work Filtering

### Condition Filter Function

The `condition_filter()` function [src/custom/function.py:32-39]() enables custom filtering rules for downloaded works based on metadata criteria:

```python
def condition_filter(data: dict) -> bool:
    """
    Custom work filtering rules
    Return False to exclude, True to include
    """
    # Example: Filter low-resolution videos
    # if data["ratio"] in ("720p", "540p"):
    #     return False
    return True
```

**Available Metadata Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `ratio` | str | Video resolution (e.g., "1080p", "720p", "540p") |
| `type` | str | Content type ("video", "image", "live") |
| `create_time` | int | Publication timestamp |
| `digg_count` | int | Like count |
| `comment_count` | int | Comment count |
| `share_count` | int | Share count |
| `collect_count` | int | Collection count |
| `duration` | int | Video duration in milliseconds |

**Example Use Cases:**

```python
# Filter by engagement metrics
def condition_filter(data: dict) -> bool:
    return data["digg_count"] >= 1000 and data["comment_count"] >= 50

# Filter by content type
def condition_filter(data: dict) -> bool:
    return data["type"] == "video"  # Exclude images

# Filter by video duration
def condition_filter(data: dict) -> bool:
    return data.get("duration", 0) >= 60000  # At least 60 seconds
```

**Integration:** This filter is applied after date filtering but before download queue insertion, enabling fine-grained content selection without downloading unwanted files.

**Sources:** [src/custom/function.py:32-39](), [README.md:69]()

---

## Error Handling Strategies

### Failure Handling Function

The `failure_handling()` function [src/custom/function.py:22-29]() determines system behavior when data acquisition fails during batch operations:

```python
def failure_handling() -> bool:
    """Batch download mode failure strategy"""
    # Strategy 1: Always continue (default)
    return True
    
    # Strategy 2: Prompt user
    # return bool(input(_("Continue processing? (Enter to stop): ")))
    
    # Strategy 3: Stop immediately
    # return False
```

**Return Values:**
- `True`: Continue processing remaining accounts/mixes
- `False`: Stop batch operation immediately

**Applicable Modes:**
- Batch download account works (posts, likes, favorites, collections)
- Batch download mix/collection works

**Failure Scenarios:**
- Network timeout or connection errors
- Authentication failures (expired Cookie)
- Rate limiting or account restrictions
- Invalid account IDs or mix IDs
- API response parsing errors

**Configuration Strategy Selection:**

| Strategy | Use Case | Risk Level |
|----------|----------|------------|
| Always continue | Unattended operations, large batch jobs | Low - may accumulate errors |
| Prompt user | Interactive sessions, testing | Medium - requires user presence |
| Stop immediately | Critical operations, data validation | High - may leave incomplete results |

**Sources:** [src/custom/function.py:22-29](), [README.md:209]()

---

## Token Validation

The `is_valid_token()` function [src/custom/function.py:65-67]() provides authentication validation for Web API and Web UI modes:

```python
def is_valid_token(token: str) -> bool:
    """Web API/UI token validation"""
    return True  # Default: accept all tokens
```

**Integration Points:**
- Web API Server (`APIServer` class) - validates `token` header on each request
- Web UI mode - validates session tokens (when enabled)

**Custom Implementation Examples:**

```python
# Static token validation
def is_valid_token(token: str) -> bool:
    VALID_TOKENS = {"secret_token_123", "api_key_456"}
    return token in VALID_TOKENS

# Token expiration validation
from time import time
def is_valid_token(token: str) -> bool:
    try:
        _, timestamp = token.split("_")
        return (time() - int(timestamp)) < 86400  # 24 hour expiry
    except:
        return False

# External validation
import requests
def is_valid_token(token: str) -> bool:
    response = requests.post("https://auth.example.com/validate", json={"token": token})
    return response.status_code == 200
```

**Security Considerations:**
- Default implementation accepts all tokens (insecure for production)
- Should be customized when deploying to public servers
- Tokens are transmitted in request headers (use HTTPS in production)

**Sources:** [src/custom/function.py:65-68](), [README.md:66]()

---

## Static Configuration Constants

### Thread Pool Configuration

[src/custom/static.py:1-2]()

```python
MAX_WORKERS = 4  # Concurrent download tasks
```

Controls the maximum number of simultaneous file downloads. Does not affect live stream downloads (single-threaded). Optimal values depend on:
- Available network bandwidth
- System memory and CPU capacity
- Platform rate limits

Typical ranges: 2-8 workers for consumer connections, 8-16 for high-bandwidth servers.

### Text Replacement Rules

[src/custom/static.py:4-7]()

```python
TEXT_REPLACEMENT = {
    " ": " ",  # Replace full-width space with half-width
}
```

Defines character replacement rules for file names and metadata. Applied to:
- Account nicknames
- Work titles and descriptions
- Custom marks
- File/folder names

Common additions:
```python
TEXT_REPLACEMENT = {
    " ": " ",
    "/": "-",    # Replace path separators
    "\\": "-",
    ":": "：",   # Replace colon with full-width variant
    "*": "＊",
    "?": "？",
    "<": "＜",
    ">": "＞",
    "|": "｜",
    '"': "'",
}
```

### Server Configuration

[src/custom/static.py:9-13]()

```python
SERVER_HOST = "0.0.0.0"  # Listen on all interfaces
SERVER_PORT = 5555       # Default port
```

**SERVER_HOST options:**
- `"127.0.0.1"`: Local access only (secure default)
- `"0.0.0.0"`: All network interfaces (LAN/WAN access)
- Specific IP: Bind to single interface

**SERVER_PORT:** Any available port (1024-65535 recommended for non-root)

Affects Web API mode and Web UI mode (when enabled).

### Cookie Refresh Interval

[src/custom/static.py:15-16]()

```python
COOKIE_UPDATE_INTERVAL = 15 * 60  # 15 minutes
```

Controls automatic Cookie refresh frequency for maintaining authentication tokens (`msToken`, `tt_wid`). Background thread regenerates tokens at this interval to prevent expiration during long-running operations.

### Color Scheme Configuration

[src/custom/static.py:18-26]()

```python
MASTER = "b #fff200"          # Yellow - main prompts
PROMPT = "b turquoise2"       # Cyan - user input prompts
GENERAL = "b bright_white"    # White - general text
PROGRESS = "b bright_magenta" # Magenta - progress indicators
ERROR = "b bright_red"        # Red - error messages
WARNING = "b bright_yellow"   # Yellow - warnings
INFO = "b bright_green"       # Green - success messages
DEBUG = "b dark_orange"       # Orange - debug output
```

Color format: `"[style] color"` where:
- `b` = bold
- Color can be: standard name, Hex (`#RRGGBB`), RGB (`rgb(r,g,b)`)

### File Signature Detection

[src/custom/static.py:28-57]()

File integrity verification uses binary signature matching:

```python
FILE_SIGNATURES: tuple[tuple[int, bytes, str], ...] = (
    # (offset, signature_bytes, extension)
    (0, b"\xff\xd8\xff", "jpg"),
    (0, b"\x89\x50\x4e\x47\x0d\x0a\x1a\x0a", "png"),
    (4, b"\x66\x74\x79\x70\x61\x76\x69\x66", "avif"),
    (8, b"\x57\x45\x42\x50", "webp"),
    (4, b"\x66\x74\x79\x70\x4d\x53\x4e\x56", "mp4"),
    # ... additional signatures
)
```

**Signature Structure:**
- **Offset:** Byte position in file where signature appears
- **Signature:** Hex byte sequence (magic number)
- **Extension:** File extension corresponding to signature

**Usage:** The `Downloader` class validates downloaded files by:
1. Reading first `FILE_SIGNATURES_LENGTH` bytes
2. Matching against known signatures at specified offsets
3. Retrying download if signature doesn't match expected type
4. Preventing partial/corrupted file persistence

**Sources:** [src/custom/static.py:1-58]()

---

## Internal System Constants

### Version Information

[src/custom/internal.py:5-16]()

```python
VERSION_MAJOR = 5
VERSION_MINOR = 8
VERSION_BETA = True
__VERSION__ = "5.8.beta"
PROJECT_NAME = "DouK-Downloader V5.8 Beta"

REPOSITORY = "https://github.com/JoeanAmier/TikTokDownloader"
LICENCE = "GNU General Public License v3.0"
DOCUMENTATION_URL = "https://github.com/JoeanAmier/TikTokDownloader/wiki/Documentation"
RELEASES = "https://github.com/JoeanAmier/TikTokDownloader/releases/latest"
```

Used for:
- Update checking against latest release
- User agent string generation
- Logging and diagnostics
- Disclaimer display

### HTTP Headers Configuration

The system defines multiple header templates for different request types:

**Parameter Request Headers** [src/custom/internal.py:54-63]()
```python
PARAMS_HEADERS = {
    "Accept": "*/*",
    "Accept-Encoding": "*/*",
    "Content-Type": "text/plain;charset=UTF-8",
    "Referer": "https://www.douyin.com/?recommend=1",
    "User-Agent": USERAGENT,
}
PARAMS_HEADERS_TIKTOK = PARAMS_HEADERS | {"Referer": REFERER_TIKTOK}
```
Used for: Signature generation requests (ABogus, XBogus)

**Data Request Headers** [src/custom/internal.py:64-72]()
```python
DATA_HEADERS = {
    "Accept": "*/*",
    "Accept-Encoding": "*/*",
    "Referer": REFERER,
    "User-Agent": USERAGENT,
}
DATA_HEADERS_TIKTOK = DATA_HEADERS | {"Referer": REFERER_TIKTOK}
```
Used for: API data requests (account info, work details, etc.)

**Download Headers** [src/custom/internal.py:73-81]()
```python
DOWNLOAD_HEADERS = {
    "Accept": "*/*",
    "Range": "bytes=0-",
    "Referer": REFERER,
    "User-Agent": USERAGENT,
}
DOWNLOAD_HEADERS_TIKTOK = DOWNLOAD_HEADERS | {"Referer": REFERER_TIKTOK}
```
Used for: File downloads (videos, images, music)

**Header Design Pattern:**
- Base headers for Douyin platform
- Extended headers for TikTok (different Referer)
- Separate templates for different operation types
- `Range` header enables resume capability

### Response Data Indices

[src/custom/internal.py:91-113]()

```python
VIDEO_INDEX: int = -1              # Last element (Douyin)
VIDEO_TIKTOK_INDEX: int = 0        # First element (TikTok)
IMAGE_INDEX: int = -1              # Last image URL
DYNAMIC_COVER_INDEX: int = -1      # Animated cover
STATIC_COVER_INDEX: int = -1       # Static cover
MUSIC_INDEX: int = -1              # Audio URL
LIVE_COVER_INDEX: int = -1         # Live stream thumbnail
```

These constants define array indices for extracting URLs from API responses. Platform differences:
- **Douyin:** Typically uses last element (`-1`) for highest quality
- **TikTok:** Uses first element (`0`) for original quality

Applied by `Extractor` class during data normalization to handle platform-specific response structures.

### Network Configuration

[src/custom/internal.py:41-42]()

```python
RETRY = 5       # Maximum retry attempts for failed requests
TIMEOUT = 10    # Request timeout in seconds
```

Global defaults for HTTP operations. Applied to:
- API data requests
- File downloads
- Signature generation requests

**Sources:** [src/custom/internal.py:1-116]()

---

## Configuration Hierarchy Diagram

```mermaid
graph TB
    subgraph "Configuration Sources"
        SETTINGS["settings.json<br/>User Settings"]
        FUNCTION["function.py<br/>Behavior Hooks"]
        STATIC["static.py<br/>User Constants"]
        INTERNAL["internal.py<br/>System Constants"]
    end
    
    subgraph "Runtime Behaviors"
        WAIT_IMPL["wait()<br/>Request Delays"]
        SUSPEND_IMPL["suspend()<br/>Batch Pausing"]
        FILTER_IMPL["condition_filter()<br/>Content Filtering"]
        FAILURE_IMPL["failure_handling()<br/>Error Strategy"]
        TOKEN_IMPL["is_valid_token()<br/>Auth Validation"]
    end
    
    subgraph "User Constants"
        MAX_WORKERS_VAL["MAX_WORKERS=4<br/>Thread Pool"]
        SERVER_CFG["SERVER_HOST=0.0.0.0<br/>SERVER_PORT=5555"]
        COOKIE_INT["COOKIE_UPDATE_INTERVAL<br/>15 minutes"]
        COLORS_CFG["UI Color Scheme<br/>MASTER/PROMPT/ERROR"]
        SIGS["FILE_SIGNATURES<br/>Type Detection"]
        TEXT_REPL["TEXT_REPLACEMENT<br/>Character Rules"]
    end
    
    subgraph "System Constants"
        VERSION_INFO["VERSION_MAJOR=5<br/>VERSION_MINOR=8"]
        HEADERS_CFG["PARAMS_HEADERS<br/>DATA_HEADERS<br/>DOWNLOAD_HEADERS"]
        RETRY_CFG["RETRY=5<br/>TIMEOUT=10"]
        INDICES_CFG["VIDEO_INDEX=-1<br/>IMAGE_INDEX=-1"]
        PATHS_CFG["PROJECT_ROOT<br/>REPOSITORY<br/>RELEASES"]
    end
    
    subgraph "Application Components"
        PARAM_CLASS["Parameter<br/>Runtime Config"]
        API_CLASS["API/APITikTok<br/>Request Manager"]
        DOWNLOADER_CLASS["Downloader<br/>File Manager"]
        CONSOLE_CLASS["ColorfulConsole<br/>UI Manager"]
        SERVER_CLASS["APIServer<br/>Web API"]
    end
    
    FUNCTION --> WAIT_IMPL
    FUNCTION --> SUSPEND_IMPL
    FUNCTION --> FILTER_IMPL
    FUNCTION --> FAILURE_IMPL
    FUNCTION --> TOKEN_IMPL
    
    STATIC --> MAX_WORKERS_VAL
    STATIC --> SERVER_CFG
    STATIC --> COOKIE_INT
    STATIC --> COLORS_CFG
    STATIC --> SIGS
    STATIC --> TEXT_REPL
    
    INTERNAL --> VERSION_INFO
    INTERNAL --> HEADERS_CFG
    INTERNAL --> RETRY_CFG
    INTERNAL --> INDICES_CFG
    INTERNAL --> PATHS_CFG
    
    WAIT_IMPL --> API_CLASS
    SUSPEND_IMPL --> API_CLASS
    FILTER_IMPL --> API_CLASS
    FAILURE_IMPL --> API_CLASS
    TOKEN_IMPL --> SERVER_CLASS
    
    MAX_WORKERS_VAL --> DOWNLOADER_CLASS
    SERVER_CFG --> SERVER_CLASS
    COOKIE_INT --> PARAM_CLASS
    COLORS_CFG --> CONSOLE_CLASS
    SIGS --> DOWNLOADER_CLASS
    TEXT_REPL --> PARAM_CLASS
    
    VERSION_INFO --> PARAM_CLASS
    HEADERS_CFG --> API_CLASS
    RETRY_CFG --> API_CLASS
    INDICES_CFG --> API_CLASS
    PATHS_CFG --> PARAM_CLASS
    
    SETTINGS --> PARAM_CLASS
```

**Sources:** [src/custom/__init__.py:1-73](), [src/custom/function.py:1-68](), [src/custom/static.py:1-58](), [src/custom/internal.py:1-116]()

---

## Integration with Core Components

### API Request Integration

The `API` and `APITikTok` classes integrate advanced features at multiple points:

1. **Pre-request:** Call `wait()` for throttling [src/custom/function.py:10-19]()
2. **Request execution:** Use headers from `PARAMS_HEADERS`, `DATA_HEADERS` [src/custom/internal.py:54-72]()
3. **Response parsing:** Apply indices from `VIDEO_INDEX`, `IMAGE_INDEX`, etc. [src/custom/internal.py:91-113]()
4. **Post-processing:** Apply `condition_filter()` to results [src/custom/function.py:32-39]()
5. **Error handling:** Call `failure_handling()` on failures [src/custom/function.py:22-29]()
6. **Batch operations:** Call `suspend()` periodically [src/custom/function.py:42-62]()

### Downloader Integration

The `Downloader` class uses:

1. **Thread pool sizing:** `MAX_WORKERS` constant [src/custom/static.py:2]()
2. **Request headers:** `DOWNLOAD_HEADERS` / `DOWNLOAD_HEADERS_TIKTOK` [src/custom/internal.py:73-81]()
3. **Retry logic:** `RETRY` constant [src/custom/internal.py:41]()
4. **File validation:** `FILE_SIGNATURES` tuple [src/custom/static.py:29-54]()
5. **Name sanitization:** `TEXT_REPLACEMENT` dict [src/custom/static.py:5-7]()

### Parameter Integration

The `Parameter` class uses:

1. **Cookie refresh:** `COOKIE_UPDATE_INTERVAL` for background thread [src/custom/static.py:16]()
2. **Version info:** `VERSION_MAJOR`, `VERSION_MINOR` for update checking [src/custom/internal.py:5-7]()
3. **Project paths:** `PROJECT_ROOT`, `REPOSITORY`, `RELEASES` [src/custom/internal.py:3-16]()

### API Server Integration

The `APIServer` class (Web API mode) uses:

1. **Server binding:** `SERVER_HOST`, `SERVER_PORT` [src/custom/static.py:10-13]()
2. **Token validation:** `is_valid_token()` for authentication [src/custom/function.py:65-67]()

---

## Customization Workflow

### Step 1: Identify Customization Point

Determine which behavior to modify:

| Requirement | Customization Point | File |
|-------------|---------------------|------|
| Change request delay | Modify `wait()` function | `function.py` |
| Adjust thread count | Change `MAX_WORKERS` | `static.py` |
| Filter by engagement | Implement `condition_filter()` | `function.py` |
| Custom error handling | Modify `failure_handling()` | `function.py` |
| Server configuration | Change `SERVER_HOST`/`PORT` | `static.py` |
| API authentication | Implement `is_valid_token()` | `function.py` |

### Step 2: Edit Configuration File

Locate the relevant file in `src/custom/`:
- `function.py` - Runtime behavior hooks
- `static.py` - User-configurable constants
- `internal.py` - System constants (modify with caution)

### Step 3: Test Changes

After modification:
1. Restart the application (configuration is loaded at startup)
2. Test affected functionality
3. Monitor console output for errors
4. Verify behavior matches expectations

### Step 4: Document Custom Configuration

For team deployments, document:
- Modified files and specific changes
- Rationale for customization
- Expected behavior differences
- Any dependencies or side effects

---

## Advanced Configuration Examples

### Example 1: High-Throughput Configuration

For servers with high bandwidth and no rate limit concerns:

```python
# static.py
MAX_WORKERS = 16  # Increase concurrent downloads

# function.py
async def wait() -> None:
    pass  # Disable request throttling

async def suspend(count: int, console: "ColorfulConsole") -> None:
    pass  # Disable batch pausing
```

### Example 2: Conservative Configuration

For avoiding detection/rate limits:

```python
# static.py
MAX_WORKERS = 2  # Reduce concurrent connections

# function.py
async def wait() -> None:
    await sleep(randint(20, 40) * 0.1)  # 2-4 second delays

async def suspend(count: int, console: "ColorfulConsole") -> None:
    batches = 5
    if not count % batches:
        rest_time = 60 * 10  # 10 minute pause every 5 items
        # ... rest of implementation
```

### Example 3: Quality-Focused Configuration

For downloading only high-quality content:

```python
# function.py
def condition_filter(data: dict) -> bool:
    # Minimum engagement thresholds
    if data["digg_count"] < 10000:
        return False
    if data["comment_count"] < 100:
        return False
    
    # Video quality requirements
    if data.get("ratio") in ("720p", "540p", "360p"):
        return False
    
    # Duration requirements (videos only)
    if data["type"] == "video" and data.get("duration", 0) < 30000:
        return False  # Skip videos under 30 seconds
    
    return True
```

### Example 4: Production API Server

For secure public deployment:

```python
# static.py
SERVER_HOST = "0.0.0.0"  # Listen on all interfaces
SERVER_PORT = 8080       # Standard HTTP alternate port

# function.py
import hmac
import hashlib
from time import time

SECRET_KEY = "your-secret-key-here"

def is_valid_token(token: str) -> bool:
    try:
        # Expected format: timestamp.signature
        timestamp_str, signature = token.split(".")
        timestamp = int(timestamp_str)
        
        # Check expiration (24 hours)
        if (time() - timestamp) > 86400:
            return False
        
        # Verify HMAC signature
        expected = hmac.new(
            SECRET_KEY.encode(),
            timestamp_str.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected)
    except:
        return False
```

**Sources:** [src/custom/function.py:1-68](), [src/custom/static.py:1-58]()

---

## Summary

The advanced features system provides extensive customization capabilities through three primary modules:

1. **function.py** - Runtime behavior hooks for request throttling, error handling, and custom filtering
2. **static.py** - User-configurable constants for threads, server, UI, and file operations
3. **internal.py** - System-level constants for headers, versions, indices, and network settings

These modules enable users to adapt DouK-Downloader to diverse operational requirements without modifying core application code, supporting use cases from conservative personal use to high-throughput server deployments.

For detailed information about specific subsystems:
- Proxy configuration: see [Proxy Configuration](#8.1)
- Internationalization: see [Internationalization](#8.2)
- Rate limiting details: see [Rate Limiting and Retry](#8.3)
- Error handling patterns: see [Error Handling](#8.4)
- Complete constants reference: see [Constants and Configuration](#8.5)

---

# Page: Proxy Configuration

# Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/interface/template.py](src/interface/template.py)

</details>



## Purpose and Scope

This document describes the proxy configuration system in TikTokDownloader, which enables users to route HTTP requests through proxy servers when accessing Douyin and TikTok platforms. The system supports platform-specific proxy settings, automatic proxy validation, and runtime proxy management.

For information about general network configuration and HTTP clients, see [Configuration System](#2.2). For details on authentication and request signing, see [Authentication and Token Management](#3).

---

## Overview

TikTokDownloader implements a comprehensive proxy system that:

- Supports separate proxy configurations for Douyin and TikTok platforms
- Validates proxy connectivity before use
- Conditionally routes requests through proxy or direct connections
- Enables runtime proxy updates without restarting the application
- Supports HTTP, HTTPS, and SOCKS proxy protocols

```mermaid
graph TB
    subgraph "Configuration Layer"
        SETTINGS["settings.json<br/>proxy/proxy_tiktok"]
        PARAM["Parameter Class<br/>__check_proxy()"]
    end
    
    subgraph "Validation Layer"
        TEST["Proxy Testing<br/>httpx.get()"]
        TIMEOUT["Timeout Handler<br/>TIMEOUT=10s"]
        ERROR["Error Handler<br/>RequestError/HTTPStatusError"]
    end
    
    subgraph "Client Layer"
        CLIENT_DY["HTTPX AsyncClient<br/>self.client<br/>Douyin Proxy"]
        CLIENT_TK["HTTPX AsyncClient<br/>self.client_tiktok<br/>TikTok Proxy"]
    end
    
    subgraph "Request Routing"
        API_DY["API.request_data()<br/>Douyin Requests"]
        API_TK["APITikTok.request_data()<br/>TikTok Requests"]
        PROXY_CHECK{"self.proxy<br/>exists?"}
        GET_PROXY["request_data_get_proxy()<br/>httpx.get with proxy"]
        GET_DIRECT["request_data_get()<br/>AsyncClient.get"]
        POST_PROXY["request_data_post_proxy()<br/>httpx.post with proxy"]
        POST_DIRECT["request_data_post()<br/>AsyncClient.post"]
    end
    
    SETTINGS --> PARAM
    PARAM --> TEST
    TEST --> TIMEOUT
    TEST --> ERROR
    ERROR --> PARAM
    
    PARAM --> CLIENT_DY
    PARAM --> CLIENT_TK
    
    API_DY --> PROXY_CHECK
    PROXY_CHECK -->|True| GET_PROXY
    PROXY_CHECK -->|True| POST_PROXY
    PROXY_CHECK -->|False| GET_DIRECT
    PROXY_CHECK -->|False| POST_DIRECT
    
    CLIENT_DY --> GET_DIRECT
    CLIENT_DY --> POST_DIRECT
    
    style SETTINGS fill:#f9f9f9
    style PARAM fill:#f9f9f9
    style PROXY_CHECK fill:#f9f9f9
```

**Proxy Configuration and Request Routing Flow**

Sources: [src/config/parameter.py:65-110](), [src/interface/template.py:66-98](), [src/interface/template.py:241-297]()

---

## Configuration File Structure

Proxy settings are defined in `settings.json` with separate parameters for each platform:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `proxy` | `string` | `""` | Proxy URL for Douyin platform requests |
| `proxy_tiktok` | `string` | `""` | Proxy URL for TikTok platform requests |

### Configuration Example

```json
{
  "proxy": "http://127.0.0.1:7890",
  "proxy_tiktok": "socks5://127.0.0.1:1080",
  "douyin_platform": true,
  "tiktok_platform": true
}
```

The system supports multiple proxy URL formats:
- HTTP: `http://host:port`
- HTTPS: `https://host:port`
- SOCKS5: `socks5://host:port`
- With authentication: `http://user:pass@host:port`

**Important**: Proxy configuration only takes effect when the corresponding platform is enabled (`douyin_platform` or `tiktok_platform`). If a platform is disabled, proxy validation is skipped.

Sources: [src/config/settings.py:79-80](), [README.md:214]()

---

## Proxy Validation and Testing

The `Parameter` class performs automatic proxy validation during initialization and when proxy settings are updated at runtime.

```mermaid
sequenceDiagram
    participant INIT as Parameter.__init__
    participant CHECK as __check_proxy()
    participant TEST as httpx.get()
    participant TARGET as Target Platform
    participant LOG as Logger
    
    INIT->>CHECK: proxy string + enable flag
    CHECK->>CHECK: Validate proxy format
    
    alt Proxy is enabled and set
        CHECK->>TEST: GET request with proxy
        TEST->>TARGET: https://www.douyin.com/?recommend=1
        
        alt Success (200 OK)
            TARGET-->>TEST: Response
            TEST-->>CHECK: Success
            CHECK->>LOG: "代理测试成功"
            CHECK-->>INIT: proxy string
        else Timeout
            TEST-->>CHECK: TimeoutException
            CHECK->>LOG: "代理测试超时"
            CHECK-->>INIT: None
        else Error
            TEST-->>CHECK: RequestError/HTTPStatusError
            CHECK->>LOG: "代理测试失败"
            CHECK-->>INIT: None
        end
    else Proxy not set or disabled
        CHECK-->>INIT: None
    end
```

**Proxy Validation Sequence**

### Validation Logic

The `__check_proxy` method implements the following validation flow:

1. **Platform Check**: Verifies the corresponding platform is enabled via the `enable` parameter
2. **Format Validation**: Checks if proxy is a valid string (supports legacy dict format with warning)
3. **Connectivity Test**: Sends a GET request to the platform's homepage through the proxy
4. **Timeout Handling**: Tests use a fixed timeout of 10 seconds (defined by `TIMEOUT` constant)
5. **Error Handling**: Catches and logs `TimeoutException`, `RequestError`, and `HTTPStatusError`
6. **Result**: Returns the proxy string if successful, `None` otherwise

```python
# Validation implementation overview
def __check_proxy(self, proxy, url, remark, enable=True):
    if enable and proxy:
        if isinstance(proxy, dict):  # Legacy support
            proxy = proxy.get("https://")
        try:
            response = get(url, headers=self.HEADERS, 
                          proxy=proxy, timeout=TIMEOUT)
            response.raise_for_status()
            # Log success
            return proxy
        except TimeoutException:
            # Log timeout
            return None
        except (RequestError, HTTPStatusError):
            # Log error
            return None
    return None
```

Sources: [src/config/parameter.py:449-498](), [src/config/parameter.py:438-447]()

---

## Dual-Platform Proxy Support

TikTokDownloader maintains separate proxy configurations for Douyin and TikTok platforms, enabling independent control over network routing.

```mermaid
graph LR
    subgraph "Douyin Platform"
        PROXY_DY["self.proxy<br/>Douyin Proxy URL"]
        CLIENT_DY["self.client<br/>AsyncClient"]
        API_DY["API Classes<br/>Account/Detail/Mix"]
        TARGET_DY["www.douyin.com"]
    end
    
    subgraph "TikTok Platform"
        PROXY_TK["self.proxy_tiktok<br/>TikTok Proxy URL"]
        CLIENT_TK["self.client_tiktok<br/>AsyncClient"]
        API_TK["APITikTok Classes<br/>Account/Detail/Mix"]
        TARGET_TK["www.tiktok.com"]
    end
    
    subgraph "Validation Targets"
        URL_DY["Test URL:<br/>https://www.douyin.com/?recommend=1"]
        URL_TK["Test URL:<br/>https://www.tiktok.com/explore"]
    end
    
    PROXY_DY -.->|Validates against| URL_DY
    PROXY_TK -.->|Validates against| URL_TK
    
    PROXY_DY --> CLIENT_DY
    CLIENT_DY --> API_DY
    API_DY --> TARGET_DY
    
    PROXY_TK --> CLIENT_TK
    CLIENT_TK --> API_TK
    API_TK --> TARGET_TK
    
    style PROXY_DY fill:#f9f9f9
    style PROXY_TK fill:#f9f9f9
```

**Dual-Platform Proxy Architecture**

### Platform-Specific Validation

Each platform uses a dedicated validation URL:

| Platform | Validation URL | Method |
|----------|---------------|---------|
| Douyin | `https://www.douyin.com/?recommend=1` | `__check_proxy()` |
| TikTok | `https://www.tiktok.com/explore` | `__check_proxy_tiktok()` |

The `__check_proxy_tiktok` method is a wrapper that calls `__check_proxy` with TikTok-specific parameters:

```python
def __check_proxy_tiktok(self, proxy):
    return self.__check_proxy(
        proxy,
        "https://www.tiktok.com/explore",
        "TikTok",
        self.tiktok_platform,
    )
```

### Independent Client Instantiation

The `Parameter` class creates separate HTTPX clients for each platform:

```python
self.client = create_client(
    timeout=self.timeout,
    proxy=self.proxy,
)
self.client_tiktok = create_client(
    timeout=self.timeout,
    proxy=self.proxy_tiktok,
)
```

Sources: [src/config/parameter.py:197-210](), [src/config/parameter.py:438-447]()

---

## Runtime Proxy Management

The system supports updating proxy settings without restarting the application through the `set_proxy` method.

```mermaid
stateDiagram-v2
    [*] --> ValidateProxy: set_proxy(proxy, proxy_tiktok)
    
    ValidateProxy --> CheckProxyDY: if isinstance(proxy, str)
    ValidateProxy --> CheckProxyTK: if isinstance(proxy_tiktok, str)
    ValidateProxy --> CloseClients: Validation complete
    
    CheckProxyDY --> TestDY: __check_proxy()
    TestDY --> UpdateDY: Test successful
    TestDY --> NullDY: Test failed
    UpdateDY --> CloseClients
    NullDY --> CloseClients
    
    CheckProxyTK --> TestTK: __check_proxy_tiktok()
    TestTK --> UpdateTK: Test successful
    TestTK --> NullTK: Test failed
    UpdateTK --> CloseClients
    NullTK --> CloseClients
    
    CloseClients --> CloseDYClient: await self.client.aclose()
    CloseClients --> CloseTKClient: await self.client_tiktok.aclose()
    
    CloseDYClient --> RecreateClients
    CloseTKClient --> RecreateClients
    
    RecreateClients --> CreateDY: create_client(proxy=self.proxy)
    RecreateClients --> CreateTK: create_client(proxy=self.proxy_tiktok)
    
    CreateDY --> [*]
    CreateTK --> [*]
```

**Runtime Proxy Update Flow**

### Update Process

The `set_proxy` method executes the following steps:

1. **Type Validation**: Checks if proxy parameters are strings
2. **Proxy Testing**: Validates connectivity for each platform
3. **Client Cleanup**: Closes existing HTTPX clients asynchronously
4. **Client Recreation**: Creates new clients with updated proxy settings

```python
async def set_proxy(self, proxy: str | None, proxy_tiktok: str | None):
    if isinstance(proxy, str):
        self.proxy = self.__check_proxy(
            proxy, remark=_("抖音"), enable=self.douyin_platform
        )
    if isinstance(proxy_tiktok, str):
        self.proxy_tiktok = self.__check_proxy_tiktok(proxy_tiktok)
    
    await self.close_client()
    self.client = create_client(timeout=self.timeout, proxy=self.proxy)
    self.client_tiktok = create_client(timeout=self.timeout, proxy=self.proxy_tiktok)
```

### Settings Persistence

Updated proxy settings can be persisted to `settings.json` through the `Settings.update()` method, which is called by the parameter management system after runtime updates.

Sources: [src/config/parameter.py:966-983](), [src/config/parameter.py:1008-1010]()

---

## Request Routing Architecture

The API classes implement conditional request routing based on proxy availability. The `request_data` method branches to proxy-enabled or direct request methods.

```mermaid
graph TB
    subgraph "API Base Class"
        REQUEST["request_data()<br/>Entrypoint"]
        PARAMS["deal_url_params()<br/>Add a_bogus/X-Bogus"]
    end
    
    subgraph "Routing Decision"
        MATCH["match (method, bool(self.proxy))"]
        CASE_GET_FALSE["case ('GET', False)"]
        CASE_GET_TRUE["case ('GET', True)"]
        CASE_POST_FALSE["case ('POST', False)"]
        CASE_POST_TRUE["case ('POST', True)"]
    end
    
    subgraph "Direct Requests"
        GET_DIRECT["request_data_get()<br/>AsyncClient.get()"]
        POST_DIRECT["request_data_post()<br/>AsyncClient.post()"]
    end
    
    subgraph "Proxy Requests"
        GET_PROXY["request_data_get_proxy()<br/>httpx.get(proxy=self.proxy)"]
        POST_PROXY["request_data_post_proxy()<br/>httpx.post(proxy=self.proxy)"]
    end
    
    REQUEST --> PARAMS
    PARAMS --> MATCH
    
    MATCH --> CASE_GET_FALSE
    MATCH --> CASE_GET_TRUE
    MATCH --> CASE_POST_FALSE
    MATCH --> CASE_POST_TRUE
    
    CASE_GET_FALSE --> GET_DIRECT
    CASE_GET_TRUE --> GET_PROXY
    CASE_POST_FALSE --> POST_DIRECT
    CASE_POST_TRUE --> POST_PROXY
    
    style MATCH fill:#f9f9f9
```

**Request Routing Decision Tree**

### Routing Implementation

The routing logic in `API.request_data` uses Python's structural pattern matching:

```python
match (method, bool(self.proxy)):
    case ("GET", False):
        return await self.request_data_get(url, params, headers, ...)
    case ("GET", True):
        return await self.request_data_get_proxy(url, params, headers, ...)
    case ("POST", False):
        return await self.request_data_post(url, params, data, headers, ...)
    case ("POST", True):
        return await self.request_data_post_proxy(url, params, data, headers, ...)
```

### Direct vs Proxy Requests

**Direct Requests** (when `self.proxy` is `None` or empty):
- Use `AsyncClient.get()` or `AsyncClient.post()`
- Leverage persistent connection pooling
- Support HTTP/2 multiplexing
- Automatically follow redirects

**Proxy Requests** (when `self.proxy` is set):
- Use synchronous `httpx.get()` or `httpx.post()` with `proxy` parameter
- Create one-off connections per request
- Force `follow_redirects=True` and `verify=False`
- Use explicit timeout from `self.timeout`

### Method Signatures

| Method | Client | Parameters |
|--------|--------|------------|
| `request_data_get` | `AsyncClient` | `url, params, headers` |
| `request_data_get_proxy` | `httpx.get` | `url, params, headers, proxy, timeout` |
| `request_data_post` | `AsyncClient` | `url, params, data, headers` |
| `request_data_post_proxy` | `httpx.post` | `url, params, data, headers, proxy, timeout` |

Sources: [src/interface/template.py:241-297](), [src/interface/template.py:299-393]()

---

## NO_PROXY Constant

The `Parameter` class defines a `NO_PROXY` constant used for explicitly disabling proxy on specific requests:

```python
NO_PROXY = {
    "http://": None,
    "https://": None,
}
```

This constant can be passed to HTTPX clients or requests to override environment-level proxy settings. However, the current codebase does not actively use this constant in request methods.

Sources: [src/config/parameter.py:60-63]()

---

## Supported Proxy Types

TikTokDownloader leverages HTTPX's proxy support, which implements the following protocols:

### HTTP/HTTPS Proxies

Standard HTTP proxies using the CONNECT method for HTTPS tunneling:

```json
{
  "proxy": "http://proxy.example.com:8080"
}
```

### SOCKS Proxies

SOCKS4, SOCKS4A, and SOCKS5 proxies (requires `httpx[socks]` optional dependency):

```json
{
  "proxy": "socks5://proxy.example.com:1080"
}
```

### Authenticated Proxies

Proxies requiring username/password authentication:

```json
{
  "proxy": "http://username:password@proxy.example.com:8080"
}
```

### Platform-Specific Examples

```json
{
  "proxy": "http://127.0.0.1:7890",
  "proxy_tiktok": "socks5://user:pass@10.0.0.1:1080",
  "douyin_platform": true,
  "tiktok_platform": true
}
```

Sources: [src/config/parameter.py:449-498]()

---

## Proxy Configuration Workflow

The following table summarizes the complete proxy configuration lifecycle:

| Stage | Action | Component | Result |
|-------|--------|-----------|--------|
| 1. Load | Read from `settings.json` | `Settings.read()` | Raw proxy strings |
| 2. Validate | Test connectivity | `Parameter.__check_proxy()` | Valid proxy or `None` |
| 3. Initialize | Create HTTPX clients | `create_client()` | Configured clients |
| 4. Route | Select request method | `API.request_data()` | Proxy or direct request |
| 5. Update | Runtime proxy change | `Parameter.set_proxy()` | New clients |
| 6. Persist | Save to file | `Settings.update()` | Updated `settings.json` |

Sources: [src/config/parameter.py:65-110](), [src/config/settings.py:164-176]()

---

## Troubleshooting

### Common Issues

**Proxy test timeout**:
- Verify proxy server is running and accessible
- Check firewall rules allowing connections to proxy port
- Ensure proxy supports the target platform (some proxies block social media)

**Proxy test fails with error**:
- Confirm proxy URL format (scheme, host, port)
- Test proxy independently using `curl` or browser
- Check authentication credentials if required

**Proxy works for Douyin but not TikTok**:
- Some proxies/regions have TikTok blocked
- Try different proxy servers or regions
- Verify `proxy_tiktok` is set separately from `proxy`

**Requests still fail with proxy configured**:
- Check if platform is enabled (`douyin_platform`/`tiktok_platform`)
- Review logs for request errors beyond proxy issues
- Verify cookie validity and authentication tokens

### Logging

Proxy validation messages appear in the logger output:

```
INFO: 抖音代理 http://127.0.0.1:7890 测试成功
WARNING: TikTok 代理 http://127.0.0.1:7890 测试超时
WARNING: 抖音代理 http://invalid:8080 测试失败: <error details>
```

Sources: [src/config/parameter.py:449-498]()

---

## Legacy Compatibility

The system maintains backward compatibility with older configuration formats:

### Dictionary Format (Deprecated)

Prior versions supported proxy configuration as a dictionary:

```json
{
  "proxy": {
    "http://": "http://proxy.example.com:8080",
    "https://": "https://proxy.example.com:8080"
  }
}
```

When detected, the system logs a warning and extracts the `https://` value:

```python
if isinstance(proxy, dict):
    self.console.warning("代理参数应为字符串格式，未来不再支持字典格式")
    if not (proxy := proxy.get("https://")):
        return None
```

**Recommendation**: Migrate to string format in `settings.json` to ensure future compatibility.

Sources: [src/config/parameter.py:456-465]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/en_US/LC_MESSAGES/tk.mo](locale/en_US/LC_MESSAGES/tk.mo)
- [locale/en_US/LC_MESSAGES/tk.po](locale/en_US/LC_MESSAGES/tk.po)
- [locale/tk.pot](locale/tk.pot)
- [locale/zh_CN/LC_MESSAGES/tk.mo](locale/zh_CN/LC_MESSAGES/tk.mo)
- [locale/zh_CN/LC_MESSAGES/tk.po](locale/zh_CN/LC_MESSAGES/tk.po)

</details>



This page documents the internationalization (i18n) system in TikTokDownloader, which enables the application to support multiple languages. The system allows users to interact with the application in their preferred language without requiring code changes.

## Overview

The system uses GNU gettext for internationalization. Message catalogs are stored in `locale/` directory. Two locales are supported: `en_US` and `zh_CN`. Language switching is available via menu option 13 in the main interface.

Sources: [locale/en_US/LC_MESSAGES/tk.po:1-18](), [locale/zh_CN/LC_MESSAGES/tk.po:1-18]()

## Supported Locales

| Locale Code | Language | Message Catalog |
|-------------|----------|-----------------|
| `en_US` | English | [locale/en_US/LC_MESSAGES/tk.mo]() |
| `zh_CN` | Simplified Chinese | [locale/zh_CN/LC_MESSAGES/tk.mo]() |

Sources: [locale/en_US/LC_MESSAGES/tk.po:14](), [locale/zh_CN/LC_MESSAGES/tk.po:14]()

## File Structure

```
locale/
├── tk.pot              # Message template (msgid definitions)
├── en_US/
│   └── LC_MESSAGES/
│       ├── tk.po       # English translations (source)
│       └── tk.mo       # English translations (compiled binary)
└── zh_CN/
    └── LC_MESSAGES/
        ├── tk.po       # Chinese translations (source)
        └── tk.mo       # Chinese translations (compiled binary)
```

**.po files**: Human-editable message catalog (msgid/msgstr pairs)  
**.mo files**: Compiled binary catalog loaded by gettext at runtime  
**.pot file**: Template containing all msgid strings without translations

Sources: [locale/tk.pot:1-10](), [locale/en_US/LC_MESSAGES/tk.po:1-18](), [locale/zh_CN/LC_MESSAGES/tk.po:1-18]()

## Message Catalog Format

### PO File Structure

Each message entry in `.po` files follows this format:

```
#: <source_file_path>:<line_number>
#, <flags>
msgid "<source_string>"
msgstr "<translated_string>"
```

**Header fields** (lines 1-18 in each `.po` file):
- `Project-Id-Version`: DouK-Downloader 5.8
- `Report-Msgid-Bugs-To`: yonglelolu@foxmail.com
- `POT-Creation-Date`: 2025-08-19 15:43+0800
- `Content-Type`: text/plain; charset=UTF-8
- `Language`: `en_US` or `zh_CN`

Sources: [locale/en_US/LC_MESSAGES/tk.po:1-18](), [locale/zh_CN/LC_MESSAGES/tk.po:1-18]()

### Message Entry Example

Language switch menu option (line 869 in tk.pot):

```
#: src/application/TikTokDownloader.py:133
msgid "切换语言"
msgstr ""
```

In `zh_CN/LC_MESSAGES/tk.po`:
```
msgid "切换语言"
msgstr "Switch to English"
```

In `en_US/LC_MESSAGES/tk.po`:
```
msgid "切换语言"
msgstr "切换到简体中文"
```

The msgid is always in Chinese (source language). The msgstr contains the translation for that locale.

Sources: [locale/tk.pot:869-870](), [locale/zh_CN/LC_MESSAGES/tk.po:869-870](), [locale/en_US/LC_MESSAGES/tk.po:869-870]()

### Parameterized Messages

Format strings use Python brace syntax `{variable}`:

```
#: src/application/main_terminal.py:306
#, python-brace-format
msgid "程序共处理 {0} 个{1}，成功 {2} 个，失败 {3} 个，耗时 {4} 分钟 {5} 秒"
msgstr "The program processed a total of {0} {1}, with {2} successes, {3} failures, and a duration of {4} minutes {5} seconds."
```

The `python-brace-format` flag indicates the string contains Python format placeholders.

Sources: [locale/en_US/LC_MESSAGES/tk.po:352-365]()

## Message Catalog Loading Architecture

**Catalog Loading Flow**

```mermaid
graph TB
    app_init["Application Initialization"]
    gettext_init["gettext.translation()"]
    locale_detect["Locale Detection"]
    mo_load["Load .mo file"]
    install_func["Install translation function"]
    
    app_init --> gettext_init
    gettext_init --> locale_detect
    locale_detect --> mo_load
    mo_load --> install_func
    
    locale_detect -->|"zh_CN"| zh_mo["locale/zh_CN/LC_MESSAGES/tk.mo"]
    locale_detect -->|"en_US"| en_mo["locale/en_US/LC_MESSAGES/tk.mo"]
    
    zh_mo --> mo_load
    en_mo --> mo_load
    
    install_func --> trans_func["_() translation function"]
    trans_func -->|"msgid lookup"| trans_func
    trans_func -->|"returns msgstr"| ui_output["UI Output"]
```

**Translation Function Usage**

Code wraps translatable strings in `_()` or `gettext()`:

```python
# In source files like src/application/TikTokDownloader.py:133
_("切换语言")  # Returns "Switch to English" or "切换到简体中文"
```

The translation function performs msgid lookup in the loaded `.mo` catalog and returns the corresponding msgstr.

Sources: [locale/tk.pot:869-870](), [locale/en_US/LC_MESSAGES/tk.po:1-18]()

## Runtime Language Switching

**Language Switch Sequence**

```mermaid
sequenceDiagram
    participant User
    participant MainMenu["Main Menu (TikTokDownloader.py)"]
    participant DB["SQLite option_data table"]
    participant Gettext["gettext module"]
    participant Catalog[".mo catalog files"]
    
    User->>MainMenu: Select option 13 ("切换语言")
    MainMenu->>DB: Read current language from option_data
    DB-->>MainMenu: Return "zh_CN" or "en_US"
    MainMenu->>MainMenu: Toggle language code
    MainMenu->>DB: Write new language to option_data
    MainMenu->>Gettext: Reinitialize with new locale
    Gettext->>Catalog: Load locale/[lang]/LC_MESSAGES/tk.mo
    Catalog-->>Gettext: Return message catalog
    Gettext-->>MainMenu: Install new _() function
    MainMenu->>MainMenu: Restart application
    MainMenu->>User: Display menu in new language
```

Language preference is persisted in the SQLite database `option_data` table. When the user selects menu option 13, the application toggles between `en_US` and `zh_CN`, saves the preference, and reinitializes the translation system.

Sources: [locale/en_US/LC_MESSAGES/tk.po:869-870](), [locale/zh_CN/LC_MESSAGES/tk.po:869-870]()

## Message Catalog Coverage

**Source File Coverage**

Translation strings are extracted from the following source modules:

| Source Module | Message Count (approx) | Example Messages |
|---------------|------------------------|------------------|
| `src/application/main_terminal.py` | 200+ | Batch download options, account processing |
| `src/application/main_server.py` | 80+ | API endpoint descriptions, response messages |
| `src/application/TikTokDownloader.py` | 40+ | Main menu options, disclaimer |
| `src/application/main_monitor.py` | 5+ | Clipboard monitoring messages |
| `src/config/parameter.py` | 60+ | Configuration validation errors |
| `src/downloader/download.py` | 20+ | Download status messages |
| `src/extract/extractor.py` | 15+ | Data extraction messages |
| Other modules | 50+ | Various UI and error messages |

**Message Category Distribution**

```mermaid
graph LR
    total["Total: 470+ messages"]
    
    total --> ui["UI Labels/Menus<br/>~150 messages"]
    total --> errors["Error Messages<br/>~120 messages"]
    total --> status["Status/Progress<br/>~80 messages"]
    total --> config["Config/Validation<br/>~70 messages"]
    total --> api["API Descriptions<br/>~50 messages"]
    
    ui --> example1["批量下载账号作品(抖音)<br/>→ Batch Download Account Works (DouYin)"]
    errors --> example2["{path} 文件不存在！<br/>→ The file {path} does not exist!"]
    status --> example3["开始处理第 {index} 个账号<br/>→ Start processing the {index}th account"]
```

All 470+ messages have complete translations in both `en_US` and `zh_CN` locales.

Sources: [locale/en_US/LC_MESSAGES/tk.po:1-3000](), [locale/zh_CN/LC_MESSAGES/tk.po:1-1500](), [locale/tk.pot:1-1500]()

## Translation Workflow for New Locales

**Steps to Add a New Language**

1. **Create locale directory structure**:
   ```
   mkdir -p locale/[locale_code]/LC_MESSAGES/
   ```

2. **Initialize PO file from template**:
   ```
   cp locale/tk.pot locale/[locale_code]/LC_MESSAGES/tk.po
   ```

3. **Edit PO file header** (lines 1-18):
   - Update `Language-Team` field
   - Update `Language` field to locale code
   - Set `Last-Translator` email

4. **Translate msgstr entries**:
   - Translate each `msgstr ""` entry
   - Preserve format placeholders like `{0}`, `{name}`
   - Maintain `python-brace-format` flags

5. **Compile to MO binary**:
   ```
   msgfmt -o locale/[locale_code]/LC_MESSAGES/tk.mo \
          locale/[locale_code]/LC_MESSAGES/tk.po
   ```

6. **Verify compilation**:
   - Check that `.mo` file is generated
   - File size should be similar to existing `.mo` files (~30-50 KB)

**Updating Existing Translations**

When source code changes add new strings:

1. Extract new messages to template:
   ```
   xgettext -o locale/tk.pot [source_files]
   ```

2. Merge with existing translations:
   ```
   msgmerge --update locale/[locale]/LC_MESSAGES/tk.po locale/tk.pot
   ```

3. Translate new entries (marked `#, fuzzy` or with empty msgstr)

4. Recompile MO file

Sources: [locale/tk.pot:1-18](), [locale/en_US/LC_MESSAGES/tk.po:1-18]()

## Translation Statistics

**Message Distribution by Source Module**

| Module Path | Messages | Lines in PO | Example Source Lines |
|-------------|----------|-------------|----------------------|
| `src/application/main_terminal.py` | 215 | 188-810 | [locale/en_US/LC_MESSAGES/tk.po:177-810]() |
| `src/application/main_server.py` | 85 | 37-176 | [locale/en_US/LC_MESSAGES/tk.po:37-176]() |
| `src/application/TikTokDownloader.py` | 42 | 843-948 | [locale/en_US/LC_MESSAGES/tk.po:843-948]() |
| `src/config/parameter.py` | 63 | 949-1077 | [locale/en_US/LC_MESSAGES/tk.po:949-1077]() |
| `src/downloader/download.py` | 22 | 511-751 | [locale/en_US/LC_MESSAGES/tk.po:511-751]() |
| `src/extract/extractor.py` | 18 | 516-570 | [locale/en_US/LC_MESSAGES/tk.po:516-570]() |

**PO File Sizes**

- `tk.pot`: ~1500 lines (template with all msgids)
- `en_US/LC_MESSAGES/tk.po`: ~3000 lines (with English translations)
- `zh_CN/LC_MESSAGES/tk.po`: ~1500 lines (msgid = msgstr for Chinese source)
- MO files: ~30-50 KB (compiled binary catalogs)

Sources: [locale/en_US/LC_MESSAGES/tk.po:1-3000](), [locale/zh_CN/LC_MESSAGES/tk.po:1-1500](), [locale/tk.pot:1-1500]()

## Implementation Pattern

**Gettext Integration**

The application uses Python's standard `gettext` module for translation. Typical implementation pattern:

```python
import gettext

# Initialize translation
translation = gettext.translation(
    'tk',                              # Domain name (matches tk.po/tk.mo)
    localedir='locale',                # Base directory
    languages=[language_code],         # e.g., ['en_US'] or ['zh_CN']
    fallback=True                      # Fall back to msgid if translation missing
)
_ = translation.gettext                # Install as _() function
```

**Usage in Source Code**

All translatable strings are wrapped in `_()`:

```python
# Example from src/application/TikTokDownloader.py:133
menu_option = _("切换语言")  # Returns translation based on loaded catalog
```

**Language Persistence**

Language preference is stored in SQLite database `option_data` table. On application restart, the saved locale is loaded and used to initialize the translation system.

Sources: [locale/en_US/LC_MESSAGES/tk.po:869-870](), [locale/tk.pot:1-18]()

## Common Translation Patterns

The translation files reveal several common patterns in TikTokDownloader's internationalization approach:

1. **Mode Names**: All interface modes have consistent translations (e.g., "Web UI 模式" → "Web UI Mode")
2. **Action Messages**: Download, collection, and processing actions are fully translated
3. **Error Handling**: All error messages are translatable, ensuring users understand issues in their language
4. **Parameter Names**: Configuration parameter names remain untranslated, maintaining consistency with code
5. **Placeholder Substitution**: Messages with variable content use Python's string formatting syntax (`{name}`) which is preserved across translations

Sources:
- [locale/zh_CN/LC_MESSAGES/tk.po]()
- [locale/en_US/LC_MESSAGES/tk.po]()

By following these patterns, TikTokDownloader maintains a consistent user experience across different languages while preserving the technical accuracy of specific terms.

---

# Page: Rate Limiting and Retry

# Rate Limiting and Retry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/parameter.py](src/config/parameter.py)
- [src/config/settings.py](src/config/settings.py)
- [src/custom/__init__.py](src/custom/__init__.py)
- [src/custom/function.py](src/custom/function.py)
- [src/custom/internal.py](src/custom/internal.py)
- [src/custom/static.py](src/custom/static.py)
- [src/interface/template.py](src/interface/template.py)

</details>



This document describes the rate limiting and retry mechanisms implemented in DouK-Downloader to ensure reliable API requests while avoiding rate limits and account restrictions. It covers retry logic for failed requests, request throttling through wait intervals, batch operation suspension, and timeout configuration.

For information about proxy configuration and network settings, see [Proxy Configuration](#8.1). For error handling and custom exceptions, see [Error Handling](#8.4).

---

## Overview

The system implements multiple layers of request control to balance throughput with platform compliance:

| Mechanism | Purpose | Default Configuration |
|-----------|---------|----------------------|
| **Retry Logic** | Automatic retry of failed requests | 5 attempts maximum |
| **Request Throttling** | Random delays between API calls | 0.5-2 seconds |
| **Batch Suspension** | Pause after processing batches | 10 items / 5 minutes |
| **Timeout Control** | Request timeout limits | 10 seconds |
| **Cookie Refresh** | Periodic token updates | 15 minutes |

Sources: [src/config/parameter.py:96](), [src/custom/internal.py:41-42](), [src/custom/function.py:10-62](), [src/custom/static.py:16]()

---

## Retry Mechanism

### Configuration Parameters

The retry system is configured through the `Parameter` class, which validates and initializes retry settings from `settings.json`.

**Parameter Validation**

```
max_retry: Integer value controlling retry attempts
  - Validated by: __check_max_retry() method
  - Valid range: 0-5 attempts
  - Default value: 5
  - Validation logic: Ensures value >= 0 and <= 5
```

The validation logic in [src/config/parameter.py:513-519]() ensures the retry count stays within acceptable bounds:

```python
def __check_max_retry(self, max_retry: int) -> int:
    return self.__check_number_value(
        max_retry,
        "max_retry",
        0,
        5,
    )
```

Sources: [src/config/parameter.py:96](), [src/config/parameter.py:174](), [src/config/parameter.py:513-519](), [src/config/settings.py:86]()

### Retry Decorator Implementation

```mermaid
flowchart TB
    Start["API Request Method<br/>(GET/POST)"]
    Decorator["@Retry.retry<br/>Decorator Applied"]
    Execute["Execute HTTP Request"]
    Success{"Request<br/>Successful?"}
    Check{"Retry Count<br/>< max_retry?"}
    Increment["Increment Retry Counter"]
    Wait["Wait Before Retry<br/>(Exponential Backoff)"]
    Return["Return Response"]
    Fail["Raise Exception"]
    
    Start --> Decorator
    Decorator --> Execute
    Execute --> Success
    Success -->|Yes| Return
    Success -->|No| Check
    Check -->|Yes| Increment
    Increment --> Wait
    Wait --> Execute
    Check -->|No| Fail
    
    style Decorator fill:#f9f9f9
    style Execute fill:#f9f9f9
    style Return fill:#f9f9f9
```

**Retry Decorator Applied to Request Methods**

The `@Retry.retry` decorator is systematically applied to all HTTP request methods in the API base class:

| Method | Line Reference | Purpose |
|--------|---------------|---------|
| `request_data_get` | [src/interface/template.py:299]() | Standard GET requests |
| `request_data_get_proxy` | [src/interface/template.py:323]() | Proxied GET requests |
| `request_data_post` | [src/interface/template.py:351]() | Standard POST requests |
| `request_data_post_proxy` | [src/interface/template.py:371]() | Proxied POST requests |

The decorator is imported from the tools module: [src/interface/template.py:14]()

Sources: [src/interface/template.py:14](), [src/interface/template.py:299](), [src/interface/template.py:323](), [src/interface/template.py:351](), [src/interface/template.py:371]()

### Error Handling Decorator

The retry decorator works in conjunction with `@capture_error_request` to log failures and handle specific HTTP errors:

```mermaid
flowchart LR
    Outer["@Retry.retry<br/>Outer Decorator"]
    Inner["@capture_error_request<br/>Inner Decorator"]
    Method["HTTP Request Method"]
    
    Outer --> Inner
    Inner --> Method
    
    style Outer fill:#f9f9f9
    style Inner fill:#f9f9f9
    style Method fill:#f9f9f9
```

The stacking order ensures errors are captured before retry logic is applied.

Sources: [src/interface/template.py:299-320](), [src/interface/template.py:14]()

---

## Rate Limiting

### Request Throttling

The `wait()` function introduces random delays between API requests to prevent rate limiting by platform APIs.

**Wait Function Implementation**

```mermaid
flowchart TB
    Call["await wait()"]
    Random["Generate Random Delay<br/>randint(5, 20) * 0.1"]
    Sleep["asyncio.sleep(delay)"]
    Resume["Continue Execution"]
    
    Call --> Random
    Random --> Sleep
    Sleep --> Resume
    
    Note["Delay Range: 0.5-2.0 seconds"]
    Random -.-> Note
    
    style Call fill:#f9f9f9
    style Sleep fill:#f9f9f9
```

The implementation at [src/custom/function.py:10-19]() provides three configuration modes:

1. **Random Delay (Active)**: `await sleep(randint(5, 20) * 0.1)` - 0.5 to 2.0 seconds
2. **Fixed Delay (Commented)**: `await sleep(1)` - Exactly 1 second
3. **No Delay (Commented)**: `pass` - Immediate execution

**Integration Point**: The `wait()` function is called after each successful API response in [src/interface/template.py:402]():

```python
await wait()
```

Sources: [src/custom/function.py:10-19](), [src/interface/template.py:402]()

### Batch Operation Suspension

The `suspend()` function pauses execution after processing a specified number of accounts or collections to avoid sustained high request frequencies.

**Suspension Configuration**

```mermaid
flowchart TB
    Check{"count %<br/>batches == 0?"}
    Continue["Continue Processing"]
    Calculate["rest_time = 60 * 5<br/>(5 minutes)"]
    Display["Display Pause Message<br/>to Console"]
    Sleep["await sleep(rest_time)"]
    Resume["Resume Processing"]
    
    Check -->|No| Continue
    Check -->|Yes| Calculate
    Calculate --> Display
    Display --> Sleep
    Sleep --> Resume
    
    Note["Default: Pause every 10 items"]
    Check -.-> Note
    
    style Check fill:#f9f9f9
    style Sleep fill:#f9f9f9
```

**Default Configuration** (lines 51-60 in [src/custom/function.py]()):
- **Batches**: 10 items (accounts or collections)
- **Rest Time**: 300 seconds (5 minutes)
- **Scope**: Only affects batch download modes for accounts and collections

**User Message**: The console displays a localized warning explaining the pause reason and duration.

Sources: [src/custom/function.py:42-62]()

### Cookie Update Interval

To maintain valid authentication, tokens and cookies are periodically refreshed at a fixed interval.

| Constant | Value | Purpose |
|----------|-------|---------|
| `COOKIE_UPDATE_INTERVAL` | `15 * 60` (900 seconds) | MsToken/TtWid refresh interval |

This constant is defined in [src/custom/static.py:16]() and controls background token refresh operations.

Sources: [src/custom/static.py:16]()

---

## Timeout Configuration

### Request Timeout Settings

The `timeout` parameter controls how long the system waits for HTTP responses before abandoning the request.

**Parameter Validation**

```python
def __check_timeout(self, timeout: int | float) -> int | float:
    return self.__check_number_value(
        timeout,
        "timeout",
        2,      # minimum value
        10,     # default value
    )
```

**Timeout Enforcement Points**:

1. **HTTPX Clients**: Configured at client creation [src/config/parameter.py:203-210]()
2. **Proxy Requests**: Passed to `httpx.get()` and `httpx.post()` [src/interface/template.py:346]()
3. **API Requests**: Inherited from `params.timeout` [src/interface/template.py:81]()

| Setting | Value | Location |
|---------|-------|----------|
| Default Timeout | 10 seconds | [src/custom/internal.py:42]() |
| Minimum Timeout | 2 seconds | [src/config/parameter.py:537]() |
| Validation Method | `__check_timeout()` | [src/config/parameter.py:533-539]() |

Sources: [src/config/parameter.py:106](), [src/config/parameter.py:173](), [src/config/parameter.py:533-539](), [src/config/settings.py:85](), [src/custom/internal.py:42]()

---

## Request Pipeline Integration

### Complete Request Flow with Rate Limiting and Retry

```mermaid
flowchart TB
    subgraph "API Request Initiation"
        Start["API.run() / APITikTok.run()"]
        Single{"single_page?"}
        RunSingle["run_single()"]
        RunBatch["run_batch()<br/>with Progress Bar"]
    end
    
    subgraph "Request Execution"
        ReqData["request_data()"]
        DealParams["deal_url_params()<br/>Add Signature"]
        MethodRoute{"Method<br/>& Proxy?"}
        GetMethod["request_data_get()<br/>@Retry.retry<br/>@capture_error_request"]
        PostMethod["request_data_post()<br/>@Retry.retry<br/>@capture_error_request"]
    end
    
    subgraph "Retry & Rate Limiting"
        HTTPReq["HTTP Request<br/>(HTTPX/requests)"]
        Success{"Success?"}
        RetryCheck{"Attempts <<br/>max_retry?"}
        WaitFunc["await wait()<br/>Random 0.5-2s delay"]
        RetryWait["Exponential Backoff"]
        Return["Return JSON Response"]
        Fail["Raise Exception"]
    end
    
    subgraph "Batch Controls"
        CheckPages{"pages > 0<br/>& !finished?"}
        SuspendCheck["suspend(count)<br/>Batch Pause Check"]
        FailHandle["failure_handling()<br/>Continue on Error?"]
    end
    
    Start --> Single
    Single -->|True| RunSingle
    Single -->|False| RunBatch
    RunSingle --> ReqData
    RunBatch --> ReqData
    
    ReqData --> DealParams
    DealParams --> MethodRoute
    MethodRoute -->|GET| GetMethod
    MethodRoute -->|POST| PostMethod
    GetMethod --> HTTPReq
    PostMethod --> HTTPReq
    
    HTTPReq --> Success
    Success -->|Yes| WaitFunc
    WaitFunc --> Return
    Success -->|No| RetryCheck
    RetryCheck -->|Yes| RetryWait
    RetryWait --> HTTPReq
    RetryCheck -->|No| Fail
    
    RunBatch --> CheckPages
    CheckPages -->|Yes| RunSingle
    CheckPages -->|No| SuspendCheck
    SuspendCheck --> FailHandle
    
    style GetMethod fill:#f9f9f9
    style PostMethod fill:#f9f9f9
    style WaitFunc fill:#f9f9f9
    style HTTPReq fill:#f9f9f9
```

**Key Integration Points**:

1. **Retry Decorator**: Applied at [src/interface/template.py:299-393]() to all request methods
2. **Rate Limiting**: `wait()` called at [src/interface/template.py:402]() after successful responses
3. **Batch Suspension**: `suspend()` invoked from batch download operations
4. **Timeout**: Configured in client creation [src/config/parameter.py:203-210]()

Sources: [src/interface/template.py:103-148](), [src/interface/template.py:241-297](), [src/interface/template.py:299-393](), [src/interface/template.py:395-406]()

---

## Failure Handling in Batch Operations

### Batch Operation Control Flow

```mermaid
flowchart TB
    Batch["Batch Download Start<br/>(Accounts/Collections)"]
    Process["Process Item N"]
    Error{"Data Fetch<br/>Failed?"}
    FailFunc["failure_handling()"]
    Decision{"Continue?"}
    NextItem["Process Item N+1"]
    Stop["Stop Batch Processing"]
    Complete["Batch Complete"]
    
    Batch --> Process
    Process --> Error
    Error -->|Yes| FailFunc
    Error -->|No| NextItem
    FailFunc --> Decision
    Decision -->|True| NextItem
    Decision -->|False| Stop
    NextItem --> Complete
    
    style FailFunc fill:#f9f9f9
    style Process fill:#f9f9f9
```

**Implementation at** [src/custom/function.py:22-29]():

```python
def failure_handling() -> bool:
    """批量下载账号作品模式 和 批量下载合集作品模式 获取数据失败时，是否继续执行"""
    # 询问用户
    # return bool(input(_("输入任意字符继续处理账号/合集，直接回车停止处理账号/合集: ")))
    # 继续执行
    return True
    # 结束执行
    # return False
```

**Configuration Options**:
1. **Interactive Mode** (commented): Prompts user for each failure
2. **Continue Mode** (active): Always continues processing
3. **Stop Mode** (commented): Stops on first failure

Sources: [src/custom/function.py:22-29]()

---

## Configuration Examples

### settings.json Configuration

```json
{
  "timeout": 10,
  "max_retry": 5,
  "max_pages": 0,
  "chunk": 2097152
}
```

**Parameter Descriptions**:

| Parameter | Type | Range | Default | Purpose |
|-----------|------|-------|---------|---------|
| `timeout` | int/float | ≥ 2 | 10 | Request timeout in seconds |
| `max_retry` | int | 0-5 | 5 | Maximum retry attempts |
| `max_pages` | int | 0 or > 0 | 99999 | Pagination limit (0 = unlimited) |
| `chunk` | int | 128KB - 2MB | 2MB | Download chunk size in bytes |

Sources: [src/config/settings.py:84-87]()

### Customizing Rate Limiting Behavior

**Modifying Wait Intervals** in [src/custom/function.py:10-19]():

```python
async def wait() -> None:
    # Option 1: Random delay (current)
    await sleep(randint(5, 20) * 0.1)  # 0.5-2.0 seconds
    
    # Option 2: Fixed delay
    # await sleep(1)  # Exactly 1 second
    
    # Option 3: No delay (high-risk)
    # pass
```

**Modifying Batch Suspension** in [src/custom/function.py:51-60]():

```python
async def suspend(count: int, console: "ColorfulConsole") -> None:
    # Customize these values:
    batches = 10          # Items per batch
    rest_time = 60 * 5    # 5 minutes pause
    
    if not count % batches:
        console.print(message)
        await sleep(rest_time)
```

Sources: [src/custom/function.py:10-19](), [src/custom/function.py:42-62]()

---

## Parameter Validation Flow

```mermaid
flowchart LR
    subgraph "Settings Loading"
        File["settings.json"]
        Settings["Settings.read()"]
        Default["Default Values"]
    end
    
    subgraph "Parameter Class"
        Init["Parameter.__init__()"]
        CheckRetry["__check_max_retry()"]
        CheckTimeout["__check_timeout()"]
        CheckPages["__check_max_pages()"]
        CheckChunk["__check_chunk()"]
    end
    
    subgraph "Validation Logic"
        ValidateRetry["Range: 0-5<br/>Default: 5"]
        ValidateTimeout["Min: 2<br/>Default: 10"]
        ValidatePages["Min: 0<br/>Default: 99999"]
        ValidateChunk["Range: 128KB-2MB<br/>Default: 2MB"]
    end
    
    subgraph "Runtime Storage"
        MaxRetry["self.max_retry"]
        Timeout["self.timeout"]
        MaxPages["self.max_pages"]
        Chunk["self.chunk"]
    end
    
    File --> Settings
    Default --> Settings
    Settings --> Init
    
    Init --> CheckRetry
    Init --> CheckTimeout
    Init --> CheckPages
    Init --> CheckChunk
    
    CheckRetry --> ValidateRetry
    CheckTimeout --> ValidateTimeout
    CheckPages --> ValidatePages
    CheckChunk --> ValidateChunk
    
    ValidateRetry --> MaxRetry
    ValidateTimeout --> Timeout
    ValidatePages --> MaxPages
    ValidateChunk --> Chunk
    
    style Init fill:#f9f9f9
    style MaxRetry fill:#f9f9f9
    style Timeout fill:#f9f9f9
    style MaxPages fill:#f9f9f9
    style Chunk fill:#f9f9f9
```

**Validation Methods**:

- `__check_max_retry()`: [src/config/parameter.py:513-519]()
- `__check_timeout()`: [src/config/parameter.py:533-539]()
- `__check_max_pages()`: [src/config/parameter.py:521-531]()
- `__check_chunk()`: [src/config/parameter.py:505-511]()
- `__check_number_value()`: [src/config/parameter.py:1113-1125]() (shared validation logic)

Sources: [src/config/parameter.py:96](), [src/config/parameter.py:106](), [src/config/parameter.py:97](), [src/config/parameter.py:95](), [src/config/parameter.py:172-176](), [src/config/parameter.py:505-539]()

---

## Summary Table

| Component | Configuration | Default | Customization Point |
|-----------|--------------|---------|---------------------|
| **Retry Attempts** | `max_retry` | 5 | [src/config/settings.py:86]() |
| **Request Timeout** | `timeout` | 10s | [src/config/settings.py:85]() |
| **Wait Interval** | Random | 0.5-2.0s | [src/custom/function.py:15]() |
| **Batch Pause** | `batches` / `rest_time` | 10 items / 5 min | [src/custom/function.py:51-53]() |
| **Pagination Limit** | `max_pages` | 99999 | [src/config/settings.py:87]() |
| **Cookie Refresh** | `COOKIE_UPDATE_INTERVAL` | 15 min | [src/custom/static.py:16]() |
| **Download Chunk** | `chunk` | 2MB | [src/config/settings.py:84]() |
| **Failure Handling** | `failure_handling()` | Continue | [src/custom/function.py:26]() |

Sources: [src/config/settings.py:84-87](), [src/custom/function.py:10-62](), [src/custom/static.py:16]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/custom/__init__.py](src/custom/__init__.py)
- [src/custom/function.py](src/custom/function.py)
- [src/custom/internal.py](src/custom/internal.py)
- [src/custom/static.py](src/custom/static.py)
- [src/interface/detail.py](src/interface/detail.py)
- [src/interface/detail_tiktok.py](src/interface/detail_tiktok.py)
- [src/interface/hot.py](src/interface/hot.py)
- [src/interface/info.py](src/interface/info.py)
- [src/interface/search.py](src/interface/search.py)
- [src/manager/cache.py](src/manager/cache.py)
- [src/tools/error.py](src/tools/error.py)

</details>



## Purpose and Scope

This document describes the error handling architecture in DouK-Downloader, including custom exception classes, retry mechanisms, error logging strategies, and graceful degradation patterns. For information about logging configuration and output formats, see [Logger](#8.5). For details on retry logic in API requests, see [Rate Limiting and Retry](#8.3).

The error handling system ensures robust operation across network failures, API errors, file system issues, and data parsing failures. It employs a multi-layered approach combining custom exceptions, comprehensive logging, automatic retries, and graceful degradation to maintain application stability.

---

## Custom Exception Classes

The system defines two primary exception classes in `src/tools/error.py` for domain-specific error handling.

### Exception Hierarchy

```mermaid
classDiagram
    class Exception {
        <<builtin>>
    }
    
    class DownloaderError {
        +str message
        +__init__(message: str)
        +__str__() str
    }
    
    class CacheError {
        +str message
        +__init__(message: str)
        +__str__() str
    }
    
    Exception <|-- DownloaderError
    Exception <|-- CacheError
    
    note for DownloaderError "Default message: '项目代码错误'\nUsed for code logic errors"
    note for CacheError "Used for cache operation failures"
```

**Sources:** [src/tools/error.py:1-23]()

### DownloaderError

`DownloaderError` represents logical errors in the application code, such as invalid states, unsupported operations, or unexpected code paths.

| Property | Type | Description |
|----------|------|-------------|
| `message` | `str` | Error description (defaults to "项目代码错误") |

**Usage Patterns:**
- Raised when API endpoints are not configured: [src/interface/search.py:184-185]()
- Raised for invalid operation modes: [src/interface/search.py:204-205]()
- Raised for unsupported search types: [src/interface/search.py:386-387]()

**Sources:** [src/tools/error.py:4-14]()

### CacheError

`CacheError` handles failures in cache operations, including file renaming, database access, and metadata synchronization.

| Property | Type | Description |
|----------|------|-------------|
| `message` | `str` | Error description from cache operations |

**Sources:** [src/tools/error.py:16-23]()

---

## API Response Validation

All API interface classes implement a `check_response` method to validate and parse API responses with comprehensive error handling.

### Response Validation Pattern

```mermaid
flowchart TD
    A["API Response Received"] --> B{"Parse response\nJSON"}
    B -->|Success| C{"Validate\ndata structure"}
    B -->|KeyError| D["Log error:\n'数据解析失败'"]
    C -->|Valid| E{"Check data\npresence"}
    C -->|Invalid structure| D
    E -->|Data exists| F["Append to\nself.response"]
    E -->|Empty data| G["Log warning:\nset self.finished=True"]
    D --> H["Set self.finished=True"]
    F --> I["Update cursor/offset"]
    G --> I
    I --> J["Check has_more flag"]
    J --> K["Return control to caller"]
    
    style D fill:#ffcccc
    style G fill:#ffffcc
    style F fill:#ccffcc
```

**Sources:** [src/interface/search.py:357-393](), [src/interface/detail.py:65-84](), [src/interface/hot.py:103-123]()

### KeyError Handling in API Classes

All API interface classes wrap response parsing in try-except blocks to catch `KeyError` exceptions when expected fields are missing:

```python
# Pattern used across Detail, Search, Hot, Info classes
try:
    if not (d := data_dict[data_key]):
        self.log.warning(error_text)
    else:
        self.response = d
except KeyError:
    self.log.error(_("数据解析失败，请告知作者处理: {data}").format(data=data_dict))
```

| API Class | Response Key | Error Behavior |
|-----------|--------------|----------------|
| `Detail` | `aweme_detail` | Log error, empty response |
| `DetailTikTok` | `itemInfo.itemStruct` | Log error, empty response |
| `Search` | `data` / `user_list` | Log error, set `finished=True` |
| `Hot` | `data.word_list` | Log error, continue iteration |
| `Info` | `data` | Log warning, empty response |

**Sources:** [src/interface/detail.py:75-83](), [src/interface/detail_tiktok.py:73-81](), [src/interface/search.py:367-393](), [src/interface/hot.py:115-122](), [src/interface/info.py:56-64]()

---

## File Operation Error Handling

The `Cache` class implements robust error handling for file system operations with automatic retry logic.

### File Rename Error Handling

```mermaid
flowchart LR
    A["__rename(old, new)"] --> B["Try: old.rename(new)"]
    B -->|Success| C["Return True"]
    B -->|PermissionError| D["Log: '文件被占用'"]
    B -->|FileExistsError| E["Log: '名称重复'"]
    B -->|OSError| F["Log: '预期之外的错误'"]
    D --> G["Return False\n(Triggers retry)"]
    E --> H["Return False\n(Triggers retry)"]
    F --> I["Return True\n(Skip retry)"]
    
    J["@Retry.retry_limited"] -.->|Decorates| A
    G -.->|"Max retries"| J
    H -.->|"Max retries"| J
```

**Sources:** [src/manager/cache.py:213-243]()

### Exception Types and Handling Strategy

| Exception | Scenario | Action | Retry Eligible |
|-----------|----------|--------|----------------|
| `PermissionError` | File/folder in use | Log error with file path | Yes |
| `FileExistsError` | Duplicate name | Log error with conflicting path | Yes |
| `OSError` | Unexpected filesystem error | Log error, skip retry | No |

The `@Retry.retry_limited` decorator (referenced but not shown in provided files) enables automatic retry with configurable limits for recoverable errors.

**Sources:** [src/manager/cache.py:213-243]()

---

## Error Logging Architecture

The system employs a dual-output logging strategy: console display for user visibility and file logging for debugging.

### Logging Flow

```mermaid
graph TD
    subgraph "Error Sources"
        API[API Response Errors]
        FILE[File Operation Errors]
        CACHE[Cache Operation Errors]
        PARSE[Data Parsing Errors]
    end
    
    subgraph "Logger Components"
        LOG[parameter.logger]
        CONSOLE[parameter.console]
    end
    
    subgraph "Output Destinations"
        CONSOLE_OUT[Console Output<br/>ColorfulConsole]
        LOG_FILE[Log Files<br/>Timestamped]
    end
    
    API --> LOG
    FILE --> CONSOLE
    CACHE --> LOG
    PARSE --> LOG
    
    FILE --> LOG
    
    LOG -->|"log.error()"| LOG_FILE
    LOG -->|"log.warning()"| LOG_FILE
    LOG -->|"log.info()"| LOG_FILE
    
    CONSOLE -->|"console.error()"| CONSOLE_OUT
    CONSOLE -->|"console.warning()"| CONSOLE_OUT
    
    LOG -.->|"Critical errors"| CONSOLE_OUT
```

**Sources:** [src/manager/cache.py:22-24](), [src/interface/search.py:369-392](), [src/interface/detail.py:76-83]()

### Log Levels and Methods

| Method | Use Case | Output Destination | Translation Support |
|--------|----------|-------------------|-------------------|
| `log.error()` | API parsing failures, unexpected errors | Log file + console | Yes |
| `log.warning()` | Empty responses, skipped operations | Log file | Yes |
| `log.info()` | Cache updates, successful renames | Log file only (if `False` param) | No |
| `console.error()` | File operation failures | Console only | Yes |
| `console.warning()` | User-facing warnings | Console only | Yes |

**Sources:** [src/manager/cache.py:54,74,114,133,210,224,231,238](), [src/interface/search.py:369,390-392]()

---

## Graceful Degradation Patterns

The system implements multiple strategies to continue operation despite errors.

### Batch Operation Failure Handling

The `failure_handling()` function in `src/custom/function.py` determines whether to continue processing after failures in batch operations:

```python
def failure_handling() -> bool:
    """批量下载账号作品模式 和 批量下载合集作品模式 获取数据失败时，是否继续执行"""
    return True  # Default: continue execution
```

| Configuration | Behavior | Use Case |
|--------------|----------|----------|
| `return True` | Continue processing next account/mix | Maximize data collection |
| `return False` | Stop processing on first failure | Strict error handling |
| `return bool(input(...))` | Prompt user for decision | Interactive control |

**Sources:** [src/custom/function.py:22-29]()

### Search Operation Degradation

```mermaid
stateDiagram-v2
    [*] --> CheckAPI
    CheckAPI --> ValidateAPI: API configured
    CheckAPI --> RaiseError: API is None
    
    ValidateAPI --> MakeRequest
    MakeRequest --> ParseResponse
    
    ParseResponse --> ValidateData: Parse success
    ParseResponse --> LogError: KeyError
    
    ValidateData --> AppendData: Data present
    ValidateData --> SetFinished: Data empty/invalid
    
    AppendData --> CheckHasMore
    LogError --> SetFinished
    SetFinished --> ReturnResponse
    
    CheckHasMore --> ContinueLoop: has_more=True
    CheckHasMore --> ReturnResponse: has_more=False
    
    ContinueLoop --> MakeRequest
    ReturnResponse --> [*]
    
    RaiseError --> [*]
    
    note right of LogError
        Set finished=True
        Return partial results
    end note
```

**Sources:** [src/interface/search.py:183-206,357-393]()

### Empty Response Handling

When API responses are empty or invalid, the system:

1. **Logs appropriate message** based on severity
2. **Sets `finished=True`** flag to stop pagination
3. **Returns partial results** if any were collected before error
4. **Appends empty list** `[[]]` for consistent return types

**Example from Search class:**

```python
elif len(d) == 0:
    if not self.response:
        self.response.append([])  # Ensure non-None return
    self.finished = True
```

**Sources:** [src/interface/search.py:371-374]()

---

## Error Context and Translation

All error messages support internationalization through the `_()` translation function.

### Translation Integration

```mermaid
graph LR
    A[Error Occurs] --> B["Generate message<br/>using _() function"]
    B --> C{Language Setting}
    C -->|Chinese| D["中文错误信息"]
    C -->|English| E["English error message"]
    D --> F[Log/Display]
    E --> F
    
    G[src/translation] -.->|Provides| B
```

**Sources:** [src/interface/search.py:390-392](), [src/interface/detail.py:82](), [src/manager/cache.py:224-242]()

### Common Error Messages

| English Template | Chinese Template | Context |
|-----------------|------------------|---------|
| `"Failed to parse data, please notify author: {data}"` | `"数据解析失败，请告知作者处理: {data}"` | API parsing failure |
| `"{type} {old} is in use, rename failed: {error}"` | `"{type} {old}被占用，重命名失败: {error}"` | File permission error |
| `"{type} {new} name duplicated, rename failed: {error}"` | `"{type} {new}名称重复，重命名失败: {error}"` | File exists error |
| `"Unexpected error processing {type} {old}: {error}"` | `"处理{type} {old}时发生预期之外的错误: {error}"` | Generic filesystem error |

**Sources:** [src/manager/cache.py:224-242](), [src/interface/search.py:390-392](), [src/interface/detail.py:82](), [src/interface/detail_tiktok.py:79-81](), [src/interface/hot.py:120-122]()

---

## Constants and Configuration

Error handling behavior is influenced by system-wide constants defined in `src/custom/internal.py`.

### Retry and Timeout Configuration

| Constant | Value | Purpose |
|----------|-------|---------|
| `RETRY` | `5` | Maximum retry attempts for network operations |
| `TIMEOUT` | `10` | Network request timeout in seconds |

**Sources:** [src/custom/internal.py:41-42]()

These constants are imported and used throughout the application for consistent error handling behavior:

```python
from src.custom import RETRY, TIMEOUT
```

**Sources:** [src/custom/__init__.py:19,21]()

---

## Error Handling Best Practices

The codebase demonstrates several consistent patterns:

### Pattern 1: Try-Except with Logging

```python
try:
    # Attempt operation
    result = data_dict[expected_key]
except KeyError:
    self.log.error(_("Error message with context: {data}").format(data=data_dict))
    # Set failure state
```

### Pattern 2: Validation Before Processing

```python
if not self.api:
    raise DownloaderError
# Proceed with API request
```

### Pattern 3: Graceful State Management

```python
if not valid_data:
    self.log.warning(error_text)
    self.finished = True  # Stop further processing
else:
    self.process_data(valid_data)
```

### Pattern 4: Multi-Level Error Reporting

```python
# Console output for user visibility
self.console.error(_("User-facing error message"))
# Log file for debugging
self.log.error("Detailed technical error", False)
```

**Sources:** [src/interface/search.py:357-393](), [src/interface/detail.py:65-84](), [src/manager/cache.py:213-243]()

---

# Page: Constants and Configuration

# Constants and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/custom/__init__.py](src/custom/__init__.py)
- [src/custom/function.py](src/custom/function.py)
- [src/custom/internal.py](src/custom/internal.py)
- [src/custom/static.py](src/custom/static.py)

</details>



This page documents the static constants, configurable parameters, and system-level configuration values used throughout DouK-Downloader. These constants define project metadata, network request parameters, HTTP headers, data extraction indices, and runtime behaviors that are shared across all system components.

For runtime configuration management via `settings.json` and the `Parameter` class, see [Configuration System](#2.2). For authentication-specific constants like token generation, see [Token Generation](#3.2).

---

## Overview and Organization

DouK-Downloader's constants are organized into three primary modules within the `src/custom/` package:

- **`internal.py`**: Project metadata, version information, network settings, HTTP headers, and URL extraction indices
- **`static.py`**: Adjustable static configuration for concurrency, server settings, colors, and file validation
- **`function.py`**: Customizable behavior functions for rate limiting, filtering, and token validation

All constants are re-exported through `src/custom/__init__.py` for convenient access throughout the codebase.

**Constants Organization Hierarchy**

```mermaid
graph TB
    subgraph "src/custom Package"
        INIT["__init__.py<br/>Central Export Point"]
        
        subgraph "internal.py"
            META["Project Metadata<br/>VERSION_MAJOR/MINOR<br/>PROJECT_NAME<br/>REPOSITORY/LICENCE"]
            NET["Network Constants<br/>RETRY/TIMEOUT<br/>USERAGENT"]
            HEADERS["HTTP Headers<br/>PARAMS_HEADERS<br/>DATA_HEADERS<br/>DOWNLOAD_HEADERS"]
            INDICES["URL Extraction Indices<br/>VIDEO_INDEX<br/>IMAGE_INDEX<br/>MUSIC_INDEX"]
            PATHS["Path Constants<br/>PROJECT_ROOT<br/>BLANK_PREVIEW"]
        end
        
        subgraph "static.py"
            CONCUR["Concurrency<br/>MAX_WORKERS"]
            SERVER["Server Config<br/>SERVER_HOST<br/>SERVER_PORT"]
            COLORS["Console Colors<br/>ERROR/WARNING/INFO<br/>MASTER/PROMPT"]
            FILES["File Validation<br/>FILE_SIGNATURES<br/>FILE_SIGNATURES_LENGTH"]
            MISC["Miscellaneous<br/>TEXT_REPLACEMENT<br/>COOKIE_UPDATE_INTERVAL"]
        end
        
        subgraph "function.py"
            FUNCS["Configurable Functions<br/>wait()<br/>failure_handling()<br/>condition_filter()<br/>suspend()<br/>is_valid_token()"]
        end
    end
    
    INIT --> META
    INIT --> NET
    INIT --> HEADERS
    INIT --> INDICES
    INIT --> PATHS
    INIT --> CONCUR
    INIT --> SERVER
    INIT --> COLORS
    INIT --> FILES
    INIT --> MISC
    INIT --> FUNCS
    
    META --> USAGE1["Application Initialization<br/>CLI Display<br/>Update Checks"]
    NET --> USAGE2["API Requests<br/>Downloader<br/>Error Handling"]
    HEADERS --> USAGE3["API/APITikTok<br/>Requester<br/>Downloader"]
    INDICES --> USAGE4["Extractor<br/>Data Normalization"]
    CONCUR --> USAGE5["Downloader<br/>Thread Pool"]
    FILES --> USAGE6["Downloader<br/>File Integrity"]
```

Sources: [src/custom/__init__.py:1-72](), [src/custom/internal.py:1-116](), [src/custom/static.py:1-58]()

---

## Project Metadata

Project-level metadata constants define version information, repository URLs, and legal disclaimers.

### Version Information

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `VERSION_MAJOR` | int | 5 | Major version number |
| `VERSION_MINOR` | int | 8 | Minor version number |
| `VERSION_BETA` | bool | True | Beta/stable release flag |
| `__VERSION__` | str | "5.8.beta" | Formatted version string |
| `PROJECT_NAME` | str | "DouK-Downloader V5.8 Beta" | Full project display name |

The version string is dynamically constructed based on beta status:

```python
# Format: {MAJOR}.{MINOR}.{'beta' if VERSION_BETA else 'stable'}
__VERSION__ = f"{VERSION_MAJOR}.{VERSION_MINOR}.{'beta' if VERSION_BETA else 'stable'}"
```

Sources: [src/custom/internal.py:5-11]()

### Repository and Documentation URLs

| Constant | Value | Purpose |
|----------|-------|---------|
| `REPOSITORY` | `https://github.com/JoeanAmier/TikTokDownloader` | Source code repository |
| `LICENCE` | `GNU General Public License v3.0` | License identifier |
| `DOCUMENTATION_URL` | `https://github.com/.../wiki/Documentation` | Wiki documentation |
| `RELEASES` | `https://github.com/.../releases/latest` | Latest release download page |

These URLs are used in:
- Application startup banner display
- Update check functionality
- Help text and error messages
- API response metadata

Sources: [src/custom/internal.py:13-16]()

### Legal Disclaimer

The `DISCLAIMER_TEXT` constant contains a comprehensive 13-point Chinese-language disclaimer covering:

1. User liability for project usage
2. Code quality and security limitations
3. Third-party dependency responsibilities
4. GPLv3 compliance requirements
5. Legal compliance obligations
6. Intellectual property restrictions
7. Data handling compliance
8. Limitation of developer liability
9. No commercial versions disclaimer
10. Secondary development liability
11. Patent and commercial use restrictions
12. Service termination rights
13. Disclaimer update rights

This multi-line string is displayed during application initialization and must be accepted before proceeding. It's referenced in the Terminal Interface startup sequence.

Sources: [src/custom/internal.py:18-39]()

### File System Paths

| Constant | Value | Purpose |
|----------|-------|---------|
| `PROJECT_ROOT` | `Path(__file__)/.../../Volume/` | Root storage directory |
| `BLANK_PREVIEW` | `static/images/blank.png` | Placeholder preview image |

The `PROJECT_ROOT` is automatically created if it doesn't exist and serves as the base directory for all downloaded content, logs, and configuration files.

Sources: [src/custom/internal.py:3-4](), [src/custom/internal.py:89]()

---

## Network Configuration Constants

Network-level constants control request retry behavior, timeouts, and user agent strings.

### Request Parameters

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `RETRY` | int | 5 | Maximum retry attempts for failed requests |
| `TIMEOUT` | int | 10 | HTTP request timeout in seconds |
| `USERAGENT` | str | Chrome 139.0.0.0 Windows | Default User-Agent string |

These constants are used throughout the networking layer:
- `RETRY`: Referenced in download retry loops and API request error handling
- `TIMEOUT`: Applied to all HTTPX client configurations
- `USERAGENT`: Embedded in all HTTP headers to simulate browser requests

Sources: [src/custom/internal.py:41-48]()

---

## HTTP Headers Configuration

DouK-Downloader maintains multiple header configurations for different request types and platforms. Each header set is optimized for specific API endpoints or operations.

### Header Sets Overview

```mermaid
graph LR
    subgraph "Platform-Agnostic Headers"
        BLANK["BLANK_HEADERS<br/>Minimal UA only"]
        PHONE["PHONE_HEADERS<br/>iPhone UA"]
    end
    
    subgraph "Douyin Headers"
        PARAMS_DY["PARAMS_HEADERS<br/>Parameter Generation"]
        DATA_DY["DATA_HEADERS<br/>Data Fetching"]
        DOWN_DY["DOWNLOAD_HEADERS<br/>File Downloads"]
        QR_DY["QRCODE_HEADERS<br/>QR Code Requests"]
    end
    
    subgraph "TikTok Headers"
        PARAMS_TK["PARAMS_HEADERS_TIKTOK<br/>Parameter Generation"]
        DATA_TK["DATA_HEADERS_TIKTOK<br/>Data Fetching"]
        DOWN_TK["DOWNLOAD_HEADERS_TIKTOK<br/>File Downloads"]
    end
    
    USERAGENT["USERAGENT<br/>Chrome 139 Windows"]
    REFERER_DY["REFERER<br/>douyin.com"]
    REFERER_TK["REFERER_TIKTOK<br/>tiktok.com"]
    
    USERAGENT --> BLANK
    USERAGENT --> PARAMS_DY
    USERAGENT --> DATA_DY
    USERAGENT --> DOWN_DY
    
    REFERER_DY --> PARAMS_DY
    REFERER_DY --> DATA_DY
    REFERER_DY --> DOWN_DY
    REFERER_DY --> QR_DY
    
    REFERER_TK --> PARAMS_TK
    REFERER_TK --> DATA_TK
    REFERER_TK --> DOWN_TK
    
    PARAMS_DY --> PARAMS_TK
    DATA_DY --> DATA_TK
    DOWN_DY --> DOWN_TK
```

Sources: [src/custom/internal.py:44-87]()

### Header Specifications

**BLANK_HEADERS** - Minimal headers for generic requests
```python
{
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ..."
}
```

**PHONE_HEADERS** - Mobile device simulation
```python
{
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 ...) Safari/604.1"
}
```

**PARAMS_HEADERS** - API parameter generation requests
```python
{
    "Accept": "*/*",
    "Accept-Encoding": "*/*",
    "Content-Type": "text/plain;charset=UTF-8",
    "Referer": "https://www.douyin.com/?recommend=1",
    "User-Agent": USERAGENT
}
```

**DATA_HEADERS** - Data fetching requests
```python
{
    "Accept": "*/*",
    "Accept-Encoding": "*/*",
    "Referer": "https://www.douyin.com/?recommend=1",
    "User-Agent": USERAGENT
}
```

**DOWNLOAD_HEADERS** - File download requests
```python
{
    "Accept": "*/*",
    "Range": "bytes=0-",  # Enable resume capability
    "Referer": "https://www.douyin.com/?recommend=1",
    "User-Agent": USERAGENT
}
```

**QRCODE_HEADERS** - QR code image requests
```python
{
    "Accept": "*/*",
    "Accept-Encoding": "*/*",
    "Referer": "https://www.douyin.com/?recommend=1",
    "User-Agent": USERAGENT
}
```

### Platform-Specific Variants

TikTok headers are derived from Douyin headers using dictionary merge operations:

```python
PARAMS_HEADERS_TIKTOK = PARAMS_HEADERS | {"Referer": REFERER_TIKTOK}
DATA_HEADERS_TIKTOK = DATA_HEADERS | {"Referer": REFERER_TIKTOK}
DOWNLOAD_HEADERS_TIKTOK = DOWNLOAD_HEADERS | {"Referer": REFERER_TIKTOK}
```

The only difference is the `Referer` field:
- Douyin: `https://www.douyin.com/?recommend=1`
- TikTok: `https://www.tiktok.com/explore`

### Usage Mapping

| Header Set | Used By | Purpose |
|------------|---------|---------|
| `BLANK_HEADERS` | `Requester` | Generic HTTP requests |
| `PHONE_HEADERS` | `LinkExtractor` | Mobile URL resolution |
| `PARAMS_HEADERS` | `API` | ABogus signature requests |
| `PARAMS_HEADERS_TIKTOK` | `APITikTok` | XBogus signature requests |
| `DATA_HEADERS` | `API.request_data()` | Douyin API data fetching |
| `DATA_HEADERS_TIKTOK` | `APITikTok.request_data()` | TikTok API data fetching |
| `DOWNLOAD_HEADERS` | `Downloader.request_file()` | Douyin media downloads |
| `DOWNLOAD_HEADERS_TIKTOK` | `Downloader.request_file()` | TikTok media downloads |
| `QRCODE_HEADERS` | Cookie QR code generation | QR code image retrieval |

Sources: [src/custom/internal.py:49-87]()

---

## URL Extraction Indices

URL extraction indices define which element in nested URL arrays should be selected when extracting media URLs from API responses. Douyin and TikTok APIs often return multiple quality/format options as arrays, and these indices specify the preferred selection.

### Index Constants Table

| Constant | Value | Platform | Purpose |
|----------|-------|----------|---------|
| `VIDEO_INDEX` | -1 | Douyin | Main video URL (last = highest quality) |
| `VIDEO_TIKTOK_INDEX` | 0 | TikTok | Main video URL (first = highest quality) |
| `IMAGE_INDEX` | -1 | Douyin | Image carousel item URL |
| `IMAGE_TIKTOK_INDEX` | -1 | TikTok | Image carousel item URL |
| `VIDEOS_INDEX` | -1 | Douyin | Video variant selection |
| `DYNAMIC_COVER_INDEX` | -1 | Douyin | Animated cover image |
| `STATIC_COVER_INDEX` | -1 | Douyin | Static cover thumbnail |
| `MUSIC_INDEX` | -1 | Douyin | Background music audio URL |
| `COMMENT_IMAGE_INDEX` | -1 | Douyin | Comment attached image |
| `COMMENT_STICKER_INDEX` | -1 | Douyin | Comment sticker image |
| `LIVE_COVER_INDEX` | -1 | Douyin | Live stream cover image |
| `AUTHOR_COVER_INDEX` | -1 | Douyin | Author profile cover |
| `HOT_WORD_COVER_INDEX` | -1 | Douyin | Hot word topic cover |
| `COMMENT_IMAGE_LIST_INDEX` | 0 | Douyin | Comment image list item |
| `BITRATE_INFO_TIKTOK_INDEX` | 0 | TikTok | Bitrate info selection |
| `LIVE_DATA_INDEX` | 0 | Both | Live stream data element |
| `AVATAR_LARGER_INDEX` | 0 | Both | Larger avatar URL |
| `AUTHOR_COVER_URL_INDEX` | 0 | Douyin | Author cover URL variant |
| `SEARCH_USER_INDEX` | 0 | Douyin | Search result user selection |
| `SEARCH_AVATAR_INDEX` | 0 | Douyin | Search result avatar |
| `MUSIC_COLLECTION_COVER_INDEX` | 0 | Douyin | Music collection cover |
| `MUSIC_COLLECTION_DOWNLOAD_INDEX` | 0 | Douyin | Music collection download URL |

### Index Selection Strategy

```mermaid
graph TB
    API_RESPONSE["API Response<br/>Nested URL Arrays"]
    
    QUALITY_SORT{"Platform<br/>Sorting?"}
    
    DOUYIN_LAST["Index: -1<br/>Select Last Element<br/>Highest Quality Last"]
    TIKTOK_FIRST["Index: 0<br/>Select First Element<br/>Highest Quality First"]
    
    EXTRACTOR["Extractor Class<br/>apply_index()<br/>Select URL"]
    
    FINAL_URL["Final URL<br/>Used for Download"]
    
    API_RESPONSE --> QUALITY_SORT
    QUALITY_SORT -->|Douyin| DOUYIN_LAST
    QUALITY_SORT -->|TikTok| TIKTOK_FIRST
    
    DOUYIN_LAST --> EXTRACTOR
    TIKTOK_FIRST --> EXTRACTOR
    
    EXTRACTOR --> FINAL_URL
```

**Platform Differences**:
- **Douyin**: API returns URLs with highest quality last → Use index `-1`
- **TikTok**: API returns URLs with highest quality first → Use index `0`

### Usage in Extractor

The `Extractor` class uses these indices when processing API responses:

```python
# Example usage in Extractor
video_url = self.safe_extract(data, "video.play_addr.url_list", None)
if video_url:
    selected_url = video_url[VIDEO_INDEX]  # -1 for Douyin, selects last
```

This pattern is repeated for all media types: videos, images, covers, music, and live streams. The indices ensure consistent quality selection across different API response structures.

Sources: [src/custom/internal.py:91-112]()

---

## Static Configuration Parameters

The `static.py` module contains adjustable configuration parameters that control runtime behavior but don't require recompilation to modify.

### Concurrency Control

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `MAX_WORKERS` | int | 4 | Maximum concurrent file download threads |

This value controls the thread pool size in the `Downloader` class. Higher values increase download speed but consume more bandwidth and system resources. For live streams, this limit does not apply; each live stream uses a dedicated process.

**Usage**: [src/application/downloader.py] creates a semaphore with `MAX_WORKERS` limit.

Sources: [src/custom/static.py:1-2]()

### Text Processing

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `TEXT_REPLACEMENT` | dict | `{" ": " "}` | Illegal character replacement map |

This dictionary defines character substitutions applied to filenames and folder names to ensure file system compatibility. Keys are characters to replace; values are replacement characters.

**Current Rule**: Replace full-width spaces with half-width spaces.

**Extensibility**: Add additional mappings to handle platform-specific illegal characters:
```python
TEXT_REPLACEMENT = {
    " ": " ",      # Full-width to half-width space
    "/": "_",      # Forward slash to underscore
    "\\": "_",     # Backslash to underscore
    ":": "：",     # Colon to full-width colon
}
```

Sources: [src/custom/static.py:4-7]()

### Server Configuration

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `SERVER_HOST` | str | `0.0.0.0` | FastAPI server bind address |
| `SERVER_PORT` | int | 5555 | FastAPI server port |

These constants configure the Web API server (see [Web API](#4.2)). 

**Host Values**:
- `0.0.0.0`: Listen on all network interfaces (remote access enabled)
- `127.0.0.1`: Listen only on localhost (local access only)

**Port**: Default 5555; must be available and not blocked by firewall.

Sources: [src/custom/static.py:9-12]()

### Authentication Refresh

| Constant | Type | Value | Purpose |
|----------|------|-------|---------|
| `COOKIE_UPDATE_INTERVAL` | int | 900 | Cookie refresh interval (seconds) |

Defines how frequently the background thread regenerates authentication tokens (MsToken, TtWid). Default 900 seconds = 15 minutes.

This periodic update maintains valid authentication state for long-running operations. The update thread runs in `Parameter` class initialization.

Sources: [src/custom/static.py:15-16]()

### Console Color Scheme

Color constants define the appearance of terminal output using Rich library color syntax.

| Constant | Value | Usage |
|----------|-------|-------|
| `MASTER` | `b #fff200` | Primary titles and banners |
| `PROMPT` | `b turquoise2` | User input prompts |
| `GENERAL` | `b bright_white` | General informational text |
| `PROGRESS` | `b bright_magenta` | Progress indicators |
| `ERROR` | `b bright_red` | Error messages |
| `WARNING` | `b bright_yellow` | Warning messages |
| `INFO` | `b bright_green` | Success/info messages |
| `DEBUG` | `b dark_orange` | Debug output |

**Format**: `b` prefix = bold; color names support standard names, hex codes (#RRGGBB), or RGB tuples.

These constants are used by the `ColorfulConsole` class for consistent styled output throughout the application.

Sources: [src/custom/static.py:18-26]()

---

## File Type Validation

File type signatures enable integrity checking and format validation for downloaded files.

### FILE_SIGNATURES Tuple

A tuple of 3-element tuples defining magic byte signatures for supported file types:

**Structure**: `(offset: int, signature: bytes, extension: str)`

```python
FILE_SIGNATURES = (
    (0, b"\xff\xd8\xff", "jpg"),                    # JPEG
    (0, b"\x89\x50\x4e\x47\x0d\x0a\x1a\x0a", "png"), # PNG
    (4, b"\x66\x74\x79\x70\x61\x76\x69\x66", "avif"), # AVIF
    (4, b"\x66\x74\x79\x70\x68\x65\x69\x63", "heic"), # HEIC
    (8, b"\x57\x45\x42\x50", "webp"),               # WebP
    (4, b"\x66\x74\x79\x70\x4d\x53\x4e\x56", "mp4"), # MP4 (MSNV)
    (4, b"\x66\x74\x79\x70\x69\x73\x6f\x6d", "mp4"), # MP4 (isom)
    (4, b"\x66\x74\x79\x70\x6d\x70\x34\x32", "m4v"), # M4V
    (4, b"\x66\x74\x79\x70\x71\x74\x20\x20", "mov"), # MOV
    (0, b"\x1a\x45\xdf\xa3", "mkv"),                # MKV
    (0, b"\x00\x00\x01\xb3", "mpg"),                # MPEG (sequence start)
    (0, b"\x00\x00\x01\xba", "mpg"),                # MPEG (pack start)
    (0, b"\x46\x4c\x56\x01", "flv"),                # FLV
    (8, b"\x41\x56\x49\x20", "avi"),                # AVI
)
```

**Supported Formats**:
- **Images**: JPG, PNG, AVIF, HEIC, WebP
- **Videos**: MP4, M4V, MOV, MKV, MPG, FLV, AVI

### FILE_SIGNATURES_LENGTH

Calculated maximum read length required to validate any signature:

```python
FILE_SIGNATURES_LENGTH = max(
    offset + len(signature) for offset, signature, _ in FILE_SIGNATURES
)
```

This value determines how many bytes must be read from a file to perform complete signature validation.

### Validation Flow

```mermaid
graph TB
    DOWNLOAD["Downloaded File<br/>Temporary Storage"]
    
    READ_HEAD["Read First<br/>FILE_SIGNATURES_LENGTH<br/>Bytes"]
    
    CHECK_SIG{"Match Any<br/>Signature?"}
    
    VALID["Valid File<br/>Move to Final Storage"]
    INVALID["Invalid File<br/>Retry Download"]
    
    DOWNLOAD --> READ_HEAD
    READ_HEAD --> CHECK_SIG
    
    CHECK_SIG -->|Match Found| VALID
    CHECK_SIG -->|No Match| INVALID
    
    subgraph "Signature Matching"
        LOOP["For Each Signature"]
        EXTRACT["Extract bytes[offset:offset+len]"]
        COMPARE["Compare with signature"]
        
        LOOP --> EXTRACT
        EXTRACT --> COMPARE
    end
    
    CHECK_SIG --> LOOP
```

**Implementation**: The `Downloader` class reads the file header and compares against each signature in the tuple. If no match is found, the file is considered corrupted and triggers a retry.

**References**: 
- [Wikipedia: List of file signatures](https://en.wikipedia.org/wiki/List_of_file_signatures)
- [Gary Kessler's File Signatures](https://www.garykessler.net/library/file_sigs.html)

Sources: [src/custom/static.py:28-57]()

---

## Configurable Functions

The `function.py` module provides customizable behavior functions that users can modify without understanding the entire codebase. These functions act as extension points for tailoring application behavior.

### Function Overview

```mermaid
graph LR
    subgraph "Rate Limiting"
        WAIT["wait()<br/>Request Delay"]
        SUSPEND["suspend()<br/>Batch Pause"]
    end
    
    subgraph "Decision Logic"
        FAILURE["failure_handling()<br/>Continue on Error?"]
        FILTER["condition_filter()<br/>Custom Filtering"]
    end
    
    subgraph "Authentication"
        TOKEN["is_valid_token()<br/>API Token Validation"]
    end
    
    API_CALL["API Request"] --> WAIT
    BATCH_OP["Batch Operation"] --> FAILURE
    BATCH_OP --> SUSPEND
    DATA_ITEM["Data Item"] --> FILTER
    API_REQ["Web API Request"] --> TOKEN
    
    WAIT --> DELAY["Sleep Random<br/>0.5-2.0 seconds"]
    SUSPEND --> PAUSE["Sleep 5 minutes<br/>Every 10 items"]
    FAILURE --> CONTINUE["Return True<br/>Always Continue"]
    FILTER --> ACCEPT["Return True<br/>Accept All"]
    TOKEN --> VALID["Return True<br/>All Valid"]
```

Sources: [src/custom/function.py:1-68]()

### wait() - Request Rate Limiting

**Signature**: `async def wait() -> None`

**Purpose**: Introduces delay between API data requests to avoid rate limiting.

**Default Behavior**: Random delay between 0.5-2.0 seconds
```python
await sleep(randint(5, 20) * 0.1)  # 0.5 to 2.0 seconds
```

**Alternatives** (commented in source):
```python
# Fixed delay
await sleep(1)

# No delay
pass
```

**Scope**: Affects only data fetching API calls, not file downloads.

**Customization**: Adjust the `randint()` range or switch to fixed/no delay based on rate limit tolerance.

Sources: [src/custom/function.py:10-19]()

### failure_handling() - Batch Error Recovery

**Signature**: `def failure_handling() -> bool`

**Purpose**: Determines whether batch operations should continue after encountering data fetch errors.

**Default Behavior**: Always continue (`return True`)

**Alternatives**:
```python
# Prompt user for decision
return bool(input(_("Continue processing? (Enter=stop, any key=continue): ")))

# Always stop
return False
```

**Scope**: Applies to:
- Batch account downloads
- Batch collection/mix downloads

When an account or collection fails to fetch data, this function determines if subsequent items should be processed or if the entire batch should abort.

Sources: [src/custom/function.py:22-29]()

### condition_filter() - Custom Data Filtering

**Signature**: `def condition_filter(data: dict) -> bool`

**Purpose**: Applies custom filtering rules to individual works/posts based on metadata.

**Parameters**:
- `data`: Dictionary containing work metadata (likes, comments, resolution, type, etc.)

**Return**: 
- `True`: Include item in results
- `False`: Exclude item from results

**Default Behavior**: Accept all items (`return True`)

**Example Customizations**:
```python
# Filter by video resolution
if data["ratio"] in ("720p", "540p"):
    return False  # Exclude low-quality videos

# Filter by engagement
if data["digg_count"] < 1000:
    return False  # Exclude posts with <1000 likes

# Filter by content type
if data["type"] == "image":
    return False  # Exclude image carousels
```

**Available Fields**: The `data` dict contains all fields extracted by the `Extractor` class (see [Data Extraction](#5.3)).

Sources: [src/custom/function.py:32-39]()

### suspend() - Batch Processing Throttle

**Signature**: `async def suspend(count: int, console: "ColorfulConsole") -> None`

**Purpose**: Pauses execution periodically during large-scale batch operations to avoid account/IP restrictions.

**Parameters**:
- `count`: Current item count in batch operation
- `console`: ColorfulConsole instance for displaying pause messages

**Default Behavior**: Pause for 5 minutes every 10 items

```python
batches = 10  # Process 10 items per batch
if not count % batches:
    rest_time = 60 * 5  # 5 minutes
    console.print(f"Pausing after {batches} items for {rest_time} seconds...")
    await sleep(rest_time)
```

**Customization**:
```python
# More aggressive: pause every 5 items for 10 minutes
batches = 5
rest_time = 60 * 10

# Conservative: pause every 50 items for 2 minutes
batches = 50
rest_time = 60 * 2

# Disable suspension
pass
```

**Scope**: Only affects:
- Batch download account works mode
- Batch download collection/mix works mode

**Note**: "One data" refers to one account or one collection, not individual posts.

Sources: [src/custom/function.py:42-62]()

### is_valid_token() - API Authentication

**Signature**: `def is_valid_token(token: str) -> bool`

**Purpose**: Validates authentication tokens for Web API and Web UI modes.

**Parameters**:
- `token`: Bearer token from HTTP Authorization header

**Default Behavior**: Accept all tokens (`return True`)

**Customization Examples**:
```python
# Validate against fixed token
VALID_TOKEN = "your-secret-token-here"
return token == VALID_TOKEN

# Validate against multiple tokens
VALID_TOKENS = {"token1", "token2", "token3"}
return token in VALID_TOKENS

# Validate JWT token structure
import jwt
try:
    jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    return True
except:
    return False
```

**Usage Context**: Called by FastAPI middleware before processing API requests (see [Web API](#4.2)).

Sources: [src/custom/function.py:65-67]()

---

## Constants Usage Summary

The following table maps constants to their primary consumers in the codebase:

| Constant Category | Primary Consumers | Purpose |
|-------------------|-------------------|---------|
| Version Constants | `main.py`, Terminal Interface, API responses | Display version info, update checks |
| URL Constants | Terminal help text, Update checker | Link to documentation and releases |
| Network Constants | `API`, `APITikTok`, `Requester`, `Downloader` | Retry logic, timeout configuration |
| HTTP Headers | `API.request_data()`, `Downloader.request_file()` | Platform-specific request headers |
| URL Indices | `Extractor.safe_extract()` | Select media URLs from arrays |
| `MAX_WORKERS` | `Downloader.__init__()` | Thread pool semaphore limit |
| `TEXT_REPLACEMENT` | `Cleaner.filter_name()` | Sanitize filenames/folder names |
| Server Constants | `APIServer.__init__()` | FastAPI server configuration |
| Color Constants | `ColorfulConsole` methods | Styled terminal output |
| File Signatures | `Downloader.create_file_stream()` | File integrity validation |
| Configurable Functions | Various operation modes | Rate limiting, filtering, validation |

This comprehensive constants system provides a centralized configuration layer that maintains separation of concerns while enabling easy customization without code modification.

---

# Page: Development and Build

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Manually_build_executable_programs.yml](.github/workflows/Manually_build_executable_programs.yml)
- [.github/workflows/Release_build_executable_program.yml](.github/workflows/Release_build_executable_program.yml)
- [Dockerfile](Dockerfile)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This page documents the development environment setup, dependency management, build processes for creating standalone executables and containers, and the CI/CD automation workflows that power releases. For information about deployment options and installation methods, see [Deployment Options](#1.2).

---

## Development Environment Setup

The project requires **Python 3.12** (specifically `>=3.12,<3.13`) and uses the `uv` package manager for dependency management. The project configuration is defined in [pyproject.toml:1-116](), which specifies all metadata, dependencies, and tooling configuration.

**Key Requirements:**

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.12.x | Runtime environment |
| uv | Latest | Fast Python package manager |
| PyInstaller | Latest | Executable bundling (build only) |
| Docker | Latest | Container builds (optional) |

### Project Structure

```
TikTokDownloader/
├── main.py              # Application entry point
├── pyproject.toml       # Project configuration
├── requirements.txt     # Pinned dependencies (auto-generated)
├── uv.lock             # Dependency lock file
├── Dockerfile          # Multi-stage container build
├── src/                # Source code modules
├── static/             # Static assets (images, icons)
├── locale/             # Internationalization files
└── .github/workflows/  # CI/CD automation
```

**Sources:** [pyproject.toml:1-116](), [Dockerfile:1-48]()

---

## Dependency Management

### Dependency Specification

The project uses [pyproject.toml:11-25]() to declare dependencies with minimum version constraints:

```toml
dependencies = [
    "aiofiles>=24.1.0",
    "aiosqlite>=0.21.0",
    "emoji>=2.14.1",
    "fastapi>=0.120.3",
    "gmssl>=3.2.2",
    "httpx[socks]>=0.28.1",
    "lxml>=5.3.1",
    "openpyxl>=3.1.5",
    "pydantic>=2.10.6",
    "pyperclip>=1.9.0",
    "rich>=13.9.4",
    "rookiepy>=0.5.6",
    "uvicorn>=0.34.0",
]
```

Development dependencies are specified in [pyproject.toml:112-115]():

```toml
[dependency-groups]
dev = [
    "pytest>=8.3.5",
]
```

### Dependency Resolution

The `uv` package manager resolves dependencies and generates [requirements.txt:1-31](), which pins exact versions for reproducible builds:

```mermaid
graph LR
    pyproject["pyproject.toml<br/>Dependency Specs"]
    uv["uv Package Manager<br/>Resolver"]
    lock["uv.lock<br/>Lock File"]
    req["requirements.txt<br/>Pinned Versions"]
    
    pyproject --> uv
    uv --> lock
    uv --> req
    
    lock --> install["pip install -r requirements.txt"]
    req --> install
```

**Title:** Dependency Resolution Flow

The lock file [uv.lock:1-496]() contains full transitive dependency trees with hashes and source URLs, ensuring reproducibility across environments.

**Sources:** [pyproject.toml:11-25](), [requirements.txt:1-31](), [uv.lock:1-496]()

### Core Dependencies by Category

```mermaid
graph TB
    subgraph "Async I/O"
        aiofiles["aiofiles 24.1.0<br/>Async File Operations"]
        aiosqlite["aiosqlite 0.21.0<br/>Async SQLite"]
    end
    
    subgraph "HTTP & Networking"
        httpx["httpx[socks] 0.28.1<br/>HTTP Client + SOCKS Proxy"]
        certifi["certifi 2025.7.14<br/>SSL Certificates"]
        anyio["anyio 4.9.0<br/>Async Compatibility"]
    end
    
    subgraph "Web Framework"
        fastapi["fastapi 0.120.3<br/>API Server"]
        uvicorn["uvicorn 0.35.0<br/>ASGI Server"]
        starlette["starlette 0.49.1<br/>Web Framework Core"]
        pydantic["pydantic 2.11.7<br/>Data Validation"]
    end
    
    subgraph "Data Processing"
        lxml["lxml 6.0.0<br/>XML/HTML Parsing"]
        openpyxl["openpyxl 3.1.5<br/>Excel Export"]
        emoji["emoji 2.14.1<br/>Emoji Handling"]
    end
    
    subgraph "Security & Encryption"
        gmssl["gmssl 3.2.2<br/>SM2/SM3/SM4 Crypto"]
        rookiepy["rookiepy 0.5.6<br/>Browser Cookie Extraction"]
    end
    
    subgraph "UI & Output"
        rich["rich 14.1.0<br/>Terminal UI"]
        pyperclip["pyperclip 1.9.0<br/>Clipboard Access"]
        qrcode["qrcode 8.2<br/>QR Code Generation"]
    end
    
    fastapi --> starlette
    fastapi --> pydantic
    uvicorn --> starlette
    httpx --> certifi
    httpx --> anyio
    starlette --> anyio
```

**Title:** Core Dependency Architecture

**Sources:** [pyproject.toml:11-25](), [requirements.txt:3-30](), [uv.lock:1-496]()

---

## Build Processes

### Executable Builds with PyInstaller

The project uses **PyInstaller** to create standalone executables for Windows and macOS. The build command bundles the Python interpreter, all dependencies, and static assets into a single distributable package.

#### Build Command Structure

**Windows:**
```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.ico \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

**macOS:**
```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.icns \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

**Sources:** [.github/workflows/Release_build_executable_program.yml:34-43](), [.github/workflows/Manually_build_executable_programs.yml:29-40]()

#### PyInstaller Configuration

| Option | Purpose |
|--------|---------|
| `--icon` | Application icon (`.ico` for Windows, `.icns` for macOS) |
| `--add-data "static:static"` | Bundle static assets (images, templates) |
| `--add-data "locale:locale"` | Bundle internationalization files |
| `--collect-all emoji` | Include all emoji package data files |
| `main.py` | Entry point script |

The build outputs to `dist/main/` directory, containing all executable files and bundled resources.

**Sources:** [.github/workflows/Release_build_executable_program.yml:34-43]()

---

### Container Builds with Docker

The [Dockerfile:1-48]() implements a **multi-stage build** to minimize final image size while supporting compiled dependencies.

```mermaid
graph TB
    subgraph "Stage 1: Builder"
        base1["python:3.12-bullseye<br/>Full Build Environment"]
        deps1["apt-get install<br/>build-essential"]
        copy1["COPY requirements.txt"]
        install1["pip install --prefix=/install"]
        
        base1 --> deps1
        deps1 --> copy1
        copy1 --> install1
    end
    
    subgraph "Stage 2: Final"
        base2["python:3.12-slim<br/>Minimal Runtime"]
        copy2["COPY --from=builder /install"]
        copy3["COPY src/, locale/, static/"]
        copy4["COPY main.py"]
        expose["EXPOSE 5555"]
        volume["VOLUME /app/Volume"]
        cmd["CMD python main.py"]
        
        base2 --> copy2
        copy2 --> copy3
        copy3 --> copy4
        copy4 --> expose
        expose --> volume
        volume --> cmd
    end
    
    install1 -.->|"Copy compiled packages"| copy2
```

**Title:** Multi-Stage Docker Build Pipeline

#### Stage 1: Builder ([Dockerfile:3-18]())

- **Base:** `python:3.12-bullseye` - full Debian environment with build tools
- **Dependencies:** Installs `build-essential` for compiling native extensions
- **Installation:** Compiles all Python packages to `/install` prefix
- **Purpose:** Isolated build environment with C compilers for native dependencies

#### Stage 2: Final ([Dockerfile:22-47]())

- **Base:** `python:3.12-slim` - minimal Python runtime (~150MB vs ~900MB)
- **Copy Artifacts:** Transfers compiled packages from builder stage
- **Application:** Copies source code, assets, and internationalization files
- **Networking:** Exposes port `5555` for Web API mode
- **Persistence:** Creates volume mount point at `/app/Volume` for data storage

**Sources:** [Dockerfile:1-48]()

#### Container Build and Run Commands

```bash
# Build image
docker build -t douk-downloader .

# Run container with volume mount
docker run -d \
  -p 5555:5555 \
  -v ./output:/app/Volume \
  douk-downloader

# Interactive mode
docker run -it \
  -v ./output:/app/Volume \
  douk-downloader
```

The volume mount at `/app/Volume` persists downloaded files, configuration, and database records outside the container.

**Sources:** [Dockerfile:44-47]()

---

## CI/CD Workflows

### Release Build Workflow

The [.github/workflows/Release_build_executable_program.yml:1-59]() workflow automatically builds and publishes executables when a release is published on GitHub.

```mermaid
graph TB
    trigger["GitHub Release<br/>Published Event"]
    
    subgraph "Matrix Strategy"
        win_x64["Windows x64<br/>windows-latest"]
        win_arm["Windows ARM64<br/>windows-11-arm"]
        mac_intel["macOS Intel<br/>macos-15-intel"]
        mac_arm["macOS ARM64<br/>macos-latest"]
    end
    
    subgraph "Build Steps"
        checkout["actions/checkout@v4<br/>Clone Repository"]
        setup["actions/setup-python@v5<br/>Python 3.12"]
        deps["pip install<br/>requirements.txt + pyinstaller"]
        build["pyinstaller main.py<br/>Platform-specific flags"]
        zip["7z archive<br/>DouK-Downloader_V{tag}_{os}_{arch}.zip"]
        upload["softprops/action-gh-release@v2<br/>Upload to Release"]
    end
    
    trigger --> win_x64
    trigger --> win_arm
    trigger --> mac_intel
    trigger --> mac_arm
    
    win_x64 --> checkout
    win_arm --> checkout
    mac_intel --> checkout
    mac_arm --> checkout
    
    checkout --> setup
    setup --> deps
    deps --> build
    build --> zip
    zip --> upload
```

**Title:** Release Build Workflow Architecture

#### Workflow Configuration

**Trigger:** [.github/workflows/Release_build_executable_program.yml:3-5]()
```yaml
on:
  release:
    types: [ published ]
```

**Matrix Strategy:** [.github/workflows/Release_build_executable_program.yml:14-17]()
```yaml
strategy:
  matrix:
    os: [ windows-latest, windows-11-arm, macos-15-intel, macos-latest ]
```

This builds executables for:
- **Windows x64** (`windows-latest`)
- **Windows ARM64** (`windows-11-arm`)
- **macOS Intel** (`macos-15-intel`)
- **macOS ARM64** (`macos-latest` / Apple Silicon)

**Sources:** [.github/workflows/Release_build_executable_program.yml:1-59]()

#### Build Process Steps

1. **Repository Checkout** ([.github/workflows/Release_build_executable_program.yml:20-21]())
   ```yaml
   - uses: actions/checkout@v4
   ```

2. **Python Setup** ([.github/workflows/Release_build_executable_program.yml:23-26]())
   ```yaml
   - uses: actions/setup-python@v5
     with:
       python-version: "3.12"
   ```

3. **Dependency Installation** ([.github/workflows/Release_build_executable_program.yml:28-32]())
   ```yaml
   - run: |
       python -m pip install --upgrade pip
       pip install -r requirements.txt
       pip install pyinstaller
   ```

4. **Platform-Specific Build** ([.github/workflows/Release_build_executable_program.yml:34-43]())
   - Windows: PowerShell with `.ico` icon
   - macOS: Bash with `.icns` icon

5. **Archive Creation** ([.github/workflows/Release_build_executable_program.yml:45-48]())
   ```yaml
   - run: |
       7z a "DouK-Downloader_V${{ github.event.release.tag_name }}_${{ runner.os }}_${{ runner.arch }}.zip" ./dist/main/*
   ```

6. **Release Upload** ([.github/workflows/Release_build_executable_program.yml:50-58]())
   ```yaml
   - uses: softprops/action-gh-release@v2
     with:
       files: ./DouK-Downloader_V*.zip
       name: DouK-Downloader V${{ github.event.release.tag_name }}
       body_path: ./docs/Release_Notes.md
   ```

**Sources:** [.github/workflows/Release_build_executable_program.yml:19-58]()

---

### Manual Build Workflow

The [.github/workflows/Manually_build_executable_programs.yml:1-47]() workflow enables on-demand executable builds without creating a release, useful for testing and development.

**Trigger:** [.github/workflows/Manually_build_executable_programs.yml:3-4]()
```yaml
on:
  workflow_dispatch:  # Manual trigger from GitHub UI
```

#### Key Differences from Release Workflow

| Aspect | Release Workflow | Manual Workflow |
|--------|------------------|-----------------|
| Trigger | Release published | Manual dispatch |
| Output | Attached to release | GitHub Actions artifacts |
| Naming | `DouK-Downloader_V{tag}_{os}_{arch}.zip` | `DouK-Downloader_{os}_{arch}_{date}` |
| Retention | Permanent (with release) | 90 days (default artifact retention) |
| Purpose | Public distribution | Development testing |

#### Artifact Upload

[.github/workflows/Manually_build_executable_programs.yml:42-46]()
```yaml
- uses: actions/upload-artifact@v4
  with:
    name: DouK-Downloader_${{ runner.os }}_${{ runner.arch }}_${{ env.DATE }}
    path: dist/main/
```

Artifacts are available in the GitHub Actions run summary and can be downloaded directly from the UI.

**Sources:** [.github/workflows/Manually_build_executable_programs.yml:1-47]()

---

## Code Quality and Tooling

### Ruff Configuration

The project uses **Ruff** for linting and formatting, configured in [pyproject.toml:33-110]().

**Linting Rules:** [pyproject.toml:71-83]()
```toml
[tool.ruff.lint]
select = ["E4", "E7", "E9", "F"]  # Pyflakes + pycodestyle errors
fixable = ["ALL"]
dummy-variable-rgx = "^(_+|(_+[a-zA-Z0-9_]*[a-zA-Z0-9]+?))$"
```

**Formatting:** [pyproject.toml:85-110]()
```toml
[tool.ruff.format]
quote-style = "double"
indent-style = "space"
line-ending = "auto"
line-length = 88  # Black-compatible
```

**Sources:** [pyproject.toml:33-110]()

---

## Build Output Structure

### Executable Output

```
dist/main/
├── main.exe / main              # Executable entry point
├── _internal/                   # PyInstaller runtime files
│   ├── Python libraries
│   ├── Compiled C extensions
│   └── Dynamic libraries
├── static/                      # Static assets
│   └── images/
└── locale/                      # Internationalization files
    ├── en_US/
    └── zh_CN/
```

### Container Image Layers

```mermaid
graph TB
    layer1["python:3.12-slim base<br/>~150MB"]
    layer2["Compiled dependencies<br/>~80MB"]
    layer3["Application code<br/>~10MB"]
    layer4["Static assets + locale<br/>~5MB"]
    
    layer1 --> layer2
    layer2 --> layer3
    layer3 --> layer4
    
    total["Total Image Size<br/>~245MB"]
    
    layer4 --> total
```

**Title:** Container Image Layer Structure

**Sources:** [Dockerfile:22-38]()

---

## Development Workflow Summary

```mermaid
graph LR
    dev["Local Development<br/>Python 3.12 + uv"]
    test["Testing<br/>pytest"]
    commit["Git Commit"]
    pr["Pull Request"]
    merge["Merge to Main"]
    
    release_tag["Create Release Tag"]
    release_pub["Publish Release"]
    
    manual["Manual Build Trigger"]
    
    dev --> test
    test --> commit
    commit --> pr
    pr --> merge
    
    merge --> release_tag
    release_tag --> release_pub
    
    merge --> manual
    
    subgraph "Automated Builds"
        release_pub --> auto_build["4x Platform Matrix Build"]
        manual --> manual_build["4x Platform Matrix Build"]
        
        auto_build --> release_upload["Upload to Release"]
        manual_build --> artifact_upload["Upload as Artifact"]
    end
```

**Title:** Complete Development and Release Workflow

**Sources:** [.github/workflows/Release_build_executable_program.yml:1-59](), [.github/workflows/Manually_build_executable_programs.yml:1-47]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This page documents the project's dependencies, package management approach, and dependency resolution system. It covers the main runtime dependencies, development dependencies, version constraints, and the uv package manager configuration.

For information about the build process and executable generation, see [Build Workflows](#9.3). For Docker containerization setup, see [Containerization](#9.2).

---

## Package Management

The project uses **uv** as its package manager, configured through `pyproject.toml`. The configuration enforces Python 3.12 specifically (no support for 3.13+ yet) and manages all dependencies through PEP 518-compliant project metadata.

**Key Configuration Files:**
- **pyproject.toml**: Source of truth for project metadata and dependencies
- **requirements.txt**: Auto-generated locked requirements for pip compatibility
- **uv.lock**: Comprehensive dependency resolution with transitive dependencies and platform-specific wheels

```mermaid
graph TB
    subgraph "Configuration Sources"
        PYPROJECT["pyproject.toml<br/>Project Metadata"]
        TOOL_UV["[tool.uv.pip]<br/>uv Configuration"]
    end
    
    subgraph "Generated Artifacts"
        REQUIREMENTS["requirements.txt<br/>Pip-compatible Lockfile"]
        UV_LOCK["uv.lock<br/>Complete Resolution"]
    end
    
    subgraph "Package Manager"
        UV["uv Package Manager"]
        UV_COMPILE["uv pip compile"]
        UV_SYNC["uv sync"]
    end
    
    PYPROJECT --> UV_COMPILE
    TOOL_UV --> UV_COMPILE
    UV_COMPILE --> REQUIREMENTS
    UV_COMPILE --> UV_LOCK
    
    PYPROJECT --> UV_SYNC
    UV_LOCK --> UV_SYNC
    UV_SYNC --> INSTALL["Installed Environment"]
    
    style PYPROJECT fill:#f9f9f9
    style UV_LOCK fill:#f9f9f9
    style REQUIREMENTS fill:#f9f9f9
```

**Sources:** [pyproject.toml:1-116](), [requirements.txt:1-3](), [uv.lock:1-3]()

The `requirements.txt` file is generated with the command `uv pip compile pyproject.toml --no-deps --no-strip-extras -o requirements.txt` and includes inline comments indicating the source declaration from pyproject.toml ([requirements.txt:1-2]()).

---

## Core Dependencies

The project declares **13 main runtime dependencies** organized by functional area. All dependencies specify minimum version constraints using `>=` to allow compatible updates while maintaining stability.

### Dependency Catalog

| Dependency | Version | Purpose | Used By |
|------------|---------|---------|---------|
| **aiofiles** | >=24.1.0 | Async file I/O operations | Downloader, Cache, Storage |
| **aiosqlite** | >=0.21.0 | Async SQLite database access | Database, RecordManager, SQLLogger |
| **emoji** | >=2.14.1 | Emoji detection/handling in filenames | FileManager, NameFormat |
| **fastapi** | >=0.120.3 | Web API framework | APIServer, Web API endpoints |
| **gmssl** | >=3.2.2 | Chinese SM2/SM3/SM4 cryptography | ABogus encryption (Douyin) |
| **httpx[socks]** | >=0.28.1 | Async HTTP client with SOCKS proxy | Requester, API, APITikTok |
| **lxml** | >=5.3.1 | XML/HTML parsing | HTML response parsing (rare use) |
| **openpyxl** | >=3.1.5 | Excel XLSX file generation | XLSXLogger, Excel export |
| **pydantic** | >=2.10.6 | Data validation and models | Settings, SearchParams, API models |
| **pyperclip** | >=1.9.0 | Cross-platform clipboard access | Cookie input, Clipboard Monitor |
| **qrcode** | Not in pyproject but in requirements.txt | QR code generation | Login QR codes (if used) |
| **rich** | >=13.9.4 | Rich terminal output formatting | Console, Progress, Logger |
| **rookiepy** | >=0.5.6 | Browser cookie extraction | Cookie Manager, Browser integration |
| **uvicorn** | >=0.34.0 | ASGI web server | Web API mode server |

**Sources:** [pyproject.toml:11-25](), [requirements.txt:3-30]()

### Dependency Categories

```mermaid
graph LR
    subgraph "Async I/O"
        AIOFILES["aiofiles"]
        AIOSQLITE["aiosqlite"]
        HTTPX["httpx[socks]"]
    end
    
    subgraph "Web Framework"
        FASTAPI["fastapi"]
        UVICORN["uvicorn"]
        PYDANTIC["pydantic"]
    end
    
    subgraph "Data Processing"
        LXML["lxml"]
        OPENPYXL["openpyxl"]
        EMOJI["emoji"]
    end
    
    subgraph "Cryptography"
        GMSSL["gmssl"]
    end
    
    subgraph "User Interface"
        RICH["rich"]
        PYPERCLIP["pyperclip"]
        QRCODE["qrcode"]
    end
    
    subgraph "Authentication"
        ROOKIEPY["rookiepy"]
    end
    
    AIOFILES --> STORAGE["Storage Layer"]
    AIOSQLITE --> STORAGE
    HTTPX --> API["API Layer"]
    
    FASTAPI --> WEB_API["Web API Mode"]
    UVICORN --> WEB_API
    PYDANTIC --> MODELS["Data Models"]
    
    LXML --> PARSER["Response Parser"]
    OPENPYXL --> EXPORT["Excel Export"]
    EMOJI --> FILENAME["Filename Sanitization"]
    
    GMSSL --> ENCRYPTION["ABogus Signing"]
    
    RICH --> CONSOLE["Console Output"]
    PYPERCLIP --> CLIPBOARD["Clipboard Operations"]
    QRCODE --> QR["QR Code Display"]
    
    ROOKIEPY --> COOKIES["Browser Cookie Extract"]
```

**Sources:** [pyproject.toml:11-25]()

---

## Transitive Dependencies

The `uv.lock` file resolves **33 total packages** including transitive dependencies. Key transitive dependencies include:

### Web Framework Stack
- **starlette** (0.49.1): ASGI framework underlying FastAPI
- **anyio** (4.9.0): Async compatibility layer
- **sniffio** (1.3.1): Async library detection

### HTTP Client Stack
- **httpcore** (1.0.9): Low-level HTTP protocol implementation
- **h11** (0.16.0): HTTP/1.1 protocol parser
- **certifi** (2025.7.14): Mozilla CA certificate bundle
- **socksio** (1.0.0): SOCKS proxy protocol support (via httpx[socks] extra)

### Pydantic Stack
- **pydantic-core** (2.33.2): Rust-based validation core
- **annotated-types** (0.7.0): Type annotation utilities
- **typing-extensions** (4.14.1): Backported typing features
- **typing-inspection** (0.4.1): Type introspection utilities
- **annotated-doc** (0.0.3): Documentation from type annotations

### Cryptography Stack
- **pycryptodomex** (3.23.0): Cryptographic primitives (required by gmssl)

### Rich Console Stack
- **markdown-it-py** (3.0.0): Markdown parsing for rich rendering
- **mdurl** (0.1.2): URL utilities for markdown
- **pygments** (2.19.2): Syntax highlighting

### Excel Export Stack
- **et-xmlfile** (2.0.0): XML file handling for openpyxl

### Platform Support
- **colorama** (0.4.6): ANSI color support on Windows
- **click** (8.2.1): CLI framework (used by uvicorn)

**Sources:** [uv.lock:1-496]()

```mermaid
graph TB
    subgraph "Direct Dependencies"
        FASTAPI["fastapi"]
        HTTPX["httpx[socks]"]
        PYDANTIC["pydantic"]
        GMSSL["gmssl"]
        RICH["rich"]
        OPENPYXL["openpyxl"]
        UVICORN["uvicorn"]
    end
    
    subgraph "Transitive Layer 1"
        STARLETTE["starlette"]
        HTTPCORE["httpcore"]
        PYDANTIC_CORE["pydantic-core"]
        PYCRYPTODOME["pycryptodomex"]
        MARKDOWN["markdown-it-py"]
        ET_XML["et-xmlfile"]
        CLICK["click"]
    end
    
    subgraph "Transitive Layer 2"
        ANYIO["anyio"]
        H11["h11"]
        SOCKSIO["socksio"]
        TYPING_EXT["typing-extensions"]
        MDURL["mdurl"]
        PYGMENTS["pygments"]
        COLORAMA["colorama"]
    end
    
    subgraph "Foundation"
        CERTIFI["certifi"]
        SNIFFIO["sniffio"]
        IDNA["idna"]
    end
    
    FASTAPI --> STARLETTE
    FASTAPI --> PYDANTIC
    HTTPX --> HTTPCORE
    HTTPX --> SOCKSIO
    PYDANTIC --> PYDANTIC_CORE
    GMSSL --> PYCRYPTODOME
    RICH --> MARKDOWN
    OPENPYXL --> ET_XML
    UVICORN --> CLICK
    
    STARLETTE --> ANYIO
    HTTPCORE --> H11
    HTTPCORE --> CERTIFI
    PYDANTIC_CORE --> TYPING_EXT
    MARKDOWN --> MDURL
    RICH --> PYGMENTS
    CLICK --> COLORAMA
    
    ANYIO --> SNIFFIO
    ANYIO --> IDNA
```

**Sources:** [uv.lock:5-496]()

---

## Dependency Groups

The project defines two dependency groups in `pyproject.toml`:

### Main Dependencies
Declared in `[project.dependencies]`, these are required for all runtime scenarios. The main dependencies are installed for both production deployments and development environments.

**Version Constraints:**
- All main dependencies use `>=` constraints to allow compatible updates
- The minimum versions were selected based on feature requirements and stability
- Example: `httpx[socks]>=0.28.1` requires version 0.28.1+ with the `socks` extra enabled

**Sources:** [pyproject.toml:11-25]()

### Development Dependencies
Declared in `[dependency-groups]` using PEP 735 format, these are only needed for testing and development:

```toml
[dependency-groups]
dev = [
    "pytest>=8.3.5",
]
```

The `pytest` framework brings its own transitive dependencies:
- **iniconfig** (2.1.0): INI file parsing for pytest.ini
- **packaging** (25.0): Version parsing and comparison
- **pluggy** (1.6.0): Plugin system for pytest

**Sources:** [pyproject.toml:112-115](), [uv.lock:229-310]()

---

## Version Management

### Python Version Constraint

The project requires **Python 3.12 exactly**, with no support for 3.13 or later:

```toml
requires-python = ">=3.12,<3.13"
```

This constraint appears in:
- [pyproject.toml:10]() - Project metadata
- [uv.lock:3]() - Lock file resolution (`requires-python = "==3.12.*"`)

**Rationale:** Python 3.12 provides necessary features while maintaining compatibility with dependencies that may not yet support 3.13.

### Dependency Version Strategy

The project uses **minimum version constraints** (`>=`) rather than exact pins for main dependencies:

| Strategy | Used For | Example |
|----------|----------|---------|
| `>=X.Y.Z` | All main dependencies | `fastapi>=0.120.3` |
| Exact pins | Generated requirements.txt | `fastapi==0.120.3` |
| Lock file | All resolved versions | `uv.lock` |

**Benefits:**
- Allows compatible security updates
- Enables transitive dependency resolution flexibility
- Provides stability through uv.lock when needed

**Sources:** [pyproject.toml:11-25](), [requirements.txt:1-31]()

### Requirements.txt Generation

The `requirements.txt` file is **auto-generated** and should not be manually edited:

```bash
uv pip compile pyproject.toml --no-deps --no-strip-extras -o requirements.txt
```

Flags explained:
- `--no-deps`: Only list direct dependencies (not transitive)
- `--no-strip-extras`: Preserve extras like `[socks]` in output
- `-o requirements.txt`: Output file

Each dependency includes a comment showing its source:
```
fastapi==0.120.3
    # via douk-downloader (pyproject.toml)
```

**Sources:** [requirements.txt:1-3](), [requirements.txt:4-30]()

---

## Platform-Specific Dependencies

Many dependencies provide **platform-specific wheels** for optimized installation. The `uv.lock` file tracks all platform variants.

### Example: lxml Platform Wheels

The `lxml` package provides 15+ platform-specific wheels covering:

| Platform | Example Wheel |
|----------|---------------|
| macOS Intel | `lxml-6.0.0-cp312-cp312-macosx_10_13_x86_64.whl` |
| macOS ARM | `lxml-6.0.0-cp312-cp312-macosx_11_0_arm64.whl` |
| Linux x86_64 | `lxml-6.0.0-cp312-cp312-manylinux_2_17_x86_64.whl` |
| Linux ARM64 | `lxml-6.0.0-cp312-cp312-manylinux2014_aarch64.whl` |
| Linux ARM7 | `lxml-6.0.0-cp312-cp312-manylinux_2_31_armv7l.whl` |
| Windows x64 | `lxml-6.0.0-cp312-cp312-win_amd64.whl` |
| Windows ARM64 | `lxml-6.0.0-cp312-cp312-win_arm64.whl` |

**Sources:** [uv.lock:237-259]()

### Example: rookiepy Platform Wheels

The `rookiepy` browser cookie extractor provides native binaries for each platform:

```
rookiepy-0.5.6-cp312-cp312-macosx_10_12_x86_64.whl
rookiepy-0.5.6-cp312-cp312-macosx_11_0_arm64.whl
rookiepy-0.5.6-cp312-cp312-manylinux_2_17_x86_64.whl
rookiepy-0.5.6-cp312-cp312-win_amd64.whl
```

These native wheels enable cross-platform browser cookie extraction without requiring local compilation.

**Sources:** [uv.lock:416-430]()

---

## Dependency to System Component Mapping

```mermaid
graph TB
    subgraph "Authentication Layer"
        COOKIE_MGR["Cookie Manager<br/>src/.../manager.py"]
        TOKEN_GEN["Token Generation<br/>src/.../token.py"]
    end
    
    subgraph "API Layer"
        REQUESTER["Requester<br/>src/.../requester.py"]
        API_DY["API (Douyin)<br/>src/.../api.py"]
        API_TK["APITikTok<br/>src/.../api_tiktok.py"]
    end
    
    subgraph "Data Layer"
        EXTRACTOR["Extractor<br/>src/.../extractor.py"]
        DOWNLOADER["Downloader<br/>src/.../downloader.py"]
    end
    
    subgraph "Storage Layer"
        CSV_LOGGER["CSVLogger"]
        XLSX_LOGGER["XLSXLogger"]
        SQL_LOGGER["SQLLogger"]
        CACHE["Cache Manager"]
    end
    
    subgraph "Interface Layer"
        TIKTOK["TikTok Terminal<br/>src/.../tiktok.py"]
        API_SERVER["APIServer<br/>src/.../server.py"]
        CLIP_MON["ClipboardMonitor<br/>src/.../clipboard.py"]
    end
    
    ROOKIEPY["rookiepy"] --> COOKIE_MGR
    PYPERCLIP["pyperclip"] --> COOKIE_MGR
    PYPERCLIP --> CLIP_MON
    
    HTTPX["httpx[socks]"] --> REQUESTER
    GMSSL["gmssl"] --> REQUESTER
    CERTIFI["certifi"] --> REQUESTER
    SOCKSIO["socksio"] --> REQUESTER
    
    REQUESTER --> API_DY
    REQUESTER --> API_TK
    
    PYDANTIC["pydantic"] --> EXTRACTOR
    EMOJI["emoji"] --> DOWNLOADER
    
    AIOFILES["aiofiles"] --> DOWNLOADER
    AIOFILES --> CSV_LOGGER
    AIOSQLITE["aiosqlite"] --> SQL_LOGGER
    OPENPYXL["openpyxl"] --> XLSX_LOGGER
    
    RICH["rich"] --> TIKTOK
    FASTAPI["fastapi"] --> API_SERVER
    UVICORN["uvicorn"] --> API_SERVER
```

**Sources:** Based on architecture diagrams and dependency usage patterns across codebase

---

## uv Configuration

### Package Index Configuration

The project uses the default PyPI index with optional Chinese mirror fallback:

```toml
[tool.uv.pip]
index-url = "https://pypi.org/simple"
```

**Sources:** [pyproject.toml:30-31]()

### Ruff Linter Configuration

While not a runtime dependency, the project includes `[tool.ruff]` configuration for code quality:

**Key Settings:**
- Line length: 88 characters (Black-compatible)
- Indent width: 4 spaces
- Target version: Python 3.12
- Enabled linters: Pyflakes (F), pycodestyle errors (E4, E7, E9)
- Quote style: Double quotes
- Format: Space-based indentation

**Sources:** [pyproject.toml:33-110]()

---

## Dependency Installation

### Standard Installation

Using uv (recommended):
```bash
uv sync
```

This command:
1. Reads `pyproject.toml`
2. Resolves all dependencies
3. Uses `uv.lock` for reproducible installs
4. Installs both main and dev dependencies

### Production Installation

For production deployments without dev dependencies:
```bash
uv sync --no-dev
```

### Using pip (fallback)

For environments without uv:
```bash
pip install -r requirements.txt
```

Note: This only installs direct dependencies. Transitive dependencies are resolved by pip at install time.

**Sources:** [pyproject.toml:1-116](), [requirements.txt:1-31]()

---

## Special Dependency Notes

### httpx[socks] Extra

The `httpx` package is installed with the `[socks]` extra to enable SOCKS proxy support:

```python
dependencies = [
    "httpx[socks]>=0.28.1",
]
```

This extra adds the `socksio` package for SOCKS5 proxy protocol support, essential for users requiring proxy connections to access Douyin/TikTok APIs.

**Sources:** [pyproject.toml:17](), [uv.lock:214-217]()

### gmssl Chinese Cryptography

The `gmssl` package provides implementations of Chinese cryptographic standards (GM/T):
- SM2: Public key cryptography
- SM3: Hash function
- SM4: Block cipher

Used specifically for generating ABogus signatures required by Douyin API endpoints.

**Sources:** [pyproject.toml:16]()

### rookiepy Browser Integration

The `rookiepy` package is a Rust-based library for extracting cookies from major browsers:
- Chrome/Chromium
- Firefox
- Safari
- Edge

It provides native binaries for each platform, enabling automatic cookie extraction without manual export.

**Sources:** [pyproject.toml:23](), [uv.lock:416-430]()

---

## Summary

The DouK-Downloader project maintains a **lean dependency tree** with 13 direct runtime dependencies and 13 direct+transitive dev dependencies. Key characteristics:

1. **Package Manager:** uv with PEP 518/735 compliance
2. **Python Version:** Strict 3.12 requirement
3. **Version Strategy:** Minimum constraints with lock file for reproducibility
4. **Platform Support:** Comprehensive platform-specific wheels for all major OS/arch combinations
5. **Dependency Groups:** Separate main and dev dependencies
6. **Special Features:** SOCKS proxy support, Chinese cryptography, browser cookie extraction

All dependencies are actively maintained and provide stable APIs suitable for production use.

---

# Page: Containerization

# Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Manually_build_executable_programs.yml](.github/workflows/Manually_build_executable_programs.yml)
- [.github/workflows/Release_build_executable_program.yml](.github/workflows/Release_build_executable_program.yml)
- [Dockerfile](Dockerfile)

</details>



## Purpose and Scope

This document describes the Docker containerization implementation for DouK-Downloader, including the multi-stage build process, filesystem organization, runtime configuration, and deployment considerations. The container provides a self-contained execution environment that packages the application with all its dependencies and exposes the Web API server on port 5555.

For information about the Web API interface exposed by the container, see [Web API](#4.2). For details about application dependencies, see [Dependencies](#9.1). For alternative deployment methods using pre-compiled executables, see [Deployment Options](#1.2).

**Sources:** [Dockerfile:1-48]()

---

## Multi-Stage Build Architecture

The Docker implementation uses a **multi-stage build** strategy to minimize the final image size while supporting packages that require compilation during installation. This approach separates the build environment (which includes compilation tools) from the runtime environment (which only includes necessary runtime dependencies).

### Build Strategy Overview

```mermaid
graph TB
    subgraph Stage1["Stage 1: Builder (python:3.12-bullseye)"]
        BuildBase["python:3.12-bullseye<br/>Full Debian base"]
        BuildTools["build-essential<br/>C compiler, make, gcc"]
        Requirements["requirements.txt<br/>Python dependencies"]
        PipInstall["pip install --prefix=/install<br/>uvloop, httptools, etc."]
        InstallDir["/install/<br/>Compiled packages"]
    end
    
    subgraph Stage2["Stage 2: Final (python:3.12-slim)"]
        SlimBase["python:3.12-slim<br/>Minimal Debian base"]
        CopyDeps["COPY --from=builder /install /usr/local"]
        AppCode["Application Files<br/>src/, locale/, static/, main.py"]
        Runtime["Runtime Configuration<br/>PORT 5555, VOLUME /app/Volume"]
    end
    
    BuildBase --> BuildTools
    BuildTools --> Requirements
    Requirements --> PipInstall
    PipInstall --> InstallDir
    
    InstallDir -.->|"Copy compiled packages"| CopyDeps
    
    SlimBase --> CopyDeps
    CopyDeps --> AppCode
    AppCode --> Runtime
```

**Rationale for Multi-Stage Build:**

1. **Compilation Requirements**: Packages like `uvloop` and `httptools` require C compilation during installation
2. **Size Optimization**: Build tools (~200MB) are excluded from the final image by using a separate builder stage
3. **Security**: The slim runtime image has a smaller attack surface with fewer system packages
4. **Efficiency**: Pre-compiled packages in `/install` are simply copied, avoiding re-compilation

**Sources:** [Dockerfile:1-31]()

---

## Build Stage (Builder)

The first stage uses `python:3.12-bullseye` as the base image, which provides a complete Debian environment with compilation capabilities.

### Builder Stage Configuration

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Base Image | `python:3.12-bullseye` | Full Debian with Python 3.12 |
| System Packages | `build-essential` | GCC, make, C compiler toolchain |
| Work Directory | `/app` | Build context location |
| Install Prefix | `/install` | Isolated dependency installation path |
| Cache Strategy | `--no-cache-dir` | Minimize layer size |

```mermaid
graph LR
    subgraph BuilderStage["Builder Stage Execution"]
        Step1["apt-get update"]
        Step2["apt-get install build-essential"]
        Step3["WORKDIR /app"]
        Step4["COPY requirements.txt"]
        Step5["pip install --prefix=/install"]
        
        Step1 --> Step2
        Step2 --> Step3
        Step3 --> Step4
        Step4 --> Step5
    end
    
    subgraph Output["Build Artifacts"]
        InstallTree["/install/lib/python3.12/site-packages/<br/>uvloop, httptools, fastapi, etc."]
    end
    
    Step5 --> InstallTree
```

### Key Implementation Details

**System Dependencies Installation** [Dockerfile:6-8]():
```dockerfile
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*
```
- `--no-install-recommends`: Excludes suggested packages, reducing bloat
- `rm -rf /var/lib/apt/lists/*`: Cleans package cache to minimize layer size

**Python Dependencies Installation** [Dockerfile:18]():
```dockerfile
RUN pip install --no-cache-dir --prefix="/install" -r requirements.txt
```
- `--no-cache-dir`: Prevents pip from caching downloaded packages
- `--prefix="/install"`: Installs packages to a custom directory for easy copying
- Compiles native extensions for `uvloop`, `httptools`, `lxml` during this step

**Sources:** [Dockerfile:1-18]()

---

## Runtime Stage (Final Image)

The second stage uses `python:3.12-slim`, a minimal Python image that excludes compilation tools and many system libraries, resulting in a significantly smaller final image.

### Runtime Image Configuration

```mermaid
graph TB
    subgraph FinalImage["Final Image Structure"]
        BaseLayer["python:3.12-slim<br/>~120MB base"]
        DepsLayer["Copied Dependencies<br/>/usr/local/lib/python3.12/"]
        AppLayer["Application Code<br/>/app/"]
        ConfigLayer["Runtime Config<br/>EXPOSE 5555, VOLUME /app/Volume"]
        
        BaseLayer --> DepsLayer
        DepsLayer --> AppLayer
        AppLayer --> ConfigLayer
    end
    
    subgraph Metadata["Image Metadata"]
        Labels["LABEL name='DouK-Downloader'<br/>authors='JoeanAmier'<br/>repository='github.com/...'"]
    end
    
    ConfigLayer --> Metadata
```

### Dependency Copy Operation

[Dockerfile:31]() performs a critical cross-stage copy:
```dockerfile
COPY --from=builder /install /usr/local
```

This copies the entire `/install` directory tree from the builder stage into `/usr/local` in the final image, effectively placing all Python packages into the standard system Python installation path without requiring recompilation.

**Sources:** [Dockerfile:20-31]()

---

## Application Structure in Container

The container filesystem organizes application components into a well-defined structure at `/app`.

### Filesystem Layout

```mermaid
graph TB
    subgraph ContainerFS["Container Filesystem at /app"]
        WorkDir["/app<br/>(WORKDIR)"]
        
        SrcDir["/app/src/<br/>Core application code"]
        LocaleDir["/app/locale/<br/>Translation files"]
        StaticDir["/app/static/<br/>Web UI assets"]
        LicenseDir["/app/license/<br/>License files"]
        MainPy["/app/main.py<br/>Entry point"]
        
        VolumeMount["/app/Volume<br/>(VOLUME mount point)"]
    end
    
    subgraph HostFS["Host Filesystem (Mounted)"]
        HostDir["Host directory<br/>e.g., ./data"]
    end
    
    WorkDir --> SrcDir
    WorkDir --> LocaleDir
    WorkDir --> StaticDir
    WorkDir --> LicenseDir
    WorkDir --> MainPy
    WorkDir --> VolumeMount
    
    HostDir -.->|"docker run -v hostdir:/app/Volume"| VolumeMount
```

### File Copy Operations

The [Dockerfile:34-38]() copies application components:

| Source (Host) | Destination (Container) | Purpose |
|--------------|------------------------|---------|
| `src/` | `/app/src/` | Core Python modules (application, link, encrypt, etc.) |
| `locale/` | `/app/locale/` | i18n translation files (zh_CN, en_US) |
| `static/` | `/app/static/` | Web UI assets (images, templates) |
| `license/` | `/app/license/` | License and disclaimer text files |
| `main.py` | `/app/main.py` | Application entry point |

**Note:** Configuration files (`settings.json`, `*.db`) are **not** copied into the image. These are generated at runtime and stored in the volume mount to persist across container restarts.

**Sources:** [Dockerfile:34-38]()

---

## Runtime Configuration

### Port Exposure

[Dockerfile:41]() exposes port 5555:
```dockerfile
EXPOSE 5555
```

This port is used by the FastAPI Web API server when the application runs in API mode. The `EXPOSE` directive documents the port but does not automatically publish it; users must map it with `-p 5555:5555` when running the container.

**Mapping to Application Code:**
- The Web API server is launched by [src/application/main_server.py]()
- The `TikTokDownloader` class initializes the server when `main_server.py` is imported
- Port 5555 is hardcoded in the server configuration

### Volume Mount

[Dockerfile:44]() declares a volume mount point:
```dockerfile
VOLUME /app/Volume
```

The volume serves as the **persistent storage layer** for:
- User configuration (`settings.json`)
- SQLite databases (`TikTokDownloader.db`)
- Downloaded media files
- Record logs (CSV/XLSX files)
- Cache data

**Volume Usage Pattern:**
```bash
docker run -v /host/path:/app/Volume joeanamier/tiktokdownloader
```

This ensures that data persists across container lifecycle events (stop, restart, recreation).

**Sources:** [Dockerfile:40-44]()

---

## Container Execution Flow

### Startup Sequence

```mermaid
graph TD
    Start["Container Start"]
    CMD["CMD python main.py"]
    MainPy["main.py execution"]
    
    Disclaimer["Disclaimer Check<br/>TikTokDownloader.db"]
    ConfigCheck["Configuration Loading<br/>settings.json or defaults"]
    ParamInit["Parameter Initialization<br/>Cookie, Token, Client setup"]
    
    ModeSelect{"Execution Mode?"}
    Terminal["Terminal Interactive Mode<br/>Menu-driven CLI"]
    Monitor["Clipboard Monitor Mode<br/>Background processing"]
    WebAPI["Web API Server Mode<br/>FastAPI on :5555"]
    
    Start --> CMD
    CMD --> MainPy
    MainPy --> Disclaimer
    Disclaimer --> ConfigCheck
    ConfigCheck --> ParamInit
    ParamInit --> ModeSelect
    
    ModeSelect -->|"No args"| Terminal
    ModeSelect -->|"--monitor"| Monitor
    ModeSelect -->|"--server"| WebAPI
```

### Entry Point Execution

[Dockerfile:47]() defines the container command:
```dockerfile
CMD ["python", "main.py"]
```

This launches [main.py](), which:
1. Initializes the `TikTokDownloader` orchestrator class
2. Checks disclaimer acceptance status (stored in `/app/Volume/TikTokDownloader.db`)
3. Loads configuration from `/app/Volume/settings.json` or uses defaults
4. Presents the main menu or starts the specified operational mode

**Operational Mode Selection:**
- **Default (no arguments)**: Interactive terminal mode with 13-option menu
- **Web API Mode**: Automatically started if `main_server.py` is imported (typical Docker use case)
- **Monitor Mode**: Background clipboard monitoring (less common in containers)

**Sources:** [Dockerfile:47](), [main.py]()

---

## Container Runtime Architecture

### Process and Network Model

```mermaid
graph TB
    subgraph Container["Docker Container"]
        Python["Python 3.12 Process<br/>PID 1"]
        
        subgraph AppProcess["Application Components"]
            TikTokDL["TikTokDownloader<br/>Orchestrator"]
            FastAPI["FastAPI Server<br/>Uvicorn Worker"]
            AsyncClients["HTTPX AsyncClient<br/>Douyin + TikTok"]
            BackgroundThread["Background Thread<br/>Token Refresh (900s)"]
        end
        
        Python --> TikTokDL
        TikTokDL --> FastAPI
        TikTokDL --> AsyncClients
        TikTokDL --> BackgroundThread
    end
    
    subgraph Network["Network Layer"]
        ContainerPort["Container :5555"]
        HostPort["Host :5555"]
    end
    
    subgraph Storage["Storage Layer"]
        Volume["/app/Volume<br/>Persistent Data"]
        TempFS["/app/temp<br/>Download staging"]
    end
    
    FastAPI --> ContainerPort
    ContainerPort -.->|"-p 5555:5555"| HostPort
    
    TikTokDL --> Volume
    AsyncClients --> TempFS
    TempFS --> Volume
    
    subgraph External["External Services"]
        DouyinAPI["Douyin APIs<br/>douyin.com"]
        TikTokAPI["TikTok APIs<br/>tiktok.com"]
    end
    
    AsyncClients --> DouyinAPI
    AsyncClients --> TikTokAPI
```

**Process Characteristics:**
- Python runs as PID 1 (container init process)
- No separate supervisor or process manager
- Graceful shutdown via SIGTERM handled by Python signal handlers
- FastAPI/Uvicorn handles HTTP request multiplexing asynchronously

**Sources:** [Dockerfile:47](), [src/application/main_server.py]()

---

## Deployment Considerations

### Running the Container

**Basic Execution:**
```bash
docker run -p 5555:5555 -v ./data:/app/Volume joeanamier/tiktokdownloader
```

**Key Parameters:**
| Parameter | Purpose | Example |
|-----------|---------|---------|
| `-p 5555:5555` | Port mapping for Web API | Required for API access |
| `-v host:container` | Volume mount for persistence | `./data:/app/Volume` |
| `-d` | Detached mode (background) | Typical for server deployment |
| `--restart unless-stopped` | Auto-restart policy | Recommended for production |

### Volume Data Organization

When mounted, the `/app/Volume` directory contains:

```
/app/Volume/
├── settings.json              # User configuration
├── TikTokDownloader.db        # SQLite database (records, cache, config)
├── Downloads/                 # Downloaded media files
│   ├── Douyin/               # Platform-specific folders
│   │   └── [nickname]/       # Organized by account
│   │       ├── [id]_[desc].mp4
│   │       └── ...
│   └── TikTok/
├── temp/                      # Temporary download staging
└── cache/                     # Cache data (optional)
```

This structure ensures:
- Configuration persists across container updates
- Downloaded files remain accessible after container recreation
- Database state (download records, cache) is preserved

### Resource Considerations

**Image Size:**
- Builder stage: ~800MB (includes build-essential)
- Final image: ~400-500MB (slim base + compiled packages + application)

**Runtime Resources:**
- CPU: Moderate usage during downloads (concurrent HTTP requests)
- Memory: 200-500MB typical, spikes during large batch operations
- Disk I/O: High during active downloads to volume mount

**Network:**
- Outbound: HTTPS to `douyin.com`, `tiktok.com` APIs
- Inbound: HTTP on port 5555 for Web API requests
- Proxy support: Configured via `settings.json` in volume

### Security Considerations

**Container Security:**
- Runs as root user (default Python image behavior)
- No privileged capabilities required
- Network access: Outbound HTTPS only (plus inbound on 5555)

**Data Security:**
- Cookies stored in `/app/Volume/settings.json` in plaintext
- Volume should have restricted host filesystem permissions
- Consider using Docker secrets for sensitive cookie data in production

**Image Provenance:**
- Official Python base images from Docker Hub
- Dependencies installed from PyPI during build
- Multi-stage build ensures no build artifacts in final image

**Sources:** [Dockerfile:22-48]()

---

## Build and Distribution

### Local Build Process

To build the image locally:

```bash
# Clone repository
git clone https://github.com/JoeanAmier/TikTokDownloader.git
cd TikTokDownloader

# Build image
docker build -t tiktokdownloader:local .

# Run locally built image
docker run -p 5555:5555 -v ./data:/app/Volume tiktokdownloader:local
```

The build process executes:
1. Stage 1: Installs build tools, compiles dependencies (~5-10 minutes)
2. Stage 2: Creates slim runtime image with application code (~1-2 minutes)
3. Total build time: ~7-12 minutes on typical hardware

### Metadata Labels

[Dockerfile:28]() includes metadata for image identification:
```dockerfile
LABEL name="DouK-Downloader" 
      authors="JoeanAmier" 
      repository="https://github.com/JoeanAmier/TikTokDownloader"
```

These labels can be inspected with:
```bash
docker inspect joeanamier/tiktokdownloader | grep -A 5 Labels
```

**Sources:** [Dockerfile:1-48]()

---

## Comparison with Other Deployment Methods

| Aspect | Docker Container | Pre-compiled Executables | Python Source |
|--------|------------------|-------------------------|---------------|
| Setup Complexity | Low (docker run) | Medium (download, extract) | High (Python install, deps) |
| Platform Support | Any Docker host | Windows, macOS, Linux | Any Python 3.12+ platform |
| Portability | Highest (identical environment) | Platform-specific binaries | Requires Python interpreter |
| Update Process | Pull new image | Download new release | git pull + pip install |
| Resource Usage | ~400-500MB image + runtime | ~100-200MB binary | Depends on system Python |
| Isolation | Complete (containerized) | None (uses host system) | Partial (virtual environment) |
| Best For | Server deployment, API hosting | Desktop users, local use | Development, customization |

The containerized deployment is **optimal for**:
- Running the Web API server in production
- Consistent deployment across multiple hosts
- Avoiding Python environment conflicts
- Easy horizontal scaling with orchestration (Kubernetes, Docker Swarm)

For desktop interactive use or development, see [Deployment Options](#1.2) for executable binaries and source installation methods.

**Sources:** [Dockerfile](), [.github/workflows/Release_build_executable_program.yml](), [.github/workflows/Manually_build_executable_programs.yml]()

---

# Page: Build Workflows

# Build Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Close_Stale_Issues_and_PRs.yaml](.github/workflows/Close_Stale_Issues_and_PRs.yaml)
- [.github/workflows/Delete_untagged_images.yml](.github/workflows/Delete_untagged_images.yml)
- [.github/workflows/Manually_build_executable_programs.yml](.github/workflows/Manually_build_executable_programs.yml)
- [.github/workflows/Release_build_executable_program.yml](.github/workflows/Release_build_executable_program.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [src/module/__init__.py](src/module/__init__.py)
- [src/module/register.py](src/module/register.py)

</details>



This document describes the automated build and release workflows implemented using GitHub Actions. These workflows handle the compilation of platform-specific executables using PyInstaller, management of GitHub releases, and maintenance of repository resources. For information about Docker containerization, see [Containerization](#9.2). For information about project dependencies, see [Dependencies](#9.1).

## Overview

The TikTokDownloader project uses GitHub Actions to automate three primary build and maintenance tasks:

1. **Release Build Workflow**: Automatically triggered on new releases to build executables for Windows, macOS (Intel), and macOS (Apple Silicon)
2. **Manual Build Workflow**: On-demand builds for testing and development without creating releases
3. **Maintenance Workflows**: Automated cleanup of stale issues/PRs and unused Docker images

All workflows are defined in YAML configuration files located in [.github/workflows/]().

**Sources**: [.github/workflows/Release_build_executable_program.yml:1-59](), [.github/workflows/Manually_build_executable_programs.yml:1-47]()

## Release Build Pipeline

### Workflow Overview

```mermaid
graph TB
    Release["GitHub Release Published"] --> Trigger["Release_build_executable_program.yml"]
    Trigger --> Matrix["Build Matrix Strategy"]
    
    Matrix --> Win["windows-latest<br/>Python 3.12"]
    Matrix --> MacIntel["macos-13<br/>Python 3.12<br/>(Intel)"]
    Matrix --> MacArm["macos-latest<br/>Python 3.12<br/>(Apple Silicon)"]
    
    Win --> WinSteps["Windows Build Steps"]
    MacIntel --> MacSteps["macOS Build Steps"]
    MacArm --> MacSteps2["macOS Build Steps"]
    
    WinSteps --> WinPyInstaller["pyinstaller --icon=DouK-Downloader.ico<br/>--add-data static:static<br/>--add-data locale:locale<br/>--collect-all emoji main.py"]
    MacSteps --> MacPyInstaller["pyinstaller --icon=DouK-Downloader.icns<br/>--add-data static:static<br/>--add-data locale:locale<br/>--collect-all emoji main.py"]
    MacSteps2 --> MacPyInstaller2["pyinstaller --icon=DouK-Downloader.icns<br/>--add-data static:static<br/>--add-data locale:locale<br/>--collect-all emoji main.py"]
    
    WinPyInstaller --> WinZip["7z a DouK-Downloader_V{tag}_Windows_{arch}.zip"]
    MacPyInstaller --> MacZip["7z a DouK-Downloader_V{tag}_macOS_{arch}.zip"]
    MacPyInstaller2 --> MacZip2["7z a DouK-Downloader_V{tag}_macOS_{arch}.zip"]
    
    WinZip --> Upload["softprops/action-gh-release@v2"]
    MacZip --> Upload
    MacZip2 --> Upload
    
    Upload --> Assets["Release Assets:<br/>- Windows executable.zip<br/>- macOS Intel executable.zip<br/>- macOS ARM executable.zip<br/>- docs/Release_Notes.md"]
```

The release build workflow is triggered automatically when a new GitHub release is published. It uses a matrix strategy to build executables for three platforms concurrently.

**Sources**: [.github/workflows/Release_build_executable_program.yml:1-59]()

### Workflow Configuration

The workflow is defined with the following trigger and permissions:

```yaml
name: 自动构建并发布可执行文件

on:
  release:
    types: [ published ]

permissions:
  contents: write
  discussions: write
```

**Trigger**: `release.types: [published]` activates the workflow when a release transitions to published state.

**Permissions**: `contents: write` allows modifying repository contents and uploading release assets; `discussions: write` enables posting to GitHub Discussions.

**Sources**: [.github/workflows/Release_build_executable_program.yml:1-10]()

### Build Matrix

The workflow employs a matrix strategy to build for multiple operating systems:

| Matrix Variable | Values |
|----------------|--------|
| `os` | `macos-latest`, `windows-latest`, `macos-13` |
| Python Version | `3.12` (fixed) |

- `macos-latest`: Builds for Apple Silicon (ARM64) architecture
- `macos-13`: Builds for Intel (x86_64) architecture  
- `windows-latest`: Builds for Windows (AMD64) architecture

**Sources**: [.github/workflows/Release_build_executable_program.yml:12-17]()

### Build Steps Sequence

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Repo as Repository
    participant Python as Python 3.12
    participant PyInstaller as PyInstaller
    participant Artifacts as dist/main/
    participant Release as GitHub Release
    
    GH->>Repo: actions/checkout@v4
    GH->>Python: actions/setup-python@v5
    Python->>Python: pip install --upgrade pip
    Python->>Python: pip install -r requirements.txt
    Python->>Python: pip install pyinstaller
    
    alt Windows
        GH->>PyInstaller: pyinstaller --icon=.ico<br/>--add-data static;static<br/>--add-data locale;locale<br/>--collect-all emoji main.py
    else macOS
        GH->>PyInstaller: pyinstaller --icon=.icns<br/>--add-data static:static<br/>--add-data locale:locale<br/>--collect-all emoji main.py
    end
    
    PyInstaller->>Artifacts: Generate executable bundle
    GH->>Artifacts: 7z a DouK-Downloader_V{tag}_{os}_{arch}.zip
    GH->>Release: softprops/action-gh-release@v2<br/>Upload .zip + Release_Notes.md
```

Each build job executes the following steps:

1. **Repository Checkout**: `actions/checkout@v4` clones the repository
2. **Python Setup**: `actions/setup-python@v5` installs Python 3.12
3. **Dependency Installation**: Installs dependencies from [requirements.txt]() plus `pyinstaller`
4. **Platform-Specific Build**: Executes conditional PyInstaller commands
5. **Archive Creation**: Packages `dist/main/` contents using 7-Zip
6. **Asset Upload**: Attaches archive to the GitHub release

**Sources**: [.github/workflows/Release_build_executable_program.yml:19-59]()

## PyInstaller Configuration

### Command-Line Arguments

The PyInstaller build uses platform-specific icon files and data bundling:

#### Windows Build Command

```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.ico \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

#### macOS Build Command

```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.icns \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

**Sources**: [.github/workflows/Release_build_executable_program.yml:34-43]()

### PyInstaller Flags Explained

| Flag | Purpose |
|------|---------|
| `--icon` | Embeds platform-specific application icon (`.ico` for Windows, `.icns` for macOS) |
| `--add-data "static:static"` | Bundles [static/]() directory for web UI assets |
| `--add-data "locale:locale"` | Bundles [locale/]() directory for i18n translations |
| `--collect-all emoji` | Collects all submodules from `emoji` package (used by Rich console) |
| `main.py` | Entry point script at [main.py]() |

**Data Path Syntax**: Windows uses semicolon separator (`source;dest`), macOS/Linux use colon (`source:dest`).

**Sources**: [.github/workflows/Release_build_executable_program.yml:34-43]()

### Build Output Structure

PyInstaller generates the following directory structure:

```
dist/
└── main/
    ├── main               # Executable (Windows: main.exe)
    ├── static/            # Bundled web assets
    ├── locale/            # Bundled translations
    └── [dependencies]     # Python runtime + libraries
```

The entire `dist/main/` directory is packaged into a `.zip` archive for distribution.

**Sources**: [.github/workflows/Release_build_executable_program.yml:45-48]()

## Manual Build Workflow

### Workflow Configuration

```mermaid
graph LR
    Manual["workflow_dispatch<br/>(Manual Trigger)"] --> Build["Manually_build_executable_programs.yml"]
    Build --> Matrix["Same Build Matrix"]
    Matrix --> Win["Windows Build"]
    Matrix --> MacIntel["macOS Intel Build"]
    Matrix --> MacArm["macOS ARM Build"]
    
    Win --> Artifact1["actions/upload-artifact@v4<br/>name: DouK-Downloader_Windows_X64_{DATE}"]
    MacIntel --> Artifact2["actions/upload-artifact@v4<br/>name: DouK-Downloader_macOS_X64_{DATE}"]
    MacArm --> Artifact3["actions/upload-artifact@v4<br/>name: DouK-Downloader_macOS_ARM64_{DATE}"]
```

The manual build workflow mirrors the release workflow but is triggered on-demand and uploads artifacts to GitHub Actions instead of creating releases.

**Sources**: [.github/workflows/Manually_build_executable_programs.yml:1-47]()

### Key Differences from Release Workflow

| Aspect | Release Workflow | Manual Workflow |
|--------|-----------------|----------------|
| Trigger | `release.types: [published]` | `workflow_dispatch` (manual) |
| Artifact Destination | GitHub Release assets | GitHub Actions artifacts |
| Naming Convention | `DouK-Downloader_V{tag}_{os}_{arch}.zip` | `DouK-Downloader_{os}_{arch}_{DATE}` |
| Release Notes | Attached from `docs/Release_Notes.md` | Not included |
| Retention | Permanent (release assets) | 90 days (default artifact retention) |

**Sources**: [.github/workflows/Manually_build_executable_programs.yml:1-47](), [.github/workflows/Release_build_executable_program.yml:1-59]()

### Date Stamping

The manual workflow generates date-stamped artifact names using environment variables:

#### Windows (PowerShell)
```powershell
echo "DATE=$(Get-Date -Format 'yyyyMMdd')" >> $env:GITHUB_ENV
```

#### macOS/Linux (Bash)
```bash
echo "DATE=$(date +'%Y%m%d')" >> $GITHUB_ENV
```

The `${{ env.DATE }}` variable is then used in the artifact name pattern.

**Sources**: [.github/workflows/Manually_build_executable_programs.yml:32-40]()

## Maintenance Workflows

### Stale Issue and PR Management

```mermaid
graph TB
    Cron["Schedule: 0 0 */4 * *<br/>(Every 4 days)"] --> Stale["Close_Stale_Issues_and_PRs.yaml"]
    Manual["workflow_dispatch"] --> Stale
    
    Stale --> Action["actions/stale@v9"]
    
    Action --> Scan["Scan Issues/PRs"]
    Scan --> Check28["28 days inactive?"]
    
    Check28 -->|Yes| Label["Add 'Stale' label<br/>Post warning message"]
    Check28 -->|No| Skip["Skip"]
    
    Label --> Wait["Wait 14 days"]
    Wait --> Check42["42 days total inactive?"]
    
    Check42 -->|Yes| Close["Add 'Close' label<br/>Close issue/PR"]
    Check42 -->|No| Keep["Keep open"]
    
    Exempt["Exempt labels:<br/>bug, docs, enhancement,<br/>good first issue"] -.->|Skip| Check28
```

This workflow automatically manages inactive issues and pull requests to keep the repository clean.

**Sources**: [.github/workflows/Close_Stale_Issues_and_PRs.yaml:1-41]()

### Stale Workflow Configuration

The workflow uses the `actions/stale@v9` action with the following configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `days-before-stale` | 28 | Days of inactivity before marking as stale |
| `days-before-close` | 14 | Days after stale label before auto-close |
| `stale-issue-label` | `未跟进问题(Stale)` | Label applied to stale issues |
| `close-issue-label` | `自动关闭(Close)` | Label applied when auto-closing |
| `exempt-issue-labels` | `功能异常(bug),文档补充(docs),功能优化(enhancement),适合新手(good first issue)` | Labels that prevent stale marking |

**Bilingual Messages**: All warning and closure messages are provided in both Chinese and English.

**Sources**: [.github/workflows/Close_Stale_Issues_and_PRs.yaml:15-40]()

### Docker Image Cleanup

```mermaid
graph LR
    Schedule["Schedule: 0 0 15 * *<br/>(15th of each month)"] --> Cleanup["Delete_untagged_images.yml"]
    Release["release.types: [published]"] --> Cleanup
    Manual["workflow_dispatch"] --> Cleanup
    
    Cleanup --> Action["Chizkiyahu/delete-untagged-ghcr-action@v6"]
    Action --> GHCR["GitHub Container Registry"]
    
    GHCR --> Filter["Filter: untagged_only=true<br/>package_name=tiktok-downloader"]
    Filter --> Delete["Delete Untagged Images"]
```

This workflow cleans up untagged Docker images from GitHub Container Registry to conserve storage space. It runs monthly, after releases, or manually.

**Sources**: [.github/workflows/Delete_untagged_images.yml:1-22]()

### Cleanup Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `token` | `${{ secrets.PAT_TOKEN }}` | Personal Access Token with package permissions |
| `package_name` | `tiktok-downloader` | GHCR package name to clean |
| `untagged_only` | `true` | Only delete images without tags |
| `owner_type` | `user` | Repository owner type |

**Trigger Schedule**: Runs on the 15th day of each month at midnight UTC (`0 0 15 * *`).

**Sources**: [.github/workflows/Delete_untagged_images.yml:9-21]()

## Build Artifacts and Ignored Files

### .gitignore Configuration

The following build artifacts and directories are excluded from version control:

```
__pycache__/
*.pyc
/.venv/
/.ruff_cache/
/.idea/
/.run/
/Volume/
!/.github/
```

| Pattern | Description |
|---------|-------------|
| `__pycache__/`, `*.pyc` | Python bytecode cache |
| `/.venv/` | Virtual environment directory |
| `/.ruff_cache/` | Ruff linter cache |
| `/.idea/`, `/.run/` | JetBrains IDE configuration |
| `/Volume/` | Runtime data storage (downloads, databases, logs) |
| `!/.github/` | Explicitly include GitHub Actions workflows |

**Note**: The `Volume/` directory is excluded from Git but exposed as a Docker volume mount point in [Dockerfile:44]().

**Sources**: [.gitignore:1-9]()

## Workflow Dependencies and Permissions

### Required GitHub Secrets

| Secret Name | Usage | Required By |
|-------------|-------|-------------|
| `PAT_TOKEN` | Personal Access Token for GHCR operations | `Delete_untagged_images.yml` |
| `GITHUB_TOKEN` | Automatically provided by GitHub Actions | All workflows (implicit) |

**Sources**: [.github/workflows/Delete_untagged_images.yml:16]()

### GitHub Actions Versions

The workflows use the following third-party actions:

```mermaid
graph TB
    Workflows["Build Workflows"]
    
    Workflows --> Checkout["actions/checkout@v4<br/>Repository cloning"]
    Workflows --> SetupPython["actions/setup-python@v5<br/>Python 3.12 installation"]
    Workflows --> UploadArtifact["actions/upload-artifact@v4<br/>Artifact storage"]
    Workflows --> Release["softprops/action-gh-release@v2<br/>Release asset management"]
    Workflows --> Stale["actions/stale@v9<br/>Issue/PR management"]
    Workflows --> DeleteGHCR["Chizkiyahu/delete-untagged-ghcr-action@v6<br/>GHCR cleanup"]
```

All actions are pinned to major versions (e.g., `@v4`, `@v5`) to balance stability with automatic security updates.

**Sources**: [.github/workflows/Release_build_executable_program.yml:21-51](), [.github/workflows/Close_Stale_Issues_and_PRs.yaml:15](), [.github/workflows/Delete_untagged_images.yml:14]()

## Build Process Summary

### Complete Release Flow

```mermaid
graph TB
    Dev["Developer Creates Release<br/>via GitHub UI"] --> Trigger["Workflow Triggered"]
    
    Trigger --> Matrix["Parallel Build Matrix"]
    
    Matrix --> Job1["Job: windows-latest"]
    Matrix --> Job2["Job: macos-13"]
    Matrix --> Job3["Job: macos-latest"]
    
    Job1 --> Setup1["Setup: Python 3.12 + Dependencies"]
    Job2 --> Setup2["Setup: Python 3.12 + Dependencies"]
    Job3 --> Setup3["Setup: Python 3.12 + Dependencies"]
    
    Setup1 --> Build1["PyInstaller Build<br/>Icon: .ico, Separator: ;"]
    Setup2 --> Build2["PyInstaller Build<br/>Icon: .icns, Separator: :"]
    Setup3 --> Build3["PyInstaller Build<br/>Icon: .icns, Separator: :"]
    
    Build1 --> Zip1["7z Archive<br/>DouK-Downloader_V{tag}_Windows_X64.zip"]
    Build2 --> Zip2["7z Archive<br/>DouK-Downloader_V{tag}_macOS_X64.zip"]
    Build3 --> Zip3["7z Archive<br/>DouK-Downloader_V{tag}_macOS_ARM64.zip"]
    
    Zip1 --> Upload["Upload to Release"]
    Zip2 --> Upload
    Zip3 --> Upload
    
    Upload --> Notes["Attach docs/Release_Notes.md"]
    Notes --> Complete["Release Published with Assets"]
```

The entire process from release creation to published assets takes approximately 15-20 minutes, depending on GitHub Actions runner availability.

**Sources**: [.github/workflows/Release_build_executable_program.yml:1-59]()