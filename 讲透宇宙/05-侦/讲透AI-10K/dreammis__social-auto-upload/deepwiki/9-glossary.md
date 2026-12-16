<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/CLI.md](docs/CLI.md)
- [media/xhs_error_cookie.png](media/xhs_error_cookie.png)
- [myUtils/login.py](myUtils/login.py)
- [sau_backend/README.md](sau_backend/README.md)
- [sau_cli.py](sau_cli.py)
- [tests/test_douyin_declaration.py](tests/test_douyin_declaration.py)
- [tests/test_sau_browser_cli.py](tests/test_sau_browser_cli.py)
- [tests/test_tencent_verification_dialog.py](tests/test_tencent_verification_dialog.py)
- [tests/test_xiaohongshu_uploader.py](tests/test_xiaohongshu_uploader.py)
- [uploader/douyin_uploader/main.py](uploader/douyin_uploader/main.py)
- [uploader/hupu_uploader/__init__.py](uploader/hupu_uploader/__init__.py)
- [uploader/hupu_uploader/main.py](uploader/hupu_uploader/main.py)
- [uploader/ks_uploader/main.py](uploader/ks_uploader/main.py)
- [uploader/tencent_uploader/main.py](uploader/tencent_uploader/main.py)
- [uploader/xiaohongshu_uploader/main.py](uploader/xiaohongshu_uploader/main.py)
- [utils/base_social_media.py](utils/base_social_media.py)
- [utils/browser_hook.py](utils/browser_hook.py)
- [utils/log.py](utils/log.py)
- [utils/stealth.min.js](utils/stealth.min.js)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used within the `social-auto-upload` system. It bridges the gap between natural language descriptions and technical implementation details.

## Core Concepts & Technical Patterns

### Account File
A JSON file containing the serialized browser state (cookies, localStorage, etc.) for a specific platform account. These are managed via `Playwright`/`Patchright` to maintain persistent login sessions without re-authenticating for every action.
*   **Storage Path**: Usually located in `cookies/` or `cookiesFile/` [sau_cli.py:268-270]().
*   **Format**: Playwright `storage_state` JSON [uploader/douyin_uploader/main.py:122]().

### Patchright
A specialized fork of Playwright used by this project to bypass advanced bot detection mechanisms. It provides "stealth" capabilities by modifying browser fingerprints and behaviors that platforms like Douyin or Xiaohongshu use to identify automated scripts.
*   **Usage**: Imported as `async_playwright` from `patchright.async_api` [uploader/douyin_uploader/main.py:10-12]().

