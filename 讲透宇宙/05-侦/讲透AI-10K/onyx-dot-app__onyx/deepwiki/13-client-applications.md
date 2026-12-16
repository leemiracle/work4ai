<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 13 Client Applications · fetched 2026-11-19 -->

# Client Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/onyx/skills/builtin/company-search/SKILL.md.template](backend/onyx/skills/builtin/company-search/SKILL.md.template)
- [backend/tests/integration/tests/chat/test_chat_document_set_access.py](backend/tests/integration/tests/chat/test_chat_document_set_access.py)
- [backend/tests/integration/tests/cli/conftest.py](backend/tests/integration/tests/cli/conftest.py)
- [backend/tests/integration/tests/cli/test_cli_commands.py](backend/tests/integration/tests/cli/test_cli_commands.py)
- [backend/tests/integration/tests/llm_workflows/test_tool_policy_enforcement.py](backend/tests/integration/tests/llm_workflows/test_tool_policy_enforcement.py)
- [cli/.gitignore](cli/.gitignore)
- [cli/README.md](cli/README.md)
- [cli/cmd/root.go](cli/cmd/root.go)
- [cli/cmd/search.go](cli/cmd/search.go)
- [cli/cmd/search_test.go](cli/cmd/search_test.go)
- [cli/hatch_build.py](cli/hatch_build.py)
- [cli/internal/_version.py](cli/internal/_version.py)
- [cli/internal/api/client.go](cli/internal/api/client.go)
- [cli/internal/api/client_test.go](cli/internal/api/client_test.go)
- [cli/internal/api/stream.go](cli/internal/api/stream.go)
- [cli/internal/config/config.go](cli/internal/config/config.go)
- [cli/internal/config/config_test.go](cli/internal/config/config_test.go)
- [cli/internal/embedded/SKILL.md](cli/internal/embedded/SKILL.md)
- [cli/internal/models/models.go](cli/internal/models/models.go)
- [cli/internal/overflow/writer.go](cli/internal/overflow/writer.go)
- [cli/internal/overflow/writer_test.go](cli/internal/overflow/writer_test.go)
- [cli/internal/testutil/testutil.go](cli/internal/testutil/testutil.go)
- [cli/internal/tui/messages.go](cli/internal/tui/messages.go)

</details>



The purpose of this section is to provide a high-level overview of the client applications connecting to the Onyx backend. While core knowledge indexing and orchestration logic reside in the backend, these client applications deliver specialized user interfaces ranging from full-featured web dashboards to lightweight browser extensions, terminal utilities, mobile apps, and declarative infrastructure providers. All clients communicate with the Onyx FastAPI backend via standardized REST and streaming endpoints.

