<!-- source: DeepWiki mcp.deepwiki.com · repo JoeanAmier/TikTokDownloader · page 6 Content Downloading · fetched 2026-11-17 -->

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

