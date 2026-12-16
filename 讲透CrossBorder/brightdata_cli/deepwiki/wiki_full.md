# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [LICENSE](LICENSE)
- [install.sh](install.sh)
- [package.json](package.json)
- [src/__tests__/commands/dataset.test.ts](src/__tests__/commands/dataset.test.ts)
- [src/commands/init.ts](src/commands/init.ts)

</details>



This page provides a technical walkthrough for installing the Bright Data CLI, fulfilling system requirements, and performing initial configuration using the setup wizard.

## Installation Methods

The Bright Data CLI can be installed via a shell script for Unix-like systems or as a global npm package. Both methods require Node.js.

### System Requirements
*   **Node.js**: Version 20.0.0 or higher is required [package.json:44-46]().
*   **Package Manager**: The project uses `pnpm` for development [package.json:51](), but can be installed globally via `npm` [install.sh:72]().

### 1. Shell Installer (`install.sh`)
The `install.sh` script automates the environment check and installation process.

*   **Version Check**: It verifies the local Node.js version against `MIN_NODE_MAJOR=20` [install.sh:7, 26-41]().
*   **Global Installation**: Executes `npm install -g @brightdata/cli` [install.sh:72]().
*   **Path Validation**: Checks if the npm global bin directory is present in the system `PATH` and warns the user if it is missing [install.sh:82-87]().
*   **Post-Install**: Automatically triggers the `brightdata login` command upon successful installation [install.sh:90-94]().

### 2. Manual NPM Install
Users can install the package directly from the npm registry:
```bash
npm install -g @brightdata/cli
```
This registers two binary aliases: `brightdata` and `bdata` [package.json:6-9]().

**Sources:**
* [package.json:44-46]()
* [install.sh:1-103]()

---

## The Setup Wizard (`brightdata init`)

The `init` command (and the `init_command` exported from `src/commands/init.ts`) serves as the primary onboarding flow for new users. It handles authentication validation and sets default preferences for the CLI environment.

### Initialization Flow
The `handle_init` function orchestrates several steps to populate the user's local configuration:

1.  **API Key Resolution**: The wizard first attempts to find an existing key using `resolve_initial_api_key` [src/commands/init.ts:151-159](), which checks CLI flags, then `get_api_key()` from credentials, and finally environment variables via `resolve_key` [src/commands/init.ts:151-159]().
2.  **Authentication**: If a key is found, the user is asked to reuse it; otherwise, they are prompted to enter one [src/commands/init.ts:161-186](). The key is validated via `validate_key` [src/commands/init.ts:190]() before being stored.
3.  **Zone Discovery**: Once authenticated, the CLI calls `fetch_active_zones` which invokes the `/zone/get_active_zones` endpoint via the `get` client utility [src/commands/init.ts:61-78]().
4.  **Default Configuration**: The user selects default zones for different Bright Data products (e.g., Web Unlocker, SERP API) and chooses a default output format (e.g., `markdown` or `json`) [src/commands/init.ts:130-149]().

### Code Entity Relationship: Setup Wizard
This diagram shows how the `init` command interacts with the utility layer to persist state.

```mermaid
graph TD
    subgraph "Command Layer"
        INIT["init.ts: handle_init"]
    end

    subgraph "Auth & Config Utilities"
        VAL["auth.ts: validate_key"]
        CRED["credentials.ts: save_credentials"]
        CONF["config.ts: set_config"]
    end

    subgraph "Network Layer"
        API["client.ts: get('/zone/get_active_zones')"]
    end

    subgraph "Persistent Storage"
        C_FILE[("credentials.json")]
        G_FILE[("config.json")]
    end

    INIT -->|"1. Validate"| VAL
    INIT -->|"2. Fetch Zones"| API
    INIT -->|"3. Store Key"| CRED
    INIT -->|"4. Store Defaults"| CONF
    CRED -.-> C_FILE
    CONF -.-> G_FILE
```

**Sources:**
* [src/commands/init.ts:61-78]()
* [src/commands/init.ts:151-159]()
* [src/commands/init.ts:188-202]()

---

## Authentication Flow

Authentication is primarily managed through the `brightdata login` command, but `init` provides a fallback interactive path.

### Data Flow: Credential Persistence
When a user authenticates, the CLI follows this flow to ensure the environment is ready for data extraction.

```mermaid
sequenceDiagram
    participant User
    participant InitCmd as "src/commands/init.ts"
    participant AuthUtil as "src/utils/auth.ts"
    participant Client as "src/utils/client.ts"
    participant Creds as "src/utils/credentials.ts"

    User->>InitCmd: brightdata init
    InitCmd->>User: Prompt for API Key
    User->>InitCmd: Input Key
    InitCmd->>AuthUtil: validate_key(api_key)
    AuthUtil->>Client: get('/check_auth')
    Client-->>AuthUtil: 200 OK
    AuthUtil-->>InitCmd: true
    InitCmd->>Creds: save({api_key})
    Note over Creds: Writes to OS-specific path<br/>(via xdg-basedir)
    InitCmd->>User: "Authenticated. Saved key..."
```

### Zone Selection Logic
The CLI attempts to intelligently suggest zones during the `init` process:
*   **Preferred**: If a zone is already in the config, it is prioritized [src/commands/init.ts:84-85]().
*   **Heuristic**: It looks for a zone named `cli_unlocker` as a default for scraping tasks [src/commands/init.ts:86-87]().
*   **Fallback**: It selects the first available active zone returned by the API [src/commands/init.ts:88-89]().

**Sources:**
* [src/commands/init.ts:80-91]()
* [src/commands/init.ts:188-202]()
* [package.json:64]() (Usage of xdg-basedir)

---

## First Run Verification

After installation and initialization, users can verify their setup by running:

1.  **Check Version**: `brightdata --version` [package.json:7-8]().
2.  **Test Connectivity**: `brightdata budget` to fetch account balance, verifying the API key is active.
3.  **Simple Scrape**: `brightdata scrape https://example.com` to verify zone configuration.

**Sources:**
* [package.json:1-9]()
* [install.sh:96-99]()

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [install.sh](install.sh)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [vitest.config.mjs](vitest.config.mjs)

</details>



This page details the technical organization of the `@brightdata/cli` codebase, its build pipeline, testing infrastructure, and the automated release workflow. The project is a TypeScript-based CLI application targeting Node.js environments (v20+) [package.json:44-46]().

## Source Layout

The source code is located in the `src/` directory and follows a modular structure based on functional responsibility.

| Directory | Responsibility |
| :--- | :--- |
| `src/commands/` | Implementation of CLI commands (e.g., `scrape`, `search`, `browser`). |
| `src/utils/` | Shared infrastructure: HTTP clients, polling logic, and UI helpers. |
| `src/browser/` | Logic for the Scraping Browser daemon, IPC protocol, and DOM snapshots. |
| `src/types/` | Global TypeScript interfaces and domain-specific type definitions. |
| `src/__tests__/` | Test suites mirroring the source structure (commands, utils, browser). |

### Natural Language to Code Mapping: Subsystems

The following diagram maps high-level system responsibilities to their primary entry points and directories within the `src` tree.

```mermaid
graph TD
    subgraph "CLI Entry"
        INDEX["src/index.ts"]
    end

    subgraph "Command Logic (src/commands/)"
        SCRAPE["scrape.ts"]
        SEARCH["search.ts"]
        DCA["dataset.ts (Pipelines)"]
        BROWSER_CMD["browser.ts"]
    end

    subgraph "Browser Subsystem (src/browser/)"
        DAEMON["daemon.ts (BrowserDaemon)"]
        IPC["ipc.ts (Daemon Transport)"]
        SNAP["snapshot.ts (DOM Logic)"]
    end

    subgraph "Core Utils (src/utils/)"
        CLIENT["client.ts (HTTP Client)"]
        POLL["polling.ts (poll_until)"]
        OUT["output.ts (Formatting)"]
    end

    INDEX --> SCRAPE
    INDEX --> SEARCH
    INDEX --> DCA
    INDEX --> BROWSER_CMD
    BROWSER_CMD --> DAEMON
    DAEMON --> IPC
    DAEMON --> SNAP
    SCRAPE & SEARCH & DCA --> CLIENT
    DCA --> POLL
```
**Sources:** [package.json:5-9](), [tsconfig.json:19-20](), [vitest.config.mjs:7-11]()

## Build System

The project uses the TypeScript compiler (`tsc`) to transform source code into executable JavaScript. The configuration is defined in `tsconfig.json`, targeting `ES2022` with `commonjs` modules [tsconfig.json:3-4]().

### Build Pipeline Flow

1.  **Source Compilation**: `tsc` reads from `src/` and outputs to `dist/` [tsconfig.json:5-6]().
2.  **Metadata Generation**: The build generates declaration files (`.d.ts`) and source maps (`.map`) to support downstream debugging and type safety [tsconfig.json:12-14]().
3.  **Entry Point**: The `bin` configuration in `package.json` maps the `brightdata` and `bdata` commands to `dist/index.js` [package.json:6-9]().

```mermaid
graph LR
    SRC["src/*.ts"] -- "npm run build (tsc)" --> DIST["dist/*.js"]
    DIST -- "package.json bin" --> BIN["brightdata / bdata"]
    TSCONFIG["tsconfig.json"] -. "Configures" .-> SRC
```

### Key Build Scripts
- `npm run build`: Executes `tsc` to populate the `dist` folder [package.json:11]().
- `npm run dev`: Starts `tsc` in watch mode for local development [package.json:12]().
- `npm run clean`: Removes the `dist` directory [package.json:14]().
- `npm run type-check`: Runs `tsc` without emitting files to verify type integrity [package.json:16]().

**Sources:** [package.json:10-21](), [tsconfig.json:1-21]()

## Test Runner (Vitest)

The codebase utilizes `vitest` for unit and integration testing. The environment is configured for Node.js [vitest.config.mjs:6]().

- **Test Discovery**: Vitest is configured to include all `*.test.ts` files within the `src` directory [vitest.config.mjs:7]().
- **Coverage**: The `v8` provider is used for code coverage reporting, outputting results in text, JSON, and HTML formats [vitest.config.mjs:9-10]().
- **Execution**:
    - `npm run test`: Performs a single run of the test suite [package.json:18]().
    - `npm run test:watch`: Runs tests in interactive watch mode [package.json:17]().

**Sources:** [package.json:17-18](), [vitest.config.mjs:1-15]()

## Release Workflow

Releases are managed via GitHub Actions and published to the npm registry under the `@brightdata` scope.

### GitHub Actions Workflow (`release.yml`)
The release process is triggered by pushing a tag matching the `v*` pattern [release.yml:2-4]().

1.  **Environment Setup**: Uses `pnpm` and Node.js v24 [release.yml:14-17]().
2.  **Dependency Installation**: Runs `pnpm install --frozen-lockfile` [release.yml:21]().
3.  **Build**: Executes `pnpm run build` to generate the `dist/` directory [release.yml:22]().
4.  **Publish**: Publishes the package to npm with `--provenance` for security and public access [release.yml:23]().

### Installation Script (`install.sh`)
For users not using npm directly, a shell script provides a managed installation experience. It performs the following:
1.  **Requirement Check**: Verifies Node.js version is >= 20 [install.sh:7, 26-41]().
2.  **Global Install**: Executes `npm install -g @brightdata/cli` [install.sh:72]().
3.  **Post-Install**: Attempts to run `brightdata login` to initialize the user environment [install.sh:90-94]().

**Sources:** [.github/workflows/release.yml:1-24](), [install.sh:1-103](), [package.json:19-20]()

---

# Page: Authentication and Configuration

# Authentication and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/login.test.ts](src/__tests__/commands/login.test.ts)
- [src/__tests__/utils/browser_auth.test.ts](src/__tests__/utils/browser_auth.test.ts)
- [src/commands/login.ts](src/commands/login.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/auth_pages.ts](src/utils/auth_pages.ts)
- [src/utils/browser_auth.ts](src/utils/browser_auth.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/credentials.ts](src/utils/credentials.ts)

</details>



The Bright Data CLI provides a flexible system for managing API credentials and persistent settings. It supports multiple authentication strategies—ranging from interactive OAuth2 flows to headless device flows—and maintains a localized configuration for zone defaults and output preferences.

## Authentication Overview

Authentication in the CLI is primarily centered around the `brightdata login` command, which orchestrates several specialized flows to obtain a valid API key. Once obtained, the key is persisted to the local filesystem and used for all subsequent API requests.

### Authentication Strategies
The CLI implements four distinct authentication methods to accommodate different environments:
1.  **Loopback OAuth2**: The default flow for local machines, opening a browser to `brightdata.com` and receiving a callback on a local temporary server.
2.  **Device Flow**: Optimized for headless or remote environments (e.g., SSH), providing a code for the user to enter on a separate device.
3.  **GitHub Flow**: Uses the local GitHub CLI (`gh`) to verify identity via a temporary Gist challenge.
4.  **Direct API Key**: Allows users to manually provide an existing key using the `--api-key` flag.

For a deep dive into the implementation of these flows, including the `ensure_zones` post-login provisioning logic, see **[Login Flows](#2.1)**.

### Natural Language to Code: Authentication Mapping
The following diagram maps high-level authentication concepts to their specific implementations within the `src/utils/browser_auth.ts` and `src/commands/login.ts` files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive Login"]
        B["Headless/SSH Login"]
        C["GitHub-linked Login"]
        D["Manual Credential"]
    end

    subgraph "Code Entity Space (src/utils/browser_auth.ts)"
        A --> |"Triggers"| E["loopback_flow()"]
        B --> |"Triggers"| F["device_flow()"]
        C --> |"Triggers"| G["github_flow()"]
    end

    subgraph "Code Entity Space (src/commands/login.ts)"
        D --> |"Validates"| H["validate_key()"]
        E & F & G & H --> |"Persists"| I["save()"]
        I --> |"Provisioning"| J["ensure_zones()"]
    end
```
**Sources:** [src/commands/login.ts:143-149](), [src/utils/browser_auth.ts:7-13](), [src/commands/login.ts:24-70]()

---

## Configuration and Storage

The CLI manages two distinct JSON files for persistence, typically stored in OS-specific application data directories (e.g., `~/.config/brightdata-cli` on Linux).

### Storage Components
| File | Code Reference | Purpose |
| :--- | :--- | :--- |
| `credentials.json` | `Credentials` type | Stores the sensitive `api_key` with restricted file permissions (`0o600`). |
| `config.json` | `Config` type | Stores non-sensitive preferences like `default_zone_unlocker`, `default_format`, and `api_url`. |

### Resolution Priority
When a command requires a setting (like an API key or a Zone ID), the CLI follows a strict resolution hierarchy:
1.  **CLI Flag**: Explicit arguments passed during command execution (e.g., `--api-key`).
2.  **Environment Variable**: Variables like `BRIGHTDATA_API_KEY`.
3.  **Config/Credentials File**: Values stored in the local JSON files.

For details on file paths per OS and the internal `resolve` utility logic, see **[Credentials and Config Storage](#2.2)**.

### Natural Language to Code: Configuration Flow
This diagram illustrates how the system resolves a configuration value from various sources using the `resolve` utility.

```mermaid
graph LR
    subgraph "Input Sources"
        Flag["--api-key / --zone"]
        Env["process.env['BRIGHTDATA_...']"]
        Disk["config.json / credentials.json"]
    end

    subgraph "Resolution Logic (src/utils/config.ts)"
        Resolver["resolve() function"]
        Loader["load() / get()"]
    end

    Flag --> Resolver
    Env --> Resolver
    Disk --> Loader
    Loader --> Resolver
    Resolver --> |"Final Value"| Output["Command Execution"]
```
**Sources:** [src/utils/config.ts:7-12](), [src/utils/config.ts:50-61](), [src/utils/credentials.ts:5-15](), [src/utils/credentials.ts:36-42]()

---

## Zone Management
Post-authentication, the CLI ensures that the environment is ready for data extraction by checking for and potentially creating default zones. The `ensure_zones` function specifically looks for:
*   `cli_unlocker`: The default zone for Web Unlocker (`scrape`) operations.
*   `cli_browser`: The default zone for Scraping Browser operations.

If these zones are missing, the CLI attempts to provision them automatically using the `/zone` API endpoint.

**Sources:** [src/commands/login.ts:9-10](), [src/commands/login.ts:24-66]()

---

# Page: Login Flows

# Login Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/login.test.ts](src/__tests__/commands/login.test.ts)
- [src/__tests__/utils/browser_auth.test.ts](src/__tests__/utils/browser_auth.test.ts)
- [src/commands/login.ts](src/commands/login.ts)
- [src/utils/auth.ts](src/utils/auth.ts)
- [src/utils/auth_pages.ts](src/utils/auth_pages.ts)
- [src/utils/browser_auth.ts](src/utils/browser_auth.ts)

</details>



The Bright Data CLI supports multiple authentication strategies to accommodate various environments, from local developer machines with browsers to headless SSH sessions and CI/CD pipelines. All successful login flows culminate in the persistence of a Bright Data API key and the automatic provisioning of required zones.

## Overview of Authentication Strategies

The `login` command [src/commands/login.ts:143-149]() acts as a router for four distinct authentication flows:

| Flow | Command Flag | Mechanism | Use Case |
| :--- | :--- | :--- | :--- |
| **Loopback OAuth2** | (Default) | Local HTTP server + Browser redirect | Standard local development. |
| **Device Flow** | `--device` | User code + Verification URL | Headless environments (SSH, Docker). |
| **GitHub Gist** | `--github` | GitHub CLI token + Gist challenge | Developers already authenticated via `gh`. |
| **Direct API Key** | `--api-key` | Manual key entry and validation | CI/CD or manual credential management. |

### Data Flow: Authentication to Provisioning

The following diagram illustrates how the `handle_login` function [src/commands/login.ts:89-141]() coordinates the acquisition of an API key and the subsequent environment setup.

**Login Orchestration Flow**
```mermaid
graph TD
    Start["brightdata login"] --> Choice{Option Selected?}
    
    Choice -- "--api-key" --> APIKey["validate_key()"]
    Choice -- "--github" --> GH["github_flow()"]
    Choice -- "--device" --> Dev["device_flow()"]
    Choice -- "Default" --> Loop["loopback_flow()"]

    GH -- "Fail?" --> Prompt["prompt_yes_no()"]
    Prompt -- "Yes" --> Dev
    
    APIKey --> Save["save({api_key})"]
    GH --> Save
    Dev --> Save
    Loop --> Save
    
    Save --> EZ["ensure_zones(api_key)"]
    EZ --> GetZones["GET /zone/get_active_zones"]
    GetZones --> Check{"Zones Exist?"}
    Check -- "No" --> Create["POST /zone (cli_unlocker/cli_browser)"]
    Check -- "Yes" --> Done["Login Complete"]
```
**Sources:** [src/commands/login.ts:89-141](), [src/commands/login.ts:24-70]().

---

## Detailed Flow Implementations

### 1. Loopback OAuth2 Flow
The default flow initiates a local HTTP server (typically on a random port) to receive an authorization code via a browser redirect.

*   **Process**:
    1.  Generates a `code_verifier` and `code_challenge` (S256) for PKCE [src/utils/browser_auth.ts:252-254]().
    2.  Starts a local server using `http.createServer` [src/utils/browser_auth.ts:260]().
    3.  Opens the browser to `https://brightdata.com/users/auth/cli/authorize` [src/utils/browser_auth.ts:275]().
    4.  Upon successful authorization, the server receives the `code`, exchanges it for an `api_key` via `POST /auth/cli/token`, and serves a success page [src/utils/browser_auth.ts:303-316]().

**Sources:** [src/utils/browser_auth.ts:246-339]().

### 2. Device Flow
Designed for headless environments where a browser cannot be opened locally.

*   **Process**:
    1.  Calls `POST /auth/cli/device/start` to get a `user_code` and `verification_uri` [src/utils/browser_auth.ts:351-356]().
    2.  Displays the code and URL to the user in the terminal [src/utils/browser_auth.ts:365-371]().
    3.  Enters a polling loop, calling `POST /auth/cli/device/token` every few seconds until the user authorizes the request in their browser or the code expires [src/utils/browser_auth.ts:373-393]().

**Sources:** [src/utils/browser_auth.ts:340-401]().

### 3. GitHub Gist Challenge
A seamless flow for users with the GitHub CLI (`gh`) installed. It uses a cryptographic challenge to verify account ownership.

*   **Process**:
    1.  Retrieves the GitHub token via `gh auth token` [src/utils/browser_auth.ts:420-424]().
    2.  Fetches the GitHub user ID and initiates a challenge with Bright Data via `POST /auth/cli/github/init` [src/utils/browser_auth.ts:438-444]().
    3.  Creates a temporary, secret GitHub Gist containing a unique nonce [src/utils/browser_auth.ts:451-456]().
    4.  Calls `POST /auth/cli/github/verify`. Bright Data verifies the Gist's existence and content, then returns the API key [src/utils/browser_auth.ts:459-462]().
    5.  Deletes the temporary Gist [src/utils/browser_auth.ts:466]().

**Sources:** [src/utils/browser_auth.ts:402-473]().

### 4. Direct API Key
When `--api-key` is provided, the CLI skips browser interaction.
*   **Validation**: The CLI performs a `GET /zone` request to `https://api.brightdata.com` using the key. A `401` or `403` response triggers an "Invalid API key" error [src/utils/auth.ts:14-26]().

---

## Post-Login Provisioning (`ensure_zones`)

Immediately after obtaining an API key, the CLI executes `ensure_zones` [src/commands/login.ts:24-70](). This ensures the user has the necessary infrastructure to use the `scrape` and `browser` commands immediately.

*   **cli_unlocker**: Created as a `unblocker` type zone [src/commands/login.ts:40]().
*   **cli_browser**: Created as a `browser_api` type zone [src/commands/login.ts:56]().
*   **Default Configuration**: If no default zone is set in `config.json`, `cli_unlocker` is persisted as the `default_zone_unlocker` [src/commands/login.ts:68-69]().

**Sources:** [src/commands/login.ts:24-70]().

---

## Implementation Reference

### Key Functions and Entities

| Entity | Location | Role |
| :--- | :--- | :--- |
| `handle_login` | [src/commands/login.ts:89]() | Main entry point for the `login` command. |
| `loopback_flow` | [src/utils/browser_auth.ts:246]() | Implements OAuth2 PKCE with local server. |
| `device_flow` | [src/utils/browser_auth.ts:340]() | Implements the device-code polling flow. |
| `github_flow` | [src/utils/browser_auth.ts:402]() | Implements the Gist-based challenge flow. |
| `ensure_zones` | [src/commands/login.ts:24]() | Provisioning logic for `cli_unlocker` and `cli_browser`. |
| `validate_key` | [src/utils/auth.ts:14]() | Checks API key validity against the Bright Data API. |

### Component Interaction

This diagram maps the natural language login steps to the specific code entities involved.

**Code Entity Mapping**
```mermaid
sequenceDiagram
    participant CLI as "src/commands/login.ts"
    participant BAuth as "src/utils/browser_auth.ts"
    participant Client as "src/utils/client.ts"
    participant Creds as "src/utils/credentials.ts"

    CLI->>BAuth: loopback_flow({customer_id})
    BAuth->>BAuth: start_server()
    BAuth->>BAuth: open_browser(AUTHORIZE_URL)
    BAuth-->>CLI: returns api_key
    CLI->>Creds: save({api_key})
    CLI->>CLI: ensure_zones(api_key)
    CLI->>Client: get("/zone/get_active_zones")
    Client-->>CLI: Zone[]
    CLI->>Client: post("/zone", {name: "cli_unlocker"})
```
**Sources:** [src/commands/login.ts:89-141](), [src/utils/browser_auth.ts:246-339](), [src/utils/credentials.ts:3-3]().

---

# Page: Credentials and Config Storage

# Credentials and Config Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/logout.ts](src/commands/logout.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/credentials.ts](src/utils/credentials.ts)

</details>



The Bright Data CLI maintains persistent state for user authentication and operational defaults across sessions. This state is divided into two primary files: `credentials.json` for sensitive API keys and `config.json` for non-sensitive preferences like default zones or API endpoints.

## Storage Locations by Operating System

The CLI uses platform-specific directories to store its configuration files, ensuring compliance with OS standards (macOS Library, Windows AppData, and Linux XDG).

| Operating System | Path |
| --- | --- |
| **macOS** | `~/Library/Application Support/brightdata-cli` |
| **Windows** | `%AppData%\Roaming\brightdata-cli` |
| **Linux / Other** | `~/.config/brightdata-cli` |

The directory path is resolved dynamically by the `get_config_dir` function [src/utils/credentials.ts:5-15]().

### Data Files
1.  **`credentials.json`**: Stores the `api_key`. This file is written with restrictive permissions (`0o600`) to ensure only the owner can read/write it [src/utils/credentials.ts:36-42]().
2.  **`config.json`**: Stores operational settings defined in the `Config` type [src/utils/config.ts:7-12]().

### Filesystem Resolution Flow
The following diagram illustrates how the CLI determines where to read and write data.

**Diagram: Storage Path Resolution**
```mermaid
graph TD
    subgraph "src/utils/credentials.ts"
        A["get_config_dir()"] --> B{"process.platform"}
        B -- "darwin" --> C["~/Library/Application Support/brightdata-cli"]
        B -- "win32" --> D["%AppData%/Roaming/brightdata-cli"]
        B -- "linux/other" --> E["~/.config/brightdata-cli"]
    end
    
    C --> F["get_credentials_path()"]
    D --> F
    E --> F
    
    F --> G["credentials.json"]
    
    subgraph "src/utils/config.ts"
        H["get_config_path()"] --> I["config.json"]
    end
    
    A --> H
```
Sources: [src/utils/credentials.ts:5-18](), [src/utils/config.ts:5-5]()

## Configuration Schema

The `Config` type defines the keys available for customization. These can be modified via the `brightdata config set <key> <value>` command [src/commands/config.ts:56-60]().

| Key | Type | Default | Description |
| --- | --- | --- | --- |
| `default_zone_unlocker` | `string` | `undefined` | The default zone name used for `scrape` commands. |
| `default_zone_serp` | `string` | `undefined` | The default zone name used for `search` commands. |
| `default_format` | `string` | `markdown` | The default output format for command results. |
| `api_url` | `string` | `https://api.brightdata.com` | The base URL for Bright Data API requests. |

Sources: [src/utils/config.ts:7-17](), [src/commands/config.ts:12-17]()

## Resolution Priority (Precedence)

When a command requires a specific configuration value (like a Zone name or an API Key), the CLI follows a strict resolution chain. A value provided at a higher priority level overrides values from lower levels.

### The `resolve` Function
The utility function `resolve(cli_val, env_key, config_key)` implements this logic [src/utils/config.ts:50-61]().

1.  **CLI Flag**: The explicit argument passed to the command (e.g., `--zone my_zone`).
2.  **Environment Variable**: OS environment variables (e.g., `BRIGHTDATA_UNLOCKER_ZONE`).
3.  **Config File**: Values stored in `config.json`.
4.  **Hardcoded Defaults**: Fallback values defined in `DEFAULTS` [src/utils/config.ts:14-17]().

**Diagram: Value Resolution Logic**
```mermaid
graph TD
    Start["Request Config Value"] --> CLI{"CLI Flag provided?"}
    CLI -- "Yes" --> ReturnCLI["Use CLI Flag"]
    CLI -- "No" --> ENV{"Env Var set?"}
    
    ENV -- "Yes" --> ReturnENV["Use process.env[env_key]"]
    ENV -- "No" --> CFG{"Key in config.json?"}
    
    CFG -- "Yes" --> ReturnCFG["Use config[config_key]"]
    CFG -- "No" --> DEF["Use DEFAULTS"]
    
    subgraph "Code Entities"
        resolve_func["resolve() in src/utils/config.ts"]
        resolve_api_key["resolve_api_key() in src/utils/config.ts"]
    end
```
Sources: [src/utils/config.ts:50-70]()

## Implementation Details

### Configuration Management
The `config` command group provides the interface for interacting with `config.json`.
*   **`load()`**: Reads `config.json`. If the file is missing or corrupt, it returns the `DEFAULTS` object [src/utils/config.ts:19-29]().
*   **`save(config)`**: Writes the configuration object back to disk with 4-space indentation [src/utils/config.ts:31-36]().
*   **`handle_set_config(key, value)`**: Validates that the key is one of the recognized `CONFIG_KEYS` before persisting [src/commands/config.ts:56-60]().

### Credentials Management
Credentials are managed separately to ensure security and easy clearing.
*   **`get_api_key()`**: Retrieves the key from `credentials.json`. Note that `resolve_api_key` specifically checks environment variables before looking at stored credentials [src/utils/credentials.ts:50-53](), [src/utils/config.ts:63-70]().
*   **`clear()`**: Deletes the `credentials.json` file. This is the core action of the `logout` command [src/utils/credentials.ts:44-48](), [src/commands/logout.ts:11-11]().

Sources: [src/utils/config.ts:19-47](), [src/utils/credentials.ts:24-53](), [src/commands/config.ts:12-29]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/utils/client.test.ts](src/__tests__/utils/client.test.ts)
- [src/__tests__/utils/output.test.ts](src/__tests__/utils/output.test.ts)
- [src/utils/client.ts](src/utils/client.ts)
- [src/utils/global-opts.ts](src/utils/global-opts.ts)
- [src/utils/output.ts](src/utils/output.ts)
- [src/utils/polling.ts](src/utils/polling.ts)
- [src/utils/spinner.ts](src/utils/spinner.ts)

