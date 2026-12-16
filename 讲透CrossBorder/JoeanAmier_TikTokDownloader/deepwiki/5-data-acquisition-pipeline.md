<!-- source: DeepWiki mcp.deepwiki.com · repo JoeanAmier/TikTokDownloader · page 5 Data Acquisition Pipeline · fetched 2026-11-17 -->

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

