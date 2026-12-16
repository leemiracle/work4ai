<!-- source: DeepWiki mcp.deepwiki.com · repo JoeanAmier/TikTokDownloader · page 2 System Architecture · fetched 2026-11-17 -->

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

