<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 5 Platform Uploaders · fetched 2026-11-19 -->

# Platform Uploaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [media/xhs_error_cookie.png](media/xhs_error_cookie.png)
- [pyproject.toml](pyproject.toml)
- [uploader/__init__.py](uploader/__init__.py)
- [uploader/base_video.py](uploader/base_video.py)
- [uploader/ks_uploader/__init__.py](uploader/ks_uploader/__init__.py)
- [uploader/tk_uploader/__init__.py](uploader/tk_uploader/__init__.py)
- [utils/base_social_media.py](utils/base_social_media.py)
- [utils/stealth.min.js](utils/stealth.min.js)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document provides an overview of the platform uploader architecture in the `social-auto-upload` system. Platform uploaders are the core automation modules responsible for publishing video content to specific social media platforms using browser automation. This page covers the shared infrastructure, common patterns, and architectural design across all uploader modules, specifically focusing on the base classes and utility functions that unify the system.

For detailed information about individual platform implementations, see:
- Douyin uploader: [Douyin Uploader](#5.1)
- Tencent (WeChat Channels) uploader: [Tencent (WeChat Channels) Uploader](#5.2) 
- TikTok uploader: [TikTok Uploader](#5.3)
- Xiaohongshu (XHS) uploader: [Xiaohongshu (XHS) Uploader](#5.4)
- Kuaishou uploader: [Kuaishou Uploader](#5.5)
- Baijiahao uploader: [Baijiahao Uploader](#5.6)
- Bilibili uploader: [Bilibili Uploader](#5.7)
- YouTube, Weibo, Alipay, and Hupu: [YouTube, Weibo, Alipay, and Hupu Uploaders](#5.8)

For authentication and cookie management details, see [Authentication and Cookie Management](#6).

---

## Architecture Overview

Platform uploaders form the integration tier between the application backend (or CLI) and external social media platforms. Each uploader encapsulates platform-specific upload logic while sharing common infrastructure for browser automation, authentication, and configuration. The system is currently transitioning toward a CLI-first design while maintaining support for the legacy web backend.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["sau_cli.py<br/>CLI Interface"]
        Backend["sau_backend.py<br/>Flask API"]
    end
    
    subgraph "Shared Infrastructure"
        BaseUploader["uploader/base_video.py<br/>BaseVideoUploader"]
        BaseMedia["utils/base_social_media.py<br/>set_init_script()"]
        Stealth["utils/stealth.min.js<br/>Anti-Detection"]
        Conf["conf.py<br/>Global Config"]
    end
    
    subgraph "Platform Uploaders"
        DY["uploader/douyin_uploader/<br/>DouYinVideo"]
        TX["uploader/tencent_uploader/<br/>TencentVideo"]
        TK["uploader/tk_uploader/<br/>TiktokVideo"]
        KS["uploader/ks_uploader/<br/>KSVideo"]
        XHS["uploader/xiaohongshu_uploader/<br/>XiaoHongShuVideo"]
        Bili["uploader/bilibili_uploader/<br/>Biliup Wrapper"]
    end
    
    subgraph "Browser Automation"
        PW["Patchright / Playwright<br/>Chromium / Firefox"]
    end
    
    CLI --> BaseUploader
    Backend --> BaseUploader
    
    BaseUploader --> DY
    BaseUploader --> TX
    BaseUploader --> TK
    BaseUploader --> KS
    BaseUploader --> XHS
    
    BaseMedia --> DY
    BaseMedia --> TX
    BaseMedia --> TK
    
    Stealth --> BaseMedia
    
    DY --> PW
    TX --> PW
    TK --> PW
    KS --> PW
    XHS --> PW
```

**Sources**: [uploader/base_video.py:7-70](), [utils/base_social_media.py:6-24](), [pyproject.toml:11-18](), [sau_cli.py:1-50]()

---

## Shared Infrastructure

### BaseVideoUploader Class

The `BaseVideoUploader` class provides static and class methods for validating inputs across all platforms. It defines supported extensions and timing constraints.

| Property/Method | Purpose | Value/Behavior |
|-----------|---------|---------|
| `SUPPORTED_VIDEO_EXTENSIONS` | Set of allowed video formats | `.mp4`, `.mov`, `.avi`, `.mkv`, etc. |
| `SUPPORTED_IMAGE_EXTENSIONS` | Set of allowed image formats | `.jpg`, `.png`, `.webp`, etc. |
| `MIN_SCHEDULE_LEAD_TIME` | Minimum time for scheduling | `timedelta(hours=2)` |
| `validate_video_file()` | Path validation & suffix check | Raises `FileNotFoundError` or `ValueError` |
| `validate_publish_date()` | Lead time verification | Ensures date is > 2 hours in future |

**Sources**: [uploader/base_video.py:7-70]()

### Patchright Browser Automation

The system utilizes `patchright` (a Playwright fork) for browser automation. This is critical for evading bot detection on platforms like TikTok and Douyin.

**Key Features Used:**
- **Storage State**: Cookie persistence using JSON files stored in `cookies/` or `cookiesFile/` [uploader/__init__.py:1-5]().
- **Anti-Detection**: `utils/stealth.min.js` is injected into every browser context to mask automation signatures [utils/base_social_media.py:21-24]().
- **Multi-Browser**: Support for Chromium (default) and Firefox (specifically for TikTok) [uploader/tk_uploader/main_chrome.py:1-309]().

**Sources**: [utils/base_social_media.py:21-24](), [pyproject.toml:14](), [utils/stealth.min.js:1-7]()

---

## Uploader Class Structure

All platform uploaders follow a consistent object-oriented design pattern. Each platform has a dedicated video class that encapsulates upload configuration and automation logic.

### Common Class Pattern

```mermaid
classDiagram
    class BaseVideoUploader {
        +validate_video_file(path)
        +validate_image_file(path)
        +validate_publish_date(date)
    }
    
    class PlatformVideo {
        +str title
        +str file_path
        +list tags
        +datetime publish_date
        +str account_file
        +async upload(playwright)
        +async main()
    }
    
    class DouYinVideo {
        +str productLink
        +async set_thumbnail(page)
    }
    
    class TencentVideo {
        +int category
        +async add_short_title(page)
    }
    
    class TiktokVideo {
        +async change_language(page)
    }
    
    BaseVideoUploader <|-- PlatformVideo
    PlatformVideo <|-- DouYinVideo
    PlatformVideo <|-- TencentVideo
    PlatformVideo <|-- TiktokVideo
```

**Sources**: [uploader/base_video.py:7-70](), [utils/base_social_media.py:6-15]()

---

## Common Upload Workflow

Despite platform-specific variations, all uploaders follow a consistent upload workflow pattern mediated by the browser context.

1.  **Initialization**: The uploader class is instantiated with metadata (title, tags, file path).
2.  **Browser Setup**: A `patchright` instance is launched using `LOCAL_CHROME_PATH` from `conf.py`.
3.  **Context Loading**: Cookies are loaded from the specified `account_file`.
4.  **Stealth Injection**: `set_init_script` is called to inject `stealth.min.js` [utils/base_social_media.py:21-24]().
5.  **Navigation**: The page navigates to the platform's creator studio upload URL.
6.  **File Input**: The video file is selected via `set_input_files`.
7.  **Metadata Entry**: Titles, tags, and thumbnails are populated using platform-specific selectors.
8.  **Publishing**: The publish button is clicked, or a schedule time is set if `publish_date` is provided.
9.  **Cookie Refresh**: After successful upload, the updated `storage_state` is saved back to the `account_file`.

**Sources**: [uploader/douyin_uploader/main.py:100-225](), [utils/base_social_media.py:21-24](), [conf.py:1-20]()

---

## Platform Registry and Constants

The system maintains a central registry of supported platforms and valid CLI actions.

| Constant | Value | File Reference |
|----------|-------|----------------|
| `SOCIAL_MEDIA_DOUYIN` | `"douyin"` | [utils/base_social_media.py:6]() |
| `SOCIAL_MEDIA_TENCENT` | `"tencent"` | [utils/base_social_media.py:7]() |
| `SOCIAL_MEDIA_TIKTOK` | `"tiktok"` | [utils/base_social_media.py:8]() |
| `SOCIAL_MEDIA_BILIBILI` | `"bilibili"` | [utils/base_social_media.py:9]() |
| `SOCIAL_MEDIA_KUAISHOU` | `"kuaishou"` | [utils/base_social_media.py:10]() |

The function `get_supported_social_media()` returns the list of active platforms available for the CLI and backend dispatchers [utils/base_social_media.py:13-14]().

---

## Summary of Platform Modules

| Module | Core Classes | Strategy |
|--------|--------------|----------|
| **Douyin** | `DouYinVideo`, `DouYinNote` | Browser automation with dual-version page handling. |
| **Tencent** | `TencentVideo`, `TencentNote` | Browser automation for WeChat Channels. |
| **TikTok** | `TiktokVideo` | Multi-browser support (Chrome/Firefox) with iframe handling. |
| **Xiaohongshu** | `XiaoHongShuVideo` | Browser automation with optional remote signing server. |
| **Kuaishou** | `KSVideo`, `KSNote` | Browser automation with overlay removal and date pickers. |
| **Bilibili** | `biliup` CLI | Wrapper around the `biliup` binary for high-performance uploads. |
| **Baijiahao** | `BaiJiaHaoVideo` | Browser automation with AI news-to-video features. |

For detailed implementation of each platform uploader, refer to the subsection pages [Douyin Uploader](#5.1) through [YouTube, Weibo, Alipay, and Hupu Uploaders](#5.8).

**Sources**: [uploader/douyin_uploader/main.py:1-357](), [uploader/tencent_uploader/main.py:1-286](), [uploader/tk_uploader/main_chrome.py:1-309](), [uploader/ks_uploader/main.py:1-214](), [uploader/xiaohongshu_uploader/main.py:1-369]()

---