For detailed documentation on each specific client, see the respective child pages:
- [Desktop Application](#13.1)
- [CLI (onyx-cli)](#13.2)
- [Embeddable Chat Widget](#13.3)
- [Chrome Extension](#13.4)
- [Mobile Application](#13.5)
- [Terraform Provider](#13.6)

---

## Application Overview

Onyx provides a multi-client ecosystem designed to fit different user workflows and deployment environments.

| Client Type | Technology Stack | Primary Use Case |
| :--- | :--- | :--- |
| **Web Application** | Next.js, React, Tailwind CSS | Full administration, document management, and deep chat. |
| **Desktop Application** | Tauri, Rust, WebKit | Native OS integration with global keyboard shortcuts and tray support [desktop/src-tauri/src/main.rs:124-135](). |
| **CLI (`onyx-cli`)** | Go | Terminal-based search, interactive TUI chat, and agent execution [cli/README.md:6-6](). |
| **Chat Widget** | Lit (Web Components) | Embedding Onyx search/chat into external websites using Shadow DOM [widget/package.json:21-21](). |
| **Chrome Extension** | JavaScript/TypeScript | Contextual search and sidebar chat integrated into the browser workflow. |
| **Mobile Application** | React Native, Expo | On-the-go access to chat and knowledge base. |
| **Terraform Provider** | Go (Terraform Plugin SDK) | Declarative configuration management for cloud resources and connectors. |

Sources: [desktop/src-tauri/src/main.rs:124-135](), [cli/README.md:6-6](), [widget/package.json:21-21]()

---

## Web Application

The primary interface for Onyx is a high-performance Next.js frontend that handles administration, connector and credential management, user permissions, and conversational chat interfaces. This app runs in `standalone` mode optimized for container deployments and interacts directly with the FastAPI backend over HTTP and SSE.

For comprehensive details and architecture, see [Frontend Application](#10).

Sources: [backend/onyx/server/app.py:1-50]()

---

## Desktop Application

The Desktop Application packages the web app in a native shell using Tauri. This approach enables OS-level features unavailable to plain web clients, including system tray support, global hotkeys, and native menus.

- **Framework**: Built with Tauri using Rust and WebKit for the webview layer [desktop/src-tauri/Cargo.toml:18-18]().
- **Configuration**: Supports local persistence of the Onyx server URL and user preferences [desktop/src-tauri/src/main.rs:81-82]().
- **Behavior**: External links open in the system default browser instead of within the application window [desktop/src-tauri/src/main.rs:187-194]().

For full technical details, setup, and build instructions, see [Desktop Application](#13.1).

Sources: [desktop/src-tauri/src/main.rs:81-194](), [desktop/src-tauri/Cargo.toml:18-18]()

---

## CLI (`onyx-cli`)

The `onyx-cli` is a Go-based command-line interface designed for both interactive and automated workflows.

- **Interactive Mode**: Provides a Bubble Tea-based TUI for conversational chat sessions [cli/README.md:28-28]().
- **Non-interactive Mode**: Supports commands like `ask`, `search`, `agents`, and `serve` for scripted or agent-driven usage [cli/README.md:60-63]().
- **Configuration**: Reads from a JSON config file under `~/.config/onyx-cli/config.json` with environment variable overrides [cli/internal/config/config.go:29-173]().
- **Authentication**: Uses personal access tokens (`ONYX_PAT`) for secure server access [cli/README.md:39-39]().
- **Agent Tool**: Bundled `SKILL.md` helps AI agents discover and call the CLI programmatically [cli/internal/embedded/SKILL.md:1-50]().

For complete usage, commands, and installation details, see [CLI (onyx-cli)](#13.2).

Sources: [cli/README.md:6-123](), [cli/internal/config/config.go:29-173](), [cli/internal/embedded/SKILL.md:1-50]()

---

## Embeddable Chat Widget

This client is a lightweight web component built with the Lit library. Its features include:

- Framework-agnostic embeddable UI via Shadow DOM to avoid style and markup conflicts.
- Support for Server-Sent Events (SSE) streaming for responsive live chat.
- Simple snippet-based embedding for inclusion in any web page or app.
- Configurable via HTML attributes to control behavior and appearance.

For development, usage, and embedding examples, see [Embeddable Chat Widget](#13.3).

Sources: [widget/package.json:21-21]()

---

## Chrome Extension

The Chrome Extension integrates Onyx functionality directly into the browser environment:

- Provides a sidebar searchable chat panel accessible by keyboard shortcut.
- Injects contextual search as users browse corporate intranet or web pages.
- Supports opening new tabs with Onyx chat preloaded.
- Connects securely to the Onyx backend to fetch data and user info.

For installation instructions and feature details, see [Chrome Extension](#13.4).

---

## Mobile Application

The Mobile Application delivers a native chat and search experience optimized for iOS and Android devices:

- Built with React Native and Expo.
- Uses NativeWind (Tailwind CSS for React Native) for styling.
- TanStack Query synchronizes server state and caching for offline resilience.
- MMKV handles encrypted local storage for tokens and preferences.
- Implements bearer-token and PKCE OAuth flows for authentication.

For code structure, auth flow, and build instructions, see [Mobile Application](#13.5).

---

## Terraform Provider

The Onyx Terraform Provider enables declarative infrastructure-as-code for Onyx resource management:

- Manage LLM providers, data connectors, and credentials.
- Configure document sets, personas, MCP servers, and user groups.
- Uses Go and the Terraform Plugin SDK to provide resource schemas and lifecycle management.

This provider suits administrators implementing GitOps or automated cloud setup.

For usage and resource documentation, see [Terraform Provider](#13.6).

---

## System Integration Architecture

### Client-to-Backend Connectivity

This diagram illustrates how client applications connect through the Load Balancer to the backend API and services:

```mermaid
graph TD
    subgraph "Client_Space"
        WA["WebApp Next.js"]
        DA["DesktopApp Tauri"]
        CLI["onyx-cli Go"]
        CW["ChatWidget Lit"]
        CE["ChromeExtension"]
        MA["MobileApp ReactNative"]
        TF["TerraformProvider"]
    end

    subgraph "Backend_Space"
        LB["LoadBalancer Nginx"]
        API["FastAPI Server"]
        DB[("PostgreSQL DB")]
        Search["Vespa Search Engine"]
    end

    WA --> LB
    DA --> LB
    CLI --> LB
    CW --> LB
    CE --> LB
    MA --> LB
    TF --> LB
    
    LB --> API
    API --> DB
    API --> Search
```

Sources: [desktop/src-tauri/src/main.rs:48-71](), [cli/cmd/root.go:39-49](), [cli/README.md:36-39]()

---

### Natural Language to Code Entity Mapping: Desktop & CLI

This diagram bridges natural language intents regarding desktop and CLI configuration to their corresponding code entities in the codebase.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_URL["Configure Desktop Server URL"]
        NL_WIN["Handle External Window Links"]
        NL_CFG["Configure CLI PAT and Environment"]
        NL_VER["Check Backend Server Version"]
    end

    subgraph "Code_Entity_Space"
        NL_URL --> CFG_DESKTOP["desktop/src-tauri/src/main.rs"]
        NL_WIN --> NAV_DESKTOP["desktop/src-tauri/src/main.rs"]
        NL_CFG --> ENV_CLI["cli/internal/config/config.go"]
        NL_VER --> VER_CLI["cli/cmd/root.go"]
    end
```

Sources: [desktop/src-tauri/src/main.rs:81-194](), [cli/internal/config/config.go:29-173](), [cli/cmd/root.go:30-63]()

---

### Natural Language to Code Entity Mapping: Search & API Clients

This diagram maps natural language queries and operations to the API client implementations and command handlers.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL_SEARCH["Execute Search Command"]
        NL_CLIENT["Initialize API Client HTTP Timeouts"]
        NL_OVERFLOW["Truncate Output for Non-TTY Callers"]
    end

    subgraph "Code_Entity_Space"
        NL_SEARCH --> CMD_SEARCH["cli/cmd/search.go"]
        NL_CLIENT --> API_CLIENT["cli/internal/api/client.go"]
        NL_OVERFLOW --> WRITER_OVERFLOW["cli/internal/overflow/writer.go"]
    end
```

Sources: [cli/cmd/search.go:20-105](), [cli/internal/api/client.go:23-70](), [cli/internal/overflow/writer.go:15-30]()

---

This concludes the high-level overview of Onyx client applications. Each client is specialized for a particular environment or workflow but shares a consistent backend API, ensuring cohesive integration and extensibility across platforms. For deeper technical details, installation guides, and architecture, please refer to the linked child pages.

---

