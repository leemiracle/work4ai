# Page: Social Auto Upload System Overview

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

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf.example.py](conf.example.py)
- [docs/install.md](docs/install.md)
- [docs/legacy-web.md](docs/legacy-web.md)
- [docs/skill-distribution.md](docs/skill-distribution.md)
- [examples/upload_video_to_xhs.py](examples/upload_video_to_xhs.py)
- [export_douyin_cookie.sh](export_douyin_cookie.sh)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uploader/base_video.py](uploader/base_video.py)
- [uploader/youtube_uploader/__init__.py](uploader/youtube_uploader/__init__.py)
- [uploader/youtube_uploader/main.py](uploader/youtube_uploader/main.py)
- [uv.lock](uv.lock)

</details>



This document details the setup and installation process for the `social-auto-upload` system. The project has transitioned to a CLI-first architecture, prioritizing `uv` for environment management and `patchright` for browser automation.

---

## Environment Setup

The system uses `uv` as the recommended package manager to ensure reproducible environments and fast dependency resolution.

### 1. Repository Initialization
Clone the project and navigate to the root directory.
```bash
git clone https://github.com/dreammis/social-auto-upload.git
cd social-auto-upload
```
**Sources:** [docs/install.md:14-19]()

### 2. Virtual Environment Management
Create and activate a virtual environment using `uv`.
- **Windows (PowerShell):**
  ```powershell
  uv venv
  .venv\Scripts\activate
  ```
- **Linux / macOS:**
  ```bash
  uv venv
  source .venv/bin/activate
  ```
**Sources:** [docs/install.md:21-37]()

### 3. Core Dependency Installation
The project uses a `pyproject.toml` based installation which registers the `sau` command globally within the virtual environment.
```bash
uv pip install -e .
```
**Sources:** [docs/install.md:39-47](), [pyproject.toml:20-21]()

---

## Browser and Runtime Management

The system relies on `patchright` (a Playwright fork for bot detection evasion) and external binaries like `biliup`.

### Patchright Chromium Installation
For users in mainland China, a mirror host is recommended to speed up the download of the Chromium binary.
- **Windows:** `$env:PLAYWRIGHT_DOWNLOAD_HOST="https://npmmirror.com/mirrors/playwright"; patchright install chromium`
- **Linux/macOS:** `PLAYWRIGHT_DOWNLOAD_HOST="https://npmmirror.com/mirrors/playwright" patchright install chromium`

**Sources:** [docs/install.md:49-65]()

### Bilibili Runtime (`biliup`)
Unlike other platforms, Bilibili integration uses the `biliup` binary. The system manages this automatically:
- **Automatic Fetch:** The `sau` CLI checks for the latest `biliup` release on first run.
- **Updates:** Subsequent executions verify upstream releases and update the binary as needed.

**Sources:** [docs/install.md:162-164]()

---

## Configuration (`conf.py`)

Configuration is managed via `conf.py`. A template `conf.example.py` is provided and must be copied to the root directory.

### Key Configuration Parameters

| Parameter | Type | Purpose | Default / Example |
|-----------|------|---------|-------------------|
| `BASE_DIR` | `Path` | Root directory of the project. | `Path(__file__).parent.resolve()` |
| `LOCAL_CHROME_PATH` | `str` | Optional path to a specific Chrome executable. | `""` |
| `LOCAL_CHROME_HEADLESS`| `bool` | Controls if browsers run without a GUI. | `True` |
| `YT_PROXY` | `str` | Proxy URL for YouTube (Patchright does not use system proxy). | `None` (e.g., `"http://127.0.0.1:7890"`) |
| `DEBUG_MODE` | `bool` | Enables verbose logging and debug behavior. | `True` |

**Sources:** [conf.example.py:1-11](), [uploader/youtube_uploader/main.py:24-29]()

### Configuration Data Flow

```mermaid
graph TD
    subgraph "ConfigSpace [conf.py]"
        CP[("conf.py")]
    end

    subgraph "CodeEntitySpace [Logic]"
        CLI["sau_cli.py"]
        Base["uploader/base_video.py"]
        YT["uploader/youtube_uploader/main.py"]
        XHS["uploader/xhs_uploader/main.py"]
    end

    CP -->|"DEBUG_MODE"| CLI
    CP -->|"BASE_DIR"| Base
    CP -->|"YT_PROXY"| YT
    CP -->|"LOCAL_CHROME_PATH"| YT
    CP -->|"LOCAL_CHROME_HEADLESS"| YT
```
**Sources:** [conf.example.py:1-11](), [uploader/youtube_uploader/main.py:19-27](), [uploader/base_video.py:1-7]()

---

## First-Run Verification

After installation, verify the CLI and environment setup using the `sau` help commands.

### Verification Steps
1. **Check CLI Accessibility:**
   ```bash
   sau --help
   ```
2. **Verify Platform Modules:**
   ```bash
   sau douyin --help
   sau kuaishou --help
   sau bilibili --help
   ```

### Troubleshooting Common Issues
- **Command Not Found:** Ensure the virtual environment is active and `uv pip install -e .` was executed.
- **Browser Errors:** Re-run `patchright install chromium`.
- **YouTube Timeout:** Configure `YT_PROXY` in `conf.py` if operating in a restricted network environment.

**Sources:** [docs/install.md:85-99](), [uploader/youtube_uploader/main.py:25-27]()

---

## CLI Interaction Flow

The following diagram illustrates the interaction between the user (or AI Agent), the CLI entry point, and the platform-specific uploaders.

```mermaid
sequenceDiagram
    participant User as "User / AI Agent"
    participant CLI as "sau_cli.py (main)"
    participant Dispatch as "sau_cli.py (dispatch)"
    participant Uploader as "Platform Uploader (e.g. DouYinVideo)"

    User->>CLI: sau douyin upload-video --file demo.mp4
    CLI->>Dispatch: Parse Args & Create UploadRequest
    Dispatch->>Uploader: call upload_video()
    Uploader->>Uploader: validate_video_file()
    Uploader->>Uploader: cookie_auth()
    Uploader-->>User: Success/Failure Status
```
**Sources:** [docs/install.md:100-113](), [sau_cli.py:21](), [uploader/base_video.py:28-39](), [uploader/youtube_uploader/main.py:50-68]()

---

# Page: AI Agent Integration and Skills System

# AI Agent Integration and Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-bootstrap.md](docs/agent-bootstrap.md)
- [docs/update.md](docs/update.md)
- [skills/bilibili-upload/SKILL.md](skills/bilibili-upload/SKILL.md)
- [skills/bilibili-upload/references/cli-contract.md](skills/bilibili-upload/references/cli-contract.md)
- [skills/bilibili-upload/references/runtime-requirements.md](skills/bilibili-upload/references/runtime-requirements.md)
- [skills/bilibili-upload/references/troubleshooting.md](skills/bilibili-upload/references/troubleshooting.md)
- [skills/bilibili-upload/scripts/examples/bilibili_cli_template.py](skills/bilibili-upload/scripts/examples/bilibili_cli_template.py)
- [skills/bilibili-upload/scripts/examples/bilibili_commands.ps1](skills/bilibili-upload/scripts/examples/bilibili_commands.ps1)
- [skills/bilibili-upload/scripts/examples/bilibili_commands.sh](skills/bilibili-upload/scripts/examples/bilibili_commands.sh)
- [skills/douyin-upload/SKILL.md](skills/douyin-upload/SKILL.md)
- [skills/douyin-upload/references/cli-contract.md](skills/douyin-upload/references/cli-contract.md)
- [skills/douyin-upload/references/troubleshooting.md](skills/douyin-upload/references/troubleshooting.md)
- [skills/douyin-upload/scripts/examples/douyin_cli_template.py](skills/douyin-upload/scripts/examples/douyin_cli_template.py)
- [skills/douyin-upload/scripts/examples/douyin_commands.ps1](skills/douyin-upload/scripts/examples/douyin_commands.ps1)
- [skills/douyin-upload/scripts/examples/douyin_commands.sh](skills/douyin-upload/scripts/examples/douyin_commands.sh)
- [skills/kuaishou-upload/references/cli-contract.md](skills/kuaishou-upload/references/cli-contract.md)
- [skills/kuaishou-upload/references/runtime-requirements.md](skills/kuaishou-upload/references/runtime-requirements.md)
- [skills/kuaishou-upload/references/troubleshooting.md](skills/kuaishou-upload/references/troubleshooting.md)
- [skills/kuaishou-upload/scripts/examples/kuaishou_cli_template.py](skills/kuaishou-upload/scripts/examples/kuaishou_cli_template.py)
- [skills/kuaishou-upload/scripts/examples/kuaishou_commands.ps1](skills/kuaishou-upload/scripts/examples/kuaishou_commands.ps1)
- [skills/kuaishou-upload/scripts/examples/kuaishou_commands.sh](skills/kuaishou-upload/scripts/examples/kuaishou_commands.sh)
- [skills/xiaohongshu-upload/SKILL.md](skills/xiaohongshu-upload/SKILL.md)

</details>



The `social-auto-upload` (SAU) system is designed with an "Agent-First" philosophy, providing structured metadata and standardized interfaces that allow AI agents (such as OpenClaw, Claude Code, and Codex) to autonomously install, verify, and execute media publishing tasks. Instead of requiring agents to parse complex source code, the system exposes a **Skills System**—a set of markdown-based contracts and a unified CLI tool (`sau`) that serves as the agent's primary interface.

## Agent Bootstrap and Integration Flow

To integrate an AI agent with the codebase, the system provides an `agent-bootstrap.md` prompt. This prompt steers the agent away from legacy web-based paths and toward the modern CLI-first architecture.

### Data Flow: Natural Language to CLI Execution

The following diagram illustrates how an agent transitions from a user's natural language request to executing code entities within the SAU system.

**Diagram: Agent-to-Code Interaction Flow**
```mermaid
graph TD
    User["User Request (Natural Language)"] --> Agent["AI Agent (Claude Code / OpenClaw)"]
    
    subgraph "Natural Language Space (Documentation)"
        Agent -- "Reads" --> Bootstrap["docs/agent-bootstrap.md"]
        Agent -- "Consults" --> SkillMD["skills/{platform}/SKILL.md"]
        Agent -- "Checks Contract" --> CLIContract["skills/{platform}/references/cli-contract.md"]
    end

    subgraph "Code Entity Space (System Execution)"
        Agent -- "Executes" --> SAU_CLI["sau (CLI Entry Point)"]
        SAU_CLI -- "Calls" --> Dispatcher["sau_cli.py:dispatch()"]
        Dispatcher -- "Instantiates" --> ReqObj["UploadRequest Dataclass"]
        ReqObj -- "Invokes" --> Uploader["BaseVideoUploader Subclass"]
    end

    Bootstrap -.->|"Enforces CLI path"| SAU_CLI
    CLIContract -.->|"Defines arguments for"| SAU_CLI
```
**Sources:** `docs/agent-bootstrap.md:1-80`(), `skills/douyin-upload/references/cli-contract.md:1-10`(), `docs/update.md:66-117`()

## The Skills Directory Structure

The `skills/` directory contains platform-specific "Skills" that provide the necessary context for an agent to operate a specific social media platform. Each skill follows a strict directory structure to ensure predictability for the LLM.

### Standard Skill Components

| File | Purpose | Key Content |
|:---|:---|:---|
| `SKILL.md` | Entry point for the agent. | High-level capabilities and links to references. |
| `references/cli-contract.md` | Technical specification of CLI commands. | Argument lists, required vs. optional flags, and expected output. |
| `references/runtime-requirements.md` | Environment needs. | Browser requirements (e.g., `patchright`), binary dependencies (e.g., `biliup`). |
| `references/troubleshooting.md` | Error recovery. | Known platform errors and how the agent should handle them. |
| `scripts/examples/` | Reference implementations. | Shell and Python templates for the agent to copy/modify. |

**Sources:** `docs/update.md:103-117`(), `skills/douyin-upload/references/cli-contract.md:1-5`(), `skills/bilibili-upload/references/cli-contract.md:1-5`()

## CLI as the Tool Interface

The `sau` CLI is the primary "tool" for AI agents. By standardizing platform interactions into a few verbs (`login`, `check`, `upload-video`, `upload-note`), agents can treat the entire social media ecosystem as a unified API.

### Command Contracts

Agents are instructed to follow specific contracts defined in `cli-contract.md` for each platform.

#### 1. Authentication and Validation
Agents must first verify the environment before attempting uploads.
*   **Login**: `sau {platform} login --account {name}`. If a QR code is generated, the agent is instructed to display the image directly to the user rather than just returning a file path `[docs/update.md:123-123]()`.
*   **Check**: `sau {platform} check --account {name}`. Returns `valid` or `invalid` `[skills/douyin-upload/references/cli-contract.md:24-32]()`.

#### 2. Content Upload
Uploads are handled via standardized flags across platforms:
*   `--account`: User-defined account identifier for multi-account isolation.
*   `--file`: Path to the video file.
*   `--title`: Content title.
*   `--tags`: Comma-separated list of tags.
*   `--schedule`: Standardized format `"YYYY-MM-DD HH:MM"`.

**Sources:** `skills/douyin-upload/references/cli-contract.md:34-90`(), `skills/bilibili-upload/references/cli-contract.md:38-60`(), `skills/kuaishou-upload/scripts/examples/kuaishou_cli_template.py:12-56`()

## Platform-Specific Agent Logic

While the interface is unified, the Skills system provides agents with platform-specific nuances required for successful automation.

**Diagram: Platform-Specific Logic Mapping**
```mermaid
graph LR
    subgraph "Agent Decision Logic"
        Direction["Platform Selection"]
    end

    subgraph "Bilibili Skill"
        BiliLogic["biliup binary management"]
        BiliLogin["Local Terminal Requirement"]
    end

    subgraph "Douyin Skill"
        DYLogic["Product Link Integration"]
        DYNote["Image-text (Note) Support"]
    end

    subgraph "Kuaishou Skill"
        KSLogic["Ant Design DatePicker Interaction"]
        KSNote["Max 35 images"]
    end

    Direction --> BiliLogic
    Direction --> DYLogic
    Direction --> KSLogic
```

### Bilibili Integration (biliup)
For Bilibili, the agent is informed that the system automatically manages the `biliup` binary via `runtime.py` `[docs/update.md:124-124]()`. However, agents are specifically restricted from running the `login` command in non-interactive environments, as it requires a physical terminal to render the QR code correctly `[skills/bilibili-upload/references/cli-contract.md:21-24]()`.

### Browser Platforms (Douyin, Kuaishou, XHS)
For platforms relying on browser automation, agents are instructed to use `patchright` and are given guidance on `--headless` vs `--headed` modes to bypass bot detection or allow user intervention `[docs/update.md:82-82]()`, `[skills/douyin-upload/references/cli-contract.md:48-48]()`.

**Sources:** `docs/update.md:118-126`(), `skills/bilibili-upload/references/cli-contract.md:61-67`(), `skills/douyin-upload/references/cli-contract.md:92-110`()

---

# Page: System Architecture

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

# Page: Core Utilities and Shared Infrastructure

# Core Utilities and Shared Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/__init__.py](examples/__init__.py)
- [media/xhs_error_cookie.png](media/xhs_error_cookie.png)
- [pyproject.toml](pyproject.toml)
- [uploader/base_video.py](uploader/base_video.py)
- [uploader/hupu_uploader/__init__.py](uploader/hupu_uploader/__init__.py)
- [uploader/hupu_uploader/main.py](uploader/hupu_uploader/main.py)
- [utils/__init__.py](utils/__init__.py)
- [utils/base_social_media.py](utils/base_social_media.py)
- [utils/files_times.py](utils/files_times.py)
- [utils/log.py](utils/log.py)
- [utils/stealth.min.js](utils/stealth.min.js)
- [uv.lock](uv.lock)
- [videos/demo.mp4](videos/demo.mp4)
- [videos/demo.txt](videos/demo.txt)

</details>



The Social Auto Upload system includes several utility modules that provide essential functionality to support the platform-specific uploaders. These modules handle common tasks such as logging, file operations, network communication, platform identification, and bot detection evasion. This infrastructure ensures consistency across the three-tier architecture, supporting both the legacy web backend and the CLI-first design.

## Overview of Utility Modules

The utility modules serve as a foundation for the entire system, providing reusable functionality shared across platform uploaders, the `sau_cli` interface, and the Flask backend.

**Utility Module Organization**

```mermaid
graph TB
    subgraph "utils/"
        FT["files_times.py"]
        LOG["log.py"]
        NET["network.py"]
        BSM["base_social_media.py"]
        STEALTH["stealth.min.js"]
        CONST["constant.py"]
    end
    
    subgraph "uploader/*"
        BASE["BaseVideoUploader"]
        DY["douyin_uploader"]
        TC["tencent_uploader"]
        TK["tk_uploader"]
        XHS["xiaohongshu_uploader"]
        KS["ks_uploader"]
        BJH["baijiahao_uploader"]
        HP["hupu_uploader"]
    end
    
    subgraph "Interface"
        CLI["sau_cli.py"]
        BE["sau_backend.py"]
    end
    
    FT --> DY
    FT --> TC
    FT --> TK
    FT --> XHS
    FT --> HP
    
    LOG --> DY
    LOG --> TC
    LOG --> CLI
    
    BSM --> CLI
    STEALTH --> BSM
    
    BASE --> DY
    BASE --> TC
    BASE --> HP
```
Sources: [utils/base_social_media.py:1-24](), [utils/log.py:1-63](), [utils/files_times.py:1-83](), [uploader/hupu_uploader/main.py:28-29]()

**Core Utility Functions by Module**

| Module | Key Entities | Primary Purpose |
|--------|--------------|-----------------|
| `files_times.py` | `generate_schedule_time_next_day()`, `get_title_and_hashtags()` | Scheduling and metadata extraction |
| `log.py` | `create_logger()`, platform-specific loggers | Structured logging per platform |
| `base_social_media.py` | `get_supported_social_media()`, `set_init_script()` | Platform constants and browser stealth |
| `stealth.min.js` | Bot detection evasion script | Masking automation fingerprints |
| `base_video.py` | `BaseVideoUploader` | Abstract base class for uploaders |

Sources: [utils/base_social_media.py:6-21](), [utils/log.py:32-44](), [utils/files_times.py:15-41]()

## Base Social Media and Stealth

The `base_social_media.py` module defines platform constants and provides utility functions for browser automation and CLI integration. It integrates the `stealth.min.js` script to bypass platform-side bot detection.

### Platform Constants and CLI Actions
The module defines string constants for supported platforms and actions used by the `sau_cli` dispatcher.

| Constant | Value |
|----------|-------|
| `SOCIAL_MEDIA_DOUYIN` | "douyin" |
| `SOCIAL_MEDIA_TENCENT` | "tencent" |
| `SOCIAL_MEDIA_TIKTOK` | "tiktok" |
| `SOCIAL_MEDIA_BILIBILI` | "bilibili" |
| `SOCIAL_MEDIA_KUAISHOU` | "kuaishou" |

Sources: [utils/base_social_media.py:6-10]()

### Bot Detection Evasion
The `set_init_script` function is critical for browser-based uploaders. It injects `utils/stealth.min.js` into the Playwright `BrowserContext` [utils/base_social_media.py:21-24]().

**Stealth Implementation Detail:**
- **File**: `utils/stealth.min.js` [utils/stealth.min.js:1-7]()
- **Mechanism**: Overrides `navigator.webdriver`, patches `Function.prototype.toString` to hide proxy wrappers, and sanitizes error stacks [utils/stealth.min.js:7-7]().
- **Hupu Specifics**: The Hupu uploader also uses a localized `_STEALTH_SCRIPT` to set `navigator.webdriver` to `undefined` [uploader/hupu_uploader/main.py:43-46]().

## Logging System

The `log.py` module implements a comprehensive logging system using `loguru`. It provides platform-specific loggers that route messages to individual files in the `logs/` directory.

**Logging Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entities (utils/log.py)"
        CL["create_logger()"]
        DY_L["douyin_logger"]
        TC_L["tencent_logger"]
        XH_L["xhs_logger"]
        HP_L["hupu_logger"]
    end
    
    subgraph "File System Space"
        DY_F["logs/douyin.log"]
        TC_F["logs/tencent.log"]
        XH_F["logs/xhs.log"]
        HP_F["logs/hupu.log"]
    end
    
    DY_L --> DY_F
    TC_L --> TC_F
    XH_L --> XH_F
    HP_L --> HP_F
```
Sources: [utils/log.py:52-63]()

### Key Components
- **`log_formatter`**: Customizes output with specific hex colors for levels (e.g., SUCCESS: `#3dd08d`, ERROR: `#ae2c2c`) [utils/log.py:14-29]().
- **`create_logger`**: Configures rotation at 10 MB and retention for 10 days [utils/log.py:32-43]().
- **Encoding**: Reconfigures `sys.stdout` and `sys.stderr` to `utf-8` to handle international characters in platform responses [utils/log.py:8-11]().

## File and Time Utilities

The `files_times.py` module handles the transformation of local file data into platform-ready metadata and scheduling objects.

### Metadata Extraction
The `get_title_and_hashtags(filename)` function implements a convention where a `.mp4` file has a corresponding `.txt` file containing metadata [utils/files_times.py:15-38]().

**Metadata Parsing Logic:**
1. Replaces `.mp4` extension with `.txt` [utils/files_times.py:27]().
2. Reads the first line as the `title` [utils/files_times.py:35]().
3. Reads the second line, removes `#` characters, and splits by spaces to form the `hashtags` list [utils/files_times.py:36]().

### Advanced Scheduling
The `generate_schedule_time_next_day` function automates the distribution of video uploads to avoid platform spam detection [utils/files_times.py:41-83]().

**Scheduling Parameters:**
- `daily_times`: Defaults to `[6, 11, 14, 16, 22]` (hours) if not provided [utils/files_times.py:60]().
- `start_days`: Allows offsetting the entire schedule by a fixed number of days [utils/files_times.py:70]().
- `timestamps`: Option to return Unix integers instead of Python `datetime` objects [utils/files_times.py:81-82]().

## Shared Infrastructure Integration

The `BaseVideoUploader` (defined in `uploader/base_video.py`) serves as the template for all platform-specific classes like `HuPuVideo` [uploader/hupu_uploader/main.py:28]().

**System Data Flow**

```mermaid
flowchart TD
    subgraph "Input Layer"
        V["video.mp4"]
        T["video.txt"]
    end
    
    subgraph "Processing (utils/files_times.py)"
        GTH["get_title_and_hashtags()"]
        GST["generate_schedule_time_next_day()"]
    end
    
    subgraph "Uploader Core"
        BV["BaseVideoUploader"]
        LC["create_logger()"]
    end
    
    subgraph "Browser Automation"
        SIS["set_init_script()"]
        ST["stealth.min.js"]
    end
    
    V & T --> GTH
    GTH --> BV
    GST --> BV
    LC --> BV
    SIS --> BV
    ST --> SIS
```
Sources: [utils/files_times.py:9-12](), [utils/base_social_media.py:21-24](), [uploader/hupu_uploader/main.py:108-124]()

### Account and Path Resolution
Common logic for resolving account files is shared across newer uploaders. For example, `_resolve_account_file` in the Hupu uploader ensures that relative cookie paths are correctly mapped to the `BASE_DIR/cookies/` directory [uploader/hupu_uploader/main.py:80-86]().

### Launch Configuration
Standardized browser launch arguments are used to evade detection, specifically `--disable-blink-features=AutomationControlled` [uploader/hupu_uploader/main.py:70-77]().

Sources: [uploader/hupu_uploader/main.py:70-86](), [utils/base_social_media.py:1-24]()

---

# Page: QR Code and Login Utilities

# QR Code and Login Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_alipay_cookie.py](examples/get_alipay_cookie.py)
- [examples/test_alipay_upload.py](examples/test_alipay_upload.py)
- [myUtils/login.py](myUtils/login.py)
- [uploader/alipay_uploader/__init__.py](uploader/alipay_uploader/__init__.py)
- [uploader/alipay_uploader/main.py](uploader/alipay_uploader/main.py)
- [uploader/ks_uploader/main.py](uploader/ks_uploader/main.py)
- [utils/browser_hook.py](utils/browser_hook.py)
- [utils/login_qrcode.py](utils/login_qrcode.py)

</details>



The `social-auto-upload` system provides a centralized infrastructure for handling QR-code-based authentication across various social media platforms. Since many platforms (e.g., Kuaishou, Alipay, Douyin) utilize QR codes for secure login, this utility module ensures a consistent experience whether the user is interacting via a terminal CLI or a remote backend.

## Shared QR Code Infrastructure

The core logic resides in `utils/login_qrcode.py`, which provides functions for generating paths, saving images from data URLs, decoding content for terminal display, and cleaning up temporary files.

### Key Functions

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `build_login_qrcode_path` | Generates a unique filename for a login QR code. | Uses the account filename and a current timestamp (`%Y%m%d_%H%M%S`) [utils/login_qrcode.py:12-15](). |
| `save_data_url_image` | Decodes a Base64 `data:image/` URL and saves it to disk. | Validates the header and uses `base64.b64decode` to write bytes [utils/login_qrcode.py:18-28](). |
| `decode_qrcode_from_path` | Reads a QR code image file and extracts its text content. | Uses `cv2.QRCodeDetector`. It employs `numpy.fromfile` for Windows compatibility with Chinese paths [utils/login_qrcode.py:38-54](). |
| `print_terminal_qrcode` | Renders a QR code directly in the terminal. | Uses `segno` for UTF-8 rendering; falls back to `_print_ascii_qrcode` if the terminal lacks Unicode support [utils/login_qrcode.py:70-89](). |
| `remove_qrcode_file` | Deletes the temporary QR image file. | Checks for existence before calling `path.unlink()` [utils/login_qrcode.py:31-35](). |

**Sources:** [utils/login_qrcode.py:1-89]()

## Data Flow: Browser to Terminal

The system follows a specific sequence to bridge the gap between a headless browser session and the user's terminal.

### Authentication Data Flow
This diagram illustrates how a QR code is extracted from a platform's login page and presented to the user.

```mermaid
graph TD
    subgraph "Browser Space (Patchright/Playwright)"
        A["Page.goto(LOGIN_URL)"] --> B["Locator.get_attribute('src')"]
        B --> C["QR Data URL / Canvas Screenshot"]
    end

    subgraph "Logic Space (utils/login_qrcode.py)"
        C --> D["save_data_url_image()"]
        D --> E["build_login_qrcode_path()"]
        E --> F["decode_qrcode_from_path()"]
    end

    subgraph "Output Space (User Interface)"
        F --> G["print_terminal_qrcode()"]
        G --> H["Terminal UTF-8/ASCII Display"]
        E --> I["Disk: .png file"]
    end
```
**Sources:** [utils/login_qrcode.py:12-89](), [uploader/ks_uploader/main.py:166-186]()

## Platform Implementation Examples

Different platforms implement the login flow by calling these utilities within their respective `main.py` modules.

### Kuaishou (KS) Implementation
The Kuaishou uploader uses `_save_ks_qrcode` to orchestrate the extraction and display process.

*   **Extraction**: It locates the image element `img[alt="qrcode"]` and retrieves the `src` attribute [uploader/ks_uploader/main.py:144-163]().
*   **Processing**: It calls `save_data_url_image` and `decode_qrcode_from_path` to prepare the data [uploader/ks_uploader/main.py:168-175]().
*   **Display**: It uses `_print_ks_qrcode` (a wrapper for `print_terminal_qrcode`) to output to the console [uploader/ks_uploader/main.py:95-103]().