</details>



The Bright Data CLI relies on a suite of shared utilities designed to provide consistent behavior across all commands. These utilities handle the complexities of network communication, asynchronous job tracking, and user interface consistency.

## Shared Utility Ecosystem

The infrastructure is built to be generic, allowing high-level commands (like `scrape` or `discover`) to focus on domain logic while the core handles retries, terminal styling, and data serialization.

### Logic Flow and Code Entities

The following diagram illustrates how a typical command execution interacts with the core infrastructure components.

**Command Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User runs command"]
        Result["Formatted Output"]
    end

    subgraph "Code Entity Space"
        Command["Command Handler (e.g., handle_scrape)"]
        GlobalOpts["register_global_option_propagation"]
        Client["request / post / get"]
        Polling["poll_until"]
        Output["print / serialize"]
        Spinner["spinner.start"]
    end

    User --> GlobalOpts
    GlobalOpts --> Command
    Command --> Spinner
    Command --> Client
    Client -.-> Polling
    Polling --> Client
    Command --> Output
    Output --> Result

    style GlobalOpts stroke-dasharray: 5 5
```
**Sources:** [src/utils/global-opts.ts:32-37](), [src/utils/client.ts:87-91](), [src/utils/polling.ts:46-76](), [src/utils/output.ts:168-187]()

---

## HTTP Client

The `request` utility in `src/utils/client.ts` is the primary interface for the Bright Data API. It encapsulates authentication via the `Authorization: Bearer` header and implements robust error handling.

- **Resilience:** It automatically retries transient errors (429, 500, 502, 503, 504) using exponential backoff with jitter via `compute_backoff`.
- **Intelligent Errors:** Beyond standard HTTP status codes, it parses custom Bright Data error headers (`x-brd-error` and `x-luminati-error`) and matches response bodies against a `Body_hint` pattern to provide actionable troubleshooting advice.

For details, see [HTTP Client](#3.1).

**Sources:** [src/utils/client.ts:3-6](), [src/utils/client.ts:77-85](), [src/utils/client.ts:122-125](), [src/utils/client.ts:17-33]()

---

## Polling Engine

Many Bright Data operations, such as AI-powered discovery or large-scale dataset generation, are asynchronous. The `poll_until` utility provides a standardized way to track these jobs.

- **Configuration:** It uses `Poll_opts` to define running statuses, polling intervals, and timeouts.
- **Feedback:** It supports an `on_running` callback, often used to update the CLI spinner with the current job status.

For details, see [Polling Engine](#3.2).

**Sources:** [src/utils/polling.ts:8-16](), [src/utils/polling.ts:46-76]()

---

## Output and UI Utilities

The CLI ensures a consistent look and feel through shared UI helpers that adapt based on whether the output is a TTY or a redirected file.

| Utility | File | Purpose |
| :--- | :--- | :--- |
| `print` | `src/utils/output.ts` | Main entry point for data output; handles `-o` file writing and format selection. |
| `serialize` | `src/utils/output.ts` | Converts data structures into `json`, `csv`, `markdown`, or `html`. |
| `spinner` | `src/utils/spinner.ts` | Provides an ANSI-based progress indicator for long-running tasks. |
| `global-opts` | `src/utils/global-opts.ts` | Propagates flags like `--api-key` from the root program to subcommands. |

For details, see [Output Formatting and UI Utilities](#3.3).

**Sources:** [src/utils/output.ts:152-166](), [src/utils/output.ts:168-187](), [src/utils/spinner.ts:10-29](), [src/utils/global-opts.ts:16-27]()

---

## System Integration Map

The relationship between the core utilities and the external environment is managed through configuration resolution and terminal detection.

**Core Infrastructure Integration**
```mermaid
graph LR
    subgraph "Environment"
        ENV["process.env"]
        FS["File System (.json)"]
        TTY["Terminal (TTY)"]
    end

    subgraph "src/utils"
        Config["config.ts"]
        Client["client.ts"]
        Output["output.ts"]
        Global["global-opts.ts"]
    end

    FS --> Config
    Config --> Client
    ENV --> Global
    Global --> Client
    Client --> Output
    Output --> TTY
    Output --> FS
```
**Sources:** [src/utils/client.ts:92-95](), [src/utils/output.ts:4-7](), [src/utils/output.ts:175-183](), [src/utils/global-opts.ts:32-37]()

---

# Page: HTTP Client

# HTTP Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/utils/client.retry.test.ts](src/__tests__/utils/client.retry.test.ts)
- [src/__tests__/utils/client.test.ts](src/__tests__/utils/client.test.ts)
- [src/utils/client.ts](src/utils/client.ts)

</details>



The HTTP Client is a centralized utility located in `src/utils/client.ts` that handles all communication between the Bright Data CLI and the Bright Data APIs. It provides a robust wrapper around the native `fetch` API, implementing essential production features such as exponential backoff, jittered retries, custom error hint mapping, and support for Bright Data-specific error headers.

## Core Functions

The client exposes three primary functions for making requests. All functions automatically inject the `Authorization` header using the provided API key and set the `User-Agent` to `brightdata-cli` [[src/utils/client.ts:87-101]]().

| Function | Purpose | Signature |
| :--- | :--- | :--- |
| `request` | Generic base function for all HTTP methods. | `request<T>(api_key, endpoint, opts)` |
| `get` | Wrapper for `GET` requests. | `get<T>(api_key, endpoint, opts)` |
| `post` | Wrapper for `POST` requests with a JSON body. | `post<T>(api_key, endpoint, body, opts)` |

### Data Flow and Request Resolution
The `request` function resolves the final URL by checking if the `endpoint` is a full URL or a path. If it is a path, it prepends the `api_url` from the local configuration (defaulting to `https://api.brightdata.com`) [[src/utils/client.ts:92-95]]().

### Natural Language to Code: Request Lifecycle
This diagram maps the high-level request concepts to the specific internal functions and variables used in `src/utils/client.ts`.

"HTTP Request Lifecycle"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Initiate Request"]
        B["Handle Failures"]
        C["Process Response"]
    end

    subgraph "Code Entity Space"
        A --> R["request()"]
        R --> H["headers: Record<string, string>"]
        
        B --> TC["TRANSIENT_STATUSES"]
        TC --> CB["compute_backoff()"]
        CB --> S["sleep()"]
        
        C --> PH["pick_hint()"]
        PH --> EH["ERROR_HINTS"]
        C --> RB["raw_buffer logic"]
    end

    style R fill:none,stroke-width:2px
    style CB fill:none,stroke-width:2px
    style EH fill:none,stroke-width:2px
```
Sources: [[src/utils/client.ts:3-13]](), [[src/utils/client.ts:19-33]](), [[src/utils/client.ts:77-85]](), [[src/utils/client.ts:87-110]]()

---

## Retry Logic and Backoff

The client implements a retry mechanism for transient network errors and specific HTTP status codes defined in `TRANSIENT_STATUSES` (429, 500, 502, 503, 504) [[src/utils/client.ts:3-6]]().

### Exponential Backoff with Jitter
To prevent thundering herd problems, the client uses the `compute_backoff` function to calculate delays [[src/utils/client.ts:77-85]](). The delay is calculated as:
1.  **Exponential Base**: `base_ms * 2^attempt`, capped by `max_ms`.
2.  **Jitter**: A random value between 0 and 50% of the exponential base is added to 50% of the base [[src/utils/client.ts:82-84]]().

### Retry Configuration
The `Retry_config` object allows callers to customize the retry behavior per request [[src/utils/client.ts:42-47]]().

| Property | Default Value | Description |
| :--- | :--- | :--- |
| `max_attempts` | `3` | Maximum number of retry attempts [[src/utils/client.ts:4]](). |
| `base_ms` | `500` | Initial delay for the first retry [[src/utils/client.ts:5]](). |
| `max_ms` | `16,000` | Maximum delay ceiling for any retry [[src/utils/client.ts:6]](). |
| `on_retry` | `undefined` | Optional callback triggered before each retry attempt [[src/utils/client.ts:46]](). |

Sources: [[src/utils/client.ts:3-6]](), [[src/utils/client.ts:42-47]](), [[src/utils/client.ts:77-85]](), [[src/utils/client.ts:136-149]]()

---

## Error Handling and Hints

The client provides human-readable context for API errors through a tiered hinting system.

### ERROR_HINTS Map
A static map of standard HTTP status codes to actionable advice for the user [[src/utils/client.ts:8-13]]().
*   **401**: Suggests running `brightdata login`.
*   **403**: Points to zone permissions in the control panel.
*   **429**: Advises waiting due to rate limits.

### Body Hint Pattern Matching
Commands can pass custom `Body_hint` patterns via `Request_opts.hints`. The `pick_hint` function performs a regex test against the response body [[src/utils/client.ts:17-33]](). If a pattern matches, the custom hint overrides the default `ERROR_HINTS` [[src/utils/client.ts:28-32]]().

### Custom Bright Data Headers
The client checks for specific proprietary headers that contain detailed error messages from the Bright Data infrastructure [[src/utils/client.ts:122-125]]():
1.  `x-brd-error`
2.  `x-luminati-error`

If these headers are present, their values are thrown as the primary error message, bypassing standard body parsing [[src/utils/client.ts:124-125]]().

### Code Mapping: Error Resolution
"Error Resolution Logic"
```mermaid
graph TD
    subgraph "Error Sources"
        HE["HTTP Status Code"]
        HB["Response Body"]
        HH["x-brd-error Header"]
    end

    subgraph "Resolution Logic (src/utils/client.ts)"
        HH -->|"Present?"| TH["Throw immediately"]
        HE --> PH["pick_hint()"]
        HB --> PH
        PH -->|"Check opts.hints"| BH["Body_hint matching"]
        BH -->|"No Match"| EH["ERROR_HINTS lookup"]
    end

    subgraph "Final Output"
        EH --> AE["Api_error object"]
        BH --> AE
        AE --> FE["format_error()"]
    end
```
Sources: [[src/utils/client.ts:17-33]](), [[src/utils/client.ts:67-75]](), [[src/utils/client.ts:122-125]](), [[src/utils/client.ts:156-163]]()

---

## Response Processing

The `request` function handles different response formats based on the `Request_opts` and the `Content-Type` header [[src/utils/client.ts:126-135]]():

1.  **Raw Buffer**: If `opts.raw_buffer` is true, it returns a Node.js `Buffer` (used for screenshots/binary data) [[src/utils/client.ts:128-130]]().
2.  **JSON**: If the `content-type` includes `application/json`, it parses via `res.json()` [[src/utils/client.ts:132-133]]().
3.  **Text**: Defaults to `res.text()` for all other types [[src/utils/client.ts:134]]().

Sources: [[src/utils/client.ts:126-135]]()

---

# Page: Polling Engine

# Polling Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/utils/polling.test.ts](src/__tests__/utils/polling.test.ts)
- [src/utils/polling.ts](src/utils/polling.ts)

</details>



The Polling Engine is a core utility designed to handle asynchronous job tracking for Bright Data services that do not return immediate results. It provides a standardized mechanism for repeating requests until a specific terminal state is reached or a timeout occurs. This engine is primarily utilized by the `discover`, `pipelines`, and `scraper` commands to monitor long-running extraction jobs.

## Overview of `poll_until`

The central function of the polling engine is `poll_until`, defined in [src/utils/polling.ts:46-76](). It accepts a configuration object of type `Poll_opts<T>` and returns a `Poll_result<T>` containing the final data and the number of attempts made.

### Core Logic Flow
1.  **Initialization**: The engine determines the `interval_ms` (defaulting to 1000ms) and the `timeout_label` [src/utils/polling.ts:47-48]().
2.  **Execution Loop**: It enters a loop that iterates up to `timeout_seconds` times [src/utils/polling.ts:49]().
3.  **Fetch**: It executes the provided `fetch_once` callback [src/utils/polling.ts:51]().
4.  **Status Check**: It evaluates the status of the result using `get_status`. If the status is not found in the `running_statuses` array, the loop terminates and returns the result [src/utils/polling.ts:52-60]().
5.  **Feedback**: If the job is still running, it optionally triggers the `on_running` callback to update the UI (e.g., updating a spinner) [src/utils/polling.ts:61-69]().
6.  **Delay**: It pauses execution for the duration of `interval_ms` using a local `sleep` utility [src/utils/polling.ts:70]().
7.  **Timeout**: If the loop completes without reaching a terminal status, it throws a descriptive `Error` [src/utils/polling.ts:72-75]().

### Data Structures

| Type | Purpose | Key Properties |
| :--- | :--- | :--- |
| `Poll_opts<T>` | Configuration for the polling behavior | `timeout_seconds`, `fetch_once`, `get_status`, `running_statuses`, `on_running` |
| `Poll_result<T>` | The final output of a successful poll | `result`, `attempts`, `last_status` |
| `Poll_running_cb<T>` | Callback for intermediate updates | `attempt`, `timeout_seconds`, `status`, `result` |

**Sources:** [src/utils/polling.ts:1-22](), [src/utils/polling.ts:46-76]()

## Code Entity Mapping

The following diagrams bridge the gap between high-level polling concepts and the specific TypeScript entities implemented in the codebase.

### Polling Configuration and Result Mapping
This diagram shows how the `Poll_opts` interface structures the polling requirements.

```mermaid
graph TD
    subgraph "Input: Poll_opts<T>"
        A["fetch_once: () => Promise<T>"] --> B["poll_until"]
        C["running_statuses: string[]"] --> B
        D["get_status: (res: T) => string"] --> B
        E["on_running: Poll_running_cb"] --> B
    end

    B --> F["Loop Logic"]
    
    subgraph "Output: Poll_result<T>"
        F --> G["result: T"]
        F --> H["attempts: number"]
        F --> I["last_status: string"]
    end

    subgraph "Failure State"
        F --> J["Error: 'Timeout after...'"]
    end
```
**Sources:** [src/utils/polling.ts:8-22](), [src/utils/polling.ts:46-76]()

### Async Job Tracking Lifecycle
This diagram illustrates how the CLI commands use `poll_until` to track remote job statuses (e.g., in `pipelines` or `discover`).

```mermaid
sequenceDiagram
    participant C as CLI Command
    participant P as poll_until
    participant A as API Endpoint

    C->>P: Call with fetch_once and running_statuses
    loop Every interval_ms
        P->>A: Execute fetch_once()
        A-->>P: Return result <T>
        P->>P: get_status(result)
        alt status in running_statuses
            P->>C: Trigger on_running() callback
            P->>P: sleep(interval_ms)
        else status is terminal
            P-->>C: Return Poll_result<T>
        end
    end
    Note over P, A: If loop exceeds timeout_seconds, throw Error
