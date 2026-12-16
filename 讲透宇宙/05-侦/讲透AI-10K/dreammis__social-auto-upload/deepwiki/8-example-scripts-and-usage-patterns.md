<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 8 Example Scripts and Usage Patterns · fetched 2026-11-19 -->

# Example Scripts and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_baijiahao_cookie.py](examples/get_baijiahao_cookie.py)
- [examples/get_douyin_cookie.py](examples/get_douyin_cookie.py)
- [examples/get_kuaishou_cookie.py](examples/get_kuaishou_cookie.py)
- [examples/get_tencent_cookie.py](examples/get_tencent_cookie.py)
- [examples/get_tk_cookie.py](examples/get_tk_cookie.py)
- [examples/get_xiaohongshu_cookie.py](examples/get_xiaohongshu_cookie.py)
- [examples/upload_to_douyin.py](examples/upload_to_douyin.py)
- [examples/upload_to_kuaishou.py](examples/upload_to_kuaishou.py)
- [examples/upload_video_to_baijiahao.py](examples/upload_video_to_baijiahao.py)
- [examples/upload_video_to_bilibili.py](examples/upload_video_to_bilibili.py)
- [examples/upload_video_to_tencent.py](examples/upload_video_to_tencent.py)
- [examples/upload_video_to_tiktok.py](examples/upload_video_to_tiktok.py)
- [examples/upload_video_to_xhs.py](examples/upload_video_to_xhs.py)
- [examples/upload_video_to_xiaohongshu.py](examples/upload_video_to_xiaohongshu.py)
- [media/get_bili_cookie.png](media/get_bili_cookie.png)
- [media/show/tkupload.gif](media/show/tkupload.gif)
- [media/tk_login.png](media/tk_login.png)
- [requirements.txt](requirements.txt)
- [uploader/baijiahao_uploader/__init__.py](uploader/baijiahao_uploader/__init__.py)
- [uploader/tencent_uploader/__init__.py](uploader/tencent_uploader/__init__.py)
- [uploader/xiaohongshu_uploader/__init__.py](uploader/xiaohongshu_uploader/__init__.py)
- [utils/constant.py](utils/constant.py)
- [utils/network.py](utils/network.py)
- [videos/demo.png](videos/demo.png)

</details>



## Purpose and Scope

This page documents the example scripts that demonstrate practical usage of the `social-auto-upload` system. These scripts illustrate common workflows for uploading videos to various platforms, including authentication via cookie acquisition, batch processing, metadata extraction, and scheduled publishing. The examples serve as templates for building custom automation workflows or debugging specific platform uploaders.