### Alipay Implementation
Alipay requires a different approach because its login interface is often inside an `iframe`.

*   **Extraction**: The system targets `iframe[title="login"]` and takes a `screenshot` of the `canvas` element rather than a data URL [uploader/alipay_uploader/main.py:90-122]().
*   **Cleanup**: It proactively calls `remove_qrcode_file` to delete previous attempts [uploader/alipay_uploader/main.py:125-127]().

**Sources:** [uploader/ks_uploader/main.py:95-186](), [uploader/alipay_uploader/main.py:88-134]()

## Code Entity Mapping

The following diagram maps the high-level login concepts to specific functions and classes in the codebase.

```mermaid
classDiagram
    class LoginUtilities {
        <<utils/login_qrcode.py>>
        +build_login_qrcode_path(account_file)
        +save_data_url_image(data_url, output_path)
        +decode_qrcode_from_path(qrcode_path)
        +print_terminal_qrcode(content, path, app_name)
    }

    class KuaishouUploader {
        <<uploader/ks_uploader/main.py>>
        +_extract_ks_qrcode_src(page)
        +_save_ks_qrcode(page, account_file)
        +_print_ks_qrcode(content, path)
    }

    class AlipayUploader {
        <<uploader/alipay_uploader/main.py>>
        +_capture_alipay_qr(page, account_file)
        +alipay_cookie_gen(account_file)
    }

    KuaishouUploader ..> LoginUtilities : uses
    AlipayUploader ..> LoginUtilities : uses
```
**Sources:** [utils/login_qrcode.py:1-89](), [uploader/ks_uploader/main.py:18-22](), [uploader/alipay_uploader/main.py:18-21]()

## Error Handling and Compatibility

*   **Terminal Encoding**: `print_terminal_qrcode` attempts to reconfigure `sys.stdout` to `utf-8` [utils/login_qrcode.py:81-82](). If a `UnicodeEncodeError` occurs (common in older Windows CMD), it falls back to a manual ASCII block drawing method `_print_ascii_qrcode` [utils/login_qrcode.py:84-86]().
*   **Path Stability**: `decode_qrcode_from_path` uses `np.fromfile` to read the image buffer before decoding with `cv2.imdecode`. This bypasses `cv2.imread` limitations regarding non-ASCII characters in file paths on Windows [utils/login_qrcode.py:39-44]().
*   **Cleanup**: Platform uploaders are responsible for tracking the `previous_qrcode_path` and calling `remove_qrcode_file` to prevent the `cookies/` directory from being cluttered with expired QR images [uploader/ks_uploader/main.py:170-172]().

**Sources:** [utils/login_qrcode.py:31-89](), [uploader/ks_uploader/main.py:170-172]()

---

# Page: Backend API (sau_backend.py)

# Backend API (sau_backend.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [__init__.py](__init__.py)
- [db/createTable.py](db/createTable.py)
- [myUtils/auth.py](myUtils/auth.py)
- [myUtils/postVideo.py](myUtils/postVideo.py)
- [sau_backend.py](sau_backend.py)
- [sau_frontend/src/views/PublishCenter.vue](sau_frontend/src/views/PublishCenter.vue)

</details>



## Purpose and Scope

The `sau_backend.py` module implements the Flask-based REST API server that serves as the central orchestration layer for the social-auto-upload system. It operates on port 5409 and provides endpoints for file management, account authentication, cookie validation, and video publishing dispatch. The backend manages persistent storage (SQLite database and filesystem), coordinates asynchronous authentication flows via Server-Sent Events (SSE), and routes video publishing requests to platform-specific uploaders.

For information about the frontend application that consumes these APIs, see [Frontend Application](). For details on individual platform uploaders that execute the actual uploads, see [Platform Uploaders]().

**Sources:** [sau_backend.py:1-671]()

---

## API Endpoints Overview

The Flask application exposes REST endpoints organized into functional categories:

| Category | Endpoint | Method | Purpose |
|----------|----------|--------|---------|
| **Static Assets** | `/` | GET | Serve frontend `index.html` [sau_backend.py:44-46]() |
| | `/assets/<filename>` | GET | Serve frontend static assets [sau_backend.py:30-32]() |
| | `/favicon.ico`, `/vite.svg` | GET | Serve icons [sau_backend.py:35-41]() |
| **File Management** | `/upload` | POST | Upload video without database record [sau_backend.py:48-74]() |
| | `/uploadSave` | POST | Upload video with database record [sau_backend.py:95-157]() |
| | `/getFiles` | GET | List all video files with metadata [sau_backend.py:159-196]() |
| | `/getFile` | GET | Download specific video file [sau_backend.py:76-92]() |
| | `/deleteFile` | GET | Delete video file and database record [sau_backend.py:255-315]() |
| **Account Management** | `/getAccounts` | GET | Retrieve all accounts without validation [sau_backend.py:199-221]() |
| | `/getValidAccounts` | GET | Retrieve accounts with async validation [sau_backend.py:224-253]() |
| | `/deleteAccount` | GET | Delete account record [sau_backend.py:317-355]() |
| | `/updateUserinfo` | POST | Update account type and username [sau_backend.py:431-466]() |
| **Cookie Management** | `/uploadCookie` | POST | Upload cookie JSON file for account [sau_backend.py:514-586]() |
| | `/downloadCookie` | GET | Download cookie JSON file [sau_backend.py:589-632]() |
| **Authentication** | `/login` | GET | SSE endpoint for QR code authentication [sau_backend.py:357-382]() |
| **Video Publishing** | `/postVideo` | POST | Publish videos to single platform [sau_backend.py:383-429]() |
| | `/postVideoBatch` | POST | Publish videos to multiple platforms [sau_backend.py:468-512]() |

**Sources:** [sau_backend.py:17-671]()

---

## API Endpoint Architecture

This diagram bridges the REST interface to the underlying Python implementation entities.

```mermaid
graph TB
    subgraph "Flask Application - sau_backend.py"
        App["Flask app<br/>Port 5409"]
        CORS["CORS(app)"]
        MaxSize["MAX_CONTENT_LENGTH<br/>160 MB"]
    end
    
    subgraph "Static Asset Endpoints"
        Index["index() -> '/'"]
        Assets["custom_static() -> '/assets/&lt;filename&gt;'"]
    end
    
    subgraph "File Management Endpoints"
        Upload["upload_file() -> '/upload'"]
        UploadSave["upload_save() -> '/uploadSave'"]
        GetFiles["get_all_files() -> '/getFiles'"]
        DeleteFile["delete_file() -> '/deleteFile'"]
    end
    
    subgraph "Account Management Endpoints"
        GetAccounts["getAccounts() -> '/getAccounts'"]
        GetValidAccounts["getValidAccounts() -> '/getValidAccounts'"]
        DeleteAccount["delete_account() -> '/deleteAccount'"]
    end
    
    subgraph "Authentication & Publishing"
        Login["login() -> '/login' (SSE)"]
        PostVideo["post_video_info() -> '/postVideo'"]
        PostBatch["post_video_batch() -> '/postVideoBatch'"]
    end
    
    App --> Index
    App --> Assets
    App --> Upload
    App --> UploadSave
    App --> GetFiles
    App --> DeleteFile
    App --> GetAccounts
    App --> GetValidAccounts
    App --> DeleteAccount
    App --> Login
    App --> PostVideo
    App --> PostBatch
```

**Sources:** [sau_backend.py:18-512](), [sau_backend.py:21-24]()

---

## Data Persistence Layer

### Database Schema

The backend uses a SQLite database at `BASE_DIR/db/database.db` initialized by `db/createTable.py`.

#### user_info Table
Stores account credentials and validation status.
*   `type`: Platform code (1=XHS, 2=Tencent, 3=Douyin, 4=Kuaishou). [db/createTable.py:20]()
*   `filePath`: UUID-based cookie filename in `cookiesFile/`. [db/createTable.py:21]()
*   `status`: Cookie validity (0=invalid, 1=valid). [db/createTable.py:23]()

#### file_records Table
Stores video metadata with UUID-based file references.
*   `filename`: Original name. [db/createTable.py:30]()
*   `filesize`: Size in MB. [db/createTable.py:31]()
*   `file_path`: Stored as `{uuid}_{filename}`. [db/createTable.py:34]()

**Sources:** [db/createTable.py:18-36](), [sau_backend.py:133-139]()

### File Storage Structure

```mermaid
graph TB
    subgraph "Storage Hierarchy"
        BaseDir["BASE_DIR"]
        
        subgraph "Database"
            DbFile["db/database.db"]
        end
        
        subgraph "Videos"
            VideoDir["videoFile/"]
            VFile["{uuid}_{filename}"]
        end
        
        subgraph "Cookies"
            CookieDir["cookiesFile/"]
            CFile["{uuid}.json"]
        end
    end
    
    BaseDir --> DbFile
    BaseDir --> VideoDir
    BaseDir --> CookieDir
    
    DbFile -- "references file_path" --> VFile
    DbFile -- "references filePath" --> CFile
```

**Sources:** [sau_backend.py:70-71](), [sau_backend.py:128-138](), [sau_backend.py:566-577]()

---

## File Management APIs

### Upload Endpoints

#### upload_file (POST /upload)
Temporary file upload. Generates a `uuid.uuid1()` to prefix the filename. [sau_backend.py:65-72]()

#### upload_save (POST /uploadSave)
Persistent upload. Saves the file and inserts a record into `file_records`. It calculates `filesize` using `os.path.getsize` and rounds to 2 decimals. [sau_backend.py:133-140]()

### Retrieval and Deletion

#### get_all_files (GET /getFiles)
Returns all records from `file_records`. It manually extracts the `uuid` from the `file_path` by splitting on the first underscore. [sau_backend.py:175-181]()

#### delete_file (GET /deleteFile)
Performs an atomic deletion:
1. Locates the file via database ID. [sau_backend.py:265-275]()
2. Removes the physical file from `videoFile/` using `os.remove`. [sau_backend.py:284-288]()
3. Deletes the database row. [sau_backend.py:291-294]()

**Sources:** [sau_backend.py:48-196](), [sau_backend.py:255-315]()

---

## Account Management and Authentication

### Account Validation Flow
The `getValidAccounts` endpoint iterates through all accounts and calls `check_cookie` from `myUtils/auth.py`. [sau_backend.py:239-245]()

*   **check_cookie(type, file_path)**: Routes to platform-specific auth functions like `cookie_auth_douyin`. [myUtils/auth.py:105-121]()
*   **Auth Strategy**: Uses Playwright to navigate to creator upload pages and checks for the presence of "Login" elements or URL redirects. [myUtils/auth.py:15-102]()

### SSE Login Flow
The `/login` endpoint creates a `Queue` and starts a background daemon thread `run_async_function`. [sau_backend.py:372-378]()

1.  **Thread Execution**: Calls platform generators (e.g., `douyin_cookie_gen`). [sau_backend.py:635-657]()
2.  **SSE Streaming**: `sse_stream` polls the queue and yields `data: {msg}\n\n`. [sau_backend.py:659-667]()
3.  **Completion**: Once the browser session is captured, the generator saves the JSON to `cookiesFile/` and updates the DB. [sau_backend.py:635-657]()

**Sources:** [sau_backend.py:357-382](), [sau_backend.py:635-667](), [myUtils/auth.py:105-121]()

---

## Video Publishing Orchestration

### Posting Logic
The `post_video_info` endpoint maps the `type` parameter to functions in `myUtils/postVideo.py`. [sau_backend.py:409-421]()

| Platform | Function | Request Data Used |
|----------|----------|-------------------|
| Xiaohongshu | `post_video_xhs` | title, files, tags, account_file, timer params [myUtils/postVideo.py:71]() |
| Tencent | `post_video_tencent` | includes `category` and `is_draft` [myUtils/postVideo.py:13]() |
| Douyin | `post_video_DouYin` | includes `thumbnail_path`, `productLink`, `productTitle` [myUtils/postVideo.py:32]() |
| Kuaishou | `post_video_ks` | title, files, tags, account_file, timer params [myUtils/postVideo.py:53]() |

### Task Scheduling
Scheduling is handled within `myUtils/postVideo.py` using `generate_schedule_time_next_day`. [myUtils/postVideo.py:18](), [myUtils/postVideo.py:39]()
If `enableTimer` is true, it calculates a list of `publish_datetimes` based on `videos_per_day` and `daily_times`. [myUtils/postVideo.py:17-20]()

**Sources:** [sau_backend.py:383-429](), [myUtils/postVideo.py:1-92]()

---

## Static Asset Serving

The backend serves the built Vue.js frontend for production deployment. The `Dockerfile` handles the build and placement of these assets.

```mermaid
graph LR
    subgraph "Production Deployment"
        Docker["Dockerfile"]
        Build["npm run build"]
        Dist["/app/dist/"]
    end
    
    subgraph "Flask Static Routes"
        Index["index() -> index.html"]
        Assets["custom_static() -> /assets/"]
    end
    
    Docker -- "copies dist to" --> Dist
    Dist -- "served by" --> Index
    Dist -- "served by" --> Assets
```

**Sources:** [sau_backend.py:26-46](), [Dockerfile:52-54]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sau_frontend/src/App.vue](sau_frontend/src/App.vue)
- [sau_frontend/src/api/index.js](sau_frontend/src/api/index.js)
- [sau_frontend/src/api/user.js](sau_frontend/src/api/user.js)
- [sau_frontend/src/assets/vue.svg](sau_frontend/src/assets/vue.svg)
- [sau_frontend/src/main.js](sau_frontend/src/main.js)
- [sau_frontend/src/router/index.js](sau_frontend/src/router/index.js)
- [sau_frontend/src/stores/account.js](sau_frontend/src/stores/account.js)
- [sau_frontend/src/stores/app.js](sau_frontend/src/stores/app.js)
- [sau_frontend/src/stores/index.js](sau_frontend/src/stores/index.js)
- [sau_frontend/src/stores/user.js](sau_frontend/src/stores/user.js)
- [sau_frontend/src/views/About.vue](sau_frontend/src/views/About.vue)
- [sau_frontend/src/views/Dashboard.vue](sau_frontend/src/views/Dashboard.vue)

</details>



## Purpose and Scope

This document provides a technical overview of the Vue.js 3 frontend application for the social-auto-upload system. The frontend is a single-page application (SPA) that provides a web-based interface for managing video uploads to multiple social media platforms, handling account authentication, and organizing video materials.

For information about the backend API that this frontend communicates with, see [Backend API (sau_backend.py)](#3). For details on specific views, see [PublishCenter View](#4.1), [AccountManagement View](#4.2), and [MaterialManagement View](#4.3). For build configuration details, see [Frontend Build Configuration](#4.4).

**Sources**: [sau_frontend/src/views/PublishCenter.vue:1-50](), [sau_frontend/src/views/AccountManagement.vue:1-50](), [sau_frontend/src/views/MaterialManagement.vue:1-50]()

---

## Architecture Overview

The frontend application follows a modern Vue.js 3 architecture with clear separation of concerns across presentation, state management, and data access layers. It uses `Element Plus` as the UI component library [sau_frontend/src/main.js:5-7]().

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.js<br/>App Initialization"]
    end
    
    subgraph "Routing Layer"
        Router["router/index.js<br/>Vue Router"]
    end
    
    subgraph "View Components"
        Dashboard["Dashboard.vue<br/>Stats & Quick Actions"]
        PC["PublishCenter.vue<br/>Multi-tab Publishing"]
        AM["AccountManagement.vue<br/>Account CRUD + SSE Auth"]
        MM["MaterialManagement.vue<br/>Material Library"]
        About["About.vue<br/>Info Page"]
    end
    
    subgraph "State Management - Pinia"
        AccountStore["accountStore<br/>• accounts: Array<br/>• setAccounts()<br/>• updateAccount()"]
        AppStore["appStore<br/>• materials: Array<br/>• isAccountRefreshing: Boolean<br/>• setMaterials()"]
        UserStore["userStore<br/>• userInfo: Object<br/>• isLoggedIn: Boolean"]
    end
    
    subgraph "API Layer"
        AccountAPI["api/account.js<br/>accountApi object"]
        MaterialAPI["api/material.js<br/>materialApi object"]
        UserAPI["api/user.js<br/>userApi object"]
    end
    
    subgraph "HTTP Client"
        Request["utils/request.js<br/>http object<br/>Axios wrapper"]
    end
    
    Main --> Router
    Router --> Dashboard
    Router --> PC
    Router --> AM
    Router --> MM
    Router --> About
    
    Dashboard --> AccountStore
    Dashboard --> AppStore
    
    PC --> AccountStore
    PC --> AppStore
    PC --> MaterialAPI
    
    AM --> AccountStore
    AM --> AppStore
    AM --> AccountAPI
    
    MM --> AppStore
    MM --> MaterialAPI
    
    AccountAPI --> Request
    MaterialAPI --> Request
    UserAPI --> Request
```

**Sources**: [sau_frontend/src/main.js:1-20](), [sau_frontend/src/router/index.js:1-39](), [sau_frontend/src/stores/index.js:1-9](), [sau_frontend/src/api/index.js:1-9]()

---

## View Components

### Component Hierarchy and Responsibilities

The application consists of five main view components [sau_frontend/src/router/index.js:8-34]():

| Component | File | Primary Responsibility | Key Features |
|-----------|------|----------------------|--------------|
| Dashboard | `sau_frontend/src/views/Dashboard.vue` | System status overview | Account/Material stats, quick action cards |
| PublishCenter | `sau_frontend/src/views/PublishCenter.vue` | Video publishing workflow | Multi-tab interface, batch publishing, scheduling |
| AccountManagement | `sau_frontend/src/views/AccountManagement.vue` | Account lifecycle management | SSE-based QR login, cookie upload/download |
| MaterialManagement | `sau_frontend/src/views/MaterialManagement.vue` | Video material library | Upload progress tracking, preview, search |
| About | `sau_frontend/src/views/About.vue` | System information | Tech stack and supported platform listing |

**Sources**: [sau_frontend/src/router/index.js:1-39](), [sau_frontend/src/views/Dashboard.vue:1-125](), [sau_frontend/src/views/About.vue:1-53]()

### Dashboard Component Structure

The `Dashboard.vue` component provides a high-level summary of the system state, calculating statistics reactively from the Pinia stores [sau_frontend/src/views/Dashboard.vue:179-215]().

- **Account Statistics**: Calculates total, normal, and abnormal accounts based on `accountStore.accounts` [sau_frontend/src/views/Dashboard.vue:179-188]().
- **Platform Statistics**: Breaks down account counts by platform (Kuaishou, Douyin, etc.) [sau_frontend/src/views/Dashboard.vue:191-201]().
- **Recent Materials**: Displays the latest uploaded files from `appStore.materials` [sau_frontend/src/views/Dashboard.vue:128-156]().

**Sources**: [sau_frontend/src/views/Dashboard.vue:179-215]()

### PublishCenter, AccountManagement, and MaterialManagement
These core views handle the primary business logic of the application. 
- For details on the publishing workflow, see [PublishCenter View](#4.1).
- For details on account authentication and SSE, see [AccountManagement View](#4.2).
- For details on material handling and upload speed calculation, see [MaterialManagement View](#4.3).

---

## State Management with Pinia

The application uses Pinia for centralized state management, organized into three functional stores [sau_frontend/src/stores/index.js:1-9]().

### Account Store (`useAccountStore`)
Manages the global list of social media accounts and handles platform type mapping [sau_frontend/src/stores/account.js:4-62]().
- **State**: `accounts` array [sau_frontend/src/stores/account.js:6]().
- **Mapping**: `platformTypes` (1: 小红书, 2: 视频号, 3: 抖音, 4: 快手) [sau_frontend/src/stores/account.js:9-14]().
- **Actions**: `setAccounts`, `addAccount`, `updateAccount`, `deleteAccount` [sau_frontend/src/stores/account.js:17-47]().

### App Store (`useAppStore`)
Manages application-wide UI states and the material library [sau_frontend/src/stores/app.js:4-68]().
- **UI State**: `isFirstTimeAccountManagement`, `isAccountRefreshing` [sau_frontend/src/stores/app.js:6-12]().
- **Material State**: `materials` array [sau_frontend/src/stores/app.js:15]().
- **Actions**: `setMaterials`, `addMaterial`, `removeMaterial` [sau_frontend/src/stores/app.js:34-49]().

### User Store (`useUserStore`)
Reserved for future user authentication features [sau_frontend/src/stores/user.js:4-31]().

**Sources**: [sau_frontend/src/stores/account.js:1-62](), [sau_frontend/src/stores/app.js:1-68](), [sau_frontend/src/stores/user.js:1-31]()

---

## API Communication Layer

The API layer provides a clean abstraction over HTTP communication with the backend, using a unified export strategy in `api/index.js` [sau_frontend/src/api/index.js:1-9]().

### API Module Structure

| Module | File | Methods |
|-----------|------|---------|
| `accountApi` | `sau_frontend/src/api/account.js` | `getValidAccounts`, `getAccounts`, `addAccount`, `updateAccount`, `deleteAccount` |
| `materialApi` | `sau_frontend/src/api/material.js` | `getAllMaterials`, `uploadMaterial`, `deleteMaterial`, `getMaterialPreviewUrl` |
| `userApi` | `sau_frontend/src/api/user.js` | Reserved for user-specific operations |

**Sources**: [sau_frontend/src/api/account.js:1-29](), [sau_frontend/src/api/material.js:1-30](), [sau_frontend/src/api/user.js:1-5]()

### HTTP Client Implementation
The `utils/request.js` module provides an Axios wrapper with interceptors to handle the application's specific response format and authorization headers. For more details, see the [Backend API (sau_backend.py)](#3).

---

## Navigation and Layout

The application layout is defined in `App.vue`, using a sidebar-based navigation structure [sau_frontend/src/App.vue:1-58]().

### Sidebar Structure
The sidebar utilizes `el-menu` with the `router` property enabled to sync with Vue Router [sau_frontend/src/App.vue:10-39]().

- **Home (`/`)**: Navigates to `Dashboard.vue` [sau_frontend/src/App.vue:19-22]().
- **Account Management (`/account-management`)**: Navigates to `AccountManagement.vue` [sau_frontend/src/App.vue:23-26]().
- **Material Management (`/material-management`)**: Navigates to `MaterialManagement.vue` [sau_frontend/src/App.vue:27-30]().
- **Publish Center (`/publish-center`)**: Navigates to `PublishCenter.vue` [sau_frontend/src/App.vue:31-34]().

**Sources**: [sau_frontend/src/App.vue:1-58](), [sau_frontend/src/router/index.js:8-34]()

---

## Build Configuration and Environment

The frontend uses **Vite** for fast development and optimized production builds.

- **Development Proxy**: Configured in `vite.config.js` to route `/api` requests to the Flask backend at `http://localhost:5409` [sau_frontend/vite.config.js:17-23]().
- **Path Aliasing**: Uses `@` as an alias for the `src` directory [sau_frontend/vite.config.js:9-11]().
- **Environment Variables**: Managed via `.env.development` and `.env.production` files to toggle base URLs and mock modes [sau_frontend/.env.development:1-11](), [sau_frontend/.env.production:1-8]().

For detailed build and deployment steps, see [Frontend Build Configuration](#4.4).

**Sources**: [sau_frontend/vite.config.js:1-45](), [sau_frontend/.env.development:1-11](), [sau_frontend/.env.production:1-8]()

---

# Page: PublishCenter View

# PublishCenter View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [myUtils/postVideo.py](myUtils/postVideo.py)
- [sau_backend.py](sau_backend.py)
- [sau_frontend/src/views/PublishCenter.vue](sau_frontend/src/views/PublishCenter.vue)

</details>



## Purpose and Scope

The PublishCenter View is the primary video publishing interface in the social-auto-upload system. It provides a multi-tab workspace for configuring and publishing videos to multiple social media platforms (Douyin, Kuaishou, Tencent Video, Xiaohongshu) with support for batch operations, scheduled publishing, and flexible content management.

This document covers the frontend component implementation, state management, and API integration. For backend video posting orchestration, see [Backend API (sau_backend.py)](). For platform-specific upload implementations, see [Platform Uploaders]().

**Sources:** [sau_frontend/src/views/PublishCenter.vue:1-1398]()

---

## Component Architecture

The PublishCenter component is a Vue 3 composition API component that manages complex state through reactive data structures and integrates with Pinia stores for shared state.

### Core Dependencies and Setup

```
Component: PublishCenter.vue
├── State Management
│   ├── Pinia: accountStore (account data)
│   ├── Pinia: appStore (materials data)
│   └── Local reactive state (tabs, dialogs)
├── API Integration
│   ├── materialApi (material library operations)
│   └── Direct fetch to /postVideo endpoint
└── UI Framework
    └── Element Plus components
```

**Sources:** [sau_frontend/src/views/PublishCenter.vue:505-520]()

### State Management Architecture

```mermaid
graph TB
    subgraph "PublishCenter Component"
        Tabs["tabs: reactive(Array)<br/>Tab configurations"]
        ActiveTab["activeTab: ref<br/>Current tab name"]
        UploadState["Upload State<br/>uploadOptionsVisible<br/>localUploadVisible<br/>materialLibraryVisible"]
        DialogState["Dialog State<br/>accountDialogVisible<br/>topicDialogVisible<br/>batchPublishDialogVisible"]
        PublishState["Publish State<br/>batchPublishing<br/>publishProgress<br/>publishResults"]
    end
    
    subgraph "Pinia Stores"
        AccountStore["accountStore<br/>accounts array<br/>Platform filtering"]
        AppStore["appStore<br/>materials array<br/>setMaterials()"]
    end
    
    subgraph "Backend API"
        UploadAPI["/upload<br/>File Upload"]
        PostVideoAPI["/postVideo<br/>Publish Execution"]
        MaterialAPI["materialApi<br/>getAllMaterials()"]
    end
    
    Tabs --> ActiveTab
    Tabs --> PublishState
    
    AccountStore --> Tabs
    AppStore --> MaterialLibraryVisible
    
    UploadAPI --> Tabs
    PostVideoAPI --> PublishState
    MaterialAPI --> AppStore
    
    style Tabs fill:#f9f9f9
    style PublishState fill:#f9f9f9
```

**Sources:** [sau_frontend/src/views/PublishCenter.vue:521-589](), [sau_frontend/src/views/PublishCenter.vue:509-511]()

---

## Tab Management System

Each tab represents an independent publishing configuration. The system supports dynamic tab creation, removal, and switching with persistent state per tab.

### Tab Data Model

The `defaultTabInit` object defines the structure for each publishing tab:

| Property | Type | Description |
|----------|------|-------------|
| `name` | String | Unique identifier (e.g., "tab1", "tab2") |
| `label` | String | Display name (e.g., "发布1", "发布2") |
| `fileList` | Array | File objects with path, name, url, size |
| `selectedAccounts` | Array | Account IDs for publishing |
| `selectedPlatform` | Number | Platform type (1=XHS, 2=Tencent, 3=Douyin, 4=Kuaishou) |
| `title` | String | Video title (max 100 characters) |
| `productLink` | String | Product URL (Douyin only) |
| `productTitle` | String | Product name (Douyin only) |
| `selectedTopics` | Array | Hashtags without # prefix |
| `scheduleEnabled` | Boolean | Enable scheduled publishing |
| `videosPerDay` | Number | Videos per day (1-55) |
| `dailyTimes` | Array | Time strings (e.g., ["10:00", "14:00"]) |
| `startDays` | Number | 0=tomorrow, 1=day after |
| `publishStatus` | Object | {message: String, type: String} |
| `publishing` | Boolean | Loading state for publish button |
| `isDraft` | Boolean | Draft mode (Tencent only) |

**Sources:** [sau_frontend/src/views/PublishCenter.vue:551-569]()

### Tab Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Default: Component Mount
    Default: Single Tab (tab1)
    
    Default --> MultiTab: addTab()
    MultiTab --> MultiTab: addTab()
    MultiTab --> LessTab: removeTab()
    LessTab --> Default: Last tab removal blocked
    
    MultiTab --> Publishing: confirmPublish(tab)
    Publishing --> Success: API 200
    Publishing --> Error: API error
    Success --> Cleared: Clear tab data
    Error --> MultiTab: Retry available
    Cleared --> MultiTab: Ready for next
    
    note right of Default
        tabCounter = 1
        tabs = [makeNewTab()]
        activeTab = 'tab1'
    end note
    
    note right of Publishing
        tab.publishing = true
        Disable publish button
    end note
```

**Sources:** [sau_frontend/src/views/PublishCenter.vue:617-637](), [sau_frontend/src/views/PublishCenter.vue:774-873]()

### Tab Operations

**Add Tab** (`addTab`):
- Increments `tabCounter`
- Creates deep copy via `makeNewTab()` using `structuredClone` or JSON fallback
- Generates unique name: `tab${tabCounter}`
- Activates new tab immediately

**Remove Tab** (`removeTab`):
- Finds tab by name
- Splices from array if found
- Switches to first tab if active tab was removed
- UI prevents removal if only one tab remains (line 15: `v-if="tabs.length > 1"`)

**Sources:** [sau_frontend/src/views/PublishCenter.vue:617-637](), [sau_frontend/src/views/PublishCenter.vue:571-579]()

---

## Video Upload Workflows

The system supports two distinct upload paths: local file upload and material library selection. Both workflows converge to populate the tab's `fileList` array.

### Upload Workflow Decision Tree

```mermaid
graph TB
    Start["User clicks 上传视频"]
    Start --> ShowDialog["showUploadOptions(tab)<br/>uploadOptionsVisible = true"]
    
    ShowDialog --> Choice{User Choice}
    
    Choice -->|本地上传| LocalPath["selectLocalUpload()<br/>localUploadVisible = true"]
    Choice -->|素材库| MaterialPath["selectMaterialLibrary()"]
    
    LocalPath --> ElUpload["el-upload component<br/>action: /upload<br/>auto-upload: true"]
    ElUpload --> UploadAPI["POST /upload<br/>multipart/form-data"]
    UploadAPI --> HandleSuccess["handleUploadSuccess(response, file, tab)"]
    
    MaterialPath --> CheckMaterials{materials.length > 0?}
    CheckMaterials -->|No| FetchMaterials["materialApi.getAllMaterials()<br/>appStore.setMaterials()"]
    CheckMaterials -->|Yes| ShowLibrary["materialLibraryVisible = true"]
    FetchMaterials --> ShowLibrary
    
    ShowLibrary --> UserSelect["User selects materials<br/>el-checkbox-group"]
    UserSelect --> ConfirmSelection["confirmMaterialSelection()"]
    
    HandleSuccess --> AddToFileList["tab.fileList.push(fileInfo)"]
    ConfirmSelection --> AddToFileList
    
    AddToFileList --> UpdateDisplay["tab.displayFileList = [...]<br/>Update UI"]
    UpdateDisplay --> End["File available for publishing"]
    
    style HandleSuccess fill:#f9f9f9
    style ConfirmSelection fill:#f9f9f9
```

**Sources:** [sau_frontend/src/views/PublishCenter.vue:875-910](), [sau_frontend/src/views/PublishCenter.vue:912-952]()

### File Information Structure

When files are added to `tab.fileList`, they follow this structure:

```javascript
{
  name: "video.mp4",           // Original filename
  url: "http://localhost:5409/getFiles/video.mp4",  // Preview URL
  path: "videoFile/uuid.mp4",  // Backend storage path
  size: 10485760,              // Bytes
  type: "video/mp4"            // MIME type
}
```

**Local Upload Flow:**
1. `el-upload` component auto-uploads to `/upload` endpoint [sau_frontend/src/views/PublishCenter.vue:114-135]()
2. Backend `upload_file` saves to `videoFile/` directory [sau_backend.py:48-74]()
3. `handleUploadSuccess` receives response with file path [sau_frontend/src/views/PublishCenter.vue:640-660]()
4. Constructs `fileInfo` object with `materialApi.getMaterialPreviewUrl(filename)`
5. Pushes to `tab.fileList`

**Material Library Flow:**
1. `selectMaterialLibrary` triggers API call if `materials.value.length === 0` [sau_frontend/src/views/PublishCenter.vue:888-910]()
2. `materialApi.getAllMaterials()` populates `appStore.materials`
3. User selects from checkbox list (`selectedMaterials` ref) [sau_frontend/src/views/PublishCenter.vue:191-224]()
4. `confirmMaterialSelection` iterates selected IDs [sau_frontend/src/views/PublishCenter.vue:912-952]()
5. Maps material data to `fileInfo` format
6. Checks for duplicates via `file.path` comparison
7. Pushes unique files to `tab.fileList`

**Sources:** [sau_frontend/src/views/PublishCenter.vue:640-690](), [sau_frontend/src/views/PublishCenter.vue:888-952](), [sau_backend.py:48-74]()

---

## Account and Platform Selection

### Platform Configuration

The platforms array maps frontend keys to backend type identifiers:

```javascript
const platforms = [
  { key: 3, name: '抖音' },      // Douyin
  { key: 4, name: '快手' },      // Kuaishou
  { key: 2, name: '视频号' },    // Tencent Video
  { key: 1, name: '小红书' }     // Xiaohongshu
]
```

Each tab stores a single `selectedPlatform` value (radio selection at lines 287-297).

**Sources:** [sau_frontend/src/views/PublishCenter.vue:543-549]()

### Account Selection Flow

```mermaid
graph LR
    subgraph "Account Dialog Workflow"
        Open["openAccountDialog(tab)"]
        Open --> SetCurrent["currentTab.value = tab"]
        SetCurrent --> CopySelected["tempSelectedAccounts = [...tab.selectedAccounts]"]
        CopySelected --> ShowDialog["accountDialogVisible = true"]
        
        ShowDialog --> FilterAccounts["availableAccounts computed"]
        FilterAccounts --> Display["el-checkbox-group<br/>Display filtered accounts"]
        
        Display --> UserModify["User modifies selection"]
        UserModify --> Confirm["confirmAccountSelection()"]
        
        Confirm --> Apply["tab.selectedAccounts = [...tempSelectedAccounts]"]
        Apply --> CloseDialog["accountDialogVisible = false"]
    end
    
    subgraph "Account Filtering Logic"
        GetPlatform["currentTab.selectedPlatform"]
        GetPlatform --> MapName["platformMap[platform]<br/>e.g., 3 → '抖音'"]
        MapName --> Filter["accountStore.accounts.filter<br/>acc.platform === platformName"]
        Filter --> Filtered["Only matching platform accounts"]
    end
    
    GetPlatform -.informs.-> FilterAccounts
```

The `availableAccounts` computed property dynamically filters accounts based on the current tab's `selectedPlatform`:

```javascript
const availableAccounts = computed(() => {
  const platformMap = {
    3: '抖音',
    2: '视频号',
    1: '小红书',
    4: '快手'
  }
  const currentPlatform = currentTab.value ? platformMap[currentTab.value.selectedPlatform] : null
  return currentPlatform ? accountStore.accounts.filter(acc => acc.platform === currentPlatform) : []
})
```

This ensures users can only select accounts that match the chosen platform. Account IDs are stored in `tab.selectedAccounts` and later mapped to file paths for API submission.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:594-604](), [sau_frontend/src/views/PublishCenter.vue:740-766]()

---

## Content Configuration

### Title and Topics

**Title Input:**
- `el-input` with `type="textarea"`, 3 rows
- 100 character limit with word counter
- Stored directly in `tab.title`

**Topics/Hashtags:**
- Stored as array of strings WITHOUT `#` prefix in `tab.selectedTopics`
- Two addition methods:
  1. Custom topic via text input
  2. Selection from `recommendedTopics` array (18 predefined topics)
- UI displays with `#` prefix via template: `#{{ topic }}`

**Sources:** [sau_frontend/src/views/PublishCenter.vue:329-412](), [sau_frontend/src/views/PublishCenter.vue:610-737]()

### Platform-Specific Fields

**Douyin Product Links** (visible only when `tab.selectedPlatform === 3`):

```html
<div v-if="tab.selectedPlatform === 3" class="product-section">
  <el-input v-model="tab.productTitle" placeholder="请输入商品名称" />
  <el-input v-model="tab.productLink" placeholder="请输入商品链接" />
</div>
```

Both fields have 200 character limits. These are sent to backend as `productTitle` and `productLink` in the publish payload.

**Tencent Draft Mode** (visible only when `tab.selectedPlatform === 2`):

```html
<div v-if="tab.selectedPlatform === 2" class="draft-section">
  <el-checkbox v-model="tab.isDraft" label="视频号仅保存草稿(用手机发布)" />
</div>
```

When enabled, `isDraft: true` is sent to backend, instructing the Tencent uploader to save without publishing.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:299-306](), [sau_frontend/src/views/PublishCenter.vue:309-327](), [sau_frontend/src/views/PublishCenter.vue:414-433]()

---

## Scheduling System

The scheduling interface allows users to configure delayed, repeated video publishing across multiple days.

### Scheduling Configuration UI

| Field | Control | Range | Purpose |
|-------|---------|-------|---------|
| Schedule Enabled | `el-switch` | Boolean | Master toggle |
| Videos Per Day | `el-select` | 1-55 | Number of videos to publish daily |
| Daily Times | `el-time-select` (multiple) | 00:00-23:30 | Specific publish times |
| Start Days | `el-select` | 0 (tomorrow), 1 (day after) | When to begin schedule |

**Dynamic Time Slot Management:**
- `tab.dailyTimes` array can have multiple entries
- "添加时间" button visible when `tab.dailyTimes.length < tab.videosPerDay`
- Each time uses 30-minute intervals via `step="00:30"`

**Sources:** [sau_frontend/src/views/PublishCenter.vue:436-485]()

### Schedule Data Transmission

When publishing with `scheduleEnabled: true`, the following data is sent to backend:

```javascript
{
  enableTimer: 1,                    // 1 = enabled, 0 = disabled
  videosPerDay: tab.videosPerDay,    // 1-55
  dailyTimes: tab.dailyTimes,        // ["10:00", "14:00", ...]
  startDays: tab.startDays           // 0 or 1
}
```

The backend function `generate_schedule_time_next_day(len(files), videos_per_day, daily_times, start_days)` in [myUtils/postVideo.py]() generates specific publish timestamps for each file based on these parameters.

**Immediate Publishing:**
When `scheduleEnabled: false`, the backend receives:
```javascript
{
  enableTimer: 0,
  videosPerDay: 1,
  dailyTimes: ['10:00'],
  startDays: 0
}
```
Backend sets `publish_datetimes = [0 for i in range(len(files))]`, triggering immediate upload.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:809-828](), [myUtils/postVideo.py:13-29]()