```
**Sources:** [src/utils/polling.ts:46-76](), [src/__tests__/utils/polling.test.ts:41-59]()

## Timeout Management

The polling engine uses a dedicated utility, `parse_timeout`, to resolve how long the CLI should wait for a job.

### Resolution Priority
1.  **Explicit Flag**: A value passed directly to the function (usually from a CLI flag like `--timeout`).
2.  **Environment Variable**: `BRIGHTDATA_POLLING_TIMEOUT` [src/utils/polling.ts:31]().
3.  **Default**: `DEFAULT_TIMEOUT_SECONDS` which is set to 600 seconds (10 minutes) [src/utils/polling.ts:24](), [src/utils/polling.ts:34]().

The function ensures the timeout is a positive finite integer, using `Math.floor` to handle decimal inputs [src/utils/polling.ts:35-43]().

**Sources:** [src/utils/polling.ts:24-44](), [src/__tests__/utils/polling.test.ts:9-23]()

## Usage in Commands

Several core commands rely on this engine to manage their asynchronous nature:

*   **Discover**: Polls for AI-powered discovery results until the relevance ranking is complete.
*   **Pipelines**: Tracks managed dataset snapshots through statuses like `starting`, `building`, and `running` until they reach `ready`.
*   **Scraper Studio**: Used during the AI-Flow trigger-and-poll pattern and when monitoring custom collector jobs.

**Sources:** [src/__tests__/utils/polling.test.ts:41-59](), [src/utils/polling.ts:11-12]()

---

# Page: Output Formatting and UI Utilities

# Output Formatting and UI Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/utils/global-opts.test.ts](src/__tests__/utils/global-opts.test.ts)
- [src/__tests__/utils/help.test.ts](src/__tests__/utils/help.test.ts)
- [src/__tests__/utils/output.test.ts](src/__tests__/utils/output.test.ts)
- [src/utils/global-opts.ts](src/utils/global-opts.ts)
- [src/utils/help.ts](src/utils/help.ts)
- [src/utils/output.ts](src/utils/output.ts)
- [src/utils/spinner.ts](src/utils/spinner.ts)

</details>



This section covers the shared infrastructure for presenting data to the user, managing interactive UI elements like spinners, and ensuring consistent command-line option propagation across the Bright Data CLI.

## Output Serialization and Printing

The CLI provides a unified output system in `src/utils/output.ts` that handles multiple formats, file redirection, and terminal styling.

### Format Resolution
The CLI determines the output format based on a hierarchy of flags and file extensions:
1.  **Explicit Flag**: `--json` or `--pretty` overrides other settings [src/utils/output.ts:170-174]().
2.  **File Extension**: If `-o` or `--output` is provided, the CLI infers the format from the extension (e.g., `.csv`, `.md`, `.html`, `.json`) [src/utils/output.ts:175-179]().
3.  **TTY Detection**: If outputting to a terminal without specific flags, it defaults to `raw` (for strings) or `json` (for objects) [src/utils/output.ts:184-185]().

### Supported Formats
The `serialize` function converts data into the requested `Output_format` [src/utils/output.ts:152-166]().

| Format | Implementation Detail |
| :--- | :--- |
| `csv` | Converts arrays of objects into RFC 4180 compliant CSV. It performs a union of all keys across heterogeneous rows [src/utils/output.ts:94-108](). |
| `markdown` | Renders data as a GFM table. If the data is not tabular, it falls back to a fenced JSON block [src/utils/output.ts:113-125](). |
| `html` | Generates a standard `<table>` with escaped entities. Non-tabular data is wrapped in `<pre>` tags [src/utils/output.ts:134-150](). |
| `json` | Standard `JSON.stringify`. `pretty` uses 2-space indentation [src/utils/output.ts:153-156](). |

### Terminal Styling (ANSI)
The utility provides color helpers that automatically disable themselves if `stdout` is not a TTY to avoid polluting logs with escape codes [src/utils/output.ts:4-7]().
*   `success(msg)`: Green checkmark `✓` [src/utils/output.ts:14]().
*   `warn(msg)`: Yellow warning `⚠` [src/utils/output.ts:15]().
*   `info(msg)`: Dimmed text [src/utils/output.ts:16]().
*   `fail(msg)`: Red cross `✗` and calls `process.exit(1)` [src/utils/output.ts:17-18]().

**Sources:** [src/utils/output.ts:1-213](), [src/__tests__/utils/output.test.ts:7-156]()

---

## Global Option Propagation

The CLI uses a custom hook to solve the "Global vs Local Flag" problem inherent in the `commander` library. 

### The Propagation Problem
When an option like `-k` (API Key) is defined both globally (on the program) and locally (on a subcommand), `commander` only populates the specific instance where the flag was placed. If a user runs `brightdata -k KEY scrape`, the `scrape` command's local `apiKey` remains `undefined`, even though the global one is set.

### Implementation
`src/utils/global-opts.ts` provides `register_global_option_propagation`, which attaches a `preAction` hook to the main program [src/utils/global-opts.ts:32-37]().

#### Data Flow: Option Inheritance
Title: Global Option Propagation Logic
```mermaid
graph TD
    A["User Inputs Command"] --> B{"Is --api-key or --timing present?"}
    B -- "Yes, Global Position" --> C["Store in Program.opts()"]
    B -- "Yes, Local Position" --> D["Store in Subcommand.opts()"]
    C --> E["preAction Hook Triggered"]
    D --> E
    E --> F{"Does Subcommand have value?"}
    F -- "No" --> G["Copy Program value to Subcommand"]
    F -- "Yes" --> H["Keep Local Value (Local wins)"]
    G --> I["Execute Command Action"]
    H --> I
