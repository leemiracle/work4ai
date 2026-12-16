<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [install.sh](install.sh)
- [package.json](package.json)

</details>



The Bright Data CLI (`brightdata` or `bdata`) is the official command-line interface for interacting with the [Bright Data](https://brightdata.com) platform. It provides developers with a direct terminal-based interface to high-level data extraction products, proxy management, and AI-powered scraping tools.

The CLI is built with **TypeScript** and runs on **Node.js** (v20+), leveraging the `commander` library for command routing and a custom HTTP client for resilient API communication.

### Core Capabilities

| Command Category | Sub-commands | Description |
|:---|:---|:---|
| **Data Extraction** | `scrape`, `search`, `discover`, `pipelines` | Fetch data via Web Unlocker, SERP API, AI Discovery, or Managed Datasets. |
| **Scraper Studio** | `scraper create`, `run`, `heal`, `approve` | Lifecycle management for AI-generated custom scrapers (DCA). |
| **Automation** | `browser` | Remote control of Bright Data's Scraping Browser via CDP/IPC. |
| **AI Integration** | `add mcp`, `skill` | Inject Bright Data capabilities into AI agents like Claude or Cursor. |
| **Account/Config** | `init`, `login`, `budget`, `zones` | Manage authentication, billing, and proxy zone configurations. |

**Sources:** [README.md:19-40](), [package.json:2-9](), [package.json:44-46]()

---

### Installation and Setup

The CLI can be installed globally via `npm` or through a standalone shell script. It requires **Node.js version 20 or higher** [package.json:44-46]().

*   **Shell (macOS/Linux):** `curl -fsSL https://cli.brightdata.com/install.sh | sh`
*   **npm:** `npm install -g @brightdata/cli`

Upon installation, the `brightdata init` command launches an interactive wizard that handles API key detection, zone provisioning (e.g., `cli_unlocker`), and default configuration settings.

For a detailed walkthrough, see [Getting Started](#1.1).

**Sources:** [README.md:76-102](), [install.sh:4-7](), [install.sh:26-41]()

---

### System Architecture

The CLI is structured into several distinct subsystems that share a common utility core.

#### Code Entity Mapping

The following diagram illustrates how high-level system components map to specific code entities within the repository.

```mermaid
graph TD
    subgraph "CLI Entry & Routing"
        Entry["index.ts"]
        Cmds["src/commands/"]
    end

    subgraph "Subsystems (Code Entities)"
        Auth["src/utils/config.ts"]
        HTTP["src/utils/client.ts"]
        Poll["src/utils/polling.ts"]
        UI["src/utils/output.ts"]
        Browser["src/browser/daemon.ts"]
    end

    Entry -->|"loads"| Cmds
    Cmds -->|"uses credentials"| Auth
    Cmds -->|"API requests"| HTTP
    Cmds -->|"async tracking"| Poll
    Cmds -->|"formatting"| UI
    Cmds -->|"automation"| Browser
```
**Sources:** [package.json:5-9](), [README.md:43-72]()

---

### Major Subsystems

#### 1. Authentication and Configuration
The CLI manages credentials (stored in `credentials.json`) and user preferences (stored in `config.json`). It supports multiple login flows, including OAuth2 loopback, device flow, and direct API keys.
*   **Details:** See [Authentication and Configuration](#2).

#### 2. Data Extraction Engines
The CLI wraps several Bright Data APIs:
*   **Web Unlocker (`scrape`):** Automated CAPTCHA solving and browser header emulation.
*   **SERP API (`search`):** Structured search engine results.
*   **Managed Datasets (`pipelines`):** Pre-built extractors for 40+ platforms.
*   **Details:** See [Data Extraction Commands](#4).

#### 3. Scraping Browser (CDP & IPC)
The `browser` subsystem manages a local-to-remote bridge. It spawns a background daemon (`src/browser/daemon.ts`) that communicates with the Bright Data Scraping Browser via Chrome DevTools Protocol (CDP) and exposes an IPC interface for the CLI.
*   **Details:** See [Scraping Browser](#6).

#### 4. AI Agent Integrations
The CLI acts as a bridge for AI coding agents by providing Model Context Protocol (MCP) server configurations and installing specialized "skills" for agents like Claude and Cursor.
*   **Details:** See [AI Agent Integrations](#7).

---

### Project Structure

The codebase is organized to separate command logic from shared infrastructure:

```mermaid
graph LR
    subgraph "Source Layout"
        SRC["src/"]
        CMDS["src/commands/"]
        UTILS["src/utils/"]
        BRWS["src/browser/"]
        TYPES["src/types/"]
    end

    SRC --> CMDS
    SRC --> UTILS
    SRC --> BRWS
    SRC --> TYPES

    style CMDS stroke-dasharray: 5 5
    style UTILS stroke-dasharray: 5 5
```

*   `src/commands/`: Individual command implementations (e.g., `scrape.ts`, `dataset.ts`).
*   `src/utils/`: Shared logic for HTTP, polling, UI, and configuration.
*   `src/browser/`: Logic for the Scraping Browser daemon and IPC protocol.

For details on the build pipeline and development workflow, see [Project Structure and Build System](#1.2).

**Sources:** [package.json:10-21](), [README.md:43-72]()

---