---

## Publishing Operations

### Single Tab Publishing

The `confirmPublish(tab)` function orchestrates the complete publish workflow:

```mermaid
graph TB
    Start["confirmPublish(tab)"]
    Start --> CheckPublishing{tab.publishing?}
    CheckPublishing -->|True| Reject["reject('正在发布中')"]
    CheckPublishing -->|False| SetPublishing["tab.publishing = true"]
    
    SetPublishing --> ValidateFiles{fileList.length > 0?}
    ValidateFiles -->|No| ErrorFiles["ElMessage.error('请先上传视频文件')<br/>reject()"]
    ValidateFiles -->|Yes| ValidateTitle{title.trim() != ''?}
    
    ValidateTitle -->|No| ErrorTitle["ElMessage.error('请输入标题')<br/>reject()"]
    ValidateTitle -->|Yes| ValidatePlatform{selectedPlatform?}
    
    ValidatePlatform -->|No| ErrorPlatform["ElMessage.error('请选择发布平台')<br/>reject()"]
    ValidatePlatform -->|Yes| ValidateAccounts{selectedAccounts.length > 0?}
    
    ValidateAccounts -->|No| ErrorAccounts["ElMessage.error('请选择发布账号')<br/>reject()"]
    ValidateAccounts -->|Yes| ConstructPayload["Build publishData object"]
    
    ConstructPayload --> MapAccounts["Map account IDs to file paths<br/>accountStore.accounts.find()"]
    MapAccounts --> MapFiles["Extract file paths from fileList"]
    MapFiles --> FetchAPI["POST /postVideo<br/>JSON body"]
    
    FetchAPI --> CheckResponse{response.code === 200?}
    CheckResponse -->|Yes| SetSuccess["tab.publishStatus = success<br/>Clear tab data<br/>resolve()"]
    CheckResponse -->|No| SetError["tab.publishStatus = error<br/>reject(data.msg)"]
    
    SetSuccess --> Finally["tab.publishing = false"]
    SetError --> Finally
    ErrorFiles --> Finally
    ErrorTitle --> Finally
    ErrorPlatform --> Finally
    ErrorAccounts --> Finally
    
    Finally --> End
```

**Sources:** [sau_frontend/src/views/PublishCenter.vue:774-873]()

### Publish Payload Structure

The frontend constructs a comprehensive payload matching the backend `/postVideo` endpoint expectations:

```javascript
const publishData = {
  type: tab.selectedPlatform,                    // 1-4 platform identifier
  title: tab.title,                              // Video title
  tags: tab.selectedTopics,                      // Array of hashtags without #
  fileList: tab.fileList.map(file => file.path), // ["videoFile/uuid1.mp4", ...]
  accountList: tab.selectedAccounts.map(...),    // ["cookiesFile/uuid1.json", ...]
  enableTimer: tab.scheduleEnabled ? 1 : 0,      // 0 or 1
  videosPerDay: tab.scheduleEnabled ? tab.videosPerDay : 1,
  dailyTimes: tab.scheduleEnabled ? tab.dailyTimes : ['10:00'],
  startDays: tab.scheduleEnabled ? tab.startDays : 0,
  category: 0,                                   // Non-original content
  productLink: tab.productLink.trim() || '',     // Douyin only
  productTitle: tab.productTitle.trim() || '',   // Douyin only
  isDraft: tab.isDraft                           // Tencent only
}
```

**Account Path Resolution:**
```javascript
accountList: tab.selectedAccounts.map(accountId => {
  const account = accountStore.accounts.find(acc => acc.id === accountId)
  return account ? account.filePath : accountId
})
```

This maps frontend account IDs to backend cookie file paths stored in `user_info.filePath` column.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:809-828]()

### Backend Processing Flow

Once the payload reaches `/postVideo`, the backend routes to platform-specific posting functions in `myUtils/postVideo.py`:

```python
# myUtils/postVideo.py dispatch logic
def post_video_tencent(title, files, tags, account_file, ..., is_draft=False):
    # ... logic ...
    app = TencentVideo(title, str(file), tags, publish_datetimes[index], cookie, category, is_draft)
    asyncio.run(app.main(), debug=False)

def post_video_DouYin(title, files, tags, account_file, ..., productLink = '', productTitle = ''):
    # ... logic ...
    app = DouYinVideo(title, str(file), tags, publish_datetimes[index], cookie, thumbnail_path, productLink, productTitle)
    asyncio.run(app.douyin_upload_video(), debug=False)
```

Each function:
1. Converts file paths to `Path` objects relative to `BASE_DIR`.
2. Generates `publish_datetimes` via `generate_schedule_time_next_day()` if `enableTimer == 1`.
3. Iterates through file × account combinations.
4. Instantiates platform-specific uploader class (e.g., `DouYinVideo`, `TencentVideo`).
5. Executes `asyncio.run(app.main())` or specific upload method.

**Sources:** [myUtils/postVideo.py:1-92]()

---

## Batch Publishing

The batch publish feature sequentially processes all tabs with progress tracking and result collection.

### Batch Publish Workflow

```mermaid
stateDiagram-v2
    [*] --> CheckState: batchPublish() called
    CheckState --> Abort: batchPublishing === true
    CheckState --> Initialize: batchPublishing === false
    
    Initialize: Set batchPublishing = true
    Initialize: publishProgress = 0
    Initialize: publishResults = []
    Initialize: isCancelled = false
    Initialize: batchPublishDialogVisible = true
    
    Initialize --> TabLoop
    
    state TabLoop {
        [*] --> CheckCancel
        CheckCancel --> AddCancelled: isCancelled === true
        CheckCancel --> PublishTab: isCancelled === false
        
        AddCancelled --> NextTab
        PublishTab --> AwaitPublish: await confirmPublish(tab)
        AwaitPublish --> Success: Promise resolved
        AwaitPublish --> Error: Promise rejected
        
        Success --> AddSuccess: publishResults.push(success)
        Error --> AddError: publishResults.push(error)
        
        AddSuccess --> NextTab
        AddError --> NextTab
        NextTab --> UpdateProgress: publishProgress = (i / tabs.length) * 100
        UpdateProgress --> CheckCancel: i++
        NextTab --> Complete: All tabs processed
    }
    
    TabLoop --> Statistics
    Statistics: successCount = filter(r => r.status === 'success').length
    Statistics: failCount = filter(r => r.status === 'error').length
    Statistics: cancelCount = filter(r => r.status === 'cancelled').length
    
    Statistics --> ShowMessage
    ShowMessage --> Cleanup: publishProgress = 100
    Cleanup: batchPublishing = false
    Cleanup: isCancelled = false
    
    Cleanup --> [*]
```

**Cancellation Mechanism:**
- `cancelBatchPublish()` sets `isCancelled.value = true` [sau_frontend/src/views/PublishCenter.vue:1030-1035]()
- Loop checks `isCancelled` before each tab publish [sau_frontend/src/views/PublishCenter.vue:988-994]()
- Already-published tabs complete normally
- Remaining tabs get `{status: 'cancelled', message: '已取消'}` result
- Cancel button disabled when `publishProgress === 100`

**Progress Tracking:**
```javascript
publishProgress.value = Math.floor((i / tabs.length) * 100)
```

Updated before each tab publish to show percentage completion.

**Result Display:**
Each result object contains:
```javascript
{
  label: tab.label,           // "发布1", "发布2", etc.
  status: 'success' | 'error' | 'cancelled',
  message: string            // Status message
}
```

Results render with color-coded icons (Check/Close/InfoFilled) based on status.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:968-1035](), [sau_frontend/src/views/PublishCenter.vue:138-188]()

### Batch Publishing UI Elements

**Progress Dialog** (lines 138-188):
- Modal dialog with `close-on-click-modal="false"` to prevent accidental closure.
- `el-progress` component shows percentage.
- "正在发布：{tab.label}" displays current tab.
- Scrollable results list (max-height: 300px) with status icons.
- Cancel button (disabled at 100%).
- Close button (visible only at 100%).

**Trigger Button** (lines 33-42):
```html
<el-button 
  type="success" 
  size="small" 
  @click="batchPublish"
  :loading="batchPublishing"
  class="batch-publish-btn"
>
  批量发布
</el-button>
```

**Sources:** [sau_frontend/src/views/PublishCenter.vue:138-188](), [sau_frontend/src/views/PublishCenter.vue:33-42]()

---

## Component Layout Structure

The PublishCenter view uses a hierarchical layout with clear visual separation:

```
┌─────────────────────────────────────────────────────────┐
│ .tab-management                                         │
│  ┌────────────────────────────────────────────────────┐ │
│  │ .tab-header                                        │ │
│  │  ┌──────────────┐  ┌────────────────────────────┐ │ │
│  │  │ .tab-list    │  │ .tab-actions               │ │ │
│  │  │ [发布1] [发布2]│  │ [+添加Tab] [批量发布]      │ │ │
│  │  └──────────────┘  └────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ .publish-content                                        │
│  ┌────────────────────────────────────────────────────┐ │
│  │ .tab-content (max-width: 800px, centered)         │ │
│  │  • 视频 (.upload-section)                          │ │
│  │    - Upload button                                 │ │
│  │    - File list                                     │ │
│  │  • 账号 (.account-section)                         │ │
│  │    - Account tags + Select button                 │ │
│  │  • 平台 (.platform-section)                        │ │
│  │    - Radio group                                   │ │
│  │  • 商品链接 (.product-section) [Douyin only]       │ │
│  │  • 标题 (.title-section)                           │ │
│  │  • 话题 (.topic-section)                           │ │
│  │  • 定时发布 (.schedule-section)                    │ │
│  │  • [取消] [发布] (.action-buttons)                 │ │
│  └────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

**Style Architecture:**
- Uses SCSS with `@use '@/styles/variables.scss'`.
- Box-shadow cards for visual hierarchy.
- Responsive flexbox layouts.
- 800px max-width for content readability.
- Conditional rendering via `v-if` for platform-specific sections.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:1038-1398]()

---

## Dialog Components

The PublishCenter manages six modal dialogs for different workflows:

| Dialog | Trigger | Purpose | Key Components |
|--------|---------|---------|----------------|
| `uploadOptionsVisible` | 上传视频 button | Choose upload method | Two buttons: 本地上传 / 素材库 |
| `localUploadVisible` | 本地上传 option | Upload local files | `el-upload` drag-drop with auto-upload |
| `materialLibraryVisible` | 素材库 option | Select from library | Checkbox list of materials with preview |
| `accountDialogVisible` | 选择账号 button | Multi-select accounts | Checkbox list filtered by platform |
| `topicDialogVisible` | 添加话题 button | Add hashtags | Custom input + recommended topic grid |
| `batchPublishDialogVisible` | 批量发布 button | Show batch progress | Progress bar + result list |

**Common Dialog Patterns:**
- All use `el-dialog` component.
- Footer with 取消/确定 buttons (except batch publish).
- State managed via `ref(false)` for visibility.
- Temporary state variables (e.g., `tempSelectedAccounts`) prevent premature data modification.
- Confirmation commits changes to tab data.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:89-224](), [sau_frontend/src/views/PublishCenter.vue:252-282](), [sau_frontend/src/views/PublishCenter.vue:369-412]()

---

## Error Handling and Validation

### Pre-Publish Validation

The `confirmPublish` function performs sequential validation checks:

```javascript
// 1. Prevent double-submission
if (tab.publishing) {
  return Promise.reject(new Error('正在发布中，请稍候...'))
}

// 2. File validation
if (tab.fileList.length === 0) {
  ElMessage.error('请先上传视频文件')
  tab.publishing = false
  reject(new Error('请先上传视频文件'))
  return
}

// 3. Title validation
if (!tab.title.trim()) {
  ElMessage.error('请输入标题')
  // ... reject
}

// 4. Platform validation
if (!tab.selectedPlatform) {
  ElMessage.error('请选择发布平台')
  // ... reject
}

// 5. Account validation
if (tab.selectedAccounts.length === 0) {
  ElMessage.error('请选择发布账号')
  // ... reject
}
```

All validations reset `tab.publishing = false` to re-enable the publish button.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:776-807]()

### API Error Handling

```javascript
fetch(`${apiBaseUrl}/postVideo`, { ... })
  .then(response => response.json())
  .then(data => {
    if (data.code === 200) {
      tab.publishStatus = { message: '发布成功', type: 'success' }
      // Clear tab data
      resolve()
    } else {
      tab.publishStatus = {
        message: `发布失败：${data.msg || '发布失败'}`,
        type: 'error'
      }
      reject(new Error(data.msg || '发布失败'))
    }
  })
  .catch(error => {
    console.error('发布错误:', error)
    tab.publishStatus = {
      message: '发布失败，请检查网络连接',
      type: 'error'
    }
    reject(error)
  })
  .finally(() => {
    tab.publishing = false  // Always reset loading state
  })
```

**Status Display:**
- `tab.publishStatus` object with `{message, type}` structure.
- Rendered via `el-alert` component when present (lines 56-63).
- Types: 'success', 'error', 'info', 'warning'.
- Alert shown at top of tab content with icon.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:829-873](), [sau_frontend/src/views/PublishCenter.vue:56-63]()

---

## Integration Points

### Store Integration

**AccountStore:**
- Accessed via `useAccountStore()`.
- Provides `accounts` array with structure: `{id, name, platform, filePath}`.
- `getAccountDisplayName(accountId)` maps IDs to display names.
- `availableAccounts` computed filters by platform.

**AppStore:**
- Accessed via `useAppStore()`.
- Provides `materials` array from backend.
- `setMaterials(data)` updates material list.
- Used in material library selection workflow.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:509-511](), [sau_frontend/src/views/PublishCenter.vue:591-604]()

### API Integration

**Material API:**
```javascript
import { materialApi } from '@/api/material'

// Get all materials
const response = await materialApi.getAllMaterials()

// Generate preview URL
const url = materialApi.getMaterialPreviewUrl(filename)
```

**Direct Fetch:**
- `/postVideo` endpoint uses direct `fetch()` instead of axios wrapper.
- Includes auth headers from `localStorage.getItem('token')`.
- POST with JSON body.

**Upload Endpoint:**
- `el-upload` component uses `` `${apiBaseUrl}/upload` ``.
- Multipart form data.
- Auth headers via `:headers="authHeaders"`.

**Sources:** [sau_frontend/src/views/PublishCenter.vue:511](), [sau_frontend/src/views/PublishCenter.vue:513-519](), [sau_frontend/src/views/PublishCenter.vue:117-124]()

---

# Page: AccountManagement View

# AccountManagement View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sau_frontend/src/api/account.js](sau_frontend/src/api/account.js)
- [sau_frontend/src/views/AccountManagement.vue](sau_frontend/src/views/AccountManagement.vue)

</details>



This document describes the `AccountManagement` view component, which provides a user interface for managing social media platform accounts. The view handles account CRUD operations, QR code-based authentication via Server-Sent Events (SSE), cookie file management, and account status validation.

For information about the backend SSE authentication endpoints, see [Authentication and Cookie Management](). For details on how accounts are used in video publishing, see [PublishCenter View]().

---

## Purpose and Scope

The `AccountManagement` view ([sau_frontend/src/views/AccountManagement.vue:1-1055]()) serves as the primary interface for:

- **Account Listing**: Displaying accounts across multiple platforms with search and filtering.
- **Account Operations**: Adding, editing, and deleting account records.
- **QR Code Authentication**: Real-time SSE-based login flow with QR code display.
- **Cookie Management**: Upload and download cookie files for account sessions.
- **Status Validation**: Visual feedback on account validity with re-login capability.

The view integrates with `accountStore` and `appStore` for state management and communicates with backend API endpoints defined in `accountApi` ([sau_frontend/src/api/account.js:4-29]()).

**Sources**: [sau_frontend/src/views/AccountManagement.vue:1-50](), [sau_frontend/src/api/account.js:4-29]()

---

## Component Architecture

### High-Level Component Structure

```mermaid
graph TB
    subgraph "AccountManagement.vue"
        Template["Template Layer<br/>(Lines 1-427)"]
        Script["Script Setup<br/>(Lines 429-942)"]
        Style["Scoped Styles<br/>(Lines 945-1071)"]
    end
    
    subgraph "Template Components"
        Header["Page Header<br/>h1 tag"]
        Tabs["el-tabs<br/>Multi-platform tabs"]
        TabAll["el-tab-pane: All"]
        TabKS["el-tab-pane: Kuaishou"]
        TabDY["el-tab-pane: Douyin"]
        TabCH["el-tab-pane: Channels"]
        TabXHS["el-tab-pane: Xiaohongshu"]
        
        Search["Search Input<br/>el-input"]
        Actions["Action Buttons<br/>Add/Refresh"]
        Table["el-table<br/>Account List"]
        Dialog["el-dialog<br/>Add/Edit Form"]
    end
    
    subgraph "Script Logic"
        State["Reactive State<br/>refs & reactive"]
        Computed["Computed Properties<br/>filteredAccounts"]
        Handlers["Event Handlers<br/>handle* functions"]
        SSE["SSE Management<br/>connectSSE/closeSSEConnection"]
        API["API Calls<br/>accountApi methods"]
    end
    
    subgraph "External Dependencies"
        AccountStore["accountStore<br/>Pinia store"]
        AppStore["appStore<br/>Pinia store"]
        AccountAPI["accountApi<br/>API module"]
        ElementPlus["Element Plus<br/>UI components"]
    end
    
    Template --> Tabs
    Tabs --> TabAll
    Tabs --> TabKS
    Tabs --> TabDY
    Tabs --> TabCH
    Tabs --> TabXHS
    
    TabAll --> Search
    TabAll --> Actions
    TabAll --> Table
    
    Template --> Dialog
    
    Script --> State
    Script --> Computed
    Script --> Handlers
    Script --> SSE
    Script --> API
    
    Handlers --> AccountStore
    Handlers --> AppStore
    API --> AccountAPI
    Template --> ElementPlus
