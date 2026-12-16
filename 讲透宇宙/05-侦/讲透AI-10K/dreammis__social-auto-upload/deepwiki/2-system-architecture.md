<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/CLI.md](docs/CLI.md)
- [media/xhs_error_cookie.png](media/xhs_error_cookie.png)
- [pyproject.toml](pyproject.toml)
- [sau_backend/README.md](sau_backend/README.md)
- [uploader/base_video.py](uploader/base_video.py)
- [utils/base_social_media.py](utils/base_social_media.py)
- [utils/stealth.min.js](utils/stealth.min.js)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the three-tier architecture of the `social-auto-upload` system, detailing how the frontend, backend, and platform uploader components interact to enable automated video publishing to multiple social media platforms. The system is currently undergoing a refactoring strategy to transition from a legacy web-based backend to a **CLI-first** design that supports AI Agents (e.g., OpenClaw, Claude Code) through a structured "Skills" system.

For detailed information about specific infrastructure components, see:
- Core Utilities and Shared Infrastructure: [Core Utilities and Shared Infrastructure](#2.1)
- QR Code and Login Utilities: [QR Code and Login Utilities](#2.2)
- CLI and Dispatch Logic: [Command Line Interface](#7)
- Platform Implementation Details: [Platform Uploaders](#5)

**Sources:** [README.md:1-6]() [README.md:153-167]()

---

## Architecture Overview

The system implements a three-tier architecture with clear separation between presentation, application logic, and platform integration. The refactored architecture prioritizes `patchright` for browser automation to enhance stealth and stability.

### System Components Diagram

```mermaid
graph TB
    subgraph "Interface Layer"
        CLI["sau_cli.py<br/>(sau CLI)"]
        Agent["AI Agent<br/>(Claude Code/OpenClaw)"]
        LegacyWeb["Legacy Vue Frontend<br/>(sau_backend.py)"]
    end
    
    subgraph "Application & Dispatch Layer"
        Dispatcher["sau_cli.py:dispatch()"]
        RequestModels["UploadRequest Dataclasses"]
        BackendAPI["sau_backend.py<br/>(Flask API)"]
    end
    
    subgraph "Platform Integration Layer"
        BaseClass["uploader/base_video.py:<br/>BaseVideoUploader"]
        Registry["utils/base_social_media.py:<br/>Platform Constants"]
        
        DY["uploader/douyin_uploader:<br/>DouYinVideo"]
        TX["uploader/tencent_uploader:<br/>TencentVideo"]
        KS["uploader/ks_uploader:<br/>KSVideo"]
        XHS["uploader/xiaohongshu_uploader:<br/>XiaoHongShuVideo"]
        Bili["uploader/bilibili_uploader:<br/>biliup integration"]
    end
    
    subgraph "Automation & Utilities"
        PR["patchright<br/>(Chromium)"]
        Stealth["utils/stealth.min.js"]
        QR["utils/login_qrcode.py"]
    end

    Agent -->|Uses Skills| CLI
    CLI --> Dispatcher
    LegacyWeb --> BackendAPI
    BackendAPI --> Dispatcher
    
    Dispatcher --> RequestModels
    RequestModels --> DY
    RequestModels --> TX
    RequestModels --> KS
    RequestModels --> XHS
    RequestModels --> Bili
    
    DY --|> BaseClass
    TX --|> BaseClass
    KS --|> BaseClass
    XHS --|> BaseClass
    
    DY --> PR
    TX --> PR
    KS --> PR
    XHS --> PR
    
    PR --> Stealth
    DY --> QR
    KS --> QR
```

**Sources:** [README.md:153-167]() [sau_cli.py:1-50]() [utils/base_social_media.py:1-24]() [uploader/base_video.py:7-26]()

---

## Refactoring Strategy: CLI-First and AI Skills

The project is transitioning from a traditional Web/Flask backend to a **CLI-first** architecture. This shift is designed to support:
1.  **Headless Operation:** Optimized for servers and background tasks without GUI overhead [README.md:163-165]().
2.  **AI Agent Integration:** Providing a structured CLI contract (`sau`) that agents can call as a tool [README.md:103-121]().
3.  **Stability:** Using `patchright` to reduce platform detection risks [README.md:147-160]().

### The Platform Registry
Centralized platform management is handled in `utils/base_social_media.py`, which defines supported platform constants (e.g., `SOCIAL_MEDIA_DOUYIN`) and common browser initialization scripts like `set_init_script` which injects `stealth.min.js` [utils/base_social_media.py:6-24]().

**Sources:** [README.md:153-167]() [utils/base_social_media.py:1-24]()

---

## Base Infrastructure: `BaseVideoUploader`

All modern platform uploaders inherit from `BaseVideoUploader` in `uploader/base_video.py`. This class provides standardized validation logic used across the system:

*   **File Validation:** `validate_video_file` and `validate_image_file` ensure that only supported extensions (e.g., `.mp4`, `.mov`, `.jpg`, `.webp`) are processed [uploader/base_video.py:28-52]().
*   **Scheduling Logic:** `validate_publish_date` enforces a minimum lead time (defined by `MIN_SCHEDULE_LEAD_TIME`, currently 2 hours) for scheduled posts [uploader/base_video.py:25-70]().

For more details on these shared methods, see [Core Utilities and Shared Infrastructure](#2.1).

**Sources:** [uploader/base_video.py:7-70]()

---

## Data Flow: CLI Upload Workflow

The following sequence demonstrates how a command-line request is transformed into a platform publication:

```mermaid
sequenceDiagram
    participant User as User / AI Agent
    participant CLI as sau_cli.py
    participant Dispatch as sau_cli.py:dispatch()
    participant Uploader as Platform Uploader (e.g. DouYinVideo)
    participant Browser as Patchright (Chromium)
    participant FS as File System (cookies/)

    User->>CLI: sau douyin upload-video --account my_acc --file vid.mp4
    CLI->>CLI: Parse Arguments
    CLI->>Dispatch: Route to platform 'douyin'
    Dispatch->>FS: resolve_account_file(my_acc)
    Dispatch->>Uploader: Instantiate with UploadRequest data
    Uploader->>Uploader: validate_video_file()
    Uploader->>Browser: Launch with storage_state (cookies)
    Browser->>Browser: Inject stealth.min.js
    Uploader->>Browser: Navigate to Creator Home
    Uploader->>Browser: Perform Upload & Metadata Entry
    Uploader->>Browser: Click Publish
    Browser-->>Uploader: Success Confirmation
    Uploader->>FS: Update storage_state (Save new cookies)
    Uploader-->>CLI: Return Success
    CLI-->>User: Output Status to Terminal
```

**Sources:** [sau_cli.py:1-100]() [uploader/base_video.py:28-39]() [utils/base_social_media.py:21-24]() [README.md:170-200]()

---

## Legacy Tier: Backend API and Frontend

While the CLI is the new primary interface, the system maintains a legacy Web tier:
*   **Backend (`sau_backend.py`):** A Flask application providing REST endpoints (`/upload`, `/postVideo`, `/login`) and SSE (Server-Sent Events) for real-time QR code status [sau_backend/README.md:9-25]().
*   **Frontend (`sau_frontend/`):** A Vue.js application that interacts with the Flask API for users who prefer a graphical interface.
*   **Storage:** Both tiers share the `cookies/` (or `cookiesFile/`) directory for session persistence and `videoFile/` for temporary material storage [sau_backend/README.md:29-33]().

For details on the API and Frontend, see [Backend API (sau_backend.py)](#3) and [Frontend Application](#4).

**Sources:** [sau_backend/README.md:1-33]() [README.md:165-167]()

---

