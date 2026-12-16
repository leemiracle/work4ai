<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 1 Social Auto Upload System Overview · fetched 2026-11-19 -->

# Social Auto Upload System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/CLI.md](docs/CLI.md)
- [docs/install.md](docs/install.md)
- [export_douyin_cookie.sh](export_douyin_cookie.sh)
- [media/xhs_error_cookie.png](media/xhs_error_cookie.png)
- [sau_backend/README.md](sau_backend/README.md)
- [utils/base_social_media.py](utils/base_social_media.py)
- [utils/stealth.min.js](utils/stealth.min.js)

</details>



## Purpose and Scope

The `social-auto-upload` system is a powerful automation framework designed for content creators and operators to efficiently publish video and image-note content across multiple domestic and international social media platforms. The system has undergone a significant architectural shift from a legacy web-based backend to a modern, **CLI-first design** optimized for headless environments and AI agent integration.

The system provides a unified interface for interacting with platforms including **Douyin**, **Bilibili**, **Xiaohongshu (XHS)**, **Kuaishou**, **WeChat Channels (Tencent)**, **Baijiahao**, **Alipay**, **Weibo**, **HuPu**, **TikTok**, and **YouTube**. It handles the complexities of browser automation, bot detection evasion, and platform-specific metadata requirements.

For details on setting up the environment, see [Getting Started and Installation](#1.1). For information on integrating with AI agents like Claude Code or OpenClaw, see [AI Agent Integration and Skills System](#1.2).

Sources: [README.md:1-5](), [README.md:71-85](), [README.md:153-167]()

## High-Level Architecture

The system is transitioning toward a modular, tool-based architecture. While the legacy Vue.js frontend and Flask backend remain available, the current development focus is on the `sau` CLI and the `uploader/` core modules.

### System Components Bridge

The following diagram maps high-level system concepts to their specific code entities.

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["'sau' Command Line"]
        Agent["'AI Agent' (Skill)"]
        Browser["'Headless Browser'"]
        Auth["'QR Login'"]
        Sched["'Scheduled Post'"]
    end

    subgraph "Code Entity Space"
        CLI_Entry["sau_cli.py"]
        Skill_MD["skills/*/SKILL.md"]
        Driver["patchright"]
        QR_Util["utils/login_qrcode.py"]
        Time_Util["utils/files_times.py"]
        Base_Class["BaseVideoUploader"]
    end

    CLI --- CLI_Entry
    Agent --- Skill_MD
    Browser --- Driver
    Auth --- QR_Util
    Sched --- Time_Util
    Base_Class -.-> Driver
```

Sources: [sau_cli.py:1-20](), [docs/install.md:170-204](), [docs/CLI.md:1-15]()

### Core Workflow Diagram

This diagram illustrates how a user or agent interaction flows through the CLI to the platform-specific automation logic.

```mermaid
sequenceDiagram
    participant User as "User / AI Agent"
    participant CLI as "sau_cli.py (sau)"
    participant Dispatcher as "sau_cli.py:dispatch()"
    participant Uploader as "Platform Uploader<br/>(e.g., DouYinVideo)"
    participant Browser as "Patchright (Chromium)"
    participant Platform as "Social Media Site"

    User->>CLI: sau douyin upload-video --file ...
    CLI->>Dispatcher: Parse args into UploadRequest
    Dispatcher->>Uploader: Instantiate and call upload()
    Uploader->>Browser: Launch context with stealth.min.js
    Uploader->>Browser: Load storage_state (cookies)
    Browser->>Platform: Navigate and simulate clicks
    Platform-->>Uploader: Upload Status
    Uploader-->>CLI: Success/Failure
    CLI-->>User: Terminal Output
```

Sources: [sau_cli.py:900-950](), [utils/base_social_media.py:21-24](), [docs/CLI.md:59-67]()

## Key Features

*   **Multi-Platform Support:** Unified command structure for over 10 platforms [README.md:73-85]().
*   **CLI-First Design:** Optimized for terminal usage and server-side automation via the `sau` entry point [docs/CLI.md:1-15]().
*   **AI Agent "Skills":** Pre-configured skill directories (e.g., `skills/douyin-upload/`) that provide AI agents with the context needed to operate the CLI as a tool [README.md:103-121]().
*   **Stealth Automation:** Uses `patchright` and `utils/stealth.min.js` to minimize the risk of platform detection [README.md:160-163](), [utils/base_social_media.py:21-24]().
*   **Automated Binary Management:** For platforms like Bilibili, the system automatically fetches and updates required binaries like `biliup` [docs/install.md:162-164]().
*   **Flexible Metadata:** Support for video titles, descriptions, tags, custom thumbnails, and platform-specific features like "collections" or "original content" declarations [docs/CLI.md:128-133]().

## Ongoing Refactor: Legacy Web to CLI-First

The project is currently in a "intensive update phase" [README.md:145-151](). The primary goals of this refactor include:

1.  **Transition to Patchright:** Replacing standard Playwright with `patchright` for better compatibility and concealment [README.md:160]().
2.  **Headless-First:** Prioritizing "Headless" mode (no visible window) to suit server and agent environments [README.md:162-163]().
3.  **Skill-ification:** Standardizing the `skills/` directory structure to allow AI agents to use the codebase as a suite of tools [README.md:159]().
4.  **Uploader Convergence:** Refactoring platform-specific uploaders to follow a more consistent internal structure [README.md:157]().

**Note on Legacy Web:** The code in `sau_backend.py` and `sau_frontend/` remains in the repository but is no longer the primary development path. It may not be compatible with the latest uploader features or the `patchright` driver [README.md:165-167]().

Sources: [README.md:153-167](), [docs/legacy-web.md]() (referenced).

## Detailed Documentation

For specific implementation details, refer to the following child pages:

*   **[Getting Started and Installation](#1.1):** How to set up the environment using `uv`, configure `conf.py`, and verify the installation.
*   **[AI Agent Integration and Skills System](#1.2):** Deep dive into the `skills/` architecture and how to bootstrap agents like Claude Code to perform uploads.
*   **[System Architecture](#2):** Detailed breakdown of the `BaseVideoUploader` and shared utilities.
*   **[Platform Uploaders](#5):** Technical specifics for each supported platform (Douyin, Bilibili, TikTok, etc.).
*   **[Command Line Interface](#7):** Comprehensive guide to `sau_cli.py` and request dispatching.

Sources: [README.md:56-70](), [docs/install.md:1-12]()

---