```

**Sources**: [sau_frontend/src/views/AccountManagement.vue:1-427](), [sau_frontend/src/views/AccountManagement.vue:429-942]()

---

## State Management

### Reactive State Variables

The component maintains several reactive state variables for UI control and data management:

| Variable | Type | Purpose | Lines |
|----------|------|---------|-------|
| `activeTab` | `ref<string>` | Currently active platform tab | [sau_frontend/src/views/AccountManagement.vue:443]() |
| `searchKeyword` | `ref<string>` | Search input for filtering accounts | [sau_frontend/src/views/AccountManagement.vue:446]() |
| `dialogVisible` | `ref<boolean>` | Controls add/edit dialog visibility | [sau_frontend/src/views/AccountManagement.vue:585]() |
| `dialogType` | `ref<'add'\|'edit'>` | Distinguishes between add and edit operations | [sau_frontend/src/views/AccountManagement.vue:586]() |
| `accountFormRef` | `ref<FormInstance>` | Form validation reference | [sau_frontend/src/views/AccountManagement.vue:587]() |
| `accountForm` | `reactive<Object>` | Form data for account operations | [sau_frontend/src/views/AccountManagement.vue:590-595]() |
| `sseConnecting` | `ref<boolean>` | SSE connection status indicator | [sau_frontend/src/views/AccountManagement.vue:604]() |
| `qrCodeData` | `ref<string>` | Base64-encoded QR code image data | [sau_frontend/src/views/AccountManagement.vue:605]() |
| `loginStatus` | `ref<string>` | Login result status ('200' or '500') | [sau_frontend/src/views/AccountManagement.vue:606]() |

### Store Integration

```mermaid
graph LR
    subgraph "AccountManagement Component"
        ComponentState["Component State<br/>refs & reactive"]
        ComputedProps["Computed Properties<br/>filteredAccounts"]
    end
    
    subgraph "accountStore"
        AccountsArray["accounts: Array"]
        SetAccounts["setAccounts()"]
        UpdateAccount["updateAccount()"]
        DeleteAccount["deleteAccount()"]
    end
    
    subgraph "appStore"
        IsRefreshing["isAccountRefreshing"]
        IsFirstTime["isFirstTimeAccountManagement"]
        SetRefreshing["setAccountRefreshing()"]
        SetVisited["setAccountManagementVisited()"]
    end
    
    ComponentState -->|reads| AccountsArray
    ComponentState -->|reads| IsRefreshing
    ComponentState -->|reads| IsFirstTime
    
    ComputedProps -->|filters| AccountsArray
    
    SetAccounts -->|writes| AccountsArray
    UpdateAccount -->|writes| AccountsArray
    DeleteAccount -->|writes| AccountsArray
    
    SetRefreshing -->|writes| IsRefreshing
    SetVisited -->|writes| IsFirstTime
```

**Sources**: [sau_frontend/src/views/AccountManagement.vue:437-440](), [sau_frontend/src/views/AccountManagement.vue:443-606]()

---

## Account Listing and Filtering

### Tab Structure

The view provides five tabs for organizing accounts ([sau_frontend/src/views/AccountManagement.vue:7-358]()):

1. **All** (`name="all"`): Displays all accounts regardless of platform.
2. **Kuaishou** (`name="kuaishou"`): Filters for 快手 accounts only.
3. **Douyin** (`name="douyin"`): Filters for 抖音 accounts only.
4. **Channels** (`name="channels"`): Filters for 视频号 accounts only.
5. **Xiaohongshu** (`name="xiaohongshu"`): Filters for 小红书 accounts only.

### Computed Filtered Lists

The filtering implementation:

- `filteredAccounts` ([sau_frontend/src/views/AccountManagement.vue:555-560]()): Filters by `searchKeyword` against account name.
- Platform-specific computed properties ([sau_frontend/src/views/AccountManagement.vue:563-577]()): Further filter `filteredAccounts` by platform name.

### Table Columns

Each account table displays four columns ([sau_frontend/src/views/AccountManagement.vue:30-70]()):

| Column | Width | Content | Template Slot |
|--------|-------|---------|---------------|
| 头像 (Avatar) | 80px | Avatar image from `getDefaultAvatar()` | `#default` with `el-avatar` |
| 名称 (Name) | 180px | `account.name` property | Direct prop binding |
| 平台 (Platform) | Auto | Platform name with colored tag | `#default` with `el-tag` |
| 状态 (Status) | Auto | Status with colored tag and loading indicator | `#default` with conditional icons |
| 操作 (Operations) | Auto | Edit/Download/Upload/Delete buttons | `#default` with action buttons |

**Sources**: [sau_frontend/src/views/AccountManagement.vue:7-358](), [sau_frontend/src/views/AccountManagement.vue:554-577]()

---

## Account Data Fetching Strategy

### Two-Phase Loading Pattern

The component implements an optimized loading strategy:

1. **Phase 1: Quick Load** ([sau_frontend/src/views/AccountManagement.vue:449-465]())
   - Calls `fetchAccountsQuick()` which hits `accountApi.getAccounts()` ([sau_frontend/src/api/account.js:11-13]()).
   - Sets all accounts to "验证中" (validating) status temporarily.
   - Updates `accountStore` immediately for fast UI rendering.

2. **Phase 2: Background Validation** ([sau_frontend/src/views/AccountManagement.vue:494-506]())
   - Uses `setTimeout(0)` to defer validation to next event loop.
   - Calls `accountApi.getValidAccounts()` ([sau_frontend/src/api/account.js:6-8]()) which validates cookies.
   - Updates accounts with actual validation status (正常/异常).

3. **Explicit Refresh** ([sau_frontend/src/views/AccountManagement.vue:468-491]())
   - User-triggered via refresh button.
   - Shows loading indicator via `appStore.isAccountRefreshing`.

**Sources**: [sau_frontend/src/views/AccountManagement.vue:449-517](), [sau_frontend/src/api/account.js:6-13]()

---

## SSE-Based QR Code Authentication

### Authentication Flow

The component implements real-time QR code authentication using Server-Sent Events (SSE) via `connectSSE` ([sau_frontend/src/views/AccountManagement.vue:786-886]()):

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant Dialog as el-dialog
    participant SSE as EventSource
    participant Backend as sau_backend.py
    
    User->>Component: Click "添加账号"
    Component->>Dialog: Show dialog
    User->>Dialog: Fill form & click "确认"
    Component->>Component: connectSSE(platform, name)
    
    Component->>SSE: new EventSource(url)
    SSE->>Backend: Establish SSE connection
    
    Backend-->>SSE: Send QR code (base64)
    SSE-->>Component: onmessage event
    Component->>Dialog: Display QR code image
    
    User->>Backend: Scan QR & Login
    Backend-->>SSE: Send status '200'
    SSE-->>Component: onmessage event
    
    Component->>Component: Set loginStatus='200'
    Component->>SSE: Close connection
    Component->>Component: fetchAccounts()
```

### SSE Connection Management

**Platform Type Mapping** ([sau_frontend/src/views/AccountManagement.vue:796-803]()):
- 小红书: 1
- 视频号: 2
- 抖音: 3
- 快手: 4

**Message Handling** ([sau_frontend/src/views/AccountManagement.vue:812-876]()):
- **QR Code Data**: Stores in `qrCodeData` ref for display.
- **Success Status ('200')**: Sets `loginStatus` to '200', closes connection after 1s, and refreshes accounts.
- **Failure Status ('500')**: Sets `loginStatus` to '500' and resets state for retry.

**Sources**: [sau_frontend/src/views/AccountManagement.vue:786-886]()

---

## Account Operations

### Edit and Delete

**Edit Account** ([sau_frontend/src/views/AccountManagement.vue:625-634]()):
- Populates `accountForm` with existing data.
- Calls `accountApi.updateAccount()` ([sau_frontend/src/api/account.js:21-23]()) to update metadata.

**Delete Account** ([sau_frontend/src/views/AccountManagement.vue:637-670]()):
- Triggers `ElMessageBox.confirm`.
- Calls `accountApi.deleteAccount(id)` ([sau_frontend/src/api/account.js:26-28]()).
- Updates `accountStore` to remove the entry locally.

**Sources**: [sau_frontend/src/views/AccountManagement.vue:625-670](), [sau_frontend/src/api/account.js:21-28]()

---

## Cookie File Management

### Download and Upload

**Download Cookie** ([sau_frontend/src/views/AccountManagement.vue:673-687]()):
- Constructs URL: `${baseUrl}/downloadCookie?filePath=${row.filePath}`.
- Triggers a programmatic click on a hidden `<a>` element.

**Upload Cookie** ([sau_frontend/src/views/AccountManagement.vue:690-741]()):
- Creates a hidden `input[type="file"]`.
- Appends file and account metadata to `FormData`.
- POSTs to `/uploadCookie` endpoint.

**Sources**: [sau_frontend/src/views/AccountManagement.vue:673-741]()

---

## Status Validation and Re-Login

Accounts with "异常" status can be re-authenticated by clicking the status tag ([sau_frontend/src/views/AccountManagement.vue:547-552](), [sau_frontend/src/views/AccountManagement.vue:744-766]()):

1. **`handleStatusClick(row)`**: Checks if status is clickable.
2. **`handleReLogin(row)`**: 
   - Pre-populates form with existing account data.
   - Automatically triggers `connectSSE()` after a 300ms delay.
   - Reuses the standard SSE authentication flow.

**Sources**: [sau_frontend/src/views/AccountManagement.vue:530-552](), [sau_frontend/src/views/AccountManagement.vue:744-766]()

---

## API Integration

### API Client Usage

```mermaid
graph LR
    Component["AccountManagement.vue"]
    
    subgraph "accountApi Module"
        GetValid["getValidAccounts()<br/>GET /getValidAccounts"]
        GetQuick["getAccounts()<br/>GET /getAccounts"]
        Update["updateAccount(data)<br/>POST /updateUserinfo"]
        Delete["deleteAccount(id)<br/>GET /deleteAccount"]
    end
    
    Component --> GetValid
    Component --> GetQuick
    Component --> Update
    Component --> Delete
```

**Sources**: [sau_frontend/src/api/account.js:1-29](), [sau_frontend/src/views/AccountManagement.vue:449-942]()

---

## Lifecycle and Cleanup

**Mounting Behavior** ([sau_frontend/src/views/AccountManagement.vue:509-517]()):
- Calls `fetchAccountsQuick()` for immediate rendering.
- Schedules background validation after 100ms.

**Cleanup Behavior** ([sau_frontend/src/views/AccountManagement.vue:940-942]()):
- Calls `closeSSEConnection()` ([sau_frontend/src/views/AccountManagement.vue:778-783]()) during `onBeforeUnmount`.
- Ensures no orphaned EventSource connections remain when navigating away.

**Sources**: [sau_frontend/src/views/AccountManagement.vue:509-517](), [sau_frontend/src/views/AccountManagement.vue:940-942]()

---

# Page: MaterialManagement View

# MaterialManagement View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sau_frontend/src/api/material.js](sau_frontend/src/api/material.js)
- [sau_frontend/src/utils/request.js](sau_frontend/src/utils/request.js)
- [sau_frontend/src/views/MaterialManagement.vue](sau_frontend/src/views/MaterialManagement.vue)

</details>



## Purpose and Scope

The MaterialManagement View provides a user interface for managing video and image files in the material library. This component enables users to upload, search, preview, and delete materials that can be used for video publishing across multiple social media platforms. For information about publishing materials to platforms, see [PublishCenter View](#4.1). For account-related operations, see [AccountManagement View](#4.2).

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:1-10]()

---

## Component Architecture

The MaterialManagement component is implemented as a Vue 3 Single File Component using the Composition API with `<script setup>` syntax. It integrates with the Element Plus UI library for form controls, tables, dialogs, and progress indicators.

### Component Structure

```mermaid
graph TB
    subgraph MaterialManagement["MaterialManagement.vue"]
        PageHeader["Page Header<br/>'素材管理'"]
        SearchBar["Search Bar<br/>el-input with<br/>searchKeyword"]
        ActionButtons["Action Buttons<br/>Upload + Refresh"]
        MaterialTable["Material Table<br/>el-table with<br/>filteredMaterials"]
        EmptyState["Empty State<br/>el-empty"]
    end
    
    subgraph Dialogs
        UploadDialog["Upload Dialog<br/>uploadDialogVisible"]
        PreviewDialog["Preview Dialog<br/>previewDialogVisible"]
    end
    
    subgraph UploadComponents["Upload Dialog Components"]
        FilenameInput["Custom Filename Input<br/>customFilename"]
        FileUploader["File Uploader<br/>el-upload with<br/>fileList"]
        ProgressList["Progress List<br/>uploadProgress[]"]
    end
    
    subgraph PreviewComponents["Preview Dialog Components"]
        VideoPreview["Video Preview<br/><video> tag"]
        ImagePreview["Image Preview<br/><img> tag"]
        FileInfo["File Info Display<br/>Download button"]
    end
    
    SearchBar --> MaterialTable
    ActionButtons --> UploadDialog
    ActionButtons --> MaterialTable
    MaterialTable --> PreviewDialog
    MaterialTable --> DeleteAction["Delete Action"]
    
    UploadDialog --> FilenameInput
    UploadDialog --> FileUploader
    FileUploader --> ProgressList
    
    PreviewDialog --> VideoPreview
    PreviewDialog --> ImagePreview
    PreviewDialog --> FileInfo
    
    style MaterialManagement fill:#f9f9f9
    style Dialogs fill:#e8f4f8
    style UploadComponents fill:#fff4e6
    style PreviewComponents fill:#f0f0f0
```

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:1-141](), [sau_frontend/src/views/MaterialManagement.vue:143-169]()

---

## Material Listing and Search

### Data Display

The component displays materials in an `el-table` with the following columns:

| Column | Property | Width | Format |
|--------|----------|-------|--------|
| UUID | `uuid` | 180px | Plain text |
| 文件名 (Filename) | `filename` | 300px | Plain text |
| 文件大小 (File Size) | `filesize` | 120px | `{value} MB` |
| 上传时间 (Upload Time) | `upload_time` | 180px | Plain text |
| 操作 (Operations) | - | Auto | Preview/Delete buttons |

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:26-43]()

### Search Functionality

The search feature filters materials by filename in real-time using a computed property:

```mermaid
graph LR
    Input["User Input<br/>searchKeyword ref"] --> Computed["filteredMaterials<br/>computed property"]
    Store["appStore.materials<br/>array"] --> Computed
    Computed --> Filter["toLowerCase()<br/>includes() matching"]
    Filter --> Table["el-table display"]
    
    style Input fill:#e8f4f8
    style Computed fill:#fff4e6
    style Table fill:#f0f0f0
```

The `filteredMaterials` computed property implements case-insensitive substring matching:

```javascript
const filteredMaterials = computed(() => {
  if (!searchKeyword.value) return appStore.materials
  
  const keyword = searchKeyword.value.toLowerCase()
  return appStore.materials.filter(material => 
    material.filename.toLowerCase().includes(keyword)
  )
})
```

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:8-16](), [sau_frontend/src/views/MaterialManagement.vue:198-206]()

---

## Upload Workflow

### Upload Dialog Structure

The upload dialog (`uploadDialogVisible`) provides a form with three key elements:

1. **Custom Filename Input**: Optional filename override, only enabled when uploading a single file (`customFilenameDisabled` computed property) [sau_frontend/src/views/MaterialManagement.vue:59-66]().
2. **File Uploader**: `el-upload` component with drag-and-drop support, multiple file selection, and manual upload mode [sau_frontend/src/views/MaterialManagement.vue:68-86]().
3. **Progress List**: Real-time progress bars with upload speed calculation for each file [sau_frontend/src/views/MaterialManagement.vue:88-102]().

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:50-113]()

### Multi-File Upload Process

```mermaid
sequenceDiagram
    participant User
    participant Dialog as "Upload Dialog"
    participant Handler as "submitUpload()"
    participant API as "materialApi"
    participant Progress as "uploadProgress ref"
    participant Backend as "Flask /uploadSave"
    
    User->>Dialog: Select files
    Dialog->>Handler: handleFileChange()
    Handler->>Progress: Initialize progress objects
    
    User->>Dialog: Click "确认上传"
    Dialog->>Handler: submitUpload()
    
    loop For each file in fileList
        Handler->>Handler: Create FormData
        Handler->>Handler: Add custom filename (if single file)
        Handler->>API: uploadMaterial(formData, callback)
        
        loop Upload chunks
            Backend-->>API: Progress event
            API->>Handler: onUploadProgress callback
            Handler->>Progress: Update percentage
            Handler->>Handler: Calculate speed (KB/s or MB/s)
            Handler->>Progress: Update speed display
        end
        
        API-->>Handler: Response
        Handler->>Progress: Set speed to '完成'
    end
    
    Handler->>API: fetchMaterials()
    API-->>Handler: Updated materials list
```

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:246-314](), [sau_frontend/src/api/material.js:11-14]()

### Upload Speed Calculation

The upload progress tracking implements real-time speed calculation with throttling in the `submitUpload` function [sau_frontend/src/views/MaterialManagement.vue:246-314]():

```javascript
let lastLoaded = 0;
let lastTime = Date.now();

const response = await materialApi.uploadMaterial(formData, (progressEvent) => {
  const progressData = uploadProgress.value[file.uid];
  if (!progressData) return;

  const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
  progressData.percentage = progress;

  const currentTime = Date.now();
  const timeDiff = (currentTime - lastTime) / 1000; // seconds
  const loadedDiff = progressEvent.loaded - lastLoaded;

  if (timeDiff > 0.5) { // Update every 0.5 seconds
    const speed = loadedDiff / timeDiff; // bytes per second
    if (speed > 1024 * 1024) {
      progressData.speed = (speed / (1024 * 1024)).toFixed(2) + ' MB/s';
    } else {
      progressData.speed = (speed / 1024).toFixed(2) + ' KB/s';
    }
    lastLoaded = progressEvent.loaded;
    lastTime = currentTime;
  }
})
```

This calculation:
- Tracks bytes loaded since last update.
- Throttles updates to 0.5-second intervals.
- Converts bytes/second to KB/s or MB/s based on magnitude.
- Stores results in `uploadProgress[file.uid]` object [sau_frontend/src/views/MaterialManagement.vue:167]().

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:271-295]()

---

## Preview Functionality

### Preview Dialog

The preview dialog (`previewDialogVisible`) supports three file type categories with conditional rendering:

```mermaid
graph TD
    PreviewDialog["Preview Dialog<br/>previewDialogVisible"]
    CheckType["File Type Detection"]
    
    VideoCheck["isVideoFile()<br/>.mp4, .avi, .mov, .wmv,<br/>.flv, .mkv"]
    ImageCheck["isImageFile()<br/>.jpg, .jpeg, .png, .gif,<br/>.bmp, .webp"]
    OtherFile["Other File Type"]
    
    VideoPreview["<video controls><br/>with getPreviewUrl()"]
    ImagePreview["<img> tag<br/>with getPreviewUrl()"]
    FileInfoDisplay["File Info Display<br/>+ Download Button"]
    
    PreviewDialog --> CheckType
    CheckType --> VideoCheck
    CheckType --> ImageCheck
    CheckType --> OtherFile
    
    VideoCheck -->|true| VideoPreview
    ImageCheck -->|true| ImagePreview
    OtherFile --> FileInfoDisplay
    
    style PreviewDialog fill:#e8f4f8
    style VideoPreview fill:#d4edda
    style ImagePreview fill:#d4edda
    style FileInfoDisplay fill:#fff3cd
```

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:115-139](), [sau_frontend/src/views/MaterialManagement.vue:375-384]()

### File Type Detection Functions

The component includes two utility functions for file type detection:

```javascript
const isVideoFile = (filename) => {
  const videoExtensions = ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.mkv']
  return videoExtensions.some(ext => filename.toLowerCase().endsWith(ext))
}

const isImageFile = (filename) => {
  const imageExtensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
  return imageExtensions.some(ext => filename.toLowerCase().endsWith(ext))
}
```

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:376-384]()

### Preview URL Generation

The `getPreviewUrl()` function constructs the backend URL for file preview [sau_frontend/src/views/MaterialManagement.vue:363-367]():

```javascript
const getPreviewUrl = (filePath) => {
  const filename = filePath.split('/').pop()
  return materialApi.getMaterialPreviewUrl(filename)
}
```

This extracts the filename from the file path and delegates to `materialApi.getMaterialPreviewUrl()`, which returns the full URL using `VITE_API_BASE_URL` [sau_frontend/src/api/material.js:27-29]().

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:363-367](), [sau_frontend/src/api/material.js:26-29]()

---

## State Management Integration

### Pinia Store Connection

The component integrates with the application-wide `appStore` from Pinia to maintain a reactive material list across the application.

```mermaid
graph LR
    Component["MaterialManagement.vue"]
    Store["useAppStore()"]
    
    Component -->|"calls"| Fetch["fetchMaterials()"]
    Fetch -->|"GET /getFiles"| API["materialApi.getAllMaterials()"]
    API -->|"response.data"| SetMaterials["appStore.setMaterials()"]
    SetMaterials --> Store
    
    Store -->|"reactive"| Materials["appStore.materials array"]
    Materials --> Computed["filteredMaterials computed"]
    Computed --> Display["Table display"]
    
    Component -->|"calls"| Delete["handleDelete()"]
    Delete -->|"GET /deleteFile"| DeleteAPI["materialApi.deleteMaterial()"]
    DeleteAPI -->|"success"| RemoveMaterial["appStore.removeMaterial()"]
    RemoveMaterial --> Store
    
    style Store fill:#fff4e6
    style Component fill:#e8f4f8
```

### Store Methods Used

| Method | Parameters | Purpose |
|--------|------------|---------|
| `setMaterials()` | `materials: Array` | Replaces entire materials array in the store [sau_frontend/src/views/MaterialManagement.vue:185](). |
| `removeMaterial()` | `id: Number` | Removes material by ID from the reactive store [sau_frontend/src/views/MaterialManagement.vue:349](). |

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:148-151](), [sau_frontend/src/views/MaterialManagement.vue:179-196](), [sau_frontend/src/views/MaterialManagement.vue:344-349]()

---

## API Integration

### Material API Module

The component uses the `materialApi` module from `sau_frontend/src/api/material.js`, which provides the following methods:

- `getAllMaterials()`: Fetches all uploaded files via `GET /getFiles` [sau_frontend/src/api/material.js:6-8]().
- `uploadMaterial(formData, onUploadProgress)`: Performs a multipart POST to `/uploadSave` [sau_frontend/src/api/material.js:11-14]().
- `deleteMaterial(id)`: Removes a file via `GET /deleteFile?id={id}` [sau_frontend/src/api/material.js:17-19]().
- `getMaterialPreviewUrl(filename)`: Generates a URL for the `/getFile` endpoint [sau_frontend/src/api/material.js:27-29]().

### HTTP Client (utils/request.js)

The API module relies on a centralized Axios wrapper `sau_frontend/src/utils/request.js`. 

- **Upload Configuration**: The `http.upload` helper explicitly sets `Content-Type: multipart/form-data` and attaches the `onUploadProgress` listener [sau_frontend/src/utils/request.js:90-97]().
- **Base URL**: The instance uses `import.meta.env.VITE_API_BASE_URL` or defaults to `http://localhost:5409` [sau_frontend/src/utils/request.js:6]().

**Sources:** [sau_frontend/src/api/material.js:1-30](), [sau_frontend/src/utils/request.js:1-100]()

---

## Delete Operation

### Delete Flow with Confirmation

The delete operation uses Element Plus's `ElMessageBox.confirm()` for user confirmation [sau_frontend/src/views/MaterialManagement.vue:333-341]():

```mermaid
sequenceDiagram
    participant User
    participant Table as "Material Table"
    participant Handler as "handleDelete()"
    participant Confirm as "ElMessageBox.confirm()"
    participant API as "materialApi.deleteMaterial()"
    participant Store as "appStore.removeMaterial()"
    
    User->>Table: Click "删除" button
    Table->>Handler: Pass material object
    Handler->>Confirm: Show confirmation dialog
    
    alt User confirms
        Confirm->>API: DELETE /deleteFile?id={id}
        API-->>Handler: Response {code: 200}
        Handler->>Store: removeMaterial(material.id)
        Handler->>User: ElMessage.success('删除成功')
    else User cancels
        Confirm-->>Handler: Promise rejected
        Handler->>User: No action
    end
```

**Sources:** [sau_frontend/src/views/MaterialManagement.vue:332-361]()

---

# Page: Frontend Build Configuration

# Frontend Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sau_frontend/.env.development](sau_frontend/.env.development)
- [sau_frontend/.env.production](sau_frontend/.env.production)
- [sau_frontend/index.html](sau_frontend/index.html)
- [sau_frontend/package.json](sau_frontend/package.json)
- [sau_frontend/src/styles/index.scss](sau_frontend/src/styles/index.scss)
- [sau_frontend/src/styles/reset.scss](sau_frontend/src/styles/reset.scss)
- [sau_frontend/src/styles/variables.scss](sau_frontend/src/styles/variables.scss)
- [sau_frontend/vite.config.js](sau_frontend/vite.config.js)

</details>



## Purpose and Scope

This document explains the frontend build configuration for the Vue.js application located in the `sau_frontend` directory. It covers the Vite build tool configuration, development server setup, environment-specific settings, code splitting strategy, and global styling infrastructure.