```
**Sources:** [src/utils/global-opts.ts:1-41](), [src/__tests__/utils/global-opts.test.ts:29-94]()

---

## UI Components: Spinner and Help

### Spinner Utility
The `src/utils/spinner.ts` utility provides a non-blocking visual indicator for long-running tasks (like AI scraping or dataset generation).
*   **TTY Awareness**: If the output is not a TTY, the spinner simply prints the message once to `stderr` and does not animate [src/utils/spinner.ts:11-15]().
*   **Animation**: Uses a 10-frame array `FRAMES` and `setInterval` at 80ms intervals [src/utils/spinner.ts:3-4]().
*   **Cleanup**: The `stop()` function clears the line using the ANSI escape code `\r\x1b[2K` before printing an optional final message [src/utils/spinner.ts:22-27]().

### Help and Examples
To maintain a consistent look for `--help` output, `src/utils/help.ts` provides helpers to attach example blocks.
*   **`add_examples`**: Appends a formatted "Examples" section to the end of a command's help text [src/utils/help.ts:16-17]().
*   **Formatting**: Examples are rendered with a `#` comment describing the action and a `$` prefix for the command itself [src/utils/help.ts:11-13]().

**Sources:** [src/utils/spinner.ts:1-33](), [src/utils/help.ts:1-21](), [src/__tests__/utils/help.test.ts:11-92]()

---

## System Mapping: UI and Logic Entities

Title: UI Utilities and Code Entity Mapping
```mermaid
graph LR
    subgraph "Terminal Output"
        T_STDOUT["stdout"]
        T_STDERR["stderr"]
    end

    subgraph "src/utils/output.ts"
        PRINT["print()"]
        TABLE["print_table()"]
        SERIAL["serialize()"]
        COLORS["green/red/yellow/dim"]
    end

    subgraph "src/utils/spinner.ts"
        SPIN["start()"]
        STOP["stop()"]
    end

    subgraph "src/utils/global-opts.ts"
        PROP["register_global_option_propagation()"]
        INHERIT["inherit_global_option()"]
    end

    PRINT --> SERIAL
    PRINT --> T_STDOUT
    TABLE --> T_STDOUT
    COLORS --> T_STDERR
    SPIN --> T_STDERR
    STOP --> T_STDERR
    PROP --> INHERIT
```

**Sources:** [src/utils/output.ts:1-213](), [src/utils/spinner.ts:1-33](), [src/utils/global-opts.ts:1-41]()

---

# Page: Data Extraction Commands

# Data Extraction Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/commands/budget.ts](src/commands/budget.ts)
- [src/index.ts](src/index.ts)

</details>



The Bright Data CLI provides four primary commands for extracting structured data from the web. These commands interface with different backend APIs optimized for specific scraping use cases, ranging from raw HTML extraction to AI-powered discovery and managed datasets.

Every extraction command follows a consistent execution pattern:
1.  **Zone Resolution**: The CLI identifies the appropriate proxy zone (e.g., `cli_unlocker` or `cli_serp`) from the user's account [src/commands/scrape.ts:74-85]().
2.  **Request Construction**: Parameters are mapped to specific API endpoints [src/commands/search.ts:77-101]().
3.  **Visual Feedback**: A terminal spinner provides real-time status during network operations [src/commands/discover.ts:133-134]().
4.  **Polling (Async Mode)**: For long-running jobs, the CLI uses a shared polling engine to track progress until completion [src/utils/polling.ts:25-45]().

### Extraction Command Suite

| Command | Backend Service | Primary Use Case |
| :--- | :--- | :--- |
| `scrape` | **Web Unlocker** | Bypassing bot detection and CAPTCHAs on specific URLs. |
| `search` | **SERP API** | Extracting structured results from Google, Bing, and Yandex. |
| `discover` | **Web Discovery** | Finding and ranking pages based on AI intent and relevance. |
| `pipelines` | **Web Scraper API** | High-volume extraction from 40+ pre-defined platforms. |

---

### 4.1 scrape — Web Unlocker
The `scrape` command is the entry point for the **Web Unlocker API**. It is designed to navigate anti-bot protections, solve CAPTCHAs, and handle JavaScript rendering automatically [src/commands/scrape.ts:15-18]().

*   **Core Function**: `handle_scrape` builds a POST request to the Unlocker endpoint, passing the target URL and headers [src/commands/scrape.ts:122-152]().
*   **Formats**: Supports `markdown` (default), `html`, `json`, and `screenshot` [src/commands/scrape.ts:23-28]().
*   **Geo-targeting**: Users can specify a country code via the `--country` flag to route the request through specific regional proxies [src/commands/scrape.ts:30-31]().

For implementation details on request building and screenshot handling, see **[scrape — Web Unlocker](#4.1)**.

**Sources:** [src/commands/scrape.ts:15-152](), [README.md:201-213]()

---

### 4.2 search — SERP API
The `search` command interfaces with the **SERP (Search Engine Results Page) API**. It translates natural language queries into structured search engine requests [src/commands/search.ts:17-20]().

*   **Engine Mapping**: Supports Google, Bing, and Yandex, mapping CLI flags to specific URL parameters like `uule` (location) or `tbm` (search type) [src/commands/search.ts:77-101]().
*   **Search Types**: Specialized parsers exist for `web`, `news`, `images`, and `shopping` results [src/commands/search.ts:25-28]().
*   **Tabular Rendering**: When not using JSON output, the CLI uses specialized renderers like `print_news_table` to display results cleanly in the terminal [src/commands/search.ts:152-198]().

For details on parameter mapping and result parsing, see **[search — SERP API](#4.2)**.

**Sources:** [src/commands/search.ts:17-198](), [README.md:220-231]()

---

### 4.3 discover — AI-Powered Web Discovery
The `discover` command uses AI to find web pages that match a specific intent. Unlike a standard search, it ranks results by a `relevance_score` and can optionally return full page content [src/commands/discover.ts:15-20]().

*   **AI Intent**: The `handle_discover` function sends the query to the Discovery API, which performs intent ranking [src/commands/discover.ts:117-140]().
*   **Async Polling**: Discovery jobs are often asynchronous; the CLI uses `poll_until` to wait for the AI to finish processing the results [src/commands/discover.ts:142-155]().
*   **Filtering**: Supports temporal filters (e.g., "last 24 hours") and geo-restrictions [src/commands/discover.ts:35-45]().

For details on the polling logic and relevance scoring, see **[discover — AI-Powered Web Discovery](#4.3)**.

**Sources:** [src/commands/discover.ts:15-155](), [src/utils/polling.ts:25-45](), [README.md:238-251]()

---

### 4.4 pipelines — Managed Dataset Scraping
The `pipelines` command (also referred to as `dataset`) triggers managed scraping jobs for 40+ supported platforms like Amazon, LinkedIn, and TikTok [src/commands/dataset.ts:12-16]().

*   **Platform Registry**: The CLI maintains a `DATASET_IDS` map to validate supported platforms [src/commands/dataset.ts:18-62]().
*   **Lifecycle Management**: Jobs move through states: `starting` → `building` → `running` → `ready` [src/commands/dataset.ts:165-175]().
*   **Output Formats**: Supports `json`, `csv`, `ndjson`, and `jsonl` for large-scale data ingestion [src/commands/dataset.ts:75-78]().

For details on the snapshot lifecycle and platform-specific input building, see **[pipelines — Managed Dataset Scraping](#4.4)**.

**Sources:** [src/commands/dataset.ts:12-175](), [README.md:315-328]()

---

### System Architecture: Extraction Flow

The following diagram illustrates how natural language commands are translated into API requests through shared internal utilities.

**Data Extraction Request Flow**
```mermaid
graph TD
    User["User Terminal"] -- "brightdata <cmd> <url/query>" --> Commander["Commander.js (src/index.ts)"]
    
    subgraph Commands ["Command Handlers (src/commands/)"]
        Commander --> Scrape["scrape.ts: handle_scrape"]
        Commander --> Search["search.ts: handle_search"]
        Commander --> Discover["discover.ts: handle_discover"]
        Commander --> Pipelines["dataset.ts: handle_pipelines"]
    end

    subgraph Utils ["Shared Utilities (src/utils/)"]
        Scrape & Search & Discover & Pipelines --> Auth["auth.ts: ensure_authenticated"]
        Scrape & Search & Discover & Pipelines --> Client["client.ts: request/post"]
        Discover & Pipelines --> Polling["polling.ts: poll_until"]
    end

    Client -- "HTTP API Call" --> BRD_API["Bright Data Cloud APIs"]
    BRD_API -- "Response Data" --> Client
    Client --> Output["output.ts: print/print_table"]
    Output --> User
```
**Sources:** [src/index.ts:39-53](), [src/utils/client.ts:10-40](), [src/utils/auth.ts:10-25](), [src/utils/output.ts:15-30]()

### Entity Mapping: CLI to Code

This table bridges the high-level command names to their primary implementation entities within the codebase.

| CLI Command | Code Entry Point | Main Logic Function | Primary Utility Dependency |
| :--- | :--- | :--- | :--- |
| `scrape` | `scrape_command` [src/commands/scrape.ts:106]() | `handle_scrape` [src/commands/scrape.ts:122]() | `build_request` [src/commands/scrape.ts:111]() |
| `search` | `search_command` [src/commands/search.ts:107]() | `handle_search` [src/commands/search.ts:118]() | `build_url` [src/commands/search.ts:77]() |
| `discover` | `discover_command` [src/commands/discover.ts:101]() | `handle_discover` [src/commands/discover.ts:117]() | `poll_until` [src/utils/polling.ts:25]() |
| `pipelines` | `pipelines_command` [src/commands/dataset.ts:108]() | `handle_pipelines` [src/commands/dataset.ts:124]() | `build_input` [src/commands/dataset.ts:84]() |

**Sources:** [src/commands/scrape.ts](), [src/commands/search.ts](), [src/commands/discover.ts](), [src/commands/dataset.ts](), [src/utils/polling.ts]()

---

# Page: scrape — Web Unlocker

# scrape — Web Unlocker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/scrape.test.ts](src/__tests__/commands/scrape.test.ts)
- [src/commands/scrape.ts](src/commands/scrape.ts)
- [src/types/scrape.ts](src/types/scrape.ts)

</details>



The `scrape` command provides a command-line interface to the **Bright Data Web Unlocker API**. It allows users to extract data from any URL while automatically handling proxy rotation, browser fingerprinting, and CAPTCHA solving. The command supports various output formats including HTML, Markdown, and visual screenshots.

### Data Flow Overview

The following diagram illustrates the transformation of CLI flags into an API request and the subsequent handling of different response types.

**Logic Flow: CLI to Web Unlocker API**
```mermaid
graph TD
    subgraph "CLI Entry"
        A["scrape_command"] --> B["handle_scrape"]
    end

    subgraph "Resolution & Validation"
        B --> C["ensure_authenticated"]
        B --> D["resolve(BRIGHTDATA_UNLOCKER_ZONE)"]
        D -- "null" --> E["fail() & exit"]
    end

    subgraph "Request Construction"
        B --> F["build_request"]
        F --> G["Scrape_request Object"]
    end

    subgraph "API Execution"
        G --> H["post('/request')"]
        H --> I{Response Type?}
    end

    subgraph "Output Handling"
        I -- "async: true" --> J["Print Response ID"]
        I -- "format: screenshot" --> K["fs.writeFileSync(binary)"]
        I -- "format: json/md/html" --> L["print() to stdout"]
    end

    style E stroke-dasharray: 5 5
```

**Sources:** [src/commands/scrape.ts:43-92](), [src/commands/scrape.ts:94-106]()

---

### Command Implementation

The `scrape` command is defined using the `commander` library. It accepts a mandatory `<url>` argument and several optional flags for geo-targeting and formatting.

#### Zone Resolution
The CLI determines which Web Unlocker zone to use by checking sources in the following priority:
1. The `--zone` CLI flag.
2. The `BRIGHTDATA_UNLOCKER_ZONE` environment variable.
3. The `default_zone_unlocker` value in the local config file.

If no zone is resolved, the command terminates with an error message [src/commands/scrape.ts:45-54]().

#### Request Mapping
The `build_request` function [src/commands/scrape.ts:19-41]() maps CLI `Scrape_opts` to the `Scrape_request` schema required by the API.

| CLI Option | API Field | Description |
| :--- | :--- | :--- |
| `<url>` | `url` | The target website address. |
| `--country` | `country` | ISO code for geo-targeting (e.g., `us`, `de`) [src/commands/scrape.ts:36-37](). |
| `--async` | `async` | Returns a `response_id` immediately instead of waiting for the crawl [src/commands/scrape.ts:38-39](). |
| `--format` | `format` / `data_format` | Determines how the API processes the page. |

**Sources:** [src/commands/scrape.ts:19-41](), [src/types/scrape.ts:3-10]()

---

### Format vs. Data Format

The CLI distinguishes between the API's transport `format` (how the response is wrapped) and the `data_format` (how the content is rendered).

| User Format (`-f`) | `req.format` | `req.data_format` | CLI Output Behavior |
| :--- | :--- | :--- | :--- |
| `markdown` | `raw` | `markdown` | Prints text to stdout (Default). |
| `html` | `raw` | *undefined* | Prints raw HTML to stdout. |
| `json` | `json` | *undefined* | Prints JSON object with headers/status/body. |
| `screenshot` | `raw` | `screenshot` | Writes binary buffer to file [src/commands/scrape.ts:72-78](). |

**Code Entity Relationship**
```mermaid
classDiagram
    class Scrape_opts {
        +String format
        +String country
        +Boolean async
        +String output
    }
    class Scrape_request {
        +String zone
        +String url
        +String format
        +String data_format
        +Boolean async
    }
    class handle_scrape {
        <<function>>
        +api_key
        +zone
    }
    
    Scrape_opts ..> handle_scrape : "Passed to"
    handle_scrape --> build_request : "Calls"
    build_request ..> Scrape_request : "Returns"
```

**Sources:** [src/commands/scrape.ts:19-41](), [src/types/scrape.ts:1-10]()

---

### Special Handling

#### Binary Data (Screenshots)
When the format is set to `screenshot`, the `handle_scrape` function passes `raw_buffer: true` to the HTTP `post` utility [src/commands/scrape.ts:63](). This prevents the client from attempting to parse the response as a string or JSON. The resulting buffer is then written to the local filesystem (defaulting to `screenshot.png`) using `fs.writeFileSync` [src/commands/scrape.ts:75]().

#### Async Mode
If `--async` is enabled, the API returns a `Scrape_async_response` containing a `response_id` [src/types/scrape.ts:18-20](). The CLI stops the spinner and reports this ID to the user, who can later retrieve the result via the Bright Data API or Dashboard [src/commands/scrape.ts:66-71]().

#### Geo-Targeting and Mobile
- **Country:** The `--country` flag allows users to specify an ISO country code, which the Web Unlocker uses to route the request through a peer in that specific region [src/commands/scrape.ts:99]().
- **Mobile:** The `--mobile` flag triggers the use of mobile User-Agents to retrieve mobile-specific layouts [src/commands/scrape.ts:101]().

**Sources:** [src/commands/scrape.ts:59-91](), [src/types/scrape.ts:18-20](), [src/__tests__/commands/scrape.test.ts:93-100]()

---

# Page: search — SERP API

# search — SERP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [src/__tests__/commands/search.test.ts](src/__tests__/commands/search.test.ts)
- [src/__tests__/commands/status.test.ts](src/__tests__/commands/status.test.ts)
- [src/__tests__/commands/version.test.ts](src/__tests__/commands/version.test.ts)
- [src/__tests__/utils/config.test.ts](src/__tests__/utils/config.test.ts)
- [src/commands/search.ts](src/commands/search.ts)
- [src/types/search.ts](src/types/search.ts)

</details>



The `search` command provides a command-line interface to the Bright Data SERP (Search Engine Results Page) API. It allows users to perform queries against major search engines (Google, Bing, Yandex) and receive structured data or formatted reports directly in the terminal.

## Implementation Overview

The search functionality is primarily implemented in `src/commands/search.ts`. It maps CLI flags to search engine-specific URL parameters, dispatches requests via the shared HTTP client, and renders the results based on the requested output format (Table, JSON, or Markdown).

### Data Flow

The following diagram illustrates the lifecycle of a `search` command execution:

**Search Command Data Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        A["search_command (Commander)"] --> B["handle_search"]
    end

    subgraph "Configuration & Auth"
        B --> C["ensure_authenticated"]
        B --> D["resolve Zone"]
    end

    subgraph "URL Construction"
        B --> E["build_url"]
        E --> F["ENGINE_URLS Map"]
        E --> G["SEARCH_TYPE_PARAMS Map"]
    end

    subgraph "Execution"
        B --> H["post (HTTP Client)"]
        H --> I["SERP API Endpoint (/request)"]
    end

    subgraph "Rendering"
        I --> J{Output Type?}
        J -- "JSON/Pretty" --> K["print (raw)"]
        J -- "Google Table" --> L["print_google_table"]
        J -- "News/Images/Shopping" --> M["Specialized Renderers"]
        J -- "Markdown/Other" --> N["format_markdown"]
    end
```
**Sources:** [src/commands/search.ts:191-240](), [src/commands/search.ts:29-75]()

## Key Functions

### `handle_search`
The main entry point for the command. It performs the following sequence:
1.  **Authentication**: Validates the API key using `ensure_authenticated` [src/commands/search.ts:192]().
2.  **Zone Resolution**: Resolves the proxy zone to use. It checks `BRIGHTDATA_SERP_ZONE` first, then falls back to `BRIGHTDATA_UNLOCKER_ZONE` if the primary is not set [src/commands/search.ts:193-196]().
3.  **URL Building**: Calls `build_url` to generate the target search engine URL with appropriate parameters [src/commands/search.ts:212-213]().
4.  **Request**: Sends a POST request to the `/request` endpoint with the zone and search URL [src/commands/search.ts:214-222]().
5.  **Output**: Determines whether to print a table, raw JSON, or Markdown based on the engine and user flags [src/commands/search.ts:223-239]().

### `build_url`
Maps abstract search options to specific query parameters for Google, Bing, and Yandex.
*   **Google**: Uses `gl` for country, `hl` for language, and `start` for pagination [src/commands/search.ts:42-58]().
*   **Bing**: Uses `cc` for country, `setLang` for language, and `first` for pagination [src/commands/search.ts:44-61]().
*   **brd_json**: If the CLI needs to parse the results (e.g., for table rendering), it appends `brd_json=1` to the search URL to instruct the SERP API to return structured data instead of HTML [src/commands/search.ts:38-39]().

**Sources:** [src/commands/search.ts:29-75]()

## Search Types and Parameters

The CLI supports four specific search types, mapped via the `SEARCH_TYPE_PARAMS` constant:

| Type | Parameter | Description |
| :--- | :--- | :--- |
| `web` | (None) | Standard organic search results. |
| `news` | `tbm=nws` | Google News search. |
| `images` | `tbm=isch` | Google Images search. |
| `shopping` | `udm=28` | Google Shopping search. |

**Sources:** [src/commands/search.ts:23-27](), [src/types/search.ts:3-3]()

## Table Renderers

When `engine` is `google` and no specific output file or JSON flag is provided, the CLI uses specialized table renderers to display results in a human-readable format.

*   **`print_google_table`**: Displays organic results (rank, title, url, description) [src/commands/search.ts:175-189]().
*   **`print_news_table`**: Displays news articles (rank, title, source, date) [src/commands/search.ts:124-139]().
*   **`print_shopping_table`**: Displays product info (rank, title, price, shop, rating) [src/commands/search.ts:141-157]().
*   **`print_images_table`**: Displays image metadata (title, source, image URL) [src/commands/search.ts:159-173]().

## Code Entity Mapping

The following diagram maps the CLI's conceptual options to the internal TypeScript types and functions.

**Natural Language to Code Entity Mapping**
```mermaid
classDiagram
    class SearchCLI {
        --engine google|bing|yandex
        --type news|images|shopping
        --country US
        --device mobile
    }
    class Search_opts {
        +engine: string
        +country: string
        +type: string
        +device: string
    }
    class Search_response {
        +general: Search_general
        +organic: Organic_result[]
        +news: News_result[]
        +shopping: Shopping_result[]
    }
    
    SearchCLI ..> Search_opts : "Parses flags into"
    Search_opts ..> build_url : "Input for URL params"
    build_url ..> Search_response : "Result of API call"
    Search_response ..> print_table : "Formatted via"
```
**Sources:** [src/types/search.ts:52-82](), [src/commands/search.ts:29-34]()

## Zone Resolution Logic

Zone resolution follows a strict priority chain to ensure the command can run with minimal configuration:
1.  **CLI Flag**: `--zone <name>`
2.  **SERP Env Var**: `BRIGHTDATA_SERP_ZONE`
3.  **SERP Config**: `default_zone_serp` (set via `brightdata config set`)
4.  **Unlocker Env Var**: `BRIGHTDATA_UNLOCKER_ZONE`
5.  **Unlocker Config**: `default_zone_unlocker`

If none of these are found, the command calls `fail()` with a descriptive error message explaining how to configure a zone.

**Sources:** [src/commands/search.ts:193-208](), [src/__tests__/commands/search.test.ts:48-53]()

---

# Page: discover — AI-Powered Web Discovery

# discover — AI-Powered Web Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/discover.test.ts](src/__tests__/commands/discover.test.ts)
- [src/commands/discover.ts](src/commands/discover.ts)
- [src/types/discover.ts](src/types/discover.ts)

</details>



The `discover` command provides an interface to Bright Data's AI-driven web discovery engine. Unlike traditional search, it uses natural language intent to rank and filter results based on their relevance to a specific goal. The command operates asynchronously, triggering a discovery task and polling for results until completion.

## Command Architecture

The discovery process is implemented in `src/commands/discover.ts` and follows a trigger-and-poll pattern. It interacts with the `/discover` endpoint of the Bright Data API.

### Logic Flow

The `handle_discover` function orchestrates the lifecycle of a discovery request:
1.  **Authentication**: Validates credentials via `ensure_authenticated` [src/commands/discover.ts:94-94]().
2.  **Request Construction**: Converts CLI options into a `Discover_request` object using `build_request` [src/commands/discover.ts:102-102]().
3.  **Task Triggering**: Sends a `POST` request to `/discover`. The API returns a `task_id` [src/commands/discover.ts:105-111]().
4.  **Async Polling**: Utilizes the global `poll_until` utility to query the task status until it leaves the `processing` state [src/commands/discover.ts:121-137]().
5.  **Result Rendering**: Formats the final `Discover_result[]` as either a terminal table, JSON, or a Markdown file depending on user flags [src/commands/discover.ts:150-155]().

### Intent and Relevance Ranking
A key feature of the discovery engine is the `intent` parameter. While `query` defines the search terms, `intent` provides the AI with context to calculate the `relevance_score` (a float between 0 and 1) for each result [src/types/discover.ts:21-27]().

### Implementation Diagram: Command Execution
This diagram bridges the CLI user input to the internal asynchronous handling logic.

"Discovery Command Flow"
```mermaid
graph TD
    User["User Input: brightdata discover"] --> CMD["discover_command (Commander)"]
    CMD --> HD["handle_discover()"]
    HD --> BR["build_request()"]
    BR --> POST["post('/discover')"]
    POST --> TID{"task_id received?"}
    TID -- No --> FAIL["fail() & exit"]
    TID -- Yes --> POLL["poll_until()"]
    
    subgraph PollingLoop ["Polling Mechanism"]
        POLL --> GET["get('/discover?task_id=...')"]
        GET --> STATUS{"status == 'processing'?"}
        STATUS -- Yes --> GET
        STATUS -- No --> DONE["Return Discover_poll_response"]
    end
    
    DONE --> OUT{"Output Format?"}
    OUT -- TTY --> PDT["print_discover_table()"]
    OUT -- JSON --> PRINT["print(json)"]
    OUT -- Markdown --> FM["format_markdown()"]
    
    PDT --> End["Terminal Table Output"]
    PRINT --> End
    FM --> End
```
Sources: [src/commands/discover.ts:93-161](), [src/commands/discover.ts:163-184]()

## Key Functions and Data Structures

### Request Building (`build_request`)
The `build_request` function maps `Discover_opts` (camelCase CLI flags) to `Discover_request` (snake_case API fields). It handles type conversions, such as parsing the `numResults` string into a number and splitting `filterKeywords` by commas [src/commands/discover.ts:19-44]().

| CLI Option | API Field | Description |
| :--- | :--- | :--- |
| `--intent` | `intent` | AI context for ranking results |
| `--country` | `country` | ISO code (e.g., "US") |
| `--filter-keywords` | `filter_keywords` | Array of required strings in result |
| `--include-content` | `include_content` | Returns full page content in Markdown |
| `--start-date` | `start_date` | YYYY-MM-DD temporal filter |

Sources: [src/commands/discover.ts:19-44](), [src/types/discover.ts:1-14]()

### Result Polling (`poll_until`)
The command uses `RUNNING_STATUSES = ['processing']` to define the busy state [src/commands/discover.ts:17-17](). The `extract_status` helper safely retrieves the status string from the API response for the polling engine [src/commands/discover.ts:87-91]().

Sources: [src/commands/discover.ts:121-137](), [src/utils/polling.ts:1-20]()

### Formatting and Display
The CLI provides three primary ways to view discovery data:
1.  **Table View**: `print_discover_table` slices titles and URLs for terminal fit and converts `relevance_score` to a percentage string (e.g., `0.982` -> `98.2%`) [src/commands/discover.ts:72-85]().
2.  **Markdown View**: `format_markdown` generates a structured document. If `include_content` was requested, the full scraped text is appended to each result entry [src/commands/discover.ts:46-70]().
3.  **JSON View**: The raw `Discover_poll_response` is passed to the global `print` utility [src/commands/discover.ts:152-152]().

### Code Entity Mapping
This diagram maps the CLI configuration to the TypeScript types and API communication methods.

"Entity Mapping"
```mermaid
class diagram
    class Discover_opts {
        +intent: string
        +country: string
        +includeContent: boolean
        +json: boolean
    }
    class Discover_request {
        +query: string
        +intent: string
        +include_content: boolean
    }
    class Discover_result {
        +link: string
        +title: string
        +relevance_score: number
        +content: string
    }
    
    Discover_opts ..> Discover_request : "build_request() transforms"
    Discover_request --o "POST /discover" : "Payload"
    "GET /discover?task_id" --o Discover_poll_response : "Response"
    Discover_poll_response *-- Discover_result : "Contains list of"
```
Sources: [src/types/discover.ts:1-60](), [src/commands/discover.ts:19-44]()

## Data Flow: Polling and Temporal Filters

When a user provides `--start-date` or `--end-date`, these are passed as strings to the API to filter results by the time they were last updated or indexed [src/commands/discover.ts:39-42]().

During polling, the `on_running` callback prints the current status and attempt count to `stderr` to avoid polluting `stdout` if the user is piping output to another process [src/commands/discover.ts:131-136]().

Sources: [src/commands/discover.ts:119-120](), [src/commands/discover.ts:131-137]()

---

# Page: pipelines — Managed Dataset Scraping

# pipelines — Managed Dataset Scraping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/dataset.test.ts](src/__tests__/commands/dataset.test.ts)
- [src/commands/dataset.ts](src/commands/dataset.ts)
- [src/commands/init.ts](src/commands/init.ts)
- [src/types/dataset.ts](src/types/dataset.ts)

</details>



The `pipelines` command provides access to Bright Data’s managed Dataset Marketplace. Unlike the `scrape` command which interacts with the Web Unlocker, `pipelines` triggers asynchronous scraping jobs against pre-defined platform schemas (e.g., Amazon, LinkedIn, TikTok). The CLI handles the full lifecycle: triggering the snapshot, polling for completion, and downloading the resulting dataset.

## Command Implementation

The command is defined in `src/commands/dataset.ts` as `pipelines_command` [src/commands/dataset.ts:254-282](). It supports a primary action (either a specific dataset type or the keyword `list`) followed by variable parameters required by that specific dataset's schema.

### Supported Platforms (DATASET_IDS)
The CLI maintains a hardcoded map of 43 supported platforms to their internal Bright Data Dataset IDs [src/commands/dataset.ts:19-63]().

| Platform | Dataset ID |
| :--- | :--- |
| `amazon_product` | `gd_l7q7dkf244hwjntr0` |
| `linkedin_person_profile` | `gd_l1viktl72bvl7bjuj0` |
| `instagram_posts` | `gd_lk5ns7kz21pck8jpis` |
| `google_maps_reviews` | `gd_luzfs1dn2oa0teb81` |
| `tiktok_shop` | `gd_m45m1u911dsa4274pi` |

*Note: The full list includes 43 entries covering social media, e-commerce, and business directories.*

**Sources:** [src/commands/dataset.ts:19-63](), [src/commands/dataset.ts:254-282]()

---

## Technical Data Flow

The `handle_pipelines` function manages the execution flow [src/commands/dataset.ts:203-252](). It differentiates between listing available types and executing a scraping job.

### Logic Flow: Natural Language to Code Entity
This diagram maps the user's intent to the internal functions and API endpoints used during a pipeline execution.

```mermaid
graph TD
    User["User runs 'brightdata pipelines amazon_product'"] --> Handle["handle_pipelines()"]
    Handle --> Resolve["resolve_dataset_type()"]
    Resolve --> Factory["build_input() factory"]
    Factory --> Trigger["POST /datasets/v3/trigger"]
    Trigger --> Polling["poll_until() status loop"]
    Polling --> Status["GET /datasets/v3/snapshot/:id"]
    Status --> Ready{"Status == 'ready'?"}
    Ready -- No --> Polling
    Ready -- Yes --> Download["GET /datasets/v3/snapshot/:id/download"]
    Download --> Output["strip_nulls() & print()"]
```
**Sources:** [src/commands/dataset.ts:15-17](), [src/commands/dataset.ts:122-201](), [src/commands/dataset.ts:203-252]()

---

## Input Construction (`build_input`)

Because different datasets require different parameters (e.g., a search keyword vs. a profile URL), the `build_input` factory function [src/commands/dataset.ts:122-201]() maps positional CLI arguments to the JSON body required by the API.

*   **Amazon Product Search**: Maps `params[0]` to `keyword` and `params[1]` to `url` [src/commands/dataset.ts:124-137]().
*   **LinkedIn People Search**: Maps three parameters to `url`, `first_name`, and `last_name` [src/commands/dataset.ts:138-152]().
*   **Default Behavior**: For datasets not explicitly handled in the factory, the CLI assumes a single `url` parameter [src/commands/dataset.ts:198-200]().

**Sources:** [src/commands/dataset.ts:122-201]()

---

## Snapshot Lifecycle and Polling

The CLI uses the `poll_until` utility to track the asynchronous progress of the dataset generation.

### Lifecycle States
The `RUNNING_STATUSES` constant [src/commands/dataset.ts:17]() defines the states where the CLI continues to wait:
1.  `starting`: Job initialized.
2.  `building`: Scrapers are being deployed.
3.  `running`: Data is actively being collected.

Once the status reaches `ready`, the polling loop terminates and the download begins [src/commands/dataset.ts:233-241]().

### API Interaction
1.  **Trigger**: A `POST` request to `TRIGGER_ENDPOINT` (`/datasets/v3/trigger`) with the `dataset_id` and `inputs` [src/commands/dataset.ts:15, 218-223]().
2.  **Monitor**: Periodic `GET` requests to `SNAPSHOT_ENDPOINT` (`/datasets/v3/snapshot`) using the `snapshot_id` [src/commands/dataset.ts:16, 227-231]().

**Sources:** [src/commands/dataset.ts:15-17](), [src/commands/dataset.ts:227-241](), [src/types/dataset.ts:17-21]()

---

## Data Transformation and Output

### `strip_nulls` Utility
Managed datasets often return sparse objects. The `strip_nulls` function [src/commands/dataset.ts:70-98]() recursively traverses the resulting JSON and removes keys with `null` values to provide a cleaner output for the user.

### Output Formats
The CLI supports four formats for dataset delivery, validated by `resolve_format` [src/commands/dataset.ts:111-120]():
*   `json` (Default)
*   `csv`
*   `ndjson`
*   `jsonl`

### Code Entity Association
This diagram associates the CLI's internal logic components with the specific code symbols and types.

```mermaid
classDiagram
    class DatasetCommand {
        +DATASET_IDS Map
        +handle_pipelines(type, params, opts)
        +build_input(type, params)
    }
    class APIEndpoints {
        +TRIGGER_ENDPOINT: /datasets/v3/trigger
        +SNAPSHOT_ENDPOINT: /datasets/v3/snapshot
    }
    class DataProcessing {
        +strip_nulls(data)
        +resolve_format(raw)
    }
    class Types {
        +Webdata_format
        +Trigger_response
        +Snapshot_meta
    }
    DatasetCommand ..> APIEndpoints : calls
    DatasetCommand ..> DataProcessing : cleans output
    DatasetCommand ..> Types : implements
```

**Sources:** [src/commands/dataset.ts:68-98](), [src/commands/dataset.ts:111-120](), [src/types/dataset.ts:1-29]()

---

# Page: Scraper Studio (DCA)

# Scraper Studio (DCA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/commands/scraper.ts](src/commands/scraper.ts)
- [src/types/scraper.ts](src/types/scraper.ts)

</details>



Scraper Studio (also referred to as DCA, or Data Collector Automation) is the AI-powered subsystem of the Bright Data CLI that enables users to generate, execute, and maintain custom web scrapers using natural language descriptions. Unlike the static `pipelines` command, Scraper Studio dynamically builds scraping logic (templates) tailored to specific target sites.

## Overview

The Scraper Studio lifecycle consists of four primary phases managed via the `brightdata scraper` command group. The system follows a **Collector/DCA model** where a "Collector" entity acts as the container for scraping logic, delivery settings, and versioned templates.

| Phase | Command | Primary API Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Create** | `scraper create` | `/dca/collector` | Generates a new scraper template from a URL and description using AI. |
| **Run** | `scraper run` | `/dca/crawl` / `/dca/trigger` | Executes a scraper against one or more URLs in synchronous or batch mode. |
| **Heal** | `scraper heal` | `refactor_template` | Uses AI to fix broken selectors or logic in an existing scraper. |
| **Approve** | `scraper approve` | `resume_automation_job` | Manually commits or discards changes proposed during a "Heal" operation. |

### System Architecture
The following diagram illustrates the relationship between CLI commands and the underlying DCA API entities.

**DCA Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Extract prices from example.com'"]
    end

    subgraph "CLI Entity Space (src/commands/scraper.ts)"
        CMD_Create["handle_create_scraper"]
        CMD_Run["handle_run_scraper"]
        CMD_Heal["handle_heal_scraper"]
    end

    subgraph "Code Entity Space (src/types/scraper.ts)"
        Collector["Create_template_response (Collector ID)"]
        Template["Ai_progress_response (Template Logic)"]
        Job["Trigger_immediate_response (Execution Job)"]
    end

    UserPrompt --> CMD_Create
    CMD_Create --> Collector
    Collector --> Template
    CMD_Run --> Job
    CMD_Heal --> Template
```

Sources: [src/commands/scraper.ts:1-76](), [src/types/scraper.ts:10-40]()

---

## 5.1 Scraper Create and AI Flow
The creation process is an asynchronous "trigger-and-poll" flow. The CLI first creates a "stub" collector and then triggers an AI automation job to generate the scraping template.

- **Triggering:** The CLI sends a `Trigger_ai_request` containing the target URL and description [src/types/scraper.ts:23-26]().
- **Polling:** It uses `poll_until` to track the `Ai_progress_response` until the status reaches `done` [src/commands/scraper.ts:52-53]().
- **Error Handling:** The system includes specific handling for `429` errors (AI-Flow parallel-job cap) with exponential backoff using `AI_TRIGGER_RETRY_BASE_MS` [src/commands/scraper.ts:74-76]().

For details, see [Scraper Create and AI Flow](#5.1).

Sources: [src/commands/scraper.ts:126-154](), [src/commands/scraper.ts:189-197]()

---

## 5.2 Scraper Run
Running a scraper supports three execution modes depending on the volume of data and urgency. The CLI automatically resolves inputs from positional arguments, the `--urls` flag, or local files.

- **Execution Modes:**
    - **Sync:** Uses `/dca/crawl` for immediate, blocking results [src/commands/scraper.ts:59]().
    - **Immediate:** Uses `/dca/trigger_immediate` for async execution [src/commands/scraper.ts:57]().
    - **Batch:** Uses `/dca/trigger` for high-volume jobs [src/commands/scraper.ts:60]().
- **Automatic Fallback:** If a realtime job exceeds limits (e.g., `realtime job limit`), the CLI can transition the request to batch mode [src/commands/scraper.ts:72]().

For details, see [Scraper Run](#5.2).

Sources: [src/commands/scraper.ts:57-61](), [src/types/scraper.ts:79-92]()

---

## 5.3 Scraper Heal and Approve
When a website's structure changes, the "Heal" flow allows the AI to refactor the template. This process introduces a safety gate where changes are not applied until approved.

- **Healing:** Initiates a `refactor_template` request. The AI generates a diff which is summarized for the user [src/commands/scraper.ts:62](), [src/commands/scraper.ts:110-119]().
- **Approval Gate:** If the status is `pending_answer`, the scraper enters an `AWAITING_APPROVAL` state [src/commands/scraper.ts:54-55]().
- **Resolution:** The `approve` command uses `resume_automation_job` to either `commit` the new template or `discard` it [src/commands/scraper.ts:56]().

For details, see [Scraper Heal and Approve](#5.3).

Sources: [src/commands/scraper.ts:88-102](), [src/types/scraper.ts:104-120]()

---

## Technical Reference Summary

**DCA State Machine**
```mermaid
stateDiagram-v2
    [*] --> Creating: scraper create
    Creating --> Ready: AI Flow Done
    Ready --> Running: scraper run
    Running --> Ready: Job Finished
    Ready --> Healing: scraper heal
    Healing --> AwaitingApproval: status == pending_answer
    AwaitingApproval --> Ready: scraper approve (commit)
    AwaitingApproval --> Ready: scraper approve (discard)
```

Sources: [src/commands/scraper.ts:48-68](), [src/types/scraper.ts:33-39]()

---

# Page: Scraper Create and AI Flow

# Scraper Create and AI Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/scraper.test.ts](src/__tests__/commands/scraper.test.ts)
- [src/commands/scraper.ts](src/commands/scraper.ts)
- [src/types/scraper.ts](src/types/scraper.ts)

</details>



The `scraper create` command initiates the AI-driven generation of a custom scraper (Collector) in the Bright Data Scraper Studio (DCA). This process involves a multi-stage "Trigger-and-Poll" pattern where the CLI requests a new scraper template and then monitors an asynchronous AI job that writes the scraping logic based on a provided URL and description.

## AI Flow Architecture

The creation process follows a specific sequence of API interactions to transition from a natural language description to a functional scraper template.

### Data Flow Diagram: Natural Language to Code Entity

This diagram maps the CLI's internal functions and types to the external API entities and states involved in the AI Flow.

```mermaid
graph TD
    subgraph "CLI Command Space"
        CMD["handle_create_scraper"]
        BTR["build_template_request"]
        BAR["build_ai_request"]
        POL["poll_until (AI Progress)"]
    end

    subgraph "Bright Data API (DCA)"
        COL["/dca/collector (Collector Stub)"]
        TRG["/dca/collector/:id/automate_template (AI Trigger)"]
        PRG["/dca/collector/:id/automate_template/progress (Polling)"]
    end

    subgraph "Data Entities"
        TReq["Create_template_request"]
        AReq["Trigger_ai_request"]
        AEnv["Create_envelope"]
    end

    CMD --> BTR
    BTR --> TReq
    TReq -- "POST" --> COL
    COL -- "id" --> CMD
    CMD --> BAR
    BAR --> AReq
    AReq -- "POST" --> TRG
    TRG -- "queued: true" --> CMD
    CMD --> POL
    POL -- "GET" --> PRG
    PRG -- "status: done" --> CMD
    CMD --> AEnv
```
**Sources:** [src/commands/scraper.ts:178-212](), [src/types/scraper.ts:10-39]()

## Implementation Details

### 1. Collector Initialization
The flow begins in `handle_create_scraper` [src/commands/scraper.ts:231-316](). It first calls `build_template_request` [src/commands/scraper.ts:178-187]() to generate a `Create_template_request`. By default, it creates a unique name using a timestamp and sets a placeholder webhook delivery endpoint [src/commands/scraper.ts:181-187]().

### 2. AI Trigger and Exponential Backoff
Once the collector ID is obtained, the CLI triggers the AI generation via the `automate_template` endpoint [src/commands/scraper.ts:258-265](). Because the AI engine has a parallel-job cap, the CLI implements a specific retry strategy:

*   **Parallel-Job Cap (429):** If the API returns a 429 error indicating the "AI-Flow concurrent-job cap" has been hit, the CLI uses exponential backoff with jitter [src/commands/scraper.ts:138-144]().
*   **Retry Configuration:** Controlled by `build_ai_trigger_retry`, which uses `AI_TRIGGER_RETRY_BASE_MS` (30 seconds) and `AI_TRIGGER_RETRY_MAX_MS` (240 seconds) [src/commands/scraper.ts:74-76](), [src/commands/scraper.ts:126-154]().
*   **Stub-Collector Recovery:** If the AI trigger fails persistently, the CLI provides a recovery note with the ID of the "half-built" collector, allowing the user to resume or delete it in the Web UI [src/commands/scraper.ts:156-164]().

### 3. The Polling Pattern
The CLI uses the shared `poll_until` utility to monitor the `automate_template/progress` endpoint [src/commands/scraper.ts:271-294](). 

| Status Sentinel | Description |
| :--- | :--- |
| `DONE_STATUS` (`done`) | AI has finished writing the template. [src/commands/scraper.ts:52]() |
| `TERMINAL_FAIL_STATUSES` | `failed`, `error`, or `cancelled` states that stop polling. [src/commands/scraper.ts:53]() |
| `RUNNING_SENTINEL` | Internal marker used to update the spinner during active generation. [src/commands/scraper.ts:51]() |

### 4. Response Envelopes
Upon completion, the CLI wraps the API response into a `Create_envelope` [src/types/scraper.ts:55-63](). This envelope includes the `view_url` for the Scraper Studio UI and a summary of completed steps [src/commands/scraper.ts:214-225]().

**Sources:** [src/commands/scraper.ts:31-46](), [src/commands/scraper.ts:126-154](), [src/commands/scraper.ts:271-316]()

## Error Handling and Body Hints

The Scraper command defines `SCRAPER_BODY_HINTS` to provide actionable advice for common DCA-specific errors that the generic HTTP client would not recognize [src/commands/scraper.ts:31-46]().

| Pattern | User Hint |
| :--- | :--- |
| `collector does not have a template` | Suggests the AI flow didn't finish; prompts re-run or UI inspection. |
| `cannot run more than \d+ jobs in parallel` | Explicitly identifies the AI-Flow concurrency limit. |

```mermaid
sequenceDiagram
    participant CLI as bdata scraper create
    participant API as Bright Data API
    participant AI as AI Flow Engine

    CLI->>API: POST /dca/collector
    API-->>CLI: 201 Created (ID: c_123)
    CLI->>API: POST /dca/collector/c_123/automate_template
    Note over API,AI: AI Engine Busy
    API-->>CLI: 429 Too Many Requests
    Note over CLI: Backoff (AI_TRIGGER_RETRY_BASE_MS)
    CLI->>API: POST /dca/collector/c_123/automate_template (Retry)
    API-->>CLI: 200 OK (queued: true)
    loop Poll Progress
        CLI->>API: GET /dca/collector/c_123/automate_template/progress
        API-->>CLI: { status: "running", step: "extracting_schema" }
    end
    API-->>CLI: { status: "done" }
    CLI->>User: Success (Create_envelope)
```
**Sources:** [src/commands/scraper.ts:31-46](), [src/commands/scraper.ts:136-152](), [src/commands/scraper.ts:258-294]()

## Key Functions Summary

| Function | File Reference | Purpose |
| :--- | :--- | :--- |
| `handle_create_scraper` | [src/commands/scraper.ts:231]() | Orchestrates the full creation lifecycle. |
| `build_template_request` | [src/commands/scraper.ts:178]() | Constructs the initial Collector metadata. |
| `build_ai_request` | [src/commands/scraper.ts:189]() | Maps URL and description to the AI trigger body. |
| `build_ai_trigger_retry` | [src/commands/scraper.ts:126]() | Configures exponential backoff for 429/transient errors. |
| `build_create_envelope` | [src/commands/scraper.ts:214]() | Formats the final success output for the user. |

**Sources:** [src/commands/scraper.ts:126-231](), [src/__tests__/commands/scraper.test.ts:53-91]()

---

# Page: Scraper Run

# Scraper Run

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/scraper.test.ts](src/__tests__/commands/scraper.test.ts)
- [src/commands/scraper.ts](src/commands/scraper.ts)
- [src/types/scraper.ts](src/types/scraper.ts)

</details>



The `bdata scraper run` command executes a Data Collector (DCA) scraper against one or more target URLs. The CLI manages the complexity of choosing between synchronous (real-time), immediate async, and batch execution modes based on the input size and server-side limits.

## Execution Modes

The CLI selects an execution strategy based on the provided flags and the number of URLs being processed.

| Mode | Endpoint | Trigger | Description |
| :--- | :--- | :--- | :--- |
| **Sync** | `/dca/crawl` [src/commands/scraper.ts:59]() | `--sync` | Waits for the page to be crawled and returns the data in the HTTP response. Best for single URLs. |
| **Immediate** | `/dca/trigger_immediate` [src/commands/scraper.ts:57]() | Default (1 URL) | Triggers a job and polls `/dca/get_result` [src/commands/scraper.ts:58]() until data is ready. |
| **Batch** | `/dca/trigger` [src/commands/scraper.ts:60]() | Multiple URLs | Queues a collection and polls `/dca/dataset` [src/commands/scraper.ts:61]() for completion. |

### Real-time to Batch Fallback
If an immediate run (real-time) fails with a "realtime job limit" error [src/commands/scraper.ts:72](), the CLI automatically falls back to batch mode [src/commands/scraper.ts:377-384](). This ensures that high-volume accounts or restricted scrapers can still complete the run without manual intervention.

## Input Resolution

The `resolve_run_inputs` function [src/commands/scraper.ts:536-548]() aggregates URLs from three potential sources:
1.  **Positional Argument**: A single URL passed directly after the collector ID.
2.  **`--urls` Flag**: A comma-separated string of URLs [src/commands/scraper.ts:511-515]().
3.  **`--input-file` Flag**: A local text file containing one URL per line [src/commands/scraper.ts:517-526]().

Sources: [src/commands/scraper.ts:511-548]()

## Implementation Detail: Run Flow

The logic is centered in `handle_run_scraper` [src/commands/scraper.ts:333](). It first validates the collector ID and then resolves the input URLs.

### Data Flow: Immediate vs Batch
The following diagram illustrates how `handle_run_scraper` routes requests based on the input and response headers.

**Scraper Execution Routing**
```mermaid
graph TD
    START["handle_run_scraper"] --> INPUTS["resolve_run_inputs"]
    INPUTS --> COUNT{URL Count?}
    
    COUNT -- "1 URL" --> SYNC_CHECK{--sync?}
    SYNC_CHECK -- "Yes" --> CRAWL["POST /dca/crawl"]
    SYNC_CHECK -- "No" --> TRIG_IMM["POST /dca/trigger_immediate"]
    
    TRIG_IMM --> IMM_ERR{400 Limit Error?}
    IMM_ERR -- "Yes" --> BATCH_TRIG
    IMM_ERR -- "No" --> POLL_RES["poll_until /dca/get_result"]
    
    COUNT -- ">1 URL" --> BATCH_TRIG["POST /dca/trigger"]
    BATCH_TRIG --> POLL_DATA["poll_until /dca/dataset"]
    
    CRAWL --> SUCCESS["Print Data"]
    POLL_RES --> SUCCESS
    POLL_DATA --> SUCCESS
```
Sources: [src/commands/scraper.ts:333-412]()

### Polling Mechanisms
- **Immediate Polling**: Uses `poll_until` to check `/dca/get_result`. It handles a specific "running" sentinel [src/commands/scraper.ts:51]() to distinguish between an in-flight job and a completed one.
- **Batch Polling**: Polls `/dca/dataset` every 10 seconds [src/commands/scraper.ts:70](). It looks for the `__ready__` sentinel [src/commands/scraper.ts:68]() in the response body.

## Code Entity Mapping

The following diagram bridges the CLI command flags to the internal functions and types used during a run.

**Entity Mapping: Scraper Run**
```mermaid
graph LR
    subgraph "CLI Layer"
        CMD["scraper_command"]
        OPTS["Scraper_run_opts"]
    end

    subgraph "Execution Logic"
        HR["handle_run_scraper"]
        RI["resolve_run_inputs"]
        BRR["build_run_request"]
    end

    subgraph "Network Layer"
        POST["client.post"]
        POLL["poll_until"]
    end

    CMD -- "calls" --> HR
    HR -- "uses" --> OPTS
    HR -- "resolves URLs" --> RI
    RI -- "validates" --> BRR
    HR -- "triggers" --> POST
    HR -- "tracks" --> POLL
```
Sources: [src/commands/scraper.ts:333-350](), [src/types/scraper.ts:79-92]()

## Key Functions and Constants

| Entity | Role |
| :--- | :--- |
| `handle_run_scraper` | Primary entry point for the `run` command [src/commands/scraper.ts:333](). |
| `is_realtime_page_limit_error` | Detects if a 400 response indicates the realtime limit was exceeded [src/commands/scraper.ts:474-477](). |
| `classify_dataset` | Determines if a batch job is `__ready__` or `__pending__` [src/commands/scraper.ts:488-493](). |
| `SYNC_TIMEOUT_DEFAULT` | Default 50s timeout for synchronous crawls [src/commands/scraper.ts:67](). |
| `BATCH_POLL_INTERVAL_MS` | 10s interval for batch status checks [src/commands/scraper.ts:70](). |

Sources: [src/commands/scraper.ts:67-72](), [src/commands/scraper.ts:333-493]()

---

# Page: Scraper Heal and Approve

# Scraper Heal and Approve

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/scraper.test.ts](src/__tests__/commands/scraper.test.ts)
- [src/commands/scraper.ts](src/commands/scraper.ts)
- [src/types/scraper.ts](src/types/scraper.ts)

</details>



The **Scraper Heal** and **Approve** workflows allow developers to refactor existing AI-driven scrapers using natural language prompts. This system enables fixing broken scrapers or updating extraction logic without manual code changes, utilizing a human-in-the-loop approval gate to ensure quality.

## Scraper Heal Workflow

The `handle_heal_scraper` function manages the lifecycle of updating a scraper's template via AI. It involves triggering a refactor job, polling for progress, and presenting a diff for approval.

### Implementation Details
- **Prompt Validation**: The CLI enforces a non-empty prompt with a maximum length of 1000 characters [src/commands/scraper.ts:88-97]().
- **Refactor Trigger**: The command sends a `POST` request to the `/dca/collector/:id/refactor_template` endpoint [src/commands/scraper.ts:62, 532]().
- **Progress Polling**: It uses `poll_until` to track the job via `/dca/collector/:id/refactor_template/progress` [src/commands/scraper.ts:63, 539-552]().
- **Approval Gate**: If the AI requires manual review, the status returns `pending_answer` (aliased as `AWAITING_STATUS`) [src/commands/scraper.ts:55, 546]().
- **Auto-Approve**: If the `--auto-approve` flag is provided, the CLI immediately calls `resume_and_poll` to commit the changes without waiting for user interaction [src/commands/scraper.ts:563-565]().

### Data Flow: Heal Request
The following diagram illustrates the transition from the user's CLI command to the internal API calls and state management.

**Heal State Machine**
```mermaid
graph TD
    subgraph "CLI Command Space"
        A["handle_heal_scraper"]
        B["build_refactor_request"]
        C["build_heal_envelope"]
    end

    subgraph "API Endpoint Space"
        D["/dca/collector/:id/refactor_template"]
        E["/dca/collector/:id/refactor_template/progress"]
        F["/dca/collector/:id/resume_automation_job"]
    end

    A -->|"1. Validate & Build"| B
    B -->|"2. POST"| D
    D -->|"3. Poll"| E
    E -- "status == 'pending_answer'" --> C
    C -- "--auto-approve" --> F
    F -->|"4. Commit"| E
```
**Sources:** [src/commands/scraper.ts:517-578](), [src/types/scraper.ts:104-119]()

### Key Helper Functions
- `build_diff_summary`: Generates a compact summary of the proposed changes, specifically counting the number of steps in the new template (`template_b`) [src/commands/scraper.ts:110-119]().
- `build_heal_envelope`: Constructs the final JSON output for the user, including a `view_url` for the web UI and a `next_step` hint [src/commands/scraper.ts:503-515]().
- `print_heal_recovery_note`: If a heal operation fails or is interrupted, this function informs the user that the scraper remains in its original working state [src/commands/scraper.ts:166-176]().

## Scraper Approve Workflow

The `handle_approve_scraper` function is used to finalize or discard a pending refactor. It is typically invoked after a `heal` command has stopped at the `pending_answer` state.

### Execution Modes
1.  **Commit**: By default, the command sends `decision: 'fix'` to the resume endpoint, which applies the AI-generated changes [src/commands/scraper.ts:608]().
2.  **Discard**: If the `--reject` flag is used, it sends `decision: 'decline'`, abandoning the proposed refactor [src/commands/scraper.ts:608]().

### Resume and Poll
The `resume_and_poll` function encapsulates the logic for continuing an AI job. It handles the `POST` to `resume_automation_job` and then restarts the polling loop to wait for the final `done` status [src/commands/scraper.ts:580-598]().

**Approve Interaction Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "handle_approve_scraper"
    participant RP as "resume_and_poll"
    participant API as "Bright Data API"

    User->>CLI: bdata scraper approve <id>
    CLI->>RP: Call with decision ('fix' or 'decline')
    RP->>API: POST /dca/collector/:id/resume_automation_job
    loop Polling
        RP->>API: GET /dca/collector/:id/refactor_template/progress
        API-->>RP: status: 'done'
    end
    RP-->>CLI: Final Result
    CLI-->>User: Success Summary
```
**Sources:** [src/commands/scraper.ts:580-621]()

## Technical Summary Table

| Feature | Code Entity | API Endpoint |
| :--- | :--- | :--- |
| **Heal Logic** | `handle_heal_scraper` [src/commands/scraper.ts:517]() | `REFACTOR_TRIGGER_PATH` [src/commands/scraper.ts:62]() |
| **Approve Logic** | `handle_approve_scraper` [src/commands/scraper.ts:600]() | `RESUME_JOB_PATH` [src/commands/scraper.ts:56]() |
| **Diff Summary** | `build_diff_summary` [src/commands/scraper.ts:110]() | N/A (Client-side) |
| **Status Check** | `AWAITING_STATUS` (`pending_answer`) [src/commands/scraper.ts:55]() | `REFACTOR_PROGRESS_PATH` [src/commands/scraper.ts:63]() |
| **Envelope** | `Heal_envelope` [src/types/scraper.ts:109]() | N/A |

## Error Handling and Hints
The heal and approve commands share the `SCRAPER_BODY_HINTS` pattern matcher. This ensures that if a heal operation fails because a collector is still being initialized (stub collector) or because of AI-Flow rate limits (429), the user receives a specific, actionable hint rather than a generic HTTP error [src/commands/scraper.ts:31-46]().

**Sources:** [src/commands/scraper.ts:31-46](), [src/__tests__/commands/scraper.test.ts:103-132]()

---

# Page: Scraping Browser

# Scraping Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/browser/daemon.ts](src/browser/daemon.ts)
- [src/browser/screenshot.ts](src/browser/screenshot.ts)
- [src/commands/browser.ts](src/commands/browser.ts)

</details>



The Scraping Browser subsystem enables the Bright Data CLI to control a real, remote browser instance via the Chrome DevTools Protocol (CDP). Unlike standard scraping which relies on static HTML extraction, this system allows for full JavaScript execution, complex user interactions (clicking, typing, scrolling), and stateful session management.

The architecture is built on a **daemon-client model** where a background process manages the browser lifecycle and CDP connection, while the CLI communicates with it over a specialized IPC protocol.

### System Architecture

The Scraping Browser operates through three distinct layers: the CLI command surface, the IPC transport, and the Browser Daemon.

Browser Automation Flow:
```mermaid
graph TD
    subgraph "User Space"
        CLI["CLI (brightdata browser)"]
    end

    subgraph "Daemon Space"
        Daemon["BrowserDaemon (src/browser/daemon.ts)"]
        Playwright["Playwright (chromium.connectOverCDP)"]
        Interaction["Interaction Handlers (src/browser/interaction.ts)"]
        Snapshot["Snapshot Engine (src/browser/snapshot.ts)"]
    end

    subgraph "Bright Data Infrastructure"
        CDP["Remote Browser (CDP Endpoint)"]
    end

    CLI -- "Daemon_request (IPC)" --> Daemon
    Daemon -- "Action Router" --> Interaction
    Daemon -- "Action Router" --> Snapshot
    Daemon -- "CDP Protocol" --> Playwright
    Playwright -- "WebSocket" --> CDP
    Daemon -- "Daemon_response (IPC)" --> CLI
```

**Sources:**
- [src/browser/daemon.ts:234-245]() - `BrowserDaemon` class and transport setup.
- [src/commands/browser.ts:326-339]() - CLI to Daemon communication via `send_browser_action`.
- [src/browser/lifecycle.ts:77-105]() - Daemon spawning and connection logic.

### Core Components

#### 1. Browser Daemon Internals
The `BrowserDaemon` is a background process that maintains a persistent connection to the remote browser. It handles session keepalives, manages an idle timer to prevent resource leakage, and routes incoming IPC requests to specific Playwright actions. It tracks network history and maintains a `dom_refs` map for element interaction.

For details, see [Browser Daemon Internals](#6.1).

#### 2. IPC Protocol
The CLI and Daemon communicate using a line-delimited JSON protocol. The transport mechanism is platform-dependent: Unix domain sockets are used on macOS and Linux, while TCP loopback is used on Windows. The protocol ensures that commands like `click` or `snapshot` are executed within the correct session context.

For details, see [IPC Protocol](#6.2).

#### 3. Snapshot and Interaction System
The interaction model is "snapshot-based." Instead of requiring the user to provide complex CSS selectors for every action, the CLI can capture a semantic snapshot of the page. This snapshot maps complex DOM elements to simple reference IDs (`data-bd-ref`), allowing users to interact with the page using natural identifiers.

For details, see [Snapshot and Interaction System](#6.3).

#### 4. Browser CLI Command
The `brightdata browser` command is the primary entry point for users. It provides sub-commands for every stage of the automation lifecycle, from opening a session and navigating to a URL, to extracting cookies and closing the browser.

For details, see [browser CLI Command](#6.4).

### Code Entity Mapping

The following diagram maps high-level system operations to the specific TypeScript classes and functions that implement them.

Entity Mapping:
```mermaid
graph LR
    subgraph "CLI Entry"
        cmd["create_browser_command()"]
        act["send_browser_action()"]
    end

    subgraph "Lifecycle Management"
        ens["ensure_daemon()"]
        alive["is_daemon_alive()"]
    end

    subgraph "Daemon Logic"
        bd["BrowserDaemon class"]
        req["handle_request()"]
        idle["idle_timer"]
    end

    subgraph "Page Operations"
        snap["capture_snapshot()"]
        click["handle_click()"]
        shot["take_screenshot()"]
    end

    cmd --> act
    act --> ens
    ens --> alive
    alive --> bd
    bd --> req
    req --> snap
    req --> click
    req --> shot
```

**Sources:**
- [src/commands/browser.ts:553-650]() - Definition of `create_browser_command`.
- [src/browser/daemon.ts:405-465]() - The `handle_request` router in `BrowserDaemon`.
- [src/browser/lifecycle.ts:77-105]() - `ensure_daemon` implementation.
- [src/browser/snapshot.ts:135-150]() - `capture_snapshot` entry point.

### Summary of Interaction Commands

| Command | Function | File |
| :--- | :--- | :--- |
| `open` | `ensure_connected` | [src/browser/connection.ts:31-60]() |
| `click` | `handle_click` | [src/browser/interaction.ts:60-80]() |
| `type` | `handle_type` | [src/browser/interaction.ts:100-120]() |
| `snapshot` | `capture_snapshot` | [src/browser/snapshot.ts:135-150]() |
| `screenshot` | `take_screenshot` | [src/browser/screenshot.ts:42-60]() |
| `network` | `state.requests` | [src/browser/daemon.ts:446-455]() |

**Sources:**
- [src/browser/daemon.ts:405-465]() - `handle_request` action mapping.
- [src/commands/browser.ts:655-1000]() - CLI sub-command handlers.

---

# Page: Browser Daemon Internals

# Browser Daemon Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/browser/connection.test.ts](src/__tests__/browser/connection.test.ts)
- [src/__tests__/browser/daemon.test.ts](src/__tests__/browser/daemon.test.ts)
- [src/__tests__/browser/entrypoint.test.ts](src/__tests__/browser/entrypoint.test.ts)
- [src/browser/daemon.ts](src/browser/daemon.ts)
- [src/browser/entrypoint.ts](src/browser/entrypoint.ts)
- [src/browser/lifecycle.ts](src/browser/lifecycle.ts)
- [src/browser/screenshot.ts](src/browser/screenshot.ts)

</details>



The Browser Daemon is a long-running background process that manages a persistent Playwright-controlled browser session. It provides an IPC (Inter-Process Communication) interface for the CLI to perform browser automation tasks without the overhead of restarting the browser for every command.

## Architecture Overview

The daemon architecture follows a client-server model where the CLI acts as a client sending JSON-RPC-like commands over a local transport.

### Key Components

*   **`BrowserDaemon` Class**: The central orchestrator managing the Playwright lifecycle, IPC server, and request routing [src/browser/daemon.ts:234-236]().
*   **Daemon State**: Maintained in a `Daemon_state` object containing the `Browser` instance, active `Page`, `dom_refs` map for element tracking, and `requests` history [src/browser/daemon.ts:58-68]().
*   **Transport Layer**: Uses Unix Domain Sockets on POSIX systems and TCP loopback on Windows [src/browser/daemon.ts:200-232]().
*   **Action Router**: The `handle_request` method dispatches incoming IPC commands to specific interaction or snapshot handlers [src/browser/daemon.ts:394-478]().

### Code Entity Mapping

The following diagram maps high-level daemon responsibilities to specific code entities.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Daemon Process Space"
        BD["BrowserDaemon (Class)"]
        DS["Daemon_state (Type)"]
        HR["handle_request (Router)"]
        IT["idle_timer (NodeJS.Timeout)"]
        KA["keepalive_timer (NodeJS.Timeout)"]
    end

    subgraph "State Management"
        DOM["dom_refs (Map)"]
        NET["requests (Map<string, Tracked_request>)"]
    end

    subgraph "External Resources"
        PW["Playwright (Browser/Page)"]
        IPC["IPC Socket/TCP"]
    end

    BD --> DS
    DS --> DOM
    DS --> NET
    BD --> HR
    HR --> PW
    BD --> IPC
    BD --> IT
    BD --> KA
```
Sources: [src/browser/daemon.ts:58-68](), [src/browser/daemon.ts:234-245](), [src/browser/daemon.ts:394-400]()

## Lifecycle Management

### Start and Stop Sequence

The daemon is initiated via `maybe_run_browser_daemon` which checks for the `--daemon` flag or `BRIGHTDATA_DAEMON` environment variable [src/browser/entrypoint.ts:64-74]().

1.  **Initialization**: `BrowserDaemon` is instantiated, resolving the transport (socket path or TCP port) based on the session name [src/browser/daemon.ts:246-270]().
2.  **Server Start**: A `net.Server` is created to listen for incoming connections [src/browser/daemon.ts:272-284]().
3.  **Browser Connection**: The daemon connects to the Bright Data Scraping Browser via CDP [src/browser/daemon.ts:335-350]().
4.  **Keepalive**: A heartbeat interval (`KEEPALIVE_INTERVAL` = 30s) ensures the browser connection remains active [src/browser/daemon.ts:31](), [src/browser/daemon.ts:384-392]().
5.  **Shutdown**: Triggered by OS signals (`SIGTERM`, `SIGINT`) or an idle timeout [src/browser/entrypoint.ts:58-62](). The `stop()` method closes the browser, shuts down the IPC server, and deletes PID/socket files [src/browser/daemon.ts:303-333]().

### Idle Timeout
The daemon tracks activity using an `idle_timer`. If no IPC requests are received within the `idle_timeout_ms` (default 10 minutes), the daemon automatically shuts itself down to save resources [src/browser/daemon.ts:30](), [src/browser/daemon.ts:655-667]().

Sources: [src/browser/daemon.ts:30-31](), [src/browser/daemon.ts:303-333](), [src/browser/entrypoint.ts:64-74](), [src/browser/lifecycle.ts:98-105]()

## IPC Transport and Protocol

The daemon uses a line-based JSON protocol. Each request/response is a single line terminated by a newline character.

### Transport Selection
| Platform | Transport Kind | Implementation Details |
| :--- | :--- | :--- |
| **macOS/Linux** | `unix` | Unix Domain Socket at `~/.brightdata-cli/<session>.sock` [src/browser/daemon.ts:225-231]() |
| **Windows** | `tcp` | TCP Loopback (127.0.0.1) on a deterministic port derived from session name [src/browser/daemon.ts:211-223]() |

### Message Routing
The `handle_request` method acts as the central dispatcher for the IPC protocol:

| Action | Handler / Logic |
| :--- | :--- |
| `goto` | `page.goto(url)` with state reset [src/browser/daemon.ts:408-412]() |
| `snapshot` | `capture_snapshot` from `snapshot.ts` [src/browser/daemon.ts:420-424]() |
| `click` / `type` | Interaction handlers from `interaction.ts` [src/browser/daemon.ts:425-442]() |
| `screenshot` | `take_screenshot` from `screenshot.ts` [src/browser/daemon.ts:451-455]() |
| `network` | Returns the `requests` Map contents [src/browser/daemon.ts:468-470]() |

Sources: [src/browser/daemon.ts:191-198](), [src/browser/daemon.ts:200-232](), [src/browser/daemon.ts:394-478]()

## State and Resource Tracking

### DOM Reference Mapping (`dom_refs`)
To allow the CLI to interact with elements across multiple commands, the daemon maintains a `dom_refs` Map [src/browser/daemon.ts:62](). 
*   When a `snapshot` is taken, elements are assigned stable IDs (e.g., `e1`, `e2`) which are mapped to their CSS selectors [src/browser/snapshot.ts]().
*   Subsequent commands like `click` use these IDs, which the daemon resolves back to selectors before executing Playwright actions [src/browser/daemon.ts:425-430]().

### Network History (`Tracked_request`)
The daemon tracks network activity by listening to Playwright's `request` and `response` events [src/browser/daemon.ts:628-653]().
*   It stores the last 200 requests in a `requests` Map [src/browser/daemon.ts:32]().
*   Each `Tracked_request` includes the `method`, `url`, `resource_type`, and `status` [src/browser/daemon.ts:38-43]().
*   The history is cleared whenever `page.goto` is called [src/browser/daemon.ts:410]().

**Data Flow: IPC Request to Browser Action**
```mermaid
sequenceDiagram
    participant CLI as "CLI Client"
    participant IPC as "IPC Transport"
    participant BD as "BrowserDaemon"
    participant PW as "Playwright Page"

    CLI->>IPC: {"id": "1", "action": "click", "params": {"ref": "e1"}}
    IPC->>BD: parse_daemon_request()
    BD->>BD: Resolve "e1" in dom_refs Map
    BD->>PW: handle_click(page, selector)
    PW-->>BD: Success
    BD->>IPC: {"id": "1", "success": true}
    IPC-->>CLI: Response JSON
```
Sources: [src/browser/daemon.ts:32](), [src/browser/daemon.ts:62-63](), [src/browser/daemon.ts:408-412](), [src/browser/daemon.ts:628-653]()

## Daemon Spawning and Liveness

The `lifecycle.ts` module manages the complexity of ensuring a daemon is running before the CLI attempts to connect.

*   **`ensure_daemon`**: Checks if a daemon is already alive for the given session. If not, it spawns a new background process using `child_process.spawn` [src/browser/lifecycle.ts:207-238]().
*   **`wait_for_daemon`**: Polls the transport (socket or port) until the daemon responds or a 15-second timeout is reached [src/browser/lifecycle.ts:123-150]().
*   **`cleanup_stale_files`**: Removes leftover `.pid`, `.sock`, or `.port` files if a daemon crashed or failed to shut down cleanly [src/browser/lifecycle.ts:98-105]().

Sources: [src/browser/lifecycle.ts:98-105](), [src/browser/lifecycle.ts:123-150](), [src/browser/lifecycle.ts:207-238]()

---

# Page: IPC Protocol

# IPC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/browser/ipc.test.ts](src/__tests__/browser/ipc.test.ts)
- [src/browser/ipc.ts](src/browser/ipc.ts)
- [src/browser/lifecycle.ts](src/browser/lifecycle.ts)

</details>



The Bright Data CLI uses a JSON-based Inter-Process Communication (IPC) protocol to communicate between the CLI client and the background `BrowserDaemon`. This protocol facilitates browser automation tasks, session management, and lifecycle control across different operating systems.

## Protocol Definition

The IPC protocol is built on line-delimited JSON objects sent over a stream-oriented transport. Each message is a single line ending with a newline character (`\n`) [src/browser/ipc.ts:152-156]().

### Request Structure
Every request from the client to the daemon must include a unique identifier and an action name.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | A unique request identifier used to correlate responses [src/browser/ipc.ts:13](). |
| `action` | `string` | The command to execute (e.g., `ping`, `status`, `snapshot`) [src/browser/ipc.ts:14](). |
| `params` | `object` | Optional key-value pairs containing arguments for the action [src/browser/ipc.ts:15](). |

### Response Structure
The daemon responds to every request with a success status and the corresponding ID.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Matches the `id` of the original request [src/browser/ipc.ts:19](). |
| `success` | `boolean` | Indicates if the operation completed without error [src/browser/ipc.ts:20](). |
| `data` | `any` | The result payload if the operation succeeded [src/browser/ipc.ts:21](). |
| `error` | `string` | A descriptive error message if `success` is `false` [src/browser/ipc.ts:22](). |

**Sources:** [src/browser/ipc.ts:12-23](), [src/browser/ipc.ts:157-190]()

---

## Transport Selection

The CLI automatically selects a transport mechanism based on the host operating system. The `get_daemon_transport` function determines the appropriate configuration for a given session [src/browser/ipc.ts:123-126]().

### Unix Domain Sockets (macOS / Linux)
On POSIX-compliant systems, the CLI uses Unix Domain Sockets for high-performance local communication.
- **Socket Path:** Located in the daemon base directory, named `{session_name}.sock` [src/browser/ipc.ts:152-153]().
- **Base Directory:** Defaults to `$XDG_RUNTIME_DIR/brightdata-cli` or `~/Library/Application Support/brightdata-cli` [src/browser/ipc.ts:84-112]().

### TCP Loopback (Windows)
Because Unix sockets have historical limitations on Windows, the CLI uses TCP loopback on `127.0.0.1`.
- **Port Selection:** The port is deterministically hashed from the session name using `get_port_for_session` to avoid collisions between different browser sessions [src/browser/ipc.ts:114-121]().
- **Port Range:** Ports are selected from the Dynamic/Private range (`49152` to `65535`) [src/browser/ipc.ts:7-8]().

### Transport Logic Flow
This diagram associates the transport selection logic with the specific code entities responsible for path resolution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Determine OS Platform"]
        B["Resolve Storage Path"]
        C["Select Connection Method"]
    end

    subgraph "Code Entity Space"
        D["get_daemon_transport()"]
        E["get_daemon_base_dir()"]
        F["get_port_for_session()"]
        G["Unix_transport"]
        H["Tcp_transport"]
    end

    A --> D
    D --> E
    E --> B
    D --> C
    C -- "win32" --> F
    F --> H
    C -- "darwin/linux" --> G
```
**Sources:** [src/browser/ipc.ts:84-155](), [src/browser/ipc.ts:25-41]()

---

## Communication Primitives

The IPC layer provides low-level functions for socket management and high-level functions for command execution.

### `connect_socket`
Establishes a connection to the daemon. It handles timeout logic and sets the encoding to `utf8` [src/browser/ipc.ts:192-202]().

### `read_line` / `write_line`
These utilities manage the stream-to-JSON transition. `read_line` buffers incoming data chunks until a newline is encountered, ensuring that partial packets do not break JSON parsing [src/browser/ipc.ts:246-281]().

### `send_command`
The primary high-level API for interacting with the daemon. It:
1. Connects to the socket using `connect_socket` [src/browser/ipc.ts:303]().
2. Writes the `Daemon_request` as a JSON string [src/browser/ipc.ts:305]().
3. Waits for a single line response using `read_line` [src/browser/ipc.ts:306]().
4. Validates that the response `id` matches the request `id` [src/browser/ipc.ts:310-313]().
5. Destroys the socket to free resources [src/browser/ipc.ts:316]().

**Sources:** [src/browser/ipc.ts:192-320]()

---

## Lifecycle Management

The `src/browser/lifecycle.ts` module manages the spawning, health monitoring, and cleanup of the `BrowserDaemon` process.

### Daemon Spawning Logic
The `ensure_daemon` function acts as a singleton-enforcer for a specific session [src/browser/lifecycle.ts:207-211]().

```mermaid
sequenceDiagram
    participant C as CLI Client
    participant L as lifecycle.ts
    participant D as BrowserDaemon (Process)

    C->>L: ensure_daemon(session_name)
    L->>L: is_daemon_alive()
    alt Daemon is running
        L-->>C: Return (Success)
    else Daemon not found
        L->>L: cleanup_stale_files()
        L->>D: spawn(node, index.js, --daemon)
        L->>L: wait_for_daemon()
        loop Polling (100ms interval)
            L->>D: connect_socket()
            D-->>L: Success
        end
        L-->>C: Return (Success)
    end
```

### Key Functions
- **`ensure_daemon`**: Checks if a daemon is already responsive. If not, it spawns a new process using `child_process.spawn` [src/browser/lifecycle.ts:207-236]().
- **`wait_for_daemon`**: Polls the socket at a fixed interval (`DAEMON_POLL_INTERVAL_MS = 100`) until the daemon accepts a connection or the startup timeout (default 15s) is reached [src/browser/lifecycle.ts:123-150]().
- **`is_daemon_alive`**: A lightweight check that attempts to connect to the socket and immediately disconnects [src/browser/lifecycle.ts:107-121]().
- **`cleanup_stale_files`**: Deletes `.pid`, `.sock`, or `.port` files from the base directory to prevent conflicts during startup [src/browser/lifecycle.ts:98-105]().

**Sources:** [src/browser/lifecycle.ts:98-150](), [src/browser/lifecycle.ts:207-250]()

---

## Error Handling and Constraints

1. **Path Length Limits**: On Unix systems, socket paths are limited to 103-108 characters depending on the OS. `ensure_transport_dir` throws an error if the session name and directory path combined exceed this limit [src/browser/lifecycle.ts:81-90]().
2. **Write Permissions**: The CLI verifies that the `base_dir` is writable by creating and deleting a probe file before attempting to start the daemon [src/browser/lifecycle.ts:66-79]().
3. **Timeout Protection**: All IPC operations include a `timeout_ms` (defaulting to 30s) to prevent the CLI from hanging indefinitely if the daemon becomes unresponsive [src/browser/ipc.ts:6-7]().

**Sources:** [src/browser/ipc.ts:5-7](), [src/browser/lifecycle.ts:63-90]()

---

# Page: Snapshot and Interaction System

# Snapshot and Interaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/browser/snapshot.test.ts](src/__tests__/browser/snapshot.test.ts)
- [src/browser/interaction.ts](src/browser/interaction.ts)
- [src/browser/snapshot.ts](src/browser/snapshot.ts)

</details>



The Snapshot and Interaction system provides a high-level, semantic abstraction over the raw Document Object Model (DOM). It is designed to facilitate both AI-driven and manual web automation by transforming complex HTML structures into simplified, role-based snapshots and providing a robust reference-based interaction API.

## Snapshot System Overview

The snapshot system, implemented in `src/browser/snapshot.ts`, captures the state of a web page and converts it into a structured tree of `Snapshot_node` objects. This system focuses on semantic roles (e.g., `button`, `link`, `textbox`) rather than raw HTML tags to make the page structure more legible for AI agents and CLI users.

### Key Data Structures

*   **`Snapshot_node`**: Represents a semantic element in the captured tree. It includes properties like `role`, `name` (accessible label), `value`, `placeholder`, and a unique `ref` [src/browser/snapshot.ts:31-40]().
*   **`Snapshot_capture_opts`**: Configuration for the capture process, allowing for filtering by `depth`, `compact` mode (removing non-interactive noise), or `interactive` mode (flattening the tree to only actionable elements) [src/browser/snapshot.ts:18-24]().
*   **`data-bd-ref`**: A custom attribute injected into the DOM during snapshotting to uniquely identify elements for subsequent interactions [src/browser/snapshot.ts:4]().

### The Ref System (`data-bd-ref`)

To ensure that interactions (like clicks or typing) target the correct elements seen in a snapshot, the system uses a stable reference mechanism. When `capture_snapshot` is called, the browser-side script assigns a unique ID to relevant elements and stores it in the `data-bd-ref` attribute. These references are returned in the `Snapshot_capture_result` as a mapping of refs to CSS selectors [src/browser/snapshot.ts:47-57]().

### Snapshot Logic Flow

The following diagram illustrates the transformation from a live Playwright `Page` to a formatted text snapshot.

**Snapshot Generation Data Flow**

```mermaid
graph TD
    subgraph "Browser Context"
        A["Page DOM"] -- "page.evaluate()" --> B["Browser-side Script"]
        B -- "Traverse DOM & Assign data-bd-ref" --> C["Snapshot_capture_payload"]
    end

    subgraph "CLI Space (src/browser/snapshot.ts)"
        C -- "capture_snapshot()" --> D["apply_snapshot_filters()"]
        D -- "limit_snapshot_depth()" --> E["Filtered Nodes"]
        D -- "filter_compact_nodes()" --> E
        D -- "flatten_interactive_nodes()" --> E
        
        E --> F["format_snapshot_text()"]
        F --> G["Final Text Output"]
    end
```
**Sources:** [src/browser/snapshot.ts:249-290](), [src/browser/snapshot.ts:148-161](), [src/browser/snapshot.ts:212-222]()

### Filtering and Formatting

The system supports three primary views:
1.  **Standard**: A full semantic tree representation.
2.  **Compact**: Prunes the tree to remove static elements (like `div` or `span`) that do not contain interactive children or text [src/browser/snapshot.ts:118-130]().
3.  **Interactive**: Flattens the tree into a simple list of actionable elements (buttons, links, inputs), ideal for AI agents to decide on the next action [src/browser/snapshot.ts:132-146]().

The final output is formatted via `format_snapshot_text`, which produces a human-readable Markdown-like tree [src/browser/snapshot.ts:212-222]().

**Sources:** [src/browser/snapshot.ts:102-116](), [src/browser/snapshot.ts:179-197](), [src/__tests__/browser/snapshot.test.ts:101-141]()

---

## Interaction System

The interaction system, defined in `src/browser/interaction.ts`, provides a set of handlers that translate high-level commands (using `ref` IDs) into low-level Playwright actions.

### Interaction Handlers

Every interaction follows a standard pattern:
1.  **Normalize**: Validate parameters (e.g., ensuring a `ref` is provided).
2.  **Locate**: Use `locate_by_ref` to find the element using the `[data-bd-ref="..."]` selector [src/browser/interaction.ts:44-46]().
3.  **Assert**: Call `assert_ref_visible` to ensure the element is ready for interaction within a 5-second timeout [src/browser/interaction.ts:48-62]().
4.  **Execute**: Perform the Playwright action (e.g., `locator.click()`, `locator.fill()`).
5.  **Error Handling**: Wrap Playwright errors in `friendly_error` to provide actionable feedback (e.g., "Element is hidden", "Another element is covering the target") [src/browser/interaction.ts:21-31]().

| Function | Action | Key Parameters |
| :--- | :--- | :--- |
| `handle_click` | Clicks an element | `ref` [src/browser/interaction.ts:64-77]() |
| `handle_type` | Types text into an element | `ref`, `text`, `append`, `submit` [src/browser/interaction.ts:79-104]() |
| `handle_fill` | Sets the value of an input | `ref`, `value` [src/browser/interaction.ts:178-195]() |
| `handle_scroll` | Scrolls the page or element | `direction`, `distance`, `ref` [src/browser/interaction.ts:251-280]() |
| `handle_select` | Selects an option in a dropdown | `ref`, `value` [src/browser/interaction.ts:106-123]() |
| `handle_check` | Checks/Unchecks a checkbox | `ref`, `checked` [src/browser/interaction.ts:125-139]() |

### Interaction Mapping

This diagram maps the Natural Language intent to the specific code entities responsible for execution.

**Intent to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Click the Login button'"]
        NL2["'Type my email into the field'"]
        NL3["'Scroll down 500 pixels'"]
    end

    subgraph "Code Entity Space (src/browser/interaction.ts)"
        NL1 --> H_CLICK["handle_click()"]
        NL2 --> H_TYPE["handle_type()"]
        NL3 --> H_SCROLL["handle_scroll()"]
        
        H_CLICK --> LBR["locate_by_ref()"]
        H_TYPE --> LBR
        H_SCROLL --> LBR
        
        LBR --> ARV["assert_ref_visible()"]
        ARV --> PW["Playwright Locator Action"]
    end
    
    subgraph "Error Handling"
        PW -- "throws" --> FE["friendly_error()"]
        FE --> MSG["'Element exists but is hidden...'"]
    end
```
**Sources:** [src/browser/interaction.ts:21-36](), [src/browser/interaction.ts:44-46](), [src/browser/interaction.ts:64-77](), [src/browser/interaction.ts:251-280]()

### Content Extraction

Beyond interactions, the system includes handlers for extracting raw data:
*   **`handle_get_text`**: Retrieves `innerText` from the whole page or a specific selector [src/browser/interaction.ts:202-223]().
*   **`handle_get_html`**: Retrieves `innerHTML` or `outerHTML` [src/browser/interaction.ts:230-249]().

**Sources:** [src/browser/interaction.ts:197-200](), [src/browser/interaction.ts:225-228]()

---

# Page: browser CLI Command

# browser CLI Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/browser.test.ts](src/__tests__/commands/browser.test.ts)
- [src/commands/browser.ts](src/commands/browser.ts)
- [src/utils/browser-credentials.ts](src/utils/browser-credentials.ts)

</details>



The `browser` command provides a command-line interface for interacting with the Bright Data Scraping Browser. It utilizes a daemon-client architecture where the CLI communicates with a background `BrowserDaemon` process via IPC to perform browser automation tasks such as navigation, snapshots, and element interaction.

## Overview and Command Structure

The command is initialized via `create_browser_command`, which defines a primary command with multiple sub-commands. Each sub-command corresponds to a specific browser action or session management task.

### Command Initialization
The `browser` command is built using the `commander` library. It includes global flags for session management and output formatting that apply across most sub-commands.

| Sub-command | Purpose | Action Key |
| :--- | :--- | :--- |
| `open <url>` | Starts a session and navigates to a URL | `navigate` |
| `snapshot` | Captures the current DOM as a semantic text representation | `snapshot` |
| `screenshot` | Captures a PNG image of the current page | `screenshot` |
| `click <ref>` | Clicks an element identified by a reference ID | `click` |
| `fill <ref> <value>` | Fills an input field and optionally submits | `fill` |
| `type <ref> <text>` | Types text into an element | `type` |
| `scroll` | Scrolls the page in a specified direction | `scroll` |
| `status` | Returns the current URL, title, and connection state | `status` |
| `network` | Retrieves captured network requests | `network` |
| `cookies` | Retrieves cookies for the current session | `cookies` |
| `close` | Terminates the browser session and daemon | `close` |
| `sessions` | Lists all active browser sessions on the machine | N/A (Local FS) |

**Sources:** [src/commands/browser.ts:724-897](), [src/commands/browser.ts:169-170]()

## Architecture and Data Flow

The `browser` CLI command acts as a client that sends `Daemon_request` objects to a `BrowserDaemon`. 

### Logic Flow: Natural Language to Code Entities
The following diagram maps the user's intent to the internal functions and communication flow.

```mermaid
graph TD
    User["User CLI Input"] --> Cmd["create_browser_command (src/commands/browser.ts)"]
    Cmd --> Auth["ensure_authenticated (src/utils/auth.ts)"]
    Auth --> Zone["ensure_browser_zone (src/utils/browser-credentials.ts)"]
    Zone --> Daemon["ensure_daemon (src/browser/lifecycle.ts)"]
    Daemon --> Send["send_browser_action (src/commands/browser.ts)"]
    Send --> IPC["send_command (src/browser/lifecycle.ts)"]
    IPC --> Socket["Unix/TCP Socket"]
    Socket --> Server["BrowserDaemon (src/browser/daemon.ts)"]
    
    subgraph "Browser Interaction"
        Server --> Action["handle_request (src/browser/daemon.ts)"]
        Action --> CDP["Chrome DevTools Protocol"]
    end
```
**Sources:** [src/commands/browser.ts:696-722](), [src/browser/lifecycle.ts:12-15](), [src/browser/daemon.ts:150-180]()

## Session and Credential Management

Before any browser action is performed, the CLI ensures the environment is prepared.

1.  **Authentication**: Calls `ensure_authenticated` to retrieve the API key [src/commands/browser.ts:312-313]().
2.  **Zone Provisioning**: Calls `ensure_browser_zone` to verify or create a `browser_api` type zone in the Bright Data account [src/utils/browser-credentials.ts:34-50]().
3.  **CDP Endpoint Construction**: `get_cdp_endpoint` fetches the customer ID and zone password to build the WebSocket URL (`wss://brd-customer-<id>-zone-<zone>:<pass>@brd.superproxy.io:9222`) [src/utils/browser-credentials.ts:52-85]().
4.  **Daemon Lifecycle**: `ensure_daemon` checks if a daemon for the specific session name is running; if not, it spawns a new background process [src/browser/lifecycle.ts:34-60]().

### Session Isolation
Sessions are identified by a `session` name (defaulting to `default`). Each session corresponds to a unique IPC socket/port and a separate `BrowserDaemon` instance [src/browser/ipc.ts:7-10]().

**Sources:** [src/commands/browser.ts:285-300](), [src/browser/lifecycle.ts:34-60]()

## Interaction Handlers

### Snapshots and Screenshots
The `snapshot` command is a primary tool for AI agents to "see" the page. It supports `compact` mode (removing noise), `depth` (limiting tree traversal), and `interactive` (filtering for clickable elements) [src/commands/browser.ts:384-405]().

The `screenshot` command can capture the `fullPage` and either save it to a file via `--output` or return it as a `base64` string [src/commands/browser.ts:437-458]().

### Element Interaction (Refs)
Interaction commands (`click`, `fill`, `type`) use a `ref` system. These references are generated during the `snapshot` action and stored in the daemon's `dom_refs` Map. The CLI sends the `ref` ID, which the daemon resolves to a specific CDP element handle [src/commands/browser.ts:489-510]().

```mermaid
sequenceDiagram
    participant CLI as Browser CLI
    participant D as BrowserDaemon
    participant B as Browser (CDP)

    CLI->>D: Action: "snapshot"
    D->>B: Query DOM
    B-->>D: Elements
    D->>D: Assign "data-bd-ref" IDs
    D-->>CLI: Text Snapshot with [ref=123]
    
    Note over CLI, B: User identifies ref 123
    
    CLI->>D: Action: "click", params: {ref: "123"}
    D->>D: Resolve ref "123" to ElementHandle
    D->>B: Mouse Click at Coordinates
    B-->>D: OK
    D-->>CLI: Success
```
**Sources:** [src/commands/browser.ts:489-510](), [src/commands/browser.ts:384-405]()

## Flag Validation and Error Handling

The CLI implements strict flag validation to prevent passing incompatible options to sub-commands.

*   **`assert_flags_not_set`**: Checks if flags like `--country` (only for `open`) are used in invalid contexts like `snapshot` [src/commands/browser.ts:240-251]().
*   **`parse_timeout_ms`**: Validates that timeout values are non-negative integers [src/commands/browser.ts:172-186]().
*   **`send_browser_action`**: A wrapper that manages the spinner lifecycle and handles IPC communication errors, printing a `fail` message if the daemon returns `success: false` [src/commands/browser.ts:696-722]().

| Flag | Type | Commands | Description |
| :--- | :--- | :--- | :--- |
| `--session` | string | All | Name of the browser session (maps to IPC socket) |
| `--zone` | string | `open` | The Bright Data zone to use |
| `--country` | string | `open` | 2-letter ISO code for geo-proxying |
| `--json` | boolean | All | Output result as raw JSON |
| `--ref` | string | `click`, `fill`, `type` | The element reference ID from a snapshot |

**Sources:** [src/commands/browser.ts:96-167](), [src/commands/browser.ts:240-261]()

---

# Page: AI Agent Integrations

# AI Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/add-mcp.test.ts](src/__tests__/commands/add-mcp.test.ts)
- [src/commands/add-mcp.ts](src/commands/add-mcp.ts)
- [src/commands/budget.ts](src/commands/budget.ts)
- [src/commands/skill-add.ts](src/commands/skill-add.ts)
- [src/commands/skill.ts](src/commands/skill.ts)
- [src/index.ts](src/index.ts)
- [src/utils/skill-installer/agents.ts](src/utils/skill-installer/agents.ts)
- [src/utils/skill-installer/brightdata-skills.ts](src/utils/skill-installer/brightdata-skills.ts)
- [src/utils/skill-installer/installer.ts](src/utils/skill-installer/installer.ts)
- [src/utils/skill-installer/prompts/search-multiselect.ts](src/utils/skill-installer/prompts/search-multiselect.ts)

</details>



The Bright Data CLI provides two distinct systems for integrating Bright Data capabilities into AI coding agents (such as Claude Code, Cursor, and Windsurf). These integrations allow AI agents to use Bright Data's scraping, search, and browser automation tools directly within their reasoning loops.

### Integration Systems

| System | Purpose | Primary Mechanism |
| :--- | :--- | :--- |
| **MCP Server** | Adds the Bright Data Model Context Protocol (MCP) server to an agent's configuration. | Injecting `mcpServers` JSON into agent config files. |
| **Skills Installer** | Installs specific Bright Data "skills" (sets of prompts and tool definitions) into agent-specific directories. | Symlinking or copying skill files from a central registry. |

---

## MCP Server Configuration (`add-mcp`)

The `brightdata add` command allows users to configure supported AI agents to use the Bright Data MCP server [src/index.ts:25-27](). This integration enables agents to call Bright Data tools for web scraping and search using the user's API credentials.

The implementation handles the complexities of finding agent-specific configuration files (e.g., `.claude/settings.json` or `.cursor/mcp.json`) and injecting the necessary `bright-data` server entry [src/commands/add-mcp.ts:210-246]().

### Key Features:
*   **Agent Support**: Supports `claude-code`, `cursor`, and `codex` [src/commands/add-mcp.ts:13]().
*   **Scope Management**: Allows for **Global** (home directory) or **Project** (current working directory) configuration injection [src/commands/add-mcp.ts:160-194]().
*   **JSON Recovery**: Automatically detects invalid JSON in existing config files and offers a recovery flow to overwrite or fix the file [src/commands/add-mcp.ts:219-245]().

For details on configuration paths and the injection schema, see **[MCP Server Configuration (add-mcp)](#7.1)**.

**Sources**: [src/commands/add-mcp.ts:1-208](), [src/__tests__/commands/add-mcp.test.ts:112-167]()

---

## Skills Installer

The `brightdata skill` command manages the installation of specialized Bright Data "Skills" [src/commands/skill.ts:24-40](). A skill is a curated set of instructions and tool schemas that teach an AI agent how to perform specific tasks, such as extracting design tokens or scraping with best practices.

The system uses a registry of available skills defined in `BRIGHTDATA_SKILLS` [src/utils/skill-installer/brightdata-skills.ts:9-91]() and matches them against a large database of supported AI agents defined in `Agent_config` [src/utils/skill-installer/agents.ts:48-55]().

### Workflow:
1.  **Discovery**: The CLI detects which AI agents are installed on the local machine [src/commands/skill-add.ts:191-198]().
2.  **Selection**: Users select skills (e.g., `search`, `scrape`, `scraper-builder`) via an interactive multiselect prompt [src/commands/skill-add.ts:180-189]().
3.  **Installation**: The CLI fetches skill files from GitHub and installs them into the agent's specific skills directory using `installSkillForAgent` [src/utils/skill-installer/installer.ts:175-230]().

For details on the agent registry and the symlink-based installation logic, see **[Skills Installer](#7.2)**.

**Sources**: [src/commands/skill-add.ts:153-230](), [src/utils/skill-installer/installer.ts:1-50](), [src/utils/skill-installer/agents.ts:77-221]()

---

## Integration Architecture

The following diagram illustrates how the CLI bridges the gap between high-level user requests and the underlying agent configuration files.

### Natural Language to Code Entity Space: MCP Setup
"Add Bright Data to my Claude Code settings"
```mermaid
graph TD
    User["User Request"] -- "brightdata add mcp" --> Command["run_add_mcp (src/commands/add-mcp.ts)"]
    Command -- "resolve_scope" --> Scope["Mcp_scope (global | project)"]
    Command -- "calls" --> Writer["write_claude_code_mcp (src/utils/mcp-config.ts)"]
    Writer -- "injects" --> JSON["mcpServers: { 'bright-data': ... }"]
    JSON -- "writes to" --> File[".claude/settings.json"]
```
**Sources**: [src/commands/add-mcp.ts:21-34](), [src/commands/add-mcp.ts:160-194]()

### Natural Language to Code Entity Space: Skill Installation
"Install the search skill for Windsurf and Cursor"
```mermaid
graph TD
    User["User Request"] -- "brightdata skill add" --> SkillCmd["run_skill_add (src/commands/skill-add.ts)"]
    SkillCmd -- "look up" --> Registry["BRIGHTDATA_SKILLS (brightdata-skills.ts)"]
    SkillCmd -- "check env" --> Detect["detectInstalledAgents (agents.ts)"]
    SkillCmd -- "install" --> Installer["installSkillForAgent (installer.ts)"]
    Installer -- "mode: symlink" --> FS["File System (agents[type].skillsDir)"]
```
**Sources**: [src/utils/skill-installer/brightdata-skills.ts:9-91](), [src/utils/skill-installer/agents.ts:77-221](), [src/utils/skill-installer/installer.ts:175-183]()

---

# Page: MCP Server Configuration (add-mcp)

# MCP Server Configuration (add-mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/add-mcp.test.ts](src/__tests__/commands/add-mcp.test.ts)
- [src/__tests__/utils/mcp-config.test.ts](src/__tests__/utils/mcp-config.test.ts)
- [src/commands/add-mcp.ts](src/commands/add-mcp.ts)
- [src/utils/mcp-config.ts](src/utils/mcp-config.ts)

</details>



The `add-mcp` command integrates Bright Data capabilities into AI coding agents by injecting the Bright Data Model Context Protocol (MCP) server configuration into the agent's settings files. This allows agents like Claude Code, Cursor, and Codex to perform web scraping and data discovery tasks directly through the Bright Data infrastructure.

## Implementation Overview

The implementation is split between the command handler `src/commands/add-mcp.ts`, which manages user interaction and flow control, and `src/utils/mcp-config.ts`, which handles the low-level JSON manipulation and filesystem operations.

### Supported Agents and Scopes

The CLI supports three primary coding agents, each with specific configuration paths and supported scopes:

| Agent | Label | Scopes Supported | Default Configuration Path |
| :--- | :--- | :--- | :--- |
| `claude-code` | Claude Code | Global, Project | `~/.claude.json` (Global) / `.claude/settings.json` (Project) |
| `cursor` | Cursor | Global, Project | `~/.cursor/mcp.json` (Global) / `.cursor/mcp.json` (Project) |
| `codex` | Codex | Global Only | `$CODEX_HOME/mcp.json` or `~/.codex/mcp.json` |

Sources: [src/commands/add-mcp.ts:45-51](), [src/utils/mcp-config.ts:84-113]()

## Data Flow and Logic

The `run_add_mcp` function orchestrates the configuration process. It resolves the target agents, determines the installation scope (global vs. project), retrieves the API key, and executes the writers.

### Component Interaction

The following diagram maps the logical flow from user input to the specific code entities responsible for file modification.

**MCP Configuration Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Command / Prompts"]
        Target["Selected Agents"]
        Scope["Global vs Project"]
    end

    subgraph "Code Entity Space (src/commands/add-mcp.ts)"
        run_add_mcp["run_add_mcp()"]
        res_agents["resolve_selected_agents()"]
        res_scope["resolve_scope()"]
        recovery["write_agent_with_recovery()"]
    end

    subgraph "Config Writers (src/utils/mcp-config.ts)"
        claude_w["write_claude_code_mcp()"]
        cursor_w["write_cursor_mcp()"]
        codex_w["write_codex_mcp()"]
        upsert["upsert_mcp_config()"]
    end

    Input --> run_add_mcp
    run_add_mcp --> res_agents
    run_add_mcp --> res_scope
    res_agents --> Target
    res_scope --> Scope
    run_add_mcp --> recovery
    
    recovery -- "claude-code" --> claude_w
    recovery -- "cursor" --> cursor_w
    recovery -- "codex" --> codex_w
    
    claude_w --> upsert
    cursor_w --> upsert
    codex_w --> upsert
```
Sources: [src/commands/add-mcp.ts:210-246](), [src/utils/mcp-config.ts:84-113]()

### The Injected Schema

The configuration injected into the `mcpServers` object follows the standard MCP schema. The CLI uses `npx` to execute the `@brightdata/mcp` package, passing the user's API key via the `API_TOKEN` environment variable.

```typescript
// Defined in get_bright_data_mcp
{
    command: 'npx',
    args: ['@brightdata/mcp'],
    env: {
        API_TOKEN: api_key,
    }
}
```
Sources: [src/utils/mcp-config.ts:25-31]()

## Key Functions and Classes

### Command Handler: `run_add_mcp`
This is the entry point for the `add-mcp` command. It handles:
1. **API Key Resolution**: Calls `resolve_key` to find a valid API token [src/commands/add-mcp.ts:275]().
2. **Agent Selection**: Uses `resolve_selected_agents` which either parses the `--agent` flag or prompts the user via `checkbox` [src/commands/add-mcp.ts:100-127]().
3. **Scope Resolution**: Uses `resolve_scope` to determine if the config should be written to the home directory or the current working directory [src/commands/add-mcp.ts:160-194]().
4. **Execution**: Iterates through selected agents and calls `write_agent_with_recovery`.

### Recovery Flow: `Invalid_mcp_config_error`
If an agent's configuration file contains invalid JSON, the `load_json_object` utility throws an `Invalid_mcp_config_error` [src/utils/mcp-config.ts:11-20]().
The CLI handles this in `write_agent_with_recovery`:
- In **TTY (Interactive)** mode: It warns the user and asks for permission to overwrite the corrupted file [src/commands/add-mcp.ts:223-241]().
- In **Non-TTY** mode: It throws an error, requiring manual intervention [src/commands/add-mcp.ts:224-230]().

### Writer Utility: `upsert_mcp_config`
This internal helper performs the actual file I/O:
1. Loads existing JSON or initializes an empty object `{}` [src/utils/mcp-config.ts:62]().
2. Safely accesses the `mcpServers` key.
3. Merges the `bright-data` entry into `mcpServers`, preserving other existing servers [src/utils/mcp-config.ts:66-72]().
4. Ensures the target directory exists [src/utils/mcp-config.ts:75-76]().
5. Writes the file with restricted permissions (`0o600`) to protect the API key [src/utils/mcp-config.ts:78-81]().

## Configuration Resolution Mapping

The following diagram illustrates how the system maps abstract "Scopes" and "Agents" to physical file paths on the disk.

**Path Resolution Mapping**
```mermaid
graph LR
    subgraph "Resolution Logic"
        Scope["Mcp_scope"]
        Agent["Mcp_agent"]
    end

    subgraph "Filesystem Entities"
        GlobalClaude[".claude.json"]
        ProjClaude[".claude/settings.json"]
        GlobalCursor[".cursor/mcp.json"]
        ProjCursor[".cursor/mcp.json"]
        CodexPath["mcp.json"]
    end

    Scope -- "global" --> GlobalClaude
    Scope -- "project" --> ProjClaude
    Agent -- "claude-code" --> Scope
    
    Agent -- "cursor" --> GlobalCursor
    Agent -- "cursor" --> ProjCursor
    
    Agent -- "codex" --> CodexPath
    CodexPath -.-> Env["$CODEX_HOME"]
```
Sources: [src/utils/mcp-config.ts:84-113](), [src/commands/add-mcp.ts:160-194]()

## Error Handling and Validation

| Scenario | Logic | Source |
| :--- | :--- | :--- |
| **Invalid Agent Flag** | Validates against `mcp_agents` array; exits if unknown. | [src/commands/add-mcp.ts:85-95]() |
| **Conflicting Flags** | Errors if both `--global` and `--project` are provided. | [src/commands/add-mcp.ts:133-138]() |
| **Codex Scope** | Forces `global` scope even if user requests project scope. | [src/commands/add-mcp.ts:140-151]() |
| **Non-Interactive** | Fails if required parameters (agent/scope) are missing in a non-TTY environment. | [src/commands/add-mcp.ts:106-113]() |
| **JSON Corruption** | Detected via `JSON.parse` in `load_json_object`; triggers `Invalid_mcp_config_error`. | [src/utils/mcp-config.ts:44-54]() |

Sources: [src/commands/add-mcp.ts:59-98](), [src/utils/mcp-config.ts:33-55]()

---

# Page: Skills Installer

# Skills Installer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/skill-add.test.ts](src/__tests__/commands/skill-add.test.ts)
- [src/__tests__/commands/skill.test.ts](src/__tests__/commands/skill.test.ts)
- [src/commands/skill-add.ts](src/commands/skill-add.ts)
- [src/commands/skill.ts](src/commands/skill.ts)
- [src/utils/skill-installer/agents.ts](src/utils/skill-installer/agents.ts)
- [src/utils/skill-installer/brightdata-skills.ts](src/utils/skill-installer/brightdata-skills.ts)
- [src/utils/skill-installer/installer.ts](src/utils/skill-installer/installer.ts)
- [src/utils/skill-installer/prompts/search-multiselect.ts](src/utils/skill-installer/prompts/search-multiselect.ts)

</details>



The Skills Installer is a subsystem designed to provision AI coding agents (such as Claude Code, Cursor, or Codex) with specialized Bright Data knowledge and tool definitions. It automates the discovery, downloading, and installation of "skills"—sets of markdown instructions and scripts—into the specific configuration directories used by various AI agents.

## Overview and Data Flow

The installation process follows a specific lifecycle:
1.  **Discovery**: The CLI identifies available skills from a hardcoded registry.
2.  **Agent Detection**: The system scans the local machine for known AI agent configuration directories.
3.  **Interactive Selection**: If run without arguments, the user selects skills and target agents via an interactive TTY prompt.
4.  **Resource Fetching**: The CLI traverses the [brightdata/skills](https://github.com/brightdata/skills) repository via the GitHub Contents API to retrieve skill files.
5.  **Provisioning**: Files are written to a canonical Bright Data directory and then linked (or copied) to the agent-specific directories.

### Entity Mapping: Logic to Code

The following diagram maps high-level installer concepts to their implementation entities in the codebase.

**Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Registry & Config"
        R["BRIGHTDATA_SKILLS"] --- F1["src/utils/skill-installer/brightdata-skills.ts"]
        A["Agent_config Definitions"] --- F2["src/utils/skill-installer/agents.ts"]
    end

    subgraph "Execution Flow"
        H["run_skill_add"] --- F3["src/commands/skill-add.ts"]
        I["installSkillForAgent"] --- F4["src/utils/skill-installer/installer.ts"]
        P["searchMultiselect"] --- F5["src/utils/skill-installer/prompts/search-multiselect.ts"]
    end

    R --> H
    A --> H
    H --> P
    H --> I
```
**Sources:** [src/commands/skill-add.ts:1-21](), [src/utils/skill-installer/installer.ts:175-179]()

## Skill Registry (`BRIGHTDATA_SKILLS`)

Skills are defined as `BrightDataSkill` objects in `src/utils/skill-installer/brightdata-skills.ts`. Each entry contains metadata for display and the remote paths required for fetching content from GitHub.

| Property | Description |
| :--- | :--- |
| `name` | The unique identifier used in `brightdata skill add <name>`. |
| `description` | A brief summary shown in the `list` command and interactive picker. |
| `githubPath` | The repository-relative path for the GitHub API (e.g., `brightdata/skills/search`). |
| `repoPath` | The internal path within the repository to locate the `SKILL.md` and support files. |

**Sources:** [src/utils/skill-installer/brightdata-skills.ts:1-91]()

## Agent Configuration and Detection

The `agents.ts` module defines how the CLI interacts with different AI agents. Each agent is represented by an `Agent_config` [src/utils/skill-installer/agents.ts:48-55]().

### Key Functions
- `detectInstalledAgents`: Iterates through the `agents` record and executes the `detectInstalled` callback for each, which typically checks for the existence of configuration directories in `homedir()` or `XDG_CONFIG_HOME` [src/utils/skill-installer/agents.ts:77-221]().
- `getUniversalAgents`: Returns agents that should always be targeted (e.g., a general `.agents/skills` directory in the project root) [src/utils/skill-installer/agents.ts:46]().

**Sources:** [src/utils/skill-installer/agents.ts:5-55](), [src/commands/skill-add.ts:191-199]()

## Installation Subsystem (`installer.ts`)

The installer manages the physical placement of files on the disk. It supports two modes: `symlink` (default) and `copy` [src/utils/skill-installer/installer.ts:25-34]().

### Path Safety and Sanitization
To prevent directory traversal attacks, the installer uses `isPathSafe` to ensure that any target path remains within the intended base directory [src/utils/skill-installer/installer.ts:44-49](). Skill names are also passed through `sanitizeName` to strip illegal characters [src/utils/skill-installer/installer.ts:36-42]().

### Symlink Implementation
The function `createSymlink` handles the complexity of cross-platform linking:
1.  It resolves the real paths of both target and link to avoid redundant operations [src/utils/skill-installer/installer.ts:105-108]().
2.  On Windows, it uses `junction` as the symlink type [src/utils/skill-installer/installer.ts:150]().
3.  It calculates relative paths to ensure the links remain valid if the parent directory is moved [src/utils/skill-installer/installer.ts:149]().

**Sources:** [src/utils/skill-installer/installer.ts:98-156](), [src/utils/skill-installer/installer.ts:175-230]()

## GitHub Resource Fetching

The CLI does not bundle skill files; it fetches them dynamically to ensure the latest versions are installed.

**Skill Fetching Sequence**
```mermaid
sequenceDiagram
    participant CLI as run_skill_add
    participant GH as GitHub API
    participant FS as Local Filesystem

    CLI->>GH: GET /repos/brightdata/skills/contents/{path}
    GH-->>CLI: JSON (List of files/dirs)
    
    loop For each File
        CLI->>GH: GET download_url
        GH-->>CLI: Raw File Content
    end

    loop For each Directory
        CLI->>CLI: Recursive fetch_skill_files call
    end

    CLI->>FS: writeSkillFiles to ~/.agents/skills/{name}
    CLI->>FS: createSymlink to Agent Dir
```
**Sources:** [src/commands/skill-add.ts:121-184](), [src/commands/skill-add.ts:45-47]()

### IPv4 Preference
Due to known issues with GitHub API connectivity over IPv6 in certain environments, the installer uses `fetch_ipv4_first`. This utility temporarily forces the DNS resolver to prioritize `ipv4first` and disables `autoSelectFamily` in the Node.js `net` module [src/commands/skill-add.ts:82-95]().

## Interactive UI: `searchMultiselect`

When `brightdata skill add` is invoked without a skill name in a TTY environment, it triggers `searchMultiselect` [src/commands/skill-add.ts:180-189]().

- **Filtering**: Users can type to filter the list of skills or agents [src/utils/skill-installer/prompts/search-multiselect.ts:56-62]().
- **Locked Sections**: For agent selection, "Universal" agents are displayed in a locked section that is always included in the installation [src/utils/skill-installer/prompts/search-multiselect.ts:116-133]().
- **Persistence**: The installer saves the user's agent selections to `~/.brightdata/last-skill-agents.json`. These are automatically pre-selected in subsequent runs [src/commands/skill-add.ts:40-44](), [src/commands/skill-add.ts:70-76]().

**Sources:** [src/utils/skill-installer/prompts/search-multiselect.ts:73-204](), [src/commands/skill-add.ts:58-68]()

---

# Page: Account and Zone Management

# Account and Zone Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.npmignore](.npmignore)
- [src/__tests__/commands/budget.test.ts](src/__tests__/commands/budget.test.ts)
- [src/__tests__/commands/search.test.ts](src/__tests__/commands/search.test.ts)
- [src/__tests__/commands/status.test.ts](src/__tests__/commands/status.test.ts)
- [src/__tests__/commands/version.test.ts](src/__tests__/commands/version.test.ts)
- [src/__tests__/utils/config.test.ts](src/__tests__/utils/config.test.ts)
- [src/commands/budget.ts](src/commands/budget.ts)
- [src/commands/status.ts](src/commands/status.ts)
- [src/commands/version.ts](src/commands/version.ts)
- [src/commands/zones.ts](src/commands/zones.ts)
- [src/index.ts](src/index.ts)

</details>



The Account and Zone Management subsystem provides commands for monitoring financial status, inspecting proxy zones, and tracking the status of asynchronous jobs. These commands interact with the Bright Data Control Panel API to provide transparency into account balance, usage costs, and infrastructure configuration.

## Budget and Cost Management

The `budget` command group allows users to check their account balance and breakdown costs by zone. It utilizes specific formatting utilities to present financial and data metrics in a human-readable format.

### Key Implementation Details
- **Balance Tracking**: `handle_budget_balance` fetches the current and pending balance from `/customer/balance` [src/commands/budget.ts:146-170]().
- **Cost Aggregation**: `handle_budget_zones` retrieves all active zones and then concurrently fetches the cost for each zone via `build_zone_cost_endpoint` [src/commands/budget.ts:172-242]().
- **Data Summation**: The `sum_zone_cost` function parses the nested API response (organized by period and item) to calculate total bandwidth (`bw`) and total `cost` [src/commands/budget.ts:67-101]().

### Formatting Utilities
The CLI provides specific helpers for account metrics:
- `format_usd`: Formats numbers to a fixed 2-decimal string prefixed with `$` [src/commands/budget.ts:53-55]().
- `format_bytes`: Converts raw byte counts into B, KB, MB, or GB strings [src/commands/budget.ts:57-65]().

### Budget Data Flow
Title: Budget Cost Aggregation Flow
```mermaid
graph TD
    subgraph "BudgetCommand"
        A["handle_budget_zones"] --> B["get('/zone/get_active_zones')"]
        B --> C["Promise.all(zone_names)"]
        C --> D["get('/zone/cost?zone=...')"]
        D --> E["sum_zone_cost(response)"]
        E --> F["rows.reduce(totals)"]
        F --> G["print_table(table_rows)"]
    end
```
Sources: [src/commands/budget.ts:67-101](), [src/commands/budget.ts:172-242]().

## Zone Management

The `zones` command provides visibility into the proxy infrastructure configured in the user's account.

- **List Zones**: `handle_list_zones` calls `/zone/get_active_zones` and displays a table containing the name and type (e.g., `static`, `residential`) of each zone [src/commands/zones.ts:27-58]().
- **Inspect Zone**: `handle_zone_info` (aliased as `brightdata zones info <name>`) fetches full configuration details for a specific zone from the `/zone` endpoint [src/commands/zones.ts:60-78]().

### Code Entity Mapping
Title: Zone Management Command Mapping
```mermaid
graph LR
    subgraph "CLI Commands"
        ZCMD["zones_command"] -- "action" --> HLZ["handle_list_zones"]
        ZCMD -- "addCommand" --> INFOCMD["info_command"]
        INFOCMD -- "action" --> HZI["handle_zone_info"]
    end

    subgraph "API Endpoints"
        HLZ -- "GET" --> EP1["/zone/get_active_zones"]
        HZI -- "GET" --> EP2["/zone?zone={name}"]
    end
```
Sources: [src/commands/zones.ts:80-93](), [src/commands/zones.ts:27-35](), [src/commands/zones.ts:60-69]().

## Async Job Status

The `status` command is primarily used to track the progress of asynchronous Web Scraper (DCA) snapshot jobs. It integrates with the core polling engine to allow users to block until a job reaches a terminal state.

### Status Lifecycle
The CLI recognizes several "running" statuses: `starting`, `building`, `running`, `pending`, and `queued` [src/commands/status.ts:9-10]().

- **One-shot Check**: By default, `handle_status` fetches the current state once from `/datasets/v3/progress/{job_id}` and prints it [src/commands/status.ts:51-57]().
- **Polling Mode**: If the `--wait` flag is provided, the command uses `poll_until` [src/utils/polling.ts](). It continues to fetch the status until the job is no longer in the `RUNNING_STATUSES` list or the timeout is reached [src/commands/status.ts:85-97]().

### Implementation Entity Space
Title: Status Polling Logic
```mermaid
graph TD
    subgraph "src/commands/status.ts"
        S_CMD["status_command"] --> H_S["handle_status"]
        H_S --> F_S["fetch_status"]
        F_S -- "API Call" --> EP["/datasets/v3/progress/:id"]
        H_S -- "if --wait" --> P_U["poll_until"]
        P_U -- "callback" --> F_S
    end
    
    subgraph "Status Parsing"
        P_U --> E_S["extract_status"]
        E_S -- "checks" --> B1["body.status"]
        E_S -- "checks" --> B2["body.state"]
    end
```
Sources: [src/commands/status.ts:38-45](), [src/commands/status.ts:47-109](), [src/commands/status.ts:27-36]().

## Version Information

The `version` command provides detailed environment information beyond just the CLI version string. This is useful for debugging platform-specific issues.

- **get_version_info**: Collects the CLI name, version (from `package.json`), Node.js version, OS platform, and CPU architecture [src/commands/version.ts:20-26]().
- **Output Modes**: 
    - **Default**: Prints a short string: `brightdata vX.Y.Z` [src/commands/version.ts:30-33]().
    - **Structured**: Using `--json` or `--pretty` triggers the `print` utility to output the full `Version_info` object [src/commands/version.ts:35]().

Sources: [src/commands/version.ts:1-46](), [src/__tests__/commands/version.test.ts:13-20]().

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/browser/daemon.test.ts](src/__tests__/browser/daemon.test.ts)
- [src/__tests__/commands/browser.test.ts](src/__tests__/commands/browser.test.ts)
- [src/__tests__/commands/scraper.test.ts](src/__tests__/commands/scraper.test.ts)
- [src/__tests__/utils/client.retry.test.ts](src/__tests__/utils/client.retry.test.ts)
- [vitest.config.mjs](vitest.config.mjs)

</details>



The Bright Data CLI employs a comprehensive testing suite powered by **Vitest** [vitest.config.mjs:1-15](). The strategy focuses on unit and integration testing of command logic, utility functions, and the browser daemon. The architecture relies heavily on mocking external side effects (network, filesystem, TTY) to ensure deterministic results.

## Test Architecture and Configuration

The test runner is configured to use the Node.js environment and targets files matching `src/**/*.test.ts` [vitest.config.mjs:6-7](). Coverage is measured using the `v8` provider [vitest.config.mjs:9]().

### Test File Layout
- **`src/__tests__/commands/`**: Contains tests for CLI command handlers (e.g., `scraper.test.ts`, `browser.test.ts`). These tests verify flag parsing, API request construction, and output formatting.
- **`src/__tests__/utils/`**: Tests for core infrastructure like the HTTP client's retry logic (`client.retry.test.ts`) and polling engine.
- **`src/__tests__/browser/`**: Focuses on the `BrowserDaemon` lifecycle and IPC communication.

### Natural Language Space to Code Entity Space: Test Infrastructure

| System Concept | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Test Runner** | `vitest` [vitest.config.mjs:3]() | Executes tests and manages globals/mocks. |
| **Command Mocking** | `vi.hoisted` [src/__tests__/commands/scraper.test.ts:9]() | Defines mocks before module imports to intercept dependencies. |
| **HTTP Mocking** | `mocks.post` / `mocks.get` [src/__tests__/commands/scraper.test.ts:23-26]() | Intercepts `src/utils/client.ts` calls. |
| **UI Mocking** | `mocks.print` / `mocks.fail` [src/__tests__/commands/scraper.test.ts:36-42]() | Captures console output and simulates non-TTY environments. |

Sources: [vitest.config.mjs:1-15](), [src/__tests__/commands/scraper.test.ts:1-50](), [src/__tests__/commands/browser.test.ts:1-70]()

## Mocking Patterns

The CLI tests utilize a consistent pattern for mocking core utilities to isolate the logic under test.

### Fetch and HTTP Client Mocking
Commands do not make real network calls. Instead, `src/utils/client.ts` is mocked globally within test files [src/__tests__/commands/scraper.test.ts:23-26](). For specific low-level `fetch` tests, `vi.spyOn(global, 'fetch')` is used to simulate raw HTTP responses [src/__tests__/commands/scraper.test.ts:158-162]().

### Filesystem and TTY Mocking
To prevent tests from polluting the host machine, `node:fs` is mocked to intercept calls like `existsSync` and `readdirSync` [src/__tests__/commands/browser.test.ts:26-31](). TTY-dependent behavior is controlled by setting `is_tty: false` in the `output` utility mock [src/__tests__/commands/scraper.test.ts:41]().

### Browser Daemon Mocking
For browser command tests, the `BrowserDaemon` lifecycle and IPC transport are mocked to avoid spawning actual Playwright instances or opening sockets [src/__tests__/commands/browser.test.ts:33-48]().

### Interaction Diagram: Mocking and Command Execution
The following diagram shows how a command handler (e.g., `handle_browser_open`) interacts with mocked infrastructure during a test.

"Command Execution Flow with Mocks"
```mermaid
sequenceDiagram
    participant T as Vitest Runner
    participant C as handle_browser_open
    participant MA as Mock: utils/auth
    participant MD as Mock: browser/lifecycle
    participant MO as Mock: utils/output

    T->>C: call handle_browser_open(url, opts)
    C->>MA: ensure_authenticated()
    MA-->>C: return "api_key"
    C->>MD: ensure_daemon(session, cfg)
    MD-->>C: void (success)
    C->>MD: send_command(session, {action: "navigate"})
    MD-->>C: return {success: true, data: {status: 200}}
    C->>MO: success("Navigated to...")
    MO-->>C: void
    C->>T: return
```
Sources: [src/__tests__/commands/browser.test.ts:98-140](), [src/__tests__/commands/scraper.test.ts:134-153]()

## Key Test Utilities and Logic

### HTTP Retry Logic Testing
The `compute_backoff` utility is tested to ensure it follows an exponential growth pattern with full-jitter [src/__tests__/utils/client.retry.test.ts:8-39]().
- **Exponential Growth**: Verified by sampling minimum delays across attempts [src/__tests__/utils/client.retry.test.ts:10-22]().
- **Jitter**: Verified by ensuring delays fall within the range `[exp/2, exp]` [src/__tests__/utils/client.retry.test.ts:29-39]().

### Scraper Hint Matching
Tests verify that `SCRAPER_BODY_HINTS` correctly identify specific error strings from the API, such as the "parallel-job cap" or "stub-collector" 403 errors [src/__tests__/commands/scraper.test.ts:103-131](). This ensures the CLI provides actionable advice rather than generic error messages.

### Browser Daemon Unit Tests
The `src/__tests__/browser/daemon.test.ts` file uses elaborate mock classes for Playwright entities (`Mock_browser`, `Mock_context`, `Mock_page`) to test the daemon's internal state management without a real browser [src/__tests__/browser/daemon.test.ts:43-250]().

"Browser Daemon Test Architecture"
```mermaid
graph TD
    subgraph "Test Entity Space"
        T[("Vitest Suite")]
        MB["Mock_browser"]
        MC["Mock_context"]
        MP["Mock_page"]
    end

    subgraph "Code Entity Space"
        BD["BrowserDaemon"]
        HA["handle_request"]
        IS["idle_timer"]
    end

    T -- "instantiates" --> BD
    BD -- "manages" --> MB
    MB -- "contains" --> MC
    MC -- "contains" --> MP
    
    T -- "sends IPC command" --> HA
    HA -- "updates" --> IS
    HA -- "interacts with" --> MP
```
Sources: [src/__tests__/browser/daemon.test.ts:9-18](), [src/__tests__/browser/daemon.test.ts:43-250](), [src/__tests__/commands/browser.test.ts:125-135]()

### Command Argument Validation
Tests for `handle_run_scraper` verify the resolution of inputs from positional arguments, `--urls` flags, and `--input-file` sources [src/__tests__/commands/scraper.test.ts:61-91]().

Sources: [src/__tests__/utils/client.retry.test.ts:1-45](), [src/__tests__/commands/scraper.test.ts:103-173](), [src/__tests__/browser/daemon.test.ts:1-250]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/banner.gif](assets/banner.gif)
- [src/__tests__/browser/snapshot.test.ts](src/__tests__/browser/snapshot.test.ts)
- [src/__tests__/commands/add-mcp.test.ts](src/__tests__/commands/add-mcp.test.ts)
- [src/__tests__/commands/scraper.test.ts](src/__tests__/commands/scraper.test.ts)
- [src/__tests__/utils/client.test.ts](src/__tests__/utils/client.test.ts)
- [src/browser/daemon.ts](src/browser/daemon.ts)
- [src/browser/interaction.ts](src/browser/interaction.ts)
- [src/browser/screenshot.ts](src/browser/screenshot.ts)
- [src/browser/snapshot.ts](src/browser/snapshot.ts)
- [src/commands/add-mcp.ts](src/commands/add-mcp.ts)
- [src/commands/browser.ts](src/commands/browser.ts)
- [src/commands/dataset.ts](src/commands/dataset.ts)
- [src/commands/scraper.ts](src/commands/scraper.ts)
- [src/commands/skill-add.ts](src/commands/skill-add.ts)
- [src/commands/skill.ts](src/commands/skill.ts)
- [src/types/scraper.ts](src/types/scraper.ts)
- [src/utils/client.ts](src/utils/client.ts)
- [src/utils/skill-installer/agents.ts](src/utils/skill-installer/agents.ts)
- [src/utils/skill-installer/brightdata-skills.ts](src/utils/skill-installer/brightdata-skills.ts)
- [src/utils/skill-installer/installer.ts](src/utils/skill-installer/installer.ts)
- [src/utils/skill-installer/prompts/search-multiselect.ts](src/utils/skill-installer/prompts/search-multiselect.ts)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and architectural components within the Bright Data CLI.

## Core Concepts

### AI-Flow
The backend orchestration layer used by Scraper Studio to generate scraper templates from natural language descriptions. The CLI interacts with this via a trigger-and-poll pattern.
*   **Trigger**: `POST /dca/collector/automate_template` [src/commands/scraper.ts:49]()
*   **Polling**: `GET /dca/collector/automate_template/progress` [src/commands/scraper.ts:50]()
*   **Retry Logic**: Implements exponential backoff specifically for the AI-Flow concurrent job cap (HTTP 429) using `AI_TRIGGER_RETRY_BASE_MS` (30s) [src/commands/scraper.ts:74-76]().

### Browser Daemon
A background process that manages a Playwright-controlled Chromium instance. It allows the CLI to maintain a persistent browser session across multiple command executions.
*   **Implementation**: `BrowserDaemon` class in [src/browser/daemon.ts:234]().
*   **Transport**: Uses Unix Domain Sockets on POSIX systems and TCP on Windows (dynamic port assignment based on session name hash) [src/browser/daemon.ts:200-232]().
*   **Lifecycle**: Managed by `ensure_daemon` and `is_daemon_alive` [src/browser/lifecycle.ts:12-15]().

### Collector (DCA)
A "Data Collector Automation" (DCA) entity. In the code, this is synonymous with a "Scraper" created via Scraper Studio.
*   **Collector ID**: A unique identifier (e.g., `c_...`) used to run or heal a scraper [src/types/scraper.ts:56]().
*   **Stub Collector**: A collector created in the Bright Data control panel that does not yet have an AI-generated template [src/commands/scraper.ts:31-39]().

### MCP (Model Context Protocol)
A protocol that allows AI agents (like Claude Code or Cursor) to use the Bright Data CLI as a tool. The CLI provides an `add-mcp` command to inject its configuration into these agents.
*   **Entry Point**: `run_add_mcp` [src/commands/add-mcp.ts:34]().
*   **Config Injection**: Writes to `mcpServers` in agent-specific JSON settings files [src/commands/add-mcp.ts:118-135]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Used to connect the Daemon to Bright Data's Scraping Browser. | [src/commands/browser.ts:20]() |
| **DOM Ref** | A unique identifier (`data-bd-ref`) injected into page elements during a `snapshot` to allow subsequent interactions (click, type) to target specific nodes. | [src/browser/snapshot.ts:4]() |
| **Envelope** | A structured JSON object returned by Scraper commands containing status, metadata, and next-step hints. | [src/types/scraper.ts:55-63]() |
| **Hint** | A human-readable suggestion mapped to specific API error patterns (e.g., mapping a 403 to "Check zone permissions"). | [src/utils/client.ts:8-13]() |
| **Pipeline** | A managed dataset scraping job targeting specific platforms (Amazon, LinkedIn, etc.). | [src/commands/dataset.ts:19-63]() |
| **Snapshot** | A semantic representation of the current page's accessibility tree, optimized for LLM consumption. | [src/browser/snapshot.ts:249-252]() |

---

## Data Flow Diagrams

### Scraper Creation Lifecycle
This diagram bridges the natural language prompt provided by the user to the internal API calls and polling states.

Title: Scraper Studio AI Generation Flow
```mermaid
sequenceDiagram
    participant User
    participant CLI as "handle_create_scraper (scraper.ts)"
    participant API as "Bright Data API (/dca/collector)"
    participant AI as "AI-Flow Engine"

    User->>CLI: brightdata scraper create "extract prices"
    CLI->>API: build_template_request() (POST)
    API-->>CLI: collector_id (c_abc)
    CLI->>API: build_ai_request() (POST /automate_template)
    API-->>CLI: trigger_id (ia_xyz)
    
    loop Polling until "done"
        CLI->>API: GET /automate_template/progress
        API-->>CLI: status: "running" | "done" | "failed"
    end

    CLI->>User: build_create_envelope() -> Success
```
**Sources**: [src/commands/scraper.ts:178-193](), [src/commands/scraper.ts:48-60](), [src/types/scraper.ts:10-40]()

### Browser Daemon IPC Architecture
This diagram shows how CLI commands communicate with the persistent `BrowserDaemon`.

Title: Browser CLI to Daemon IPC Mapping
```mermaid
graph TD
    subgraph "CLI Process Space"
        CMD["brightdata browser click --ref 1"]
        SC["send_command (lifecycle.ts)"]
    end

    subgraph "Daemon Process Space"
        BD["BrowserDaemon (daemon.ts)"]
        PH["Page Handler (Playwright)"]
        DRM["dom_refs Map"]
    end

    CMD -->|1. Action: click| SC
    SC -->|2. JSON via Unix/TCP Socket| BD
    BD -->|3. Lookup ref '1'| DRM
    DRM -->|4. Playwright Selector| PH
    PH -->|5. Click Element| PH
    BD -->|6. Daemon_response| SC
    SC -->|7. print()| CMD
```
**Sources**: [src/browser/daemon.ts:234-245](), [src/browser/lifecycle.ts:14-15](), [src/browser/ipc.ts:18](), [src/browser/snapshot.ts:4-5]()

---

## System Components

### HTTP Client Utilities
The `request` wrapper handles Bright Data specific headers and transient error retries.
*   **Backoff**: Uses `compute_backoff` with jitter [src/utils/client.ts:77-85]().
*   **Error Parsing**: Checks for `x-brd-error` or `x-luminati-error` headers [src/utils/client.ts:122-125]().
*   **Body Hints**: Allows commands to provide custom regex patterns to match against error bodies to provide better context [src/utils/client.ts:19-33]().

### Polling Engine
A standardized utility for tracking long-running asynchronous jobs (AI generation, Dataset snapshots).
*   **Function**: `poll_until<T>` [src/utils/polling.ts]().
*   **Terminal States**: Commands define `RUNNING_STATUSES` (e.g., `starting`, `building`, `running`) and poll until the result exits this set [src/commands/dataset.ts:17]().

### Dataset Registry
A hardcoded map of supported managed datasets and their internal Bright Data IDs.
*   **Map**: `DATASET_IDS` [src/commands/dataset.ts:19-63]().
*   **Input Factories**: `build_input` handles platform-specific parameter mapping (e.g., mapping positional CLI args to `keyword` and `url` for Amazon) [src/commands/dataset.ts:122-162]().

**Sources**: [src/utils/client.ts:3-13](), [src/utils/polling.ts:9](), [src/commands/dataset.ts:15-63]()