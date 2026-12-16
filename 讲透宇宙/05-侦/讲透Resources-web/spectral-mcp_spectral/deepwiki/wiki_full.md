# Page: Spectral Overview

# Spectral Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [assets/demo.gif](assets/demo.gif)
- [cli/main.py](cli/main.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



Spectral is a four-stage pipeline designed to automatically discover, document, and expose web application APIs to AI agents. It captures network traffic from web, mobile, and desktop applications, uses Large Language Models (LLMs) to understand the business semantics of that traffic, and generates Model Context Protocol (MCP) tools that allow agents to interact with these private APIs directly.

The core innovation of Spectral is its ability to correlate UI actions with network traffic [CLAUDE.md:32-33](), allowing it to infer the "business meaning" of endpoints rather than just their technical schema.

## The End-to-End Pipeline

Spectral operates through a structured lifecycle that moves from raw network data to functional AI tools.

```mermaid
graph TD
    subgraph "Capture Space"
        A["Chrome Extension"] -- "Native Messaging" --> E["CaptureBundle"]
        B["MITM Proxy"] -- "CaptureAddon" --> E
        C["WireGuard VPN"] -- "Traffic" --> B
        D["Android Device"] -- "ADB/Patch" --> B
    end

    subgraph "Analysis Space (LLM Assisted)"
        E --> F["analyze.py"]
        F -- "Correlation" --> G["Schema Inference"]
        G --> H["Tool Generation"]
    end

    subgraph "Execution Space"
        H --> I["ToolDefinition"]
        J["Auth Script"] --> K["MCP Server"]
        I --> K
        K -- "stdio" --> L["AI Agent (Claude)"]
    end
    
    style E stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** [CLAUDE.md:26-31](), [cli/main.py:53-62](), [README.md:66-71]()

### 1. Capture
Spectral records HTTPS traffic and UI context. It supports multiple capture methods:
*   **Chrome Extension:** Uses the Chrome DevTools Protocol (`chrome.debugger`) to record web traffic [CLAUDE.md:70]().
*   **MITM Proxy:** A `mitmproxy`-based engine for capturing traffic from desktop apps and CLI tools [cli/commands/capture/proxy.py]().
*   **Android:** Automates pulling, patching (via `apk-mitm-python`), and reinstalling APKs to bypass certificate pinning [CHANGELOG.md:76-81]().
*   **WireGuard VPN:** A specialized mode for capturing traffic from apps that bypass system proxies, such as Flutter applications [CHANGELOG.md:94-98]().

### 2. Analyze
The analysis engine processes `CaptureBundle` data [cli/formats/capture_bundle.py](). It uses an LLM to:
*   Correlate user actions (clicks, navigation) with specific API traces.
*   Infer endpoint patterns and dynamic path parameters.
*   Generate business-friendly descriptions for tools and arguments.
*   Produce OpenAPI 3.1 specs or GraphQL SDL schemas [CLAUDE.md:29-30]().

### 3. Authenticate
Spectral detects the application's authentication flow (e.g., Bearer tokens, Cookies, or POST-based login) and generates a standalone Python script (`auth_acquire.py`) to handle session maintenance [CHANGELOG.md:8-14]().

### 4. Use
The final output is an MCP server that exposes the discovered tools. When an AI agent calls a tool, the server executes a direct HTTP request. If a request fails, Spectral can use an auto-correction loop to patch the tool definition at runtime [README.md:40-41]().

## Key Concepts and Code Entities

The following diagram bridges the high-level pipeline concepts to the specific classes and files within the codebase.

```mermaid
classDiagram
    class CaptureBundle {
        +CaptureManifest manifest
        +List~Trace~ traces
        +List~Context~ contexts
    }
    class ToolDefinition {
        +str name
        +str description
        +ToolRequest request
        +AuthRequirement auth
    }
    class Conversation {
        +ask_text()
        +ask_json()
        +record_usage()
    }
    class MCPServer {
        +handle_list_tools()
        +handle_call_tool()
    }

    CaptureBundle --* Trace : contains
    ToolDefinition --* ToolRequest : defines
    MCPServer ..> ToolDefinition : serves
    Conversation ..> ToolDefinition : generates
```
**Sources:** [cli/formats/capture_bundle.py:1-50](), [cli/formats/mcp_tool.py:1-40](), [cli/helpers/llm/_client.py:1-100](), [cli/commands/mcp/server.py:1-50]()

### Core Data Models
*   **`CaptureBundle`**: The primary storage format for recorded sessions, containing traces, WebSocket connections, and UI metadata [cli/formats/capture_bundle.py]().
*   **`ToolDefinition`**: The Pydantic model representing a discovered API action, including its JSON schema and HTTP template [cli/formats/mcp_tool.py]().
*   **`TokenState`**: Manages persisted authentication credentials and session headers [cli/formats/mcp_tool.py]().

## Navigation Guide

This wiki is organized to follow the Spectral pipeline from setup to advanced usage.

| Section | Description |
| :--- | :--- |
| **[Getting Started](#1.1)** | Installation via `install.sh`, configuration of LLM providers (Anthropic, OpenAI, etc.), and initial setup. |
| **[Architecture and Pipeline](#1.2)** | Technical deep dive into the four-stage pipeline and the managed storage layout in `~/.local/share/spectral/`. |
| **Traffic Capture** | Details on MITM proxy, WireGuard, Chrome Extension, and Android patching. |
| **Analysis Pipelines** | How Spectral generates MCP tools, OpenAPI specs, and GraphQL schemas. |
| **Authentication** | Deep dive into auth script generation and the runtime auth cascade. |
| **MCP Server** | Implementation of the stdio server and request execution logic. |
| **LLM Integration** | The provider abstraction layer and investigation tools used by the LLM. |

**Sources:** [pyproject.toml:5-39](), [CLAUDE.md:35-59](), [README.md:48-64]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [cli/commands/completion.py](cli/commands/completion.py)
- [cli/commands/config.py](cli/commands/config.py)
- [cli/completions/spectral.bash](cli/completions/spectral.bash)
- [cli/completions/spectral.zsh](cli/completions/spectral.zsh)
- [cli/formats/config.py](cli/formats/config.py)
- [cli/helpers/llm/__init__.py](cli/helpers/llm/__init__.py)
- [install.sh](install.sh)

</details>



This page covers the installation, initial configuration, and first-run walkthrough for Spectral. It describes the bootstrap process, the management of the `uv` toolchain, shell completion setup, and the configuration of LLM providers required for traffic analysis.

## Installation and Bootstrapping

Spectral provides a unified `install.sh` script to automate the setup of its environment. The installation process follows a two-stage bootstrap pattern: ensuring the `uv` Python package manager is present and then installing the `spectral-mcp` package as a managed tool.

### The `install.sh` Workflow

1.  **Toolchain Check**: The script first checks for `uv`. If missing, it installs it via the official Astral installer [install.sh:17-23]().
2.  **Package Installation**: It uses `uv tool install spectral-mcp` to install the CLI into an isolated environment, ensuring dependencies do not conflict with system Python packages [install.sh:33-41]().
3.  **Path Verification**: It verifies that `~/.local/bin` (where `uv` installs tools) is in the user's `$PATH` [install.sh:45-55]().
4.  **Completion Setup**: It detects the current shell and appends an `eval` statement to the relevant profile (`.bashrc` or `.zshrc`) to enable tab-completion [install.sh:59-79]().

### Installation Data Flow

The following diagram illustrates how the `install.sh` script interacts with the local system and the `uv` toolchain to establish the Spectral environment.

**Spectral Installation Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Script as "install.sh"
    participant UV as "uv toolchain"
    participant FS as "Filesystem (~/.local/bin)"

    User->>Script: Run install.sh
    Script->>UV: Check for uv
    alt uv missing
        Script->>UV: curl -LsSf astral.sh/uv/install.sh
    end
    Script->>UV: uv tool install spectral-mcp
    UV->>FS: Symlink 'spectral' binary
    Script->>FS: Check spectral --version
    Script->>User: Prompt to source shell profile
```
Sources: [install.sh:1-106]()

---

## Initial Configuration

Spectral relies on Large Language Models (LLMs) to perform semantic analysis of captured traffic, such as inferring parameter roles and generating authentication scripts.

### LLM Provider Setup

The `spectral config` command initiates an interactive session to configure the primary LLM provider. This data is stored in a `Config` Pydantic model [cli/formats/config.py:14-21]().

*   **Default Model**: Spectral defaults to `claude-sonnet-4-5-20250929` [cli/formats/config.py:9]().
*   **Supported Providers**: `anthropic`, `openrouter`, `openai`, `ollama`, and `openai-compatible` [cli/formats/config.py:11]().
*   **Implementation**: The command `config()` [cli/commands/config.py:13-28]() calls `create_config_interactive` [cli/helpers/llm/__init__.py:19](), which prompts the user for an API key and model selection.

### Configuration Storage
The configuration is persisted to a standard location, typically `~/.local/share/spectral/config.json`. The `load_config` helper [cli/commands/config.py:9]() manages reading this file to initialize the `current_model` [cli/helpers/llm/__init__.py:27]() during runtime.

Sources: [cli/commands/config.py:1-28](), [cli/formats/config.py:1-21](), [cli/helpers/llm/__init__.py:1-31]()

---

## Shell Completion

Spectral provides advanced shell completion for `bash` and `zsh`. This includes completion for command groups, subcommands, flags, and dynamically discovered app names.

### Completion Mechanics

Completion is implemented via static scripts located in `cli/completions/`.
*   **Dynamic App Completion**: Both `spectral.zsh` [cli/completions/spectral.zsh:3-6]() and `spectral.bash` [cli/completions/spectral.bash:1-4]() define a function `_spectral_apps` that scans the `$SPECTRAL_HOME/apps` directory. This allows the CLI to suggest captured application names for commands like `spectral mcp analyze <app_name>`.
*   **Generation**: The `spectral completion <shell>` command [cli/commands/completion.py:10-24]() reads these files using `importlib.resources` and prints them to stdout.

**Shell Completion Code Association**
```mermaid
graph TD
    subgraph "CLI Space"
        COMP_CMD["cli/commands/completion.py: completion()"]
        APP_SCAN["cli/completions/spectral.zsh: _spectral_apps()"]
    end

    subgraph "System Space"
        ZSH_RC["~/.zshrc"]
        APP_DIR["~/.local/share/spectral/apps/"]
    end

    COMP_CMD -- "reads" --> APP_SCAN
    ZSH_RC -- "evaluates" --> COMP_CMD
    APP_SCAN -- "ls" --> APP_DIR
    APP_DIR -- "populates" --> ZSH_RC
```
Sources: [cli/commands/completion.py:1-24](), [cli/completions/spectral.zsh:1-26](), [cli/completions/spectral.bash:1-108]()

---

## First-Run Walkthrough

Once installed and configured, a typical first run involves capturing traffic and then analyzing it to generate MCP (Model Context Protocol) tools.

### 1. Start a Capture
The most common way to start is the MITM proxy:
```bash
spectral capture proxy -a my_app
```
This command starts a `mitmproxy` instance. If configured with `--wireguard`, it creates a local VPN endpoint [cli/completions/spectral.zsh:105]().

### 2. Generate Traffic
Interact with the target application while the proxy is running. Spectral captures these traces into the `my_app` bundle.

### 3. Analyze and Generate Tools
Run the analysis pipeline to transform raw traces into structured tool definitions:
```bash
spectral mcp analyze my_app
```
This invokes the LLM (configured in the previous section) to group requests, infer schemas, and produce a `tools.json` file.

### 4. Use with AI Agents
Install the generated tools into a client like Claude Desktop:
```bash
spectral mcp install --target claude-desktop
```
This updates the client configuration to point to `spectral mcp stdio`, allowing the AI to call the newly discovered APIs.

Sources: [install.sh:98-106](), [cli/completions/spectral.zsh:117-139]()

---

# Page: Architecture and Pipeline

# Architecture and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [cli/commands/capture/loader.py](cli/commands/capture/loader.py)
- [cli/commands/mcp/__init__.py](cli/commands/mcp/__init__.py)
- [cli/formats/app_meta.py](cli/formats/app_meta.py)
- [cli/helpers/storage.py](cli/helpers/storage.py)
- [cli/prompts/detect-base-urls.j2](cli/prompts/detect-base-urls.j2)
- [pyproject.toml](pyproject.toml)
- [tests/helpers/test_storage.py](tests/helpers/test_storage.py)
- [uv.lock](uv.lock)

</details>



Spectral is designed as a four-stage pipeline that transforms raw network traffic into semantic, executable MCP tools for AI agents. The architecture prioritizes "LLM at build time, direct HTTP at runtime," ensuring that while the discovery process is intelligent and autonomous, the final tools are fast, deterministic, and cost-effective.

## The Four-Stage Pipeline

The Spectral pipeline consists of four distinct phases: Capture, Analyze, Authenticate, and Use [CLAUDE.md:26-31](). This flow moves data from the "Natural Language Space" (user intent and UI actions) into the "Code Entity Space" (Pydantic models and HTTP requests).

### 1. Capture
Spectral records network traffic and UI context while a user interacts with an application [README.md:68](). Capture methods include a Chrome Extension using the DevTools Protocol, a MITM proxy for mobile and desktop apps, and a WireGuard VPN mode for apps that bypass system proxies [CHANGELOG.md:95-98](). Captured data is stored as a `CaptureBundle` [cli/commands/capture/types.py:19-24]().

### 2. Analyze
An LLM correlates captured UI actions with network traces to infer business meaning [README.md:69](). This stage performs schema inference, identifies dynamic parameters (e.g., IDs in URLs), and groups traces into logical `ToolDefinition` objects [cli/formats/mcp_tool.py:46-52]().

### 3. Authenticate
The CLI detects authentication patterns (Cookies, Bearer tokens, etc.) and generates a Python `auth_acquire.py` script [CHANGELOG.md:8-12](). This script is validated through a "generate + extract + test" loop to ensure the MCP server can maintain a valid session [CHANGELOG.md:11-12]().

### 4. Use
The generated tools are exposed via an MCP stdio server [cli/commands/mcp/server.py:9-10](). When an AI agent calls a tool, the server executes a direct HTTP request using the `build_request` logic, injecting the necessary authentication headers or cookies [cli/commands/mcp/server.py:41-45]().

---

### Pipeline Data Flow Diagram

The following diagram illustrates how data flows through the system, transitioning from raw capture to structured tool definitions.

**Diagram: Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Capture Space"
        A["Chrome Extension / MITM Proxy"] -- "CaptureBundle" --> B["Managed Storage"]
    end

    subgraph "Analysis Space (LLM-First)"
        B -- "traces + context" --> C["analyze.py"]
        C -- "Schema Inference" --> D["infer_schema()"]
        C -- "Prompt: build-tool-instructions.j2" --> E["ToolDefinition"]
    end

    subgraph "Auth Space"
        B -- "auth traces" --> F["auth analyze"]
        F -- "LLM Script Gen" --> G["auth_acquire.py"]
    end

    subgraph "Execution Space (MCP)"
        E -- "Tool Registry" --> H["MCP stdio server"]
        G -- "TokenState" --> H
        H -- "build_request()" --> I["HTTP Request"]
    end

    B["~/.local/share/spectral/apps/"]
    E["ToolDefinition (mcp_tool.py)"]
    G["auth_acquire.py (auth_framework)"]
```
**Sources:** [CLAUDE.md:26-31](), [cli/helpers/storage.py:3-16](), [README.md:66-72](), [CHANGELOG.md:50-54]().

---

## Managed Storage Layout

Spectral uses a managed storage system located at `~/.local/share/spectral/` (overridable via `SPECTRAL_HOME`) [cli/helpers/storage.py:5-16](). This layout ensures that captures, metadata, and tools are organized by application name.

### Directory Structure
| Path | Description |
| :--- | :--- |
| `config.json` | Global configuration (LLM provider, API keys) [cli/helpers/storage.py:33]() |
| `apps/<app_name>/app.json` | `AppMeta` containing display name and base URLs [cli/helpers/storage.py:8]() |
| `apps/<app_name>/captures/` | Subdirectories containing `CaptureBundle` data [cli/helpers/storage.py:9]() |
| `apps/<app_name>/mcp/tools.json` | Persisted `ToolDefinition` objects [cli/helpers/storage.py:43]() |
| `apps/<app_name>/auth/token.json` | `TokenState` (cached credentials/cookies) [cli/helpers/storage.py:34]() |
| `apps/<app_name>/auth/auth_acquire.py` | Generated authentication script [cli/helpers/storage.py:23]() |

### App Name Validation
Application names are validated against the regex `^[a-z0-9]+(-[a-z0-9]+)*$` to ensure they are filesystem-safe [cli/helpers/storage.py:36](). Catalog apps use the `owner__app` convention [cli/helpers/storage.py:50-51]().

**Sources:** [cli/helpers/storage.py:1-16](), [cli/helpers/storage.py:36-65](), [tests/helpers/test_storage.py:1-44]().

---

## LLM-First Architecture Principles

Spectral follows specific architectural principles to balance the power of LLMs with the reliability of traditional code.

### 1. Build-Time Intelligence, Runtime Determinism
The LLM is used heavily during `analyze` and `auth analyze` to understand complex JSON structures and auth flows [README.md:42](). However, once the `ToolDefinition` and `auth_acquire.py` are generated, the MCP server performs direct HTTP calls without LLM overhead [README.md:42]().

### 2. Lazy-Loading Design
To keep the CLI responsive (e.g., making `spectral --help` fast), heavy dependencies like `mitmproxy`, `pydantic_ai`, and `yaml` are lazy-imported inside functions [CLAUDE.md:6](). Internal CLI code is imported at the top level to maintain type safety [CLAUDE.md:6]().

### 3. Self-Repairing Tools
When a generated tool fails during execution, the MCP server can feed the error back to the LLM to patch the `ToolDefinition` automatically [README.md:40](). This is controlled via `--auto-correct-attempts` [ROADMAP.md:11-13]().

### 4. Natural Language to Code Mapping
The analysis pipeline maps high-level user actions (found in `ContextMeta`) to specific network requests (`TraceMeta`).

**Diagram: Context-to-Trace Correlation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["ContextMeta (capture_bundle.py)"]
        A --> B["'User clicked Search'"]
    end

    subgraph "Code Entity Space"
        C["TraceMeta (capture_bundle.py)"]
        D["ToolDefinition (mcp_tool.py)"]
        
        B -- "Correlator" --> C
        C -- "analyze.py" --> D
    end

    D -- "ToolRequest" --> E["build_request()"]
```
**Sources:** [CLAUDE.md:33](), [cli/formats/capture_bundle.py:1-30](), [cli/formats/mcp_tool.py:46-70]().

---

## Key Implementation Details

### Capture Bundle Format
The `CaptureBundle` is the primary data exchange format. It is stored as a flat directory in managed storage but can be exported/imported as a ZIP file [cli/commands/capture/loader.py:1-30]().

*   **`manifest.json`**: Metadata about the capture session (browser, duration, method) [cli/formats/capture_bundle.py:16-17]().
*   **`traces/`**: JSON files for each request/response pair, with separate `.bin` files for large bodies [cli/commands/capture/loader.py:51-68]().
*   **`timeline.json`**: A chronological sequence of events linking traces and UI contexts [cli/formats/capture_bundle.py:19]().

### The Auth Cascade
At runtime, the MCP server follows an "auth cascade" to inject credentials:
1.  Check `token.json` for valid cached tokens/cookies [cli/helpers/storage.py:33-34]().
2.  If expired or missing, execute `auth_acquire.py` [CHANGELOG.md:11-12]().
3.  Inject the resulting `TokenState` into the `ToolRequest` [cli/formats/mcp_tool.py:19]().

**Sources:** [cli/commands/capture/loader.py:178-205](), [cli/helpers/storage.py:154-187](), [CHANGELOG.md:8-23]().

---

# Page: Traffic Capture

# Traffic Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/_mitmproxy.py](cli/commands/capture/_mitmproxy.py)
- [cli/commands/capture/_wireguard.py](cli/commands/capture/_wireguard.py)
- [cli/commands/capture/discover.py](cli/commands/capture/discover.py)
- [cli/commands/capture/proxy.py](cli/commands/capture/proxy.py)
- [cli/commands/capture/types.py](cli/commands/capture/types.py)
- [cli/formats/capture_bundle.py](cli/formats/capture_bundle.py)
- [extension/background/network.js](extension/background/network.js)
- [tests/capture/test_proxy.py](tests/capture/test_proxy.py)
- [tests/capture/test_types.py](tests/capture/test_types.py)

</details>



Spectral provides multiple capture methods to observe and record network traffic from web browsers, mobile applications, and system-level processes. This traffic is collected into standardized `CaptureBundle` objects, which serve as the ground truth for subsequent analysis and tool generation.

The capture subsystem is designed to be extensible, supporting everything from high-level browser extensions to low-level VPN-based interception.

### Capture Pipeline Overview

The capture process follows a consistent lifecycle regardless of the method used:
1.  **Interception**: Traffic is intercepted via a proxy, debugger, or VPN.
2.  **Normalization**: Raw network events are converted into a unified `Trace` model [cli/commands/capture/types.py:27-33]().
3.  **Enrichment**: Metadata such as `__typename` for GraphQL [cli/commands/capture/proxy.py:94-99]() or UI context for browser actions [extension/background/network.js:119-122]() is injected or associated.
4.  **Bundling**: Traces, WebSocket connections, and UI contexts are packaged into a `.zip` bundle containing a `CaptureManifest` [cli/formats/capture_bundle.py:31-41]().

### Code Entity Space: Capture Components

The following diagram maps the logical capture components to their corresponding code entities and data models.

**Diagram: Capture Component Mapping**
```mermaid
graph TD
    subgraph "Capture Methods"
        Proxy["MITM Proxy"] -- "uses" --> CA["CaptureAddon"]
        WG["WireGuard VPN"] -- "uses" --> CA
        Chrome["Chrome Extension"] -- "uses" --> BG["background/network.js"]
        Android["Android Pipeline"] -- "uses" --> ADB["adb.py / patch.py"]
    end

    subgraph "Data Normalization"
        CA -- "produces" --> T1["Trace (Pydantic)"]
        BG -- "produces" --> T2["Trace (JSON)"]
        T1 -- "persisted in" --> CB["CaptureBundle"]
        T2 -- "persisted in" --> CB
    end

    subgraph "Entities (cli/formats/capture_bundle.py)"
        CB -- "has" --> Manifest["CaptureManifest"]
        CB -- "has" --> Trace["TraceMeta"]
        CB -- "has" --> WS["WsConnectionMeta"]
        CB -- "has" --> Context["ContextMeta"]
    end

    style Proxy stroke-width:2px
    style Chrome stroke-width:2px
    style CB stroke-dasharray: 5 5
```
Sources: [cli/commands/capture/proxy.py:94-107](), [extension/background/network.js:97-124](), [cli/formats/capture_bundle.py:31-108](), [cli/commands/capture/types.py:59-69]()

---

### Available Capture Methods

#### 1. MITM Proxy and WireGuard Capture
The primary capture engine uses `mitmproxy` to intercept HTTP and WebSocket traffic. It supports a "regular" proxy mode and a "WireGuard" mode for capturing traffic from devices or applications that ignore system proxy settings (e.g., Flutter apps).

*   **Key Class**: `CaptureAddon` [cli/commands/capture/proxy.py:94-105]() handles the conversion of `HTTPFlow` objects to `Trace` objects.
*   **GQL Injection**: Automatically injects `__typename` into GraphQL queries to aid in schema discovery [cli/commands/capture/_mitm_gql_injection.py:1-10]().
*   **Discovery**: A specialized `DiscoveryAddon` allows for domain discovery using TLS SNI passthrough without active interception [cli/commands/capture/discover.py:16-30]().

For details, see [MITM Proxy and WireGuard Capture](#2.1).

#### 2. Chrome Extension Capture
A Manifest V3 extension that uses the `chrome.debugger` API to capture traffic directly from the browser's DevTools Protocol. This method is ideal for web applications as it captures rich UI context (clicks, inputs) alongside network traces.

*   **Filtering**: Automatically skips static assets (images, CSS, JS) to reduce noise [extension/background/network.js:18-28]().
*   **Context Linking**: Associates network traces with the specific UI element that initiated them using `findContextRefs` [extension/background/network.js:119]().

For details, see [Chrome Extension Capture](#2.2).

#### 3. Android APK Capture
A specialized pipeline for capturing traffic from Android applications. It automates the process of pulling an APK via ADB, patching it to bypass certificate pinning, and reinstalling it to route traffic through the Spectral proxy.

*   **Tooling**: Utilizes `adb.py` for device interaction [cli/commands/android/external_tools/adb.py]() and `patch.py` for APK modification.
*   **App Identification**: Uses `ForegroundAppPoller` to track which application is currently active on the device during capture [cli/commands/capture/proxy.py:50-57]().

For details, see [Android APK Capture](#2.3).

---

### Data Model and Persistence

All capture methods converge on the `CaptureBundle` format. This format is designed to be portable and mergeable.

**Diagram: Trace Lifecycle to Persistence**
```mermaid
sequenceDiagram
    participant App as "Target Application"
    participant Interceptor as "CaptureAddon / Extension"
    participant Normalizer as "flow_to_trace()"
    participant Storage as "CaptureBundle (.zip)"

    App->>Interceptor: HTTP Request/Response
    Interceptor->>Normalizer: raw flow data
    Note over Normalizer: maps to TraceMeta [cli/formats/capture_bundle.py:77]
    Normalizer->>Storage: Trace + Binary Payloads
    Note over Storage: stored in ~/.local/share/spectral/
```
Sources: [cli/commands/capture/_mitmproxy.py:35-79](), [cli/formats/capture_bundle.py:77-87](), [cli/commands/capture/types.py:59-69]()

#### Capture Bundle Format
The bundle is a ZIP file containing:
*   `manifest.json`: Metadata about the capture session [cli/formats/capture_bundle.py:31]().
*   `traces/`: Individual JSON files for trace metadata and `.bin` files for request/response bodies.
*   `timeline.json`: A chronological sequence of all events (traces, UI contexts, WebSocket messages) [cli/formats/capture_bundle.py:157-159]().

When multiple captures are combined, Spectral uses `merge_bundles` to deconflict IDs by applying a 3-digit capture index prefix (e.g., `t_0001` becomes `t_001_0001`) [cli/commands/capture/types.py:195-202]().

For details, see [Capture Bundle Format](#2.4).

### Summary Table: Capture Method Comparison

| Feature | MITM Proxy | WireGuard VPN | Chrome Extension | Android Pipeline |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Use** | Generic API traffic | Proxy-unaware apps | Web applications | Mobile apps |
| **UI Context** | No | No | Yes (Rich) | No |
| **Interception** | System Proxy | TUN Interface | DevTools Protocol | Patched APK + Proxy |
| **Auth Capture** | Yes | Yes | Yes | Yes |

Sources: [cli/commands/capture/proxy.py:188-209](), [cli/commands/capture/discover.py:52-69](), [extension/background/network.js:135-185](), [cli/commands/capture/types.py:59-69]()

---

# Page: MITM Proxy and WireGuard Capture

# MITM Proxy and WireGuard Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/_mitm_gql_injection.py](cli/commands/capture/_mitm_gql_injection.py)
- [cli/commands/capture/_mitmproxy.py](cli/commands/capture/_mitmproxy.py)
- [cli/commands/capture/_wireguard.py](cli/commands/capture/_wireguard.py)
- [cli/commands/capture/discover.py](cli/commands/capture/discover.py)
- [cli/commands/capture/proxy.py](cli/commands/capture/proxy.py)
- [cli/formats/capture_bundle.py](cli/formats/capture_bundle.py)
- [extension/background/network.js](extension/background/network.js)
- [tests/capture/test_graphql_utils.py](tests/capture/test_graphql_utils.py)
- [tests/capture/test_proxy.py](tests/capture/test_proxy.py)

</details>



This page details the implementation of Spectral's network capture engine based on `mitmproxy`. This subsystem is responsible for intercepting HTTP/HTTPS and WebSocket traffic, identifying the source application, and preparing data for downstream analysis.

## Core Capture Engine

The capture engine is built on `mitmproxy`, utilizing its asynchronous `DumpMaster` to run a proxy server in a background daemon thread [cli/commands/capture/_mitmproxy.py:130-167]().

### Data Flow: Flow to Trace

The system converts `mitmproxy.http.HTTPFlow` objects into Spectral `Trace` models. This transformation flattens the request/response cycle and calculates timing metrics [cli/commands/capture/_mitmproxy.py:35-79]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Trace ID** | Prefixed counter (e.g., `t_0001`) [cli/commands/capture/proxy.py:120-121]() |
| **Timing** | Calculated as `(resp.timestamp_end - req.timestamp_start) * 1000` [cli/commands/capture/_mitmproxy.py:54-55]() |
| **Body Storage** | Binary bodies are referenced via `body_file` pointers (e.g., `t_0001_request.bin`) [cli/commands/capture/_mitmproxy.py:66-73]() |
| **Initiator** | Hardcoded to `proxy` for this capture method [cli/commands/capture/_mitmproxy.py:77]() |

**Sources:** [cli/commands/capture/_mitmproxy.py:35-79](), [cli/commands/capture/proxy.py:119-121]()

### CaptureAddon

The `CaptureAddon` is the primary interceptor. It implements the `response` event hook to collect completed flows while ignoring `OPTIONS` (CORS) and WebSocket flows (which are handled separately) [cli/commands/capture/proxy.py:112-118]().

#### App Attribution
Traffic is attributed to specific applications using an `AppProvider` [cli/commands/capture/proxy.py:78]():
1.  **FixedAppProvider**: Used when a specific app name is provided via CLI (e.g., `-a my-app`) [cli/commands/capture/proxy.py:33-41]().
2.  **ForegroundAppPoller**: A background thread that polls ADB to detect the active Android package [cli/commands/capture/proxy.py:50-75]().

**Sources:** [cli/commands/capture/proxy.py:94-131](), [cli/commands/capture/proxy.py:33-75]()

## Capture System Architecture

The following diagram illustrates the relationship between the MITM proxy infrastructure and the code entities that manage data extraction.

**Diagram: Capture Entity Mapping**
```mermaid
graph TD
    subgraph "External World"
        Device["Client Device / Android"]
    end

    subgraph "mitmproxy Process Space"
        DM["mitmproxy.tools.dump.DumpMaster"]
        Addon["CaptureAddon"]
        GQL["inject_typename_into_flow"]
    end

    subgraph "Code Entity Space"
        run_mitmproxy["_mitmproxy.py: run_mitmproxy()"]
        flow_to_trace["_mitmproxy.py: flow_to_trace()"]
        AppPoller["proxy.py: ForegroundAppPoller"]
        BundleBuilder["proxy.py: build_bundles_by_app()"]
    end

    Device -- "HTTP/HTTPS" --> DM
    DM -- "Event: request" --> GQL
    DM -- "Event: response" --> Addon
    run_mitmproxy -- "Spawns" --> DM
    Addon -- "Calls" --> flow_to_trace
    Addon -- "Polls" --> AppPoller
    Addon -- "Groups Traces" --> BundleBuilder
```
**Sources:** [cli/commands/capture/_mitmproxy.py:130-167](), [cli/commands/capture/proxy.py:94-131](), [cli/commands/capture/proxy.py:132-181]()

## WireGuard VPN Mode

Spectral supports a WireGuard VPN mode to capture traffic from applications that ignore system proxy settings (e.g., Flutter apps or apps using custom certificate pinning bypasses).

### Implementation
Spectral utilizes `mitmproxy_rs` to generate WireGuard configurations.
*   **Key Persistence**: Keys are stored in `$SPECTRAL_HOME/wireguard.conf` to ensure the tunnel configuration remains stable across sessions [cli/commands/capture/_wireguard.py:34-48]().
*   **Mode Specification**: The proxy is launched with the mode `wireguard:<path_to_conf>` [cli/commands/capture/_wireguard.py:65]().
*   **IP Resolution**: The system attempts to detect the local IP via a UDP socket to `8.8.8.8` to populate the `Endpoint` field in the client config [cli/commands/capture/_wireguard.py:12-21]().

**Sources:** [cli/commands/capture/_wireguard.py:1-67]()

## Domain Filtering and Discovery

### Discovery Mode (SNI-only)
The `DiscoveryAddon` allows users to identify which domains an app contacts without performing MITM decryption. It intercepts the TLS `ClientHello` and logs the Server Name Indication (SNI) [cli/commands/capture/discover.py:16-30]().
*   **Implementation**: Sets `data.ignore_connection = True` to allow the connection to pass through untouched [cli/commands/capture/discover.py:29]().

### Domain Filtering
When running in full proxy mode, Spectral supports filtering via `allow_hosts` and `ignore_hosts`.
*   **Pattern Matching**: The `_domain_to_regex` function converts glob-style patterns (e.g., `*.example.com`) into valid regex for `mitmproxy` [cli/commands/capture/_mitmproxy.py:106-128]().

**Sources:** [cli/commands/capture/discover.py:16-30](), [cli/commands/capture/_mitmproxy.py:106-128]()

## GraphQL __typename Injection

To facilitate accurate GraphQL schema inference, Spectral injects `__typename` into every selection set of intercepted GraphQL queries. This ensures that the JSON response contains explicit type information for every object.

### Transformation Logic
The `inject_typename` function uses `graphql-core` to parse the query AST and visit every `SelectionSetNode`. If `__typename` is missing, it is appended to the selections [cli/commands/capture/_mitm_gql_injection.py:20-55]().

**Diagram: GraphQL Injection Pipeline**
```mermaid
graph LR
    subgraph "mitmproxy.http.HTTPFlow"
        ReqBody["Request Content (JSON)"]
    end

    subgraph "Injection Logic"
        Parser["graphql.parse()"]
        Visitor["_Injector(Visitor)"]
        Printer["graphql.print_ast()"]
    end

    ReqBody -- "Extract 'query'" --> Parser
    Parser -- "AST" --> Visitor
    Visitor -- "Modified AST" --> Printer
    Printer -- "Encoded JSON" --> ReqBody
```

### Flow Integration
The `inject_typename_into_flow` function performs the following checks before attempting injection [cli/commands/capture/_mitm_gql_injection.py:58-95]():
1.  Verifies the method is `POST`.
2.  Checks for `application/json` content type.
3.  Detects standard or batched (list) GraphQL request shapes.

**Sources:** [cli/commands/capture/_mitm_gql_injection.py:20-95]()

## Capture Bundle Assembly

After the proxy session terminates, the `CaptureAddon` aggregates traces into `CaptureBundle` objects.

1.  **Grouping**: Traces are grouped by the `app_package` detected during the session [cli/commands/capture/proxy.py:139-142]().
2.  **Base URL Detection**: For each bundle, the system identifies the most frequent host to set as the `base_url` [cli/commands/capture/proxy.py:149-154]().
3.  **Timeline Generation**: A `Timeline` object is constructed containing `TimelineEvent` entries for every trace, sorted by timestamp [cli/commands/capture/proxy.py:167-171]().
4.  **Persistence**: Bundles are serialized and stored in the managed storage layout via `storage.import_capture` [cli/commands/capture/proxy.py:212-219]().

**Sources:** [cli/commands/capture/proxy.py:132-181](), [cli/commands/capture/proxy.py:212-219]()

---

# Page: Chrome Extension Capture

# Chrome Extension Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/round.png](assets/round.png)
- [cli/commands/extension/host.py](cli/commands/extension/host.py)
- [extension/background/background.js](extension/background/background.js)
- [extension/background/capture.js](extension/background/capture.js)
- [extension/background/graphql.js](extension/background/graphql.js)
- [extension/background/native.js](extension/background/native.js)
- [extension/background/state.js](extension/background/state.js)
- [extension/background/utils.js](extension/background/utils.js)
- [extension/icons/icon128.png](extension/icons/icon128.png)
- [extension/icons/icon48.png](extension/icons/icon48.png)
- [extension/manifest.json](extension/manifest.json)
- [extension/popup/capture.js](extension/popup/capture.js)
- [extension/popup/popup.css](extension/popup/popup.css)
- [extension/popup/popup.html](extension/popup/popup.html)
- [extension/popup/popup.js](extension/popup/popup.js)
- [extension/popup/ui.js](extension/popup/ui.js)

</details>



The Spectral Chrome Extension provides a high-fidelity capture mechanism for web applications. Unlike the MITM proxy, it operates within the browser's security context, allowing it to capture traffic without requiring CA certificate installation. It utilizes the **Chrome DevTools Protocol (CDP)** via the `chrome.debugger` API to intercept network requests, WebSocket frames, and UI events.

## System Architecture

The extension is built as a Manifest V3 service worker with a companion content script for UI context monitoring.

### Data Flow Diagram
The following diagram illustrates the flow from a browser action to the persistence of a `CaptureBundle` in the Spectral CLI.

```mermaid
sequenceDiagram
    participant B as Browser Tab
    participant CS as content.js
    participant SW as background.js
    participant CD as chrome.debugger
    participant NM as Native Messaging Host
    participant CLI as Spectral CLI

    Note over B, SW: Capture Lifecycle: IDLE → CAPTURING
    SW->>CD: attach({tabId}) [extension/background/capture.js:109]()
    SW->>CD: sendCommand("Network.enable") [extension/background/capture.js:112]()
    SW->>CD: sendCommand("Fetch.enable") [extension/background/capture.js:122]()
    
    B->>CD: Network Request / WS Frame
    CD-->>SW: onDebuggerEvent [extension/background/background.js:41]()
    SW->>SW: handleFetchRequestPaused (GraphQL Logic) [extension/background/graphql.js:159]()
    
    B->>CS: Click / Input Event
    CS->>SW: sendMessage({type: "ADD_CONTEXT"}) [extension/background/capture.js:38]()
    
    Note over B, SW: Stop & Send
    SW->>NM: sendNativeMessage("com.spectral.capture_host") [extension/background/native.js:112]()
    NM->>CLI: deserialize_bundle(msg) [cli/commands/extension/host.py:57]()
    CLI->>CLI: store_capture(bundle) [cli/commands/extension/host.py:133]()
```

**Sources:**
- `extension/background/background.js` [1-195]()
- `extension/background/capture.js` [80-159]()
- `extension/background/native.js` [23-123]()
- `cli/commands/extension/host.py` [105-154]()

---

## Traffic Interception via CDP

The extension monitors the `chrome.debugger.onEvent` stream to reconstruct HTTP traces and WebSocket sessions.

### Key Event Handlers
| CDP Method | Implementation Function | Purpose |
| :--- | :--- | :--- |
| `Network.requestWillBeSent` | `handleRequestWillBeSent` | Captures initial request metadata and URL. |
| `Network.responseReceived` | `handleResponseReceived` | Captures status codes and headers. |
| `Network.loadingFinished` | `handleLoadingFinished` | Triggers body retrieval via `Network.getResponseBody`. |
| `Network.webSocketFrameSent` | `handleWebSocketFrameSent` | Intercepts outgoing WS payloads. |
| `Network.webSocketFrameReceived` | `handleWebSocketFrameReceived` | Intercepts incoming WS payloads. |

**Sources:**
- `extension/background/background.js` [41-83]()
- `extension/background/capture.js` [112-114]()

---

## GraphQL Interception & Manipulation

Spectral uses the `Fetch` CDP domain to intercept and modify GraphQL traffic before it leaves the browser. This is critical for accurate schema inference.

### 1. `__typename` Injection
The function `injectTypename` performs a lightweight, brace-tracking scan of GraphQL query strings to inject the `__typename` meta-field into every selection set. This ensures that the captured JSON responses contain explicit type information for the Analysis Pipeline.

### 2. APQ Blocking (Automatic Persisted Queries)
If a client uses Apollo APQ (sending a hash instead of a query string), the extension intercepts the request and returns a synthetic `PersistedQueryNotFound` error. This forces the web application to retry with the full query text, which Spectral then captures.

```mermaid
graph TD
    subgraph "GraphQL Interceptor [extension/background/graphql.js]"
        A["Fetch.requestPaused"] --> B{"isGraphQLItem?"}
        B -- "No" --> C["Fetch.continueRequest"]
        B -- "Yes" --> D{"isPersistedQuery?"}
        D -- "Yes (Hash only)" --> E["fulfillWithJson (Error)"]
        D -- "No (Full Query)" --> F["injectTypename(query)"]
        F --> G["Fetch.continueRequest (Modified)"]
    end
```

**Sources:**
- `extension/background/graphql.js` [15-81](), [159-206]()
- `extension/background/capture.js` [122-124]()

---

## Native Messaging & CLI Communication

The extension communicates with the Spectral CLI using a length-prefixed JSON protocol over standard I/O, defined in the `Native Messaging` spec.

### The Host Implementation
The Python side of the bridge is handled by `cli/commands/extension/host.py`.

*   **`read_message`**: Reads the 4-byte little-endian length prefix followed by the JSON payload `[cli/commands/extension/host.py:31-40]()`.
*   **`deserialize_bundle`**: Converts the JSON message into a `CaptureBundle` Pydantic model. It specifically handles `*_b64` fields (like `request_body_b64`) by decoding them back into raw bytes `[cli/commands/extension/host.py:57-102]()`.
*   **`run_host`**: The main loop that handles `ping` (for connection health) and `store_capture` (to save data to `~/.local/share/spectral/`) `[cli/commands/extension/host.py:105-154]()`.

### Extension-Side Transmission
The `sendCapture` function in `extension/background/native.js` prepares the payload:
1.  **Slugification**: Converts the app domain into a valid directory name using `slugify` `[extension/background/native.js:34-36]()`.
2.  **Base64 Encoding**: Converts binary request/response bodies into strings using `bytesToBase64` `[extension/background/native.js:11-18]()`.
3.  **Manifest Generation**: Attaches browser metadata and capture statistics `[extension/background/native.js:38-59]()`.

**Sources:**
- `cli/commands/extension/host.py` [1-159]()
- `extension/background/native.js` [23-123]()

---

## UI and State Management

The extension's lifecycle is managed by a central `captureState` object.

| State | Description |
| :--- | :--- |
| `IDLE` | Default state; extension is ready. |
| `ATTACHING` | Transitioning as `chrome.debugger.attach` is called. |
| `CAPTURING` | Active interception of network and UI events. |
| `SENDING` | Compiling data and transmitting to the Native Host. |

### UI Context Capture
The extension injects `content/content.js` into the target tab. This script monitors clicks and inputs, sending them to the background worker via `ADD_CONTEXT` `[extension/background/capture.js:38-75]()`. If the user navigates to a new page (non-SPA), the background worker detects the `complete` status in `onTabUpdated` and re-injects the script `[extension/background/background.js:90-99]()`.

**Sources:**
- `extension/background/state.js` [10-10]()
- `extension/background/background.js` [7-8](), [90-99]()
- `extension/popup/ui.js` [39-98]()

---

# Page: Android APK Capture

# Android APK Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/android/__init__.py](cli/commands/android/__init__.py)
- [cli/commands/android/external_tools/__init__.py](cli/commands/android/external_tools/__init__.py)
- [cli/commands/android/external_tools/adb.py](cli/commands/android/external_tools/adb.py)
- [cli/commands/android/external_tools/subprocess.py](cli/commands/android/external_tools/subprocess.py)
- [cli/commands/android/install.py](cli/commands/android/install.py)
- [cli/commands/android/patch.py](cli/commands/android/patch.py)
- [cli/commands/android/pull.py](cli/commands/android/pull.py)
- [cli/commands/android/replace.py](cli/commands/android/replace.py)
- [cli/commands/android/uninstall.py](cli/commands/android/uninstall.py)
- [tests/android/test_adb.py](tests/android/test_adb.py)
- [tests/android/test_cmd.py](tests/android/test_cmd.py)
- [tests/android/test_patch.py](tests/android/test_patch.py)
- [tests/android/test_subprocess.py](tests/android/test_subprocess.py)

</details>



The Android capture pipeline provides a suite of tools to extract, modify, and reinstall Android applications to bypass security restrictions like certificate pinning. This enables Spectral to route encrypted mobile traffic through the MITM proxy for analysis.

## Pipeline Overview

The Android capture workflow is designed to automate the complex process of preparing an app for traffic inspection. It consists of pulling the original binaries from a device, patching them to trust user-installed CA certificates, and reinstalling the modified version.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| `adb.py` | Low-level wrapper for Android Debug Bridge commands (pull, install, shell settings). |
| `patch.py` | Integration with `apk-mitm-python` to inject network security configurations. |
| `replace.py` | Orchestration logic to perform the full pull-patch-replace cycle in one step. |
| `subprocess.py` | Standardized execution of external CLI tools with timeout and error handling. |

**Sources:**
- [cli/commands/android/external_tools/adb.py:1-13]()
- [cli/commands/android/patch.py:1-12]()
- [cli/commands/android/replace.py:13-20]()

---

## ADB Integration and APK Extraction

Spectral interacts with Android devices primarily through `adb.py`. This module abstracts the differences between single APKs and modern App Bundles (Split APKs).

### APK vs APKS Handling
When a package is targeted for capture, the system first identifies all associated paths on the device using `pm path` [cli/commands/android/external_tools/adb.py:58-82]().
- **Single APK:** Pulled directly as a `.apk` file [cli/commands/android/external_tools/adb.py:121-123]().
- **Split APKs:** Multiple `.apk` files are pulled to a temporary directory and bundled into a `.apks` (ZIP) container [cli/commands/android/external_tools/adb.py:125-144]().

### Proxy Configuration
To route traffic, Spectral can programmatically set a global HTTP proxy on the device using the Android settings provider [cli/commands/android/external_tools/adb.py:182-196]().

**Entity Mapping: ADB Command Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["List Packages"]
        B["Extract App"]
        C["Set Proxy"]
    end

    subgraph "Code Entity Space (adb.py)"
        A --> LIST["list_packages()"]
        B --> PULL["pull_apks()"]
        C --> PROXY["set_proxy()"]
        
        LIST -- "adb shell pm list" --> DEV["Android Device"]
        PULL -- "adb pull" --> DEV
        PROXY -- "adb shell settings put" --> DEV
    end
```

**Sources:**
- [cli/commands/android/external_tools/adb.py:35-55]()
- [cli/commands/android/external_tools/adb.py:106-144]()
- [cli/commands/android/external_tools/adb.py:182-196]()

---

## APK Patching Pipeline

The `patch_apk` function [cli/commands/android/patch.py:18-27]() is the core of the certificate pinning bypass. It leverages `apk-mitm-python` to perform smali-level modifications.

### Patching Steps
1. **Network Security Config:** Modifies `res/xml/network_security_config.xml` to trust user-added CAs.
2. **Pinning Bypass:** Injects patches for common libraries like OkHttp and JSSE.
3. **Certificate Embedding:** Optionally embeds the `mitmproxy-ca-cert.pem` found in the user's home directory [cli/commands/android/patch.py:12-12]().
4. **Signing:** Uses `UberApkSigner` to re-sign the modified binaries so they can be installed on-device [cli/commands/android/patch.py:40-40]().

**Execution Flow: patch_apk**
```mermaid
sequenceDiagram
    participant CLI as "patch_cmd"
    participant P as "patch_apk"
    participant M as "_run_apk_mitm"
    participant EXT as "apk-mitm-python"

    CLI->>P: Call with input Path
    P->>M: asyncio.run()
    M->>EXT: Initialize Apktool & UberApkSigner
    M->>EXT: patch_fn(input, output, cert)
    EXT-->>M: Complete
    M-->>P: Return output Path
    P-->>CLI: Return Path
```

**Sources:**
- [cli/commands/android/patch.py:18-27]()
- [cli/commands/android/patch.py:33-60]()
- [cli/commands/android/patch.py:70-85]()

---

## Orchestration: The Replace Command

The `replace` command [cli/commands/android/replace.py:13-50]() provides a high-level abstraction that chains multiple operations. This is the recommended entry point for users looking to capture traffic from a new app.

### Lifecycle of `spectral android replace <package>`
1. **Verification:** Calls `check_adb()` to ensure the device is reachable [cli/commands/android/replace.py:30-30]().
2. **Pull:** Downloads the original app to a temporary directory [cli/commands/android/replace.py:37-38]().
3. **Patch:** Applies the MITM patches [cli/commands/android/replace.py:40-41]().
4. **Uninstall:** Removes the original (unpatched) version from the device [cli/commands/android/replace.py:43-44]().
5. **Install:** Installs the newly patched version [cli/commands/android/replace.py:46-47]().

**Sources:**
- [cli/commands/android/replace.py:13-50]()
- [cli/commands/android/external_tools/adb.py:147-156]()
- [cli/commands/android/external_tools/adb.py:172-178]()

---

## CLI Command Reference

The Android subsystem is registered under the `android` group in the main CLI [cli/commands/android/__init__.py:15-26]().

| Command | Function | Description |
| :--- | :--- | :--- |
| `list` | `list_cmd` | Lists installed packages, optionally filtered. |
| `pull` | `pull` | Downloads APKs/APKS from device. |
| `patch` | `patch_cmd` | Runs the patching pipeline on a local file. |
| `install` | `install` | Installs a `.apk` or `.apks` bundle. |
| `uninstall`| `uninstall` | Removes a package from the device. |
| `replace` | `replace` | Automated pull → patch → reinstall cycle. |

**Sources:**
- [cli/commands/android/__init__.py:1-26]()
- [cli/commands/android/list.py:8-8]() (reference)
- [cli/commands/android/pull.py:12-25]()
- [cli/commands/android/install.py:12-15]()
- [cli/commands/android/uninstall.py:10-13]()

---

# Page: Capture Bundle Format

# Capture Bundle Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/_mitmproxy.py](cli/commands/capture/_mitmproxy.py)
- [cli/commands/capture/_wireguard.py](cli/commands/capture/_wireguard.py)
- [cli/commands/capture/discover.py](cli/commands/capture/discover.py)
- [cli/commands/capture/loader.py](cli/commands/capture/loader.py)
- [cli/commands/capture/types.py](cli/commands/capture/types.py)
- [cli/formats/app_meta.py](cli/formats/app_meta.py)
- [cli/formats/capture_bundle.py](cli/formats/capture_bundle.py)
- [cli/prompts/detect-base-urls.j2](cli/prompts/detect-base-urls.j2)
- [tests/capture/test_types.py](tests/capture/test_types.py)

</details>



The **Capture Bundle** is the core data exchange format in Spectral. It encapsulates all data collected during a capture session—HTTP traces, WebSocket connections, UI interaction contexts, and a unified timeline—into a structured, portable format. Bundles can be stored as flat directories for active analysis or compressed into `.zip` files for distribution and archival.

## Data Model Overview

Spectral uses Pydantic models to define the metadata schema and standard Python dataclasses to manage in-memory representations that include binary payloads (request/response bodies).

### Core Entities

| Entity | Pydantic Model | In-Memory Wrapper | Description |
| :--- | :--- | :--- | :--- |
| **Manifest** | `CaptureManifest` | N/A | Metadata about the session: app name, duration, stats, and capture method. |
| **Trace** | `TraceMeta` | `Trace` | A single HTTP request/response pair, including headers and timing. |
| **WebSocket** | `WsConnectionMeta` | `WsConnection` | A persistent socket connection containing a list of `WsMessage` objects. |
| **Context** | `ContextMeta` | `Context` | A snapshot of the UI state (DOM elements, page URL) at the time of an action. |
| **Timeline** | `Timeline` | N/A | A chronologically ordered list of references to all events in the bundle. |

### Data Relationship Diagram

The following diagram illustrates how the various components of a `CaptureBundle` relate to one another and the specific code entities that define them.

```mermaid
classDiagram
    class CaptureBundle {
        +CaptureManifest manifest
        +list~Trace~ traces
        +list~WsConnection~ ws_connections
        +list~Context~ contexts
        +Timeline timeline
    }

    class Trace {
        +TraceMeta meta
        +bytes request_body
        +bytes response_body
    }

    class WsConnection {
        +WsConnectionMeta meta
        +list~WsMessage~ messages
    }

    class Timeline {
        +list~TimelineEvent~ events
    }

    class TraceMeta {
        +str id
        +int timestamp
        +RequestMeta request
        +ResponseMeta response
        +list~str~ context_refs
    }

    CaptureBundle *-- CaptureManifest : [cli/formats/capture_bundle.py:31-41]()
    CaptureBundle *-- Trace : [cli/commands/capture/types.py:27-32]()
    CaptureBundle *-- WsConnection : [cli/commands/capture/types.py:44-49]()
    CaptureBundle *-- Timeline : [cli/formats/capture_bundle.py:157-159]()
    Trace *-- TraceMeta : [cli/formats/capture_bundle.py:77-87]()
    WsConnection *-- WsMessage : [cli/commands/capture/types.py:36-41]()
    Timeline *-- TimelineEvent : [cli/formats/capture_bundle.py:151-155]()
```
Sources: `[cli/formats/capture_bundle.py:1-159]()`, `[cli/commands/capture/types.py:26-69]()`

## Storage Layout

When stored on disk (either in a ZIP or a directory), the bundle follows a strict hierarchy. Binary payloads are stored in separate files to keep the JSON metadata files small and readable.

### Directory Structure
- `manifest.json`: The `CaptureManifest` object.
- `timeline.json`: The `Timeline` object.
- `traces/`:
    - `{trace_id}.json`: The `TraceMeta` object.
    - `{trace_id}_request.bin`: Raw request body.
    - `{trace_id}_response.bin`: Raw response body.
- `ws/`:
    - `{ws_id}.json`: The `WsConnectionMeta` object.
    - `{ws_id}_m{msg_index}.json`: The `WsMessageMeta` object.
    - `{ws_id}_m{msg_index}_payload.bin`: Raw message payload.
- `contexts/`:
    - `{ctx_id}.json`: The `ContextMeta` object.

Sources: `[cli/commands/capture/loader.py:141-171]()`, `[cli/commands/capture/loader.py:178-205]()`

## Bundle Loading and Persistence

The `loader.py` module provides functions to transition between disk-based storage and the in-memory `CaptureBundle` object.

### Key Functions
- `load_bundle(path)`: Opens a `.zip` file and parses all JSON and binary entries into a `CaptureBundle` `[cli/commands/capture/loader.py:26-30]()`.
- `write_bundle_dir(bundle, directory)`: Serializes a bundle into the flat-directory format used during active capture sessions `[cli/commands/capture/loader.py:178-205]()`.
- `flow_to_trace(flow, trace_id)`: Converts a `mitmproxy` `HTTPFlow` into a Spectral `Trace` object `[cli/commands/capture/_mitmproxy.py:35-79]()`.

### Loading Flow Diagram

```mermaid
sequenceDiagram
    participant Disk as "File System (.zip)"
    participant Loader as "loader.py"
    participant Model as "CaptureBundle Object"

    Disk->>Loader: _load_from_zipfile(zf)
    Loader->>Disk: read("manifest.json")
    Loader->>Loader: CaptureManifest.model_validate_json()
    Loader->>Disk: list("traces/*.json")
    loop For each trace file
        Loader->>Disk: read(tf)
        Loader->>Disk: read(body_file)
        Loader->>Loader: Create Trace object
    end
    Loader->>Model: Return CaptureBundle
```
Sources: `[cli/commands/capture/loader.py:46-118]()`

## Merging and ID Prefixing

When multiple capture sessions are combined (e.g., merging a mobile capture with a web capture for the same app), Spectral uses a prefixing strategy to avoid ID collisions.

### The Prefixing Mechanism
If more than one bundle is merged via `merge_bundles`, a 3-digit capture index is inserted into every ID.
- A trace `t_0001` from the second bundle in the list becomes `t_002_0001` `[cli/commands/capture/types.py:107-118]()`.
- All cross-references (like `context_refs` in a trace or `connection_ref` in a WebSocket message) are updated to match the new IDs `[cli/commands/capture/types.py:135-192]()`.

### Merge Logic
The `merge_bundles` function:
1. Validates that the input list is not empty `[cli/commands/capture/types.py:204-205]()`.
2. Returns the single bundle as-is if `len(bundles) == 1` `[cli/commands/capture/types.py:206-207]()`.
3. Iterates through all bundles, builds an ID mapping, and creates new "remapped" versions of every trace, context, and connection `[cli/commands/capture/types.py:218-241]()`.
4. Aggregates the `Timeline` by concatenating all events and sorting them by timestamp `[cli/commands/capture/types.py:243-247]()`.

Sources: `[cli/commands/capture/types.py:104-257]()`, `[tests/capture/test_types.py:105-186]()`

---

# Page: Analysis Pipelines

# Analysis Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/graphql/analyze_cmd.py](cli/commands/graphql/analyze_cmd.py)
- [cli/commands/mcp/analyze.py](cli/commands/mcp/analyze.py)
- [cli/commands/openapi/analyze/group_endpoints.py](cli/commands/openapi/analyze/group_endpoints.py)
- [cli/commands/openapi/analyze_cmd.py](cli/commands/openapi/analyze_cmd.py)
- [cli/helpers/context.py](cli/helpers/context.py)
- [cli/helpers/correlator.py](cli/helpers/correlator.py)
- [cli/helpers/detect_base_url.py](cli/helpers/detect_base_url.py)
- [cli/helpers/schema/_schema_analysis.py](cli/helpers/schema/_schema_analysis.py)
- [tests/helpers/test_correlator.py](tests/helpers/test_correlator.py)

</details>



The analysis stage is the second phase of the Spectral lifecycle, where raw network traffic captured in `CaptureBundle` objects is transformed into structured API definitions. Spectral provides three distinct pipelines tailored for different output formats and protocols, all supported by a shared infrastructure for schema inference and temporal correlation.

## Pipeline Overview

Spectral implements a "greedy" analysis strategy. Rather than attempting to understand an entire API at once, it iterates through captured traces to identify patterns, group related endpoints, and build semantic models.

### Shared Infrastructure
All pipelines rely on a core set of helpers located in `cli/helpers/`:
*   **`detect_base_url`**: Identifies the primary API host by analyzing frequency and structure of captured URLs [cli/helpers/detect_base_url.py:39-65]().
*   **`correlator`**: Links UI actions (clicks, navigation) to the API calls they triggered by analyzing time windows [cli/helpers/correlator.py:20-55]().
*   **`schema`**: Infers JSON schemas from observed payloads, including advanced detection of dynamic keys and map structures [cli/helpers/schema/_schema_analysis.py:1-7]().

### Analysis Flow Diagram

The following diagram illustrates how the shared components feed into the specialized pipelines.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM_C["Conversation (cli/helpers/llm.py)"]
        PROMPT["Jinja2 Templates (cli/helpers/prompt.py)"]
    end

    subgraph "Code Entity Space"
        CB["CaptureBundle (cli/commands/capture/types.py)"]
        CORR["correlate() (cli/helpers/correlator.py)"]
        INF["infer_schema() (cli/helpers/schema/_schema_inference.py)"]
        BASE["detect_base_urls() (cli/helpers/detect_base_url.py)"]
        
        CB --> CORR
        CB --> BASE
        
        BASE --> MCP["MCP Pipeline (cli/commands/mcp/analyze.py)"]
        BASE --> OAI["OpenAPI Pipeline (cli/commands/openapi/analyze_cmd.py)"]
        BASE --> GQL["GraphQL Pipeline (cli/commands/graphql/analyze_cmd.py)"]
        
        CORR -.-> OAI
        CORR -.-> GQL
        INF -.-> MCP
        INF -.-> OAI
    end

    LLM_C <--> MCP
    LLM_C <--> OAI
    LLM_C <--> GQL
    PROMPT --> LLM_C
```
**Sources:** [cli/commands/mcp/analyze.py:56-109](), [cli/commands/openapi/analyze_cmd.py:75-106](), [cli/commands/graphql/analyze_cmd.py:66-95](), [cli/helpers/correlator.py:20-55]()

---

## 1. MCP Tool Generation Pipeline
The MCP pipeline is responsible for creating `ToolDefinition` objects that allow AI agents to interact with the discovered API. It uses a greedy trace-consumption loop where the LLM examines a trace and decides whether to create a new tool or skip it as redundant.

*   **Greedy Loop**: `_consume_traces` iterates through the bundle, popping traces and calling `_build_tool` [cli/commands/mcp/analyze.py:65-109]().
*   **Deduplication**: When a tool is built, the pipeline identifies "useless traces" (e.g., identical calls with different IDs) and removes them from the remaining queue [cli/commands/mcp/analyze.py:89-101]().
*   **Persistence**: Discovered tools are saved via `write_tools` to the app's local storage [cli/commands/mcp/analyze.py:58-59]().

For details, see [MCP Tool Generation Pipeline](#3.1).

## 2. OpenAPI Analysis Pipeline
The OpenAPI pipeline generates standard OpenAPI 3.1 YAML specifications for RESTful services. It focuses on endpoint grouping and mechanical extraction followed by LLM-driven semantic enrichment.

*   **Grouping**: Uses the LLM to collapse specific URLs (e.g., `/users/123`) into generalized patterns (e.g., `/users/{id}`) [cli/commands/openapi/analyze/group_endpoints.py:12-48]().
*   **Enrichment**: Adds business descriptions, tags, and human-readable summaries to the mechanically extracted paths.
*   **Correlation**: Uses `Correlation` data to explain *why* an endpoint is called based on user behavior [cli/commands/openapi/analyze_cmd.py:92-105]().

For details, see [OpenAPI Analysis Pipeline](#3.2).

## 3. GraphQL Analysis Pipeline
The GraphQL pipeline extracts types, enums, and queries from captured traffic to assemble a GraphQL SDL (Schema Definition Language) file.

*   **Type Extraction**: Analyzes both the query string and the returned data (including `__typename`) to reconstruct the schema.
*   **APQ Handling**: Resolves Apollo Automatic Persisted Queries if encountered during capture.
*   **SDL Assembly**: Combines extracted fragments into a valid, enriched `.graphql` schema [cli/commands/graphql/analyze_cmd.py:50-60]().

For details, see [GraphQL Analysis Pipeline](#3.3).

## 4. Schema Inference and Correlator
This shared infrastructure provides the "intelligence" used by the pipelines to understand data structures and temporal relationships.

*   **Schema Inference**: The `infer_schema` engine generates JSON Schema from payloads [cli/helpers/schema/_schema_inference.py:19]().
*   **Dynamic Key Detection**: Deterministically detects patterns like UUIDs or dates in object keys to collapse them into `additionalProperties` [cli/helpers/schema/_schema_analysis.py:36-56]().
*   **Time-Window Correlator**: Maps `Context` (UI events) to `Trace` (API calls) within a configurable `DEFAULT_WINDOW_MS` (default 2000ms) [cli/helpers/correlator.py:9-22]().

### Correlation Logic Diagram

This diagram shows how the `correlate` function bridges the gap between user actions in the browser and the resulting network traffic.

```mermaid
sequenceDiagram
    participant B as CaptureBundle
    participant C as correlate()
    participant LLM as LLM Analysis

    B->>C: Provide Contexts (UI Events)
    B->>C: Provide Traces (API Calls)
    Note over C: Sort by timestamp
    loop For each Context
        C->>C: Find Traces where context.ts <= trace.ts < (context.ts + 2s)
    end
    C->>LLM: Return list[Correlation]
    Note right of LLM: LLM uses Correlation.context.meta.element.text<br/>to describe Tool/Endpoint purpose
```
**Sources:** [cli/helpers/correlator.py:37-55](), [cli/helpers/context.py:31-46](), [tests/helpers/test_correlator.py:39-51]()

For details, see [Schema Inference and Correlator](#3.4).

---

# Page: MCP Tool Generation Pipeline

# MCP Tool Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/graphql/analyze_cmd.py](cli/commands/graphql/analyze_cmd.py)
- [cli/commands/mcp/analyze.py](cli/commands/mcp/analyze.py)
- [cli/commands/mcp/types.py](cli/commands/mcp/types.py)
- [cli/commands/openapi/analyze_cmd.py](cli/commands/openapi/analyze_cmd.py)
- [cli/formats/mcp_tool.py](cli/formats/mcp_tool.py)
- [cli/prompts/mcp-build-tool-system.md.j2](cli/prompts/mcp-build-tool-system.md.j2)
- [cli/prompts/mcp-build-tool-user.md.j2](cli/prompts/mcp-build-tool-user.md.j2)
- [tests/formats/test_mcp_tool.py](tests/formats/test_mcp_tool.py)
- [tests/helpers/test_prompt.py](tests/helpers/test_prompt.py)

</details>



The MCP Tool Generation Pipeline is a core component of Spectral that transforms raw network traffic into high-level, AI-ready **Model Context Protocol (MCP)** tool definitions. Unlike traditional OpenAPI generators that focus on technical endpoint coverage, this pipeline uses a greedy, LLM-driven consumption loop to identify "business capabilities"—meaningful actions a human user would recognize—and consolidate redundant traces into reusable tool templates.

## Overview and Data Flow

The pipeline operates by loading a `CaptureBundle` and iterating through its traces. For each trace, an LLM agent determines if the request represents a business capability (e.g., "Search Flights") or a technical artifact (e.g., analytics, health checks). If useful, the LLM constructs a `ToolDefinition` that includes a request template using Spectral's `$param` DSL.

### Pipeline Logic Diagram

"The Greedy Trace Consumption Loop"

```mermaid
graph TD
    subgraph "Capture Entity Space"
        A["CaptureBundle"] --> B["_consume_traces()"]
        B --> C["remaining_traces.pop(0)"]
    end

    subgraph "LLM Analysis Space"
        C --> D["_build_tool()"]
        D --> E["Conversation (mcp-build-tool-system.md.j2)"]
        E --> F["LLM Investigation (query_traces)"]
        F --> G["BuildToolResponse"]
    end

    subgraph "Persistence Space"
        G --> H{"Is Tool Useful?"}
        H -- "Yes" --> I["Append ToolDefinition"]
        H -- "No" --> J["Mark as useless"]
        I --> K["Deduplicate: Remove example_traces from remaining"]
        J --> L["Deduplicate: Remove useless_traces_found from remaining"]
        K --> B
        L --> B
        B -- "Empty" --> M["write_tools()"]
    end
```
**Sources:** [cli/commands/mcp/analyze.py:65-109](), [cli/commands/mcp/types.py:20-30]()

---

## The Greedy Consumption Loop

The entry point for tool generation is `analyze_cmd` in `cli/commands/mcp/analyze.py`. The process follows these steps:

1.  **Filtering**: The pipeline only considers JSON-based traffic. The `_is_json_trace` helper checks `content-type` headers for both requests and responses [cli/commands/mcp/analyze.py:23-29]().
2.  **Greedy Consumption**: The `_consume_traces` function maintains a list of `remaining_traces`. It takes the first trace and passes it to the LLM [cli/commands/mcp/analyze.py:72-81]().
3.  **Deduplication**: The LLM is encouraged to use the `query_traces` tool to find similar traces. These are returned in `BuildToolResponse` as either `example_traces` (useful) or `useless_traces_found` (noise). The loop immediately removes these IDs from the `remaining_traces` list to prevent redundant LLM calls [cli/commands/mcp/analyze.py:89-101]().
4.  **Persistence**: Once the queue is empty, the resulting list of `ToolDefinition` objects is saved to disk via `write_tools` [cli/commands/mcp/analyze.py:56-58]().

**Sources:** [cli/commands/mcp/analyze.py:32-109]()

---

## Tool Request Templating (DSL)

Spectral uses a specific Domain Specific Language (DSL) within the `ToolRequest` object to define how an AI agent's input parameters should be mapped back into a real HTTP request.

### Parameter Mapping
*   **Path Parameters**: Denoted by `{param_name}` within the URL string [cli/formats/mcp_tool.py:35]().
*   **Query/Body Parameters**: Denoted by the `$param` marker. For example: `{"query": {"$param": "search_term"}}` [cli/formats/mcp_tool.py:66-67]().

### Validation Logic
The `ToolDefinition` model includes a `model_validator` that ensures the template is strictly correct before it can be saved:
1.  **Missing References**: Every `{param}` in the URL or `$param` in the body/query must exist in the `parameters` JSON Schema [cli/formats/mcp_tool.py:38-52]().
2.  **Unused Parameters**: Every parameter declared in the schema must be used at least once in the request template [cli/formats/mcp_tool.py:54-58]().

### Example Tool Definition
```json
{
  "name": "get_user_profile",
  "description": "Fetch public profile details for a specific user.",
  "parameters": {
    "type": "object",
    "properties": {
      "user_id": { "type": "string", "description": "The unique ID of the user" }
    },
    "required": ["user_id"]
  },
  "request": {
    "method": "GET",
    "url": "https://api.example.com/v1/users/{user_id}",
    "headers": { "Accept": "application/json" }
  }
}
```
**Sources:** [cli/formats/mcp_tool.py:11-75](), [tests/formats/test_mcp_tool.py:30-78]()

---

## Data Structures

### BuildToolResponse
This model governs the communication between the LLM agent and the consumption loop.

| Field | Type | Description |
| :--- | :--- | :--- |
| `tool` | `ToolDefinition | None` | The generated tool. `None` if the trace was deemed useless. |
| `useless_traces_found` | `list[str] | None` | IDs of other traces (like analytics) that should be skipped in the loop. |

**Sources:** [cli/commands/mcp/types.py:20-30]()

### ToolDefinition and ToolRequest
The final artifacts stored in `tools.json`.

| Class | Key Fields | Role |
| :--- | :--- | :--- |
| `ToolDefinition` | `name`, `parameters`, `request`, `requires_auth` | Represents a high-level business capability. |
| `ToolRequest` | `method`, `url`, `headers`, `query`, `body` | The HTTP template used by the MCP server to execute the call. |

**Sources:** [cli/formats/mcp_tool.py:11-31]()

---

## LLM Interaction Space

The pipeline uses two primary Jinja2 templates to guide the LLM:

1.  **System Prompt (`mcp-build-tool-system.md.j2`)**: Defines the "Business Capability" philosophy. It instructs the LLM to ignore technical noise (Sentry, Analytics, Health checks) and provides the schema for the `$param` DSL [cli/prompts/mcp-build-tool-system.md.j2:24-47]().
2.  **User Prompt (`mcp-build-tool-user.md.j2`)**: Provides the specific trace data (headers, truncated body) and a list of `existing_tools` to prevent the LLM from creating duplicate capabilities [cli/prompts/mcp-build-tool-user.md.j2:1-12]().

### Code-to-System Mapping

```mermaid
classDiagram
    class analyze_cmd {
        +app_name: str
        +debug: bool
    }
    class _consume_traces {
        +bundle: CaptureBundle
    }
    class _build_tool {
        +trace: Trace
        +existing_tools: list
    }
    class ToolDefinition {
        +name: str
        +request: ToolRequest
        +validate_param_refs()
    }
    
    analyze_cmd --> _consume_traces : calls
    _consume_traces --> _build_tool : pop traces one-by-one
    _build_tool --> Conversation : initializes with system prompt
    Conversation --> BuildToolResponse : returns LLM JSON
    BuildToolResponse --> ToolDefinition : contains
```
**Sources:** [cli/commands/mcp/analyze.py:32-128](), [cli/formats/mcp_tool.py:22-59]()

---

# Page: OpenAPI Analysis Pipeline

# OpenAPI Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/graphql/analyze/__init__.py](cli/commands/graphql/analyze/__init__.py)
- [cli/commands/graphql/analyze/enrich.py](cli/commands/graphql/analyze/enrich.py)
- [cli/commands/graphql/analyze/types.py](cli/commands/graphql/analyze/types.py)
- [cli/commands/graphql/analyze_cmd.py](cli/commands/graphql/analyze_cmd.py)
- [cli/commands/mcp/analyze.py](cli/commands/mcp/analyze.py)
- [cli/commands/openapi/analyze/__init__.py](cli/commands/openapi/analyze/__init__.py)
- [cli/commands/openapi/analyze/assemble.py](cli/commands/openapi/analyze/assemble.py)
- [cli/commands/openapi/analyze/enrich.py](cli/commands/openapi/analyze/enrich.py)
- [cli/commands/openapi/analyze/extraction.py](cli/commands/openapi/analyze/extraction.py)
- [cli/commands/openapi/analyze/group_endpoints.py](cli/commands/openapi/analyze/group_endpoints.py)
- [cli/commands/openapi/analyze/types.py](cli/commands/openapi/analyze/types.py)
- [cli/commands/openapi/analyze_cmd.py](cli/commands/openapi/analyze_cmd.py)
- [cli/helpers/detect_base_url.py](cli/helpers/detect_base_url.py)
- [cli/helpers/json/__init__.py](cli/helpers/json/__init__.py)
- [cli/helpers/schema/_schema_analysis.py](cli/helpers/schema/_schema_analysis.py)
- [cli/prompts/openapi-enrich-endpoint.j2](cli/prompts/openapi-enrich-endpoint.j2)
- [cli/prompts/openapi-group-endpoints.j2](cli/prompts/openapi-group-endpoints.j2)
- [tests/helpers/test_detect_base_url.py](tests/helpers/test_detect_base_url.py)
- [tests/helpers/test_tools.py](tests/helpers/test_tools.py)
- [tests/openapi/analyze/test_assemble.py](tests/openapi/analyze/test_assemble.py)
- [tests/openapi/analyze/test_enrich.py](tests/openapi/analyze/test_enrich.py)
- [tests/openapi/analyze/test_extraction.py](tests/openapi/analyze/test_extraction.py)

</details>



The OpenAPI Analysis Pipeline is a multi-stage process that transforms raw HTTP traffic captures into structured, enriched OpenAPI 3.1 specifications. It utilizes a combination of deterministic path normalization, mechanical schema inference, and LLM-driven semantic enrichment.

## Pipeline Overview

The pipeline is orchestrated by `rest_analyze` in [cli/commands/openapi/analyze/__init__.py:28-68](). It processes a filtered set of JSON-based traces and follows three primary phases:

1.  **Extraction (Phase A):** Detecting the base URL, grouping similar URLs into parameterized path patterns (e.g., `/users/{id}`), and performing mechanical schema inference on requests and responses.
2.  **Enrichment (Phase B):** Using an LLM to assign business descriptions to endpoints and individual schema fields based on observed values and UI context.
3.  **Assembly (Phase C):** Finalizing the OpenAPI YAML structure, including security schemes and global metadata.

### Data Flow and Code Entity Mapping

The following diagram maps the logical stages of the pipeline to the specific code entities responsible for the transformation.

**OpenAPI Analysis Data Flow**
```mermaid
graph TD
    subgraph "Natural Language & Logic Space"
        BURL["Base URL Detection"]
        GRP["Endpoint Grouping"]
        MECH["Mechanical Extraction"]
        ENR["LLM Semantic Enrichment"]
        ASM["YAML Assembly"]
    end

    subgraph "Code Entity Space"
        detect_base_urls["detect_base_urls()"]
        group_endpoints["group_endpoints()"]
        mechanical_extraction["mechanical_extraction()"]
        enrich_endpoints["enrich_endpoints()"]
        assemble_openapi["assemble_openapi()"]
    end

    Bundle["CaptureBundle"] --> detect_base_urls
    detect_base_urls --> BURL
    
    BURL --> group_endpoints
    group_endpoints --> GRP
    
    GRP --> mechanical_extraction
    mechanical_extraction --> MECH
    
    MECH --> enrich_endpoints
    enrich_endpoints --> ENR
    
    ENR --> assemble_openapi
    assemble_openapi --> ASM
    
    ASM --> YAML["openapi.yaml"]
end
```
Sources: [cli/commands/openapi/analyze/__init__.py:28-68](), [cli/commands/openapi/analyze_cmd.py:75-106]()

---

## 1. Base URL Detection and Grouping

Before analysis begins, Spectral identifies the primary API host and groups disparate traces into logical endpoints.

### Base URL Detection
The `detect_base_urls` function in [cli/helpers/detect_base_url.py:39-65]() first checks for a cached `base_urls` list in the app's metadata (`app.json`) via `_load_cached_base_urls` [cli/helpers/detect_base_url.py:68-76](). If no cache exists, it summarizes unique (Method, URL) pairs using a `Counter` and sends them to an LLM with the `detect-base-urls.j2` prompt [cli/helpers/detect_base_url.py:49-60]().

### Endpoint Grouping
Once a base URL is selected, the system must collapse variable path segments (like IDs or UUIDS) into placeholders.
*   **Logic:** `group_endpoints` [cli/commands/openapi/analyze/group_endpoints.py:12-48]() sends a list of unique `MethodUrlPair` objects to the LLM.
*   **Prompt:** The LLM uses `openapi-group-endpoints.j2` to return an `EndpointGroupListResponse`, which maps multiple concrete URLs to a single `pattern` (e.g., `GET /api/v1/orders/{order_id}`) [cli/commands/openapi/analyze/group_endpoints.py:24-30]().
*   **Cleanup:** The `strip_prefix` module [cli/commands/openapi/analyze/strip_prefix.py]() removes the detected base URL from these patterns to create relative OpenAPI paths [cli/commands/openapi/analyze/__init__.py:83]().

Sources: [cli/helpers/detect_base_url.py:39-65](), [cli/commands/openapi/analyze/group_endpoints.py:12-48](), [cli/commands/openapi/analyze/__init__.py:71-94]()

---

## 2. Mechanical Extraction

The extraction phase produces a `list[EndpointSpec]` by analyzing the raw bytes of the captured traces.

### Schema Inference
Spectral uses a shared schema inference engine to build JSON Schemas for request bodies, query parameters, and response bodies.
*   **Inference:** `infer_schema` [cli/helpers/schema/_schema_inference.py:19]() generates the initial tree.
*   **Map Detection:** `_detect_regex_maps` [cli/helpers/schema/_schema_analysis.py:74-108]() identifies objects where keys match patterns like UUIDs, dates, or hex IDs and converts them into `additionalProperties` with an `x-key-pattern` annotation.
*   **Structural Resolution:** If the schema has many similar object properties that don't match a regex, `_detect_structural_maps` [cli/helpers/schema/_schema_analysis.py:142-182]() marks them as `x-map-candidate` for LLM-assisted resolution.

### Extraction Logic
The `mechanical_extraction` function [cli/commands/openapi/analyze/extraction.py]() iterates through the `EndpointGroup` objects. For each group, it:
1.  Gathers all `Trace` objects matching the group's pattern.
2.  Infers the `path_schema` from variable segments in the URL.
3.  Infers `query_schema` and `body_schema` from the request.
4.  Groups responses by status code and infers a schema for each unique status [cli/commands/openapi/analyze/enrich.py:99-115]().

Sources: [cli/helpers/schema/_schema_analysis.py:74-182](), [cli/commands/openapi/analyze/__init__.py:85-86]()

---

## 3. LLM Enrichment

Enrichment adds human-readable context to the technical schema. This is handled by `enrich_endpoints` in [cli/commands/openapi/analyze/enrich.py:26-31]().

### Context Correlation
The pipeline utilizes `correlate(bundle)` [cli/helpers/correlator.py]() to link API traces to UI events captured by the Chrome extension or Android poller. This provides the LLM with "UI Triggers"—the specific button text or page URL that initiated the API call [cli/commands/openapi/analyze/enrich.py:78-90]().

### Per-Endpoint Enrichment
For every endpoint, Spectral performs an LLM call using `_enrich_one` [cli/commands/openapi/analyze/enrich.py:34-60]():
*   **Summary Generation:** `_build_endpoint_summary` creates a compact JSON representation of the endpoint, including inferred schemas and UI triggers [cli/commands/openapi/analyze/enrich.py:63-118]().
*   **Size Guard:** To prevent context window overflow, summaries exceeding `_MAX_SUMMARY_CHARS` (40,000) skip enrichment [cli/commands/openapi/analyze/enrich.py:37-43]().
*   **Application:** The LLM returns an `EndpointEnrichmentResponse`. `_apply_enrichment` then updates the `EndpointSpec`, injecting descriptions into specific schema properties via `_apply_schema_descriptions` [cli/commands/openapi/analyze/enrich.py:126-147]().

**Enrichment Logic Mapping**
```mermaid
graph LR
    subgraph "Enrichment Input"
        EP["EndpointSpec"]
        Corr["Correlations"]
        Traces["Trace List"]
    end

    subgraph "enrich.py"
        summary["_build_endpoint_summary()"]
        conv["llm.Conversation"]
        apply["_apply_enrichment()"]
    end

    EP --> summary
    Corr --> summary
    Traces --> summary
    summary --> conv
    conv --> apply
    apply --> FinalEP["Enriched EndpointSpec"]
```
Sources: [cli/commands/openapi/analyze/enrich.py:26-147](), [cli/commands/openapi/analyze_cmd.py:92-105]()

---

## 4. Assembly

The final stage, `assemble_openapi` [cli/commands/openapi/analyze/assemble.py](), takes the `SpecComponents` and produces the final dictionary structure.

*   **Security:** It analyzes headers across all traces to detect common authentication patterns (e.g., `Authorization: Bearer` or `X-Api-Key`).
*   **Paths:** It constructs the `paths` object, mapping the HTTP method and pattern to the enriched `EndpointSpec` data.
*   **Output:** The dictionary is dumped to a YAML file using `yaml.dump` with `sort_keys=False` to preserve logical ordering [cli/commands/openapi/analyze_cmd.py:61-68]().

Sources: [cli/commands/openapi/analyze/assemble.py](), [cli/commands/openapi/analyze_cmd.py:54-70]()

---

# Page: GraphQL Analysis Pipeline

# GraphQL Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/graphql/analyze/__init__.py](cli/commands/graphql/analyze/__init__.py)
- [cli/commands/graphql/analyze/enrich.py](cli/commands/graphql/analyze/enrich.py)
- [cli/commands/graphql/analyze/extraction.py](cli/commands/graphql/analyze/extraction.py)
- [cli/commands/graphql/analyze_cmd.py](cli/commands/graphql/analyze_cmd.py)
- [cli/commands/mcp/analyze.py](cli/commands/mcp/analyze.py)
- [cli/commands/openapi/analyze/__init__.py](cli/commands/openapi/analyze/__init__.py)
- [cli/commands/openapi/analyze/enrich.py](cli/commands/openapi/analyze/enrich.py)
- [cli/commands/openapi/analyze_cmd.py](cli/commands/openapi/analyze_cmd.py)
- [cli/prompts/graphql-enrich-enum.j2](cli/prompts/graphql-enrich-enum.j2)
- [cli/prompts/graphql-enrich-type.j2](cli/prompts/graphql-enrich-type.j2)

</details>



The GraphQL analysis pipeline is responsible for reconstructing a GraphQL Schema Definition Language (SDL) document from captured network traffic. Unlike the REST pipeline which focuses on endpoint paths, the GraphQL pipeline focuses on type relationships, field hierarchies, and enum discovery. It handles specific GraphQL complexities such as Apollo Automatic Persisted Queries (APQ), `__typename` injection for polymorphic type resolution, and LLM-driven semantic enrichment of the resulting schema.

## Pipeline Overview

The pipeline follows a three-phase execution model: **Extraction**, **Enrichment**, and **Assembly**.

### Data Flow Diagram

The following diagram illustrates the flow from raw captured traces to the final SDL output, highlighting the transition from code-level entities to the final schema.

**GraphQL Analysis Data Flow**
```mermaid
graph TD
    subgraph "Capture & Pre-processing"
        T["Trace (cli/commands/capture/types.py)"] -->|filter| GT["GraphQL Traces"]
        GT --> PI["__typename Injection (mitmproxy)"]
    end

    subgraph "Phase A: Extraction (cli/commands/graphql/analyze/extraction.py)"
        GT --> P["parse_graphql_traces"]
        P --> PO["ParsedOperation (types.py)"]
        PO --> WE["_walk_fields"]
        WE --> TR["TypeRegistry (types.py)"]
        TR --> SD["GraphQLSchemaData"]
    end

    subgraph "Phase B: Enrichment (cli/commands/graphql/analyze/enrich.py)"
        SD --> EG["enrich_graphql"]
        EG --> LLM["LLM (Conversation)"]
        LLM -->|TypeEnrichmentResponse| SD
    end

    subgraph "Phase C: Assembly (cli/commands/graphql/analyze/assemble.py)"
        SD --> AG["assemble_graphql"]
        AG --> SDL["Final SDL (.graphql)"]
    end
```
Sources: [cli/commands/graphql/analyze/extraction.py:94-157](), [cli/commands/graphql/analyze/__init__.py:13-44](), [cli/commands/graphql/analyze/enrich.py:21-61]()

## Phase A: Mechanical Extraction

The extraction phase performs a parallel walk of the GraphQL query AST and the JSON response data to infer types.

### Key Components

*   **`TypeRegistry`**: A central container that stores `TypeRecord` (for Objects/Interfaces) and `EnumRecord` (for Enums) [cli/commands/graphql/analyze/types.py]().
*   **`_walk_fields`**: The core recursive function that navigates the `ParsedField` tree and the corresponding `response_data` [cli/commands/graphql/analyze/extraction.py:140-147]().
*   **Scalar Mapping**: Maps JSON types (str, int, float, bool) to GraphQL scalars (String, Int, Float, Boolean) [cli/commands/graphql/analyze/extraction.py:26-31]().

### Polymorphism and `__typename`
To accurately reconstruct unions and interfaces, Spectral's MITM proxy can inject `__typename` into captured queries. During extraction, if a `__typename` is present in the response data, the extractor uses it to create specific `TypeRecord` entries, allowing it to differentiate between different implementations of an interface [cli/commands/graphql/analyze/extraction.py:127-128]().

### Variable and Input Type Inference
The extractor processes `ParsedVariable` objects from the operation definitions to discover `Input` types and `Enum` values that appear in argument positions [cli/commands/graphql/analyze/extraction.py:149-150]().

Sources: [cli/commands/graphql/analyze/extraction.py:108-157](), [cli/commands/graphql/analyze/extraction.py:26-31]()

## Phase B: LLM Enrichment

Once the mechanical structure is extracted, the pipeline uses an LLM to add business context and descriptions.

### Enrichment Logic
The function `enrich_graphql` iterates through the `TypeRegistry` and identifies types worth enriching. It specifically targets:
1.  **Object Types**: Skips root types initially to focus on domain entities, then enriches root types for operation descriptions [cli/commands/graphql/analyze/enrich.py:38-51]().
2.  **Enums**: Enriches enum definitions with business-level meanings for the type and its values [cli/commands/graphql/analyze/enrich.py:54-59]().

### Prompting Strategy
The pipeline uses Jinja2 templates to generate prompts that include "observed values" from real traffic, helping the LLM understand the semantics of fields that might have ambiguous names.

| Template | Purpose | Code Entity |
| :--- | :--- | :--- |
| `graphql-enrich-type.j2` | Generates descriptions for types and their fields | `_enrich_type` |
| `graphql-enrich-enum.j2` | Generates descriptions for enums | `_enrich_enum` |

**Code to Natural Language Association**
```mermaid
graph LR
    subgraph "Code Entity Space"
        TR["TypeRecord (types.py)"]
        FR["FieldRecord (types.py)"]
        ER["EnumRecord (types.py)"]
    end

    subgraph "LLM Enrichment (Natural Language)"
        TR -->|summary| GET["graphql-enrich-type.j2"]
        ER -->|values| GEE["graphql-enrich-enum.j2"]
        GET -->|TypeEnrichmentResponse| TD["'What this type represents'"]
        GEE -->|EnumEnrichmentResponse| ED["'What this enum represents'"]
    end
```
Sources: [cli/commands/graphql/analyze/enrich.py:21-61](), [cli/prompts/graphql-enrich-type.j2:1-15](), [cli/prompts/graphql-enrich-enum.j2:1-8]()

## Phase C: SDL Assembly

The final phase, `assemble_graphql`, takes the populated `GraphQLSchemaData` and serializes it into a standard GraphQL SDL string.

### Assembly Steps
1.  **Root Types**: Defines `schema { query: ..., mutation: ..., subscription: ... }` based on discovered root fields [cli/commands/graphql/analyze/extraction.py:152-157]().
2.  **Type Definitions**: Generates `type` blocks including the LLM-generated descriptions as GraphQL comments (`"""`).
3.  **Enum Definitions**: Generates `enum` blocks.
4.  **Input Definitions**: Generates `input` blocks discovered from query variables.

The resulting SDL is then written to the file path specified by the `--output` flag in the `analyze` command [cli/commands/graphql/analyze_cmd.py:52-60]().

Sources: [cli/commands/graphql/analyze/__init__.py:42](), [cli/commands/graphql/analyze_cmd.py:30-64]()

---

# Page: Schema Inference and Correlator

# Schema Inference and Correlator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/helpers/context.py](cli/helpers/context.py)
- [cli/helpers/correlator.py](cli/helpers/correlator.py)
- [cli/helpers/schema/__init__.py](cli/helpers/schema/__init__.py)
- [cli/helpers/schema/_params.py](cli/helpers/schema/_params.py)
- [cli/helpers/schema/_query.py](cli/helpers/schema/_query.py)
- [cli/helpers/schema/_scalars.py](cli/helpers/schema/_scalars.py)
- [cli/helpers/schema/_schema_inference.py](cli/helpers/schema/_schema_inference.py)
- [cli/prompts/schema-resolve-map-candidates.j2](cli/prompts/schema-resolve-map-candidates.j2)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_correlator.py](tests/helpers/test_correlator.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)

</details>



The Schema Inference engine and Time-Window Correlator provide the analytical foundation for transforming raw network traffic into structured API definitions. These components work together to bridge the gap between user actions in a UI and the underlying data structures of the API.

## Schema Inference Engine

The schema inference engine converts observed JSON samples into valid JSON Schema (OpenAPI 3.1 compatible). It is designed to handle deeply nested structures, detect scalar formats, and identify dynamic map patterns that standard inference engines often miss.

### Core Inference Logic

The entry point for basic inference is `infer_schema`, which processes a list of Python dictionaries into a schema representation [cli/helpers/schema/_schema_inference.py:79-103]().

| Function | Responsibility |
| :--- | :--- |
| `_infer_type` | Maps Python types (`bool`, `int`, `str`, `list`, `dict`) to JSON Schema types [cli/helpers/schema/_schema_inference.py:15-29](). |
| `_detect_format` | Uses regex to identify `date-time`, `date`, `email`, `uuid`, and `uri` from string values [cli/helpers/schema/_schema_inference.py:32-55](). |
| `_collect_examples` | Extracts up to 5 distinct values from samples to populate the `examples` field in the schema [cli/helpers/schema/_schema_inference.py:58-76](). |
| `_infer_object_schema` | Recursively iterates through keys to build the `properties` map [cli/helpers/schema/_schema_inference.py:106-117](). |

### Parameter Inference

Beyond request/response bodies, Spectral infers schemas for path and query parameters by extracting values from trace URLs.

*   **Path Parameters**: `infer_path_schema` uses a path pattern (e.g., `/users/{id}`) to build a regex, extract values from traces, and coerce them into types via `coerce_value` [cli/helpers/schema/_params.py:68-90]().
*   **Query Parameters**: `infer_query_schema` parses query strings across all traces using `urllib.parse.parse_qs` and builds a schema for the resulting key-value pairs [cli/helpers/schema/_query.py:14-48]().

### Dynamic Key Detection (Maps)

A significant challenge in schema inference is distinguishing between an **Object** (fixed keys) and a **Map** (dynamic keys, like a dictionary of IDs). Spectral uses a multi-stage approach:

1.  **Candidate Detection**: `analyze_schema` identifies objects where keys appear to be dynamic (e.g., UUIDs or high-cardinality strings) [cli/helpers/schema/_schema_analysis.py:5-6]().
2.  **LLM-Assisted Resolution**: When candidates are found, the system uses the `schema-resolve-map-candidates.j2` prompt to ask an LLM if a group of keys represents unique identifiers or fixed property names [cli/prompts/schema-resolve-map-candidates.j2:1-10]().
3.  **Annotation**: Objects confirmed as maps are annotated with `x-key-pattern` or `x-map-candidate` to guide the OpenAPI generator.

**Sources:** [cli/helpers/schema/_schema_inference.py:1-186](), [cli/helpers/schema/_params.py:1-91](), [cli/helpers/schema/_query.py:1-49](), [cli/helpers/schema/_scalars.py:1-19](), [cli/prompts/schema-resolve-map-candidates.j2:1-10]().

---

## Time-Window Correlator

The Correlator links "Natural Language Space" (user actions like "Clicking Submit") to "Code Entity Space" (HTTP Traces). This allows Spectral to understand *why* an API call was made.

### The Correlation Algorithm

The `correlate` function implements a time-window heuristic to associate `Context` events with `Trace` and `WsMessage` entities [cli/helpers/correlator.py:20-22]().

1.  **Sorting**: All events (Contexts, Traces, WebSocket Messages) are sorted by their `timestamp` [cli/helpers/correlator.py:28-33]().
2.  **Windowing**: For each `Context`, a window is opened starting at `ctx.meta.timestamp`.
3.  **Boundaries**: The window extends for `DEFAULT_WINDOW_MS` (2000ms) OR until the next `Context` event occurs, whichever comes first [cli/helpers/correlator.py:38-42]().
4.  **Matching**: Any `Trace` or `WsMessage` falling within this window is attached to that `Correlation` object [cli/helpers/correlator.py:44-53]().

### Data Flow: Capture to Correlation

This diagram illustrates how raw captured data flows through the Correlator to create the `Correlation` objects used by the Analysis Pipelines.

**Correlator Data Flow**
```mermaid
graph TD
    subgraph "Capture Bundle [cli/commands/capture/types.py]"
        C["ContextMeta (timestamp, action)"]
        T["TraceMeta (timestamp, url)"]
        W["WsMessageMeta (timestamp, payload)"]
    end

    subgraph "Correlator Logic [cli/helpers/correlator.py]"
        SORT["sort_by_timestamp()"]
        WIN["correlate(window_ms=2000)"]
        BOUND["Calculate end_ts (min(window, next_ctx))"]
    end

    C --> SORT
    T --> SORT
    W --> SORT
    SORT --> WIN
    WIN --> BOUND
    
    BOUND --> CORR["Correlation Object"]
    CORR -->|"context"| RESULT_C["UI Context"]
    CORR -->|"traces"| RESULT_T["List[Trace]"]
    CORR -->|"ws_messages"| RESULT_W["List[WsMessage]"]
```

**Sources:** [cli/helpers/correlator.py:1-67](), [tests/helpers/test_correlator.py:1-172]().

---

## Bridge: Context to Prompt

The `Correlation` data is formatted into a "Session Timeline" for the LLM. This provides the semantic link between UI actions and API calls during tool generation.

### Timeline Construction

The `build_timeline` function generates a human-readable chronological log [cli/helpers/context.py:14-22]().

*   **Context Lines**: Represented by a mouse emoji 🖱️ and the element text/selector [cli/helpers/context.py:32-39]().
*   **Trace Lines**: Represented by a globe emoji 🌐, showing the Method, Compacted URL, and Status Code [cli/helpers/context.py:49-68]().

**Entity Mapping: Natural Language to Code**
```mermaid
graph LR
    subgraph "Natural Language Space (User Intent)"
        UI_ACTION["'Clicking the Login button'"]
        PAGE_NAV["'Navigating to /dashboard'"]
    end

    subgraph "Code Entity Space (Spectral Models)"
        CTX["Context [cli/commands/capture/types.py]"]
        TRC["Trace [cli/commands/capture/types.py]"]
        TIMELINE["build_timeline() [cli/helpers/context.py]"]
    end

    UI_ACTION -.->|"Captured as"| CTX
    PAGE_NAV -.->|"Captured as"| CTX
    CTX -->|"Correlated with"| TRC
    CTX & TRC --> TIMELINE
    TIMELINE -->|"System Prompt"| LLM["LLM Analysis"]
```

**Sources:** [cli/helpers/context.py:1-78](), [cli/helpers/http.py:11-12]().

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCP.md](MCP.md)
- [cli/commands/auth/__init__.py](cli/commands/auth/__init__.py)
- [cli/commands/mcp/request.py](cli/commands/mcp/request.py)
- [cli/commands/mcp/server.py](cli/commands/mcp/server.py)
- [tests/auth/test_analyze_logout.py](tests/auth/test_analyze_logout.py)
- [tests/mcp/test_request.py](tests/mcp/test_request.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)

</details>



The **MCP Server** is a Model Context Protocol (MCP) implementation that exposes business capabilities discovered during the analysis pipeline as executable tools for AI agents. Unlike traditional documentation (e.g., OpenAPI), the MCP server provides a "live" interface where an LLM can invoke tools directly. The server handles request templating, argument validation, and the authentication cascade automatically.

### Conceptual Overview

The server operates on the principle of **executable tools** rather than static documentation [MCP.md:11-14](). By using the `stdio` transport, it allows agents like Claude to interact with captured APIs without requiring the agent to manually construct complex HTTP requests or manage authentication tokens.

#### Bridge: Natural Language to Code Entity Space

The following diagram illustrates how the MCP Server maps high-level AI agent requests to the underlying code entities and stored tool definitions.

| Concept | Code Entity | Description |
|:---|:---|:---|
| **Registry** | `_registry` [cli/commands/mcp/server.py:16]() | In-memory map of `mcp_name` to `(app_name, ToolDefinition)`. |
| **Tool Definition** | `ToolDefinition` [cli/formats/mcp_tool.py]() | Pydantic model containing the JSON schema and request template. |
| **Request Template** | `ToolRequest` [cli/formats/mcp_tool.py]() | Defines the method, URL, and body structure with `$param` markers. |
| **Execution** | `_handle_call` [cli/commands/mcp/server.py:41-86]() | The core logic that assembles and executes the HTTP request. |

**Sources:** [cli/commands/mcp/server.py:1-188](), [MCP.md:1-113]()

### Architecture and Data Flow

The MCP server acts as a middle layer between the LLM and the target API. It transforms structured tool calls into valid HTTP traffic.

```mermaid
graph TD
    subgraph "AI Agent Space"
        A["LLM Agent (e.g. Claude)"]
    end

    subgraph "Spectral MCP Server"
        B["handle_list_tools"]
        C["handle_call_tool"]
        D["_coerce_arguments"]
        E["jsonschema.validate"]
        F["_handle_call"]
        G["build_request"]
    end

    subgraph "Managed Storage"
        H[(".local/share/spectral/apps/.../tools/*.json")]
    end

    subgraph "External API"
        I["Target Endpoint"]
    end

    A -- "List Tools" --> B
    B -- "Load" --> H
    A -- "Call Tool (args)" --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -- "Constructed HTTP" --> I
    I -- "Raw Response" --> F
    F -- "Text Content" --> A
```

**Sources:** [cli/commands/mcp/server.py:128-166](), [cli/commands/mcp/request.py:79-124]()

### Core Components

#### Tool Registry and Discovery
The server populates an internal registry by scanning the managed storage directory for `ToolDefinition` files [cli/commands/mcp/server.py:19-28](). Each tool is namespaced by its application name (e.g., `myapp_search_routes`) to prevent collisions across different analyzed apps [cli/commands/mcp/server.py:26]().
*   For details on registry management and tool registration, see **[Server Internals and Tool Registry](#4.1)**.

#### Request Transformation
When a tool is called, the server uses a recursive substitution engine to replace `$param` markers in the `ToolRequest` template with values provided by the LLM [cli/commands/mcp/request.py:53-76](). This system supports path parameters, query strings, and complex nested JSON bodies [cli/commands/mcp/request.py:91-115]().
*   For details on the templating DSL and HTTP execution, see **[Request Construction and Execution](#4.2)**.

#### Authentication Cascade
The server integrates with the **[Authentication Framework](#5)**. Before executing a request, it checks if the tool requires authentication [cli/commands/mcp/server.py:50](). If so, it attempts to retrieve a valid token via `get_auth(app_name)`, which may trigger a refresh if the token is expired [cli/commands/mcp/server.py:52](). The resulting headers and body parameters are then injected into the final request [cli/commands/mcp/request.py:102-123]().

### Server Lifecycle

The server is typically started via the CLI command `spectral mcp stdio` [cli/commands/mcp/server.py:179-187]().

1.  **Initialization**: The `Server` instance is created and decorated with handlers [cli/commands/mcp/server.py:134-142]().
2.  **Discovery**: Upon a `list_tools` request, the server calls `_build_registry()` to refresh the available tools from disk [cli/commands/mcp/server.py:138]().
3.  **Validation**: Incoming arguments are coerced from strings to their declared JSON Schema types (e.g., `integer`, `boolean`) before being validated against the tool's schema [cli/commands/mcp/server.py:101-125]().
4.  **Execution**: The server executes the HTTP request using the `requests` library and returns the status code and raw response body to the agent [cli/commands/mcp/server.py:71-86]().

**Sources:** [cli/commands/mcp/server.py:128-177](), [tests/mcp/test_server.py:109-140]()

---

### Child Pages
*   **[Server Internals and Tool Registry](#4.1)**: Deep dive into `_build_registry`, argument coercion logic, and `jsonschema` validation.
*   **[Request Construction and Execution](#4.2)**: Detailed explanation of the `build_request` function, recursive `$param` resolution, and optional field omission.

---

# Page: Server Internals and Tool Registry

# Server Internals and Tool Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/mcp/install.py](cli/commands/mcp/install.py)
- [cli/commands/mcp/request.py](cli/commands/mcp/request.py)
- [cli/commands/mcp/server.py](cli/commands/mcp/server.py)
- [cli/formats/mcp_tool.py](cli/formats/mcp_tool.py)
- [tests/formats/test_mcp_tool.py](tests/formats/test_mcp_tool.py)
- [tests/helpers/test_prompt.py](tests/helpers/test_prompt.py)
- [tests/mcp/test_mcp_tool.py](tests/mcp/test_mcp_tool.py)
- [tests/mcp/test_request.py](tests/mcp/test_request.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)

</details>



The Spectral MCP server is a standard-compliant Model Context Protocol (MCP) implementation that exposes discovered business capabilities as executable tools to AI agents. It operates over a `stdio` transport and dynamically builds a registry of tools from the managed storage, handling the full lifecycle of a tool call from argument validation to authenticated HTTP execution.

## Tool Registry and Discovery

The server maintains an in-memory registry that maps MCP-compatible tool names to their underlying definitions.

### Registry Building
The `_build_registry` function [cli/commands/mcp/server.py:19-27]() is responsible for scanning the managed storage directory. It iterates through all discovered applications using `list_apps` [cli/commands/mcp/server.py:22]() and retrieves their associated tools via `list_tools` [cli/commands/mcp/server.py:24](). 

To prevent name collisions across different applications, the registry generates a unique `mcp_name` using the format `{app_name}_{tool_name}` [cli/commands/mcp/server.py:26](). This flattened namespace allows an AI agent to access tools from multiple captured apps simultaneously.

### Tool Conversion
Before being sent to the client, `ToolDefinition` objects are converted into MCP `types.Tool` objects by `_make_mcp_tool` [cli/commands/mcp/server.py:30-38](). This process maps:
* `tool.name` to the namespaced MCP name.
* `tool.description` to the MCP tool description.
* `tool.parameters` (a JSON Schema) to the MCP `inputSchema`.

**Tool Discovery Data Flow**

The following diagram illustrates how Spectral entities are mapped to MCP protocol entities during the discovery phase.

| Discovery Flow: Code Entity Space to MCP Space |
| :--- |
```mermaid
graph TD
    subgraph "Spectral Managed Storage"
        A["AppMeta (name='myapp')"] -- "contains" --> B["ToolDefinition (name='search')"]
    end

    subgraph "cli/commands/mcp/server.py"
        C["_build_registry()"] -- "fetches" --> A
        C -- "populates" --> D["_registry: dict"]
        D -- "stores key" --> E["'myapp_search'"]
        
        F["handle_list_tools()"] -- "calls" --> G["_make_mcp_tool()"]
        G -- "maps parameters to" --> H["inputSchema"]
    end

    subgraph "MCP Client (e.g. Claude)"
        I["types.Tool"]
    end

    E --> G
    H --> I
```
Sources: [cli/commands/mcp/server.py:19-38](), [cli/formats/mcp_tool.py:22-30]()

## Argument Processing and Validation

When an AI agent calls a tool, the server performs three distinct steps to ensure the arguments are compatible with the underlying API.

### 1. Argument Coercion
LLMs often provide numeric or boolean values as strings. The `_coerce_arguments` function [cli/commands/mcp/server.py:101-125]() inspects the tool's JSON schema and attempts to cast string inputs to `integer`, `number`, or `boolean` types [cli/commands/mcp/server.py:117-122](). If coercion fails, the value is left as-is, allowing the subsequent validation step to catch the error.

### 2. JSON Schema Validation
The server uses the `jsonschema` library to validate the processed arguments against the `tool.parameters` schema [cli/commands/mcp/server.py:152-160](). If validation fails, a `ValidationError` is caught and returned as a text message to the client [cli/commands/mcp/server.py:156-159](), preventing malformed requests from reaching the target API.

### 3. Defaults Injection
After validation, `_apply_defaults` [cli/commands/mcp/server.py:89-98]() populates any missing optional parameters that have a `default` value defined in the JSON schema.

Sources: [cli/commands/mcp/server.py:89-125](), [cli/commands/mcp/server.py:151-163]()

## Request Execution and Auth Cascade

Once arguments are validated, the server enters the execution phase, which involves resolving the authentication state and constructing the HTTP request.

### The Auth Cascade
Before building the request, the server checks if the tool requires authentication (`tool.requires_auth`) [cli/commands/mcp/server.py:50](). If so, it initiates the **Auth Cascade**:
1. **Token Retrieval**: It calls `get_auth(app_name)` [cli/commands/mcp/server.py:52]() to load the `TokenState` from disk.
2. **State Injection**: Headers and body parameters from the `TokenState` are extracted [cli/commands/mcp/server.py:53-54]().
3. **Failure Handling**: If no valid token is found, an `AuthError` is caught, and the server returns a helpful message instructing the user to run `spectral auth login` [cli/commands/mcp/server.py:55-64]().

### HTTP Invocation
The server uses `build_request` [cli/commands/mcp/request.py:79-124]() to transform the template and arguments into a concrete HTTP call. The execution is performed using the `requests` library with a 30-second timeout [cli/commands/mcp/server.py:71-82]().

**Tool Execution Pipeline**

This diagram shows the path from a client request to the final HTTP call, highlighting the code entities involved in the auth cascade.

| Execution Flow: Code Entity Space to Network Space |
| :--- |
```mermaid
graph TD
    subgraph "cli/commands/mcp/server.py"
        A["handle_call_tool(name, arguments)"] --> B["_coerce_arguments()"]
        B --> C["jsonschema.validate()"]
        C --> D["_handle_call()"]
        
        subgraph "Auth Cascade"
            D -- "if requires_auth" --> E["get_auth(app_name)"]
            E -- "loads" --> F["TokenState"]
        end
    end

    subgraph "cli/commands/mcp/request.py"
        G["build_request()"]
    end

    F -- "auth_headers" --> G
    D -- "arguments" --> G
    
    subgraph "External API"
        H["HTTP Endpoint"]
    end

    G -- "method, url, headers, body" --> I["requests.request()"]
    I --> H
```
Sources: [cli/commands/mcp/server.py:41-86](), [cli/commands/mcp/server.py:142-163](), [cli/commands/mcp/request.py:79-124](), [cli/helpers/auth.py:12-12]()

## Server Implementation Details

The MCP server is instantiated using the `mcp.server.Server` class [cli/commands/mcp/server.py:134]().

| Function | Role | Implementation Detail |
| :--- | :--- | :--- |
| `_create_server` | Initialization | Registers handlers for `list_tools` and `call_tool`. |
| `handle_list_tools` | Discovery | Rebuilds the registry on every list request to pick up new tools [cli/commands/mcp/server.py:138](). |
| `handle_call_tool` | Orchestration | Manages the flow from argument processing to `_handle_call`. |
| `run_server` | Entry Point | Starts the `stdio_server` transport loop [cli/commands/mcp/server.py:175](). |

### Request Templating
The underlying `ToolDefinition` uses a Pydantic model to ensure that every parameter referenced in the `ToolRequest` (via `{param}` in URLs or `$param` in bodies) is explicitly declared in the JSON schema [cli/formats/mcp_tool.py:32-59](). This validation occurs at tool generation time, ensuring that the MCP server always receives valid templates.

Sources: [cli/commands/mcp/server.py:128-177](), [cli/formats/mcp_tool.py:32-59]()

---

# Page: Request Construction and Execution

# Request Construction and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/mcp/request.py](cli/commands/mcp/request.py)
- [cli/commands/mcp/server.py](cli/commands/mcp/server.py)
- [cli/helpers/http.py](cli/helpers/http.py)
- [cli/helpers/llm/tools/_query_traces.py](cli/helpers/llm/tools/_query_traces.py)
- [tests/helpers/test_llm_tools.py](tests/helpers/test_llm_tools.py)
- [tests/mcp/test_request.py](tests/mcp/test_request.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)

</details>



This page details the transformation of high-level `ToolDefinition` objects into concrete HTTP requests. This process involves resolving dynamic parameters, handling optional fields via sentinels, injecting authentication credentials, and executing the final call using the standard Python `requests` library.

## The Request Construction Pipeline

Request construction is handled by the `build_request` function in `cli/commands/mcp/request.py`. It is a pure function designed to be side-effect free, taking a tool definition and user arguments to produce the necessary components for an HTTP call.

### URL and Query Resolution
The system supports two types of URL-related placeholders:
1.  **Path Parameters**: Placeholders in the URL string itself (e.g., `https://api.com/users/{user_id}`) are replaced using `_resolve_url` [cli/commands/mcp/request.py:15-22]().
2.  **Query Parameters**: Markers in the `query` dictionary (using the `$param` DSL) are resolved via `_resolve_query` [cli/commands/mcp/request.py:25-32]().

### Recursive $param Resolution
Spectral uses a specific JSON-based DSL to map MCP tool arguments to API request fields. A marker like `{"$param": "arg_name"}` indicates that the value should be plucked from the arguments provided by the LLM or user. 

The `_resolve_value` function performs a recursive walk through the request template (headers, query, or body) [cli/commands/mcp/request.py:53-76]().
-   **Dictionaries**: If a dictionary contains exactly one key `$param`, it is replaced by the corresponding argument value [cli/commands/mcp/request.py:62-66]().
-   **Lists**: Every item in the list is recursively resolved [cli/commands/mcp/request.py:73-75]().
-   **Optional Fields**: If a `$param` refers to a key that was not provided in the arguments, the function returns the `_Omit.OMIT` sentinel [cli/commands/mcp/request.py:64-65]().

### The _Omit.OMIT Sentinel
To handle optional parameters gracefully without sending `null` or empty strings to an API that might not support them, Spectral uses an internal Enum `_Omit.OMIT` [cli/commands/mcp/request.py:47-50](). During the recursive walk, any dictionary key whose value resolves to `OMIT` is stripped from the final dictionary [cli/commands/mcp/request.py:68-72]().

### Request Construction Data Flow

The following diagram illustrates how `build_request` assembles the final HTTP components from the `ToolDefinition` and runtime arguments.

**Diagram: build_request Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        ARGS["arguments: dict"]
        TOOL["ToolDefinition"]
        AUTH_H["auth_headers: dict"]
        AUTH_B["auth_body_params: dict"]
    end

    subgraph "cli/commands/mcp/request.py"
        BUILD["build_request()"]
        RES_URL["_resolve_url()"]
        RES_VAL["_resolve_value()"]
        OMIT["_Omit.OMIT Sentinel"]
    end

    TOOL --> BUILD
    ARGS --> BUILD
    AUTH_H --> BUILD
    AUTH_B --> BUILD

    BUILD --> RES_URL
    BUILD --> RES_VAL
    RES_VAL -- "Missing Param" --> OMIT
    OMIT -- "Filter Key" --> BUILD

    subgraph "Output Space"
        METHOD["HTTP Method"]
        URL["Final URL"]
        HEADERS["Merged Headers"]
        BODY["Resolved Body"]
    end

    BUILD --> METHOD
    BUILD --> URL
    BUILD --> HEADERS
    BUILD --> BODY
```
**Sources:** [cli/commands/mcp/request.py:79-124](), [cli/commands/mcp/request.py:53-76]()

## Execution and the Auth Cascade

The actual execution of the request happens within the MCP server's `_handle_call` function. Before the request is sent, the "Auth Cascade" ensures that required credentials are valid and injected into the request.

### The Auth Cascade
1.  **Check Requirement**: The server checks if `tool.requires_auth` is true [cli/commands/mcp/server.py:50]().
2.  **Retrieve Token**: It calls `get_auth(app_name)` to fetch the current `TokenState` from managed storage [cli/commands/mcp/server.py:52]().
3.  **Inject Credentials**: 
    -   Headers from the token are merged into the request headers [cli/commands/mcp/request.py:102-103]().
    -   Body parameters (e.g., a `user_id` or `token` required in a JSON body) are merged into the request body [cli/commands/mcp/request.py:117-123]().

### HTTP Execution
The system uses the `requests` library to perform the call [cli/commands/mcp/server.py:71-82]().
-   **Content-Type Handling**: If the tool definition specifies `application/json`, the body is passed via the `json=` parameter [cli/commands/mcp/server.py:75-77](). Otherwise, it is passed via `data=` (standard for `application/x-www-form-urlencoded`) [cli/commands/mcp/server.py:78-80]().
-   **Timeout**: A default timeout of 30 seconds is applied to all tool calls [cli/commands/mcp/server.py:81]().

**Diagram: MCP Server Call Execution**
```mermaid
sequenceDiagram
    participant LLM as "LLM / MCP Client"
    participant SRV as "cli/commands/mcp/server.py"
    participant REQ as "cli/commands/mcp/request.py"
    participant AUTH as "cli/helpers/auth.py"
    participant HTTP as "requests library"

    LLM->>SRV: handle_call_tool(name, arguments)
    SRV->>SRV: _coerce_arguments()
    SRV->>SRV: jsonschema.validate()
    SRV->>AUTH: get_auth(app_name)
    AUTH-->>SRV: TokenState (headers, body_params)
    SRV->>REQ: build_request(tool, args, auth_headers, auth_body)
    REQ-->>SRV: (method, url, headers, body)
    SRV->>HTTP: requests.request(...)
    HTTP-->>SRV: Response object
    SRV-->>LLM: TextContent (Status + Body)
```
**Sources:** [cli/commands/mcp/server.py:41-86](), [cli/commands/mcp/server.py:142-163]()

## Key Implementation Details

### Argument Coercion
Because LLMs and some MCP clients may send numeric or boolean values as strings, the server performs type coercion based on the tool's JSON schema before validation [cli/commands/mcp/server.py:101-125]().
-   `integer` schema types are converted via `int()` [cli/commands/mcp/server.py:118]().
-   `number` schema types are converted via `float()` [cli/commands/mcp/server.py:120]().
-   `boolean` schema types are converted by checking against `("true", "1")` [cli/commands/mcp/server.py:122]().

### Header Sanitization
While `build_request` constructs headers, the underlying capture system and analysis pipelines often use `sanitize_headers` to remove "noise" headers that would interfere with clean tool generation or request execution, such as HTTP/2 pseudo-headers (`:path`, `:authority`) and browser fingerprinting headers (`sec-ch-ua`) [cli/helpers/http.py:19-43]().

### Summary of Component Roles

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `build_request` | `cli/commands/mcp/request.py` | Assembles method, URL, headers, and body from templates. |
| `_resolve_value` | `cli/commands/mcp/request.py` | Recursively resolves `$param` markers and handles `_Omit`. |
| `_handle_call` | `cli/commands/mcp/server.py` | Orchestrates auth retrieval, request building, and HTTP execution. |
| `_coerce_arguments` | `cli/commands/mcp/server.py` | Fixes types in LLM-provided arguments to match JSON Schema. |
| `get_auth` | `cli/helpers/auth.py` | Provides the credentials for the Auth Cascade. |

**Sources:** [cli/commands/mcp/request.py:79-124](), [cli/commands/mcp/server.py:41-86](), [cli/commands/mcp/server.py:101-125](), [cli/helpers/http.py:19-43]()

---

# Page: Authentication Framework

# Authentication Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCP.md](MCP.md)
- [cli/commands/auth/__init__.py](cli/commands/auth/__init__.py)
- [cli/commands/auth/analyze.py](cli/commands/auth/analyze.py)
- [cli/commands/auth/login.py](cli/commands/auth/login.py)
- [cli/helpers/auth/_errors.py](cli/helpers/auth/_errors.py)
- [cli/helpers/auth/_generation.py](cli/helpers/auth/_generation.py)
- [cli/helpers/auth/_runtime.py](cli/helpers/auth/_runtime.py)
- [cli/helpers/auth/_usage.py](cli/helpers/auth/_usage.py)
- [tests/auth/test_analyze_logout.py](tests/auth/test_analyze_logout.py)

</details>



The Authentication Framework in Spectral is an LLM-driven subsystem designed to automate the discovery, acquisition, and maintenance of API credentials. Unlike traditional tools that require manual header configuration, Spectral analyzes captured traffic to generate standalone Python scripts that can perform interactive logins and handle token refreshes.

This framework bridges the gap between raw network traces and the **MCP Server**, ensuring that AI agents can execute tools against authenticated endpoints without manual intervention.

## System Overview

The auth subsystem operates through a multi-stage lifecycle: analysis of traces, generation of a handler script, interactive credential acquisition, and automated runtime management.

### The Auth Artifacts
For every application managed by Spectral, the framework maintains two primary files in the application's storage directory [MCP.md:31-46]():
1.  `auth_acquire.py`: An LLM-generated Python script containing logic to login and refresh tokens [MCP.md:53]().
2.  `token.json`: A persisted `TokenState` object containing active headers, body parameters, and expiration metadata [MCP.md:54]().

### High-Level Auth Flow
The following diagram illustrates the transition from trace analysis to a working authenticated state.

**Auth Lifecycle: From Traces to Tokens**
```mermaid
graph TD
    subgraph "Natural Language & Analysis Space"
        A["Capture Bundle"] --> B["spectral auth analyze"]
        B --> C["auth-instructions.j2 Prompt"]
        C --> D["LLM (Conversation)"]
    end

    subgraph "Code Entity Space"
        D --> E["auth_acquire.py"]
        E --> F["acquire_token()"]
        F --> G["token.json (TokenState)"]
        G --> H["MCP Tool Execution"]
    end

    subgraph "Runtime Maintenance"
        H --> I["get_auth() Cascade"]
        I --> J["refresh_token()"]
        J --> G
    end
```
Sources: [cli/commands/auth/analyze.py:42-59](), [cli/helpers/auth/_usage.py:14-36](), [MCP.md:31-46]()

---

## Auth Script Generation
The generation process uses the `Conversation` engine to analyze a `CaptureBundle` and produce a Python script (`auth_acquire.py`). This script must export specific functions that Spectral's runtime can call.

*   **Discovery**: The LLM identifies whether the app uses Bearer tokens, Cookies, Custom Headers, or OAuth2 by inspecting the `Timeline` of traces [cli/commands/auth/analyze.py:52-59]().
*   **Validation Loop**: Generated scripts are not trusted immediately. The framework attempts to execute the script in a sandbox. If a `SyntaxError` or runtime `AuthScriptError` occurs, the traceback is fed back to the LLM for correction in a retry loop (up to 10 attempts) [cli/commands/auth/analyze.py:118-192]().
*   **NoAuth Handling**: If the LLM determines no authentication is required, it returns a `NO_AUTH` sentinel, and no script is generated [cli/helpers/auth/_generation.py:14-21]().

For details on the LLM prompt and the retry logic, see **[Auth Script Generation](#5.1)**.

Sources: [cli/commands/auth/analyze.py:34-112](), [cli/helpers/auth/_generation.py:9-42]()

---

## Token Management and Runtime
Once a script is generated, the framework manages the "Auth Cascade"—a prioritized logic flow used by the MCP server to ensure every request is signed.

### The Auth Cascade
When a tool is called, the system executes the following logic in `get_auth()` [cli/helpers/auth/_usage.py:14-36]():
1.  **Check Persistence**: Load `token.json` and check if `expires_at` is still in the future [cli/helpers/auth/_usage.py:64-69]().
2.  **Auto-Refresh**: If expired but a `refresh_token` exists, call the script's `refresh_token()` function [cli/helpers/auth/_usage.py:39-47]().
3.  **Interactive Login**: If no token exists, prompt the user to run `spectral auth login`, which executes `acquire_token()` [cli/commands/auth/login.py:14-29]().

### Code Entity Interaction
The runtime uses `ModuleType` to dynamically load the generated script and inject helper utilities for user interaction.

**Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Storage"
        Script["auth_acquire.py"]
        State["token.json"]
    end

    subgraph "cli.helpers.auth._runtime"
        Module["call_auth_module_source()"]
        Prompt["_cached_prompt()"]
    end

    subgraph "cli.formats.mcp_tool"
        TState["TokenState Class"]
    end

    Script --> Module
    Module --> TState
    TState --> State
    Module -.-> Prompt
```
Sources: [cli/helpers/auth/_runtime.py:41-83](), [cli/helpers/auth/_usage.py:71-86](), [cli/formats/mcp_tool.py:1-20]()

### Key Components
| Component | Function / Class | Description |
| :--- | :--- | :--- |
| **Persistence** | `TokenState` | Pydantic model storing headers, body_params, and expiry [cli/helpers/auth/_usage.py:71-86](). |
| **Execution** | `call_auth_module` | Loads the script and injects `prompt_text`, `prompt_secret`, and `tell_user` helpers [cli/helpers/auth/_runtime.py:62-70](). |
| **Management** | `spectral auth login` | CLI command to trigger interactive acquisition [cli/commands/auth/login.py:14-29](). |

For details on token persistence and the execution environment, see **[Token Management and Runtime](#5.2)**.

Sources: [cli/helpers/auth/_runtime.py:23-38](), [cli/helpers/auth/_usage.py:14-36](), [cli/commands/auth/login.py:1-44]()

---

# Page: Auth Script Generation

# Auth Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/auth/analyze.py](cli/commands/auth/analyze.py)
- [cli/commands/auth/login.py](cli/commands/auth/login.py)
- [cli/helpers/auth/__init__.py](cli/helpers/auth/__init__.py)
- [cli/helpers/auth/_errors.py](cli/helpers/auth/_errors.py)
- [cli/helpers/auth/_generation.py](cli/helpers/auth/_generation.py)
- [cli/helpers/auth/_runtime.py](cli/helpers/auth/_runtime.py)
- [cli/helpers/auth/_usage.py](cli/helpers/auth/_usage.py)
- [cli/prompts/auth-fix.j2](cli/prompts/auth-fix.j2)
- [cli/prompts/auth-instructions.j2](cli/prompts/auth-instructions.j2)
- [tests/auth/test_generation.py](tests/auth/test_generation.py)
- [tests/auth/test_login.py](tests/auth/test_login.py)
- [tests/catalog/test_commands.py](tests/catalog/test_commands.py)

</details>



The authentication script generation subsystem uses an LLM-driven loop to discover, implement, and validate the logic required to obtain API credentials. Unlike static analysis, Spectral treats authentication as a dynamic process, generating a Python script (`auth_acquire.py`) that can perform multi-step flows, prompt users for input, and handle token refreshes.

## Overview

The generation process is triggered by the `spectral auth analyze` command [cli/commands/auth/analyze.py:37-42](). It follows a "Generate + Extract + Test" loop where the LLM is given access to captured traffic and tasked with writing a standalone Python module.

### Core Components

| Component | File | Role |
|:---|:---|:---|
| `analyze` Command | [cli/commands/auth/analyze.py:37]() | Entry point for the analysis and fix loop. |
| `Conversation` | [cli/helpers/llm.py]() | Manages LLM state, history, and tool access (e.g., `query_traces`). |
| `auth-instructions.j2` | [cli/prompts/auth-instructions.j2:1]() | System prompt defining the script contract and constraints. |
| `extract_script` | [cli/helpers/auth/_generation.py:14]() | Parses LLM output and performs static/import-time validation. |
| `_validate_function` | [cli/commands/auth/analyze.py:118]() | Orchestrates the execution and retry logic for generated functions. |

## The Generation & Fix Loop

Spectral does not assume the first script generated by the LLM is correct. It uses a retry loop (up to 10 attempts) to fix runtime errors [cli/commands/auth/analyze.py:34]().

### Process Flow

1.  **Context Assembly**: The LLM is provided with a timeline of captured URLs and status codes [cli/commands/auth/analyze.py:53]().
2.  **Initial Generation**: The LLM uses tools like `query_traces` and `decode_jwt` to inspect headers and bodies to identify the auth flow [cli/prompts/auth-instructions.j2:5-9]().
3.  **Extraction & Validation**:
    *   `extract_script` pulls the code from Markdown fences [cli/helpers/auth/_generation.py:24]().
    *   It checks for syntax errors and ensures `acquire_token` is defined [cli/helpers/auth/_generation.py:29-40]().
4.  **Runtime Testing**:
    *   The script is executed in a sandboxed module [cli/helpers/auth/_runtime.py:62]().
    *   If the script calls `prompt_text` or `prompt_secret`, the user is prompted in the terminal [cli/helpers/auth/_runtime.py:119-130]().
5.  **Feedback Loop**: If the script raises an exception (e.g., a 403 error from a failed request), the traceback and any `debug()` output are fed back to the LLM via the `auth-fix.j2` template [cli/prompts/auth-fix.j2:1-17]().

### Logic Space to Code Entity Space

The following diagram maps the conceptual "Auth Generation" steps to the specific Python entities that implement them.

**Title: Auth Analysis and Script Validation**
```mermaid
graph TD
    subgraph "Natural Language & Intent Space"
        NL_GOAL["'Analyze how this app logs in'"]
        NL_FIX["'The script crashed, fix the header'"]
    end

    subgraph "Code Entity Space (cli/commands/auth/analyze.py)"
        CMD_ANALYZE["analyze() function"]
        VAL_LOOP["_validate_function() loop"]
        CONV["Conversation instance"]
    end

    subgraph "Execution & Validation (cli/helpers/auth/)"
        EXTRACT["_generation.extract_script()"]
        RUN_MOD["_runtime.call_auth_module_source()"]
        HELPERS["_runtime._cached_prompt() / _capture_debug()"]
    end

    NL_GOAL --> CMD_ANALYZE
    CMD_ANALYZE --> CONV
    CONV --> VAL_LOOP
    VAL_LOOP --> EXTRACT
    EXTRACT -- "Syntax Check" --> VAL_LOOP
    VAL_LOOP --> RUN_MOD
    RUN_MOD -- "Injects" --> HELPERS
    RUN_MOD -- "AuthScriptError" --> NL_FIX
    NL_FIX --> VAL_LOOP
```
Sources: [cli/commands/auth/analyze.py:42-192](), [cli/helpers/auth/_generation.py:14-42](), [cli/helpers/auth/_runtime.py:41-84]()

## Script Contract and Constraints

The LLM is strictly constrained by the `auth-instructions.j2` prompt to ensure the generated script is portable and secure.

### Required Interface
The script must export:
*   `acquire_token()`: Takes no arguments. Returns a dictionary containing `headers`, and optionally `body_params`, `refresh_token`, and `expires_in` [cli/prompts/auth-instructions.j2:34-44]().
*   `refresh_token(current_refresh_token)` (Optional): Used to rotate tokens without user intervention [cli/prompts/auth-instructions.j2:45-52]().

### Runtime Helpers
Spectral injects specific helper functions into the script's namespace at execution time [cli/helpers/auth/_runtime.py:65-69]():
*   `prompt_text(label)` / `prompt_secret(label)`: For interactive credential gathering [cli/prompts/auth-instructions.j2:25-26]().
*   `debug(*args)`: Captures output to feed back to the LLM on failure [cli/prompts/auth-instructions.j2:30-32]().
*   `tell_user(msg)` / `wait_user_confirmation(msg)`: For multi-device or OAuth flows [cli/prompts/auth-instructions.j2:27-29]().

### Strict Rules
*   **Stdlib Only**: No `pip` dependencies (e.g., no `requests`, use `urllib`) [cli/prompts/auth-instructions.j2:56]().
*   **No Hardcoding**: User-specific data must be gathered via prompts [cli/prompts/auth-instructions.j2:55]().
*   **Headless**: Must perform flows programmatically (no browser automation) [cli/prompts/auth-instructions.j2:65]().

## Handling No Auth

If the LLM determines that the application does not require authentication, it returns a specific sentinel: `NO_AUTH` [cli/helpers/auth/_generation.py:6]().

When `extract_script` encounters this sentinel (and no code blocks), it returns `None` [cli/helpers/auth/_generation.py:20-21](). The `analyze` command then terminates gracefully without writing a script [cli/commands/auth/analyze.py:153-158]().

## Implementation Detail: The Runtime Sandbox

When testing or running the script, Spectral uses Python's `ModuleType` to create an isolated namespace [cli/helpers/auth/_runtime.py:62]().

**Title: Auth Module Execution Flow**
```mermaid
sequenceDiagram
    participant A as analyze.py
    participant R as _runtime.py
    participant M as ModuleType("spectral_auth")
    participant S as Generated Script

    A->>R: call_auth_module_source(source, "acquire_token")
    R->>M: Inject prompt_text, prompt_secret, debug
    R->>M: compile(source) & exec()
    M->>S: Load imports & definitions
    R->>M: getattr(mod, "acquire_token")()
    S->>M: prompt_text("Email")
    M-->>S: "user@example.com"
    S->>S: urllib.request.urlopen(...)
    S-->>R: {"headers": {"Authorization": "..."}}
    R-->>A: result dict
```
Sources: [cli/helpers/auth/_runtime.py:41-84](), [cli/commands/auth/analyze.py:167-171]()

## Persistence

Once a script is successfully validated:
1.  The script source is saved to `auth_acquire.py` in the app's managed storage directory [cli/commands/auth/analyze.py:71-73]().
2.  The resulting tokens from the successful test run are saved to `token.json` via `save_auth_result` [cli/commands/auth/analyze.py:109](), [cli/helpers/auth/_usage.py:59-61](). This ensures that `spectral auth login` is not required immediately after analysis.

Sources: [cli/commands/auth/analyze.py:1-192](), [cli/helpers/auth/_generation.py:1-53](), [cli/helpers/auth/_runtime.py:1-131](), [cli/prompts/auth-instructions.j2:1-78](), [cli/prompts/auth-fix.j2:1-17]()

---

# Page: Token Management and Runtime

# Token Management and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/auth/analyze.py](cli/commands/auth/analyze.py)
- [cli/commands/auth/extract.py](cli/commands/auth/extract.py)
- [cli/commands/auth/login.py](cli/commands/auth/login.py)
- [cli/commands/auth/logout.py](cli/commands/auth/logout.py)
- [cli/commands/auth/set.py](cli/commands/auth/set.py)
- [cli/commands/capture/inspect.py](cli/commands/capture/inspect.py)
- [cli/commands/capture/show.py](cli/commands/capture/show.py)
- [tests/auth/test_extract.py](tests/auth/test_extract.py)
- [tests/auth/test_runtime.py](tests/auth/test_runtime.py)
- [tests/auth/test_usage.py](tests/auth/test_usage.py)

</details>



The Authentication Framework in Spectral is responsible for persisting, refreshing, and injecting credentials into API requests. Unlike static API keys, Spectral manages a dynamic "Auth Cascade" that can execute generated Python scripts to handle complex login flows (e.g., prompting for MFA, solving challenges, or refreshing OAuth2 tokens).

## Token State and Persistence

Authentication data is stored in a `token.json` file within the application's managed storage directory. This data is modeled by the `TokenState` class.

### Data Model: TokenState
The `TokenState` model tracks not only the headers required for authentication but also metadata for expiration and body-based authentication.

| Field | Type | Description |
| :--- | :--- | :--- |
| `headers` | `dict[str, str]` | HTTP headers (e.g., `Authorization`, `Cookie`, `X-Api-Key`). |
| `body_params` | `dict[str, str]` | Parameters injected into POST/PUT request bodies. |
| `refresh_token` | `str \| None` | Opaque string used to obtain a new access token. |
| `expires_at` | `float \| None` | Unix timestamp when the current token expires. |
| `obtained_at` | `float` | Unix timestamp when the token was last updated. |

**Sources:** [cli/formats/mcp_tool.py:9-11](), [cli/commands/auth/set.py:69-71]()

### Storage Operations
Tokens are managed via helper functions that abstract the filesystem layout:
*   `write_token(app_name, token_state)`: Persists the state to `token.json` [cli/helpers/storage.py:19-19]().
*   `load_token(app_name)`: Reads and parses the `token.json` into a `TokenState` object.
*   `delete_token(app_name)`: Removes the token file during logout [cli/commands/auth/logout.py:18-18]().

## The Auth Runtime Cascade

When an MCP tool is called, Spectral follows a prioritized cascade to ensure a valid token is available. This logic is primarily handled in `get_auth`.

### Logic Flow
1.  **Check Local Storage**: Attempt to load an existing `token.json` [tests/auth/test_usage.py:31-34]().
2.  **Validate Expiry**: If `expires_at` is set, compare it against the current time [tests/auth/test_usage.py:147-158]().
3.  **Attempt Refresh**: If the token is expired but a `refresh_token` exists, call the generated `refresh_token()` function in `auth_acquire.py` [tests/auth/test_usage.py:43-62]().
4.  **Interactive Acquisition**: If no token exists or refresh fails, call `acquire_token()` to prompt the user for credentials [tests/auth/test_usage.py:124-138]().

### Auth Runtime Execution Diagram
This diagram shows how the runtime entities interact to resolve authentication.

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        User["User"]
    end

    subgraph "Code Entity Space (cli/helpers/auth/)"
        GET_AUTH["get_auth()"]
        LOAD_TOK["load_token()"]
        CALL_MOD["call_auth_module()"]
        ACQ_AUTH["acquire_auth()"]
        REF_AUTH["refresh_auth()"]
    end

    subgraph "Storage Space (~/.local/share/spectral/)"
        TOK_JSON["token.json (TokenState)"]
        AUTH_PY["auth_acquire.py (Generated Script)"]
    end

    User -->|"mcp tool call"| GET_AUTH
    GET_AUTH --> LOAD_TOK
    LOAD_TOK --> TOK_JSON
    GET_AUTH -->|"If Expired & has refresh_token"| REF_AUTH
    GET_AUTH -->|"If Missing"| ACQ_AUTH
    
    REF_AUTH -->|"calls 'refresh_token'"| CALL_MOD
    ACQ_AUTH -->|"calls 'acquire_token'"| CALL_MOD
    
    CALL_MOD -->|"executes"| AUTH_PY
    AUTH_PY -.->|"writes"| TOK_JSON
```
**Sources:** [cli/helpers/auth/_usage.py:12-18](), [cli/helpers/auth/_runtime.py:10-11](), [tests/auth/test_usage.py:30-140]()

## Auth Script Execution (`auth_acquire.py`)

The `auth_acquire.py` script is a generated Python module that implements the specific logic for an app's authentication. The runtime provides a "sandbox" with injected helpers to facilitate interactive logins.

### Injected Helpers
When `call_auth_module` executes the script, it injects the following functions into the global scope:
*   `prompt_text(label)`: Prompts the user for input (e.g., username, password) using `questionary` [tests/auth/test_runtime.py:128-135]().
*   `tell_user(msg)`: Displays a message to the console [tests/auth/test_runtime.py:36-39]().
*   `debug(msg)`: Captures internal script logs for the LLM fix-loop [tests/auth/test_runtime.py:30-34]().

### Function Requirements
A valid auth script should define:
1.  `acquire_token() -> dict`: Returns a dictionary compatible with `TokenState` [tests/auth/test_runtime.py:18-19]().
2.  `refresh_token(old_refresh_token) -> dict`: (Optional) Takes the previous refresh token and returns a new state [tests/auth/test_runtime.py:21-22]().

**Sources:** [cli/helpers/auth/_runtime.py:10-135](), [tests/auth/test_runtime.py:17-57]()

## CLI Commands for Token Management

Spectral provides several commands to manage tokens without manually editing JSON files.

### `spectral auth login`
Executes the `acquire_token()` function from the generated `auth_acquire.py`. It is used to perform the initial interactive login [cli/commands/auth/login.py:14-29]().

### `spectral auth set`
Allows manual override of authentication parameters. This is useful if the LLM-generated script fails or for simple static keys.
*   **Headers**: `-H "Authorization: Bearer ..."`
*   **Cookies**: `-c "session_id=..."` (automatically joined into a `Cookie` header) [cli/commands/auth/set.py:51-52]().
*   **Body Params**: `-b "api_key=..."` for POST-based auth [cli/commands/auth/set.py:54-62]().

### `spectral auth extract`
Attempts to "steal" a valid token from existing traffic captures without re-authenticating.
1.  **Fast Path**: Scans recent traces for an `Authorization` header [cli/commands/auth/extract.py:86-93]().
2.  **LLM Fallback**: If no standard header is found, an LLM analyzes the traces to identify which custom headers or cookies carry the authentication state [cli/commands/auth/extract.py:107-124]().

**Sources:** [cli/commands/auth/set.py:14-74](), [cli/commands/auth/extract.py:22-83](), [cli/commands/auth/login.py:14-44]()

## Extraction and Validation Flow

The `extract` and `analyze` commands use a shared logic to identify and validate tokens.

```mermaid
sequenceDiagram
    participant CLI as Click Command (extract/analyze)
    participant Bundle as CaptureBundle
    participant LLM as LLM (Conversation)
    participant Storage as Managed Storage

    CLI->>Bundle: load_app_bundle()
    CLI->>Bundle: _filter_traces_by_base_url()
    Note over CLI, Bundle: Sort by timestamp DESC
    
    alt Fast Path (Authorization Header)
        CLI->>CLI: _find_authorization_header()
    else LLM Fallback
        CLI->>LLM: _llm_identify_auth_headers()
        LLM-->>CLI: ["X-Custom-Auth", "Cookie"]
        CLI->>CLI: _extract_headers_by_name()
    end
    
    CLI->>Storage: write_token(app_name, TokenState)
```
**Sources:** [cli/commands/auth/extract.py:54-83](), [tests/auth/test_extract.py:52-106](), [cli/commands/auth/analyze.py:61-76]()

---

# Page: LLM Integration Layer

# LLM Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/config.py](cli/commands/config.py)
- [cli/formats/config.py](cli/formats/config.py)
- [cli/helpers/llm/__init__.py](cli/helpers/llm/__init__.py)
- [cli/helpers/llm/_client.py](cli/helpers/llm/_client.py)
- [cli/helpers/llm/_conversation.py](cli/helpers/llm/_conversation.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)

</details>



The LLM Integration Layer provides a unified interface for interacting with Large Language Models throughout the Spectral pipeline. It abstracts provider differences, manages multi-turn conversation state, provides a suite of specialized investigation tools for analyzing network traffic, and tracks execution costs and debug logs.

## System Overview

The integration layer is built on top of `pydantic-ai`, leveraging its agent system for tool calling and structured data extraction. It bridges the gap between raw captured traffic (Code Entity Space) and the high-level reasoning required for analysis (Natural Language Space).

### LLM Architecture Mapping

The following diagram illustrates how the LLM Integration Layer connects high-level concepts to specific code entities.

**LLM System Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / Analysis Task"]
        B["Assistant Reasoning"]
        C["Structured Analysis Result"]
    end

    subgraph "LLM Integration Layer"
        D["Conversation Class"]
        E["Agent (pydantic_ai)"]
        F["ToolRegistry"]
    end

    subgraph "Code Entity Space"
        G["CaptureBundle (traces, contexts)"]
        H["Investigation Tools (jq, inspect_trace)"]
        I["Provider Clients (Anthropic, OpenAI, etc.)"]
    end

    A --> D
    D --> E
    E --> F
    F --> H
    H --> G
    E --> I
    I --> B
    B --> C
```
Sources: [cli/helpers/llm/_conversation.py:20-57](), [cli/helpers/llm/_conversation.py:78-112]()

## Core Components

### Conversation Engine and Providers
The `Conversation` class is the primary entry point for LLM interactions. It maintains message history for multi-turn dialogues and provides two main execution modes: `ask_text` for free-form responses and `ask_json` for validated Pydantic models. Spectral supports multiple providers including Anthropic, OpenAI, OpenRouter, and Ollama via a unified configuration system.

For details, see [Conversation Engine and Providers](#6.1).

### LLM Investigation Tools
To allow the LLM to reason about captured traffic without overwhelming its context window, Spectral provides a "Tool Registry". These tools allow the agent to query traces using `jq` syntax, inspect specific request/response pairs, and decode encoded data (JWT, Base64).

For details, see [LLM Investigation Tools](#6.2).

### Debugging and Cost Tracking
Every LLM interaction is tracked for both developer visibility and cost management. The `DebugSession` system logs every prompt, tool call, and response to local files. Simultaneously, the `record_usage` system tracks token consumption and estimates costs based on provider-specific pricing.

For details, see [Debug Logging and Cost Tracking](#6.3).

## Data Flow and Dependencies

The LLM layer sits between the **Analysis Pipelines** (Stage 2) and the **Capture Bundles** (Stage 1). It uses `ToolDeps` to inject bundle data into the agent's environment.

**LLM Data Dependency Flow**
```mermaid
graph LR
    subgraph "Storage"
        "Config"["Config (config.json)"]
        "Bundle"["CaptureBundle (.spectral/...)"]
    end

    subgraph "LLM Layer"
        "Conv"["Conversation"]
        "Agent"["pydantic_ai.Agent"]
        "Tools"["make_tools()"]
    end

    subgraph "Output"
        "Log"["Debug Files (.txt)"]
        "Usage"["Usage Summary"]
    end

    "Config" --> "Conv"
    "Bundle" --> "Conv"
    "Conv" --> "Agent"
    "Tools" --> "Agent"
    "Agent" --> "Log"
    "Agent" --> "Usage"
```
Sources: [cli/helpers/llm/_conversation.py:41-54](), [cli/helpers/llm/_conversation.py:113-123](), [cli/formats/config.py:14-21]()

## Key Classes and Functions

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `Conversation` | [cli/helpers/llm/_conversation.py:20]() | Manages agent state, tools, and message history. |
| `Config` | [cli/formats/config.py:14]() | Pydantic model for provider settings and pricing. |
| `get_or_create_config` | [cli/helpers/llm/_client.py:80]() | Resolves configuration from disk or interactive prompt. |
| `init_debug` | [cli/helpers/llm/_debug.py]() | Initializes the session-based file logging system. |
| `record_usage` | [cli/helpers/llm/_cost.py]() | Aggregates token usage across multiple conversation turns. |
| `ToolDeps` | [cli/helpers/llm/tools.py]() | Container for traces and contexts injected into LLM tools. |

Sources: [cli/helpers/llm/_conversation.py:20-57](), [cli/helpers/llm/_client.py:80-94](), [cli/formats/config.py:14-21]()

---

# Page: Conversation Engine and Providers

# Conversation Engine and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/helpers/llm/_client.py](cli/helpers/llm/_client.py)
- [cli/helpers/llm/_conversation.py](cli/helpers/llm/_conversation.py)
- [cli/helpers/llm/providers/__init__.py](cli/helpers/llm/providers/__init__.py)
- [cli/helpers/llm/providers/anthropic.py](cli/helpers/llm/providers/anthropic.py)
- [cli/helpers/llm/providers/ollama.py](cli/helpers/llm/providers/ollama.py)
- [cli/helpers/llm/providers/openai.py](cli/helpers/llm/providers/openai.py)
- [cli/helpers/llm/providers/openrouter.py](cli/helpers/llm/providers/openrouter.py)
- [cli/helpers/llm/providers/testing.py](cli/helpers/llm/providers/testing.py)

</details>



The Conversation Engine is the central orchestration layer for all LLM interactions within Spectral. It abstracts the complexities of multi-turn dialogue, tool execution, and provider-specific configurations using the `pydantic-ai` framework. This layer ensures that high-level analysis tasks—such as schema inference or auth script generation—can interact with various LLM providers through a unified, type-safe interface.

## The Conversation Class

The `Conversation` class in [cli/helpers/llm/_conversation.py:20-135]() is the primary interface for LLM operations. It manages the lifecycle of a dialogue, including system prompt assembly, tool binding, and message history persistence.

### Key Internal Components

*   **PydanticAI Integration**: The engine instantiates a `pydantic_ai.Agent` [cli/helpers/llm/_conversation.py:103-103]() for every request. This agent handles the heavy lifting of tool calling, validation, and retries.
*   **Message History**: Multi-turn state is maintained in `self._messages` [cli/helpers/llm/_conversation.py:57-57](). After every interaction, the updated message history is captured and stored to provide context for subsequent calls [cli/helpers/llm/_conversation.py:122-122]().
*   **Tool Dependencies**: Tools are provided with runtime data (like captured traces) via the `ToolDeps` class [cli/helpers/llm/_conversation.py:51-54]().
*   **Debug Logging**: Every conversation is wrapped in a `DebugSession` [cli/helpers/llm/_conversation.py:41-41]() which records prompts, tool outputs, and raw LLM responses to disk.

### Data Flow: Natural Language to Code Execution

The following diagram illustrates how a high-level request in "Natural Language Space" is transformed into executed code and validated models.

**Conversation Request Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (str)"]
        SystemPrompt["System Prompt (str)"]
    end

    subgraph "Conversation Engine [cli/helpers/llm/_conversation.py]"
        ConvInstance["Conversation Instance"]
        RunAsync["_run_async()"]
        PAIAgent["pydantic_ai.Agent"]
    end

    subgraph "Code Entity Space"
        ToolDeps["ToolDeps (Traces/Contexts)"]
        ToolRegistry["make_tools(tool_names)"]
        OutputModel["Pydantic BaseModel (T)"]
    end

    UserPrompt --> ConvInstance
    SystemPrompt --> ConvInstance
    ConvInstance --> RunAsync
    RunAsync --> PAIAgent
    
    PAIAgent -- "Injects" --> ToolDeps
    PAIAgent -- "Calls" --> ToolRegistry
    PAIAgent -- "Validates" --> OutputModel
    OutputModel -- "Returns" --> ConvInstance
```
Sources: [cli/helpers/llm/_conversation.py:20-125](), [cli/helpers/llm/tools.py:1-50]()

## Execution Methods

The engine provides two primary modes of interaction depending on the required output structure.

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `ask_text(prompt)` | Simple chat interaction. | Returns raw string output from the assistant [cli/helpers/llm/_conversation.py:59-61](). |
| `ask_json(prompt, response_model)` | Structured data extraction. | Uses PydanticAI's tool-calling mechanism to force the LLM to return JSON matching the `response_model` [cli/helpers/llm/_conversation.py:63-68](). |

Both methods utilize `_run_async` [cli/helpers/llm/_conversation.py:78-125](), which implements a loop using `agent.iter()` [cli/helpers/llm/_conversation.py:107-112](). This allows Spectral to record intermediate tool calls to the debug session before the final result is reached.

### Max Iterations and Safety
To prevent infinite tool-calling loops (e.g., an LLM repeatedly calling a tool with the same failing arguments), the engine enforces a `max_iterations` limit (default 10) [cli/helpers/llm/_conversation.py:34-34](). This is passed to PydanticAI as a `UsageLimits(request_limit=...)` [cli/helpers/llm/_conversation.py:111-111]().

Sources: [cli/helpers/llm/_conversation.py:34-111]()

## Provider Implementations

Spectral supports multiple LLM providers through a factory pattern in `cli/helpers/llm/providers/`. The `build_model` function [cli/helpers/llm/providers/__init__.py:107-125]() maps configuration to specific `pydantic_ai` model classes.

### Configuration and Selection
The `get_or_create_config()` helper [cli/helpers/llm/_client.py:80-94]() manages the resolution of LLM settings. If no config is found in `~/.config/spectral/config.json`, an interactive flow `create_config_interactive()` [cli/helpers/llm/_client.py:31-72]() is triggered.

**Provider Logic and Mapping**
```mermaid
graph TD
    subgraph "Config Resolution [cli/helpers/llm/_client.py]"
        Config["Config Object"]
        SelectProv["select_provider()"]
    end

    subgraph "Provider Implementations [cli/helpers/llm/providers/]"
        Anthropic["anthropic.py"]
        OpenAI["openai.py"]
        OpenRouter["openrouter.py"]
        Ollama["ollama.py"]
        Testing["testing.py"]
    end

    subgraph "Model Building [cli/helpers/llm/providers/__init__.py]"
        BuildModel["build_model()"]
        PAI_Anthropic["AnthropicModel"]
        PAI_OpenAI["OpenAIChatModel"]
    end

    Config --> BuildModel
    SelectProv --> Anthropic & OpenAI & OpenRouter & Ollama
    BuildModel -- "provider=='anthropic'" --> PAI_Anthropic
    BuildModel -- "provider=='openai'|'openrouter'|'ollama'" --> PAI_OpenAI
```
Sources: [cli/helpers/llm/_client.py:31-94](), [cli/helpers/llm/providers/__init__.py:107-160]()

### Supported Providers

1.  **Anthropic**: Uses `AnthropicModel` and `AnthropicProvider`. It includes specialized settings for prompt caching (`anthropic_cache_instructions`, etc.) to reduce latency and cost in multi-turn analysis [cli/helpers/llm/providers/__init__.py:128-142]().
2.  **OpenAI**: Uses `OpenAIChatModel`. Supports standard GPT-4o and o-series models [cli/helpers/llm/providers/openai.py:8-14]().
3.  **OpenRouter**: A gateway to multiple models. Spectral fetches the model list dynamically from `https://openrouter.ai/api/v1/models` and sorts them by priority providers (Anthropic, OpenAI, Google, etc.) [cli/helpers/llm/providers/openrouter.py:13-67]().
4.  **Ollama**: Supports local models via a local API at `http://localhost:11434/v1`. It uses the `OpenAIChatModel` class since Ollama provides an OpenAI-compatible interface [cli/helpers/llm/providers/ollama.py:13-22]().
5.  **Testing**: A special provider that allows injecting a `FunctionModel` for deterministic unit testing without requiring an API key [cli/helpers/llm/providers/testing.py:22-40]().

### Pricing and Cost Tracking
For providers that do not expose pricing via their API (like Anthropic), Spectral maintains a local `_FAMILY_PRICING` table [cli/helpers/llm/providers/anthropic.py:17-31](). For OpenRouter, it converts the per-token pricing to a per-million-token format for consistent usage reporting [cli/helpers/llm/providers/openrouter.py:36-43]().

Sources: [cli/helpers/llm/providers/anthropic.py:17-31](), [cli/helpers/llm/providers/openrouter.py:36-43](), [cli/helpers/llm/providers/__init__.py:128-160]()

---

# Page: LLM Investigation Tools

# LLM Investigation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/cli.md](.claude/rules/cli.md)
- [.claude/rules/extension.md](.claude/rules/extension.md)
- [cli/helpers/http.py](cli/helpers/http.py)
- [cli/helpers/llm/_debug.py](cli/helpers/llm/_debug.py)
- [cli/helpers/llm/tools/__init__.py](cli/helpers/llm/tools/__init__.py)
- [cli/helpers/llm/tools/_decode_base64.py](cli/helpers/llm/tools/_decode_base64.py)
- [cli/helpers/llm/tools/_decode_jwt.py](cli/helpers/llm/tools/_decode_jwt.py)
- [cli/helpers/llm/tools/_decode_url.py](cli/helpers/llm/tools/_decode_url.py)
- [cli/helpers/llm/tools/_infer_request_schema.py](cli/helpers/llm/tools/_infer_request_schema.py)
- [cli/helpers/llm/tools/_inspect_context.py](cli/helpers/llm/tools/_inspect_context.py)
- [cli/helpers/llm/tools/_inspect_request.py](cli/helpers/llm/tools/_inspect_request.py)
- [cli/helpers/llm/tools/_inspect_trace.py](cli/helpers/llm/tools/_inspect_trace.py)
- [cli/helpers/llm/tools/_query_traces.py](cli/helpers/llm/tools/_query_traces.py)
- [tests/helpers/test_llm_tools.py](tests/helpers/test_llm_tools.py)

</details>



The LLM investigation tools are a specialized registry of functions provided to AI agents during the **Analyze** phase of the Spectral pipeline. These tools allow agents to explore captured traffic, decode encoded parameters, and correlate UI interactions with network requests to build accurate API specifications and MCP tools.

### Tool Registry and Execution

The registry is defined in `cli/helpers/llm/tools/__init__.py`, mapping tool names to their implementation functions. Tools are categorized into **stateful** (requiring access to the capture bundle) and **stateless** (pure utility functions).

| Tool Name | Type | Purpose | Implementation |
| :--- | :--- | :--- | :--- |
| `query_traces` | Stateful | Filter and search traces using `jq` expressions | `_query_traces.py` |
| `inspect_trace` | Stateful | Full view of request/response metadata and bodies | `_inspect_trace.py` |
| `inspect_request` | Stateful | Metadata and request body only (saves tokens) | `_inspect_request.py` |
| `inspect_context` | Stateful | Details of UI actions (clicks, inputs, page content) | `_inspect_context.py` |
| `infer_request_schema` | Stateful | Merges multiple request bodies into JSON Schema | `_infer_request_schema.py` |
| `decode_jwt` | Stateless | Decodes JWT header/payload without verification | `_decode_jwt.py` |
| `decode_base64` | Stateless | Decodes standard/URL-safe base64 to UTF-8 or hex | `_decode_base64.py` |
| `decode_url` | Stateless | URL-decodes percent-encoded strings | `_decode_url.py` |

**Sources:** [cli/helpers/llm/tools/__init__.py:27-36](), [cli/helpers/llm/tools/_query_traces.py:79-98]()

---

### Data Injection via ToolDeps

Stateful tools receive a `RunContext[ToolDeps]` argument. `ToolDeps` acts as the data provider, injecting the loaded `CaptureBundle` data into the LLM conversation environment.

#### Bridge: LLM Tool Execution Flow
This diagram shows how the `ToolDeps` class connects the "Natural Language Space" (LLM tool calls) to the "Code Entity Space" (Capture Bundle models).

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLM Agent"]
        TC["Tool Call (e.g., query_traces)"]
    end

    subgraph "Code Entity Space"
        TD["ToolDeps (cli/helpers/llm/tools/_deps.py)"]
        CB["CaptureBundle (cli/formats/capture_bundle.py)"]
        TI["trace_index: dict[str, Trace]"]
        CI["context_index: dict[str, Context]"]
        
        LLM -- "generates" --> TC
        TC -- "calls" --> EXEC["execute() function"]
        EXEC -- "accesses" --> TD
        TD -- "wraps" --> CB
        CB -- "provides" --> TI
        CB -- "provides" --> CI
    end
```
**Sources:** [cli/helpers/llm/tools/__init__.py:4-5](), [cli/helpers/llm/tools/_deps.py:1-20](), [cli/helpers/llm/tools/_inspect_context.py:49-58]()

---

### Core Investigation Tools

#### query_traces (The jq Engine)
The `query_traces` tool is the primary discovery mechanism. It compiles and runs a `jq` expression against an array of trace records. To prevent token overflow, it enforces a `_QUERY_TRACES_MAX_OUTPUT` limit (8000 characters).

Each trace record provided to `jq` contains:
- `id`, `method`, `url`, `path`, `status` [cli/helpers/llm/tools/_query_traces.py:24-28]()
- `request_headers` and `response_headers` (sanitized) [cli/helpers/llm/tools/_query_traces.py:29-34]()
- `request_body` and `response_body` (parsed JSON or truncated text) [cli/helpers/llm/tools/_query_traces.py:38-47]()

#### Bridge: Trace Investigation Mapping
This diagram associates investigation tool functions with the specific parts of the `Trace` entity they extract.

```mermaid
graph LR
    subgraph "Investigation Tools"
        IQ["inspect_request()"]
        IT["inspect_trace()"]
        IS["infer_request_schema()"]
    end

    subgraph "Trace Entity (cli/commands/capture/types.py)"
        T["Trace Object"]
        TM["meta: TraceMeta"]
        RQB["request_body: bytes"]
        RSB["response_body: bytes"]
    end

    IQ -- "Extracts Meta + RQB" --> T
    IT -- "Extracts Meta + RQB + RSB" --> T
    IS -- "Iterates RQB samples" --> T
    TM -- "Contains" --> URL["URL/Method/Headers"]
```
**Sources:** [cli/helpers/llm/tools/_inspect_request.py:1-20](), [cli/helpers/llm/tools/_inspect_trace.py:1-20](), [cli/helpers/llm/tools/_infer_request_schema.py:16-35]()

#### inspect_context
This tool provides the LLM with the "User Intent" behind the traffic. It returns the action performed (e.g., `click`), the element involved (selector, text), and rich page content including headings, forms, and tables active at the time of the event.
**Sources:** [cli/helpers/llm/tools/_inspect_context.py:20-46]()

---

### Utility and Decoding Tools

The stateless tools allow the LLM to handle obfuscated or encoded data often found in modern web applications.

| Function | Logic | Error Handling |
| :--- | :--- | :--- |
| `decode_base64` | Attempts `urlsafe_b64decode` then standard `b64decode`. | Returns `<binary: hex>` if not UTF-8. [cli/helpers/llm/tools/_decode_base64.py:9-34]() |
| `decode_jwt` | Splits by `.` and decodes first two segments. | Returns JSON if valid, otherwise raw string. [cli/helpers/llm/tools/_decode_jwt.py:12-35]() |
| `decode_url` | Uses `urllib.parse.unquote`. | Returns original string if no encoding. [cli/helpers/llm/tools/_decode_url.py:8-14]() |

---

### Implementation Details

#### Header Sanitization
To reduce noise and token usage, all investigation tools pass headers through `sanitize_headers`. This removes HTTP/2 pseudo-headers (e.g., `:authority`) and browser fingerprinting headers (e.g., `sec-ch-ua`).
**Sources:** [cli/helpers/http.py:41-43](), [cli/helpers/llm/tools/_query_traces.py:29-34]()

#### Debug Logging
When the `--debug` flag is active, the `DebugSession` class records every tool call and its result into a timestamped file in the `debug/` directory.
- `record_tools`: Logs the available toolset. [cli/helpers/llm/_debug.py:64-69]()
- `record_messages`: Captures `ToolCallPart` and `ToolReturnPart` from the PydanticAI interaction. [cli/helpers/llm/_debug.py:71-103]()

**Sources:** [cli/helpers/llm/_debug.py:53-63](), [cli/helpers/llm/_debug.py:104-133]()

---

# Page: Debug Logging and Cost Tracking

# Debug Logging and Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/helpers/llm/_cost.py](cli/helpers/llm/_cost.py)
- [cli/helpers/llm/_debug.py](cli/helpers/llm/_debug.py)
- [cli/helpers/llm/tools/__init__.py](cli/helpers/llm/tools/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)

</details>



The Spectral LLM integration layer includes a robust subsystem for auditing model interactions and monitoring operational costs. This system captures every turn of a conversation—including system prompts, tool calls, and raw responses—into timestamped session files while simultaneously tracking token consumption and estimating financial costs based on provider-specific pricing.

## Debug Session System

Debug logging is managed by the `DebugSession` class and initialized via `init_debug`. When enabled, the system creates a hierarchical directory structure under `debug/` using ISO 8601 timestamps to isolate different execution runs [cli/helpers/llm/_debug.py:36-44]().

### Data Flow: Conversation to Disk

The `DebugSession` acts as an accumulator for a single LLM interaction (one or more turns). It hooks into the `PydanticAI` message stream to record the lifecycle of a request [cli/helpers/llm/_debug.py:53-55]().

1.  **Initialization**: `init_debug` sets the global `_debug_dir` [cli/helpers/llm/_debug.py:36-44]().
2.  **Session Creation**: A `DebugSession` is instantiated with a `call_name` (e.g., "analyze_auth"), creating a specific log file [cli/helpers/llm/_debug.py:56-62]().
3.  **Tool Recording**: Available tools and their descriptions are logged at the start of the file [cli/helpers/llm/_debug.py:64-69]().
4.  **Message Recording**: As the `Conversation` progresses, `record_messages` processes new `ModelRequest` and `ModelResponse` objects [cli/helpers/llm/_debug.py:71-133]().

### Debug Session Logic
Title: Debug Logging Logic Flow
```mermaid
graph TD
    subgraph "Initialization Space"
        A["init_debug(debug=True)"] --> B["Create timestamped dir"]
        B --> C["Set _debug_dir Path"]
    end

    subgraph "Code Entity Space"
        D["DebugSession(call_name)"] --> E["_path = _debug_dir / filename"]
        F["record_tools(tools)"] --> G["_append('=== TOOLS ===')"]
        H["record_messages(messages)"] --> I{"Message Type?"}
        I -- "ModelRequest" --> J["Log SYSTEM or PROMPT"]
        I -- "ModelResponse" --> K["Log ASSISTANT TEXT or TOOL call"]
        J --> L["_append() to file"]
        K --> L
    end
```
Sources: [cli/helpers/llm/_debug.py:36-133](), [tests/helpers/test_llm.py:112-129]()

## Usage Tracking and Cost Estimation

Spectral tracks token usage across four dimensions: input, output, cache reads, and cache creations [cli/helpers/llm/_cost.py:9-13](). This tracking is performed by `record_usage`, which is typically called after every LLM interaction.

### Cost Calculation Logic

The system estimates USD costs using model-specific rates defined in the `Config` object [cli/helpers/llm/_cost.py:75-94](). The `_estimate_cost` function applies the following logic:

| Component | Calculation | Source |
| :--- | :--- | :--- |
| **Input** | `tokens * input_price_per_m / 1M` | [cli/helpers/llm/_cost.py:90]() |
| **Output** | `tokens * output_price_per_m / 1M` | [cli/helpers/llm/_cost.py:93]() |
| **Cache Read** | `tokens * input_price_per_m * 0.1 / 1M` | [cli/helpers/llm/_cost.py:91]() |
| **Cache Write** | `tokens * input_price_per_m * 1.25 / 1M` | [cli/helpers/llm/_cost.py:92]() |

### Key Functions and Variables

*   **`_total_cost`**: A global float accumulating the estimated USD cost of all calls in the current process [cli/helpers/llm/_cost.py:13]().
*   **`record_usage(usage, label)`**: Extracts token counts from `RunUsage` objects, updates globals, and prints a dimmed summary line to the console [cli/helpers/llm/_cost.py:16-50]().
*   **`print_usage_summary()`**: Outputs a final aggregate summary of tokens and estimated cost [cli/helpers/llm/_cost.py:64-72]().
*   **`reset_usage()`**: Clears all counters, primarily used between test cases [cli/helpers/llm/_cost.py:53-61]().

Sources: [cli/helpers/llm/_cost.py:1-95](), [tests/conftest.py:15-25]()

## Implementation Detail: Message Parsing

The `DebugSession.record_messages` function maps PydanticAI message types to human-readable sections in the log file. It uses `reformat_json_lines` to ensure that JSON payloads within prompts or tool arguments are pretty-printed for readability [cli/helpers/llm/_debug.py:94-133]().

### Message Mapping Table

| PydanticAI Part | Log Header | Content |
| :--- | :--- | :--- |
| `SystemPromptPart` | `=== SYSTEM ===` | The system instructions [cli/helpers/llm/_debug.py:91-92]() |
| `UserPromptPart` | `=== PROMPT ===` | The user's query [cli/helpers/llm/_debug.py:93-95]() |
| `ToolReturnPart` | `=== RESULT: {tool} ===` | The output of a tool execution [cli/helpers/llm/_debug.py:96-102]() |
| `ToolCallPart` | `=== TOOL: {tool} ===` | The arguments sent to the tool [cli/helpers/llm/_debug.py:118-124]() |
| `TextPart` | `=== ASSISTANT TEXT ===` | Conversational filler from the model [cli/helpers/llm/_debug.py:109-110]() |
| `final_result` (Tool) | `=== RESPONSE ===` | The final structured JSON output [cli/helpers/llm/_debug.py:113-116]() |

Title: Debug Log Entity Relationship
```mermaid
erDiagram
    CONVERSATION ||--o{ DEBUG_SESSION : "creates"
    DEBUG_SESSION ||--o{ LOG_FILE : "appends_to"
    DEBUG_SESSION {
        string call_name
        Path _path
        dict _call_args
    }
    LOG_FILE {
        text system_prompt
        text user_prompt
        text tool_calls
        text tool_results
    }
    USAGE_TRACKER ||--o{ CONVERSATION : "monitors"
    USAGE_TRACKER {
        int total_input
        int total_output
        float total_cost
    }
```
Sources: [cli/helpers/llm/_debug.py:53-139](), [cli/helpers/llm/_cost.py:9-13]()

## Integration with CLI and Testing

The debug and cost systems are integrated into the global CLI lifecycle:
1.  **Global Reset**: In the test suite, `reset_llm_globals` ensures that token counts and debug directories are cleared before and after every test [tests/conftest.py:15-25]().
2.  **Console Output**: `record_usage` uses the `console` helper to print live updates, while `print_usage_summary` is typically called at the end of a command (like `spectral auth analyze`) to show total resource consumption [cli/helpers/llm/_cost.py:38-50]().
3.  **JSON Formatting**: The system uses `cli.helpers.json.reformat_json_lines` to ensure that logs remain grep-friendly while being readable [cli/helpers/llm/_debug.py:11]().

Sources: [tests/conftest.py:10-25](), [cli/helpers/llm/_debug.py:11](), [tests/helpers/test_llm.py:131-143]()

---

# Page: Storage and Data Formats

# Storage and Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/loader.py](cli/commands/capture/loader.py)
- [cli/commands/mcp/__init__.py](cli/commands/mcp/__init__.py)
- [cli/formats/app_meta.py](cli/formats/app_meta.py)
- [cli/helpers/storage.py](cli/helpers/storage.py)
- [cli/prompts/detect-base-urls.j2](cli/prompts/detect-base-urls.j2)
- [tests/helpers/test_storage.py](tests/helpers/test_storage.py)

</details>



Spectral employs a managed storage system to organize captured traffic, analysis results, and application metadata. All data persisted to disk is structured using **Pydantic** models, ensuring type safety and schema validation across the CLI, analysis pipelines, and the MCP server.

The storage system is designed around the concept of "Apps"—logical groupings of captures and tools associated with a specific web or mobile application.

## Managed Storage Overview

By default, Spectral stores all data in a platform-specific local directory, typically `~/.local/share/spectral/`. This location can be overridden by setting the `SPECTRAL_HOME` environment variable [cli/helpers/storage.py:82-87]().

The storage hierarchy organizes data by app name, using a filesystem-safe slugification process [cli/helpers/storage.py:96-104](). Each app directory contains its metadata, a collection of capture bundles, and generated MCP tools.

### Storage Hierarchy Diagram
This diagram maps the logical storage components to the helper functions and regex patterns that manage them in `cli/helpers/storage.py`.

```mermaid
graph TD
    subgraph "Filesystem Space (~/.local/share/spectral/)"
        ROOT["store_root()"]
        APPS_DIR["apps/"]
        APP_NAME["&lt;app-slug&gt;/"]
        META_FILE["app.json"]
        CAPS_DIR["captures/"]
        BUNDLE_DIR["&lt;timestamp&gt;_&lt;source&gt;_&lt;id&gt;/"]
        TOOLS_DIR["tools/"]
    end

    subgraph "Code Entity Space (cli/helpers/storage.py)"
        RE["APP_NAME_RE"]
        VAL["validate_app_name()"]
        ENSURE["ensure_app()"]
        LIST["list_apps()"]
        META_MODEL["AppMeta (app_meta.py)"]
    end

    ROOT --> APPS_DIR
    APPS_DIR --> APP_NAME
    APP_NAME --> META_FILE
    APP_NAME --> CAPS_DIR
    APP_NAME --> TOOLS_DIR
    CAPS_DIR --> BUNDLE_DIR

    VAL -. "validates" .-> APP_NAME
    RE -. "used by" .-> VAL
    ENSURE -. "creates" .-> APP_NAME
    LIST -. "reads" .-> META_FILE
    META_MODEL -. "deserializes" .-> META_FILE
```
Sources: [cli/helpers/storage.py:3-16](), [cli/helpers/storage.py:36-44](), [cli/helpers/storage.py:82-94](), [cli/formats/app_meta.py:10-17]()

For a detailed breakdown of the directory structure and the utility functions for managing it, see [Managed Storage Layout](#7.1).

---

## Data Models and Formats

Spectral uses Pydantic models to define the structure of every file on disk. These models are shared across the capture, analysis, and server subsystems to maintain data integrity.

### Core Model Relationships
This diagram shows how the primary Pydantic models relate to one another within the system.

```mermaid
erDiagram
    AppMeta ||--o{ CaptureManifest : "tracks"
    CaptureBundle ||--|| CaptureManifest : "identified by"
    CaptureBundle ||--o{ Trace : "contains"
    CaptureBundle ||--o{ WsConnection : "contains"
    CaptureBundle ||--o{ Context : "contains"
    CaptureBundle ||--|| Timeline : "sequences"
    Trace ||--|| TraceMeta : "metadata"
    ToolDefinition ||--o{ ToolRequest : "contains"
    ToolDefinition ||--o{ TokenState : "requires auth"
```
Sources: [cli/commands/capture/types.py:10-15](), [cli/formats/capture_bundle.py:16-23](), [cli/formats/mcp_tool.py:19-19]()

### Primary Formats

| Format | Model / Class | File(s) | Description |
| :--- | :--- | :--- | :--- |
| **App Metadata** | `AppMeta` | `app.json` | Stores app names, detected base URLs, and catalog source info. [cli/formats/app_meta.py:10-17]() |
| **Capture Bundle** | `CaptureBundle` | `manifest.json`, `traces/`, `ws/`, `contexts/` | A complete set of captured traffic and UI context. Can be a ZIP or a flat directory. [cli/commands/capture/loader.py:178-204]() |
| **MCP Tools** | `ToolDefinition` | `tools/*.json` | The output of the analysis pipeline; defines how the MCP server executes requests. [cli/formats/mcp_tool.py:19-19]() |
| **Auth State** | `TokenState` | `token.json` | Persists credentials and session cookies for authenticated tool execution. [cli/formats/mcp_tool.py:19-19]() |
| **Config** | `Config` | `config.json` | Global Spectral settings, including LLM provider preferences. [cli/formats/config.py:33-33]() |

For a full reference of all Pydantic fields and their roles, see [Data Model Reference](#7.2).

---

## Bundle I/O and Persistence

Spectral supports two primary modes for handling capture data:
1.  **ZIP Bundles**: Used for importing/exporting captures, particularly from the Chrome Extension [cli/commands/capture/loader.py:26-30]().
2.  **Flat Directories**: Used within the managed storage `apps/<name>/captures/` directory for efficient lazy-loading and inspection [cli/commands/capture/loader.py:178-181]().

The `CaptureBundle` model is the unified in-memory representation, while `load_bundle_dir` and `write_bundle_dir` handle the transition to and from the filesystem [tests/helpers/test_storage.py:51-63]().

### Data Preservation
The storage system ensures that binary bodies (e.g., images, encrypted payloads) are preserved exactly as captured using separate `.bin` files referenced by the JSON metadata [tests/helpers/test_storage.py:107-129]().

Sources: [cli/commands/capture/loader.py:1-23](), [cli/helpers/storage.py:154-187](), [tests/helpers/test_storage.py:1-44]()

---

# Page: Managed Storage Layout

# Managed Storage Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/loader.py](cli/commands/capture/loader.py)
- [cli/commands/mcp/__init__.py](cli/commands/mcp/__init__.py)
- [cli/formats/app_meta.py](cli/formats/app_meta.py)
- [cli/helpers/storage.py](cli/helpers/storage.py)
- [cli/prompts/detect-base-urls.j2](cli/prompts/detect-base-urls.j2)
- [tests/helpers/test_storage.py](tests/helpers/test_storage.py)

</details>



Spectral uses a managed filesystem structure to store captured traffic, generated MCP tools, and application metadata. This centralized storage allows the CLI to manage multiple applications, track their history, and provide a seamless "lazy-loading" experience for the MCP server.

## Directory Structure

By default, Spectral stores all data in the user's local share directory. This location can be overridden using the `SPECTRAL_HOME` environment variable [cli/helpers/storage.py:84-87]().

The internal layout follows a strict hierarchy:

```text
~/.local/share/spectral/          # store_root()
├── config.json                   # Global configuration (Config)
├── apps/                         # Managed applications
│   └── <app-name>/               # app_dir(name)
│       ├── app.json              # AppMeta (created/updated timestamps, base URLs)
│       ├── tools.json            # List of ToolDefinition (generated tools)
│       ├── token.json            # TokenState (stored auth tokens)
│       ├── auth_acquire.py       # Generated authentication script
│       └── captures/             # Raw traffic bundles
│           └── <dirname>/        # Individual capture session
│               ├── manifest.json # CaptureManifest
│               ├── timeline.json # Event sequence
│               ├── traces/       # HTTP request/response pairs
│               ├── ws/           # WebSocket messages
│               └── contexts/     # UI/Browser metadata
```

### Path Resolution Logic
The system uses several helper functions in `cli/helpers/storage.py` to resolve these paths:
*   **`store_root()`**: Returns the base path, checking `SPECTRAL_HOME` first [cli/helpers/storage.py:82-87]().
*   **`app_dir(name)`**: Resolves the specific directory for an application after validating the name [cli/helpers/storage.py:90-93]().
*   **`capture_dirname(manifest)`**: Generates a standardized directory name for a capture session using the format `{timestamp}_{source}_{id-prefix}` [cli/helpers/storage.py:107-123]().

**Sources:** [cli/helpers/storage.py:1-16](), [cli/helpers/storage.py:82-93](), [cli/helpers/storage.py:107-123]()

---

## Application Naming and Validation

Spectral enforces strict naming conventions for applications to ensure filesystem safety and compatibility with the Community Catalog.

### `APP_NAME_RE` and `validate_app_name`
Application names must match the regex `^[a-z0-9]+(-[a-z0-9]+)*$` [cli/helpers/storage.py:36]().
*   **Local Apps**: Must be lowercase alphanumeric with single hyphens (e.g., `my-app`).
*   **Catalog Apps**: Use a double-underscore separator: `owner__app-name`. Both segments must follow the local naming rule [cli/helpers/storage.py:50-57]().

The `validate_app_name` function also includes a safety check to prevent path traversal attacks by ensuring the resolved path remains within the `apps/` directory [cli/helpers/storage.py:66-70]().

**Sources:** [cli/helpers/storage.py:36-72]()

---

## Capture Management

Spectral transitions traffic from transient capture states (like ZIP files or memory) into the managed storage as "flat" directory structures.

### Data Flow: Capture to Storage
The following diagram illustrates how a `CaptureBundle` is moved into the managed layout.

**Capture Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Input Sources"
        A["ZIP File"] -- "load_bundle()" --> C["CaptureBundle (Memory)"]
        B["Proxy Stream"] -- "merge_bundles()" --> C
    end

    subgraph "Storage Logic"
        C -- "store_capture()" --> D{"Duplicate Check"}
        D -- "New ID" --> E["ensure_app()"]
        E --> F["write_bundle_dir()"]
    end

    subgraph "Filesystem (~/.local/share/spectral/)"
        F --> G["apps/<name>/captures/<timestamp>_.../"]
        G --> H["manifest.json"]
        G --> I["traces/*.json"]
        G --> J["timeline.json"]
    end

    D -- "ID Exists" --> K["DuplicateCaptureError"]
```
**Sources:** [cli/helpers/storage.py:154-187](), [cli/commands/capture/loader.py:178-204](), [cli/helpers/storage.py:73-80]()

### Key Functions
*   **`import_capture(zip_path, app_name)`**: High-level utility to ingest a ZIP bundle (usually from the Chrome Extension) into the managed app directory [cli/helpers/storage.py:154-160]().
*   **`store_capture(bundle, app_name)`**: Validates that the `capture_id` does not already exist for that app before calling `write_bundle_dir` [cli/helpers/storage.py:163-187]().
*   **`DuplicateCaptureError`**: Raised if a user attempts to import the same capture session twice [cli/helpers/storage.py:73-80]().

---

## Tool and Metadata Persistence

Once analysis is complete, the resulting `ToolDefinition` objects and app metadata are persisted to JSON files.

### Implementation Details
*   **`write_tools(app_name, tools)`**: Serializes a list of tools to `apps/<app-name>/tools.json` [cli/helpers/storage.py:270-274]().
*   **`list_apps()`**: Scans the `apps/` directory and returns a list of `AppMeta` objects by reading every `app.json` file [cli/helpers/storage.py:190-200]().
*   **`ensure_app(name)`**: An idempotent function that creates the directory structure and an initial `app.json` if they do not exist, updating the `updated_at` timestamp [cli/helpers/storage.py:126-151]().

**Storage Entity Mapping**
| File | Pydantic Model | Code Reference |
| :--- | :--- | :--- |
| `app.json` | `AppMeta` | [cli/formats/app_meta.py:10-17]() |
| `tools.json` | `list[ToolDefinition]` | [cli/formats/mcp_tool.py:34]() |
| `token.json` | `TokenState` | [cli/formats/mcp_tool.py:19]() |
| `manifest.json`| `CaptureManifest` | [cli/formats/capture_bundle.py:16-31]() |

**Sources:** [cli/helpers/storage.py:126-151](), [cli/helpers/storage.py:190-200](), [cli/helpers/storage.py:270-274]()

---

## Code Entity Association

The following diagram bridges the gap between the filesystem layout and the Python functions responsible for managing them.

**Storage Manager Entity Map**
```mermaid
graph LR
    subgraph "CLI Helpers (cli/helpers/storage.py)"
        SR["store_root()"]
        AD["app_dir(name)"]
        LC["list_captures()"]
        WT["write_tools()"]
        EA["ensure_app()"]
    end

    subgraph "Filesystem Entities"
        ROOT["SPECTRAL_HOME"]
        APP_JSON["app.json"]
        TOOLS_JSON["tools.json"]
        CAP_DIR["captures/"]
    end

    SR -.-> ROOT
    AD -.-> ROOT
    EA -.-> APP_JSON
    WT -.-> TOOLS_JSON
    LC -.-> CAP_DIR
    
    subgraph "Models (cli/formats/)"
        AM["AppMeta"]
        TD["ToolDefinition"]
    end

    APP_JSON -- "validates as" --> AM
    TOOLS_JSON -- "contains" --> TD
```
**Sources:** [cli/helpers/storage.py:82-93](), [cli/helpers/storage.py:126-151](), [cli/helpers/storage.py:203-210](), [cli/helpers/storage.py:270-274]()

---

# Page: Data Model Reference

# Data Model Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/capture/_mitmproxy.py](cli/commands/capture/_mitmproxy.py)
- [cli/commands/capture/_wireguard.py](cli/commands/capture/_wireguard.py)
- [cli/commands/capture/discover.py](cli/commands/capture/discover.py)
- [cli/commands/config.py](cli/commands/config.py)
- [cli/formats/capture_bundle.py](cli/formats/capture_bundle.py)
- [cli/formats/catalog.py](cli/formats/catalog.py)
- [cli/formats/config.py](cli/formats/config.py)
- [cli/formats/mcp_tool.py](cli/formats/mcp_tool.py)
- [cli/helpers/llm/__init__.py](cli/helpers/llm/__init__.py)
- [tests/formats/test_mcp_tool.py](tests/formats/test_mcp_tool.py)
- [tests/helpers/test_prompt.py](tests/helpers/test_prompt.py)

</details>



This page provides a technical reference for the Pydantic data models used across Spectral. These models define the structure of captured traffic, generated MCP tools, authentication states, and system configurations.

## Overview of Core Model Groups

Spectral's data architecture is divided into four primary domains:
1.  **Capture Bundle**: Models representing the raw and processed data from traffic interception.
2.  **MCP Tooling**: Models for tool definitions and the request templates used by the MCP server.
3.  **Authentication**: Models for persisting session tokens and headers.
4.  **System & Metadata**: Models for application metadata and global configuration.

### Data Flow and Entity Mapping

The following diagram maps the relationship between the Natural Language concepts (e.g., "A captured request") and the internal Code Entities.

**Diagram: Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Captured HTTP Flow"]
        B["Business Capability"]
        C["User Session"]
        D["System Config"]
    end

    subgraph "Code Entity Space (Pydantic Models)"
        A1["TraceMeta"]
        A2["CaptureManifest"]
        B1["ToolDefinition"]
        B2["ToolRequest"]
        C1["TokenState"]
        D1["Config"]
    end

    A -- "captured as" --> A1
    A -- "summarized in" --> A2
    B -- "modeled as" --> B1
    B1 -- "contains" --> B2
    C -- "persisted in" --> C1
    D -- "stored in" --> D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
Sources: [cli/formats/capture_bundle.py:1-159](), [cli/formats/mcp_tool.py:1-86](), [cli/formats/config.py:1-21]()

---

## MCP Tool Models

These models define the tools exposed to AI agents via the Model Context Protocol (MCP).

### ToolDefinition
The `ToolDefinition` represents a business capability discovered during analysis. It includes a JSON Schema for parameters and a template for the resulting HTTP request. [cli/formats/mcp_tool.py:22-30]()

*   **Validation**: The model uses a `model_validator` (mode="after") named `validate_param_refs` to ensure that every variable in the `ToolRequest` (e.g., `{user_id}` or `$param`) corresponds to a property defined in the `parameters` JSON schema. [cli/formats/mcp_tool.py:32-59]()
*   **Parameter Collection**: The private method `_collect_param_refs` recursively scans the request body and query dictionaries to find all occurrences of the `$param` marker. [cli/formats/mcp_tool.py:61-75]()

### ToolRequest
Defines the HTTP template used to execute a tool. [cli/formats/mcp_tool.py:11-19]()
*   `method`: HTTP verb (GET, POST, etc.).
*   `url`: The target endpoint. Supports `{param}` syntax for path interpolation.
*   `query`: A dictionary where values can be static or dynamic via `{"$param": "name"}`.
*   `body`: The JSON payload template.

### TokenState
Persists the results of an authentication acquisition. [cli/formats/mcp_tool.py:78-86]()
*   Stored as `token.json` within an app's directory.
*   Contains `headers` (e.g., Authorization) and `body_params` to be injected into requests at runtime.

Sources: [cli/formats/mcp_tool.py:11-86]()

---

## Capture Bundle Models

These models define the structure of the `.zip` bundles generated during traffic capture.

### Trace and Metadata
When traffic is captured via `mitmproxy`, it is converted into `Trace` objects.

**Diagram: Capture Conversion Logic**
```mermaid
graph LR
    subgraph "mitmproxy Internals"
        F["HTTPFlow"]
    end

    subgraph "Spectral Data Model"
        T["TraceMeta"]
        R1["RequestMeta"]
        R2["ResponseMeta"]
        TI["TimingInfo"]
    end

    F -- "flow_to_trace()" --> T
    T -- "has" --> R1
    T -- "has" --> R2
    T -- "has" --> TI
```
Sources: [cli/commands/capture/_mitmproxy.py:35-79]()

| Model | Purpose | Key Fields |
| :--- | :--- | :--- |
| `CaptureManifest` | Root metadata for a capture session. | `capture_id`, `capture_method`, `stats` |
| `TraceMeta` | Metadata for a single HTTP request/response pair. | `id`, `timestamp`, `request`, `response` |
| `WsConnectionMeta` | Metadata for a WebSocket session. | `id`, `url`, `message_count` |
| `ContextMeta` | UI interaction context (clicks, inputs). | `action`, `element`, `page` |
| `Timeline` | A chronological index of all events. | `events` (list of `TimelineEvent`) |

Sources: [cli/formats/capture_bundle.py:31-159]()

---

## Configuration and Metadata

### Config
The global configuration for Spectral, typically stored in `~/.config/spectral/config.json`. [cli/formats/config.py:14-21]()
*   `provider`: One of `anthropic`, `openai`, `openrouter`, `ollama`, or `test`.
*   `model`: The specific LLM model ID (defaults to `claude-sonnet-4-5-20250929`). [cli/formats/config.py:9-17]()

### AppMeta
Stored in `app.json` for each discovered application. It tracks the application's lifecycle and known base URLs. [cli/formats/app_meta.py:1-25]() (Note: referenced via [tests/formats/test_mcp_tool.py:170-187]())

### Catalog Models
Used for the community tool sharing platform.
*   `CatalogManifest`: Metadata for a collection of tools. [cli/formats/catalog.py:15-21]()
*   `ToolStats`: Tracks execution metrics like `call_count`, `success_count`, and `avg_latency_ms`. [cli/formats/catalog.py:30-46]()

Sources: [cli/formats/config.py:1-21](), [cli/formats/catalog.py:1-46]()

---

## Implementation Details: Parameter Referencing

The `ToolDefinition` model implements a strict contract between the LLM-generated documentation (`parameters`) and the mechanical execution template (`request`).

| Reference Type | Syntax | Usage |
| :--- | :--- | :--- |
| **Path Parameter** | `{param_name}` | Used inside the `url` string. [cli/formats/mcp_tool.py:35]() |
| **Data Parameter** | `{"$param": "param_name"}` | Used inside `query` or `body` objects. [cli/formats/mcp_tool.py:66]() |

During `model_validator` execution, Spectral performs a symmetric check:
1.  **Missing URL Params**: Checks if `{x}` in the URL exists in `properties`. [cli/formats/mcp_tool.py:38-42]()
2.  **Missing $param Refs**: Checks if `$param: x` in body/query exists in `properties`. [cli/formats/mcp_tool.py:48-52]()
3.  **Unused Parameters**: Ensures every property defined in the schema is actually used in the request template to prevent "hallucinated" parameters that have no effect. [cli/formats/mcp_tool.py:54-58]()

Sources: [cli/formats/mcp_tool.py:32-75]()

---

# Page: Community Catalog

# Community Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/catalog/__init__.py](cli/commands/catalog/__init__.py)
- [cli/commands/catalog/install.py](cli/commands/catalog/install.py)
- [cli/commands/catalog/login.py](cli/commands/catalog/login.py)
- [cli/commands/catalog/logout.py](cli/commands/catalog/logout.py)
- [cli/commands/catalog/publish.py](cli/commands/catalog/publish.py)
- [cli/commands/catalog/search.py](cli/commands/catalog/search.py)
- [cli/commands/catalog/types.py](cli/commands/catalog/types.py)
- [cli/commands/extension/manifest.py](cli/commands/extension/manifest.py)
- [cli/helpers/catalog_api.py](cli/helpers/catalog_api.py)
- [cli/helpers/github.py](cli/helpers/github.py)
- [cli/helpers/ui.py](cli/helpers/ui.py)
- [cli/prompts/auth-instructions.j2](cli/prompts/auth-instructions.j2)
- [tests/catalog/test_catalog_api.py](tests/catalog/test_catalog_api.py)
- [tests/catalog/test_commands.py](tests/catalog/test_commands.py)
- [tests/catalog/test_github.py](tests/catalog/test_github.py)
- [tests/catalog/test_models.py](tests/catalog/test_models.py)
- [tests/helpers/test_openrouter.py](tests/helpers/test_openrouter.py)

</details>



The Community Catalog provides a centralized mechanism for Spectral users to share, discover, and install tool collections. It facilitates a collaborative ecosystem where analyzed API definitions and their corresponding authentication scripts can be contributed via a GitHub-backed submission process.

## Catalog Architecture

The catalog operates as a bridge between local Spectral installations and a community repository (`spectral-mcp/spectral-tools`). It utilizes a backend API (`api.getspectral.sh`) to manage submissions and search, while relying on GitHub's infrastructure for authentication and content hosting.

### Data Flow: Discovery and Installation

Discovery involves querying the Catalog API for metadata, while installation pulls the actual tool definitions and Python auth scripts directly from the community repository via the GitHub Contents API.

**Discovery to Local Storage Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Search Query"]
    end

    subgraph "Code Entity Space"
        CMD_Search["cli/commands/catalog/search.py:search"]
        API_Search["cli/helpers/catalog_api.py:search"]
        API_Download["cli/helpers/github.py:download_directory"]
        CMD_Install["cli/commands/catalog/install.py:install"]
        Store_Write["cli/helpers/storage.py:write_tools"]
    end

    User --> CMD_Search
    CMD_Search --> API_Search
    CMD_Install --> API_Download
    API_Download --> CMD_Install
    CMD_Install --> Store_Write
```

**Sources:** [cli/commands/catalog/search.py:12-25](), [cli/commands/catalog/install.py:39-46](), [cli/helpers/github.py:97-108]()

---

## Authentication and GitHub Integration

Spectral uses the **GitHub Device Flow** for catalog authentication. This allows the CLI to obtain a scoped access token without requiring the user to manually paste secrets or handle complex OAuth redirects in a headless environment.

### GitHub Device Flow Implementation
1.  **Initiation**: `start_device_flow` calls GitHub's `login/device/code` endpoint to get a `user_code` and `verification_uri` [cli/helpers/github.py:32-47]().
2.  **User Interaction**: The CLI displays the code and opens the browser using `webbrowser.open` [tests/catalog/test_commands.py:28-34]().
3.  **Polling**: `poll_for_token` repeatedly checks the `login/oauth/access_token` endpoint. It handles `authorization_pending` and `slow_down` (increasing polling interval) until the user approves or the code expires [cli/helpers/github.py:50-80]().
4.  **Persistence**: Upon success, a `CatalogToken` (containing the `access_token` and GitHub `username`) is saved to `~/.local/share/spectral/catalog_token.json` [tests/catalog/test_commands.py:70-74]().

**Sources:** [cli/helpers/github.py:10-80](), [tests/catalog/test_commands.py:27-75]()

---

## Publishing Tools

The publishing process transforms local analyzed apps into Pull Requests on the `spectral-mcp/spectral-tools` repository.

### Publication Workflow
1.  **Validation**: The CLI ensures the app has tools and is not itself a catalog-installed app (detected by the presence of a double underscore `__` in the name) [cli/commands/catalog/publish.py:26-44]().
2.  **Manifest Creation**: A `CatalogManifest` is generated, capturing the display name, description, and the version of Spectral used for analysis [cli/commands/catalog/publish.py:48-52]().
3.  **Submission**: The `api_publish` helper sends the GitHub token, `ToolDefinition` list, and the `auth_acquire.py` script (if present) to the Spectral backend [cli/helpers/catalog_api.py:22-45]().
4.  **Backend Processing**: The backend creates a branch and opens a PR for manual review. The CLI returns the PR URL to the user [cli/commands/catalog/publish.py:74-79]().

**Sources:** [cli/commands/catalog/publish.py:12-85](), [cli/helpers/catalog_api.py:22-56]()

---

## Catalog Data Models

The catalog relies on specific models to manage metadata and installation state.

| Model | Location | Purpose |
| :--- | :--- | :--- |
| `CatalogEntry` | `cli/commands/catalog/types.py` | Represents a search result, including success rates and installation status [cli/commands/catalog/search.py:67-78](). |
| `CatalogManifest` | `cli/formats/catalog.py` | Metadata for a tool collection (display name, description, spectral version) [cli/commands/catalog/publish.py:48-52](). |
| `CatalogSource` | `cli/formats/catalog.py` | Stored in `AppMeta` to track the origin (`username/app_name`) of installed tools [cli/commands/catalog/install.py:77-80](). |
| `CatalogToken` | `cli/formats/catalog.py` | Persistent storage for GitHub OAuth credentials [tests/catalog/test_commands.py:70-74](). |

**Sources:** [cli/commands/catalog/search.py:67-78](), [cli/commands/catalog/publish.py:48-52](), [cli/commands/catalog/install.py:77-80]()

---

## Tool Installation and Namespacing

To prevent name collisions between local apps and community tools, Spectral uses a specific namespacing convention.

### Namespacing Logic
When a collection is installed (e.g., `romain/planity-com`), it is stored locally using a double underscore separator: `romain__planity-com` [cli/commands/catalog/install.py:36-37](). This allows the system to distinguish between:
*   **Local Apps**: `myapp`
*   **Community Apps**: `user__app`

### Installation Procedure
1.  **Download**: `download_directory` fetches all `.json` (tools/manifest) and `.py` (auth) files from the GitHub repository [cli/helpers/github.py:112-121]().
2.  **Hydration**:
    *   `manifest.json` provides the display name [cli/commands/catalog/install.py:74]().
    *   `auth_acquire.py` is written to the app's local directory [cli/commands/catalog/install.py:84-85]().
    *   Individual JSON files are parsed into `ToolDefinition` objects and saved via `write_tools` [cli/commands/catalog/install.py:64-82]().
3.  **Metadata**: The `AppMeta` is updated with a `CatalogSource` to link the local installation back to the community source [cli/commands/catalog/install.py:77-80]().

**Sources:** [cli/commands/catalog/install.py:12-93](), [cli/helpers/github.py:97-121]()

---

## Usage Statistics Reporting

The catalog supports best-effort reporting of tool execution success rates to help the community identify high-quality collections.

**Stats Reporting Architecture**

```mermaid
graph TD
    subgraph "Code Entity Space"
        CMD_Search["cli/commands/catalog/search.py:search"]
        Stats_Helper["cli/commands/catalog/search.py:_send_stats_best_effort"]
        Load_Stats["cli/helpers/storage.py:load_stats"]
        API_Report["cli/helpers/catalog_api.py:report_stats"]
    end

    subgraph "Data Storage"
        Stats_JSON["~/.local/share/spectral/apps/user__app/stats.json"]
    end

    CMD_Search --> Stats_Helper
    Stats_Helper --> Load_Stats
    Load_Stats -- "Read" --> Stats_JSON
    Stats_Helper --> API_Report
```

*   **Anonymization**: A user hash is generated using the truncated SHA256 of `platform.node()` [cli/commands/catalog/search.py:90]().
*   **Filtering**: Only stats for apps containing the `__` namespace (catalog tools) are reported [cli/commands/catalog/search.py:95-97]().
*   **Payload**: Includes `call_count`, `success_count`, and `error_count` per tool [cli/commands/catalog/search.py:105-112]().

**Sources:** [cli/commands/catalog/search.py:81-116](), [cli/helpers/catalog_api.py:70-79]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/cli/test_commands.py](tests/cli/test_commands.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)

</details>



The Spectral test suite is designed to validate the end-to-end pipeline from traffic capture to LLM-driven analysis and MCP tool execution. It utilizes `pytest` along with specialized fixtures and mocking utilities to isolate storage, simulate network traffic, and provide deterministic responses from LLM providers.

## Test Suite Structure

The infrastructure is organized into unit and integration tests that mirror the core library structure. Tests are primarily located in the `tests/` directory, with subdirectories covering CLI commands, helper utilities, and specific subsystems like schema inference.

### Core Testing Components

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **Fixtures** | Provides reusable data models (`Trace`, `CaptureBundle`) and environment isolation. | [tests/conftest.py:1-51]() |
| **LLM Mocking** | Uses `FunctionModel` to intercept agent prompts and return predefined JSON/text. | [cli/helpers/llm/providers/testing.py:1-20]() |
| **Storage Isolation** | Uses `monkeypatch` on `SPECTRAL_HOME` to ensure tests don't affect local data. | [tests/cli/test_commands.py:108-110]() |
| **CLI Runner** | Uses `click.testing.CliRunner` to execute commands in a controlled environment. | [tests/cli/test_commands.py:113-119]() |

Sources: [tests/conftest.py:1-51](), [tests/cli/test_commands.py:100-120](), [cli/helpers/llm/providers/testing.py:1-20]()

## Testing Patterns and Fixtures

Spectral relies on a set of factory functions in `conftest.py` to generate complex data structures with minimal boilerplate. These helpers allow tests to focus on specific fields while maintaining valid `Pydantic` models for the rest of the object.

*   **`make_trace`**: Constructs a `Trace` object including `TraceMeta`, request/response bodies, and headers [tests/conftest.py:72-115]().
*   **`make_context`**: Generates UI interaction metadata (`Context`) used for testing the correlator [tests/conftest.py:117-135]().
*   **`sample_bundle`**: A fixture that assembles traces and contexts into a complete `CaptureBundle` [tests/conftest.py:255-266]().

For details on factory usage and mocking LLM responses via `set_test_model`, see **[Test Fixtures and Patterns](#9.1)**.

Sources: [tests/conftest.py:72-135](), [tests/conftest.py:255-266]()

## LLM-in-the-Loop Testing

Since much of Spectral's logic is "LLM-first," the testing infrastructure provides a `FunctionModel` to simulate AI behavior. This allows developers to test analysis pipelines (like OpenAPI generation) by matching prompt substrings and returning the expected JSON schema or grouping logic.

### LLM Mocking Data Flow

This diagram illustrates how a test case replaces the real LLM provider with a `FunctionModel` to validate the `Analyze` pipeline.

```mermaid
graph TD
    subgraph "Test Space"
        A["test_analyze_basic"] -- "1. set_test_model()" --> B["FunctionModel (mock)"]
        A -- "2. runner.invoke()" --> C["cli.openapi.analyze"]
    end

    subgraph "Code Entity Space"
        C -- "3. ask_json()" --> D["cli.helpers.llm.Conversation"]
        D -- "4. call" --> B
        B -- "5. returns groups_response" --> D
        D -- "6. parse to Pydantic" --> C
    end
    
    B -- "matches 'Group these observed URLs'" --> E["groups_response"]
    B -- "matches 'single API endpoint'" --> F["enrich_response"]
```

Sources: [tests/cli/test_commands.py:38-98](), [tests/helpers/test_llm.py:56-62]()

## Key Test Modules

The test suite is divided into functional areas that validate specific logic:

1.  **CLI Commands**: Tests in `tests/cli/test_commands.py` verify the `capture`, `analyze`, and `show` commands using `CliRunner` [tests/cli/test_commands.py:1-216]().
2.  **Schema Inference**: `tests/helpers/test_schemas.py` validates the `infer_schema` logic, ensuring it correctly handles nested objects, arrays of scalars, and date-time format detection [tests/helpers/test_schemas.py:1-171]().
3.  **LLM Helpers**: `tests/helpers/test_llm.py` covers the `Conversation` class, debug logging, and cost tracking [tests/helpers/test_llm.py:42-143]().

### Schema Inference Logic Flow

This diagram maps the natural language concept of "Schema Inference" to the internal functions that process captured traces.

```mermaid
graph LR
    subgraph "Natural Language Space"
        T["Captured Traces"]
        S["JSON Schema"]
    end

    subgraph "Code Entity Space"
        T --> F1["infer_path_schema"]
        T --> F2["infer_query_schema"]
        T --> F3["infer_schema"]
        
        F1 --> RES["Schema Object"]
        F2 --> RES
        F3 --> RES
        RES --> S
    end
```

For a deep dive into specific test modules for the proxy and MCP server, see **[Key Test Modules](#9.2)**.

Sources: [tests/helpers/test_schemas.py:1-171](), [tests/cli/test_commands.py:100-151]()

---

# Page: Test Fixtures and Patterns

# Test Fixtures and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/mcp/__init__.py](cli/commands/mcp/__init__.py)
- [cli/helpers/storage.py](cli/helpers/storage.py)
- [tests/cli/test_commands.py](tests/cli/test_commands.py)
- [tests/commands/__init__.py](tests/commands/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)
- [tests/helpers/test_storage.py](tests/helpers/test_storage.py)

</details>



The Spectral test suite utilizes a centralized configuration in `tests/conftest.py` to provide consistent, isolated environments for testing CLI commands, storage operations, and LLM-driven analysis. The infrastructure focuses on three main pillars: factory helpers for complex data models, mocking utilities for LLM responses via `FunctionModel`, and strict storage isolation using environment overrides.

## Data Factory Helpers

To minimize boilerplate when creating test data, `tests/conftest.py` provides factory functions for the primary Pydantic models used in the capture and analysis pipelines.

### Trace and Bundle Factories
The `make_trace` function is the primary utility for generating `Trace` objects with associated metadata and binary bodies. It handles the automatic generation of `TraceMeta` and links body content to virtual file paths.

| Function | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `make_trace` | Creates a full `Trace` object | `trace_id`, `method`, `url`, `status`, `request_body`, `response_body` |
| `make_context` | Creates a UI `Context` event | `context_id`, `action`, `selector`, `page_url` |
| `make_ws_connection` | Creates a `WsConnection` | `ws_id`, `url`, `messages` |
| `make_ws_message` | Creates a `WsMessage` | `msg_id`, `direction`, `payload` |

**Source:** [tests/conftest.py:72-178]()

### Standard Fixtures
The suite includes pre-defined fixtures that provide realistic datasets for integration tests:
*   `sample_manifest`: A `CaptureManifest` representing a standard 5-second capture [tests/conftest.py:55-69]().
*   `sample_traces`: A list of 4 traces including GET and POST requests with JSON bodies and Authorization headers [tests/conftest.py:181-230]().
*   `sample_bundle`: A complete `CaptureBundle` combining the manifest, traces, and contexts into a single unit [tests/conftest.py:258-270]().

## LLM Mocking with FunctionModel

Spectral relies heavily on `pydantic-ai` for its analysis pipelines. To test these without hitting live LLM providers, the suite uses a `FunctionModel` to intercept prompts and return deterministic responses.

### set_test_model
The utility `set_test_model` (defined in `cli.helpers.llm.providers.testing`) allows tests to inject a custom function that simulates LLM behavior.

**Data Flow: LLM Mocking**
The following diagram illustrates how a test case provides a mock function to the LLM helper system.

"Test Case LLM Injection"
```mermaid
graph TD
    subgraph "Test Space"
        A["test_analyze_basic"] --> B["_setup_openapi_llm()"]
        B --> C["model_fn(messages, info)"]
    end

    subgraph "LLM Integration Layer"
        C -- "injected into" --> D["set_test_model"]
        D --> E["TestProvider"]
        E --> F["Conversation.ask_text()"]
    end

    subgraph "Code Execution"
        F -- "calls" --> C
        C -- "returns ModelResponse" --> F
    end
```
**Sources:** [tests/cli/test_commands.py:75-97](), [cli/helpers/llm/providers/testing.py:1-25]() (implied)

### Pattern: Prompt-Based Dispatching
A common pattern in `tests/cli/test_commands.py` is to inspect the `messages` list within the mock function to determine which part of the analysis pipeline is being executed (e.g., base URL detection vs. endpoint grouping).

```python
def model_fn(messages: list[Any], info: AgentInfo) -> ModelResponse:
    prompt = _extract_user_prompt(messages)
    if "base URL" in prompt:
        text = base_url_response
    elif "Group these observed URLs" in prompt:
        text = groups_response
    # ...
```
**Source:** [tests/cli/test_commands.py:75-85]()

## Storage Isolation and Environment Overrides

To prevent tests from polluting the user's `~/.local/share/spectral` directory, every test that interacts with the filesystem must override the `SPECTRAL_HOME` environment variable.

### The Monkeypatch Pattern
Tests typically use the `tmp_path` fixture and `monkeypatch` to redirect all storage calls to a temporary directory.

```python
def test_list_with_apps(self, sample_bundle, monkeypatch, tmp_path):
    # Redirect storage to tmp_path
    monkeypatch.setenv("SPECTRAL_HOME", str(tmp_path / "store"))
    # Operations now occur in isolated temp dir
    store_capture(sample_bundle, "alfa")
```
**Source:** [tests/cli/test_commands.py:161-167]()

### Storage Entity Mapping
The following diagram bridges the Natural Language concepts of "App" and "Capture" to their specific filesystem entities and storage functions.

"Storage Entity Mapping"
```mermaid
graph LR
    subgraph "Logical Concept"
        App["App"]
        Cap["Capture"]
        Tool["MCP Tool"]
    end

    subgraph "Filesystem Entity"
        AppDir["apps/{name}/app.json"]
        CapDir["apps/{name}/captures/{timestamp}_{id}/"]
        ToolFile["apps/{name}/tools.json"]
    end

    subgraph "Code Entity (cli/helpers/storage.py)"
        App --> AppMeta["AppMeta class"]
        AppMeta -- "persisted by" --> ensure_app["ensure_app()"]
        Cap --> CaptureBundle["CaptureBundle class"]
        CaptureBundle -- "persisted by" --> store_capture["store_capture()"]
        Tool --> ToolDef["ToolDefinition class"]
        ToolDef -- "persisted by" --> write_tools["write_tools()"]
    end

    ensure_app -.-> AppDir
    store_capture -.-> CapDir
    write_tools -.-> ToolFile
```
**Sources:** [cli/helpers/storage.py:1-16](), [cli/helpers/storage.py:126-151](), [cli/helpers/storage.py:163-187]()

## Common Test Patterns

### 1. Global State Reset
The `reset_llm_globals` fixture in `tests/conftest.py` is marked as `autouse=True`. It ensures that every test starts with a clean slate for LLM usage tracking, debug directories, and test models.
**Source:** [tests/conftest.py:15-24]()

### 2. CLI Invocation
Tests for CLI commands use the `click.testing.CliRunner`. This allows for capturing stdout/stderr and verifying exit codes without spawning sub-processes.
**Source:** [tests/cli/test_commands.py:113-121]()

### 3. Schema Inference Verification
Tests in `tests/helpers/test_schemas.py` validate the `infer_schema` logic by passing various JSON samples (nested objects, arrays of scalars, null values) and asserting the structure of the resulting JSON Schema.
**Source:** [tests/helpers/test_schemas.py:15-171]()

### 4. Bundle Roundtrip Tests
The `TestBundleDirRoundtrip` class ensures that writing a `CaptureBundle` to disk as a flat directory and then loading it back results in an identical object, preserving binary bodies and WebSocket message order.
**Source:** [tests/helpers/test_storage.py:51-130]()

| Pattern | Usage Site | Purpose |
| :--- | :--- | :--- |
| **Autouse Reset** | `tests/conftest.py` | Prevent cross-test pollution of LLM usage stats and mocks. |
| **Tmp Storage** | `tests/cli/test_commands.py` | Isolate filesystem side-effects using `tmp_path`. |
| **Mock Prompt Dispatch** | `tests/cli/test_commands.py` | Simulate complex LLM multi-step workflows with `FunctionModel`. |
| **Schema Sampling** | `tests/helpers/test_schemas.py` | Validate edge cases in JSON Schema inference. |

**Sources:** [tests/conftest.py:15-24](), [tests/cli/test_commands.py:101-121](), [tests/helpers/test_schemas.py:15-70](), [tests/helpers/test_storage.py:51-88]()

---

# Page: Key Test Modules

# Key Test Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/android/external_tools/__init__.py](cli/commands/android/external_tools/__init__.py)
- [cli/commands/android/patch.py](cli/commands/android/patch.py)
- [cli/commands/capture/proxy.py](cli/commands/capture/proxy.py)
- [cli/commands/mcp/request.py](cli/commands/mcp/request.py)
- [cli/commands/mcp/server.py](cli/commands/mcp/server.py)
- [cli/helpers/json/_simplification.py](cli/helpers/json/_simplification.py)
- [extension/background/network.js](extension/background/network.js)
- [tests/android/test_adb.py](tests/android/test_adb.py)
- [tests/android/test_cmd.py](tests/android/test_cmd.py)
- [tests/android/test_patch.py](tests/android/test_patch.py)
- [tests/capture/test_proxy.py](tests/capture/test_proxy.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers/test_json.py](tests/helpers/test_json.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)
- [tests/mcp/test_request.py](tests/mcp/test_request.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)

</details>



This page provides a technical deep dive into the core test suites of the Spectral codebase. These tests ensure the reliability of the traffic capture engine, the correctness of the MCP server implementation, and the accuracy of schema inference logic.

## 1. Capture and Proxy Tests (`test_proxy.py`)

The proxy tests validate the conversion of raw `mitmproxy` flows into Spectral's internal `Trace` and `CaptureBundle` formats.

### Implementation Details
The test suite utilizes `unittest.mock.MagicMock` to simulate `mitmproxy.http.HTTPFlow` objects. This allows testing the capture logic without running a live network proxy.

*   **`_make_mock_flow`**: A helper function that constructs a mock flow with configurable methods, URLs, status codes, and headers [tests/capture/test_proxy.py:29-64]().
*   **`TestFlowToTrace`**: Validates the `flow_to_trace` function [cli/commands/capture/_mitmproxy.py:18](), ensuring that timestamps are converted to epoch milliseconds and that request/reponse bodies are correctly associated with their binary file references [tests/capture/test_proxy.py:67-117]().
*   **`TestCaptureAddon`**: Tests the `CaptureAddon` class [cli/commands/capture/proxy.py:94](), which is the primary state-machine during a capture session. It verifies that `OPTIONS` requests and WebSocket flows are filtered out of standard trace collection [tests/capture/test_proxy.py:138-152]().

### Data Flow: mitmproxy to Bundle
The following diagram illustrates how the test suite verifies the transformation of network traffic into persistent storage entities.

**Capture Transformation Logic**
```mermaid
graph TD
    subgraph "mitmproxy Space"
        A["HTTPFlow (Mock)"]
    end

    subgraph "Code Entity Space"
        B["flow_to_trace()"]
        C["CaptureAddon.response()"]
        D["Trace Object"]
        E["CaptureBundle"]
    end

    A -->|Passed to| C
    C -->|Calls| B
    B -->|Returns| D
    D -->|Stored in| E
    E -->|Verified by| F["TestCaptureAddon.test_build_bundles_by_app"]
```
Sources: [tests/capture/test_proxy.py:119-172](), [cli/commands/capture/proxy.py:94-131]()

## 2. MCP Server and Request Construction

These tests cover the lifecycle of a Model Context Protocol (MCP) request, from tool registration to the final HTTP execution.

### Server Internals (`test_server.py`)
Tests in this module verify the `_registry` [cli/commands/mcp/server.py:16]() and the MCP-to-Spectral mapping.
*   **Registry Building**: `test_build_registry` ensures that tools from multiple apps are correctly namespaced (e.g., `app-name_tool-name`) in the global registry [tests/mcp/test_server.py:43-87]().
*   **Argument Coercion**: `_coerce_arguments` [cli/commands/mcp/server.py:101]() is tested to ensure that LLM-provided strings are cast to `integer`, `number`, or `boolean` types as defined by the tool's JSON schema before validation [tests/mcp/test_server.py:217-240]().

### Request Construction (`test_request.py`)
The `build_request` function [cli/commands/mcp/request.py:10]() is the engine that converts an LLM's tool arguments back into a valid HTTP request.
*   **Auth Injection**: Verifies that `auth_headers` and `auth_body_params` are correctly merged into the final request [tests/mcp/test_server.py:143-215]().
*   **Template Resolution**: Ensures that `$param` markers in the `ToolRequest` are replaced by the values provided in the `arguments` dictionary [tests/mcp/test_server.py:112-140]().

**MCP Execution Flow**
```mermaid
sequenceDiagram
    participant LLM as "AI Agent"
    participant MCP as "cli.commands.mcp.server"
    participant REQ as "cli.commands.mcp.request"
    participant HTTP as "requests.request"

    LLM->>MCP: handle_call_tool(name, args)
    MCP->>MCP: _coerce_arguments(args, schema)
    MCP->>REQ: build_request(tool, args, auth)
    REQ-->>MCP: method, url, headers, body
    MCP->>HTTP: Execute Call
    HTTP-->>MCP: Response
    MCP-->>LLM: HTTP Status + Text
```
Sources: [cli/commands/mcp/server.py:41-86](), [cli/commands/mcp/server.py:142-164]()

## 3. Schema Inference Tests (`test_schemas.py`)

The schema inference engine is responsible for generating JSON Schemas from captured traces.

*   **`TestInferSchema`**: Validates the `infer_schema` function [cli/helpers/schema.py:10]().
    *   **Leaf Scalar Examples**: Tests that only leaf nodes (strings, integers) carry the `examples` key, and that these are limited to 5 unique values [tests/helpers/test_schemas.py:16-52]().
    *   **Format Detection**: Verifies that ISO-8601 strings are automatically assigned the `date-time` format [tests/helpers/test_schemas.py:63-70]().
    *   **Null Handling**: Ensures that if a field is `null` in one trace but an `object` in another, the engine correctly infers the `object` type [tests/helpers/test_schemas.py:144-157]().
*   **Path and Query Inference**: `infer_path_schema` and `infer_query_schema` are tested for their ability to extract variable segments from URLs (e.g., `/users/{user_id}`) and map them to schema properties [tests/helpers/test_schemas.py:172-200]().

Sources: [tests/helpers/test_schemas.py:1-171]()

## 4. LLM and JSON Helper Tests

### LLM Helpers (`test_llm.py`)
Tests the `Conversation` class [cli/helpers/llm/__init__.py]() using a `FunctionModel` to mock LLM responses.
*   **`TestConversationAskJson`**: Verifies that `ask_json` correctly parses LLM output into Pydantic models and handles optional fields [tests/helpers/test_llm.py:93-110]().
*   **Debug Logging**: Ensures that when `init_debug` is enabled, the system writes full prompt/response logs to the specified debug directory [tests/helpers/test_llm.py:112-130]().

### JSON Simplification (`test_json.py`)
Tests the logic found in `cli/helpers/json/_simplification.py` which is used to prune large API responses before they are sent to the LLM.
*   **Array Truncation**: Ensures that long arrays are truncated to a representative sample to save tokens.
*   **Depth Limiting**: Verifies that deeply nested JSON structures are collapsed.

Sources: [tests/helpers/test_llm.py:1-143](), [cli/helpers/llm/providers/testing.py:19]()

## 5. Android Support Tests

### ADB and Patching (`test_adb.py`, `test_patch.py`)
These tests verify the interaction with external Android tools.
*   **ADB Wrapper**: Tests `list_packages`, `get_apk_paths`, and `set_proxy` by mocking `subprocess.run` [tests/android/test_adb.py:50-153]().
*   **APK Patching**: The `test_patch.py` suite mocks the `apk-mitm-python` pipeline to verify that Spectral correctly identifies whether to treat a file as a single `.apk` or an `.apks` bundle [tests/android/test_patch.py:19-77]().

Sources: [tests/android/test_adb.py:1-181](), [cli/commands/android/patch.py:18-27]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [install.sh](install.sh)
- [pyrightconfig.json](pyrightconfig.json)

</details>



This section describes the automated infrastructure used to version, build, and distribute the `spectral-mcp` package. The project utilizes GitHub Actions for continuous delivery, leveraging modern Python tooling like `uv` and `semantic-release` to maintain a stable and predictable release cycle.

The process is divided into two primary phases: automated versioning/tagging and the subsequent publication to the Python Package Index (PyPI).

## Release Pipeline Overview

The release process is defined in `.github/workflows/release.yml` and is triggered automatically upon every push to the `main` branch [.github/workflows/release.yml:3-5](). The pipeline uses a two-phase job structure to ensure that artifacts are only built and published after a new version has been successfully determined and tagged.

### Phase 1: Semantic Release
The `release` job is responsible for determining the next version number based on commit messages. It uses `uv run semantic-release` to analyze the repository history, generate a new git tag, and update the changelog [.github/workflows/release.yml:12-30](). This job outputs a `released` boolean and the specific `tag` to be used by the next phase [.github/workflows/release.yml:15-17]().

### Phase 2: Build and Publish
The `publish` job is gated by the success of the `release` job [.github/workflows/release.yml:33-34](). It checks out the code specifically at the newly created tag [.github/workflows/release.yml:41-43](), builds the distribution packages using `uv build` [.github/workflows/release.yml:47](), and uploads them to PyPI using the official `pypa/gh-action-pypi-publish` action [.github/workflows/release.yml:49]().

### Release Pipeline Flow
The following diagram illustrates the dependency flow between GitHub Actions jobs and the external entities they interact with.

**Release Workflow Logic**
```mermaid
graph TD
    subgraph "GitHub Actions (release.yml)"
        A["push to main"] --> B["job: release"]
        B --> C{"New Release?"}
        C -- "Yes" --> D["job: publish"]
        C -- "No" --> E["End"]
        
        subgraph "Job: release"
            B1["uv run semantic-release"]
            B1 --> B2["Generate Git Tag"]
            B2 --> B3["Set Outputs (tag, released)"]
        end

        subgraph "Job: publish"
            D1["uv build"]
            D1 --> D2["pypa/gh-action-pypi-publish"]
        end
    end

    B2 -->|push| GH["GitHub Repository"]
    D2 -->|upload| PyPI["PyPI (spectral-mcp)"]
```
Sources: [.github/workflows/release.yml:1-50]()

## Distribution and Installation

Once published to PyPI as `spectral-mcp`, the package is available for installation via standard Python package managers. The project provides a bootstrap script (`install.sh`) to streamline this for end-users.

- **Bootstrap Script**: `install.sh` automates the installation of the `uv` toolchain if missing [.sh:17-23]().
- **Tool Installation**: It uses `uv tool install spectral-mcp` to install the CLI in an isolated environment [.sh:33-41]().
- **Environment Setup**: The script handles shell completion for `bash` and `zsh` [.sh:57-79]() and verifies the installation by checking `spectral --version` [.sh:50-55]().

For details on the release job configuration and OIDC permissions, see [Release Workflow](#10.1).

## Developer Environment and Tooling

The codebase maintains strict quality standards through a combination of type checking and dependency management.

- **Type Checking**: The project uses `pyright` in `strict` mode, targeting Python 3.11 [pyrightconfig.json:1-4]().
- **Dependency Management**: Dependencies are managed via `pyproject.toml` and locked with `uv.lock`. Key dependencies include `pydantic-ai-slim` for LLM orchestration and `mitmproxy` for traffic capture.
- **Automation**: Various scripts, such as `scripts/seed_demo_app.py`, assist in creating reproducible environments for testing and development.

For details on the local development setup and configuration files, see [Developer Tooling and Configuration](#10.2).

### Environment Interaction Diagram
This diagram shows how developer tools interact with the project configuration to maintain code quality.

**Developer Tooling Integration**
```mermaid
graph LR
    subgraph "Local Environment"
        UV["uv tool"]
        PR["pyright"]
        CL["spectral CLI"]
    end

    subgraph "Configuration Files"
        PT["pyproject.toml"]
        UL["uv.lock"]
        PC["pyrightconfig.json"]
    end

    UV -->|reads| PT
    UV -->|updates| UL
    PR -->|reads| PC
    CL -->|installs via| UV
```
Sources: [pyrightconfig.json:1-7](), [install.sh:33-41]()

## Related Pages
- [Release Workflow](#10.1) — Detailed walkthrough of `release.yml` and PyPI deployment.
- [Developer Tooling and Configuration](#10.2) — Deep dive into `pyproject.toml`, `pyright`, and development scripts.

---

# Page: Release Workflow

# Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [install.sh](install.sh)

</details>



The Spectral release workflow is an automated CI/CD pipeline managed via GitHub Actions. It handles semantic versioning, git tagging, and package distribution to PyPI. The process is designed to be fully automated, triggering on every push to the `main` branch.

## Pipeline Architecture

The workflow is divided into two primary jobs: `release` and `publish`. The `publish` job is conditionally executed only if the `release` job successfully determines that a new version should be issued based on commit history.

### Workflow Trigger and Permissions
The workflow is triggered by a `push` event to the `main` branch [.github/workflows/release.yml:3-5](). It requires specific permissions to interact with the repository and authenticate with PyPI:
- `contents: write`: Required for creating git tags and releases [.github/workflows/release.yml:8]().
- `id-token: write`: Required for OpenID Connect (OIDC) authentication with PyPI [.github/workflows/release.yml:9]().

### High-Level Data Flow

The following diagram illustrates the flow from a code push to a live PyPI release.

**Release Pipeline Flow**
```mermaid
graph TD
    subgraph "GitHub Actions (release.yml)"
        Trigger["push to main"] --> ReleaseJob["Job: release"]
        ReleaseJob --> SemVer["uv run semantic-release version"]
        SemVer --> TagGen["Git Tag Created"]
        TagGen --> OutputVar["Set outputs.released = true"]
        
        OutputVar --> PublishJob["Job: publish"]
        PublishJob --> CheckoutTag["Checkout Tagged Ref"]
        CheckoutTag --> UVBuild["uv build"]
        UVBuild --> PyPI["pypa/gh-action-pypi-publish"]
    end
    
    subgraph "External Entities"
        PyPI --> PyPI_Repo["PyPI Repository"]
        TagGen --> GitHub_Repo["GitHub Releases"]
    end

    style ReleaseJob stroke-dasharray: 5 5
    style PublishJob stroke-dasharray: 5 5
```
**Sources:** [.github/workflows/release.yml:3-50]()

---

## The Release Job

The `release` job is responsible for determining the next version number and creating the associated git tag. It utilizes `python-semantic-release` to parse commit messages and decide if a major, minor, or patch release is necessary.

### Implementation Details
- **Concurrency**: The job is restricted to a `release` concurrency group to prevent multiple simultaneous release attempts [.github/workflows/release.yml:14]().
- **Tooling**: It uses `astral-sh/setup-uv` to manage the Python environment [.github/workflows/release.yml:24]().
- **Execution**: The command `uv run semantic-release -v version` is executed [.github/workflows/release.yml:30](). This command:
    1. Analyzes commits since the last tag.
    2. Bumps the version in project metadata.
    3. Pushes a new tag to GitHub.
- **Outputs**: The job exports two critical variables: `released` (boolean) and `tag` (the new version string) [.github/workflows/release.yml:15-17]().

**Sources:** [.github/workflows/release.yml:11-31]()

---

## The Publish Job

The `publish` job handles the physical building of the Python wheel and source distribution, followed by the upload to PyPI.

### Environment Gating and OIDC
The job is gated by the `pypi` environment [.github/workflows/release.yml:36](). It uses Trusted Publishing (OIDC), which eliminates the need for manual PyPI tokens. By setting `permissions: id-token: write` [.github/workflows/release.yml:38](), the `pypa/gh-action-pypi-publish` action can exchange a GitHub-signed JWT for a short-lived PyPI upload token.

### Execution Steps
1. **Checkout**: Instead of checking out the latest `main`, it specifically checks out the `ref` corresponding to the newly created tag provided by the `release` job [.github/workflows/release.yml:41-43]().
2. **Build**: It uses `uv build` to generate the `.whl` and `.tar.gz` artifacts [.github/workflows/release.yml:47]().
3. **Upload**: The `pypa/gh-action-pypi-publish` action automatically locates the artifacts in the `dist/` directory and uploads them to PyPI [.github/workflows/release.yml:49]().

**Sources:** [.github/workflows/release.yml:32-50]()

---

## User-Facing Installation

Once a release is published to PyPI, it becomes available via the `spectral-mcp` package name [.install.sh:33](). The project provides a bootstrap script (`install.sh`) to simplify the installation/upgrade process for end users.

### Code Entity Mapping: install.sh Logic

The following diagram maps the logic within `install.sh` to the actions performed on the user's system.

**Installation Script Logic**
```mermaid
flowchart TD
    Start(["Start install.sh"]) --> CheckUV{"command -v uv?"}
    CheckUV -- "No" --> InstallUV["curl astral.sh/uv"]
    CheckUV -- "Yes" --> CheckSpectral{"uv tool list | grep spectral"}
    
    InstallUV --> CheckSpectral
    
    CheckSpectral -- "Exists" --> Upgrade["uv tool install spectral-mcp --upgrade"]
    CheckSpectral -- "New" --> Install["uv tool install spectral-mcp"]
    
    Upgrade --> Verify["spectral --version"]
    Install --> Verify
    
    Verify --> ShellComp["Add 'spectral completion' to .bashrc/.zshrc"]
    ShellComp --> End(["Installation Complete"])
```

### Key Functions in install.sh
- **uv Management**: The script ensures `uv` is installed and available on the `PATH` [.install.sh:17-29]().
- **Package Installation**: It uses `uv tool install` to manage the `spectral-mcp` package, ensuring it is isolated from the global Python environment [.install.sh:33-41]().
- **Shell Integration**: It automatically appends shell completion logic to `.bashrc` or `.zshrc` by calling `spectral completion <shell>` [.install.sh:59-79]().

**Sources:** [install.sh:1-106]()

---

# Page: Developer Tooling and Configuration

# Developer Tooling and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/cli.md](.claude/rules/cli.md)
- [.claude/rules/extension.md](.claude/rules/extension.md)
- [CHANGELOG.md](CHANGELOG.md)
- [cli/helpers/llm/tools/_decode_base64.py](cli/helpers/llm/tools/_decode_base64.py)
- [cli/helpers/llm/tools/_decode_jwt.py](cli/helpers/llm/tools/_decode_jwt.py)
- [pyproject.toml](pyproject.toml)
- [pyrightconfig.json](pyrightconfig.json)
- [scripts/seed_demo_app.py](scripts/seed_demo_app.py)
- [uv.lock](uv.lock)

</details>



This page details the development environment setup, dependency management, type-checking configurations, and utility scripts used to maintain and evolve the Spectral codebase. The project leverages modern Python tooling centered around `uv` for package management and `pydantic-ai` for LLM orchestration.

## Dependency Management and Environment

Spectral uses `uv` for fast, reproducible builds. The project's dependencies are categorized into core runtime requirements, optional features (like Android capture), and development-specific tools.

### Core Dependencies
The project relies on several key libraries to perform its primary functions:
*   **`pydantic-ai-slim`**: Orchestrates LLM interactions using a structured agentic approach [pyproject.toml:35-35]().
*   **`mitmproxy`**: Powers the traffic capture engine [pyproject.toml:29-29]().
*   **`mcp`**: Provides the Model Context Protocol SDK for exposing discovered tools to AI agents [pyproject.toml:32-32]().
*   **`graphql-core`**: Used for parsing and manipulating GraphQL queries during analysis [pyproject.toml:30-30]().

### Development Tooling
The `dev` dependency group includes tools for testing, linting, and type checking:
*   **`pyright`**: Static type checker [pyproject.toml:68-68]().
*   **`ruff`**: Fast linting and import sorting [pyproject.toml:73-73]().
*   **`pytest`**: Testing framework with `asyncio` and `cov` plugins [pyproject.toml:69-71]().
*   **`python-semantic-release`**: Automates versioning and changelog generation [pyproject.toml:72-72]().

### Configuration Files
| File | Purpose |
| :--- | :--- |
| `pyproject.toml` | Defines project metadata, dependencies, entry points (`spectral` CLI), and tool configs for Ruff and Semantic Release [pyproject.toml:1-97](). |
| `uv.lock` | A platform-independent lockfile ensuring exact dependency versions across development environments [uv.lock:1-32](). |
| `pyrightconfig.json` | Configures `pyright` for `strict` type checking, targeting Python 3.11 [pyrightconfig.json:1-7](). |

Sources: [pyproject.toml:1-97](), [uv.lock:1-32](), [pyrightconfig.json:1-7]()

## AI-Assisted Development Rules

Spectral includes a `.claude/rules` directory that provides context and constraints for AI coding assistants. These rules bridge the gap between natural language requirements and the specific "Code Entity Space" of the project.

### CLI and Analysis Rules (`.claude/rules/cli.md`)
This file defines the architecture of the analysis pipeline and the internal data formats. It ensures that AI assistants understand the `Step[In, Out]` abstraction used in `pipeline.py` and the greedy trace-consumption loop in MCP tool generation [/.claude/rules/cli.md:53-88]().

### Extension Rules (`.claude/rules/extension.md`)
This file describes the Chrome Extension's capture flow, specifically how it uses `chrome.debugger` (DevTools Protocol) to capture network traffic and `content.js` to extract UI context [/.claude/rules/extension.md:8-55]().

### Tooling and Logic Mapping

The following diagram maps high-level development concepts to the specific code entities defined in the configuration and rules.

**Development Context Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Type Safety"]
        B["Package Management"]
        C["AI Instructions"]
        D["Release Automation"]
    end

    subgraph "Code Entity Space"
        A1["pyrightconfig.json"]
        A2["pyproject.toml [tool.ruff]"]
        B1["uv.lock"]
        B2["pyproject.toml [project.dependencies]"]
        C1[".claude/rules/cli.md"]
        C2[".claude/rules/extension.md"]
        D1["python-semantic-release"]
        D2["release.yml (GitHub Action)"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
Sources: [pyproject.toml:66-82](), [pyrightconfig.json:1-7](), [/.claude/rules/cli.md:1-125](), [/.claude/rules/extension.md:1-93]()

## Seed Data Utility: `seed_demo_app.py`

The `scripts/seed_demo_app.py` utility is used to populate a local Spectral environment with a "demo-api" app. This allows developers to test analysis and MCP server features without needing to perform a live capture.

### Data Flow and Implementation
The script manually constructs a `CaptureBundle` by instantiating Pydantic models and writing them to the managed storage [scripts/seed_demo_app.py:7-9]().

1.  **Context Creation**: It defines UI actions (e.g., clicking "Sign in") using the `_context` helper, which creates `Context` objects with `ElementInfo` and `PageContent` [scripts/seed_demo_app.py:98-123]().
2.  **Trace Creation**: It defines HTTP interactions (e.g., `POST /auth/login`) using the `_trace` helper, which generates `Trace` objects including `RequestMeta`, `ResponseMeta`, and binary body files [scripts/seed_demo_app.py:52-95]().
3.  **Persistence**: The bundle is saved to the project's managed storage (`~/.local/share/spectral/demo-api`) using `store_capture` [scripts/seed_demo_app.py:39-39]().

**Seeding Logic Flow**
```mermaid
graph LR
    subgraph "scripts/seed_demo_app.py"
        S["Start"] --> C["_context() calls"]
        C --> T["_trace() calls"]
        T --> B["_build_bundle()"]
    end

    subgraph "cli/helpers/storage.py"
        B --> SC["store_capture()"]
        SC --> SR["store_root()"]
    end

    SR --> FS[("~/.local/share/spectral/demo-api/")]
```
Sources: [scripts/seed_demo_app.py:1-215](), [cli/helpers/storage.py:1-125]()

## LLM Investigation Tools

Developers can utilize a set of internal tools during development and analysis. These tools are often used by the LLM agents to inspect captured traffic and are located in `cli/helpers/llm/tools/`.

| Tool | Function | File |
| :--- | :--- | :--- |
| `decode_jwt` | Decodes JWT header and payload without signature verification [cli/helpers/llm/tools/_decode_jwt.py:12-35](). | `_decode_jwt.py` |
| `decode_base64` | Decodes standard or URL-safe base64, returning UTF-8 or hex dump [cli/helpers/llm/tools/_decode_base64.py:9-34](). | `_decode_base64.py` |
| `query_traces` | Uses `jq` to filter and inspect JSON traces (replaced `inspect_trace`) [CHANGELOG.md:16-17](). | (Implicit in pipeline) |

Sources: [cli/helpers/llm/tools/_decode_jwt.py:1-40](), [cli/helpers/llm/tools/_decode_base64.py:1-39](), [CHANGELOG.md:16-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [cli/commands/auth/analyze.py](cli/commands/auth/analyze.py)
- [cli/commands/auth/login.py](cli/commands/auth/login.py)
- [cli/commands/capture/_mitmproxy.py](cli/commands/capture/_mitmproxy.py)
- [cli/commands/capture/_wireguard.py](cli/commands/capture/_wireguard.py)
- [cli/commands/capture/discover.py](cli/commands/capture/discover.py)
- [cli/commands/capture/proxy.py](cli/commands/capture/proxy.py)
- [cli/commands/mcp/request.py](cli/commands/mcp/request.py)
- [cli/commands/mcp/server.py](cli/commands/mcp/server.py)
- [cli/formats/capture_bundle.py](cli/formats/capture_bundle.py)
- [cli/formats/mcp_tool.py](cli/formats/mcp_tool.py)
- [extension/background/network.js](extension/background/network.js)
- [pyproject.toml](pyproject.toml)
- [tests/capture/test_proxy.py](tests/capture/test_proxy.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/formats/test_mcp_tool.py](tests/formats/test_mcp_tool.py)
- [tests/helpers/test_llm.py](tests/helpers/test_llm.py)
- [tests/helpers/test_prompt.py](tests/helpers/test_prompt.py)
- [tests/helpers/test_schemas.py](tests/helpers/test_schemas.py)
- [tests/mcp/test_request.py](tests/mcp/test_request.py)
- [tests/mcp/test_server.py](tests/mcp/test_server.py)
- [uv.lock](uv.lock)

</details>



This glossary defines the technical terms, abbreviations, and domain concepts specific to the Spectral codebase. It provides pointers to the primary implementation files and data models for each concept.

## Core Concepts

### Capture Bundle
The primary data container for all traffic and metadata recorded during a session. It is stored as a managed directory containing a `manifest.json` and associated binary trace files.
*   **Implementation**: `CaptureBundle` class [cli/commands/capture/types.py:19-19]()
*   **Model**: `CaptureManifest` [cli/formats/capture_bundle.py:22-22]()
*   **Storage**: Handled via `write_bundle_bytes` and `load_bundle_bytes` [cli/commands/capture/loader.py:23-23]()

### Trace
A single HTTP request/response pair captured by the system. Traces include metadata (timestamps, status codes) and raw body content.
*   **Model**: `TraceMeta` [cli/formats/capture_bundle.py:72-72]() and `Trace` [cli/commands/capture/types.py:19-19]()
*   **Conversion**: `flow_to_trace` converts mitmproxy flows to Spectral traces [cli/commands/capture/_mitmproxy.py:18-18]()

### App Name / App Package
Spectral distinguishes between the technical identifier (e.g., Android package name `com.example.app`) and the storage-safe app name used in the CLI (e.g., `com-example-app`).
*   **Normalization**: `_package_to_app_name` [cli/commands/capture/proxy.py:81-87]()
*   **Validation**: `APP_NAME_RE` pattern `[a-z0-9]+(-[a-z0-9]+)*` [cli/commands/capture/proxy.py:85-85]()

### Managed Storage
The centralized directory structure where Spectral stores all app data, typically located at `~/.local/share/spectral/`.
*   **Base Path**: `SPECTRAL_HOME` [CLAUDE.md:16-16]()
*   **Helpers**: `ensure_app`, `write_tools`, `list_apps` [cli/helpers/storage.py:1-1]()

---

## Authentication Framework

### Auth Script
A generated Python script (`auth_acquire.py`) containing `acquire_token()` and optionally `refresh_token()` functions. It is produced by the LLM to automate the retrieval of credentials.
*   **Generation**: `analyze` command in `cli/commands/auth/analyze.py` [cli/commands/auth/analyze.py:37-42]()
*   **Execution**: `call_auth_module_source` [cli/commands/auth/analyze.py:167-169]()

### Token State
The persisted JSON representation of an active session, including headers, cookies, and body parameters required for authorized requests.
*   **Model**: `TokenState` [cli/formats/mcp_tool.py:78-86]()
*   **Storage**: `token.json` [cli/helpers/storage.py:1-1]()

### Auth Cascade
The runtime logic in the MCP server that checks if a tool requires authentication and automatically injects the stored `TokenState` into the HTTP request.
*   **Logic**: `_handle_call` in `cli/commands/mcp/server.py` [cli/commands/mcp/server.py:41-65]()

---

## Analysis & MCP

### Tool Definition
A Pydantic model representing a business capability discovered during analysis. It maps LLM-provided parameters to a specific HTTP request template.
*   **Model**: `ToolDefinition` [cli/formats/mcp_tool.py:22-31]()
*   **Validation**: `validate_param_refs` ensures all template markers like `{param}` or `$param` exist in the parameter schema [cli/formats/mcp_tool.py:33-59]()

### Tool Request Template
A DSL (Domain Specific Language) used within `ToolDefinition` to describe how to construct an HTTP call using `$param` markers for JSON body/query values and `{param}` for URL path segments.
*   **Model**: `ToolRequest` [cli/formats/mcp_tool.py:11-20]()
*   **Resolution**: `build_request` [cli/commands/mcp/request.py:10-10]()

### MCP Registry
An in-memory mapping within the MCP server that associates namespaced tool names (e.g., `app_tool`) with their definitions.
*   **Implementation**: `_registry` [cli/commands/mcp/server.py:16-16]()
*   **Builder**: `_build_registry` [cli/commands/mcp/server.py:19-28]()

---

## Technical Infrastructure

### LLM Conversation
A stateful wrapper around `pydantic-ai` that manages message history, system prompts, and tool calls for the LLM.
*   **Class**: `Conversation` [cli/helpers/llm/conversation.py:1-1]()
*   **Methods**: `ask_text` [cli/helpers/llm/conversation.py:57-61](), `ask_json` [cli/helpers/llm/conversation.py:93-97]()

### MITM Addon
A `mitmproxy` plugin that intercepts live traffic to convert it into Spectral traces.
*   **Implementation**: `CaptureAddon` [cli/commands/capture/proxy.py:94-101]()
*   **GQL Injection**: `inject_typename_into_flow` [cli/commands/capture/proxy.py:110-110]()

---

## System Architecture Diagrams

### From Natural Language to Code: The Capture Pipeline
This diagram maps the conceptual capture process to the specific classes and functions responsible for the data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User uses App/Browser"]
        Traffic["HTTPS Traffic"]
    end

    subgraph "Code Entity Space (Capture)"
        Proxy["mitmproxy.run_mitmproxy"]
        Addon["CaptureAddon"]
        FPoller["ForegroundAppPoller"]
        FtoT["flow_to_trace"]
        CBundle["CaptureBundle"]
        Storage["cli/helpers/storage.py"]
    end

    UserAction --> Traffic
    Traffic --> Proxy
    Proxy -- "Events" --> Addon
    FPoller -- "Package Name" --> Addon
    Addon -- "Flow Object" --> FtoT
    FtoT -- "Trace Object" --> Addon
    Addon -- "Group by App" --> CBundle
    CBundle -- "Save to disk" --> Storage
```
Sources: [cli/commands/capture/proxy.py:94-131](), [cli/commands/capture/_mitmproxy.py:18-18](), [cli/commands/capture/proxy.py:50-57]()

### From Discovery to Execution: The MCP Tool Lifecycle
This diagram bridges the gap between the LLM-generated analysis and the runtime execution of tools by an AI agent.

```mermaid
graph LR
    subgraph "Analysis Phase"
        Analyze["spectral mcp analyze"]
        Conv["llm.Conversation"]
        TDef["ToolDefinition"]
    end

    subgraph "Runtime Phase (MCP Server)"
        MCPServer["cli/commands/mcp/server.py"]
        Registry["_registry"]
        BReq["build_request"]
        Reqs["python-requests"]
    end

    Analyze --> Conv
    Conv -- "JSON Schema" --> TDef
    TDef -- "write_tools()" --> Registry
    Registry -- "handle_call_tool" --> BReq
    BReq -- "Method/URL/Body" --> Reqs
```
Sources: [cli/commands/mcp/server.py:19-28](), [cli/commands/mcp/server.py:41-86](), [cli/formats/mcp_tool.py:22-59]()

---

## Key Terms Table

| Term | Code Reference | Description |
| :--- | :--- | :--- |
| **AppProvider** | `AppProvider` [cli/commands/capture/proxy.py:78-78]() | Strategy for determining which app is currently generating traffic (Fixed or ADB polling). |
| **Timeline** | `Timeline` [cli/formats/capture_bundle.py:24-24]() | An ordered sequence of `TimelineEvent` objects (traces, UI clicks, etc.). |
| **WireGuard Mode** | `run_mitmproxy(mode="wireguard")` [cli/commands/capture/proxy.py:202-209]() | A capture mode that sets up a local VPN to intercept traffic from non-proxy-aware apps. |
| **Debug Session** | `init_debug` [cli/helpers/llm/_debug.py:1-1]() | A system that logs every LLM prompt and response to a timestamped directory for inspection. |
| **Auth Fix Loop** | `_validate_function` [cli/commands/auth/analyze.py:118-125]() | A retry mechanism that feeds auth script errors back to the LLM for self-correction. |

Sources: [cli/commands/capture/proxy.py:1-210](), [cli/commands/mcp/server.py:1-188](), [cli/formats/mcp_tool.py:1-86](), [cli/commands/auth/analyze.py:1-193]()