For information about the overall frontend architecture and view components, see [Frontend Application](#4).

---

## Build System Overview

The frontend utilizes **Vite** as its build tool, configured via [sau_frontend/vite.config.js:1-45](). Vite provides fast development server startup through native ES modules and optimized production builds using Rollup.

### Core Dependencies
The project relies on several key libraries defined in the package manifest [sau_frontend/package.json:12-25]():
- **Vue 3**: The core framework [sau_frontend/package.json:18]().
- **Element Plus**: UI component library [sau_frontend/package.json:15]().
- **Pinia**: State management [sau_frontend/package.json:16]().
- **Sass**: CSS preprocessor [sau_frontend/package.json:17]().
- **Axios**: HTTP client for API communication [sau_frontend/package.json:14]().

**Sources:** [sau_frontend/vite.config.js:1-45](), [sau_frontend/package.json:1-25]()

---

## Development and Proxy Setup

### Server Configuration
The development server is configured to run on port `5173` and automatically open the default browser upon startup [sau_frontend/vite.config.js:20-22]().

### API Proxying
To resolve Cross-Origin Resource Sharing (CORS) issues during local development, Vite is configured to proxy requests starting with `/api` to the backend Flask server [sau_frontend/vite.config.js:23-29]():

| Config Key | Value | Description |
| :--- | :--- | :--- |
| `target` | `http://localhost:5409` | The destination backend server [sau_frontend/vite.config.js:25](). |
| `changeOrigin` | `true` | Changes the origin of the host header to the target URL [sau_frontend/vite.config.js:26](). |
| `rewrite` | `path.replace(/^\/api/, '')` | Removes the `/api` prefix before sending to backend [sau_frontend/vite.config.js:27](). |

**Sources:** [sau_frontend/vite.config.js:20-30](), [sau_frontend/.env.development:5-8]()

---

## Global Styling Infrastructure

The application uses SCSS for styling, organized into variables and resets.

### Style Organization
- **Reset**: [sau_frontend/src/styles/reset.scss:1-119]() provides a standard CSS reset, removing default browser margins, padding, and list styles while setting `box-sizing: border-box`.
- **Variables**: [sau_frontend/src/styles/variables.scss:1-54]() defines the design system, including primary colors (`$primary-color: #409eff`), font sizes, and spacing tokens.
- **Global Entry**: [sau_frontend/src/styles/index.scss:1-121]() imports the reset and variables, and defines utility classes (e.g., `.flex-center`, `.m-4`).

### Vite Integration
Vite is configured to handle SCSS, though explicit `@use` syntax is preferred over automatic injection to maintain modern SCSS standards [sau_frontend/vite.config.js:13-19]().

**Sources:** [sau_frontend/src/styles/variables.scss:1-54](), [sau_frontend/src/styles/index.scss:1-121](), [sau_frontend/vite.config.js:13-19]()

---

## Environment Variables

The system uses `.env` files to manage environment-specific configurations. Vite exposes these via `import.meta.env`.

| Variable | Development (`.env.development`) | Production (`.env.production`) |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | `/api` [sau_frontend/.env.development:5]() | `http://localhost:5409` [sau_frontend/.env.production:5]() |
| `VITE_USE_MOCK` | `true` [sau_frontend/.env.development:11]() | `false` [sau_frontend/.env.production:8]() |
| `NODE_ENV` | `development` [sau_frontend/.env.development:2]() | `production` [sau_frontend/.env.production:2]() |

**Sources:** [sau_frontend/.env.development:1-11](), [sau_frontend/.env.production:1-8]()

---

## Production Build and Code Splitting

### Optimization Strategy
The production build is configured to output to the `dist` directory with source maps disabled for performance [sau_frontend/vite.config.js:31-33]().

### Manual Chunking
To optimize browser caching and reduce initial load times, the `rollupOptions` define a manual chunking strategy [sau_frontend/vite.config.js:35-43]():

```mermaid
graph TD
    subgraph "Bundle: dist/assets/"
        A["index-xxx.js (App Code)"]
        B["vue-xxx.js (Core)"]
        C["elementPlus-xxx.js (UI)"]
        D["utils-xxx.js (Network)"]
    end

    subgraph "Dependencies"
        B1["vue"]
        B2["vue-router"]
        B3["pinia"]
        C1["element-plus"]
        D1["axios"]
    end

    B1 & B2 & B3 --> B
    C1 --> C
    D1 --> D
```
**Diagram: Code Splitting Strategy**

- **vue**: Groups core framework logic (`vue`, `vue-router`, `pinia`) [sau_frontend/vite.config.js:38]().
- **elementPlus**: Isolates the heavy UI component library [sau_frontend/vite.config.js:39]().
- **utils**: Separates the HTTP client (`axios`) [sau_frontend/vite.config.js:40]().

**Sources:** [sau_frontend/vite.config.js:31-44]()

---

## Configuration Entity Map

The following diagram maps the build configuration entities to their functional roles within the Vite lifecycle.

```mermaid
graph LR
    subgraph "Vite Config (vite.config.js)"
        V_Alias["Alias: '@' -> 'src'"]
        V_Proxy["Proxy: '/api' -> 5409"]
        V_Chunk["manualChunks"]
    end

    subgraph "Environment Files"
        E_Dev[".env.development"]
        E_Prod[".env.production"]
    end

    subgraph "Build Output (dist/)"
        O_Index["index.html"]
        O_Assets["Assets (Chunks)"]
    end

    E_Dev -- "VITE_PORT" --> V_Proxy
    V_Alias -- "Resolve" --> O_Assets
    V_Proxy -- "Dev Server" --> O_Index
    V_Chunk -- "Rollup" --> O_Assets
    E_Prod -- "Base URL" --> O_Assets
```
**Diagram: Build Configuration Entity Map**

This map illustrates how path aliases defined in `resolve.alias` [sau_frontend/vite.config.js:9-11]() and proxy rules [sau_frontend/vite.config.js:23-29]() interact with the environment variables to produce the final `dist` output.

**Sources:** [sau_frontend/vite.config.js:1-45](), [sau_frontend/.env.development:1-11](), [sau_frontend/.env.production:1-8]()

---

# Page: Platform Uploaders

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

# Page: Douyin Uploader

# Douyin Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uploader/douyin_uploader/__init__.py](uploader/douyin_uploader/__init__.py)
- [uploader/douyin_uploader/main.py](uploader/douyin_uploader/main.py)

</details>



## Purpose and Scope

This document details the Douyin (抖音) video and note upload automation system, implemented in the `DouYinVideo` and `DouYinNote` classes. This uploader handles automated content publishing to Douyin's creator platform, including metadata input, thumbnail management, product link integration, scheduled publishing, dual-page version support, and AI content self-declaration.

For information about other platform uploaders, see [Platform Uploaders](). For backend API orchestration, see [Backend API](). For authentication and cookie management, see [Authentication and Cookie Management]().

---

## System Architecture

The Douyin uploader consists of three main functional areas: authentication/setup, the content classes (`DouYinVideo`, `DouYinNote`), and helper methods for specific browser interactions.

### Code Entity Space Bridge

```mermaid
graph TB
    subgraph "Authentication Module [main.py]"
        cookie_auth["cookie_auth()<br/>uploader/douyin_uploader/main.py:112-134"]
        douyin_setup["douyin_setup()<br/>uploader/douyin_uploader/main.py:137-147"]
        douyin_cookie_gen["douyin_cookie_gen()<br/>uploader/douyin_uploader/main.py:185-236"]
    end
    
    subgraph "Content Classes [main.py]"
        DouYinVideo["class DouYinVideo<br/>main.py:270-557"]
        DouYinNote["class DouYinNote<br/>main.py:560-610"]
    end
    
    subgraph "Low-Level Interaction"
        native_click["_native_click()<br/>main.py:50-89"]
        save_qrcode["_save_douyin_qrcode()<br/>main.py:185-200"]
        extract_src["_extract_douyin_qrcode_src()<br/>main.py:150-182"]
    end
    
    subgraph "Feature Methods [DouYinVideo]"
        set_schedule["set_schedule_time_douyin()<br/>main.py:284-298"]
        set_thumbnail["set_thumbnail()<br/>main.py:431-448"]
        set_product["set_product_link()<br/>main.py:500-553"]
        handle_dialog["handle_product_dialog()<br/>main.py:464-498"]
        set_collection["set_collection()<br/>main.py:321-343"]
    end
    
    douyin_setup --> cookie_auth
    douyin_setup --> douyin_cookie_gen
    douyin_cookie_gen --> extract_src
    douyin_cookie_gen --> save_qrcode
    
    DouYinVideo --> native_click
    DouYinVideo --> set_schedule
    DouYinVideo --> set_thumbnail
    DouYinVideo --> set_product
    DouYinVideo --> set_collection
    
    set_product --> handle_dialog
```

**Sources**: [uploader/douyin_uploader/main.py:1-610]()

---

## Authentication System

### Cookie Validation
The `cookie_auth` function verifies stored cookies by attempting to navigate to the upload page. It detects invalid sessions by checking for "手机号登录" (Phone Login) or "扫码登录" (QR Code Login) text [uploader/douyin_uploader/main.py:125-128]().

### QR Code Generation and Login
The system uses a sophisticated QR code extraction mechanism to support headless login:
1. **Extraction**: `_extract_douyin_qrcode_src` polls multiple CSS selectors (e.g., `#animate_qrcode_container`, `img[aria-label="二维码"]`) to find the base64 QR data [uploader/douyin_uploader/main.py:161-182]().
2. **Native Simulation**: Douyin's verification components require "human-like" interaction. `_native_click` simulates a full event sequence: `pointerover`, `pointerenter`, `pointerdown`, `mousedown`, `pointerup`, `mouseup`, and `click` [uploader/douyin_uploader/main.py:75-86]().
3. **Storage**: Once the user scans, `douyin_cookie_gen` waits for the URL to change to `creator-micro/content/upload` before saving the `storage_state` [uploader/douyin_uploader/main.py:228-232]().

**Sources**: [uploader/douyin_uploader/main.py:50-89](), [uploader/douyin_uploader/main.py:150-236]()

---

## Content Classes

### DouYinVideo
The primary class for video uploads. It inherits from `BaseVideoUploader` [uploader/douyin_uploader/main.py:270]().

| Attribute | Type | Description |
|-----------|------|-------------|
| `title` | `str` | Video title (truncated to 30 chars for UI) |
| `file_path` | `str` | Local path to MP4 file |
| `tags` | `list` | List of hashtags |
| `publish_date` | `datetime` | Scheduled time (0 for immediate) |
| `productLink` | `str` | Optional shopping link |
| `collection_name` | `str` | Name of the Douyin collection to add to |
| `is_ai` | `bool` | Self-declaration for AI-generated content |

### DouYinNote
A specialized class for "Note" (image/text) content. It currently acts as a wrapper that calls the video upload workflow but could be extended for image-specific logic [uploader/douyin_uploader/main.py:560-610]().

**Sources**: [uploader/douyin_uploader/main.py:270-282](), [uploader/douyin_uploader/main.py:560-610]()

---

## Upload Workflow

The `upload` method handles the complex multi-step process of publishing.

### Dual-Page Handling
Douyin serves different page versions (`version_1` and `version_2`). The system detects this by polling for specific URL patterns after file selection:
- **V1**: `creator-micro/content/publish` [uploader/douyin_uploader/main.py:372]()
- **V2**: `creator-micro/content/post/video` [uploader/douyin_uploader/main.py:377]()

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> FileSelection
    FileSelection --> VersionDetection: "Set input file"
    VersionDetection --> MetadataInput: "V1 or V2 Detected"
    
    state MetadataInput {
        [*] --> FillTitle
        FillTitle --> AddTags
        AddTags --> AI_Declaration
        AI_Declaration --> CollectionSelection
    }
    
    MetadataInput --> UploadProgress: "Wait for '重新上传' button"
    UploadProgress --> ProductLink: "if productLink provided"
    UploadProgress --> Thumbnail: "if no productLink"
    
    ProductLink --> Thumbnail
    Thumbnail --> Schedule: "if publish_date != 0"
    Schedule --> PublishClick
    PublishClick --> Success: "URL contains content/manage"
```

**Sources**: [uploader/douyin_uploader/main.py:356-429]()

---

## Key Features

### AI Content Self-Declaration
If `is_ai` is True, the uploader searches for the AI declaration switch. It uses a specific locator for the switch and clicks the native control if not already checked [uploader/douyin_uploader/main.py:402-408]().

### Collection Management
The `set_collection` method allows adding the video to a specific creator collection:
1. Clicks the collection dropdown [uploader/douyin_uploader/main.py:326]().
2. Types the `collection_name` into the search input [uploader/douyin_uploader/main.py:330]().
3. Selects the first matching result from the `semi-select-option` list [uploader/douyin_uploader/main.py:334-340]().

### Product Link Integration
This is the most complex interaction, involving a modal dialog:
1. Navigates the "添加标签" (Add Tag) dropdown to select "购物车" (Shopping Cart) [uploader/douyin_uploader/main.py:507-512]().
2. Pastes the `product_link` and clicks "添加链接" [uploader/douyin_uploader/main.py:516-520]().
3. In `handle_product_dialog`, it fills the "商品短标题" (Short Title) and clicks "完成编辑" only if the button is not disabled [uploader/douyin_uploader/main.py:476-492]().

### Thumbnail Upload
Custom thumbnails are uploaded by clicking "选择封面" (Select Cover), navigating to "设置竖封面" (Set Vertical Cover), and using a hidden file input [uploader/douyin_uploader/main.py:431-448]().

**Sources**: [uploader/douyin_uploader/main.py:321-343](), [uploader/douyin_uploader/main.py:402-408](), [uploader/douyin_uploader/main.py:431-448](), [uploader/douyin_uploader/main.py:464-553]()

---

## Interaction Logic Summary

| Task | Method / Logic | Source |
|------|----------------|--------|
| **Title Input** | Attempts `locator('.notranslate')` with backspace/type sequence | [main.py:388-393]() |
| **Tag Input** | Types `#tag` into `.zone-container` followed by `Space` | [main.py:397-401]() |
| **Scheduling** | Formats date as `%Y-%m-%d %H:%M` and types into `.semi-input` | [main.py:80-94]() |
| **Native Click** | Dispatches `PointerEvent` and `MouseEvent` for bot evasion | [main.py:50-89]() |
| **Syncing** | Toggles Toutiao/Xigua sync via `semi-switch-checked` class check | [main.py:416-422]() |

**Sources**: [uploader/douyin_uploader/main.py:50-422]()

---

# Page: Tencent (WeChat Channels) Uploader

# Tencent (WeChat Channels) Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_tencent_cookie.py](examples/get_tencent_cookie.py)
- [examples/upload_video_to_tencent.py](examples/upload_video_to_tencent.py)
- [tests/test_douyin_declaration.py](tests/test_douyin_declaration.py)
- [tests/test_sau_browser_cli.py](tests/test_sau_browser_cli.py)
- [tests/test_tencent_verification_dialog.py](tests/test_tencent_verification_dialog.py)
- [uploader/tencent_uploader/__init__.py](uploader/tencent_uploader/__init__.py)
- [uploader/tencent_uploader/main.py](uploader/tencent_uploader/main.py)

</details>



## Purpose and Scope

This document details the **Tencent Uploader** module, which automates video and image-text (note) uploads to WeChat Channels (微信视频号). The module is implemented via the `TencentVideo` and `TencentNote` classes. It handles platform-specific requirements including short title formatting (6-16 character constraint), real-time verification dialogs, collection management, original content category selection, and scheduled publishing.

**Sources**: [uploader/tencent_uploader/main.py:1-28]()

---

## Class Structure and Implementation

The uploader uses a hierarchical class structure where `TencentVideo` and `TencentNote` inherit from `TencentBaseUploader`, which in turn inherits from the system-wide `BaseVideoUploader`.

### Code Entity Space Mapping

```mermaid
classDiagram
    class BaseVideoUploader {
        <<Abstract>>
        +validate_title()
        +validate_file_path()
    }
    class TencentBaseUploader {
        +publish_date
        +account_file
        +wait_for_realtime_verification(page, qr_path)
    }
    class TencentVideo {
        +title: str
        +file_path: str
        +short_title: str
        +category: str
        +tencent_upload_video()
    }
    class TencentNote {
        +title: str
        +image_paths: list
        +note: str
        +tencent_upload_note()
    }

    BaseVideoUploader <|-- TencentBaseUploader
    TencentBaseUploader <|-- TencentVideo
    TencentBaseUploader <|-- TencentNote
```

**Sources**: [uploader/tencent_uploader/main.py:18-21](), [uploader/tencent_uploader/main.py:440-442](), [uploader/tencent_uploader/main.py:482-485]()

---

## Short Title Formatting

WeChat Channels enforces strict "Short Title" (短标题) requirements: 6-16 characters/Chinese characters. The `format_str_for_short_title` function implements this logic.

### Formatting Algorithm
1. **Character Filtering**: Only alphanumeric characters and a specific set of allowed special characters (`《》“”:+?%°`) are preserved [uploader/tencent_uploader/main.py:98-100]().
2. **Length Enforcement**:
   - If length > 15, it is truncated [uploader/tencent_uploader/main.py:104-105]().
   - If length < 7, it is padded with "，精彩内容分享" to reach the minimum threshold [uploader/tencent_uploader/main.py:106-109]().

**Sources**: [uploader/tencent_uploader/main.py:97-111]()

---

## Authentication and QR Handling

The uploader uses Playwright's `storage_state` for cookie management but includes robust fallbacks for expired sessions.

### Login and Verification Flow

```mermaid
sequenceDiagram
    participant CLI as sau_cli.py
    participant Setup as tencent_setup()
    participant Auth as cookie_auth()
    participant Browser as Playwright (Chromium)
    participant QR as utils/login_qrcode.py

    CLI->>Setup: Action: login
    Setup->>Auth: Check existing cookies
    Auth->>Browser: Navigate to TENCENT_UPLOAD_URL
    alt Cookie Expired
        Browser-->>Auth: Redirect to login.html
        Auth-->>Setup: return False
        Setup->>Browser: Launch Headed Browser
        Browser->>QR: _extract_tencent_qrcode_src()
        QR-->>Setup: Data URL
        Setup->>QR: print_terminal_qrcode()
        Note over Setup: User scans QR on phone
        Browser->>Setup: Storage State Updated
    else Cookie Valid
        Auth-->>Setup: return True
    end
```

**Sources**: [uploader/tencent_uploader/main.py:114-145](), [uploader/tencent_uploader/main.py:148-212](), [uploader/tencent_uploader/main.py:220-275]()

---

## Real-time Verification Dialog Handling

During the publishing process, WeChat may trigger a security verification dialog (`weui-desktop-dialog__wrp`) requiring the administrator to scan a QR code.

### Implementation: `wait_for_realtime_verification`
This method polls the page for the verification dialog. If detected, it:
1. Extracts the QR code image from the dialog [tests/test_tencent_verification_dialog.py:16-20]().
2. Saves it to a local path (`qr_path`) [tests/test_tencent_verification_dialog.py:30-35]().
3. Blocks execution until the dialog is dismissed (indicating the user has scanned and verified) [tests/test_tencent_verification_dialog.py:25-36]().

**Sources**: [tests/test_tencent_verification_dialog.py:9-42]()

---

## Video Upload Workflow (`TencentVideo`)

The `tencent_upload_video` method orchestrates the full automation flow for video content.

### Workflow Stages

| Stage | Function/Action | Description |
| :--- | :--- | :--- |
| **Initialization** | `tencent_setup` | Ensures valid cookies before starting [uploader/tencent_uploader/main.py:301-305](). |
| **File Upload** | `set_input_files` | Locates the `input[type="file"]` and uploads the video [uploader/tencent_uploader/main.py:321-322](). |
| **Metadata** | `fill_title_and_tags` | Enters the main description and hashtags into the `input-editor` [uploader/tencent_uploader/main.py:326](). |
| **Short Title** | `format_str_for_short_title` | Applies the 6-16 character logic to the short title field [uploader/tencent_uploader/main.py:97-111](). |
| **Scheduling** | `TENCENT_PUBLISH_STRATEGY_SCHEDULED` | If a `publish_date` is provided, navigates the Ant Design-style date picker [examples/upload_video_to_tencent.py:44-61](). |
| **Completion** | `wait_for_upload_complete` | Monitors the "Publish" button state until the upload progress finishes [examples/upload_video_to_tencent.py:4-8](). |

**Sources**: [uploader/tencent_uploader/main.py:301-340](), [examples/upload_video_to_tencent.py:1-9]()

---

## Image-Text (Note) Workflow (`TencentNote`)

The `TencentNote` class handles the "Note" (图文) mode, which allows uploading multiple images with a description.

### Key Methods
- **Mode Switching**: Navigates the UI to toggle from video upload to note upload mode.
- **Image Upload**: Iterates through `image_paths` to upload up to the platform limit [examples/upload_video_to_tencent.py:64-70]().
- **Draft Support**: Uses the `is_draft` flag to save the content as a draft instead of publishing immediately [examples/upload_video_to_tencent.py:79]().

**Sources**: [uploader/tencent_uploader/main.py:482-510](), [examples/upload_video_to_tencent.py:64-81]()

---

## CLI Integration

The Tencent uploader is integrated into the `sau_cli.py` tool, allowing for command-line based publishing.

### Supported CLI Arguments
- `--file`: Path to the video file.
- `--title`: The main title.
- `--short-title`: (Optional) Overrides the auto-generated short title.
- `--thumbnail-landscape` / `--thumbnail-portrait`: Support for dual-aspect ratio thumbnails [tests/test_sau_browser_cli.py:103-132]().
- `--publish-date`: ISO format string for scheduling.

**Sources**: [tests/test_sau_browser_cli.py:103-132](), [sau_cli.py:8-15]()

---

# Page: TikTok Uploader

# TikTok Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_tk_cookie.py](examples/get_tk_cookie.py)
- [examples/upload_video_to_tiktok.py](examples/upload_video_to_tiktok.py)
- [media/show/tkupload.gif](media/show/tkupload.gif)
- [media/tk_login.png](media/tk_login.png)
- [uploader/tk_uploader/main.py](uploader/tk_uploader/main.py)
- [uploader/tk_uploader/main_chrome.py](uploader/tk_uploader/main_chrome.py)
- [uploader/tk_uploader/tk_config.py](uploader/tk_uploader/tk_config.py)
- [uploader/xhs_uploader/main.py](uploader/xhs_uploader/main.py)
- [videos/demo.png](videos/demo.png)

</details>



## Purpose and Scope

This document describes the TikTok uploader implementation, which automates video uploads to TikTok's creator studio using Playwright browser automation. The uploader handles authentication, video uploading, metadata configuration (title, tags, thumbnails), scheduled publishing, and multi-browser support.

For information about other platform uploaders, see:
- Douyin (抖音) uploader: [5.1]()
- Tencent (视频号) uploader: [5.2]()
- Xiaohongshu (小红书) uploader: [5.4]()
- Platform uploader architecture overview: [5]()

## Overview

The TikTok uploader provides two implementations with different browser engines:

| Implementation | Browser | File Path | Features |
|----------------|---------|-----------|----------|
| Chrome-based | Chromium | `uploader/tk_uploader/main_chrome.py` | Full feature set including thumbnails, video ID extraction, configurable browser path |
| Firefox-based | Firefox | `uploader/tk_uploader/main.py` | Core features without thumbnail support |

Both implementations use cookie-based authentication with Playwright storage states and support scheduled publishing, tag management, and automatic language configuration.

**Sources:** [uploader/tk_uploader/main_chrome.py:1-309](), [uploader/tk_uploader/main.py:1-267]()

## Architecture Components

### System Entity Mapping
This diagram maps natural language concepts to the specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Authentication Layer"
        tiktok_setup["tiktok_setup()<br/>Entry point for auth setup"]
        cookie_auth["cookie_auth()<br/>Validates existing cookies"]
        get_tiktok_cookie["get_tiktok_cookie()<br/>Interactive login flow"]
    end
    
    subgraph "TiktokVideo Class"
        constructor["__init__()<br/>title, file_path, tags,<br/>publish_date, account_file,<br/>thumbnail_path"]
        main_method["main()<br/>Async entry point"]
        upload_method["upload(playwright)<br/>Main upload orchestration"]
    end
    
    subgraph "Upload Workflow Methods"
        change_language["change_language()<br/>Set interface to English"]
        choose_base_locator["choose_base_locator()<br/>Detect iframe vs direct page"]
        add_title_tags["add_title_tags()<br/>Input title and hashtags"]
        detect_upload_status["detect_upload_status()<br/>Monitor upload progress"]
        upload_thumbnails["upload_thumbnails()<br/>Upload custom cover"]
        set_schedule_time["set_schedule_time()<br/>Configure publish date"]
        click_publish["click_publish()<br/>Publish video"]
        get_last_video_id["get_last_video_id()<br/>Extract video ID"]
    end
    
    subgraph "Error Handling"
        handle_upload_error["handle_upload_error()<br/>Retry failed uploads"]
    end
    
    subgraph "Configuration"
        conf["conf.py<br/>LOCAL_CHROME_PATH<br/>LOCAL_CHROME_HEADLESS"]
        tk_config["tk_uploader/tk_config.py<br/>Tk_Locator class"]
    end
    
    subgraph "External Dependencies"
        playwright["Playwright<br/>Browser automation"]
        storage_state["Storage State JSON<br/>Cookie persistence"]
    end
    
    tiktok_setup --> cookie_auth
    cookie_auth --> storage_state
    tiktok_setup --> get_tiktok_cookie
    get_tiktok_cookie --> storage_state
    
    constructor --> conf
    constructor --> storage_state
    main_method --> upload_method
    
    upload_method --> playwright
    upload_method --> change_language
    upload_method --> choose_base_locator
    upload_method --> add_title_tags
    upload_method --> detect_upload_status
    upload_method --> upload_thumbnails
    upload_method --> set_schedule_time
    upload_method --> click_publish
    upload_method --> get_last_video_id
    
    detect_upload_status --> handle_upload_error
    choose_base_locator --> tk_config
```

**Sources:** [uploader/tk_uploader/main_chrome.py:16-309](), [uploader/tk_uploader/main.py:15-267](), [uploader/tk_uploader/tk_config.py:2-4]()

## Authentication and Setup

### Cookie Validation

The `cookie_auth()` function validates existing cookie files by navigating to the TikTok Studio upload page and checking for login prompts:

```mermaid
sequenceDiagram
    participant Caller
    participant cookie_auth
    participant Playwright
    participant TikTok
    
    Caller->>cookie_auth: cookie_auth(account_file)
    cookie_auth->>Playwright: Launch browser (headless)
    cookie_auth->>Playwright: Load storage_state from account_file
    cookie_auth->>TikTok: Navigate to /tiktokstudio/upload?lang=en
    TikTok-->>cookie_auth: Page loaded
    cookie_auth->>TikTok: Query select elements
    alt Login prompt found
        TikTok-->>cookie_auth: Select element with tiktok-*-SelectFormContainer
        cookie_auth-->>Caller: False (cookie expired)
    else No login prompt
        cookie_auth-->>Caller: True (cookie valid)
    end
```

The validation logic checks for `select` elements with class names matching the pattern `tiktok-.*-SelectFormContainer.*`, which indicates a login prompt is displayed [uploader/tk_uploader/main_chrome.py:26-39]().

### Setup Function

The `tiktok_setup()` function serves as the entry point for authentication setup:

```python
# Usage pattern:
async def tiktok_setup(account_file, handle=False):
    account_file = get_absolute_path(account_file, "tk_uploader")
    if not os.path.exists(account_file) or not await cookie_auth(account_file):
        if not handle:
            return False
        await get_tiktok_cookie(account_file)
    return True
```

Parameters:
- `account_file`: Path to the storage state JSON file.
- `handle`: If `True`, triggers interactive login flow when cookies are invalid.

**Sources:** [uploader/tk_uploader/main_chrome.py:42-49](), [uploader/tk_uploader/main.py:41-48]()

### Interactive Login Flow

The `get_tiktok_cookie()` function provides manual authentication through browser pause:

| Step | Action | Implementation |
|------|--------|----------------|
| 1 | Launch browser with English locale | `args: ['--lang en-GB']` |
| 2 | Navigate to login page | `https://www.tiktok.com/login?lang=en` |
| 3 | Pause for manual login | `await page.pause()` |
| 4 | User authenticates via UI | Manual interaction |
| 5 | Save storage state | `await context.storage_state(path=account_file)` |

This approach allows users to log in using any method (phone, email, QR code) supported by TikTok's web interface [uploader/tk_uploader/main_chrome.py:52-70]().

**Sources:** [uploader/tk_uploader/main_chrome.py:52-70](), [uploader/tk_uploader/main.py:51-69]()

## TiktokVideo Class

### Class Structure

The `TiktokVideo` class encapsulates all upload logic:

```python
class TiktokVideo(object):
    def __init__(self, title, file_path, tags, publish_date, account_file, thumbnail_path=None):
        self.title = title                    # Video title text
        self.file_path = file_path            # Path to video file
        self.tags = tags                      # List of hashtags (without #)
        self.publish_date = publish_date      # datetime object or 0 for immediate
        self.thumbnail_path = thumbnail_path  # Path to thumbnail image (Chrome only)
        self.account_file = account_file      # Path to storage_state JSON
        self.local_executable_path = LOCAL_CHROME_PATH  # Chrome binary path
        self.headless = LOCAL_CHROME_HEADLESS # Headless mode flag
        self.locator_base = None              # Page or FrameLocator
```

The Chrome version includes `thumbnail_path` and `local_executable_path` parameters not present in the Firefox version [uploader/tk_uploader/main_chrome.py:73-83]().

### Main Entry Point

The `main()` method provides the async entry point:

```python
async def main(self):
    async with async_playwright() as playwright:
        await self.upload(playwright)
```

This method is typically called from external orchestration code or example scripts [uploader/tk_uploader/main_chrome.py:307-309]().

**Sources:** [uploader/tk_uploader/main_chrome.py:73-83](), [uploader/tk_uploader/main.py:72-81](), [examples/upload_video_to_tiktok.py:30-30]()

## Upload Workflow

### Upload Method Sequence

```mermaid
sequenceDiagram
    participant upload
    participant Browser
    participant TikTok_Page
    participant Helper_Methods
    
    upload->>Browser: Launch chromium/firefox with storage_state
    upload->>Helper_Methods: change_language(page)
    Helper_Methods->>TikTok_Page: Set interface to English
    
    upload->>TikTok_Page: Navigate to /tiktokstudio/upload
    upload->>Helper_Methods: choose_base_locator(page)
    Note over Helper_Methods: Detect iframe vs direct page
    
    upload->>TikTok_Page: Click "Select video" button
    upload->>Browser: Upload file via file chooser
    
    upload->>Helper_Methods: add_title_tags(page)
    Note over Helper_Methods: Input title and hashtags
    
    upload->>Helper_Methods: detect_upload_status(page)
    Note over Helper_Methods: Poll until upload complete
    
    alt Thumbnail provided
        upload->>Helper_Methods: upload_thumbnails(page)
    end
    
    alt Scheduled publish
        upload->>Helper_Methods: set_schedule_time(page, publish_date)
    end
    
    upload->>Helper_Methods: click_publish(page)
    Note over Helper_Methods: Wait for redirect to /content
    
    upload->>Helper_Methods: get_last_video_id(page)
    Helper_Methods-->>upload: Return video ID
    
    upload->>Browser: Save updated storage_state
```

The `upload()` method orchestrates the entire upload process [uploader/tk_uploader/main_chrome.py:149-197]().

**Sources:** [uploader/tk_uploader/main_chrome.py:149-197](), [uploader/tk_uploader/main.py:144-185]()

### Language Configuration

The `change_language()` method ensures the TikTok interface is set to English before upload:

```mermaid
graph LR
    A["Navigate to<br/>tiktok.com"] --> B["Check nav-more-menu text"]
    B -->|"Already 'More'"| E["Return (skip)"]
    B -->|"Other language"| C["Click nav-more-menu"]
    C --> D["Click language-select"]
    D --> F["Select 'English (US)'"]
```

This step is critical because the uploader's locators and text selectors assume an English interface [uploader/tk_uploader/main_chrome.py:243-254]().

**Sources:** [uploader/tk_uploader/main_chrome.py:243-254]()

### Iframe Detection

The `choose_base_locator()` method handles TikTok's two page layouts by checking for the existence of an iframe with attribute `data-tt="Upload_index_iframe"` [uploader/tk_uploader/main_chrome.py:301-301]().

| Layout Type | Detection | Locator Base | Notes |
|-------------|-----------|--------------|-------|
| Iframe-based | `iframe[data-tt="Upload_index_iframe"]` exists | `page.frame_locator(Tk_Locator.tk_iframe)` | Older TikTok Studio version |
| Direct page | No iframe found | `page.locator(Tk_Locator.default)` | Current TikTok Studio version |

After detection, `self.locator_base` is used for all subsequent element queries [uploader/tk_uploader/main_chrome.py:300-305]().

**Sources:** [uploader/tk_uploader/main_chrome.py:300-305](), [uploader/tk_uploader/main.py:257-262](), [uploader/tk_uploader/tk_config.py:3-4]()

## Title and Tag Input

### Text Entry Workflow

The `add_title_tags()` method uses keyboard automation for text entry into the `div.public-DraftEditor-content` container [uploader/tk_uploader/main_chrome.py:202-202]().

```mermaid
graph TB
    A["Click editor<br/>div.public-DraftEditor-content"] --> B["Press End"]
    B --> C["Select All<br/>Ctrl+A"]
    C --> D["Delete selection"]
    D --> E["Insert title text"]
    E --> F["Press Enter"]
    F --> G["Loop through tags"]
    
    G --> H["Press End"]
    H --> I["Insert '#' + tag + ' '"]
    I --> J["Press Space"]
    J --> K["Press Backspace"]
    K --> L["Press End"]
    L -->|Next tag| G
    L -->|Done| M["Complete"]
```

The method uses a combination of keyboard shortcuts and text insertion to populate the caption field. The `Space` + `Backspace` sequence ensures hashtag suggestions are properly dismissed [uploader/tk_uploader/main_chrome.py:199-230]().

**Sources:** [uploader/tk_uploader/main_chrome.py:199-230](), [uploader/tk_uploader/main.py:187-218]()

## Scheduled Publishing

### Schedule Time Configuration

The `set_schedule_time()` method configures future publish dates. TikTok requires scheduled times in 5-minute intervals, so the method rounds minutes using `correct_minute = int(publish_date.minute / 5)` [uploader/tk_uploader/main_chrome.py:124]().

```mermaid
graph TB
    A["Click Schedule radio button"] --> B["Click date input box"]
    B --> C["Parse calendar month"]
    
    C --> D{Month matches<br/>target month?}
    D -->|No| E["Click arrow<br/>to change month"]
    E --> C
    D -->|Yes| F["Select day from calendar"]
    
    F --> G["Click time input box"]
    G --> H["Round minutes to 5-min interval"]
    H --> I["Select hour from picker"]
    I --> J["Wait 1 second"]
    J --> K["Select minute from picker"]
```

### Schedule Components

| Component | Selector Pattern | Function |
|-----------|-----------------|----------|
| Schedule toggle | `get_by_label('Schedule')` | Enables scheduling mode [uploader/tk_uploader/main_chrome.py:86]() |
| Date picker | `div.scheduled-picker div.TUXInputBox` | Date selection input [uploader/tk_uploader/main_chrome.py:93-94]() |
| Calendar | `div.calendar-wrapper` | Month/day navigation [uploader/tk_uploader/main_chrome.py:96]() |
| Hour selector | `span.tiktok-timepicker-left:has-text('{hour}')` | Hour selection [uploader/tk_uploader/main_chrome.py:127]() |
| Minute selector | `span.tiktok-timepicker-right:has-text('{minute}')` | Minute selection [uploader/tk_uploader/main_chrome.py:128]() |

**Sources:** [uploader/tk_uploader/main_chrome.py:85-139](), [uploader/tk_uploader/main.py:83-134]()

## Thumbnail Upload

### Thumbnail Upload Process (Chrome Only)

The `upload_thumbnails()` method is only available in the Chrome implementation. It triggers the file chooser by clicking the `.upload-image-upload-area` element within the cover edit panel [uploader/tk_uploader/main_chrome.py:234-236]().

```python
async def upload_thumbnails(self, page):
    await self.locator_base.locator(".cover-container").click()
    await self.locator_base.locator(".cover-edit-container >> text=Upload cover").click()
    async with page.expect_file_chooser() as fc_info:
        await self.locator_base.locator(".upload-image-upload-area").click()
        file_chooser = await fc_info.value
        await file_chooser.set_files(self.thumbnail_path)
    await self.locator_base.locator('div.cover-edit-panel:not(.hide-panel)').get_by_role(
        "button", name="Confirm").click()
    await page.wait_for_timeout(3000)  # Wait for thumbnail processing
```

**Sources:** [uploader/tk_uploader/main_chrome.py:232-241]()

## Upload Monitoring and Publishing

### Upload Status Detection

The `detect_upload_status()` method polls the upload progress by checking the status of the "Post" button [uploader/tk_uploader/main_chrome.py:281-298]().

```mermaid
graph TB
    A["Start polling loop"] --> B["Check Post button disabled attribute"]
    
    B -->|disabled=None| C["Upload complete"]
    B -->|disabled=true| D["Log 'uploading...'"]
    D --> E["Sleep 2 seconds"]
    
    E --> F{Error button visible?}
    F -->|Yes| G["Call handle_upload_error()"]
    F -->|No| A
    
    G --> A
```

### Error Recovery

The `handle_upload_error()` method retries failed uploads by triggering the file chooser again on the `button[aria-label="Select file"]` element [uploader/tk_uploader/main_chrome.py:143-145]().

**Sources:** [uploader/tk_uploader/main_chrome.py:141-147](), [uploader/tk_uploader/main_chrome.py:281-298]()

### Publish Click and Video ID Extraction

The `click_publish()` method handles the final publish action. In the Chrome implementation, it waits for a redirect to `https://www.tiktok.com/tiktokstudio/content` [uploader/tk_uploader/main_chrome.py:265-265]().

The Chrome implementation extracts the published video ID from the content table:

```python
async def get_last_video_id(self, page):
    await page.wait_for_selector('div[data-tt="components_PostTable_Container"]')
    video_list_locator = self.locator_base.locator(
        'div[data-tt="components_PostTable_Container"] div[data-tt="components_PostInfoCell_Container"] a')
    if await video_list_locator.count():
        first_video_obj = await video_list_locator.nth(0).get_attribute('href')
        video_id = re.search(r'video/(\d+)', first_video_obj).group(1) if first_video_obj else None
        return video_id
```

**Sources:** [uploader/tk_uploader/main_chrome.py:256-278](), [uploader/tk_uploader/main.py:220-239]()

## Multi-Browser Support

### Browser-Specific Implementations

The TikTok uploader provides two separate implementations:

| Feature | Chrome (main_chrome.py) | Firefox (main.py) |
|---------|------------------------|-------------------|
| Browser engine | `playwright.chromium` [150] | `playwright.firefox` [145] |
| Executable path | `LOCAL_CHROME_PATH` [150] | Default system path |
| Thumbnail upload | ✅ Supported | ❌ Not supported |
| Video ID extraction | ✅ Supported | ❌ Not supported |
| Language change | ✅ Before upload | ❌ Not implemented |
| Success detection | URL redirect | Modal visibility |

**Sources:** [uploader/tk_uploader/main_chrome.py:150-151](), [uploader/tk_uploader/main.py:145-146]()

## Configuration and Dependencies

### Configuration Parameters

The TikTok uploader relies on the following configuration from `conf.py`:

| Parameter | Type | Usage |
|-----------|------|-------|
| `LOCAL_CHROME_PATH` | str | Path to Chrome/Chromium executable [uploader/tk_uploader/main_chrome.py:81]() |
| `LOCAL_CHROME_HEADLESS` | bool | Run browser in headless mode [uploader/tk_uploader/main_chrome.py:82]() |

### External Dependencies

| Dependency | Purpose |
|------------|---------|
| `playwright.async_api` | Browser automation framework [uploader/tk_uploader/main_chrome.py:5]() |
| `utils.base_social_media` | `set_init_script()` for anti-detection [uploader/tk_uploader/main_chrome.py:11]() |
| `utils.files_times` | `get_absolute_path()` and metadata extraction [uploader/tk_uploader/main_chrome.py:12]() |
| `utils.log` | `tiktok_logger` for structured logging [uploader/tk_uploader/main_chrome.py:13]() |

**Sources:** [uploader/tk_uploader/main_chrome.py:5-13](), [uploader/tk_uploader/tk_config.py:2-4]()

---

# Page: Xiaohongshu (XHS) Uploader

# Xiaohongshu (XHS) Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_xiaohongshu_cookie.py](examples/get_xiaohongshu_cookie.py)
- [examples/upload_video_to_xiaohongshu.py](examples/upload_video_to_xiaohongshu.py)
- [tests/test_xiaohongshu_uploader.py](tests/test_xiaohongshu_uploader.py)
- [uploader/xhs_uploader/__init__.py](uploader/xhs_uploader/__init__.py)
- [uploader/xhs_uploader/xhs_login_qrcode.py](uploader/xhs_uploader/xhs_login_qrcode.py)
- [uploader/xiaohongshu_uploader/__init__.py](uploader/xiaohongshu_uploader/__init__.py)
- [uploader/xiaohongshu_uploader/main.py](uploader/xiaohongshu_uploader/main.py)

</details>



## Purpose and Scope

This document details the Xiaohongshu (XHS) Uploader module, which enables automated video and image note uploads to the Xiaohongshu platform (also known as Little Red Book). The module supports two primary classes: `XiaoHongShuVideo` for video content and `XiaoHongShuNote` for image-based notes. It handles browser automation via Patchright, QR code-based authentication, local/remote signing mechanisms, topic suggestions, and scheduled publishing.

For information about other platform uploaders, see [Platform Uploaders]().

## System Architecture

The XHS Uploader is implemented primarily in `uploader/xiaohongshu_uploader/main.py`, inheriting from `BaseVideoUploader`. It utilizes Patchright for browser-based automation, allowing it to bypass complex anti-bot measures by simulating real user interactions.

### XHS Uploader Entity Mapping

This diagram bridges the natural language concepts to the specific code entities used in the implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VideoUpload["Video Uploading"]
        ImageNote["Image/Note Uploading"]
        AuthFlow["Authentication Flow"]
        SignMech["Signing Mechanism"]
    end

    subgraph "Code Entity Space"
        XHSVideo["XiaoHongShuVideo Class"]
        XHSNote["XiaoHongShuNote Class"]
        XHSSetup["xiaohongshu_setup Function"]
        CookieAuth["cookie_auth Function"]
        JSClick["_js_click_by_text Function"]
    end

    VideoUpload --- XHSVideo
    ImageNote --- XHSNote
    AuthFlow --- XHSSetup
    AuthFlow --- CookieAuth
    SignMech --- JSClick
```

Sources: [uploader/xiaohongshu_uploader/main.py:189-192](), [uploader/xiaohongshu_uploader/main.py:532-535](), [uploader/xiaohongshu_uploader/main.py:688-691]()

### Integration and Data Flow

```mermaid
graph TD
    subgraph "Browser Automation (Patchright)"
        Page["Page Object"]
        InitScript["set_init_script"]
    end

    subgraph "XHS Uploader Logic"
        Uploader["XiaoHongShuVideo / XiaoHongShuNote"]
        Validator["validate_upload_args"]
        Publisher["xiaohongshu_publish"]
    end

    subgraph "External Config & Utils"
        Env["SAU_XHS_CREATOR_BASE_URL"]
        QRUtils["utils.login_qrcode"]
        Base["BaseVideoUploader"]
    end

    Uploader -- inherits --> Base
    Uploader --> Validator
    Validator --> Publisher
    Publisher --> Page
    InitScript --> Page
    Env --> Publisher
    Publisher --> QRUtils
```

Sources: [uploader/xiaohongshu_uploader/main.py:15-22](), [uploader/xiaohongshu_uploader/main.py:188-192](), [uploader/xiaohongshu_uploader/main.py:25-40]()

## Authentication System

The XHS Uploader uses a dual-layered authentication approach: checking for existing valid cookies and providing a QR code login flow if cookies are missing or expired.

### Login and Cookie Management
- **`cookie_auth(account_file)`**: Launches a headless browser to check if the provided cookie file allows access to the creator dashboard [uploader/xiaohongshu_uploader/main.py:177-210]().
- **`xiaohongshu_setup`**: The entry point for authentication. If `handle=True` and cookies are invalid, it triggers the full QR code generation flow [uploader/xiaohongshu_uploader/main.py:258-305]().
- **QR Code Handling**: The system extracts the QR code `src` (either data URL or image) and uses `print_terminal_qrcode` to display it for the user [uploader/xiaohongshu_uploader/main.py:128-160]().

### Configuration
The uploader supports a custom base URL via the environment variable `SAU_XHS_CREATOR_BASE_URL`. This allows switching between different creator domains (e.g., `creator.xiaohongshu.com` vs `creator.rednote.com`) [uploader/xiaohongshu_uploader/main.py:24-40]().

Sources: [uploader/xiaohongshu_uploader/main.py:24-40](), [uploader/xiaohongshu_uploader/main.py:128-160](), [uploader/xiaohongshu_uploader/main.py:177-210](), [uploader/xiaohongshu_uploader/main.py:258-305]()

## Video and Note Upload Classes

### XiaoHongShuVideo
Handles the lifecycle of a video post.
- **`validate_upload_args()`**: Ensures the video file and thumbnail exist and validates the account cookie [uploader/xiaohongshu_uploader/main.py:216-234]().
- **`xiaohongshu_upload_video()`**: Orchestrates the upload process including file selection, metadata input, and final submission [uploader/xiaohongshu_uploader/main.py:236-255]().

### XiaoHongShuNote
Handles image-based "Notes".
- **`validate_upload_args()`**: Checks that at least one image is provided and the account is valid [uploader/xiaohongshu_uploader/main.py:694-712]().
- **`xiaohongshu_upload_note()`**: Similar to the video flow but iterates through multiple images for the note [uploader/xiaohongshu_uploader/main.py:714-733]().

Sources: [uploader/xiaohongshu_uploader/main.py:216-255](), [uploader/xiaohongshu_uploader/main.py:688-733]()

## Publishing Workflow Details

The publishing logic uses specialized JavaScript execution to bypass UI hurdles like `pointer-events: none` on `span` elements.

### Key Interaction Mechanisms
- **`_js_click_by_text(page, text)`**: A utility that finds the innermost element containing specific text and executes a native `.click()` event on it and its parents to ensure Vue.js events are triggered [uploader/xiaohongshu_uploader/main.py:47-64]().
- **Topic Selection**: The uploader types hashtags and waits for the `#creator-editor-topic-container .item` to appear, selecting the first suggested official topic [uploader/xiaohongshu_uploader/main.py:465-492]().
- **Location Tagging**: Supports searching and selecting locations via the location search input [uploader/xiaohongshu_uploader/main.py:504-525]().
- **Original Declaration**: Automatically handles the "Original Content" checkbox if requested [uploader/xiaohongshu_uploader/main.py:527-535]().

### Metadata and Scheduling
| Feature | Implementation |
| :--- | :--- |
| **Title** | Input into `input[placeholder*="填写标题"]` [uploader/xiaohongshu_uploader/main.py:433-437](). |
| **Description** | Input into `p[data-placeholder*="输入正文描述"]` [uploader/xiaohongshu_uploader/main.py:440-445](). |
| **Scheduling** | Selects "定时发布", clicks the date/time picker, and inputs the formatted string [uploader/xiaohongshu_uploader/main.py:537-573](). |

Sources: [uploader/xiaohongshu_uploader/main.py:47-64](), [uploader/xiaohongshu_uploader/main.py:433-445](), [uploader/xiaohongshu_uploader/main.py:465-492](), [uploader/xiaohongshu_uploader/main.py:537-573]()

## Legacy and Alternative Modules

### xhs_uploader (Legacy)
The codebase contains a legacy `uploader/xhs_uploader` directory.
- **`xhs_login_qrcode.py`**: Uses the `xhs` library (XhsClient) and a manual signing function to fetch QR codes via API rather than browser automation [uploader/xhs_uploader/xhs_login_qrcode.py:12-34]().
- **Signing**: This legacy path often requires a local or remote `sign` function to generate required X-S and X-S-Common headers [uploader/xhs_uploader/xhs_login_qrcode.py:8-12]().

Sources: [uploader/xhs_uploader/xhs_login_qrcode.py:1-34]()

## Usage via CLI and Examples

The system encourages using the unified CLI, but provides direct script entry points for debugging.

- **CLI Commands**:
    - `sau xiaohongshu login --account <name>`
    - `sau xiaohongshu upload-video --file <path> --title <title>`
- **Direct Script**: `examples/upload_video_to_xiaohongshu.py` demonstrates manual instantiation of `XiaoHongShuVideo` and `XiaoHongShuNote` [examples/upload_video_to_xiaohongshu.py:25-100]().

Sources: [examples/upload_video_to_xiaohongshu.py:1-100](), [examples/get_xiaohongshu_cookie.py:1-24]()

---

# Page: Kuaishou Uploader

# Kuaishou Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_kuaishou_cookie.py](examples/get_kuaishou_cookie.py)
- [examples/upload_to_douyin.py](examples/upload_to_douyin.py)
- [examples/upload_to_kuaishou.py](examples/upload_to_kuaishou.py)
- [myUtils/login.py](myUtils/login.py)
- [uploader/ks_uploader/main.py](uploader/ks_uploader/main.py)
- [utils/browser_hook.py](utils/browser_hook.py)

</details>



## Purpose and Scope

This document details the Kuaishou (快手) uploader implementation, providing automation for video and image-note publishing to the Kuaishou Creator Platform ([cp.kuaishou.com](https://cp.kuaishou.com)). The uploader leverages `patchright` (a Playwright fork) for browser automation, handling multi-step authentication, metadata injection (titles, hashtags), upload monitoring, and scheduled publishing with specific workarounds for Ant Design components and platform overlays.

**Sources:** [uploader/ks_uploader/main.py:1-32]()

---

## Architecture Overview

The Kuaishou uploader is divided into two primary classes: `KSVideo` for video content and `KSNote` for image-based "notes." Both inherit from `BaseVideoUploader` to leverage shared validation and file handling logic.

```mermaid
graph TD
    subgraph "Core Classes [uploader/ks_uploader/main.py]"
        KSVideo["class KSVideo"]
        KSNote["class KSNote"]
        BaseUploader["BaseVideoUploader"]
    end

    subgraph "Automation & Logic"
        Auth["_is_ks_cookie_invalid()"]
        QR["_save_ks_qrcode()"]
        Editor["_focus_desc_editor()"]
        Schedule["set_schedule_time()"]
    end

    subgraph "Platform Interaction"
        KSPublish["KUAISHOU_UPLOAD_URL"]
        KSManage["KUAISHOU_MANAGE_URL"]
        KSLogin["KUAISHOU_LOGIN_URL"]
    end

    KSVideo --|> BaseUploader
    KSNote --|> BaseUploader
    KSVideo --> Editor
    KSVideo --> Schedule
    KSNote --> Editor
    
    KSVideo --> KSPublish
    KSNote --> KSPublish
    
    Auth --> KSLogin
```
**Diagram: Kuaishou Uploader Class and Data Flow**

**Sources:** [uploader/ks_uploader/main.py:25-32](), [uploader/ks_uploader/main.py:350-356](), [uploader/ks_uploader/main.py:537-543]()

---

## Authentication and QR Code Management

Authentication relies on `storage_state` JSON files. If a cookie is missing or invalid (detected by the presence of `KUAISHOU_COOKIE_INVALID_SELECTOR`), the system initiates a QR code login flow.

### QR Code Extraction
The function `_extract_ks_qrcode_src` handles the logic for finding the login QR code, including a fallback to click the `div.platform-switch` if the QR image is not immediately visible [uploader/ks_uploader/main.py:140-163]().

### Terminal Display
QR codes are processed through `utils.login_qrcode` to be displayed directly in the terminal for headless environments. The `_print_ks_qrcode` function includes a compatibility check for older versions of the terminal printer [uploader/ks_uploader/main.py:95-103]().

**Sources:** [uploader/ks_uploader/main.py:132-138](), [uploader/ks_uploader/main.py:166-187]()

---

## Content Upload Classes

### KSVideo Class
Handles standard video uploads. It monitors the upload progress by polling for the absence of the "上传中" (Uploading) text [uploader/ks_uploader/main.py:463-485]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Title/Desc** | Uses `_focus_desc_editor` to find the contenteditable div [uploader/ks_uploader/main.py:447-450]() |
| **Hashtags** | Appends tags with `#` prefix and a trailing space [uploader/ks_uploader/main.py:458-461]() |
| **Thumbnail** | Uploads via `expect_file_chooser` on the cover change button [uploader/ks_uploader/main.py:431-445]() |
| **Monitoring** | Retries up to 60 times with 2s intervals [uploader/ks_uploader/main.py:464-465]() |

### KSNote Class
Handles image-based notes. It supports multiple images and shares the same description editor logic as the video uploader [uploader/ks_uploader/main.py:537-565]().

**Sources:** [uploader/ks_uploader/main.py:350-534](), [uploader/ks_uploader/main.py:537-684]()

---

## UI Interaction Workarounds

### Description Editor Positioning
Kuaishou frequently updates its DOM. The `_focus_desc_editor` function implements a multi-strategy fallback mechanism to locate the description input field [uploader/ks_uploader/main.py:56-91]().

```mermaid
graph TD
    A["Start _focus_desc_editor"] --> B{"Strategy 1: sibling div"}
    B -- Fail --> C{"Strategy 2: following contenteditable"}
    C -- Fail --> D{"Strategy 3: ancestor-based search"}
    D -- Fail --> E{"Strategy 4: global following"}
    E -- Fail --> F["_dump_page_debug & Raise Error"]
    B -- Success --> G["Click & Return"]
    C -- Success --> G
    D -- Success --> G
    E -- Success --> G
```
**Diagram: Description Editor Locator Strategy**

### Ant Design Component Interaction
The date picker on Kuaishou is an Ant Design component. The `set_schedule_time` method uses a "native setter" approach:
1. Selects the scheduled radio button [uploader/ks_uploader/main.py:330-332]().
2. Clicks the input field and uses `Control+A` + `Backspace` to clear it [uploader/ks_uploader/main.py:335-337]().
3. Types the date and presses `Enter` [uploader/ks_uploader/main.py:338-340]().

### Joyride Overlay Removal
To prevent click interception, the uploader attempts to remove "Joyride" guide overlays and "I know" buttons before interacting with the main form [uploader/ks_uploader/main.py:422-429]().

**Sources:** [uploader/ks_uploader/main.py:56-91](), [uploader/ks_uploader/main.py:321-348]()

---

## Scheduling and Collection Management

### Random Hour Workaround
When scheduling, the system can generate a random hour for the next day if a specific time isn't provided, helping to avoid bot-like patterns [uploader/ks_uploader/main.py:321-325]().

### Collection (合集) Selection
The uploader can optionally add videos to a collection. It searches for the collection name and clicks the matching item in the dropdown [uploader/ks_uploader/main.py:284-319]().

```python
# Collection selection logic
if self.collection_name:
    await page.get_by_text("添加到合集").locator("xpath=following-sibling::div").click()
    await page.get_by_placeholder("搜索合集").fill(self.collection_name)
    # ... click logic ...
```

**Sources:** [uploader/ks_uploader/main.py:284-319](), [uploader/ks_uploader/main.py:321-348]()

---

## Error Recovery and Debugging

### Page Debug Dumps
The `_dump_page_debug` function captures both a full-page screenshot and the current HTML source when a critical failure occurs, saving them to a `ks_debug` directory for offline analysis [uploader/ks_uploader/main.py:39-53]().

### Upload Recovery
The `handle_upload_error` function specifically detects video upload failures and attempts to re-trigger the file input [uploader/ks_uploader/main.py:315-319]().

**Sources:** [uploader/ks_uploader/main.py:39-54](), [uploader/ks_uploader/main.py:315-319](), [uploader/ks_uploader/main.py:495-515]()

---

# Page: Baijiahao Uploader

# Baijiahao Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_baijiahao_cookie.py](examples/get_baijiahao_cookie.py)
- [examples/get_baijiahao_cookie_headless.py](examples/get_baijiahao_cookie_headless.py)
- [examples/get_douyin_cookie.py](examples/get_douyin_cookie.py)
- [examples/upload_video_to_baijiahao.py](examples/upload_video_to_baijiahao.py)
- [uploader/baijiahao_uploader/__init__.py](uploader/baijiahao_uploader/__init__.py)
- [uploader/baijiahao_uploader/main.py](uploader/baijiahao_uploader/main.py)
- [utils/network.py](utils/network.py)

</details>



## Purpose
This document describes the **Baijiahao (百家号) uploader module**, which automates video publishing to Baidu's Baijiahao platform using Playwright browser automation. The module handles cookie-based authentication via Baidu Passport QR codes, video uploads, metadata input, scheduled publishing, and includes an AI-powered news-to-video generation feature (ai2video).

For information about other platform uploaders, see [Platform Uploaders](). For authentication and cookie management across all platforms, see [Authentication and Cookie Management]().

**Sources:** [uploader/baijiahao_uploader/main.py:1-9]()

---

## Module Structure

The Baijiahao uploader consists of three main components: authentication functions, the `BaiJiaHaoVideo` class for standard uploads, and the `ai2video` method for AI-generated content.

### System Entity Map
This diagram associates natural language concepts with specific code entities.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Auth["Authentication"]
        Upload["Standard Upload"]
        AIGen["AI Video Generation"]
    end

    subgraph "Code Entity Space"
        SetupFunc["baijiahao_setup()"]
        CookieGen["baijiahao_cookie_gen()"]
        AuthFunc["cookie_auth()"]
        VideoClass["BaiJiaHaoVideo"]
        UploadMethod["BaiJiaHaoVideo.upload()"]
        AI2Video["BaiJiaHaoVideo.ai2video()"]
    end

    Auth --- SetupFunc
    Auth --- CookieGen
    Auth --- AuthFunc
    Upload --- VideoClass
    Upload --- UploadMethod
    AIGen --- AI2Video
```
**Sources:** [uploader/baijiahao_uploader/main.py:2-9](), [uploader/baijiahao_uploader/main.py:254-255]()

---

## Authentication System

### Cookie Generation and Validation
The uploader uses Playwright `storage_state` for authentication. Users must scan a QR code with the Baidu mobile app.

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `baijiahao_cookie_gen` | Headless QR login | Captures `QR_SELECTOR` image, prints to terminal, and waits for `BDUSS` cookie. [uploader/baijiahao_uploader/main.py:120-183]() |
| `cookie_auth` | Validate cookies | Navigates to `BAIJIAHAO_HOME_URL` and checks if URL redirects to login. [uploader/baijiahao_uploader/main.py:186-214]() |
| `baijiahao_setup` | Unified entry | Checks `account_file` existence and triggers login if needed. [uploader/baijiahao_uploader/main.py:217-250]() |

### Authentication Flow

```mermaid
sequenceDiagram
    participant Caller
    participant Setup as "baijiahao_setup()"
    participant Auth as "cookie_auth()"
    participant Gen as "baijiahao_cookie_gen()"
    participant Browser as "Playwright Browser"
    participant QR as "utils.login_qrcode"
    
    Caller->>Setup: Request Auth
    Setup->>Auth: Check existing account.json
    Auth->>Browser: Navigate to home URL
    
    alt Cookie Invalid
        Auth-->>Setup: Return False
        Setup->>Gen: Start QR Login
        Gen->>Browser: Navigate to BAIJIAHAO_LOGIN_URL
        Gen->>Browser: Click "登录" button
        Browser-->>Gen: Show Passport QR
        Gen->>QR: _grab_qr() & print_terminal_qrcode()
        Note over Gen: Wait for BDUSS or STOKEN cookie
        Gen->>Browser: context.storage_state(path=account_file)
        Gen-->>Setup: Return Success
    else Cookie Valid
        Auth-->>Setup: Return True
    end
    Setup-->>Caller: Ready to Upload
```
**Sources:** [uploader/baijiahao_uploader/main.py:76-105](), [uploader/baijiahao_uploader/main.py:108-117](), [uploader/baijiahao_uploader/main.py:120-183]()

---

## BaiJiaHaoVideo Class

### Class Initialization
The `BaiJiaHaoVideo` class extends `BaseVideoUploader` and encapsulates all publishing logic.

```python
# Constructor signature [uploader/baijiahao_uploader/main.py:254-273]
BaiJiaHaoVideo(
    title: str,              # Padded to min 8 chars
    file_path: Path,         # Path to mp4
    tags: list,              # Video tags
    publish_date: datetime,  # 0 for immediate
    account_file: str        # Path to storage_state
)
```

**Sources:** [uploader/baijiahao_uploader/main.py:254-273]()

---

## Upload Workflow

### Main Upload Process
The `upload()` method orchestrates the complete video publishing workflow.

```mermaid
graph TD
    A["upload()"] --> B["Navigate BAIJIAHAO_PUBLISH_URL"]
    B --> C["set_input_files(file_path)"]
    C --> D["add_title_tags()"]
    D --> E["uploading_video() - Monitoring"]
    E --> F{"publish_date == 0?"}
    F -- "Yes" --> G["direct_publish()"]
    F -- "No" --> H["set_schedule_publish()"]
    G --> I["Wait for Success URL Prefix"]
    H --> I
    I --> J["Save storage_state"]
```
**Sources:** [uploader/baijiahao_uploader/main.py:382-447]()

### Implementation Details
*   **Title Padding:** If the title is ≤ 8 characters, the system appends " 你不知道的" to meet platform requirements. [uploader/baijiahao_uploader/main.py:502-503]()
*   **Upload Monitoring:** Uses `@async_retry(timeout=300)` and checks for the "上传中" (Uploading) or "上传失败" (Upload Failed) overlay text. [uploader/baijiahao_uploader/main.py:449-468]()
*   **Scheduling:** The `set_schedule_time()` method handles the day and hour selection. Due to UI complexities, it uses a random hour offset from the available list. [uploader/baijiahao_uploader/main.py:338-375]()

---

## AI News-to-Video (ai2video)

The `ai2video()` method provides automated news-to-video generation using Baijiahao's AIGC tools. It selects news articles, generates scripts, and triggers video creation.

### Workflow and Deduplication
The system uses `localStorage` to track processed titles and avoid duplicates.

| Step | Implementation |
|------|----------------|
| **Init** | Sets `ai2video_processed_titles` in browser `localStorage`. [uploader/baijiahao_uploader/main.py:543-583]() |
| **Selection** | Iterates through news items in the AIGC dashboard. [uploader/baijiahao_uploader/main.py:597]() |
| **Generation** | Clicks "生成文案" (Generate Script) then waits for "一键成片" (One-click video) button. [uploader/baijiahao_uploader/main.py:597]() |
| **Tracking** | Saves the generated video URL and title to `url.txt`. [uploader/baijiahao_uploader/main.py:597]() |

**Sources:** [uploader/baijiahao_uploader/main.py:514-597]()

---

## Retry and Error Logic

### Retry Decorator
Critical network-dependent functions are wrapped with `async_retry` from `utils.network`.
*   **Timeout:** Default 300 seconds for upload monitoring and publishing. [uploader/baijiahao_uploader/main.py:449](), [uploader/baijiahao_uploader/main.py:484]()
*   **Logic:** The decorator catches exceptions, waits 1 second, and retries until the timeout is reached. [utils/network.py:6-26]()

### Security Verification
The uploader specifically checks for the Baidu security verification dialog (`div.passMod_dialog-container`). If detected, it raises an exception to halt the automation. [uploader/baijiahao_uploader/main.py:435-438]()

**Sources:** [uploader/baijiahao_uploader/main.py:435-438](), [utils/network.py:6-26]()

---

## Usage Examples

### Standard Upload
Users can run the uploader via the provided example script which generates schedules and processes files in bulk.

```python
# examples/upload_video_to_baijiahao.py
cookie_setup = asyncio.run(baijiahao_setup(account_file, handle=False))
for index, file in enumerate(files):
    app = BaiJiaHaoVideo(title, file, tags, publish_datetimes[index], account_file)
    asyncio.run(app.main())
```
**Sources:** [examples/upload_video_to_baijiahao.py:18-27]()

### Headless Cookie Acquisition
A specialized script for obtaining cookies in headless mode, which uses `cv2` to decode the QR code from a screenshot and display it in the terminal.

**Sources:** [examples/get_baijiahao_cookie_headless.py:28-105]()

---

# Page: Bilibili Uploader

# Bilibili Uploader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/get_bilibili_cookie.py](examples/get_bilibili_cookie.py)
- [examples/upload_video_to_bilibili.py](examples/upload_video_to_bilibili.py)
- [media/get_bili_cookie.png](media/get_bili_cookie.png)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_bilibili_runtime.py](tests/test_bilibili_runtime.py)
- [tests/test_sau_bilibili_cli.py](tests/test_sau_bilibili_cli.py)
- [uploader/bilibili_uploader/__init__.py](uploader/bilibili_uploader/__init__.py)
- [uploader/bilibili_uploader/runtime.py](uploader/bilibili_uploader/runtime.py)
- [utils/constant.py](utils/constant.py)

</details>



The Bilibili Uploader provides a robust interface for automating video publishing to the Bilibili platform. Unlike other platform uploaders in this system that rely primarily on browser automation via Playwright/Patchright, the Bilibili implementation utilizes the high-performance `biliup` Rust-based binary to handle the core upload logic, API interactions, and chunked file transfers.

## Architecture Overview

The Bilibili uploader is architected to manage an external binary dependency automatically across different operating systems. It consists of a runtime management layer, a CLI integration layer, and a metadata configuration system.

### Key Components

*   **Runtime Manager (`runtime.py`)**: Handles cross-platform binary detection, automatic downloading from GitHub Releases, and version management.
*   **CLI Dispatcher (`sau_cli.py`)**: Orchestrates the execution of `biliup` commands by mapping internal `BilibiliVideoUploadRequest` objects to specific CLI arguments.
*   **Metadata Registry (`constant.py`)**: Contains a comprehensive list of Bilibili TID (Type ID) categories used for video classification.

### Data Flow Diagram

The following diagram illustrates how the system transitions from a user request to a successful upload on Bilibili.

"Bilibili Upload Execution Flow"
```mermaid
graph TD
    subgraph "CLI Space (sau_cli.py)"
        A["sau_cli.py Dispatch"] --> B["BilibiliVideoUploadRequest"]
        B --> C["upload_bilibili_video()"]
    end

    subgraph "Runtime Space (runtime.py)"
        C --> D["ensure_biliup_binary()"]
        D --> E{"Local Binary Exists?"}
        E -- "No/Update Needed" --> F["fetch_latest_release()"]
        F --> G["download_biliup_asset()"]
        G --> H["build_biliup_runtime_path()"]
        E -- "Yes" --> H
        H --> I["run_biliup_command()"]
    end

    subgraph "External Process"
        I --> J["biliup binary"]
        J --> K["Bilibili API"]
    end
```
Sources: [uploader/bilibili_uploader/runtime.py:178-190](), [sau_cli.py:54-59](), [tests/test_sau_bilibili_cli.py:50-58]()

## Binary Management and Runtime

The `runtime.py` module is responsible for maintaining the `biliup` executable. It ensures that the correct architecture-specific binary (e.g., `x86_64`, `aarch64`) is available for the host operating system.

### Platform Normalization
The system normalizes system names and machine architectures to match the naming conventions used in `biliup` GitHub releases.
*   **Systems**: Maps `Darwin` to `macos` [uploader/bilibili_uploader/runtime.py:22-26]().
*   **Architectures**: Maps `amd64` to `x86_64` and `arm64` to `aarch64` [uploader/bilibili_uploader/runtime.py:29-36]().

### Automatic Updates
The `ensure_biliup_binary` function implements a check-and-update flow:
1.  **Check Local**: Verifies if the binary exists in `~/.social-auto-upload/tools/biliup` [uploader/bilibili_uploader/runtime.py:18-19](), [uploader/bilibili_uploader/runtime.py:154-155]().
2.  **Version Comparison**: Compares the version in `version.txt` against the latest tag from the GitHub Release API [uploader/bilibili_uploader/runtime.py:77-93](), [uploader/bilibili_uploader/runtime.py:170-171]().
3.  **Resilient Recovery**: If a network error occurs during the update check, the system attempts to fall back to the existing local binary [uploader/bilibili_uploader/runtime.py:163-167]().

Sources: [uploader/bilibili_uploader/runtime.py:153-176](), [tests/test_bilibili_runtime.py:17-45]()

## CLI Integration Pattern

The Bilibili uploader is tightly integrated into the `sau_cli` tool. It uses a `BilibiliVideoUploadRequest` dataclass to encapsulate all necessary metadata.

### Upload Parameters
| Parameter | Description | Source |
| :--- | :--- | :--- |
| `tid` | **Required**. The category ID for the video. | [tests/test_sau_bilibili_cli.py:19-35]() |
| `file` | Path to the video file. | [sau_cli.py:54]() |
| `cover` | Path to the thumbnail image (passed via `--cover`). | [tests/test_sau_bilibili_cli.py:50-58]() |
| `tags` | Comma-separated list of video tags. | [examples/upload_video_to_bilibili.py:39-40]() |
| `schedule` | Publishing time in `YYYY-MM-DD HH:MM` format. | [examples/upload_video_to_bilibili.py:41-42]() |

### Authentication Flow
Authentication is handled via a QR code login process. The `run_biliup_command` function supports an `interactive` mode to allow the terminal to render the QR code for scanning [uploader/bilibili_uploader/runtime.py:178-182](). In non-interactive environments, the system generates a `qrcode.png` file for the user to scan manually [tests/test_sau_bilibili_cli.py:43-49]().

"CLI to Biliup Command Mapping"
```mermaid
classDiagram
    class BilibiliVideoUploadRequest {
        +Path file
        +str title
        +str desc
        +int tid
        +list tags
        +Path cover
    }
    class RuntimeManager {
        +run_biliup_command(args, interactive)
        +ensure_biliup_binary()
    }
    BilibiliVideoUploadRequest --> RuntimeManager : "mapped to list[str]"
    RuntimeManager --> biliup_binary : "subprocess.run()"
```
Sources: [uploader/bilibili_uploader/runtime.py:178-182](), [tests/test_sau_bilibili_cli.py:50-58](), [sau_cli.py:54]()

## Video Categories (TID)

Bilibili requires a specific `tid` (Type ID) for every upload. These are defined in `utils/constant.py` under the `VideoZoneTypes` enum.

| Category | Constant Example | TID Value |
| :--- | :--- | :--- |
| Anime | `VideoZoneTypes.ANIME` | 13 |
| Music | `VideoZoneTypes.MUSIC` | 3 |
| Football | `VideoZoneTypes.SPORTS_FOOTBALL` | 147 |
| Tech Digital | `VideoZoneTypes.TECH_DIGITAL` | 95 |

Sources: [utils/constant.py:30-282](), [examples/upload_video_to_bilibili.py:37-38]()

## Usage Example

Typical usage via the CLI involves providing the account name, file path, and the mandatory TID:

```bash
python sau_cli.py bilibili upload-video \
    --account my_account \
    --file ./video.mp4 \
    --title "My Video" \
    --tid 147 \
    --tags "tag1,tag2"
```

Sources: [examples/upload_video_to_bilibili.py:24-44](), [tests/test_sau_bilibili_cli.py:19-35]()

---

# Page: YouTube, Weibo, Alipay, and Hupu Uploaders

# YouTube, Weibo, Alipay, and Hupu Uploaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf.example.py](conf.example.py)
- [docs/legacy-web.md](docs/legacy-web.md)
- [docs/skill-distribution.md](docs/skill-distribution.md)
- [examples/get_alipay_cookie.py](examples/get_alipay_cookie.py)
- [examples/test_alipay_upload.py](examples/test_alipay_upload.py)
- [uploader/alipay_uploader/__init__.py](uploader/alipay_uploader/__init__.py)
- [uploader/alipay_uploader/main.py](uploader/alipay_uploader/main.py)
- [uploader/hupu_uploader/__init__.py](uploader/hupu_uploader/__init__.py)
- [uploader/hupu_uploader/main.py](uploader/hupu_uploader/main.py)
- [uploader/weibo_uploader/__init__.py](uploader/weibo_uploader/__init__.py)
- [uploader/weibo_uploader/main.py](uploader/weibo_uploader/main.py)
- [uploader/youtube_uploader/__init__.py](uploader/youtube_uploader/__init__.py)
- [uploader/youtube_uploader/main.py](uploader/youtube_uploader/main.py)
- [utils/log.py](utils/log.py)
- [utils/login_qrcode.py](utils/login_qrcode.py)

</details>



This page documents the secondary platform uploaders within the `social-auto-upload` system. While these platforms share the core `BaseVideoUploader` architecture, they implement specific automation strategies for authentication (QR vs. Interactive), bot detection evasion, and metadata formatting unique to their creator ecosystems.

## YouTube Uploader (`YouTubeVideo`)

The YouTube uploader uses browser automation via **Patchright** rather than the official YouTube Data API. This design choice bypasses the mandatory Google compliance audit required for unaudited API projects to publish public videos [uploader/youtube_uploader/main.py:2-9]().

### Configuration and Proxy
Due to network restrictions in certain regions, the YouTube uploader supports a dedicated proxy setting `YT_PROXY` defined in `conf.py`. The Patchright Chromium instance is configured to use this proxy directly as it does not inherit system proxy settings automatically [uploader/youtube_uploader/main.py:24-29]().

### Automation Workflow
1.  **Authentication**: Uses `youtube_cookie_gen` for an interactive login. The user must manually sign in via a visible browser window; the `storage_state` is then saved for future unattended sessions [uploader/youtube_uploader/main.py:70-94]().
2.  **Metadata Entry**: Uses `_fill_editable` to handle `contenteditable` fields. It utilizes `fill()` instead of `type()` to prevent YouTube's hashtag/mention autocomplete dropdowns from obstructing the "Publish" buttons [uploader/youtube_uploader/main.py:128-144]().
3.  **Upload Monitoring**: Implements `_wait_upload_complete`, which polls the `.progress-label` or `ytcp-video-upload-progress` elements. It ensures the file is fully processed before clicking "Publish" to avoid truncated uploads [uploader/youtube_uploader/main.py:157-187]().

### Data Flow: YouTube Upload Process
The following diagram illustrates the transition from the `YouTubeVideoUploadRequest` to the browser automation entities.

**YouTube Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["YouTube Video Task"]
        B["Google Account"]
        C["Network Proxy"]
    end

    subgraph "Code Entity Space"
        A --> D["YouTubeVideoUploadRequest"]
        D --> E["YouTubeVideo class"]
        B --> F["storage_state (JSON)"]
        C --> G["YT_PROXY (conf.py)"]
        E --> H["_fill_editable()"]
        E --> I["_wait_upload_complete()"]
    end
    
    E -- "uses" --> F
    E -- "configures" --> G
```
**Sources:** [uploader/youtube_uploader/main.py:14-34](), [uploader/youtube_uploader/main.py:128-145](), [conf.example.py:8-11]()

---

## Weibo Uploader (`WeiBoVideo`)

The Weibo uploader automates the "Video" popup window from the Weibo home page. It utilizes the Passport QR login flow for authentication [uploader/weibo_uploader/main.py:2-13]().

### Key Implementation Details
*   **QR Extraction**: `_grab_qr` attempts to locate the QR code using multiple selectors (img, canvas, or node-type) in the `passport.weibo.com` domain [uploader/weibo_uploader/main.py:79-100]().
*   **Login Detection**: The system monitors for the presence of the `SUB` cookie or the appearance of user avatar selectors (`Nav_avatar`, `woo-avatar`) to confirm successful authentication [uploader/weibo_uploader/main.py:137-153]().
*   **Video Popup**: Automation involves clicking the "Video" entry on the homepage, which triggers a new window/tab for the upload interface [uploader/weibo_uploader/main.py:12-13]().

**Sources:** [uploader/weibo_uploader/main.py:31-37](), [uploader/weibo_uploader/main.py:79-134]()

---

## Alipay Uploader (`AlipayVideo`)

The Alipay uploader targets the **Life Account (生活号)** content creation platform. It requires a specific `appId` in the URL to bypass the signup redirection [uploader/alipay_uploader/main.py:23-27]().

### Implementation Highlights
*   **Title Formatting**: Alipay has a strict 30-character limit for titles. The `format_title_with_tags` function merges hashtags into the title string, discarding entire tags if they exceed the limit to prevent "broken" tags that trigger platform optimization warnings [uploader/alipay_uploader/main.py:71-85]().
*   **Login Evasion**: The uploader avoids `stealth` scripts during login because Alipay's security iframe detects and blocks injected scripts [uploader/alipay_uploader/main.py:152-153]().
*   **QR Handling**: It specifically targets the `iframe[title="login"]` and clicks the `show_qr` tab to ensure the barcode canvas is visible for capture [uploader/alipay_uploader/main.py:88-104]().

**Sources:** [uploader/alipay_uploader/main.py:23-27](), [uploader/alipay_uploader/main.py:71-85](), [uploader/alipay_uploader/main.py:88-133]()

---

## Hupu Uploader (`HuPuVideo`)

Hupu automation focuses on the `bbs.hupu.com` video tab. It employs heavy anti-detection measures to bypass headless browser checks [uploader/hupu_uploader/main.py:2-15]().

### Stealth and Authentication
*   **Anti-Detection**: Uses a custom `_STEALTH_SCRIPT` that overrides `navigator.webdriver` to `undefined` [uploader/hupu_uploader/main.py:43-45]().
*   **QQ Login**: The authentication flow (`hupu_cookie_gen`) navigates to the Hupu login page, clicks the QQ login button, and extracts the QR code from the QQ iframe [uploader/hupu_uploader/main.py:108-138]().
*   **Zone Selection**: The uploader is currently hardcoded to select the "步行街 (Hupu Walk)" zone for publishing [uploader/hupu_uploader/main.py:12]().

### Data Flow: Platform Infrastructure
The following diagram shows how the shared QR utilities interact with platform-specific logic.

**QR and Login Infrastructure**
```mermaid
graph LR
    subgraph "Shared Utilities"
        U1["utils/login_qrcode.py"]
        U2["build_login_qrcode_path"]
        U3["print_terminal_qrcode"]
    end

    subgraph "Platform Uploaders"
        P1["AlipayVideo"]
        P2["HuPuVideo"]
        P3["WeiBoVideo"]
    end

    P1 -- "calls" --> U2
    P1 -- "calls" --> U3
    P2 -- "uses" --> U1
    P3 -- "uses" --> U1
    
    subgraph "Detection Evasion"
        S1["_STEALTH_SCRIPT (Hupu)"]
        S2["set_init_script (Shared)"]
    end
    
    P2 -- "injects" --> S1
    P1 -- "skips" --> S2
```
**Sources:** [utils/login_qrcode.py:12-20](), [uploader/alipay_uploader/main.py:18-21](), [uploader/hupu_uploader/main.py:43-45](), [uploader/hupu_uploader/main.py:108-115]()

---

## Shared Logging and Logging Categories

Each secondary platform is assigned a dedicated logger instance using `loguru` via `utils/log.py`. This ensures that logs are separated by platform for easier debugging [utils/log.py:52-63]().

| Platform | Logger Variable | Log File Path |
| :--- | :--- | :--- |
| YouTube | `youtube_logger` | `logs/youtube.log` |
| Weibo | `weibo_logger` | `logs/weibo.log` |
| Alipay | `alipay_logger` | `logs/alipay.log` |
| Hupu | `hupu_logger` | `logs/hupu.log` |

**Sources:** [utils/log.py:60-63]()

---

# Page: Authentication and Cookie Management

# Authentication and Cookie Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [docs/install.md](docs/install.md)
- [examples/get_alipay_cookie.py](examples/get_alipay_cookie.py)
- [examples/test_alipay_upload.py](examples/test_alipay_upload.py)
- [export_douyin_cookie.sh](export_douyin_cookie.sh)
- [myUtils/auth.py](myUtils/auth.py)
- [myUtils/login.py](myUtils/login.py)
- [uploader/alipay_uploader/__init__.py](uploader/alipay_uploader/__init__.py)
- [uploader/alipay_uploader/main.py](uploader/alipay_uploader/main.py)
- [uploader/ks_uploader/main.py](uploader/ks_uploader/main.py)
- [utils/browser_hook.py](utils/browser_hook.py)
- [utils/login_qrcode.py](utils/login_qrcode.py)

</details>



## Overview

The authentication and cookie management system provides a unified interface for managing user sessions across multiple social media platforms. The system primarily uses Playwright's `storage_state` mechanism to persist authentication sessions as JSON files, enabling automated video uploads without manual login intervention. Authentication is initiated through QR code scanning, with real-time status updates delivered via Server-Sent Events (SSE) in the web UI or direct terminal output in the CLI.

The system consists of three primary components:
- **Cookie Generation** (`myUtils/login.py`, `uploader/*/main.py`) - Handles QR code-based authentication flows.
- **Cookie Validation** (`myUtils/auth.py`) - Verifies cookie validity by navigating to platform-specific URLs.
- **CDP-based Extraction** (`export_douyin_cookie.sh`) - A specialized tool for extracting cookies from an existing Chrome instance via the Chrome DevTools Protocol.

Sources: [myUtils/login.py:1-11](), [myUtils/auth.py:1-14](), [export_douyin_cookie.sh:1-6]()

## System Architecture

**Diagram: Authentication System Architecture**

```mermaid
graph TB
    subgraph "Entry Points"
        UI["AccountManagement.vue<br/>SSE Client"]
        CLI["sau_cli.py<br/>sau [platform] login"]
        Script["get_alipay_cookie.py"]
    end
    
    subgraph "Backend Orchestration - sau_backend.py"
        SSE["/login SSE Endpoint"]
        Dispatcher["run_async_function<br/>Platform Type Router"]
    end
    
    subgraph "Cookie Generation - myUtils/login.py & uploader/"
        DY_Gen["douyin_cookie_gen<br/>myUtils/login.py"]
        TX_Gen["get_tencent_cookie<br/>myUtils/login.py"]
        KS_Gen["get_ks_cookie<br/>myUtils/login.py"]
        AL_Gen["alipay_cookie_gen<br/>alipay_uploader/main.py"]
    end
    
    subgraph "Cookie Validation - myUtils/auth.py"
        CheckCookie["check_cookie<br/>Type Dispatcher"]
        DY_Auth["cookie_auth_douyin"]
        TX_Auth["cookie_auth_tencent"]
        KS_Auth["cookie_auth_ks"]
        XHS_Auth["cookie_auth_xhs"]
    end
    
    subgraph "Storage Layer"
        DB[("database.db<br/>user_info table")]
        FS["cookiesFile/ or cookies/<br/>UUID.json files<br/>Playwright storage_state"]
    end
    
    UI --> SSE
    CLI --> DY_Gen
    Script --> AL_Gen
    
    SSE --> Dispatcher
    
    Dispatcher -->|"type=3"| DY_Gen
    Dispatcher -->|"type=2"| TX_Gen
    Dispatcher -->|"type=4"| KS_Gen
    
    DY_Gen --> FS
    TX_Gen --> FS
    KS_Gen --> FS
    AL_Gen --> FS
    
    DY_Gen --> DB
    TX_Gen --> DB
    KS_Gen --> DB
    
    CheckCookie -->|"type=3"| DY_Auth
    CheckCookie -->|"type=2"| TX_Auth
    CheckCookie -->|"type=4"| KS_Auth
    CheckCookie -->|"type=1"| XHS_Auth
    
    DY_Auth --> FS
    TX_Auth --> FS
    KS_Auth --> FS
    XHS_Auth --> FS
```

The architecture supports both a legacy web-backend flow (using `myUtils/login.py` and `sau_backend.py`) and a modern CLI-first flow. Platform-specific type codes route requests to handlers that interact with the local filesystem and SQLite database.

Sources: [sau_backend.py:358-382](), [myUtils/auth.py:105-121](), [myUtils/login.py:30-91](), [uploader/alipay_uploader/main.py:136-180]()

## QR Code Login Flow

The system uses QR code-based authentication. In the web interface, base64-encoded QR images are streamed via SSE. In the CLI, QR codes are printed directly to the terminal using the `segno` library.

**Diagram: SSE-Based QR Code Authentication Flow**

```mermaid
sequenceDiagram
    participant User
    participant Frontend["AccountManagement.vue"]
    participant Backend["sau_backend.py /login"]
    participant Generator["Platform Cookie Generator<br/>(myUtils/login.py)"]
    participant Browser["Playwright Browser"]
    
    User->>Frontend: Click "添加账号"
    Frontend->>Backend: GET /login?type=X&id=name
    Backend-->>Frontend: Open SSE stream
    
    Backend->>Generator: Launch async generator
    Generator->>Browser: Navigate to Login URL
    Browser->>Generator: Extract QR code (img src)
    Generator->>Backend: status_queue.put(src)
    Backend-->>Frontend: SSE: data: [base64_image]
    Frontend->>User: Display QR code
    
    User->>Browser: Scan QR with Phone
    Browser->>Generator: Detect URL change (framenavigated)
    Generator->>Browser: context.storage_state()
    Generator->>Backend: status_queue.put("200")
    Backend-->>Frontend: SSE: data: 200
    Frontend->>User: Show success
```

### QR Code Utilities (`utils/login_qrcode.py`)

Common QR code operations are abstracted in `utils/login_qrcode.py`:
- `save_data_url_image`: Converts base64 data URLs to PNG files [utils/login_qrcode.py:18-28]().
- `decode_qrcode_from_path`: Uses OpenCV (`cv2.QRCodeDetector`) to extract the text content from a QR image [utils/login_qrcode.py:38-54]().
- `print_terminal_qrcode`: Uses `segno` to print the QR code in the terminal. It attempts a compact Unicode display but falls back to ASCII if the terminal environment is incompatible [utils/login_qrcode.py:70-89]().

Sources: [utils/login_qrcode.py:1-89](), [myUtils/login.py:47-54](), [sau_backend.py:358-382]()

## Cookie Generation and Storage

### Platform Generators (`myUtils/login.py`)

Generators follow a standard lifecycle:
1. **Launch**: Launch Chromium with options from `get_browser_options()` (handles `LOCAL_CHROME_PATH` and `LOCAL_CHROME_HEADLESS`) [myUtils/login.py:13-27]().
2. **Stealth**: Apply `set_init_script` to evade bot detection [myUtils/login.py:42]().
3. **Capture**: Extract the login QR code and push to `status_queue` for the SSE backend [myUtils/login.py:47-51]().
4. **Monitor**: Use `page.on('framenavigated', ...)` to detect when the user has successfully logged in and the page redirects [myUtils/login.py:52-58]().
5. **Persist**: Save `context.storage_state` to `cookiesFile/{uuid}.json` [myUtils/login.py:66-71]().
6. **Register**: Insert the record into the `user_info` table in `database.db` [myUtils/login.py:82-89]().

### CDP-Based Extraction (`export_douyin_cookie.sh`)

For environments where automated login is blocked (e.g., high-risk IP), the `export_douyin_cookie.sh` tool allows manual extraction:
- It connects to a running Chrome instance via the Remote Debugging Port (9222) [export_douyin_cookie.sh:37-43]().
- It uses a Python script with `websocket-client` to call `Network.getAllCookies` [export_douyin_cookie.sh:96-99]().
- It evaluates JavaScript in the browser context to extract `localStorage` data for relevant origins (`douyin.com`, `bytedance.com`) [export_douyin_cookie.sh:128-175]().
- The resulting JSON is compatible with the system's uploader requirements [export_douyin_cookie.sh:180-208]().

Sources: [myUtils/login.py:30-91](), [export_douyin_cookie.sh:1-233]()

## Cookie Validation (`myUtils/auth.py`)

Validation ensures that a stored session is still active before attempting an upload.

| Function | Platform | Validation Logic |
| :--- | :--- | :--- |
| `cookie_auth_douyin` | Douyin | Navigates to upload page; checks if "扫码登录" (Scan to Login) text is present [myUtils/auth.py:15-40](). |
| `cookie_auth_tencent` | Tencent | Navigates to post creation; checks for "微信小店" selector [myUtils/auth.py:43-58](). |
| `cookie_auth_ks` | Kuaishou | Navigates to publish page; checks for "机构服务" selector [myUtils/auth.py:61-77](). |
| `cookie_auth_xhs` | XHS | Navigates to upload page; checks for "手机号登录" or "扫码登录" text [myUtils/auth.py:80-102](). |

Sources: [myUtils/auth.py:15-103]()

## Multi-Platform Storage Strategy

The system uses two primary locations for cookie storage:
1. **`cookiesFile/`**: Used by the legacy backend and `myUtils/login.py`. Files are typically named with UUIDs [myUtils/login.py:69-71]().
2. **`cookies/[platform_name]/`**: Used by the modern CLI and specific uploader classes (e.g., `AlipayVideo`). Files are typically named `account.json` or `douyin_{account}.json` [uploader/alipay_uploader/main.py:65-68](), [export_douyin_cookie.sh:60-62]().

The `sau_cli.py` utility `resolve_account_file()` (referenced in docs) bridges these locations by checking both absolute paths and platform-specific subdirectories.

Sources: [uploader/alipay_uploader/main.py:60-69](), [myUtils/login.py:69-71](), [export_douyin_cookie.sh:59-62]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/plans/2026-03-25-browser-cli-unification-implementation.md](docs/superpowers/plans/2026-03-25-browser-cli-unification-implementation.md)
- [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md](docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md)
- [sau_cli.py](sau_cli.py)
- [tests/test_douyin_declaration.py](tests/test_douyin_declaration.py)
- [tests/test_sau_browser_cli.py](tests/test_sau_browser_cli.py)
- [tests/test_tencent_verification_dialog.py](tests/test_tencent_verification_dialog.py)
- [uploader/tencent_uploader/main.py](uploader/tencent_uploader/main.py)

</details>



## Purpose and Scope

The Command Line Interface (`sau_cli.py`) serves as the unified entry point for programmatic interaction with the social-auto-upload system. It provides a standardized contract for authenticating accounts (`login`), validating credentials (`check`), and publishing content (`upload-video`, `upload-note`) across all supported browser-based platforms (Douyin, Kuaishou, Xiaohongshu, Tencent, etc.) and API-integrated tools like Bilibili.

The CLI is designed to be used by developers, automated scripts, and AI agents. For details on how AI agents utilize this interface, see [AI Agent Integration and Skills System](#1.2).

**Sources:** [sau_cli.py:1-70](), [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md:7-30]()

---

## CLI Architecture and Dispatching

The CLI operates as a thin orchestration layer that maps command-line arguments to specific `UploadRequest` dataclasses and routes them to the appropriate platform logic via a central `dispatch()` function.

### System Routing Flow

```mermaid
graph TD
    subgraph "CLI Entry"
        Main["main()<br/>sau_cli.py"]
        Parser["argparse.ArgumentParser<br/>sau_cli.py:300"]
    end

    subgraph "Routing Layer"
        Dispatch["dispatch()<br/>sau_cli.py:465"]
        ResolveAcc["resolve_account_file()<br/>sau_cli.py:267"]
    end

    subgraph "Request Objects"
        DYReq["DouyinVideoUploadRequest<br/>sau_cli.py:74"]
        XHSReq["XiaohongshuNoteUploadRequest<br/>sau_cli.py:150"]
        BiliReq["BilibiliVideoUploadRequest<br/>sau_cli.py:163"]
    end

    subgraph "Platform Implementation"
        DYUploader["DouYinVideo.upload()<br/>uploader/douyin_uploader/main.py"]
        XHSUploader["XiaoHongShuNote.upload()<br/>uploader/xiaohongshu_uploader/main.py"]
        BiliCLI["run_biliup_command()<br/>uploader/bilibili_uploader/runtime.py"]
    end

    Main --> Parser
    Parser --> Dispatch
    Dispatch --> ResolveAcc
    Dispatch --> DYReq
    Dispatch --> XHSReq
    Dispatch --> BiliReq
    
    DYReq --> DYUploader
    XHSReq --> XHSUploader
    BiliReq --> BiliCLI
```

**Sources:** [sau_cli.py:74-258](), [sau_cli.py:267-270](), [sau_cli.py:465-500]()

---

## Upload Request Dataclasses

To ensure type safety and consistent parameter passing between the CLI and the platform-specific uploaders, the system uses platform-specific `UploadRequest` dataclasses. These classes standardize fields like `title`, `tags`, and `publish_date` while allowing for platform-specific extensions (e.g., `tid` for Bilibili or `product_link` for Douyin).

For a complete reference of all request objects and their validation rules, see [Platform Request Objects and Dispatch](#7.1).

### Common Request Fields
| Field | Type | Description |
|-------|------|-------------|
| `account_name` | `str` | User-defined account identifier used to locate cookies. |
| `title` | `str` | The title of the post (mandatory). |
| `tags` | `list[str]` | List of hashtags/tags. |
| `publish_date` | `datetime \| int` | Scheduled time or `0` for immediate publishing. |
| `headless` | `bool` | Whether to run the browser in the background. |

**Sources:** [sau_cli.py:74-91](), [sau_cli.py:163-172](), [sau_cli.py:246-257]()

---

## Argument Parsing and Resolution

The CLI uses a hierarchical argument structure where the first positional argument is the `platform`, followed by the `action`.

### Key Resolution Logic
- **Account Files:** The `resolve_account_file()` function constructs the path to the cookie JSON in the `cookies/` directory based on the platform and account name [sau_cli.py:267-270]().
- **Tag Parsing:** Input strings (e.g., `"tag1,tag2"`) are split into lists during the dispatch phase.
- **Schedule Resolution:** Human-readable date strings are converted to `datetime` objects using the `SCHEDULE_FORMAT` (`%Y-%m-%d %H:%M`) [sau_cli.py:70]().
- **Terminal Detection:** `has_interactive_terminal()` determines if the script is running in a shell that can display QR codes [sau_cli.py:259-260]().

**Sources:** [sau_cli.py:70](), [sau_cli.py:259-270]()

---

## Unified Upload Model

Following the browser CLI unification refactor, all browser platforms follow a strict semantic model for content:
1. **Video Upload:** Uses `title` + `description` + `tags`.
2. **Note (Image) Upload:** Uses `title` + `note` + `tags`.

This prevents the historical ambiguity where "description" and "note" were used interchangeably across platforms like Douyin and Kuaishou.

### Entity Mapping Diagram

```mermaid
classDiagram
    class CLI_Contract {
        +String platform
        +String account
        +String action
    }
    class VideoModel {
        +String title
        +String description
        +List tags
    }
    class NoteModel {
        +String title
        +String note
        +List tags
    }
    
    CLI_Contract --> VideoModel : action == upload-video
    CLI_Contract --> NoteModel : action == upload-note
    
    VideoModel ..> DouYinVideo : maps to
    VideoModel ..> KSVideo : maps to
    NoteModel ..> XiaoHongShuNote : maps to
```

**Sources:** [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md:98-158](), [sau_cli.py:74-161]()

---

## Bilibili CLI Integration

Unlike browser-based platforms that use Playwright automation, Bilibili integration is handled via the `biliup` binary. The CLI routes Bilibili requests to `run_biliup_command`, which manages binary lifecycle and command execution.

For details on how the Bilibili CLI handles category TIDs and binary updates, see [Bilibili CLI and biliup Integration](#7.2).

**Sources:** [sau_cli.py:22](), [uploader/bilibili_uploader/runtime.py:1-50]()

---

## Usage Examples

### Account Login
Initiates a headed browser session for QR code scanning.
```bash
python sau_cli.py douyin login --account my_account
```

### Video Upload (Scheduled)
Uploads a video with a specific description and schedule.
```bash
python sau_cli.py douyin upload-video \
  --account my_account \
  --file ./video.mp4 \
  --title "My Title" \
  --desc "Detailed description" \
  --tags "tag1,tag2" \
  --schedule "2026-04-01 10:00"
```

### Note Upload (Immediate)
Uploads multiple images as a "Note" or "图文".
```bash
python sau_cli.py xiaohongshu upload-note \
  --account my_xhs \
  --images ./img1.jpg ./img2.jpg \
  --title "Travel Vlog" \
  --note "Check out these photos!"
```

**Sources:** [docs/superpowers/specs/2026-03-25-browser-cli-unification-design.md:100-140](), [tests/test_sau_browser_cli.py:23-40]()

---

# Page: Platform Request Objects and Dispatch

# Platform Request Objects and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sau_cli.py](sau_cli.py)
- [tests/test_douyin_declaration.py](tests/test_douyin_declaration.py)
- [tests/test_sau_browser_cli.py](tests/test_sau_browser_cli.py)
- [tests/test_tencent_verification_dialog.py](tests/test_tencent_verification_dialog.py)
- [uploader/tencent_uploader/main.py](uploader/tencent_uploader/main.py)

</details>



This page details the structured data objects used to encapsulate upload metadata across different social media platforms and the routing logic that dispatches these requests to their respective platform-specific handlers.

## Upload Request Dataclasses

The system utilizes `dataclasses` with `slots=True` to provide memory-efficient, strictly typed containers for upload metadata. Each platform has a specific request object that inherits common fields while adding platform-specific parameters (e.g., Bilibili's `tid` or Douyin's `product_link`).

### Video Upload Request Comparison

| Platform | Request Class | Unique Fields |
| :--- | :--- | :--- |
| **Douyin** | `DouyinVideoUploadRequest` | `product_link`, `product_title`, `declaration`, `thumbnail_landscape_file`, `thumbnail_portrait_file` |
| **Tencent** | `TencentVideoUploadRequest` | `short_title`, `category`, `is_draft`, `thumbnail_landscape_file`, `thumbnail_portrait_file` |
| **Bilibili** | `BilibiliVideoUploadRequest` | `tid` (Partition ID) |
| **YouTube** | `YouTubeVideoUploadRequest` | `playlist`, `visibility` |
| **Xiaohongshu** | `XiaohongshuVideoUploadRequest` | Standard metadata |
| **Kuaishou** | `KuaishouVideoUploadRequest` | Standard metadata |

### Note (Image) Upload Requests
Platforms that support "Notes" or image-based posts (Douyin, Kuaishou, Xiaohongshu) use dedicated request objects like `DouyinNoteUploadRequest` [sau_cli.py:94-105](), which accept a `list[Path]` for `image_files` instead of a single video file.

**Sources:**
- [sau_cli.py:73-257]() (Definitions of all platform dataclasses)
- [tests/test_sau_browser_cli.py:93-102]() (Validation of legacy positional flags)

---

## Dispatch and Routing Logic

The `dispatch()` function serves as the central router for the CLI. It consumes a `Namespace` object (typically from `argparse`) and converts it into the appropriate `UploadRequest` before invoking the platform's setup and upload functions.

### Data Flow Diagram: Request Dispatching

The following diagram illustrates how a command-line invocation is transformed into a platform-specific execution flow.

"CLI Command Dispatch Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["sau douyin upload-video --file vid.mp4 --tags #fun"]
    end

    subgraph "Code Entity Space"
        Parser["sau_cli.build_parser()"]
        Dispatch["sau_cli.dispatch()"]
        ReqObj["DouyinVideoUploadRequest"]
        SetupFunc["uploader.douyin_uploader.main.douyin_setup()"]
        UploaderClass["uploader.douyin_uploader.main.DouYinVideo"]
    end

    UserCmd --> Parser
    Parser -->|Namespace| Dispatch
    Dispatch -->|Instantiate| ReqObj
    ReqObj --> SetupFunc
    SetupFunc -->|Returns| UploaderClass
    UploaderClass -->|execute| Upload[".upload()"]
```
**Sources:**
- [sau_cli.py:267-270]() (Account file resolution)
- [tests/test_sau_browser_cli.py:12-17]() (Parser validation for actions)

---

## Core Dispatch Components

### 1. Account File Resolution
Before any upload begins, the system must locate the correct authentication state. The `resolve_account_file` function maps a platform and account name to a standardized path: `BASE_DIR/cookies/{platform}_{account_name}.json` [sau_cli.py:267-270]().

### 2. Tag and Schedule Parsing
The CLI handles raw string inputs for tags and publishing dates, converting them into structured formats:
- **Tags:** Comma-separated strings are split into a `list[str]`.
- **Schedules:** Dates are parsed using the `SCHEDULE_FORMAT` (`%Y-%m-%d %H:%M`) [sau_cli.py:70](). If a date is not provided, it defaults to `0` (immediate publish).

### 3. Platform-Specific Validation
Validation occurs both at the dataclass level and within the platform uploader classes:
- **Douyin:** Validates `declaration` strings to ensure AI content or original content markers are correctly applied [tests/test_douyin_declaration.py:49-57]().
- **Tencent:** Automatically formats `short_title` to meet the 7-15 character platform requirement using `format_str_for_short_title` [uploader/tencent_uploader/main.py:97-111]().
- **Bilibili:** Requires a `tid` (Partition ID) which is validated against the `biliup` binary requirements.

---

## Interactive and Headless Execution

The system determines the execution environment using `has_interactive_terminal()` [sau_cli.py:259-260](). This check ensures that features like terminal-based QR code display are only attempted when a TTY is present.

### Browser Strategy Dispatch
Most `UploadRequest` objects include `debug` and `headless` flags. These are passed down to the `patchright` launch arguments:
- `headless=True`: Default for automated CI/CD or background tasks.
- `headless=False`: Used during `login` actions or when `debug` mode is enabled to allow manual intervention (e.g., solving captchas).

"Browser Configuration Logic"
```mermaid
graph TD
    [".dispatch()"] --> Config["_build_launch_kwargs(headless)"]
    Config -->|"LOCAL_CHROME_PATH"| Path["Use specific binary"]
    Config -->|"No Path"| Channel["Use 'chrome' channel"]
    Path --> Launch["patchright.chromium.launch()"]
    Channel --> Launch
```

**Sources:**
- [uploader/tencent_uploader/main.py:72-78]() (Launch argument building)
- [sau_cli.py:259-260]() (Interactive terminal check)
- [tests/test_sau_browser_cli.py:157-177]() (Default headless behavior tests)

---

## Error Handling during Dispatch

The dispatch logic includes platform-specific error recovery:
- **Cookie Expiry:** If `cookie_auth` returns `False`, the uploader logs a specific failure message and halts the process before attempting file uploads [uploader/tencent_uploader/main.py:126-140]().
- **Verification Dialogs:** For Tencent, the uploader can detect real-time verification popups, save the QR code to a temporary path, and wait for user resolution before proceeding [tests/test_tencent_verification_dialog.py:9-35]().

**Sources:**
- [uploader/tencent_uploader/main.py:114-146]() (Cookie authentication flow)
- [tests/test_douyin_declaration.py:58-95]() (Resource cleanup on failure)

---

# Page: Bilibili CLI and biliup Integration

# Bilibili CLI and biliup Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/superpowers/plans/2026-03-25-bilibili-cli-implementation.md](docs/superpowers/plans/2026-03-25-bilibili-cli-implementation.md)
- [docs/superpowers/specs/2026-03-25-bilibili-cli-design.md](docs/superpowers/specs/2026-03-25-bilibili-cli-design.md)
- [sau_cli.py](sau_cli.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_bilibili_runtime.py](tests/test_bilibili_runtime.py)
- [tests/test_sau_bilibili_cli.py](tests/test_sau_bilibili_cli.py)
- [uploader/bilibili_uploader/runtime.py](uploader/bilibili_uploader/runtime.py)

</details>



The Bilibili integration in `social-auto-upload` (SAU) follows a CLI-first design that treats the third-party `biliup` tool as a managed internal runtime. This approach allows users to interact with Bilibili through the unified `sau` command without manually installing or updating external binaries.

## Runtime Management and Automatic Updates

The system manages the `biliup` binary lifecycle through a dedicated runtime module. Instead of requiring manual installation, the system automatically fetches the appropriate binary for the host platform (Windows, Linux, macOS) and architecture (x86_64, aarch64, arm).

### Binary Lifecycle Flow
1. **Resolution**: When a Bilibili command is issued, the system resolves the expected path for the binary based on the operating system [uploader/bilibili_uploader/runtime.py:43-46]().
2. **Version Check**: The system checks for a local `version.txt` [uploader/bilibili_uploader/runtime.py:48-50]().
3. **Remote Sync**: It queries the GitHub Release API for the latest `biliup` version [uploader/bilibili_uploader/runtime.py:77-93]().
4. **Deployment**: If the local version is missing or outdated, it downloads the compressed asset, extracts the executable, and sets appropriate permissions [uploader/bilibili_uploader/runtime.py:123-150]().

### Code Entity Mapping: Runtime Orchestration
This diagram maps the natural language concepts of "Updating" and "Running" to the specific Python entities in the runtime module.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Update Check"]
        B["Binary Execution"]
        C["Platform Detection"]
    end

    subgraph "Code Entity Space (uploader/bilibili_uploader/runtime.py)"
        A --> FE["fetch_latest_release()"]
        A --> EB["ensure_biliup_binary()"]
        B --> RB["run_biliup_command()"]
        C --> NS["_normalize_system()"]
        C --> NM["_normalize_machine()"]
    end

    EB --> FE
    RB --> EB
```
**Sources:** [uploader/bilibili_uploader/runtime.py:1-190]()

## Bilibili CLI Implementation

The Bilibili CLI is integrated into the main `sau_cli.py` entry point. It supports three primary actions: `login`, `check`, and `upload-video`.

### Command Execution Path
Commands are routed through the `run_biliup_command` function, which wraps `subprocess.run`. This wrapper handles two distinct execution modes:
*   **Interactive Mode**: Used for `login`, where `stdin` and `stdout` are directly connected to the terminal to allow users to scan QR codes or enter credentials [uploader/bilibili_uploader/runtime.py:181-182]().
*   **Non-Interactive Mode**: Used for uploads and status checks, where output is captured for processing by the SAU system [uploader/bilibili_uploader/runtime.py:183-190]().

### Upload Request Schema
The `BilibiliVideoUploadRequest` dataclass defines the strict requirements for Bilibili uploads, including the mandatory `tid` (Target ID) for sub-partition selection [sau_cli.py:163-172]().

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `account_name` | `str` | Yes | Alias for the cookie file |
| `video_file` | `Path` | Yes | Path to the MP4 file |
| `tid` | `int` | Yes | Bilibili partition ID |
| `tags` | `list[str]` | Yes | List of video tags |
| `publish_date` | `datetime` | Yes | Scheduled time (0 for immediate) |
| `thumbnail_file` | `Path` | No | Custom cover image |

**Sources:** [sau_cli.py:163-172](), [uploader/bilibili_uploader/runtime.py:178-190]()

## System Integration Architecture

The integration bridges the high-level SAU CLI arguments to the low-level `biliup` command-line interface.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "sau_cli.py"
    participant RT as "runtime.py"
    participant Bin as "biliup binary"

    User->>CLI: sau bilibili upload-video --tid 249 ...
    CLI->>RT: run_biliup_command(args)
    RT->>RT: ensure_biliup_binary(force_check=False)
    alt Binary Missing/Old
        RT->>RT: download_biliup_asset()
    end
    RT->>Bin: subprocess.run([biliup, "upload", ...])
    Bin-->>RT: Exit Code / Stdout
    RT-->>CLI: CompletedProcess
    CLI-->>User: Success/Failure Result
```

### Non-Interactive Handling
The system includes logic to detect if it is running in a terminal. If a `login` action is requested in a non-interactive environment (e.g., a CI/CD runner or background worker), the system returns a friendly error message suggesting the use of a local terminal or pointing to the generated `qrcode.png` [tests/test_sau_bilibili_cli.py:43-49]().

**Sources:** [sau_cli.py:259-260](), [uploader/bilibili_uploader/runtime.py:178-190](), [tests/test_sau_bilibili_cli.py:43-49]()

## Test Suite and Validation

The Bilibili integration is validated through a suite of unit tests that mock external dependencies like GitHub APIs and subprocess executions.

*   **Runtime Tests**: Verify that `build_biliup_runtime_path` generates correct platform-specific paths (e.g., adding `.exe` on Windows) and that `ensure_biliup_binary` correctly manages downloads vs. local reuse [tests/test_bilibili_runtime.py:13-45]().
*   **CLI Parser Tests**: Ensure that the `argparse` configuration correctly enforces mandatory fields, such as requiring a `tid` for video uploads [tests/test_sau_bilibili_cli.py:19-35]().
*   **Command Mapping**: Validates that SAU request objects are correctly translated into `biliup` CLI flags, such as mapping the `thumbnail_file` to the `--cover` argument [tests/test_sau_bilibili_cli.py:50-58]().

**Sources:** [tests/test_bilibili_runtime.py:1-62](), [tests/test_sau_bilibili_cli.py:1-58]()

---

# Page: Example Scripts and Usage Patterns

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

# Page: Glossary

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