### Native Click (`_native_click`)
A "human-like" interaction pattern implemented to bypass strict event listeners on platform verification components (e.g., Douyin's `uc_verification_component`). Unlike standard `.click()`, it calculates coordinates and dispatches a full sequence of `pointerover`, `pointerdown`, `mousedown`, `pointerup`, and `mouseup` events.
*   **Implementation**: [uploader/douyin_uploader/main.py:50-89]().

### SSE Authentication Flow
Server-Sent Events (SSE) are used in the legacy web backend to stream login QR codes from the server to the frontend in real-time during the authentication process.
*   **Backend Logic**: [sau_backend/README.md:12-12]().

---

## Platform-Specific Terminology

| Term | Definition | Implementation Pointer |
| :--- | :--- | :--- |
| **biliup** | A high-performance command-line tool for Bilibili uploads, integrated into the system for reliability. | [uploader/bilibili_uploader/runtime.py:22-22]() |
| **Note (图文)** | A content format consisting of multiple images and text (Xiaohongshu-style), as opposed to standard video. | `DouYinNote` [uploader/douyin_uploader/main.py:26](), `XiaoHongShuNote` [uploader/xiaohongshu_uploader/main.py:59]() |
| **TID** | Bilibili's Category ID, required for categorizing video uploads (e.g., 249 for Football). | `BilibiliVideoUploadRequest` [sau_cli.py:168]() |
| **Short Title** | A mandatory field for WeChat Channels (Tencent) between 6-16 characters. | `format_str_for_short_title` [uploader/tencent_uploader/main.py:97-111]() |
| **Self-Declaration** | A feature for Douyin to declare AI-generated content or specific ad types. | `declaration` in `DouyinVideoUploadRequest` [sau_cli.py:89]() |

---

## System Data Flow: CLI to Platform Uploader

The following diagram illustrates how a natural language command from the CLI is transformed into a platform-specific upload action.

### CLI Dispatch Mapping
```mermaid
graph TD
    subgraph "CLI Layer (sau_cli.py)"
        UserCommand["'sau douyin upload-video'"]
        Parser["build_parser()"]
        RequestObj["DouyinVideoUploadRequest"]
        Dispatch["dispatch()"]
    end

    subgraph "Uploader Layer (uploader/)"
        DouyinMain["uploader/douyin_uploader/main.py"]
        DYVideo["class DouYinVideo"]
        DYNote["class DouYinNote"]
    end

    UserCommand --> Parser
    Parser --> RequestObj
    RequestObj --> Dispatch
    Dispatch -- "platform == 'douyin'" --> DouyinMain
    DouyinMain --> DYVideo
    DouyinMain --> DYNote
```
**Sources:** [sau_cli.py:73-91](), [sau_cli.py:280-350](), [uploader/douyin_uploader/main.py:26-27]()

---

## Authentication & QR Logic

The system uses a shared utility pattern for handling QR codes across different social platforms.

### QR Code Lifecycle
```mermaid
sequenceDiagram
    participant P as Platform Uploader (e.g., TencentVideo)
    participant Q as utils/login_qrcode.py
    participant B as Browser (Patchright)

    P->>B: Navigate to Login Page
    B-->>P: Render QR Code Element
    P->>P: _extract_qrcode_src()
    P->>Q: save_data_url_image(src, path)
    Q-->>P: qrcode_path
    P->>Q: decode_qrcode_from_path(path)
    Q-->>P: raw_content
    P->>Q: print_terminal_qrcode(raw_content)
    Note over Q: Displays QR in Terminal
```
**Sources:** [uploader/tencent_uploader/main.py:148-183](), [utils/login_qrcode.py:17-21](), [uploader/douyin_uploader/main.py:185-210]()

---

## Configuration Jargon

*   **`LOCAL_CHROME_PATH`**: Absolute path to a local Chrome installation. Using a real browser instance significantly reduces risk of detection compared to generic Chromium binaries [conf.py:14-14](), [myUtils/login.py:24-27]().
*   **`LOCAL_CHROME_HEADLESS`**: Boolean flag determining if the browser runs in the background. "Headless" is preferred for CLI/Agent usage, while "Headed" is useful for debugging [conf.py:14-14]().
*   **`YT_PROXY`**: Proxy configuration specifically for YouTube uploads, often required for users in regions where YouTube is blocked [conf.py:14-14]().
*   **`SAU_XHS_CREATOR_BASE_URL`**: Environment variable to override the Xiaohongshu creator URL, typically used to switch to the `rednote.com` domain for international users [uploader/xiaohongshu_uploader/main.py:25-40]().

---

## Internal Utilities

### `BaseVideoUploader`
The abstract base class that defines the contract for all platform uploaders. It ensures consistency in how files are validated and how publishing dates are handled.
*   **Location**: [uploader/base_video.py:15-15]()

### `set_init_script`
A critical stealth utility that injects JavaScript into every page load to remove automation traces (like `navigator.webdriver`).
*   **Location**: [utils/base_social_media.py:16-16](), [myUtils/login.py:42-42]()

### `douyin_logger` / `tencent_logger`
Platform-specific loggers built on `loguru`. They route logs to both the console and platform-specific files (e.g., `logs/douyin.log`).
*   **Location**: [utils/log.py:52-63]()

**Sources:**
- [uploader/douyin_uploader/main.py:1-110]()
- [sau_cli.py:1-271]()
- [uploader/tencent_uploader/main.py:1-200]()
- [uploader/xiaohongshu_uploader/main.py:1-210]()
- [utils/log.py:1-63]()
- [myUtils/login.py:1-100]()