For details on individual platform uploader implementations, see [Platform Uploaders](#5). For CLI usage, which is the current recommended mainline interface, see [Command Line Interface](#7).

---

## Common Workflow Architecture

All example scripts follow a consistent architectural pattern, with platform-specific variations in authentication and API usage. While the system is transitioning to a CLI-first design, these scripts provide direct programmatic access to the underlying uploader classes.

**Workflow: Standard Video Upload Pattern**

```mermaid
graph TB
    Start["Script Entry Point"] --> LoadConfig["Load Configuration<br/>(BASE_DIR, account_file)"]
    LoadConfig --> ScanVideos["Scan Video Directory<br/>folder_path.glob('*.mp4')"]
    ScanVideos --> GenSchedule["Generate Publishing Schedule<br/>generate_schedule_time_next_day()"]
    GenSchedule --> Auth["Authenticate Platform<br/>(Setup Function)"]
    Auth --> AuthCheck{Cookie Valid?}
    AuthCheck -->|No| AuthFail["Exit/Error"]
    AuthCheck -->|Yes| LoopStart["For Each Video File"]
    
    LoopStart --> ExtractMeta["Extract Metadata<br/>get_title_and_hashtags()"]
    ExtractMeta --> CreateUploader["Instantiate Uploader<br/>(Platform-Specific Class)"]
    CreateUploader --> RunUpload["Execute Upload<br/>asyncio.run(uploader.main())"]
    RunUpload --> NextVideo{More Videos?}
    NextVideo -->|Yes| LoopStart
    NextVideo -->|No| Complete["Complete"]
    
    style Auth fill:#e1f5ff
    style CreateUploader fill:#ffe1f5
    style ExtractMeta fill:#fff4e1
```

**Sources:** [examples/upload_to_douyin.py:22-41](), [examples/upload_video_to_baijiahao.py:9-27](), [examples/upload_video_to_xhs.py:15-68]()

---

## Script Component Mapping

This diagram maps the natural language concepts to actual code entities used across example scripts.

**Component Reference: Code Entities**

```mermaid
graph LR
    subgraph "Configuration"
        BASE_DIR["BASE_DIR<br/>conf.py"]
        VideoPath["filepath = BASE_DIR / 'videos'"]
        AccountFile["account_file = Path(BASE_DIR / 'cookies' / platform)"]
    end
    
    subgraph "File Operations"
        GlobVideos["Path.glob('*.mp4')"]
        GetTitle["get_title_and_hashtags(file)"]
        FileNum["file_num = len(files)"]
    end
    
    subgraph "Scheduling"
        GenSchedule["generate_schedule_time_next_day(file_num, days, daily_times)"]
        PubDatetimes["publish_datetimes[index]"]
    end
    
    subgraph "Authentication"
        TencentSetup["tencent_setup(account_file, handle=True)"]
        KsSetup["ks_setup(account_file, handle=True)"]
        XhsClient["XhsClient(cookies, sign=sign_local)"]
    end
    
    subgraph "Uploaders"
        TencentVideo["TencentVideo(title, file_path, tags, ...)"]
        BaiJiaHaoVideo["BaiJiaHaoVideo(title, file, tags, ...)"]
        DouYinVideo["DouYinVideo(title, file_path, tags, ...)"]
    end
    
    subgraph "Execution"
        AsyncRun["asyncio.run(app.main())"]
        Subprocess["subprocess.run(['sau_cli.py', ...])"]
    end
    
    BASE_DIR --> VideoPath
    BASE_DIR --> AccountFile
    VideoPath --> GlobVideos
    GlobVideos --> FileNum
    FileNum --> GenSchedule
    GlobVideos --> GetTitle
    
    AccountFile --> TencentSetup
    AccountFile --> KsSetup
    AccountFile -.config.-> XhsClient
    
    GetTitle --> TencentVideo
    GetTitle --> BaiJiaHaoVideo
    GenSchedule --> TencentVideo
    GenSchedule --> BaiJiaHaoVideo
    
    TencentVideo --> AsyncRun
    BaiJiaHaoVideo --> AsyncRun
    
    subgraph "CLI Integration"
        BiliScript["upload_video_to_bilibili.py"] --> Subprocess
    end
    
    style BASE_DIR fill:#e1f5ff
    style GenSchedule fill:#fff4e1
    style AsyncRun fill:#ffe1f5
```

**Sources:** [examples/upload_video_to_tencent.py:22-41](), [examples/upload_video_to_baijiahao.py:10-27](), [examples/upload_video_to_bilibili.py:15-44]()

---

## Cookie Acquisition Scripts

Before uploading, scripts must ensure valid cookies are present. The `get_*_cookie.py` scripts are designed for initial login or cookie refresh.

| Platform | Script | Setup Function | Storage Location |
| :--- | :--- | :--- | :--- |
| **Tencent** | `examples/get_tencent_cookie.py` | `tencent_setup(account_file, handle=True)` | `cookies/tencent_uploader/account.json` |
| **Kuaishou** | `examples/get_kuaishou_cookie.py` | `ks_setup(account_file, handle=True)` | `cookies/kuaishou_creator.json` |
| **TikTok** | `examples/get_tk_cookie.py` | `tiktok_setup(account_file, handle=True)` | `cookies/tk_uploader/account.json` |
| **XHS** | `examples/get_xiaohongshu_cookie.py` | `xiaohongshu_setup(account_file, handle=True)` | `cookies/xiaohongshu_uploader/account.json` |

**Sources:** [examples/get_tencent_cookie.py:9-11](), [examples/get_kuaishou_cookie.py:15-17](), [examples/get_tk_cookie.py:8-10](), [examples/get_xiaohongshu_cookie.py:16-24]()

---

## Platform-Specific Usage Patterns

### 1. Tencent (WeChat Channels)
The Tencent example demonstrates handling both standard video uploads and "Note" (image-based) uploads.

*   **Video Upload:** Uses `TencentVideo` class [examples/upload_video_to_tencent.py:28-40]().
*   **Note Upload:** Uses `TencentNote` class with a list of image paths [examples/upload_video_to_tencent.py:71-80]().
*   **Scheduling:** Uses `TENCENT_PUBLISH_STRATEGY_SCHEDULED` and a `datetime` object [examples/upload_video_to_tencent.py:52-53]().

### 2. Douyin (TikTok China)
The Douyin script showcases legacy direct-uploader usage for both videos and notes.

*   **Video Metadata:** Includes `thumbnail_landscape_path` and `thumbnail_portrait_path` [examples/upload_to_douyin.py:36-37]().
*   **Strategy:** Differentiates between `DOUYIN_PUBLISH_STRATEGY_IMMEDIATE` and `DOUYIN_PUBLISH_STRATEGY_SCHEDULED` [examples/upload_to_douyin.py:15-16]().

### 3. Bilibili (CLI Integration)
Unlike other platforms that instantiate classes directly, the Bilibili example demonstrates calling the `sau_cli.py` via subprocess. This is the preferred pattern for platforms involving external binaries like `biliup`.

```python
# examples/upload_video_to_bilibili.py:24-44
command = [
    sys.executable,
    str(cli_path),
    "bilibili",
    "upload-video",
    "--account", "creator",
    "--file", str(file),
    "--title", title,
    "--tid", str(VideoZoneTypes.SPORTS_FOOTBALL.value),
    "--schedule", schedule_text,
]
subprocess.run(command, check=True)
```
**Sources:** [examples/upload_video_to_bilibili.py:24-44]()

### 4. Xiaohongshu (XHS) - API Client
The XHS example uses the `xhs` library's `XhsClient` for API-level interaction rather than Playwright automation.

*   **Topic Suggestion:** It iterates through tags to get official suggested topics [examples/upload_video_to_xhs.py:49-56]().
*   **Anti-Spam:** Implements a mandatory `sleep(30)` between uploads to avoid platform risk control [examples/upload_video_to_xhs.py:67-68]().

---

## Utility Function Integration

### Metadata Extraction
Most scripts use `get_title_and_hashtags()` to parse local files. This function typically splits the filename to derive the title and identifies tags prefixed with specific characters.

**Sources:** [examples/upload_video_to_baijiahao.py:20](), [examples/upload_video_to_xhs.py:36]()

### Schedule Generation
The `generate_schedule_time_next_day()` utility is used to batch-process multiple videos and assign them publication times.

| Parameter | Purpose | Example |
| :--- | :--- | :--- |
| `file_num` | Total count of videos to schedule | `len(files)` |
| `days` | Number of days to spread uploads over | `1` |
| `daily_times` | List of hours (24h) for daily slots | `[16]` (4 PM) |

**Sources:** [examples/upload_video_to_baijiahao.py:17](), [examples/upload_video_to_bilibili.py:14]()

---

## Batch Processing Workflow

The typical batch processing loop found in `examples/upload_video_to_baijiahao.py` and `examples/upload_video_to_xhs.py` follows this sequence:

1.  **Initialize Paths:** Set `filepath` to the video directory and `account_file` to the cookie JSON [examples/upload_video_to_baijiahao.py:10-11]().
2.  **Gather Files:** Use `Path.glob("*.mp4")` to list all targets [examples/upload_video_to_baijiahao.py:15]().
3.  **Generate Times:** Create a list of `publish_datetimes` [examples/upload_video_to_baijiahao.py:17]().
4.  **Iterate and Upload:** Loop through files, extract metadata, instantiate the platform uploader, and run the `main()` async method [examples/upload_video_to_baijiahao.py:19-27]().

**Sources:** [examples/upload_video_to_baijiahao.py:9-27](), [examples/upload_video_to_xhs.py:15-68]()

---

