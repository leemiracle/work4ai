# Page: SillyTavern Overview

# SillyTavern Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [.github/readme-de_de.md](.github/readme-de_de.md)
- [.github/readme-ja_jp.md](.github/readme-ja_jp.md)
- [.github/readme-ko_kr.md](.github/readme-ko_kr.md)
- [.github/readme-ru_ru.md](.github/readme-ru_ru.md)
- [.github/readme-zh_cn.md](.github/readme-zh_cn.md)
- [.github/readme-zh_tw.md](.github/readme-zh_tw.md)
- [.github/readme.md](.github/readme.md)
- [colab/GPU.ipynb](colab/GPU.ipynb)
- [default/config.yaml](default/config.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/global.d.ts](public/global.d.ts)
- [public/jsconfig.json](public/jsconfig.json)
- [public/lib.js](public/lib.js)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [server.js](server.js)

</details>





## Purpose and Scope

This document provides a high-level overview of the SillyTavern architecture, explaining its purpose as a web-based interface for Large Language Models (LLMs) and describing how its major components interact. It covers the client-server architecture, initialization flow, data storage patterns, and AI integration layer.

For detailed information about specific subsystems, refer to:
- **[Installation and Setup](#1.1)** — Guide for installing and configuring SillyTavern, including Docker deployment, startup scripts, and initial configuration.
- **[System Dependencies and Libraries](#1.2)** — Documentation of the Node.js dependencies, client-side libraries, and their purposes.

---

## What is SillyTavern?

SillyTavern (ST) is a locally installed user interface that allows you to interact with text generation LLMs, image generation engines, and TTS voice models [[.github/readme.md:24-27]](). It acts as a single unified interface for many LLM APIs including KoboldAI, OpenAI, Claude, and local backends [[.github/readme.md:18-21]]().

Core capabilities include:
- **Unified Interface**: Supports providers like Anthropic, Google, Mistral, and OpenRouter [[.github/readme.md:18-21]]().
- **Advanced UI**: Mobile-friendly layout, Visual Novel Mode, and customizable themes [[public/style.css:150-168]]() [[.github/readme.md:18-21]]().
- **Rich Context**: World Info (lorebooks) for dynamic memory management and prompt assembly [[public/scripts/world-info.js:65-81]]() [[.github/readme.md:18-21]]().
- **Extensibility**: Growth potential via third-party extensions for TTS, Stable Diffusion, and more [[public/script.js:190]]() [[.github/readme.md:18-21]]().

---

## System Architecture Overview

SillyTavern follows a client-server architecture where a Node.js backend serves a single-page application (SPA) and proxies requests to external AI services to handle CORS, secret management, and file system persistence.

### High-Level Component Diagram

```mermaid
graph TB
    subgraph Browser["Browser (Client SPA)"]
        index["index.html"]
        script["script.js<br/>Entry Point"]
        
        subgraph ClientCore["Core Modules"]
            worldInfo["world-info.js<br/>world_info object"]
            powerUser["power-user.js<br/>power_user object"]
            groupChat["group-chats.js<br/>groups array"]
            personas["personas.js<br/>user_avatar"]
        end
        
        subgraph AILayer["AI Integration"]
            openai["openai.js<br/>oai_settings"]
            textgen["textgen-settings.js<br/>textgen_settings"]
instruct["instruct-mode.js<br/>instruct_presets"]
        end
    end
    
    subgraph Server["Node.js Backend"]
        serverJS["server.js<br/>Entry Point"]
        globalJS["src/server-global.js<br/>CLI Binary"]
        
        subgraph Storage["Persistence Layer"]
            nodePersist["node-persist"]
            jsonl["JSONL Chat Files"]
            charFiles["Character PNG/JSON"]
        end
    end
    
    subgraph External["External APIs"]
        llms["LLM Providers<br/>OpenAI, Claude, etc."]
    end
    
    index --> script
    script --> ClientCore
    script --> AILayer
    
    openai -->|"POST /api/backends/chat-completions"| serverJS
    serverJS -->|"Forward with Keys"| llms
    
    serverJS --> globalJS
    globalJS --> Storage
```
**Sources**: [package.json:111-140](), [public/script.js:38-114](), [public/scripts/world-info.js:65](), [public/scripts/power-user.js:116](), [public/scripts/group-chats.js:113-116]()

---

## Application Initialization Flow

### Server Startup Sequence
The server entry point is `server.js`, which boots the application via Node.js [[package.json:140]]().

1. **Entry Point**: `server.js` starts the main process [[package.json:140]]().
2. **Global Mode**: If started with `--global`, it uses `src/server-global.js` as the binary entry [[package.json:133-135]]().
3. **Initialization**: `src/server-init.js` handles environment preparation [[package.json:120]]().
4. **Dependencies**: Loads Express and middleware for CORS, compression, and CSRF protection [[package.json:35-57]]().

**Sources**: [package.json:111-140](), [package-lock.json:109-110]()

### Client Initialization Flow
The client-side environment is initialized by loading libraries and core scripts that manage global state.

```mermaid
sequenceDiagram
    participant B as Browser
    participant L as lib.js (Shims)
    participant S as script.js (Init)
    participant API as Express Server
    
    B->>L: initLibraryShims()
    L->>B: Expose Fuse, DOMPurify, hljs
    B->>S: loadSettings()
    S->>API: GET /api/settings
    API-->>S: power_user settings
    S->>S: initOpenAI(oai_settings)
    S->>S: initWorldInfo()
    S->>S: initExtensions()
```
**Sources**: [public/lib.js:9-12](), [public/script.js:1-12](), [public/script.js:113-114](), [public/script.js:49](), [public/script.js:190]()

---

## Data Storage and Persistence

SillyTavern prioritizes local data sovereignty and uses a file-system-based approach for storage [[.github/readme.md:31-32]]().

| Data Type | Persistence Strategy | Relevant Code Entity |
| :--- | :--- | :--- |
| **Chat History** | JSONL (JSON Lines) | `loadGroupChat` [[public/scripts/group-chats.js:195-211]]() |
| **Settings** | JSON (via node-persist) | `power_user` [[public/scripts/power-user.js:116]]() |
| **Characters** | PNG/JSON (Spec V2) | `extractDataFromPng` [[public/scripts/world-info.js:4]]() |
| **Vector Data** | Local DB (vectra) | `vectra` [[package.json:91]]() |

### Metadata and Integrity
Messages and chats are stored with extensive metadata. Groups and characters maintain distinct chat lists [[public/scripts/group-chats.js:235-240]](). SillyTavern uses various utilities to ensure data integrity during character and group validation [[public/scripts/group-chats.js:218-242]]().

**Sources**: [public/scripts/group-chats.js:195-240](), [package.json:91-98]()

---

## AI Integration Layer

The AI integration layer manages communication with diverse LLM backends.

### Provider Integration
SillyTavern integrates with a vast array of providers through specific configuration modules:
- **Chat Completion**: Managed via `openai.js` for OpenAI, Anthropic, and proxies [[public/script.js:99-114]]().
- **Text Completion**: Managed via `textgen-settings.js` for backends like Oobabooga or Tabby [[public/script.js:27-36]]().
- **Instruct Mode**: Formats prompts for specific model requirements using sequences (input, output, system) [[public/scripts/instruct-mode.js:15-48]]().

### Memory and Context
- **World Info**: A system for conditional context injection based on keyword triggers [[public/scripts/world-info.js:27-38]]().
- **Personas**: Manages user identity and description placement within the prompt [[public/scripts/personas.js:88-98]]().

**Sources**: [public/script.js:27-114](), [public/scripts/instruct-mode.js:15-48](), [public/scripts/world-info.js:27-81]()

---

## User Interface and Interaction

The UI is built as a single-page application using jQuery and various client-side libraries.

- **Theming**: Controlled via CSS variables in `:root` and managed by the `power_user` object [[public/style.css:20-133]]() [[public/scripts/power-user.js:159-168]]().
- **Slash Commands**: An extensive command system for automation, handled by `SlashCommandParser` and `SlashCommand` classes [[public/scripts/world-info.js:14-15]]().
- **Group Chats**: Coordination of multiple characters in a single session with various activation strategies [[public/scripts/group-chats.js:122-133]]().

**Sources**: [public/style.css:20-133](), [public/scripts/power-user.js:159-168](), [public/scripts/group-chats.js:122-133](), [public/scripts/world-info.js:14-15]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [.npmrc](.npmrc)
- [Dockerfile](Dockerfile)
- [Start.bat](Start.bat)
- [UpdateAndStart.bat](UpdateAndStart.bat)
- [UpdateForkAndStart.bat](UpdateForkAndStart.bat)
- [default/config.yaml](default/config.yaml)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/global.d.ts](public/global.d.ts)
- [public/jsconfig.json](public/jsconfig.json)
- [public/lib.js](public/lib.js)
- [server.js](server.js)
- [src/config-init.js](src/config-init.js)
- [src/electron/Start.bat](src/electron/Start.bat)
- [src/healthcheck.js](src/healthcheck.js)
- [src/server-init.js](src/server-init.js)
- [start.sh](start.sh)
- [tests/config-init.test.js](tests/config-init.test.js)

</details>



## Purpose and Scope

This document guides users through the technical installation, initial configuration, and deployment of SillyTavern. It details the setup process for local environments and Docker, explains the configuration resolution hierarchy, and documents the application's directory structure and startup lifecycle.

---

## Prerequisites

SillyTavern is a Node.js application requiring a JavaScript runtime. While it supports alternative runtimes like Deno and Bun, Node.js is the primary development and deployment target.

| Runtime | Minimum Version | Recommended |
|---------|----------------|-------------|
| Node.js | 20.x or higher | ✓ Primary |

Hardware requirements are minimal for the UI itself. For local LLM inference, an NVIDIA 3000-series GPU with at least 6GB of VRAM is recommended.

**Sources**: [Dockerfile:1](), [start.sh:8]()

---

## Installation Methods

### 1. Local Installation (Git)

The standard installation involves cloning the repository and installing dependencies. On Windows, `UpdateAndStart.bat` automates the update via `git pull --rebase --autostash` and dependency installation process [UpdateAndStart.bat:14-23](). On Linux/macOS, `start.sh` handles environment setup and module installation [start.sh:1-16]().

```bash
git clone https://github.com/SillyTavern/SillyTavern.git
cd SillyTavern
# On Windows:
./UpdateAndStart.bat
# On Linux/macOS:
./start.sh
```

The startup scripts perform the following:
- **Environment Setting**: Sets `NODE_ENV=production` [UpdateAndStart.bat:22](), [start.sh:12](), [Start.bat:3]().
- **Dependency Management**: Runs `npm install` with flags `--no-save`, `--omit=dev`, and `--ignore-scripts` for security and performance [UpdateAndStart.bat:23](), [start.sh:13](), [Start.bat:4]().

### 2. Docker Deployment

SillyTavern provides a `Dockerfile` based on `node:lts-alpine3.23` [Dockerfile:1]() and a `docker-compose.yml` for simplified orchestration [docker/docker-compose.yml:1-24]().

#### Diagram: Docker Build and Entrypoint Logic

```mermaid
flowchart TD
    Build["Dockerfile"]
    InstDeps["apk add git, git-lfs, tini, su-exec, gcompat, shadow, dos2unix"]
    NPMin["npm ci --omit=dev"]
    Webpack["node ./docker/build-lib.js"]
    Entry["ENTRYPOINT ['tini', '--', './docker-entrypoint.sh']"]
    
    subgraph "docker-entrypoint.sh (Code Entities)"
        CheckUser["id -u"]
        FixPerms["chown -R node:node $CHECK_DIRS"]
        InitConfig["npm run init"]
        RunST["exec $PREFIX node server.js --listen"]
    end

    Build --> InstDeps
    InstDeps --> NPMin
    NPMin --> Webpack
    Webpack --> Entry
    Entry --> CheckUser
    CheckUser --> FixPerms
    FixPerms --> InitConfig
    InitConfig --> RunST
```

**Key Docker Features**:
- **Non-Root Mode**: The entrypoint script supports `PUID` and `PGID` environment variables to map internal container permissions to host user IDs using `usermod` and `groupmod` [docker/docker-entrypoint.sh:58-84]().
- **Startup Initialization**: The `start_sillytavern` function ensures `config/config.yaml` exists by copying from `default/config.yaml` if missing [docker/docker-entrypoint.sh:9-12](). It then executes `npm run init` to auto-populate `config.yaml` with missing values [docker/docker-entrypoint.sh:15]().
- **Signal Handling**: Uses `tini` as an init process to ensure proper kernel signal handling (e.g., SIGTERM) [Dockerfile:53]().

**Sources**: [Dockerfile:1-53](), [docker/docker-entrypoint.sh:1-99](), [docker/docker-compose.yml:1-24]()

---

## Configuration System

### Configuration Resolution Hierarchy

SillyTavern utilizes the `CommandLineParser` class to handle application settings. Configuration is resolved with the following priority:
1. **Command Line Arguments**: Parsed using `yargs` [package.json:97]().
2. **Environment Variables**: Prefixed with `SILLYTAVERN_` [src/command-line.js:210]().
3. **Configuration File**: `config.yaml` or a path specified via `--configPath` [src/command-line.js:58-117]().
4. **Hardcoded Defaults**: Defined in `getDefaultConfig()` [src/command-line.js:53-97]().

#### Diagram: Configuration Loading Flow (Code Entity Space)

```mermaid
flowchart LR
    Start["server.js"]
    Parser["CommandLineParser.parse(process.argv)"]
    Init["initConfig()"]
    ConfigYAML["config.yaml"]
    EnvVars["process.env"]
    FinalArgs["CommandLineArguments object"]

    Start --> Parser
    Parser --> Init
    Init --> ConfigYAML
    Parser --> EnvVars
    ConfigYAML --> FinalArgs
    EnvVars --> FinalArgs
    Parser -- sets globalThis.COMMAND_LINE_ARGS --> FinalArgs
```
The `server.js` script initializes the `CommandLineParser` and calls its `parse` method with `process.argv` [server.js:8](). The resulting `cliArgs` object is then assigned to `globalThis.COMMAND_LINE_ARGS` [server.js:10]().

### Essential Configuration Keys

| Key | CLI Flag | Purpose |
|-----|----------|---------|
| `port` | `--port` | Port for the Express server (Default: 8000) [default/config.yaml:40]() |
| `listen` | `--listen` | Enable network access beyond localhost [default/config.yaml:6]() |
| `whitelistMode` | `--whitelistMode` | Restrict access by IP [default/config.yaml:59]() |
| `basicAuthMode` | `--basicAuthMode` | Enable username/password protection [default/config.yaml:69]() |
| `dataRoot` | `--dataRoot` | Root directory for all user data [default/config.yaml:3]() |
| `ssl` | `--ssl` | Enable HTTPS using `certPath` and `keyPath` [default/config.yaml:48-54]() |

**Sources**: [src/command-line.js:47-210](), [docker/docker-entrypoint.sh:18](), [server.js:8-10](), [default/config.yaml:3-56]()

---

## Data Directory Structure

The application separates core logic from user data. The `dataRoot` contains user-specific subdirectories. In Docker environments, several "core" directories are explicitly managed to prevent permission issues.

### Diagram: Directory Persistence (Natural Language to Code Entity)

```mermaid
flowchart TD
    subgraph "Host Persistence (docker-compose.yml)"
        C_VOL["./config"]
        D_VOL["./data"]
        P_VOL["./plugins"]
        E_VOL["./extensions"]
    end

    subgraph "Container FS (CORE_DIRS)"
        C_DIR["/home/node/app/config"]
        D_DIR["/home/node/app/data"]
        P_DIR["/home/node/app/plugins"]
        EXT_DIR["/home/node/app/public/scripts/extensions/third-party"]
        B_DIR["/home/node/app/backups"]
    end

    C_VOL --> C_DIR
    D_VOL --> D_DIR
    P_VOL --> P_DIR
    E_VOL --> EXT_DIR
```

### Key Directories

| Directory | Purpose | Implementation Reference |
|-----------|---------|--------------------------|
| `config/` | Contains `config.yaml` and security files | [docker/docker-entrypoint.sh:23]() |
| `data/` | User data: characters, chats, and settings | [default/config.yaml:3]() |
| `backups/` | Automated backups of user content | [docker/docker-entrypoint.sh:23]() |
| `plugins/` | Server-side plugins | [docker/docker-entrypoint.sh:23]() |
| `public/scripts/extensions/third-party` | Client-side extensions | [docker/docker-entrypoint.sh:23]() |

**Sources**: [docker/docker-entrypoint.sh:21-23](), [Dockerfile:26-31](), [default/config.yaml:3]()

---

## Application Startup Lifecycle

### Initialization Sequence

1. **Bootstrap**: The entrypoint script (e.g., `start.sh` or `docker-entrypoint.sh`) verifies the Node.js environment and installs dependencies [start.sh:13]().
2. **Configuration Initialization**: `CommandLineParser` is instantiated and `parse()` is called to process command-line arguments, environment variables, and `config.yaml` [server.js:8](). The `dataRoot` is set globally [server.js:9]().
3. **Server Main Import**: The `server-main.js` module is dynamically imported, which handles the core server startup logic [server.js:14]().
4. **Proxy Setup**: `initRequestProxy()` configures global agents for outgoing requests if enabled [src/request-proxy.js:19-55]().
5. **Endpoint Registration**: `server-startup.js` registers Express routers for all subsystems [src/server-startup.js:7-53]().
6. **Deprecation Handling**: `redirectDeprecatedEndpoints()` ensures legacy API calls are routed to the modern RESTful API [src/server-startup.js:69-130]().
7. **Listener Start**: The server begins listening on the configured IPv4/IPv6 addresses [src/command-line.js:15-19]().

**Sources**: [src/command-line.js:109-160](), [src/server-startup.js:1-130](), [src/request-proxy.js:1-63](), [docker/docker-entrypoint.sh:1-19](), [server.js:8-14]()

---

# Page: System Dependencies and Libraries

# System Dependencies and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [default/config.yaml](default/config.yaml)
- [jsconfig.json](jsconfig.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/global.d.ts](public/global.d.ts)
- [public/jsconfig.json](public/jsconfig.json)
- [public/lib.js](public/lib.js)
- [public/lib/cropper.min.js](public/lib/cropper.min.js)
- [public/lib/eventemitter.js](public/lib/eventemitter.js)
- [server.js](server.js)

</details>



This page documents the runtime requirements, server-side dependencies, and client-side libraries used by SillyTavern. It covers the Node.js packages that power the backend services, the JavaScript libraries bundled for the frontend, and the development tooling dependencies.

For information about installing these dependencies and setting up the development environment, see [Installation and Setup](). For details on the build system and bundling process, see [Project Structure and Build System]().

## Runtime Requirements

SillyTavern requires Node.js version 20 or higher as specified in `package.json` [package.json:101](). The application is designed as an ES module (`"type": "module"`) [package.json:112]() and can be executed using multiple JavaScript runtimes via npm scripts [package.json:121-126]():

- **Node.js** (primary runtime): `node server.js` [package.json:121]()
- **Deno**: `deno run --allow-run --allow-net --allow-read --allow-write --allow-sys --allow-env server.js` [package.json:125]()
- **Bun**: `bun server.js` [package.json:126]()

The main entry point is `server.js` [package.json:140]() at the project root, with a global installation entry point at `src/server-global.js` [package.json:134]() exposed via the `sillytavern` bin command [package.json:133]().

Sources: [package.json:100-102](), [package.json:112-135](), [package.json:140]()

## Dependency Architecture

The SillyTavern dependency tree spans the full stack, from low-level Node.js system utilities to high-level browser UI libraries.

### Natural Language to Code Entity Mapping
The following diagram maps high-level system requirements to the specific packages and entry points used in the codebase.

```mermaid
graph TB
    subgraph "System Capabilities"
        ChatUI["Chat UI & Rendering"]
        TokenMgmt["Context & Tokenization"]
        ServerCore["Backend Server & API"]
        Storage["Data Persistence"]
    end

    subgraph "Code Entities (package.json / public/lib.js)"
        Showdown["showdown (Markdown)"]
        DOMPurify["dompurify (Sanitization)"]
        Tiktoken["tiktoken (OpenAI)"]
        Transformers["sillytavern-transformers (Local)"]
        Express["express (Routing)"]
        Helmet["helmet (Security)"]
        NodePersist["node-persist (Server Data)"]
        LocalForage["localforage (Browser Data)"]
    end

    ChatUI --> Showdown
    ChatUI --> DOMPurify
    TokenMgmt --> Tiktoken
    TokenMgmt --> Transformers
    ServerCore --> Express
    ServerCore --> Helmet
    Storage --> NodePersist
    Storage --> LocalForage
```

Sources: [package.json:3-98](), [public/lib.js:5-27]()

## Server-Side Dependencies

The server-side dependencies are organized into functional categories. All versions are managed in `package.json` [package.json:3-98]().

### Web Framework and HTTP

| Package | Version | Purpose |
|---------|---------|---------|
| `express` | ^4.21.0 | Core web application framework providing routing and middleware [package.json:51]() |
| `body-parser` | ^1.20.2 | Request body parsing middleware [package.json:35]() |
| `compression` | ^1.8.1 | Response compression middleware [package.json:41]() |
| `cors` | ^2.8.5 | Cross-Origin Resource Sharing middleware [package.json:44]() |
| `helmet` | ^8.1.0 | Security headers middleware [package.json:57]() |
| `multer` | ^2.1.1 | Multipart form data handling for file uploads [package.json:74]() |
| `response-time` | ^2.3.4 | Response time tracking middleware [package.json:82]() |
| `ws` | ^8.18.3 | WebSocket server implementation [package.json:95]() |

Sources: [package.json:35-95]()

### Security and Authentication

| Package | Version | Purpose |
|---------|---------|---------|
| `csrf-sync` | ^4.2.1 | CSRF token generation and validation [package.json:46]() |
| `cookie-parser` | ^1.4.6 | Cookie parsing middleware [package.json:42]() |
| `cookie-session` | ^2.1.1 | Cookie-based session middleware [package.json:43]() |
| `ip-matching` | ^2.1.2 | IP address whitelist matching [package.json:63]() |
| `ip-regex` | ^5.0.0 | IP address validation [package.json:64]() |
| `ipaddr.js` | ^2.2.0 | IP address manipulation [package.json:65]() |
| `host-validation-middleware` | ^0.1.1 | Host header validation [package.json:59]() |

Sources: [package.json:42-65]()

### AI and Machine Learning

```mermaid
graph LR
    subgraph "Tokenization Pipeline"
        tiktoken["tiktoken ^1.0.22"]
        sentencepiece["@agnai/sentencepiece-js ^1.1.1"]
        webtokenizers["@agnai/web-tokenizers ^0.1.3"]
    end
    
    subgraph "Inference Adapters"
        transformers["sillytavern-transformers 2.14.6"]
        horde["@zeldafan0225/ai_horde ^5.2.0"]
    end
    
    subgraph "Memory & RAG"
        vectra["vectra ^0.2.2"]
    end
    
    tiktoken --> Prompt["Prompt Assembly"]
    sentencepiece --> Prompt
    transformers --> Local["Local Generation"]
    horde --> Cloud["Horde Generation"]
    vectra --> Context["Context Retrieval"]
```

| Package | Version | Purpose |
|---------|---------|---------|
| `tiktoken` | ^1.0.22 | OpenAI's tokenization library for GPT models [package.json:89]() |
| `@agnai/sentencepiece-js` | ^1.1.1 | SentencePiece tokenization [package.json:4]() |
| `@agnai/web-tokenizers` | ^0.1.3 | HuggingFace tokenizers for web use [package.json:5]() |
| `sillytavern-transformers` | 2.14.6 | Custom fork for local inference [package.json:86]() |
| `@zeldafan0225/ai_horde` | ^5.2.0 | AI Horde distributed inference client [package.json:31]() |
| `vectra` | ^0.2.2 | Vector database for RAG [package.json:91]() |

Sources: [package.json:4-91]()

### Image Processing

SillyTavern uses the Jimp ecosystem for server-side image manipulation, supporting formats like AVIF, WebP, and TIFF, primarily for character card metadata and sprite processing.

| Package | Version | Purpose |
|---------|---------|---------|
| `@jimp/core` | ^1.6.0 | Core image manipulation library [package.json:7]() |
| `@jimp/wasm-*` | ^1.6.0 | WASM-accelerated codecs (AVIF, JPEG, PNG, WebP) [package.json:25-28]() |
| `image-size` | ^2.0.2 | Fast image dimension detection [package.json:62]() |
| `png-chunk-text` | ^1.0.0 | PNG metadata extraction [package.json:78]() |
| `png-chunks-extract` | ^1.0.0 | PNG chunk parsing [package.json:79]() |

Sources: [package.json:7-79]()

## Client-Side Libraries

Client-side libraries are bundled through Webpack and exposed via `public/lib.js` [public/lib.js:1-138](). This file serves two purposes:
1. Provides ES module exports for modern code.
2. Initializes legacy global shims via `initLibraryShims()` [public/lib.js:34-82]() for extension compatibility.

The compilation is handled by the `webpack-serve` middleware, which recreates a minimal dev-server environment [src/middleware/webpack-serve.js:7-12]().

### Core Client Libraries

The following libraries are bundled and exposed by `public/lib.js`:

| Library | Export Name | Purpose |
|---------|-------------|---------|
| `lodash` | `lodash` | Utility functions for data manipulation [public/lib.js:5]() |
| `Fuse.js` | `Fuse` | Fuzzy search for filtering features [public/lib.js:6]() |
| `DOMPurify` | `DOMPurify` | HTML sanitization for XSS prevention [public/lib.js:7]() |
| `highlight.js` | `hljs` | Syntax highlighting for code blocks [public/lib.js:8]() |
| `localforage` | `localforage` | Client-side storage abstraction [public/lib.js:9]() |
| `Handlebars` | `Handlebars` | Template engine for UI components [public/lib.js:10]() |
| `diff-match-patch` | `DiffMatchPatch` | Text diffing for chat swipes [public/lib.js:13]() |
| `showdown` | `showdown` | Markdown to HTML conversion [public/lib.js:16]() |
| `morphdom` | `morphdom` | Efficient DOM diffing and patching [public/lib.js:21]() |
| `chevrotain` | `chevrotain` | Parser library for slash commands [public/lib.js:25]() |
| `fflate` | `gzipSync`, `gzip` | Zlib/Gzip compression for data exports [public/lib.js:26]() |
| `js-sha256` | `sha256` | SHA-256 hashing for integrity checks [public/lib.js:27]() |

Sources: [public/lib.js:5-138](), [src/middleware/webpack-serve.js:5-24]()

### Library Shimming System

The `initLibraryShims()` function [public/lib.js:34-82]() ensures backward compatibility with older extensions by exposing libraries on the `window` object if they are not already present.

```javascript
export function initLibraryShims() {
    if (!window) {
        return;
    }
    if (!('Fuse' in window)) {
        // @ts-ignore
        window.Fuse = Fuse;
    }
    // ...
}
```
[public/lib.js:34-41]()

Sources: [public/lib.js:34-82]()

## Global Type Definitions

The `public/global.d.ts` file defines the core data structures used throughout the client-side application, ensuring type safety for chat messages, characters, and settings.

### Core Architecture Types

```mermaid
classDiagram
    class ChatMessage {
        +String name
        +String mes
        +Boolean is_user
        +Boolean is_system
        +Number swipe_id
        +ChatMessageExtra extra
    }
    class BaseMessageExtra {
        +String api
        +String model
        +Number token_count
        +FileAttachment[] files
        +ToolInvocation[] tool_invocations
    }
    class Group {
        +String id
        +String name
        +String[] members
        +Number generation_mode
    }
    ChatMessage *-- BaseMessageExtra
```

### Key Data Interfaces

- **ChatMessage**: Represents a single entry in a chat history, containing the message text (`mes`), user flag (`is_user`), and metadata (`extra`) [public/global.d.ts:66-81]().
- **BaseMessageExtra**: Contains metadata about the message generation, including the API used, model name, token count, and file attachments [public/global.d.ts:90-128]().
- **Group**: Defines group chat metadata, including member lists and generation modes [public/global.d.ts:26-43]().
- **SillyTavern Global**: Exposes core context and library access via `window.SillyTavern` [public/global.d.ts:176-180]().

Sources: [public/global.d.ts:26-180]()

## Development Dependencies

Development dependencies are specified in `package.json` [package.json:141-174]() for linting and type checking.

### Linting and Code Quality

ESLint configuration is defined in `.eslintrc.cjs` [eslintrc.cjs:1-129](), enforcing strict rules for both server-side (Node.js) and browser-side code.

- **Server Environment**: Node.js and ES6 [eslintrc.cjs:18-21]().
- **Browser Environment**: Browser and jQuery [eslintrc.cjs:50-54]().
- **Rules**: Strict indentation (4 spaces), mandatory semicolons, and JSDoc validation [eslintrc.cjs:83-91]().

Sources: [package.json:169](), [.eslintrc.cjs:1-129]()

### TypeScript and Type Acquisition

The `public/jsconfig.json` [public/jsconfig.json:1-29]() enables the TypeScript language service to perform type checking on standard JavaScript files (`checkJs: true`). It excludes the `node_modules` and `lib` directories from scanning [public/jsconfig.json:18-25]().

Sources: [public/jsconfig.json:1-29]()

## Internal and Polyfilled Libraries

The `public/lib/` directory contains standalone scripts and polyfills that are not managed via npm but are essential for specific UI features:

- **EventEmitter**: A custom implementation for client-side pub/sub events with support for `autoFireAfterEmit` [public/lib/eventemitter.js:31-35](). It supports prioritized listeners via `makeFirst` and `makeLast` [public/lib/eventemitter.js:66-107]().
- **Cropper.js**: Used for character avatar cropping [public/lib/cropper.min.js:1-10]().

Sources: [public/lib/eventemitter.js:1-197](), [public/lib/cropper.min.js:1-10]()

## External Libraries (Not Bundled)

Some libraries are loaded directly or maintained as separate files and are declared as globals in the type system:

- `pdfjsLib`: PDF rendering support [public/global.d.ts:172]().
- `ePub`: EPUB reader support [public/global.d.ts:173]().
- `quickReplyApi`: API for Quick Reply extensions [public/global.d.ts:174]().

Sources: [public/global.d.ts:172-174]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/command-line.js](src/command-line.js)
- [src/endpoints/backgrounds.js](src/endpoints/backgrounds.js)
- [src/endpoints/image-metadata.js](src/endpoints/image-metadata.js)
- [src/endpoints/nanogpt.js](src/endpoints/nanogpt.js)
- [src/endpoints/thumbnails.js](src/endpoints/thumbnails.js)
- [src/server-main.js](src/server-main.js)
- [src/server-startup.js](src/server-startup.js)

</details>



## Purpose and Scope

This document describes the high-level architecture of SillyTavern, covering the three-tier client-server model, initialization sequences, routing patterns, and data storage mechanisms. It focuses on how major components are organized and how they communicate.

For information about specific subsystems, see:
- Application startup and module loading: [Application Lifecycle and Initialization](#2.1)
- Server routing patterns and endpoints: [Server Architecture and Routing](#2.2)
- Inter-module communication: [Event System and Module Communication](#2.3)
- Client-Server communication and sync: [Client-Server Data Flow](#2.4)
- User authentication and security: [Authentication and Security](#2.5)

---

## Three-Tier Architecture

SillyTavern follows a classic three-tier architecture that separates presentation, application logic, and data storage concerns.

### Architecture Overview

```mermaid
graph TB
    subgraph Tier1["Tier 1: Client Layer (Browser)"]
        IndexHTML["index.html<br/>Main UI Structure"]
        ScriptJS["script.js<br/>firstLoadInit()<br/>Generate()<br/>getCharacters()"]
        LibJS["lib.js<br/>Third-party Libraries"]
        
        subgraph CoreModules["Core Modules"]
            PowerUser["power-user.js<br/>power_user settings<br/>loadPowerUserSettings()"]
            WorldInfo["world-info.js<br/>getWorldInfoPrompt()<br/>world_info object"]
            GroupChats["group-chats.js<br/>groups array<br/>generateGroupWrapper()"]
            OpenAI["openai.js<br/>sendOpenAIRequest()<br/>setupChatCompletionPromptManager()"]
            TextGen["textgen-settings.js<br/>generateTextGenWithStreaming()"]
        end
        
        subgraph UIComponents["UI Components"]
            Tags["tags.js<br/>tag_map<br/>printTagFilters()"]
            Personas["personas.js<br/>user_avatar<br/>initPersonas()"]
        end
        
        subgraph ScriptingSystem["Scripting System"]
            SlashCommands["slash-commands.js<br/>SlashCommandParser<br/>executeSlashCommandsOnChatInput()"]
            Macros["MacroAutoComplete.js<br/>initMacroAutoComplete()"]
        end
    end
    
    subgraph Tier2["Tier 2: Application Layer (Node.js)"]
        ServerJS["server.js<br/>Bootstrap Entry Point"]
        ServerMain["server-main.js<br/>Express App Setup"]
        
        subgraph MiddlewareStack["Middleware Stack"]
            Whitelist["whitelist.js<br/>getWhitelistMiddleware()"]
            BasicAuth["basicAuth.js<br/>basicAuthMiddleware()"]
            CSRF["csrf-sync<br/>CSRF Protection"]
        end
        
        subgraph APIRoutes["API Routes"]
            CharactersAPI["src/endpoints/characters.js<br/>router.post('/all')"]
            ChatsAPI["src/endpoints/chats.js<br/>router.post('/save')"]
            SettingsAPI["src/endpoints/settings.js<br/>router.post('/update')"]
            GroupsAPI["src/endpoints/groups.js<br/>router.post('/edit')"]
            ThumbnailsAPI["src/endpoints/thumbnails.js<br/>generateThumbnail()"]
            BackgroundsAPI["src/endpoints/backgrounds.js<br/>router.post('/all')"]
        end
    end
    
    subgraph Tier3["Tier 3: Data Layer (File System)"]
        DataRoot["globalThis.DATA_ROOT/<br/>Configurable Base"]
        
        subgraph UserDirectories["User Directories"]
            Characters["characters/<br/>*.png with metadata"]
            Chats["chats/<br/>*.jsonl format"]
            Settings["settings.json"]
            Backups["backups/<br/>chat_*.jsonl"]
            Thumbnails["thumbnails/<br/>Cached images"]
            Backgrounds["backgrounds/<br/>User-uploaded images"]
        end
    end
    
    IndexHTML --> ScriptJS
    ScriptJS --> LibJS
    ScriptJS --> PowerUser
    ScriptJS --> WorldInfo
    ScriptJS --> GroupChats
    ScriptJS --> OpenAI
    ScriptJS --> TextGen
    ScriptJS --> SlashCommands
    
    ScriptJS -.HTTP.-> ServerMain
    OpenAI -.HTTP.-> ServerMain
    TextGen -.HTTP.-> ServerMain
    
    ServerJS --> ServerMain
    ServerMain --> Whitelist
    Whitelist --> BasicAuth
    BasicAuth --> CSRF
    
    CSRF --> CharactersAPI
    CSRF --> ChatsAPI
    CSRF --> SettingsAPI
    CSRF --> GroupsAPI
    CSRF --> ThumbnailsAPI
    CSRF --> BackgroundsAPI
    
    CharactersAPI --> Characters
    ChatsAPI --> Chats
    SettingsAPI --> Settings
    ChatsAPI --> Backups
    ThumbnailsAPI --> Thumbnails
    BackgroundsAPI --> Backgrounds
```

**Sources:** [public/script.js:1-300](), [src/server-main.js:103-189](), [public/scripts/power-user.js:116-180](), [public/scripts/world-info.js:27-60](), [public/scripts/group-chats.js:122-133](), [src/endpoints/thumbnails.js:1-162](), [src/endpoints/backgrounds.js:1-156]()

---

## Server Architecture

### Entry Point and Initialization

**Server Bootstrap Sequence**

The server initialization follows a two-stage process starting from `server.js` [src/server-main.js:23]():

```mermaid
sequenceDiagram
    participant Node as "Node.js Process"
    participant ServerJS as "server.js"
    participant CLI as "CommandLineParser"
    participant ServerMain as "server-main.js"
    participant Express as "Express App"
    
    Node->>ServerJS: "Execute Entry Point"
    ServerJS->>ServerJS: "console.log(Node version)"
    ServerJS->>CLI: "new CommandLineParser()"
    CLI->>CLI: "parse(process.argv)"
    CLI-->>ServerJS: "cliArgs {dataRoot, config}"
    ServerJS->>ServerJS: "globalThis.DATA_ROOT = cliArgs.dataRoot"
    ServerJS->>ServerJS: "globalThis.COMMAND_LINE_ARGS = cliArgs"
    ServerJS->>ServerJS: "process.chdir(serverDirectory)"
    ServerJS->>ServerMain: "import('./src/server-main.js')"
    ServerMain->>Express: "express()"
    Express->>Express: "Apply middleware stack"
    Express->>Express: "Register API routes"
    Express-->>ServerMain: "app.listen(port)"
```

The bootstrap performs critical environment setup:
- Sets `globalThis.DATA_ROOT` from CLI arguments [src/server-main.js:92]().
- Changes the working directory to the `serverDirectory` [src/server-main.js:23]().
- Imports `src/server-main.js` to initialize the Express application and its middleware stack [src/server-main.js:23]().

**Sources:** [src/server-main.js:1-189]()

### API Endpoint Structure

**API Routes by Resource**

API endpoints follow REST conventions and are organized by resource. Major backend logic is housed in `src/endpoints/`:

- **Characters**: Handles character card parsing, creation, and metadata extraction via `src/endpoints/characters.js`.
- **Chats**: Manages chat persistence and JSONL formatting. The backend for group chats is handled via `src/endpoints/chats.js` [public/scripts/group-chats.js:196-200]().
- **Settings**: Synchronizes user preferences between the client and `settings.json` via `src/endpoints/settings.js`.
- **Groups**: Manages group chat metadata and membership via `src/endpoints/groups.js` [public/scripts/group-chats.js:156-160]().
- **Thumbnails**: Generates and serves optimized image thumbnails via `src/endpoints/thumbnails.js` [src/endpoints/thumbnails.js:103-138]().
- **Backgrounds**: Manages user-uploaded background images, including deletion, renaming, and metadata handling via `src/endpoints/backgrounds.js` [src/endpoints/backgrounds.js:68-156]().

**Sources:** [public/scripts/group-chats.js:155-160](), [public/scripts/group-chats.js:195-200](), [src/endpoints/thumbnails.js:1-162](), [src/endpoints/backgrounds.js:1-156]()

---

## Client Architecture

### Frontend Entry Point

**Client Initialization Sequence**

The client initialization begins with the browser loading `public/script.js` as the main orchestrator module.

```mermaid
graph TB
    Browser["Browser Load"]
    
    Browser --> IndexHTML["index.html<br/>DOM Structure"]
    IndexHTML --> LibJS["lib.js<br/>Third-party Libraries"]
    LibJS --> ScriptJS["script.js<br/>Module Imports"]
    
    ScriptJS --> WaitDOM["await DOM Ready"]
    WaitDOM --> FirstLoad["firstLoadInit()"]
    
    FirstLoad --> InitCSRF["fetch('/csrf-token')"]
    FirstLoad --> InitCore["Core Initialization"]
    
    InitCore --> InitSecrets["initSecrets()"]
    InitCore --> InitLocales["initLocales()"]
    InitCore --> InitSlash["initDefaultSlashCommands()"]
    InitCore --> InitExtensions["initExtensions()"]
    
    InitCore --> GetSettings["getSettings()"]
    GetSettings --> GetChars["getCharacters()"]
```

**Sources:** [public/script.js:1-250](), [public/scripts/secrets.js:216]()

### Main Orchestrator (script.js)

The `script.js` file serves as the central coordinator for all client-side functionality. It manages:
- **Global State**: Holds references to active collections like `characters`, `groups` [public/scripts/group-chats.js:113](), and the current `chat`.
- **Generation Flow**: Orchestrates the generation pipeline, including prompt construction via `PromptManager` [public/script.js:220]() and provider-specific requests like `sendOpenAIRequest` [public/script.js:104]().
- **Event Handling**: Emits and listens for application-wide events via `eventSource` [public/script.js:33]().

**Sources:** [public/script.js:1-100](), [public/script.js:100-114](), [public/scripts/power-user.js:3-34](), [public/scripts/group-chats.js:113]()

---

## Data Storage Architecture

### File-Based Storage Model

SillyTavern uses a hierarchical file system for all persistent data, rooted at `globalThis.DATA_ROOT` [src/server-main.js:92]().

**User Directories**
When user accounts are enabled (`enableUserAccounts: true` in `config.yaml`), each user receives an isolated directory structure containing characters, chats, worlds, and settings.

**Character Storage Format**
Characters are stored in the `characters` folder, typically as PNG images with embedded metadata. The client uses `extractDataFromPng` and Spec V2 parsing to load these [public/scripts/world-info.js:4]().

**Chat Storage Format**
Chats use a JSONL (JSON Lines) format for efficiency and integrity. The client interacts with these via endpoints like `/api/chats/group/get` [public/scripts/group-chats.js:196]().

**Thumbnail Storage**
Generated thumbnails for backgrounds, avatars, and personas are cached in dedicated `thumbnails` subdirectories to improve loading performance [src/endpoints/thumbnails.js:30-51]().

**Sources:** [src/server-main.js:92](), [public/scripts/world-info.js:4](), [public/scripts/group-chats.js:195-200](), [src/endpoints/thumbnails.js:30-51]()

---

## Key Integration Points

### Global Context and Event System

Modules and extensions communicate through a central `eventSource` found in `public/script.js` [public/script.js:33](). This pub/sub pattern allows decoupled systems (like World Info or Extensions) to react to application state changes such as character selection (`event_types.CHARACTER_SELECTED`) or persona changes (`event_types.PERSONA_CHANGED` [public/scripts/personas.js:166]()).

The `power_user` object in `public/scripts/power-user.js` serves as the primary configuration store for UI and behavioral preferences, including tokenizer selection, streaming speed, and UI scaling [public/scripts/power-user.js:116-180]().

**Sources:** [public/script.js:1-100](), [public/scripts/power-user.js:116-180](), [public/scripts/personas.js:166](), [public/script.js:33]()

---

# Page: Application Lifecycle and Initialization

# Application Lifecycle and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/welcome.css](public/css/welcome.css)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/events.js](public/scripts/events.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/itemized-prompts.js](public/scripts/itemized-prompts.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/templates/welcomePanel.html](public/scripts/templates/welcomePanel.html)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/welcome-screen.js](public/scripts/welcome-screen.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/command-line.js](src/command-line.js)
- [src/endpoints/backgrounds.js](src/endpoints/backgrounds.js)
- [src/endpoints/image-metadata.js](src/endpoints/image-metadata.js)
- [src/endpoints/nanogpt.js](src/endpoints/nanogpt.js)
- [src/endpoints/thumbnails.js](src/endpoints/thumbnails.js)
- [src/server-main.js](src/server-main.js)
- [src/server-startup.js](src/server-startup.js)

</details>



This page documents the bootstrap process and initialization sequence for both the server and client components of SillyTavern. It covers how the application starts up, loads configuration, initializes modules, and prepares for user interaction.

---

## Overview

SillyTavern follows a two-phase initialization model:

1.  **Server-side initialization**: The Node.js process starts, parses command line arguments, loads configuration from YAML, and initializes the Express server and middleware.
2.  **Client-side initialization**: The browser loads `index.html`, executes the JavaScript bootstrap in `script.js`, and orchestrates the loading of all subsystems through `firstLoadInit()`.

Both phases must complete successfully before the application is ready for user interaction. The client emits lifecycle events (`APP_INITIALIZED` and `APP_READY`) that extensions and subsystems can listen to.

---

## Server Bootstrap Process

### Entry Point and Command Line Processing

The server initialization begins at [src/server-main.js:1-104](). The entry script performs minimal setup before delegating to the main server module.

Title: Server Startup Sequence
```mermaid
sequenceDiagram
    participant Process as "Node Process"
    participant server as "server.js"
    participant CLP as "CommandLineParser (src/command-line.js)"
    participant SM as "server-main (src/server-main.js)"
    participant config as "config.yaml (default/config.yaml)"

    Process->>server: "Execute entry point"
    server->>CLP: "new CommandLineParser().parse(process.argv)"
    CLP-->>server: "Return cliArgs"
    server->>server: "Set globalThis.DATA_ROOT"
    server->>server: "Set globalThis.COMMAND_LINE_ARGS"
    server->>server: "process.chdir(serverDirectory)"
    server->>SM: "await import('./src/server-main.js')"
    SM->>config: "Load configuration via getConfigValue()"
    SM->>SM: "Initialize Express app"
    SM->>SM: "Start listening on port"
```

**Key Global Variables Set:**
*   `globalThis.DATA_ROOT`: Root directory for user data (defaults to `./data` or set via `--dataRoot`). [src/server-main.js:162-162]()
*   `globalThis.COMMAND_LINE_ARGS`: Object containing all parsed CLI arguments. [src/server-main.js:92-92]()
*   `process.chdir(serverDirectory)`: Ensures the working directory is set to the server root. [src/server-main.js:23-23]()

Sources: [src/server-main.js:1-104](), [src/command-line.js:1-10](), [src/server-directory.js:1-3]()

---

### Configuration Loading

Configuration is managed via `src/util.js`. The system prefers environment variables, then `config.yaml` values, then hardcoded defaults.

Title: Configuration Resolution Logic
```mermaid
flowchart TD
    Start["getConfigValue(key, default, type)"] --> CheckEnv{"Env Var\nSILLYTAVERN_[KEY]?"}
    CheckEnv -->|Yes| ReturnEnv["Return env value"]
    CheckEnv -->|No| CheckCache{"CACHED_CONFIG\nexists?"}
    
    CheckCache -->|Yes| GetValue["_.get(config, key)"]
    CheckCache -->|No| ParseYAML["yaml.parse(config.yaml)"]
    
    ParseYAML --> CacheConfig["CACHED_CONFIG = config"]
    CacheConfig --> GetValue
    
    GetValue --> CheckNull{"Value is\nundefined?"}
    CheckNull -->|Yes| ReturnDefault["Return default parameter"]
    CheckNull -->|No| ReturnConfig["Return config value"]
    
    ReturnEnv --> TypeConvert["Apply type conversion"]
    ReturnConfig --> TypeConvert
    ReturnDefault --> TypeConvert
    TypeConvert --> Final["Return typed value"]
```

**Configuration Sources (Priority Order):**
1.  **Environment variables**: Prefixed with `SILLYTAVERN_`, converted via `keyToEnv`. [src/util.js:38-38](), [src/util.js:90-95]()
2.  **`config.yaml` file**: Loaded from `CONFIG_PATH` and cached in `CACHED_CONFIG`. [src/util.js:29-30](), [src/util.js:55-79]()
3.  **Default values**: Hardcoded fallbacks provided during the call to `getConfigValue`. [src/util.js:88-88]()

Sources: [src/util.js:29-109](), [default/config.yaml:1-114]()

---

## Client Bootstrap Process

### Client Initialization Sequence (`firstLoadInit`)

The `firstLoadInit()` function in `public/script.js` is the primary orchestrator for the frontend. It follows a strict sequence to ensure dependencies are met.

Title: Frontend firstLoadInit Sequence
```mermaid
flowchart TD
    Start["firstLoadInit()"] --> CSRF["Fetch CSRF token\nGET /csrf-token"]
    CSRF --> Loader["showLoader()"]
    Loader --> PM_Migrate["registerPromptManagerMigration()"]
    PM_Migrate --> Libs["initLibraryShims()"]
    Libs --> Secrets["initSecrets()"]
    Secrets --> Locales["initLocales()"]
    Locales --> SlashCmds["initDefaultSlashCommands()"]
    SlashCmds --> Extensions["initExtensions()"]
    Extensions --> Settings["getSettings()"]
    Settings --> Data["Load Data\n(Characters, Avatars, Backgrounds)"]
    Data --> Subsystems["Init Subsystems\n(Tokenizers, World Info)"]
    Subsystems --> InitEvent["eventSource.emit(APP_INITIALIZED)"]
    InitEvent --> HideLoader["hideLoader()"]
    HideLoader --> ReadyEvent["eventSource.emit(APP_READY)"]
```

**Initialization Phases:**

1.  **Security & Basics**: Fetching the CSRF token is one of the first network requests. Library shims for external dependencies (lodash, showdown, etc.) are applied next via `initLibraryShims`. [public/script.js:9-12]()
2.  **Core Systems**: `initSecrets` loads encrypted keys [public/scripts/secrets.js:216](), followed by `initLocales` for i18n support [public/scripts/i18n.js:233]().
3.  **Command & API Registry**: Default slash commands are registered via `initDefaultSlashCommands` [public/script.js:191](). API-specific settings (OpenAI, NovelAI, etc.) are loaded via their respective `init` functions [public/script.js:113-144]().
4.  **Extensions**: `initExtensions` loads the manifests and initializes the extension framework [public/script.js:190]().
5.  **Data Loading**: Character cards, groups, and tags are fetched using functions like `getGroups` [public/scripts/group-chats.js:58]() and `initTags` [public/script.js:210]().
6.  **Finalization**: The system emits `APP_INITIALIZED` to let extensions perform post-load logic, then `APP_READY` once the UI is visible. [public/scripts/events.js:4-5]()

Sources: [public/script.js:1-250](), [public/scripts/secrets.js:216-216](), [public/scripts/i18n.js:233-233](), [public/scripts/extensions.js:190-190](), [public/scripts/events.js:4-5]()

---

### Subsystem Initialization

Many modules require specific internal setup during the client bootstrap phase.

| Subsystem | Initialization Function | File Pointer |
| :--- | :--- | :--- |
| **World Info** | `initWorldInfo()` | [public/script.js:49-49]() |
| **Power User** | `loadPowerUserSettings()` | [public/script.js:79-79]() |
| **Tokenizers** | `initTokenizers()` | [public/scripts/tokenizers.js:234-234]() |
| **Personas** | `initUserAvatar()` | [public/scripts/personas.js:141-145]() |
| **KoboldAI** | `initKoboldSettings()` | [public/script.js:24-24]() |
| **OpenAI** | `initOpenAI()` | [public/script.js:113-113]() |
| **Instruct Mode**| `loadInstructMode()` | [public/script.js:430-430]() |

Sources: [public/script.js:1-250](), [public/scripts/world-info.js:49-49](), [public/scripts/power-user.js:79-79](), [public/scripts/instruct-mode.js:111-111](), [public/scripts/personas.js:141-145]()

---

## Content Seeding and Directory Setup

On server startup, the system ensures that user directories and default content are synchronized.

### Directory Initialization
The server ensures public directories and user-specific subdirectories exist via `ensurePublicDirectoriesExist()`. This includes paths for `characters`, `chats`, `worlds`, and `thumbnails`. [src/users.js:113-130]().

Title: User Directory Map
```mermaid
classDiagram
    class UserDirectoryList {
        +String root
        +String characters
        +String chats
        +String worlds
        +String thumbnails
        +String avatars
        +String backgrounds
        +String assets
    }
    UserDirectoryList --|> PUBLIC_DIRECTORIES : "Inherits/Uses"
```

**Directories Managed:**
*   `characters`: Character card storage. [src/users.js:88-88]()
*   `chats`: Individual chat JSONL files. [src/users.js:87-87]()
*   `worlds`: World Info (Lorebook) JSON files. [src/users.js:81-81]()
*   `thumbnails`: Generated image previews. [src/users.js:77-80]()

### Multi-User and SSO Initialization
If `enableUserAccounts` is active, the system handles SSO configurations for Authelia or Authentik [src/users.js:29-32](). It also manages a `TRUSTED_PROXIES` list for secure SSO header validation [src/users.js:34-34]().

Sources: [src/users.js:27-130](), [default/config.yaml:106-114]()

---

# Page: Server Architecture and Routing

# Server Architecture and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/command-line.js](src/command-line.js)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/backgrounds.js](src/endpoints/backgrounds.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/image-metadata.js](src/endpoints/image-metadata.js)
- [src/endpoints/moving-ui.js](src/endpoints/moving-ui.js)
- [src/endpoints/nanogpt.js](src/endpoints/nanogpt.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/quick-replies.js](src/endpoints/quick-replies.js)
- [src/endpoints/search.js](src/endpoints/search.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/endpoints/themes.js](src/endpoints/themes.js)
- [src/endpoints/thumbnails.js](src/endpoints/thumbnails.js)
- [src/endpoints/worldinfo.js](src/endpoints/worldinfo.js)
- [src/middleware/corsProxy.js](src/middleware/corsProxy.js)
- [src/private-request-filter.js](src/private-request-filter.js)
- [src/request-proxy.js](src/request-proxy.js)
- [src/server-main.js](src/server-main.js)
- [src/server-startup.js](src/server-startup.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)
- [tests/private-request-filter.test.js](tests/private-request-filter.test.js)
- [tests/search-visit.test.js](tests/search-visit.test.js)

</details>





This document describes the Node.js/Express server architecture, including the initialization sequence, middleware stack, API endpoint organization, and routing mechanisms. For information about client-side architecture, see [Main UI Components and Layout](#4.1). For details about data storage formats, see [Data Management](#5).

## Purpose and Scope

This page covers:
- Server entry point and initialization flow.
- Configuration loading and environment variables.
- Middleware stack including security layers.
- API endpoint structure and routing.
- User directory organization and data isolation.
- Request processing pipeline and storage patterns.

---

## Server Entry Point and Initialization

### Bootstrap Sequence

The server initialization follows a sequential bootstrap process starting from `server.js`.

**Initialization Flow**
```mermaid
sequenceDiagram
    participant CLI as "server.js"
    participant Parser as "CommandLineParser"
    participant Main as "server-main.js"
    participant Config as "config.yaml"
    participant App as "Express App"

    CLI->>Parser: "parse(process.argv)" [server.js:8]()
    Parser-->>CLI: "cliArgs"
    CLI->>CLI: "Set globalThis.DATA_ROOT" [server.js:9]()
    CLI->>CLI: "Set globalThis.COMMAND_LINE_ARGS" [server.js:10]()
    CLI->>CLI: "process.chdir(serverDirectory)" [server.js:11]()
    CLI->>Main: "await import()" [server.js:14]()
    Main->>Config: "Load configuration"
    Main->>App: "Initialize Express"
    Main->>App: "Mount middleware"
    Main->>App: "Mount API routers"
    Main->>App: "Start listening"
```

1. **Command Line Parsing**: The `CommandLineParser` class processes arguments including `--dataRoot`, `--port`, `--listen`, and other runtime options [src/command-line.js:109-154]().
2. **Global State Setup**: Sets `globalThis.DATA_ROOT` and `globalThis.COMMAND_LINE_ARGS` for application-wide access [server.js:9-10]().
3. **Working Directory**: Changes to the server directory for consistent path resolution [server.js:11]().
4. **Main Module Import**: Dynamically imports `src/server-main.js` which contains the Express application setup [server.js:14]().

### Configuration System

Configuration is loaded from `config.yaml` with support for environment variable overrides. The configuration system is implemented in `src/util.js`.

| Function | Purpose |
|----------|---------|
| `setConfigFilePath()` | Establishes the path to the config file [src/util.js:44-49](). |
| `getConfig()` | Returns the cached configuration object, parsing from YAML if not loaded [src/util.js:55-79](). |
| `getConfigValue(key, defaultValue, typeConverter)` | Retrieves a specific config value with environment variable precedence [src/util.js:88-109](). |
| `keyToEnv(key)` | Converts dotted config keys to environment variable names (e.g., `port` → `SILLYTAVERN_PORT`) [src/util.js:38](). |

**Environment Variable Precedence**: Environment variables prefixed with `SILLYTAVERN_` override `config.yaml` values [src/util.js:90-95](). For example, `SILLYTAVERN_PORT=9000` overrides `port: 8000` in the config file.

**Sources**: [server.js:1-17](), [src/util.js:38-109](), [src/command-line.js:109-154]()

---

## Middleware Stack

The Express middleware stack processes all incoming requests in a specific order, providing security, authentication, and request context enrichment.

### Middleware Architecture

**Middleware Pipeline**
```mermaid
graph TB
    Request["Incoming Request"]
    Helmet["helmet<br/>src/server-main.js"]
    Compression["compression<br/>src/server-main.js"]
    ResponseTime["response-time<br/>src/server-main.js"]
    BodyParser["body-parser<br/>src/server-main.js"]
    CORS["cors<br/>src/server-main.js"]
    BasicAuth["basicAuthMiddleware<br/>src/server-main.js"]
    Whitelist["getWhitelistMiddleware<br/>src/server-main.js"]
    HostWhitelist["hostWhitelistMiddleware<br/>src/server-main.js"]
    AccessLogger["accessLoggerMiddleware<br/>src/server-main.js"]
    CookieSession["cookie-session<br/>src/server-main.js"]
    SetUserData["setUserDataMiddleware<br/>src/server-main.js"]
    CSRF["csrfSync<br/>src/server-main.js"]
    UserCss["userCssMiddleware<br/>src/server-main.js"]
    CacheBuster["cacheBuster<br/>src/server-main.js"]
    CorsProxy["corsProxyMiddleware<br/>src/server-main.js"]
    Router["API Router"]
    
    Request --> Helmet
    Helmet --> Compression
    Compression --> ResponseTime
    ResponseTime --> BodyParser
    BodyParser --> CORS
    CORS --> BasicAuth
    BasicAuth --> Whitelist
    Whitelist --> HostWhitelist
    HostWhitelist --> AccessLogger
    AccessLogger --> CookieSession
    CookieSession --> SetUserData
    SetUserData --> CSRF
    CSRF --> UserCss
    UserCss --> CacheBuster
    CacheBuster --> CorsProxy
    CorsProxy --> Router
```

### Middleware Layers

#### 1. Security and Performance
- **Helmet**: Sets various HTTP headers for security [src/server-main.js:104-106]().
- **Compression**: Compresses response bodies for faster transmission [src/server-main.js:107]().
- **Response Time**: Adds `X-Response-Time` header to responses [src/server-main.js:108]().
- **Body Parser**: Parses JSON and URL-encoded request bodies with a 500MB limit [src/server-main.js:110-111]().
- **CORS**: Configures Cross-Origin Resource Sharing based on `cors.enabled` and related settings in `config.yaml` [src/server-main.js:114-139]().

#### 2. Authentication and Authorization
- **Basic Authentication**: If `basicAuthMode` is enabled, `basicAuthMiddleware` handles HTTP Basic Authentication [src/server-main.js:141-143](). It supports both global credentials and per-user authentication [src/users.js:32]().
- **IP Whitelist**: If `whitelistMode` is enabled, `getWhitelistMiddleware` restricts access based on IP addresses [src/server-main.js:145-148]().
- **Host Whitelist**: `hostWhitelistMiddleware` validates the `Host` header to prevent host header injection attacks [src/server-main.js:150]().

#### 3. Session and User Context
- **Access Logger**: Logs incoming requests if `listen` is enabled [src/server-main.js:152-154]().
- **Cookie Session**: Manages session cookies, using a secret from `cookie-secret.txt` [src/server-main.js:156-162]().
- **Set User Data**: `setUserDataMiddleware` populates `request.user` with user-specific data and directory paths [src/server-main.js:164]().
- **CSRF Protection**: `csrfSync` middleware protects against Cross-Site Request Forgery attacks, unless `disableCsrf` is true [src/server-main.js:167-189](). It skips protection for the CORS proxy if `enableCorsProxy` is active [src/server-main.js:187]().

#### 4. Content and Caching
- **User CSS**: `userCssMiddleware` serves custom user CSS files [src/server-main.js:55]().
- **Cache Buster**: `cacheBuster` middleware adds cache-busting headers to static files [src/server-main.js:52]().
- **CORS Proxy**: `corsProxyMiddleware` handles proxied requests for CORS-restricted resources [src/server-main.js:53]().

**Sources**: [src/server-main.js:103-189](), [src/middleware/basicAuth.js:1-87](), [src/middleware/whitelist.js:1-104](), [src/users.js:32](), [src/server-main.js:52-55]()

---

## API Endpoint Organization

API endpoints are organized as modular Express routers, each handling a specific domain. The main application (`app`) uses `app.use()` to mount these routers under the `/api` path [src/server-startup.js:200-201]().

**API Router Structure**
```mermaid
graph TD
    App["Express App"]
    ApiPrefix["/api"]
    App --> ApiPrefix

    subgraph Endpoints
        ApiPrefix --> CharactersRouter["characters.js"]
        ApiPrefix --> ChatsRouter["chats.js"]
        ApiPrefix --> GroupsRouter["groups.js"]
        ApiPrefix --> WorldInfoRouter["worldinfo.js"]
        ApiPrefix --> SettingsRouter["settings.js"]
        ApiPrefix --> BackgroundsRouter["backgrounds.js"]
        ApiPrefix --> AvatarsRouter["avatars.js"]
        ApiPrefix --> ThemesRouter["themes.js"]
        ApiPrefix --> QuickRepliesRouter["quick-replies.js"]
        ApiPrefix --> PresetsRouter["presets.js"]
        ApiPrefix --> SecretsRouter["secrets.js"]
        ApiPrefix --> ThumbnailsRouter["thumbnails.js"]
        ApiPrefix --> ExtensionsRouter["extensions.js"]
        ApiPrefix --> AssetsRouter["assets.js"]
        ApiPrefix --> FilesRouter["files.js"]
        ApiPrefix --> StatsRouter["stats.js"]
        ApiPrefix --> ContentManagerRouter["content-manager.js"]
        ApiPrefix --> ImagesRouter["images.js"]
        ApiPrefix --> SpritesRouter["sprites.js"]
        ApiPrefix --> VectorsRouter["vectors.js"]
        ApiPrefix --> TranslateRouter["translate.js"]
        ApiPrefix --> ClassifyRouter["classify.js"]
        ApiPrefix --> CaptionRouter["caption.js"]
        ApiPrefix --> SearchRouter["search.js"]
        ApiPrefix --> SpeechRouter["speech.js"]
        ApiPrefix --> DataMaidRouter["data-maid.js"]
        ApiPrefix --> BackupsRouter["backups.js"]
        ApiPrefix --> ImageMetadataRouter["image-metadata.js"]
        ApiPrefix --> MovingUIRouter["moving-ui.js"]

        subgraph AI_Backends
            ApiPrefix --> ChatCompletionsRouter["backends/chat-completions.js"]
            ApiPrefix --> KoboldRouter["backends/kobold.js"]
            ApiPrefix --> TextCompletionsRouter["backends/text-completions.js"]
            ApiPrefix --> OpenAIRouter["openai.js"]
            ApiPrefix --> GoogleRouter["google.js"]
            ApiPrefix --> AnthropicRouter["anthropic.js"]
            ApiPrefix --> NovelAIRouter["novelai.js"]
            ApiPrefix --> StableDiffusionRouter["stable-diffusion.js"]
            ApiPrefix --> HordeRouter["horde.js"]
            ApiPrefix --> OpenRouterRouter["openrouter.js"]
            ApiPrefix --> NanoGPTRouter["nanogpt.js"]
            ApiPrefix --> AzureRouter["azure.js"]
            ApiPrefix --> MinimaxRouter["minimax.js"]
            ApiPrefix --> VolcengineRouter["volcengine.js"]
            ApiPrefix --> TokenizersRouter["tokenizers.js"]
        end

        subgraph User_Management
            ApiPrefix --> UsersPublicRouter["users-public.js"]
            ApiPrefix --> UsersPrivateRouter["users-private.js"]
            ApiPrefix --> UsersAdminRouter["users-admin.js"]
        end
    end
```

### Core Endpoint Routers

#### Characters Router (`src/endpoints/characters.js`)
Handles character card management, including creation, editing, deletion, import, export, and duplication.
- **Caching**: Uses `MemoryLimitedMap` for in-memory caching and `node-persist` for disk caching of character data to improve performance [src/endpoints/characters.js:30-31](), [src/endpoints/characters.js:38-159]().
- **File Operations**: Interacts with `character-card-parser.js` for reading and writing character data to PNG files [src/endpoints/characters.js:19]().
- **Avatar Validation**: Employs `validateAvatarUrlMiddleware` to sanitize filenames [src/endpoints/characters.js:17]().

#### Chats Router (`src/endpoints/chats.js`)
Manages chat logs, including saving, retrieving, renaming, deleting, importing, and exporting.
- **Backup System**: `backupChat()` creates timestamped backups of chat files, throttled to prevent excessive writes [src/endpoints/chats.js:59-78](), [src/endpoints/chats.js:83-99]().
- **Integrity Checks**: Can perform integrity checks on chat backups if `backups.chat.checkIntegrity` is enabled [src/endpoints/chats.js:30]().
- **Import Formats**: Supports importing chats from Ooba, Agnai, and CAI Tools formats [src/endpoints/chats.js:126-204]().

#### Groups Router (`src/endpoints/groups.js`)
Manages group chat configurations, including creation, editing, and deletion of groups.
- **Metadata Migration**: `migrateGroupChatsMetadataFormat` handles updates to group chat metadata formats [src/server-main.js:76]().

#### World Info Router (`src/endpoints/worldinfo.js`)
Handles World Info (Lorebook) entries, including retrieval, deletion, import, and editing.
- **File Reading**: `readWorldInfoFile` is used to access World Info data [src/endpoints/characters.js:20]().

#### Settings Router (`src/endpoints/settings.js`)
Manages global and user-specific configuration persistence.
- **Autosave**: Implements a throttled autosave mechanism (`AUTOSAVE_INTERVAL` = 10 mins) that triggers after a save request [src/endpoints/settings.js:23-46]().
- **Backups**: `backupUserSettings()` creates timestamped copies of the `settings.json` file in the user's backup folder [src/endpoints/settings.js:136-156]().

#### Backgrounds Router (`src/endpoints/backgrounds.js`)
Manages background images, including listing, deleting, renaming, and uploading.
- **Thumbnail Invalidation**: Calls `invalidateThumbnail` when backgrounds are deleted or renamed to ensure cache consistency [src/endpoints/backgrounds.js:83](), [src/endpoints/backgrounds.js:118]().
- **Metadata**: Uses `image-metadata.js` to store and retrieve metadata like animation status and folder assignments [src/endpoints/backgrounds.js:21-22](), [src/endpoints/backgrounds.js:48]().

#### Avatars Router (`src/endpoints/avatars.js`)
Handles user avatar management, including retrieval, deletion, and upload.
- **Thumbnail Invalidation**: `invalidateThumbnail` is used to remove cached avatar thumbnails [src/endpoints/thumbnails.js:83]().

#### Themes Router (`src/endpoints/themes.js`)
Manages UI themes, allowing users to save and apply different visual styles.

#### Quick Replies Router (`src/endpoints/quick-replies.js`)
Manages quick reply phrases for chat interactions.

#### Presets Router (`src/endpoints/presets.js`)
Handles AI model presets for various backends (KoboldAI, OpenAI, NovelAI, TextGen).
- **File Reading**: `readPresetsFromDirectory` reads and parses preset JSON files from user directories [src/endpoints/settings.js:92-116]().

#### Secrets Router (`src/endpoints/secrets.js`)
Manages API keys and other sensitive information, storing them securely.
- **Key Exposure**: `allowKeysExposure` controls whether secrets can be exposed via API [src/users.js:21]().
- **Migration**: `migrateFlatSecrets` handles older secret storage formats [src/server-main.js:75]().

#### Thumbnails Router (`src/endpoints/thumbnails.js`)
Generates and serves image thumbnails for characters, backgrounds, and personas.
- **Generation Logic**: `generateThumbnail` creates thumbnails, checking for existing cached versions and regenerating if the original file is newer [src/endpoints/thumbnails.js:103-142]().
- **Animated Images**: Skips thumbnail generation for animated WebP and APNG files, expecting the client to handle them [src/endpoints/thumbnails.js:153-162]().
- **Caching**: Thumbnails are stored in user-specific `thumbnails` directories [src/endpoints/thumbnails.js:35-48]().

#### Extensions Router (`src/endpoints/extensions.js`)
Manages extensions, including enabling/disabling and providing API access for extension functionality.
- **Feature Guard**: `extensionsEnabledFeatureGuard` restricts access to extension-related features if extensions are disabled [src/users.js:25]().

#### Assets Router (`src/endpoints/assets.js`)
Serves static assets like sprites and other media files.

#### Files Router (`src/endpoints/files.js`)
Handles file uploads and management within user directories.

#### Stats Router (`src/endpoints/stats.js`)
Provides statistics about usage and other metrics.
- **Initialization**: `statsInit` initializes the statistics system [src/server-main.js:70]().

#### Content Manager Router (`src/endpoints/content-manager.js`)
Handles default content seeding and asset synchronization.
- **Seeding**: `seedContentForUser()` ensures new users receive default presets, characters, and backgrounds from the `default/content` and `default/scaffold` directories [src/endpoints/content-manager.js:190-197]().
- **Default Presets**: `getDefaultPresets()` extracts bundled presets from the `index.json` manifest [src/endpoints/content-manager.js:86-104]().

#### Images Router (`src/endpoints/images.js`)
Provides general image handling functionalities.

#### Sprites Router (`src/endpoints/sprites.js`)
Manages character sprites, including import from Risu format.
- **Risu Import**: `importRisuSprites` handles importing sprite data [src/endpoints/characters.js:22]().

#### Vectors Router (`src/endpoints/vectors.js`)
Handles vector embeddings for RAG (Retrieval Augmented Generation) systems.

#### Translate Router (`src/endpoints/translate.js`)
Provides text translation capabilities.

#### Classify Router (`src/endpoints/classify.js`)
Offers text classification services.

#### Caption Router (`src/endpoints/caption.js`)
Handles image captioning functionalities.

#### Search Router (`src/endpoints/search.js`)
Integrates with external search APIs like SerpApi and SearXNG, and provides YouTube transcript extraction.
- **SerpApi**: `router.post('/serpapi')` queries SerpApi using a user's secret key [src/endpoints/search.js:95-122]().
- **YouTube Transcript**: `router.post('/transcript')` extracts transcripts from YouTube videos [src/endpoints/search.js:128-163]().
- **SearXNG**: `router.post('/searxng')` proxies requests to a SearXNG instance [src/endpoints/search.js:165-195]().

#### Speech Router (`src/endpoints/speech.js`)
Manages speech-to-text and text-to-speech functionalities.

#### Data Maid Router (`src/endpoints/data-maid.js`)
Provides utilities for data cleanup and management.

#### Backups Router (`src/endpoints/backups.js`)
Handles general backup operations.

#### Image Metadata Router (`src/endpoints/image-metadata.js`)
Manages metadata for images, such as animation status and dimensions.
- **Thumbnail Dimensions**: `thumbnailDimensions` defines standard sizes for different thumbnail types [src/endpoints/thumbnails.js:11]().

#### Moving UI Router (`src/endpoints/moving-ui.js`)
Manages data related to dynamic UI elements.

### AI Backend Routers

These routers handle communication with various AI providers and text generation backends.

- **Chat Completions Router (`src/endpoints/backends/chat-completions.js`)**: Generic router for chat completion APIs.
- **Kobold Router (`src/endpoints/backends/kobold.js`)**: Specific integration for KoboldAI.
- **Text Completions Router (`src/endpoints/backends/text-completions.js`)**: Generic router for text completion APIs.
- **OpenAI Router (`src/endpoints/openai.js`)**: Integration for OpenAI models.
- **Google Router (`src/endpoints/google.js`)**: Integration for Google AI models.
- **Anthropic Router (`src/endpoints/anthropic.js`)**: Integration for Anthropic models.
- **NovelAI Router (`src/endpoints/novelai.js`)**: Integration for NovelAI.
- **Stable Diffusion Router (`src/endpoints/stable-diffusion.js`)**: Integration for Stable Diffusion image generation.
- **Horde Router (`src/endpoints/horde.js`)**: Integration for AI Horde.
- **OpenRouter Router (`src/endpoints/openrouter.js`)**: Integration for OpenRouter.
- **NanoGPT Router (`src/endpoints/nanogpt.js`)**: Integration for NanoGPT.
- **Azure Router (`src/endpoints/azure.js`)**: Integration for Azure AI services.
- **Minimax Router (`src/endpoints/minimax.js`)**: Integration for Minimax AI.
- **Volcengine Router (`src/endpoints/volcengine.js`)**: Integration for Volcengine AI.
- **Tokenizers Router (`src/endpoints/tokenizers.js`)**: Provides access to tokenization services.

### User Management Routers

- **Users Public Router (`src/endpoints/users-public.js`)**: Handles public user-related actions like login and user listing.
- **Users Private Router (`src/endpoints/users-private.js`)**: Handles private user actions like profile management.
- **Users Admin Router (`src/endpoints/users-admin.js`)**: Provides administrative functions for user management.

**Sources**: [src/server-startup.js:7-54](), [src/endpoints/characters.js:1-200](), [src/endpoints/chats.js:1-204](), [src/endpoints/settings.js:1-205](), [src/endpoints/backgrounds.js:1-156](), [src/endpoints/thumbnails.js:1-162](), [src/endpoints/search.js:1-195](), [src/users.js:21](), [src/server-main.js:75](), [src/endpoints/thumbnails.js:11]()

---

## User Directory Structure

Each user has an isolated directory structure defined by `UserDirectoryList`. This isolation ensures multi-user environments remain secure and organized [src/users.js:75-107]().

### Per-User Layout
```mermaid
graph TD
    UserRoot["User Root (DATA_ROOT/user/handle)"]
    Characters["characters/ (PNG/JSON Cards)"]
    Chats["chats/ (JSONL Logs)"]
    Settings["settings/ (API Presets)"]
    Backups["backups/ (Chat/Settings Backups)"]
    Assets["assets/ (Sprites/Audio)"]
    Vectors["vectors/ (RAG Storage)"]
    Thumbnails["thumbnails/ (Cache)"]
    Worlds["worlds/ (World Info)"]
    Avatars["avatars/ (User Avatars)"]
    UserImages["user_images/ (Uploaded Images)"]
    Groups["groups/ (Group Chat Data)"]
    GroupChats["group_chats/ (Group Chat Logs)"]
    Backgrounds["backgrounds/ (Background Images)"]
    NovelAISettings["novelAI_Settings/"]
    KoboldAISettings["koboldAI_Settings/"]
    OpenAISettings["openAI_Settings/"]
    TextGenSettings["textGen_Settings/"]
    Themes["themes/"]
    MovingUI["movingUI/"]
    Extensions["extensions/"]
    Instruct["instruct/"]
    Context["context/"]
    QuickReplies["quickreplies/"]
    ComfyWorkflows["comfyWorkflows/"]
    Files["files/"]
    Sysprompt["sysprompt/"]
    Reasoning["reasoning/"]

    UserRoot --> Characters
    UserRoot --> Chats
    UserRoot --> Settings
    UserRoot --> Backups
    UserRoot --> Assets
    UserRoot --> Vectors
    UserRoot --> Thumbnails
    UserRoot --> Worlds
    UserRoot --> Avatars
    UserRoot --> UserImages
    UserRoot --> Groups
    UserRoot --> GroupChats
    UserRoot --> Backgrounds
    UserRoot --> NovelAISettings
    UserRoot --> KoboldAISettings
    UserRoot --> OpenAISettings
    UserRoot --> TextGenSettings
    UserRoot --> Themes
    UserRoot --> MovingUI
    UserRoot --> Extensions
    UserRoot --> Instruct
    UserRoot --> Context
    UserRoot --> QuickReplies
    UserRoot --> ComfyWorkflows
    UserRoot --> Files
    UserRoot --> Sysprompt
    UserRoot --> Reasoning
```

**Directory Initialization**: `ensurePublicDirectoriesExist()` creates the required folder hierarchy for all users and public shared folders upon server startup [src/users.js:113-130]().

**Sources**: [src/users.js:75-130](), [src/constants.js:19]()

---

## Multi-User Architecture

When `enableUserAccounts` is true, the server enables a multi-tenant architecture [src/users.js:29]().

- **User Records**: Persisted using `node-persist` with keys prefixed by `user:` [src/users.js:27]().
- **SSO Integration**: Supports `autheliaAuth` and `authentikAuth` for automated login via reverse proxies by matching usernames provided in headers [src/users.js:30-31]().
- **Security Alerts**: Logs and prevents insecure configurations when `listen` is enabled without authentication or whitelist [src/users.js:137-155]().
- **Secret Management**: API keys and secrets are stored in `secrets.json` and isolated per user context [src/endpoints/secrets.js:21-22]().

**Sources**: [src/users.js:27-35](), [src/users.js:137-155](), [src/endpoints/secrets.js:21-22]()

---

# Page: Event System and Module Communication

# Event System and Module Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.d.ts](index.d.ts)
- [plugins.js](plugins.js)
- [public/css/welcome.css](public/css/welcome.css)
- [public/lib/cropper.min.js](public/lib/cropper.min.js)
- [public/lib/eventemitter.js](public/lib/eventemitter.js)
- [public/scripts/events.js](public/scripts/events.js)
- [public/scripts/itemized-prompts.js](public/scripts/itemized-prompts.js)
- [public/scripts/templates/welcomePanel.html](public/scripts/templates/welcomePanel.html)
- [public/scripts/welcome-screen.js](public/scripts/welcome-screen.js)
- [src/git/client.js](src/git/client.js)
- [src/plugin-loader.js](src/plugin-loader.js)
- [src/server-events.js](src/server-events.js)

</details>



**Purpose**: This document describes the event-driven architecture used for module communication in SillyTavern. It covers the `eventSource` system, `event_types` enum, and patterns for inter-module communication through events.

**Scope**: This page focuses on the event bus mechanism and how modules emit and listen to events. For extension-specific integration patterns, see [Extension Architecture and APIs](#8.1). For application initialization sequence, see [Application Lifecycle and Initialization](#2.1).

---

## Overview

SillyTavern uses a centralized event bus pattern to enable loose coupling between modules. The core components are:

- **EventSource**: A pub-sub event emitter that allows modules to emit and listen to events.
- **event_types**: An enumeration of all standardized event names.
- **Event listeners**: Modules register callbacks to respond to specific events.
- **Event emitters**: Modules trigger events at key points in their execution.

This architecture allows modules and extensions to react to system changes without tight coupling or circular dependencies.

Sources: [public/scripts/events.js:1-113](), [public/lib/eventemitter.js:31-35]()

---

## Core Event System Architecture

### EventSource Class

The `eventSource` instance is a global singleton exported from `public/scripts/events.js`. It is an instance of the `EventEmitter` class defined in `public/lib/eventemitter.js`. It provides a robust pub-sub interface with support for asynchronous listeners and prioritized execution.

Key methods include:
- `emit(event, ...args)`: Triggers an event. It iterates through listeners and `await`s each one, allowing for sequential asynchronous execution. [public/lib/eventemitter.js:130-158]()
- `on(event, listener)`: Registers a persistent listener. [public/lib/eventemitter.js:43-59]()
- `makeFirst(event, listener)`: Moves a listener to the front of the execution queue for a specific event. [public/lib/eventemitter.js:90-107]()
- `makeLast(event, listener)`: Moves a listener to the end of the execution queue. [public/lib/eventemitter.js:66-83]()
- `once(event, listener)`: Registers a listener that automatically removes itself after one execution. [public/lib/eventemitter.js:190-195]()

**Event System Component Mapping**

```mermaid
graph TB
    subgraph "Event System Core [public/scripts/events.js]"
        EventSource["eventSource<br/>(EventEmitter instance)"]
        EventTypes["event_types<br/>(Object Enum)"]
    end
    
    subgraph "Event Producers (Natural Language -> Code)"
        ScriptJS["'Main Orchestrator'<br/>public/script.js"]
        ExtensionsJS["'Extension Loader'<br/>public/scripts/extensions.js"]
        WelcomeScreenJS["'Welcome Screen Logic'<br/>public/scripts/welcome-screen.js"]
        ItemizedPromptsJS["'Itemized Prompts Manager'<br/>public/scripts/itemized-prompts.js"]
    end
    
    subgraph "Event Consumers"
        Extensions["Extensions<br/>(Third-party / Built-in)"]
        UIModules["UI Components<br/>(Popups, Panels)"]
        CoreSystems["Core Systems<br/>(Chat, Generation)"]
    end
    
    ScriptJS -->|"eventSource.emit()"| EventSource
    ExtensionsJS -->|"eventSource.emit()"| EventSource
    WelcomeScreenJS -->|"eventSource.emit()"| EventSource
    ItemizedPromptsJS -->|"eventSource.emit()"| EventSource
    
    EventSource -->|"eventSource.on()"| Extensions
    EventSource -->|"eventSource.on()"| UIModules
    EventSource -->|"eventSource.on()"| CoreSystems
    
    EventTypes -.->|"provides constants"| ScriptJS
    EventTypes -.->|"provides constants"| ExtensionsJS
    EventTypes -.->|"provides constants"| WelcomeScreenJS
    EventTypes -.->|"provides constants"| ItemizedPromptsJS
```

Sources: [public/scripts/events.js:1-113](), [public/lib/eventemitter.js:1-197](), [public/scripts/welcome-screen.js:8](), [public/scripts/itemized-prompts.js:3]()

---

## event_types Enumeration

The `event_types` object defines all standardized event names used throughout the application. This ensures consistency and prevents typos when emitting or listening to events.

### Key Event Categories

| Category | Code Entity (`event_types.X`) | Purpose |
|----------|---------------|---------|
| **Lifecycle** | `APP_INITIALIZED`, `APP_READY` | Application startup sequence milestones. [public/scripts/events.js:4-5]() |
| **Chat** | `CHAT_CHANGED`, `MESSAGE_SENT`, `MESSAGE_RECEIVED` | Chat state transitions and message lifecycle. [public/scripts/events.js:8-19]() |
| **Generation** | `GENERATION_STARTED`, `STREAM_TOKEN_RECEIVED`, `GENERATION_ENDED` | AI generation pipeline events. [public/scripts/events.js:23-73]() |
| **Character** | `CHARACTER_EDITED`, `CHARACTER_RENAMED`, `CHARACTER_DELETED` | Character metadata and filesystem updates. [public/scripts/events.js:44-69]() |
| **Settings** | `SETTINGS_LOADED`, `SETTINGS_UPDATED`, `EXTENSION_SETTINGS_LOADED` | Configuration persistence and synchronization. [public/scripts/events.js:29-30]() |
| **Streaming** | `STREAM_TOKEN_RECEIVED`, `STREAM_REASONING_DONE` | Real-time token handling and reasoning extraction. [public/scripts/events.js:73-74]() |
| **Persona** | `PERSONA_CHANGED`, `PERSONA_CREATED`, `PERSONA_UPDATED`, `PERSONA_RENAMED`, `PERSONA_DELETED` | Events related to persona management. [public/scripts/events.js:100-104]() |
| **Itemized Prompts** | `ITEMIZED_PROMPTS_LOADED`, `ITEMIZED_PROMPTS_SAVED`, `ITEMIZED_PROMPTS_DELETED` | Events related to the loading, saving, and deletion of itemized prompts. [public/scripts/events.js:108-110]() |

**Event Naming Convention**: Events use `SCREAMING_SNAKE_CASE` and typically follow the pattern `NOUN_VERB` (e.g., `MESSAGE_SENT`) or `NOUN_VERB_ED` (e.g., `CHARACTER_EDITED`). [public/scripts/events.js:3-110]()

Sources: [public/scripts/events.js:3-110]()

---

## Module Communication Strategies

SillyTavern modules communicate through three primary patterns:

### 1. Direct Function Imports
Used for synchronous operations and accessing stable APIs where tight coupling is acceptable.
- **Example**: `welcome-screen.js` imports numerous functions like `addOneMessage`, `doNewChat`, `saveSettingsDebounced` from `../script.js`. [public/scripts/welcome-screen.js:2-22]()

### 2. Event Emission (Pub-Sub)
Used for notifying multiple unknown listeners (like extensions) or breaking circular dependencies.
- **Example**: `PinnedChatsManager.rename` in `welcome-screen.js` could trigger a `CHAT_RENAMED` event if it were to notify other parts of the system about the change. [public/scripts/welcome-screen.js:173-192]()
- **Example**: `loadItemizedPrompts` and `saveItemizedPrompts` in `itemized-prompts.js` emit `ITEMIZED_PROMPTS_LOADED` and `ITEMIZED_PROMPTS_SAVED` respectively. [public/scripts/itemized-prompts.js:35](), [public/scripts/itemized-prompts.js:53]()

### 3. Shared State Objects
Global configuration objects that multiple modules read from and write to.
- **Example**: The `power_user` object in `power-user.js` (not shown in provided files but referenced in `itemized-prompts.js`) stores global application state and is imported by nearly every major module. [public/scripts/itemized-prompts.js:6]()

**System Communication Mapping**

```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["'Save Settings'"]
        B["'Chat Renamed'"]
        C["'Itemized Prompts Saved'"]
    end

    subgraph "Code Entity"
        A1["function saveSettingsDebounced()<br/>public/script.js"]
        B1["event_types.CHAT_RENAMED<br/>public/scripts/events.js"]
        C1["event_types.ITEMIZED_PROMPTS_SAVED<br/>public/scripts/events.js"]
    end

    A --- A1
    B --- B1
    C --- C1
```

Sources: [public/scripts/welcome-screen.js:2-22](), [public/scripts/events.js:1-113](), [public/scripts/itemized-prompts.js:35](), [public/scripts/itemized-prompts.js:53]()

---

## Extension Integration via Events

Extensions are primary consumers of the event system. They use the `eventSource` to hook into the application lifecycle without modifying core files. Server-side plugins also leverage a similar event system via `process.serverEvents`.

### Common Extension Hook Points

| Event Type | Use Case |
|------------|----------|
| `GENERATE_BEFORE_COMBINE_PROMPTS` | Modify or inject content into the prompt before it is sent to the AI. [public/scripts/events.js:55]() |
| `MESSAGE_RECEIVED` | Trigger actions (like TTS or image generation) when the AI finishes a response. [public/scripts/events.js:9]() |
| `CHARACTER_MESSAGE_RENDERED` | Manipulate the DOM of a message after it has been added to the chat window. [public/scripts/events.js:49]() |
| `SETTINGS_LOADED` | Initialize extension UI based on user preferences. [public/scripts/events.js:29]() |
| `SERVER_STARTED` | Server-side plugins can listen to this event to perform actions once the server is fully operational. [src/server-events.js:20]() |

Extensions can render their own templates using `renderTemplateAsync`, which facilitates UI integration after responding to an event. [public/scripts/welcome-screen.js:36](), [public/scripts/itemized-prompts.js:8]()

Sources: [public/scripts/events.js:1-113](), [public/scripts/welcome-screen.js:36](), [public/scripts/itemized-prompts.js:8](), [src/server-events.js:1-21]()

---

## Best Practices for Developers

1. **Always use `event_types`**: Never use string literals like `"chat_id_changed"`. Use `event_types.CHAT_CHANGED`. [public/scripts/events.js:3-110]()
2. **Await Emissions**: The `emit` function is asynchronous. Await it if the subsequent code depends on listeners completing their work. [public/lib/eventemitter.js:130-158]()
3. **Prioritize Listeners**: Use `makeFirst` or `makeLast` if a listener must run before or after other modules (e.g., a logger vs. a prompt modifier). [public/lib/eventemitter.js:66-107]()
4. **Clean up Listeners**: When a module or UI component is destroyed, use `removeListener` to prevent memory leaks. [public/lib/eventemitter.js:114-124]()

Sources: [public/scripts/events.js:1-113](), [public/lib/eventemitter.js:1-197]()

---

# Page: Client-Server Data Flow

# Client-Server Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/additional-headers.js](src/additional-headers.js)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>



## Purpose and Scope

This document describes how data flows between the SillyTavern client (browser) and server, including request/response cycles, caching strategies, and persistence mechanisms. It covers the technical implementation of data transfer, storage, and retrieval patterns used throughout the application, including the handling of sensitive API keys and AI generation payloads.

For information about:
- Application initialization and startup sequence, see [Application Lifecycle and Initialization](2.1)
- Server API endpoint structure and routing, see [Server Architecture and Routing](2.2)
- Specific data storage formats and file organization, see [Data Management](5)
- Event-driven communication between modules, see [Event System and Module Communication](2.3)

---

## Architecture Overview

SillyTavern follows a client-server architecture where the Node.js backend acts as a secure proxy and file manager. The client maintains the active state of characters, chats, and settings, while the server handles persistent storage in the `dataRoot` directory (defaulting to `./data`) [src/server.js:9-10](), [default/config.yaml:1-3]().

```mermaid
graph TB
    subgraph Browser["Browser Process (public/script.js)"]
        ClientState["In-Memory State<br/>characters[], chat[], settings"]
        ClientCache["Client-Side Cache<br/>LocalForage (Tokenizers)"]
        ScriptJS["script.js / openai.js<br/>Main Controllers"]
    end
    
    subgraph Server["Node.js Server Process (server.js)"]
        Express["Express Router<br/>src/endpoints/*"]
        MemCache["MemoryLimitedMap<br/>(Character Metadata)"]
        DiskCache["node-persist<br/>(_cache/characters/)"]
        FileSystem["File System<br/>PNG, JSONL, JSON (dataRoot)"]
    end
    
    ScriptJS -->|"AJAX POST/GET<br/>getRequestHeaders()"| Express
    Express -->|"JSON / SSE Stream"| ScriptJS
    Express -->|"Read/Write"| MemCache
    MemCache -->|"Cache miss"| DiskCache
    DiskCache -->|"Cache miss"| FileSystem
    FileSystem -->|"Data"| DiskCache
    DiskCache -->|"Data"| MemCache
    MemCache -->|"Data"| Express
    
    ClientState -.->|"saveSettingsDebounced()"| ScriptJS
```

**Figure 1: Client-Server Architecture with Multi-Tier Caching**

Sources: [src/server.js:9-10](), [default/config.yaml:1-3](), [public/script.js:1-100](), [public/scripts/openai.js:1-114]()

---

## Request/Response Cycle

### Security and CSRF Protection
All client-server communication is protected by a CSRF mechanism. The server generates a `csrfSecret` stored via `node-persist`. If CSRF protection is enabled (default), the client must include the token in headers [default/config.yaml:179-180]().

### Request Headers
The client constructs request headers using `getRequestHeaders()`. This function ensures that every request to the backend includes:
- `X-CSRF-Token`: Validated by the server to prevent cross-site attacks [public/script.js:3]().
- `Content-Type: application/json`: Standard for most API interactions.
- `Authorization`: Used when `basicAuthMode` is enabled [default/config.yaml:69-70](), [src/util.js:126-129]().

```mermaid
sequenceDiagram
    participant Client as "Client (script.js)"
    participant getRequestHeaders as "getRequestHeaders()"
    participant Middleware as "Server Middleware"
    participant Endpoint as "Server Endpoint"
    
    Client->>getRequestHeaders: Prepare Request
    getRequestHeaders-->>Client: Headers { CSRF, Auth }
    Client->>Middleware: fetch()
    Note over Middleware: CSRF Validation
    Note over Middleware: BasicAuth / SSO Check
    Middleware->>Endpoint: Authorized Request
    Endpoint-->>Client: JSON Response
```

**Figure 2: Request Header Construction and Validation Flow**

Sources: [public/script.js:3](), [src/util.js:122-129](), [default/config.yaml:58-74](), [public/scripts/world-info.js:3]()

---

## Data Persistence Mechanisms

### Character and Chat Persistence
- **Characters**: Stored as PNG files with embedded JSON. The client triggers saves via `saveCharacterDebounced` [public/scripts/world-info.js:3](). The server-side `DiskCache` and `MemoryLimitedMap` manage character data for performance [src/endpoints/characters.js:30-31](), [src/endpoints/characters.js:183-200]().
- **Chats**: Persisted as JSONL (JSON Lines) files. Saving is handled by `saveChatConditional` or `trySaveChat` to ensure data integrity [public/scripts/group-chats.js:62](). Chat backups are managed by `backupChat` and throttled to prevent excessive writes [src/endpoints/chats.js:59-78]().
- **Groups**: Group metadata is edited via the `/api/groups/edit` endpoint, which calls the `_save` function in `group-chats.js` [public/scripts/group-chats.js:156-160]().

### Settings Synchronization
The client uses `saveSettingsDebounced()` to batch UI configuration changes, preventing excessive write operations to the server's `settings.json` [public/scripts/power-user.js:4](), [public/scripts/world-info.js:84-87](). This debounced function eventually triggers a `POST /api/settings/save` request [public/script.js:34]().

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant ClientScript as "Client (script.js)"
    participant ServerEndpoint as "Server (src/endpoints/settings.js)"
    participant FileSystem as "File System (settings.json)"
    
    UI->>ClientScript: User changes setting (e.g., power_user.instruct.enabled)
    ClientScript->>ClientScript: saveSettingsDebounced() [public/scripts/power-user.js:4]()
    Note over ClientScript: Debounce timer starts/resets
    ClientScript-->>ClientScript: (After debounce_timeout.relaxed)
    ClientScript->>ServerEndpoint: POST /api/settings/save [public/script.js:34]()
    ServerEndpoint->>FileSystem: Write settings.json
    FileSystem-->>ServerEndpoint: Write Success
    ServerEndpoint-->>ClientScript: 200 OK
```

**Figure 3: Settings Persistence Flow**

Sources: [public/scripts/power-user.js:4-21](), [public/scripts/world-info.js:84-87](), [public/scripts/group-chats.js:155-164](), [src/endpoints/characters.js:30-31](), [src/endpoints/characters.js:183-200](), [src/endpoints/chats.js:59-78](), [public/script.js:34]()

---

## AI Generation Data Flow

The flow of data during text generation involves complex interactions between prompt assembly and backend proxies.

### Generation Pipeline
1.  **Client Assembly**: Modules like `openai.js` or `kai-settings.js` prepare the request payload [public/scripts/openai.js:103-104](), [public/scripts/kai-settings.js:17]().
2.  **Context Injection**: World Info entries are scanned and injected into the prompt based on activation strategies (e.g., `character_first`, `global_first`) [public/scripts/world-info.js:27-31]().
3.  **Instruct Mode**: If enabled, the prompt is wrapped in sequences (e.g., `input_sequence`, `output_sequence`) defined in the `InstructSettings` [public/scripts/instruct-mode.js:23-48]().
4.  **Streaming**: Responses are returned via Server-Sent Events (SSE). The client processes these chunks in real-time to update the chat UI [public/scripts/kai-settings.js:17]().

```mermaid
graph LR
    subgraph ClientSpace["Client (script.js / openai.js)"]
        Assemble["Prompt Assembly<br/>(prepareOpenAIMessages, getKoboldGenerationData)"]
        WI["World Info Scanning<br/>(getWorldInfoPrompt)"]
        InstructMode["Instruct Mode Formatting<br/>(formatInstructModeChat)"]
        StreamHandler["SSE Stream Processor<br/>(generateKoboldWithStreaming, sendOpenAIRequest)"]
    end
    
    subgraph ServerSpace["Server (src/endpoints/*)"]
        BackendProxy["Backend Proxy<br/>(e.g., /api/kobold/generate, /api/openai/generate)"]
        Provider["External AI Provider"]
    end
    
    Assemble --> WI
    WI --> InstructMode
    InstructMode -->|"POST /api/backends/*"| BackendProxy
    BackendProxy --> Provider
    Provider -->|"SSE Stream"| StreamHandler
    StreamHandler -->|"Update UI"| UI["Chat Message Div"]
```

**Figure 4: AI Generation and Streaming Flow**

Sources: [public/scripts/openai.js:100-114](), [public/scripts/kai-settings.js:17-36](), [public/scripts/world-info.js:27-82](), [public/scripts/instruct-mode.js:23-48]()

---

## Caching and Performance

SillyTavern utilizes various caching strategies to minimize latency:
-   **Character Data Cache**: `MemoryLimitedMap` and `DiskCache` are used on the server to store parsed character data, reducing redundant file reads and processing [src/endpoints/characters.js:30-31](), [src/endpoints/characters.js:183-200]().
-   **World Info Buffer**: Activations are tracked to avoid redundant scanning [public/scripts/world-info.js:65-75]().
-   **Token Cache**: Tokenization counts are cached to speed up context length calculations [public/scripts/power-user.js:49]().
-   **Persona States**: Active personas and their locks are managed in-memory to allow rapid switching [public/scripts/personas.js:80-108]().
-   **Debounced Saves**: High-frequency data (like scroll positions or minor settings) are debounced to reduce server I/O [public/scripts/world-info.js:83-87](), [public/scripts/power-user.js:4]().

Sources: [public/scripts/world-info.js:83-87](), [public/scripts/power-user.js:49](), [public/scripts/personas.js:80-108](), [src/endpoints/characters.js:30-31](), [src/endpoints/characters.js:183-200](), [public/scripts/power-user.js:4]()

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/login.css](public/css/login.css)
- [public/login.html](public/login.html)
- [public/scripts/RossAscends-mods.js](public/scripts/RossAscends-mods.js)
- [public/scripts/login.js](public/scripts/login.js)
- [public/scripts/secrets.js](public/scripts/secrets.js)
- [public/scripts/slash-commands.js](public/scripts/slash-commands.js)
- [public/scripts/templates/admin.html](public/scripts/templates/admin.html)
- [public/scripts/templates/userProfile.html](public/scripts/templates/userProfile.html)
- [public/scripts/user.js](public/scripts/user.js)
- [src/constants.js](src/constants.js)
- [src/endpoints/search.js](src/endpoints/search.js)
- [src/endpoints/secrets.js](src/endpoints/secrets.js)
- [src/endpoints/users-admin.js](src/endpoints/users-admin.js)
- [src/endpoints/users-private.js](src/endpoints/users-private.js)
- [src/endpoints/users-public.js](src/endpoints/users-public.js)
- [src/express-common.js](src/express-common.js)
- [src/middleware/accessLogWriter.js](src/middleware/accessLogWriter.js)
- [src/middleware/basicAuth.js](src/middleware/basicAuth.js)
- [src/middleware/corsProxy.js](src/middleware/corsProxy.js)
- [src/middleware/whitelist.js](src/middleware/whitelist.js)
- [src/private-request-filter.js](src/private-request-filter.js)
- [src/request-proxy.js](src/request-proxy.js)
- [tests/private-request-filter.test.js](tests/private-request-filter.test.js)
- [tests/search-visit.test.js](tests/search-visit.test.js)

</details>



This document describes the security mechanisms implemented in SillyTavern, including IP whitelisting, authentication methods, CSRF protection, session management, and user account isolation. The security architecture operates as a layered middleware stack that protects server endpoints from unauthorized access.

---

## Security Architecture Overview

SillyTavern implements a multi-layered security architecture with three primary protection mechanisms that can be enabled independently or in combination via the `config.yaml` file.

| Security Layer | Configuration Key | Purpose |
|---|---|---|
| IP Whitelisting | `whitelistMode` | Restricts access by client IP address |
| Basic Authentication | `basicAuthMode` | Requires HTTP Basic Auth credentials |
| User Accounts | `enableUserAccounts` | Multi-user system with per-user authentication |

### Security Middleware Stack

The following diagram illustrates the request flow through the security middleware defined in `src/express-common.js` and associated modules.

**Diagram: Request Authentication Flow**

```mermaid
graph TB
    Request["HTTP Request"]
    Whitelist["IP Whitelist Middleware<br/>src/middleware/whitelist.js"]
    BasicAuth["Basic Auth Middleware<br/>src/middleware/basicAuth.js"]
    UserSession["User Session Handler<br/>src/users.js"]
    CSRF["CSRF Protection<br/>src/users.js"]
    Endpoint["Protected Endpoint"]
    
    Request --> Whitelist
    Whitelist -->|"whitelistMode=true"| CheckIP{"IP in<br/>whitelist?"}
    CheckIP -->|No| Reject403["403 Forbidden"]
    CheckIP -->|Yes| BasicAuth
    Whitelist -->|"whitelistMode=false"| BasicAuth
    
    BasicAuth -->|"basicAuthMode=true"| CheckAuth{"Valid<br/>credentials?"}
    CheckAuth -->|No| Reject401["401 Unauthorized"]
    CheckAuth -->|Yes| UserSession
    BasicAuth -->|"basicAuthMode=false"| UserSession
    
    UserSession --> CheckAccounts{"enableUserAccounts?"}
    CheckAccounts -->|Yes| ValidateUser{"Valid user<br/>session?"}
    CheckAccounts -->|No| CSRF
    ValidateUser -->|No| RedirectLogin["Redirect to Login"]
    ValidateUser -->|Yes| CSRF
    
    CSRF --> CheckCSRF{"CSRF token<br/>valid?"}
    CheckCSRF -->|No| Reject403B["403 Forbidden"]
    CheckCSRF -->|Yes| Endpoint
```

Sources: [src/users.js:29-33](), [default/config.yaml:59-114](), [src/middleware/whitelist.js:68-103](), [src/middleware/basicAuth.js:23-85]()

---

## IP Whitelisting

IP whitelisting restricts access to SillyTavern based on the client's IP address. When enabled, only clients with IP addresses matching the whitelist can connect.

### Configuration

The whitelist is configured in `config.yaml` or via a `whitelist.txt` file in the data root [src/middleware/whitelist.js:12-16]().

```yaml
# config.yaml
whitelistMode: true
whitelist:
  - ::1
  - 127.0.0.1
enableForwardedWhitelist: true
whitelistDockerHosts: true
```

### Forwarded IP Support
When running behind a reverse proxy, `enableForwardedWhitelist` enables checking the client's real IP from `X-Real-IP` or `X-Forwarded-For` headers [default/config.yaml:61-62]().

### Docker Host Auto-Whitelisting
The function `addDockerHostsToWhitelist()` automatically resolves and adds `host.docker.internal` and `gateway.docker.internal` to the active whitelist if `whitelistDockerHosts` is true and the environment is detected as Docker [src/middleware/whitelist.js:35-51]().

### Implementation Flow

**Diagram: Whitelist Validation Logic**

```mermaid
graph LR
    getWhitelistMiddleware["getWhitelistMiddleware()"]
    addDockerHosts["addDockerHostsToWhitelist()"]
    middleware["Middleware Function"]
    
    getWhitelistMiddleware --> addDockerHosts
    getWhitelistMiddleware --> middleware
    
    middleware --> getIpFromRequest["getIpFromRequest()"]
    middleware --> isIPInWhitelist{"isIPInWhitelist()"}
    
    isIPInWhitelist -->|Match| next["next()"]
    isIPInWhitelist -->|No Match| return403["403 Forbidden"]
```

Sources: [src/middleware/whitelist.js:57-104](), [default/config.yaml:59-68]()

---

## Basic Authentication

HTTP Basic Authentication provides a username/password challenge. It can be global or tied to individual user accounts.

### Configuration Modes

| Mode | Config Setting | Description |
|---|---|---|
| Global | `perUserBasicAuth: false` | Uses `basicAuthUser` credentials from config [default/config.yaml:70-74]() |
| Per-User | `perUserBasicAuth: true` | Validates against user accounts stored in `node-persist` [default/config.yaml:113-114]() |

### Implementation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Middleware as basicAuthMiddleware
    participant Storage as node-persist
    
    Client->>Middleware: HTTP Request
    Middleware->>Middleware: Check Authorization header
    
    alt perUserBasicAuth=true
        Middleware->>Storage: getItem('user:' + handle)
        Middleware->>Middleware: Verify scrypt hash via getPasswordHash()
    else perUserBasicAuth=false
        Middleware->>Middleware: Compare with config.yaml basicAuthUser
    end
    
    Middleware->>Client: 200 OK or 401 Unauthorized
```

Sources: [src/middleware/basicAuth.js:23-85](), [default/config.yaml:70-74]()

---

## User Accounts System

The user accounts system (`enableUserAccounts: true`) provides multi-user support with isolated data directories.

### User Data and Directory Isolation
Each user has a unique `handle` which determines their storage key (`user:<handle>`) and directory path [src/users.js:27-29](). Directories are structured according to the `USER_DIRECTORY_TEMPLATE` [src/constants.js:16-48]().

**Diagram: User Entity and Storage Mapping**

```mermaid
graph TB
    subgraph "Code Entities (src/users.js)"
        UserObject["User Object"]
        Handle["handle"]
        Password["password (scrypt)"]
        Salt["salt"]
    end
    
    subgraph "Persistence (node-persist)"
        UserKey["KEY_PREFIX + handle"]
        AvatarKey["AVATAR_PREFIX + handle"]
    end
    
    subgraph "File System (src/constants.js)"
        Root["User Dir (USER_DIRECTORY_TEMPLATE.root)"]
        Chars["Characters (USER_DIRECTORY_TEMPLATE.characters)"]
        Chats["Chats (USER_DIRECTORY_TEMPLATE.chats)"]
        Settings["Settings (SETTINGS_FILE)"]
    end
    
    UserObject --> Handle
    Handle --> UserKey
    Handle --> AvatarKey
    Handle --> Root
    Root --> Chars
    Root --> Chats
    Root --> Settings
```

Sources: [src/users.js:27-29](), [src/constants.js:16-48]()

### Password Security
Passwords are hashed using the `scrypt` algorithm with a unique salt per user [src/users.js:53-61](). Authentication attempts are rate-limited via `RateLimiterMemory` to prevent brute-force attacks [src/endpoints/users-public.js:19-26]().

### Security Validation at Startup
The `logSecurityAlert()` function performs critical checks. If the server is in `listen` mode without security (whitelisting or auth), it logs a security alert and warns the user unless `securityOverride` is enabled [src/users.js:137-142]().

Sources: [src/users.js:27-142](), [default/config.yaml:107-113](), [src/endpoints/users-public.js:61-108]()

---

## CSRF Protection

SillyTavern implements CSRF protection using double-submit tokens.

- **Storage:** For logged-in users, the secret is stored in `node-persist` under `csrfSecret`. For anonymous sessions, a random `ANON_CSRF_SECRET` is generated at startup [src/users.js:33-45]().
- **Validation:** Requests are checked unless `disableCsrfProtection` is set to `true` in `config.yaml` [default/config.yaml:180]().

Sources: [src/users.js:33-45](), [default/config.yaml:180]()

---

## Secrets Management

Secrets (API keys) are stored in a `secrets.json` file within each user's directory.

### Secret Storage Architecture

The system uses `readSecret` and `writeSecret` to manage sensitive API keys for various providers.

**Diagram: Secret Data Flow**

```mermaid
graph LR
    subgraph "Client Space"
        UI["public/scripts/secrets.js"]
    end
    
    subgraph "Server Space"
        Endpoint["src/endpoints/secrets.js"]
        Util["src/util.js"]
    end
    
    subgraph "Persistence"
        FS["User Dir / secrets.json"]
    end
    
    UI -->|"POST /api/secrets"| Endpoint
    Endpoint -->|"writeSecret()"| FS
    FS -->|"readSecret()"| Endpoint
```

### Key Functions
- `readSecret(directories, key)`: Retrieves a specific key from the user's `secrets.json` [src/endpoints/secrets.js:21]().
- `writeSecret(key, value, label)`: Persists a key-value pair to the user's secrets storage [src/endpoints/secrets.js:204-210]().
- `getMaskedValue(value, key)`: Masks secret values for display, respecting `allowKeysExposure` and `EXPORTABLE_KEYS` [src/endpoints/secrets.js:181-194]().
- `SECRET_KEYS`: A comprehensive mapping of internal keys to provider IDs (e.g., `OPENAI: 'api_key_openai'`) [public/scripts/secrets.js:19-82](), [src/endpoints/secrets.js:9-72]().

Sources: [src/endpoints/secrets.js:21](), [src/endpoints/secrets.js:204-210](), [src/endpoints/secrets.js:181-194](), [public/scripts/secrets.js:19-82](), [src/endpoints/secrets.js:9-72]()

---

## SSO Integration

SillyTavern supports Single Sign-On via Authelia and Authentik.

- **Mechanism:** The server trusts headers provided by a reverse proxy if the request originates from a trusted IP [default/config.yaml:116-132]().
- **Trusted Proxies:** IPs allowed to provide SSO headers are defined in `sso.trustedProxies` [default/config.yaml:137-140]().
- **Requirement:** The username provided by the SSO provider must match a SillyTavern user handle exactly in lowercase [default/config.yaml:121-124]().

Sources: [default/config.yaml:116-140](), [src/users.js:30-34]()

---

## Host Header and SSRF Protection

SillyTavern provides advanced network security features to prevent spoofing and Server-Side Request Forgery (SSRF).

- **Host Whitelisting:** Validates the `Host` header of incoming requests to prevent header spoofing [default/config.yaml:142-152]().
- **Private Address Whitelist:** Blocks server-side requests to private IP ranges (e.g., `127.0.0.0/8`), protecting internal services from SSRF attacks [default/config.yaml:157-173]().

Sources: [default/config.yaml:142-173]()

---

# Page: AI Integration

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/index.html](public/index.html)
- [public/scripts/extensions/caption/settings.html](public/scripts/extensions/caption/settings.html)
- [public/scripts/kai-settings.js](public/scripts/kai-settings.js)
- [public/scripts/nai-settings.js](public/scripts/nai-settings.js)
- [public/scripts/openai.js](public/scripts/openai.js)
- [public/scripts/preset-manager.js](public/scripts/preset-manager.js)
- [public/scripts/textgen-models.js](public/scripts/textgen-models.js)
- [public/scripts/textgen-settings.js](public/scripts/textgen-settings.js)
- [public/scripts/tokenizers.js](public/scripts/tokenizers.js)
- [public/scripts/tool-calling.js](public/scripts/tool-calling.js)
- [src/endpoints/backends/chat-completions.js](src/endpoints/backends/chat-completions.js)
- [src/endpoints/backends/text-completions.js](src/endpoints/backends/text-completions.js)
- [src/endpoints/tokenizers.js](src/endpoints/tokenizers.js)
- [src/prompt-converters.js](src/prompt-converters.js)

</details>



## Purpose and Scope

This document provides an overview of how SillyTavern integrates with 30+ Large Language Model (LLM) providers. It covers the two primary integration paradigms (Chat Completion and Text Completion), the provider abstraction layer, authentication mechanisms, and request routing architecture. For detailed information on specific subsystems, see:

- Prompt construction and management: [Prompt Assembly Pipeline](#3.3)
- Tokenization strategies: [Tokenization and Token Management](#3.4)
- Function calling capabilities: [Tool Calling and Function Execution](#3.5)
- Generation parameter management: [Preset and Sampler Management](#3.7)
- Extraction of model thoughts: [Reasoning Display System](#3.8)

---

## Two Integration Paradigms

SillyTavern supports LLM integration through two distinct API paradigms:

### Chat Completion Paradigm

Used by modern conversational models that accept structured message arrays with role-based formatting (system, user, assistant). This is the primary paradigm for commercial APIs.

**Key characteristics:**
- Messages structured as `Message` objects with `role` and `content` [public/scripts/openai.js:94-95]().
- Native support for system prompts, tool calling, and multimodal inputs [public/scripts/openai.js:79-81]().
- Standardized around OpenAI's Chat Completion format.
- Automatic format conversion for provider-specific requirements via `prompt-converters.js`.

### Text Completion Paradigm

Used by self-hosted inference servers and legacy models that accept raw text strings. The prompt must be pre-formatted with any special tokens or sequences.

**Key characteristics:**
- Single concatenated string input.
- Requires manual application of instruct templates and formatting [public/scripts/textgen-settings.js:17-19]().
- Common for local inference (KoboldAI, Oobabooga, llama.cpp) [public/scripts/textgen-settings.js:31-47]().
- Direct control over exact tokenization and formatting.

Sources: [public/scripts/openai.js:175-202](), [src/endpoints/backends/chat-completions.js:11-23](), [public/scripts/textgen-settings.js:31-47]()

---

## Supported Providers

### Chat Completion Providers

The system defines chat completion sources in `chat_completion_sources` [public/scripts/openai.js:175-202]():

| Provider | Constant | API Key Required | Notes |
|----------|----------|------------------|-------|
| OpenAI | `OPENAI` | Yes | GPT-4, GPT-3.5, o1, o3 models |
| Claude | `CLAUDE` | Yes | Anthropic Claude models |
| Google AI Studio | `MAKERSUITE` | Yes | Gemini models |
| Google Vertex AI | `VERTEXAI` | Yes | Vertex-hosted Gemini |
| OpenRouter | `OPENROUTER` | Yes | Aggregator for 100+ models |
| Mistral AI | `MISTRALAI` | Yes | Mistral family |
| Cohere | `COHERE` | Yes | Command models |
| Perplexity | `PERPLEXITY` | Yes | Sonar models |
| Groq | `GROQ` | Yes | Fast inference |
| DeepSeek | `DEEPSEEK` | Yes | DeepSeek Chat / Coder |
| xAI | `XAI` | Yes | Grok models |
| Pollinations | `POLLINATIONS` | No | Free inference aggregator |
| AI/ML API | `AIMLAPI` | Yes | Generic OpenAI-compatible API |
| Electron Hub | `ELECTRONHUB` | Yes | OpenAI-compatible API |
| Chutes | `CHUTES` | Yes | OpenAI-compatible API |
| NanoGPT | `NANOGPT` | Yes | Aggregator for various providers |
| Moonshot | `MOONSHOT` | Yes | Kimi Chat models |
| Fireworks | `FIREWORKS` | Yes | OpenAI-compatible API |
| CometAPI | `COMETAPI` | Yes | OpenAI-compatible API |
| Azure OpenAI | `AZURE_OPENAI` | Yes | Microsoft Azure OpenAI Service |
| Z.AI | `ZAI` | Yes | GLM models |

Sources: [public/scripts/openai.js:175-202](), [src/endpoints/backends/chat-completions.js:12-25]()

### Text Completion Providers

Defined in `textgen_types` [public/scripts/textgen-settings.js:31-47]():

| Provider | Constant | Type | API Key Required |
|----------|----------|------|------------------|
| Oobabooga | `OOBA` | Self-hosted | Optional |
| KoboldCpp | `KOBOLDCPP` | Self-hosted | Optional |
| llama.cpp | `LLAMACPP` | Self-hosted | Optional |
| Ollama | `OLLAMA` | Self-hosted | No |
| TabbyAPI | `TABBY` | Self-hosted | Optional |
| vLLM | `VLLM` | Self-hosted | Optional |
| Aphrodite | `APHRODITE` | Self-hosted | Optional |
| Mancer | `MANCER` | Commercial | Yes |
| TogetherAI | `TOGETHERAI` | Commercial | Yes |
| OpenRouter | `OPENROUTER` | Commercial | Yes |
| DreamGen | `DREAMGEN` | Commercial | Yes |
| Featherless | `FEATHERLESS` | Commercial | Yes |
| HuggingFace | `HUGGINGFACE` | Commercial | Yes |
| Generic | `GENERIC` | Self-hosted | Optional |

Sources: [public/scripts/textgen-settings.js:31-47]()

---

## System Architecture

### High-Level Request Flow

```mermaid
graph TB
    subgraph Frontend["Frontend (public/scripts/)"]
        Generate["Generate()<br/>script.js"]
        sendOpenAIRequest["sendOpenAIRequest()<br/>openai.js"]
        PromptManager["PromptManager<br/>PromptManager.js"]
        oai_settings["oai_settings<br/>openai.js"]
        textgen_settings["textgenerationwebui_settings<br/>textgen-settings.js"]
        countTokensOpenAI["countTokensOpenAIAsync()<br/>tokenizers.js"]
    end
    
    subgraph Backend["Backend (src/endpoints/backends/)"]
        ChatCompRouter["chat-completions.js"]
        TextCompRouter["text-completions.js"]
        convertClaudeMessages["convertClaudeMessages()<br/>prompt-converters.js"]
        convertGooglePrompt["convertGooglePrompt()<br/>prompt-converters.js"]
        readSecret["readSecret()<br/>src/endpoints/secrets.js"]
    end
    
    subgraph External["External APIs"]
        OpenAIAPI["api.openai.com/v1"]
        ClaudeAPI["api.anthropic.com/v1"]
        GoogleAPI["generativelanguage.googleapis.com"]
        LocalServers["localhost:* (KoboldCpp/Ooba/llama.cpp)"]
    end
    
    Generate --> PromptManager
    Generate --> countTokensOpenAI
    PromptManager --> sendOpenAIRequest
    sendOpenAIRequest --> oai_settings
    
    oai_settings --> ChatCompRouter
    textgen_settings --> TextCompRouter
    
    ChatCompRouter --> readSecret
    ChatCompRouter --> convertClaudeMessages
    ChatCompRouter --> convertGooglePrompt
    
    convertClaudeMessages --> ClaudeAPI
    convertGooglePrompt --> GoogleAPI
    ChatCompRouter --> OpenAIAPI
    TextCompRouter --> LocalServers
```

**Diagram: Core AI Integration Request Flow with Code Entities**

The system uses a three-tier architecture where the frontend manages UI and prompt construction, while the backend handles authentication and format conversion.

Sources: [public/scripts/openai.js:91-96](), [src/endpoints/backends/chat-completions.js:213-215](), [public/scripts/textgen-settings.js:31-47]()

---

## API Connection Management

### Connection Configuration

The system uses specific settings objects to manage API state:

```mermaid
graph TB
    subgraph GlobalState["Global State (script.js)"]
        main_api["main_api<br/>'openai'|'textgenerationwebui'"]
    end
    
    subgraph OAISettings["oai_settings (openai.js)"]
        chat_completion_source["chat_completion_source<br/>chat_completion_sources.OPENAI"]
    end
    
    subgraph TextGenSettings["textgenerationwebui_settings (textgen-settings.js)"]
        type["type<br/>textgen_types.OOBA"]
    end
    
    subgraph UIElements["index.html"]
        ai_config_button["#ai-config-button"]
        settings_preset["#settings_preset"]
        textgen_type_select["#textgen_type"]
    end
    
    main_api --> OAISettings
    main_api --> TextGenSettings
    
    OAISettings --> settings_preset
    TextGenSettings --> textgen_type_select
```

**Diagram: API Connection Configuration with Code Symbols**

Settings are synchronized across the UI using the `PresetManager` [public/scripts/preset-manager.js:111-115]() and specific settings selectors in the DOM [public/index.html:110]().

Sources: [public/scripts/preset-manager.js:111-115](), [public/index.html:110]()

### Authentication and Secrets

API keys are managed through the Secrets system:

| Storage Location | Purpose |
|------------------|---------|
| `secrets.json` (server) | Encrypted storage of API keys. |
| `SECRET_KEYS` enum | Standardized key identifiers [public/scripts/openai.js:46]() [public/scripts/textgen-settings.js:24](). |
| `secret_state` (client) | Boolean flags for key existence [public/scripts/openai.js:46]() [public/scripts/nai-settings.js:22](). |
| `readSecret()` (server) | Secure key retrieval [src/endpoints/backends/chat-completions.js:57](). |

Sources: [public/scripts/openai.js:46](), [public/scripts/textgen-settings.js:24](), [public/scripts/nai-settings.js:22](), [src/endpoints/backends/chat-completions.js:57]()

---

## Request Routing and Format Conversion

### Chat Completion Request Flow

The `sendOpenAIRequest` function [public/scripts/openai.js:92]() initiates the process, which is then handled by `src/endpoints/backends/chat-completions.js`.

**Provider-Specific Format Conversion** [src/prompt-converters.js]():
- `convertClaudeMessages()`: Translates to Anthropic's block format [src/endpoints/backends/chat-completions.js:36]().
- `convertGooglePrompt()`: Translates to Gemini's format [src/endpoints/backends/chat-completions.js:37]().
- `convertCohereMessages()`: Translates to Cohere's format [src/endpoints/backends/chat-completions.js:39]().
- `convertMistralMessages()`: Translates to Mistral's format [src/endpoints/backends/chat-completions.js:40]().
- `convertAI21Messages()`: Translates to AI21's format [src/endpoints/backends/chat-completions.js:41]().
- `convertXAIMessages()`: Translates to xAI's format [src/endpoints/backends/chat-completions.js:42]().

**Post-processing via `postProcessPrompt()`** [src/prompt-converters.js:85-105]():
- `MERGE`: Combines consecutive messages with the same role [src/prompt-converters.js:87-89]().
- `STRICT`: Ensures alternating roles with placeholders [src/prompt-converters.js:96-97]().
- `SINGLE`: Flattens all history into a single message [src/prompt-converters.js:100-101]().

Sources: [src/prompt-converters.js:15-26](), [src/prompt-converters.js:85-105](), [src/endpoints/backends/chat-completions.js:34-55]()

---

## Text Completion Integration

### Sampler Configuration

Text completion backends expose fine-grained sampler control. Different backends have different default execution orders:

- **Oobabooga Order** [public/scripts/textgen-settings.js:79-101](): `repetition_penalty`, `presence_penalty`, `frequency_penalty`, `dry`, `temperature`, etc.
- **llama.cpp Order** [public/scripts/textgen-settings.js:67-78](): `penalties`, `dry`, `top_n_sigma`, `top_k`, `typ_p`, `top_p`, `min_p`, `xtc`, `temperature`.
- **Aphrodite Order** [public/scripts/textgen-settings.js:102-117](): `dry`, `penalties`, `no_repeat_ngram`, `temperature`, etc.
- **KoboldCpp Order** [public/scripts/textgen-settings.js:220](): `sampler_order` defines the order of samplers.

Sources: [public/scripts/textgen-settings.js:67-117](), [public/scripts/textgen-settings.js:220]()

---

## Streaming and Reasoning

### Streaming Response Handling

SillyTavern uses Server-Sent Events (SSE) for real-time generation. 
- Frontend: `getEventSourceStream` [public/scripts/openai.js:49]() [public/scripts/textgen-settings.js:25]() [public/scripts/nai-settings.js:15]() manages the connection.
- Backend: `forwardFetchResponse` [src/endpoints/backends/chat-completions.js:28]() proxies the stream. For Ollama, `parseOllamaStream` [src/endpoints/backends/text-completions.js:29-72]() handles its specific streaming format.

Sources: [public/scripts/openai.js:49](), [public/scripts/textgen-settings.js:25](), [public/scripts/nai-settings.js:15](), [src/endpoints/backends/chat-completions.js:28](), [src/endpoints/backends/text-completions.js:29-72]()

### Reasoning Display System

Modern models (DeepSeek R1, OpenAI o1, Claude 3.7) provide a "thinking" or "reasoning" block. 

**Supported Reasoning Sources:**
- `DEEPSEEK`: `reasoning_content` [public/scripts/reasoning.js:114]().
- `OPENROUTER`: Supports prompt cache and reasoning signatures [src/endpoints/backends/chat-completions.js:53-54]().
- `OLLAMA`: `thinking` field in the response [public/scripts/reasoning.js:105]().

Sources: [public/scripts/reasoning.js:93-148](), [src/endpoints/backends/chat-completions.js:53-55]()

---

## Summary

SillyTavern's AI integration system provides a unified abstraction over diverse LLM providers. By separating the frontend prompt management from backend API proxying, it maintains compatibility with dozens of APIs while providing a consistent user experience for sampling, streaming, and tool usage.

For implementation details, refer to:
- [Chat Completion System](#3.1)
- [Text Generation System](#3.2)
- [Prompt Assembly Pipeline](#3.3)
- [Streaming and Response Processing](#3.6)

---

# Page: Chat Completion System

# Chat Completion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/index.html](public/index.html)
- [public/scripts/extensions/caption/settings.html](public/scripts/extensions/caption/settings.html)
- [public/scripts/openai.js](public/scripts/openai.js)
- [public/scripts/tool-calling.js](public/scripts/tool-calling.js)
- [src/endpoints/anthropic.js](src/endpoints/anthropic.js)
- [src/endpoints/backends/chat-completions.js](src/endpoints/backends/chat-completions.js)
- [src/endpoints/google.js](src/endpoints/google.js)
- [src/endpoints/openrouter.js](src/endpoints/openrouter.js)
- [src/prompt-converters.js](src/prompt-converters.js)

</details>



## Purpose and Scope

The Chat Completion System handles message-based interactions with Large Language Models (LLMs) using the ChatML (Chat Markup Language) message format. This system provides a unified interface for communicating with 20+ chat completion API providers including OpenAI, Claude, Google AI Studio, Mistral, Groq, and many others.

**Related pages:**
- For text completion APIs (KoboldAI, Oobabooga, etc.), see [3.2 Text Generation System]()
- For provider-specific prompt format conversion, see [3.3 Prompt Assembly Pipeline]()
- For tool calling capabilities, see [3.5 Tool Calling and Function Execution]()
- For reasoning/thinking content display, see [3.8 Reasoning Display System]()

The system manages:
- **Message formatting**: Converting internal chat history to provider-specific formats.
- **Authentication**: Secure API key management via the Secrets system.
- **Request routing**: Backend proxy layer for multiple providers.
- **Response handling**: Both streaming (SSE) and non-streaming responses.
- **Multimodal content**: Image, video, and audio attachments in messages.

---

## System Architecture

### High-Level Data Flow

**Diagram: Chat Completion Request Flow from User Input to LLM Response**

```mermaid
graph TB
    User["User Input"]
    Generate["Generate()<br/>script.js"]
    Setup["setupChatCompletionPromptManager()<br/>openai.js"]
    
    subgraph Frontend["Frontend Layer (Browser)"]
        Messages["setOpenAIMessages()<br/>openai.js"]
        PopulateChat["populateChatHistory()<br/>openai.js"]
        MessageCol["MessageCollection class<br/>openai.js"]
        ChatComp["ChatCompletion class<br/>openai.js"]
        SendReq["sendOpenAIRequest()<br/>openai.js"]
    end
    
    subgraph Backend["Backend Proxy Layer (Node.js)"]
        Router["POST /api/backends/chat-completions/generate<br/>chat-completions.js"]
        SecretMgr["readSecret()<br/>secrets.js"]
        ProviderHandlers["sendClaudeRequest()<br/>sendMakerSuiteRequest()<br/>sendOpenAIRequest()<br/>chat-completions.js"]
        PromptConv["convertClaudeMessages()<br/>convertGooglePrompt()<br/>prompt-converters.js"]
    end
    
    subgraph Providers["External LLM Providers"]
        OpenAI["api.openai.com/v1/chat/completions"]
        Claude["api.anthropic.com/v1/messages"]
        Google["generativelanguage.googleapis.com"]
        Others["openrouter.ai, api.groq.com, etc."]
    end
    
    User --> Generate
    Generate --> Setup
    Setup --> Messages
    Messages --> PopulateChat
    PopulateChat --> MessageCol
    MessageCol --> ChatComp
    ChatComp --> SendReq
    SendReq --> Router
    Router --> SecretMgr
    Router --> ProviderHandlers
    ProviderHandlers --> PromptConv
    ProviderHandlers --> OpenAI
    ProviderHandlers --> Claude
    ProviderHandlers --> Google
    ProviderHandlers --> Others
```

**Sources:** [public/scripts/openai.js:85-97](), [public/scripts/openai.js:1075-1667](), [src/endpoints/backends/chat-completions.js:209-1043](), [src/endpoints/secrets.js:59]()

---

## Message Format and Construction

### Internal Message Structure

The system uses a standardized internal message format that is converted to provider-specific formats:

```javascript
{
  role: 'user' | 'assistant' | 'system' | 'tool',
  content: string | Array<ContentPart>,
  name?: string,
  tool_calls?: ToolCall[],
  tool_call_id?: string,
  extra?: {
    media?: MediaAttachment[],
    tool_invocations?: ToolInvocation[],
    reasoning_signature?: string
  }
}
```

### Message Construction Pipeline

**Diagram: Message Processing from Raw Chat to Final Prompt**

```mermaid
graph TB
    Chat["chat[] array<br/>Raw chat history<br/>script.js"]
    SetMessages["setOpenAIMessages(chat)<br/>openai.js"]
    
    subgraph Processing["Message Processing Steps"]
        FilterIgnored["1. Filter messages with<br/>extra[IGNORE_SYMBOL]<br/>openai.js"]
        SetRole["2. Set role:<br/>is_user → 'user'<br/>!is_user → 'assistant'<br/>openai.js"]
        AddNames["3. Add names for groups<br/>based on names_behavior<br/>openai.js"]
        RemoveCarriage["4. Remove \\r characters<br/>openai.js"]
        AddMedia["5. Attach media, tool_invocations,<br/>reasoning_signature<br/>openai.js"]
    end
    
    Messages["messages[] array<br/>Formatted ChatML messages"]
    PopulateInj["populationInjectionPrompts(prompts, messages)<br/>Insert extension prompts<br/>openai.js"]
    PopulateHist["populateChatHistory(messages, prompts, chatCompletion)<br/>openai.js"]
    
    subgraph ChatCompletionClass["ChatCompletion Instance Methods"]
        Reserve["reserveBudget(message)<br/>Track token usage<br/>openai.js"]
        Insert["insert(message, collectionId)<br/>Add to collection<br/>openai.js"]
        Build["build()<br/>Return final messages array<br/>openai.js"]
    end
    
    Chat --> SetMessages
    SetMessages --> FilterIgnored
    FilterIgnored --> SetRole
    SetRole --> AddNames
    AddNames --> RemoveCarriage
    RemoveCarriage --> AddMedia
    AddMedia --> Messages
    Messages --> PopulateInj
    PopulateInj --> PopulateHist
    PopulateHist --> Reserve
    Reserve --> Insert
    Insert --> Build
```

**Sources:** [public/scripts/openai.js:525-600](), [public/scripts/openai.js:761-826](), [public/scripts/openai.js:1330-1484]()

### Message and MessageCollection Classes

The system uses two primary classes for message management defined in `openai.js`:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Message` | Individual message representation | `createAsync()`, `fromPromptAsync()`, `setName()`, `addImage()` |
| `MessageCollection` | Ordered collection of messages | `add()`, `getItemAtIndex()`, `getCollection()` |

The `ChatCompletion` class ([public/scripts/openai.js:1075-1667]()) manages the overall prompt construction and token budget logic.

```mermaid
classDiagram
    class Message {
        +String identifier
        +String role
        +String content
        +Object[] parts
        +createAsync(role, content, identifier)
        +fromPromptAsync(prompt)
        +addImage(url)
    }
    
    class MessageCollection {
        +String identifier
        +Message[] collection
        +add(message)
        +getItemAtIndex(index)
        +getCollection()
    }
    
    class ChatCompletion {
        +Map~String,MessageCollection~ messageCollections
        +Number maxTokens
        +add(messageCollection, atIndex)
        +insert(message, collectionIdentifier)
        +reserveBudget(message)
        +build()
    }
    
    ChatCompletion --> MessageCollection : contains
    MessageCollection --> Message : contains
```

**Sources:** [public/scripts/openai.js:1075-1667](), [public/scripts/openai.js:1669-2134]()

---

## Frontend Integration (openai.js)

### Core Components

The `openai.js` file serves as the primary frontend interface:

| Component | Purpose |
|-----------|---------|
| `sendOpenAIRequest()` | Main entry point for chat completion requests [public/scripts/openai.js:2136](). |
| `setOpenAIMessages()` | Formats chat messages into ChatML [public/scripts/openai.js:525](). |
| `setupChatCompletionPromptManager()` | Initializes the PromptManager [public/scripts/openai.js:626](). |
| `populateChatHistory()` | Builds the final message array with injections [public/scripts/openai.js:836](). |
| `ChatCompletion` class | Manages prompt construction and token budgeting [public/scripts/openai.js:1075](). |

### Provider Source Configuration

The system defines 20+ chat completion sources in `chat_completion_sources` ([public/scripts/openai.js:175-202]()):

```javascript
export const chat_completion_sources = {
    OPENAI: 'openai',
    CLAUDE: 'claude',
    OPENROUTER: 'openrouter',
    MAKERSUITE: 'makersuite',
    VERTEXAI: 'vertexai',
    MISTRALAI: 'mistralai',
    CUSTOM: 'custom',
    COHERE: 'cohere',
    GROQ: 'groq',
    DEEPSEEK: 'deepseek',
    XAI: 'xai',
    AZURE_OPENAI: 'azure_openai',
    SILICONFLOW: 'siliconflow',
    // ... others
}
```

**Sources:** [public/scripts/openai.js:175-202](), [src/constants.js:187-214]()

---

## Backend Proxy Layer

### Routing Architecture

The backend server acts as a proxy, handling authentication and format conversion.

```mermaid
graph TB
    Frontend["Frontend<br/>fetch('/api/backends/chat-completions/generate')"]
    Router["Express Router<br/>src/endpoints/backends/chat-completions.js"]
    
    subgraph ProviderHandlers["Provider-Specific Handlers"]
        SendClaude["sendClaudeRequest()<br/>src/endpoints/backends/chat-completions.js"]
        SendGoogle["sendMakerSuiteRequest()<br/>src/endpoints/backends/chat-completions.js"]
        SendOpenAI["sendOpenAIRequest()<br/>src/endpoints/backends/chat-completions.js"]
        SendCohere["sendCohereRequest()<br/>src/endpoints/backends/chat-completions.js"]
    end
    
    subgraph Utilities["Shared Utilities"]
        SecretRead["readSecret()<br/>src/endpoints/secrets.js"]
        PromptConv["Prompt Converters<br/>src/prompt-converters.js"]
        ForwardResp["forwardFetchResponse()<br/>src/util.js"]
    end
    
    Frontend --> Router
    Router --> SendClaude
    Router --> SendGoogle
    Router --> SendOpenAI
    Router --> SendCohere
    
    SendClaude --> SecretRead
    SendClaude --> PromptConv
    SendClaude --> ForwardResp
```

**Sources:** [src/endpoints/backends/chat-completions.js:209-1182](), [src/endpoints/secrets.js:59]()

### Authentication and Secrets Management

API keys are managed through the `readSecret` function in `src/endpoints/secrets.js`.

**Key constants** ([src/endpoints/secrets.js:9-73]()):
- `SECRET_KEYS.OPENAI` → `'api_key_openai'`
- `SECRET_KEYS.CLAUDE` → `'api_key_claude'`
- `SECRET_KEYS.MAKERSUITE` → `'api_key_makersuite'`

The `writeSecret` function ([src/endpoints/secrets.js:204]()) saves new credentials, while `readSecret` ([src/endpoints/secrets.js:59]()) retrieves the current state for proxy requests.

**Sources:** [src/endpoints/secrets.js:9-73](), [src/endpoints/secrets.js:59](), [src/endpoints/secrets.js:204]()

---

## Tokenization and Token Management

SillyTavern implements a multi-tiered tokenization system to ensure accurate context budget management across different models.

| Component | Purpose |
|-----------|---------|
| `guesstimate()` | Fast fallback estimation using byte-length ratio (approx. 3.35 bytes/token) [public/scripts/tokenizers.js:166-169](). |
| `tokenCache` | Persistent storage for token counts to avoid redundant API/local calls [public/scripts/tokenizers.js:159-188](). |
| `SentencePieceTokenizer` | Backend implementation for Llama, Mistral, and other SP-based models [src/endpoints/tokenizers.js:157-201](). |
| `WebTokenizer` | Agnai-based tokenizers for browser-side or lightweight server-side counting [src/endpoints/tokenizers.js:206-235](). |

The system automatically selects the best tokenizer model based on the active provider and model name via `getTokenizerModel()` [public/scripts/openai.js:70]().

**Sources:** [public/scripts/tokenizers.js:12-169](), [src/endpoints/tokenizers.js:157-235](), [public/scripts/openai.js:70]()

---

## Streaming System

### SSE (Server-Sent Events) Flow

The system uses `getEventSourceStream` ([public/scripts/openai.js:49]()) to parse incoming tokens in real-time.

1. **Frontend**: Requests `stream: true` in the body payload [public/scripts/openai.js:2334]().
2. **Backend**: Forwards the request to the provider.
3. **Passthrough**: If streaming is active, `forwardFetchResponse` pipes the provider's SSE stream directly to the client [src/endpoints/backends/chat-completions.js:38]().
4. **Processing**: The client-side `StreamingProcessor` updates the UI as chunks arrive [public/scripts/openai.js:2381]().

**Sources:** [public/scripts/openai.js:2334-2381](), [src/endpoints/backends/chat-completions.js:38](), [public/scripts/openai.js:49]()

---

## Multimodal Content Support

The system supports Image, Video, and Audio attachments depending on the provider.

| Type | Supported By | Implementation |
|------|-------------|------------------|
| **Image** | OpenAI, Claude, Google, OpenRouter | Handled via `convertClaudeMessages` and `convertGooglePrompt` [src/endpoints/backends/chat-completions.js:38-39](). |
| **Video** | Google, Z.AI | Integrated in `convertGooglePrompt` [src/endpoints/google.js:164-188](). |
| **Audio** | Google | Integrated in `convertGooglePrompt` [src/endpoints/google.js:164-188](). |

**Sources:** [src/endpoints/backends/chat-completions.js:38-42](), [src/endpoints/google.js:164-188](), [src/endpoints/openrouter.js:73-81]()

---

## Reasoning and Thinking Display

Models like Claude 3.7 or Gemini 2.0 Thinking can output reasoning blocks.

- **Frontend Extraction**: The `extractReasoningFromData` function handles parsing thinking content from various providers [public/scripts/reasoning.js:93-148]().
- **Frontend Signature**: Validates `reasoning_signature` to ensure thinking content matches the current model [public/scripts/openai.js:578-595]().
- **Backend (Claude)**: Enables `thinking` config with `budget_tokens` [src/endpoints/backends/chat-completions.js:310-329]().
- **Backend (Google)**: Configures safety and generation parameters to allow thoughts [src/endpoints/backends/chat-completions.js:531-550]().

**Sources:** [public/scripts/reasoning.js:93-148](), [public/scripts/openai.js:578-595](), [src/endpoints/backends/chat-completions.js:310-550]()

---

## Code Entity Reference

### Key Classes and Functions

| Entity | Location | Purpose |
|--------|----------|---------|
| `sendOpenAIRequest` | [public/scripts/openai.js:2136]() | Main frontend orchestration for Chat Completion. |
| `ChatCompletion` | [public/scripts/openai.js:1075]() | Logic for building the final prompt array within token budgets. |
| `readSecret` | [src/endpoints/secrets.js:59]() | Server-side management of per-user API keys. |
| `getGoogleApiConfig` | [src/endpoints/google.js:164]() | Generates URL and headers for Google AI/Vertex requests. |
| `sendClaudeRequest` | [src/endpoints/backends/chat-completions.js:209]() | Backend handler for Anthropic API requests. |
| `extractReasoningFromData` | [public/scripts/reasoning.js:93]() | Extracts reasoning/thinking content from provider response data. |

**Sources:** [public/scripts/openai.js:1075-2136](), [src/endpoints/secrets.js:59](), [src/endpoints/google.js:164](), [src/endpoints/backends/chat-completions.js:209](), [public/scripts/reasoning.js:93]()

---

# Page: Text Generation System

# Text Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/img/claude.svg](public/img/claude.svg)
- [public/img/kobold.svg](public/img/kobold.svg)
- [public/img/koboldcpp.svg](public/img/koboldcpp.svg)
- [public/img/koboldhorde.svg](public/img/koboldhorde.svg)
- [public/img/logo.svg](public/img/logo.svg)
- [public/img/novel.svg](public/img/novel.svg)
- [public/img/openai.svg](public/img/openai.svg)
- [public/img/pollinations.svg](public/img/pollinations.svg)
- [public/img/scale.svg](public/img/scale.svg)
- [public/img/textgenerationwebui.svg](public/img/textgenerationwebui.svg)
- [public/scripts/extensions/translate/index.html](public/scripts/extensions/translate/index.html)
- [public/scripts/extensions/translate/index.js](public/scripts/extensions/translate/index.js)
- [public/scripts/horde.js](public/scripts/horde.js)
- [public/scripts/kai-settings.js](public/scripts/kai-settings.js)
- [public/scripts/nai-settings.js](public/scripts/nai-settings.js)
- [public/scripts/preset-manager.js](public/scripts/preset-manager.js)
- [public/scripts/textgen-models.js](public/scripts/textgen-models.js)
- [public/scripts/textgen-settings.js](public/scripts/textgen-settings.js)
- [public/scripts/tokenizers.js](public/scripts/tokenizers.js)
- [src/endpoints/backends/kobold.js](src/endpoints/backends/kobold.js)
- [src/endpoints/backends/text-completions.js](src/endpoints/backends/text-completions.js)
- [src/endpoints/caption.js](src/endpoints/caption.js)
- [src/endpoints/horde.js](src/endpoints/horde.js)
- [src/endpoints/novelai.js](src/endpoints/novelai.js)
- [src/endpoints/speech.js](src/endpoints/speech.js)
- [src/endpoints/tokenizers.js](src/endpoints/tokenizers.js)
- [src/endpoints/translate.js](src/endpoints/translate.js)
- [tests/pollinations.test.js](tests/pollinations.test.js)

</details>



## Purpose and Scope

This document covers SillyTavern's **text completion** system, which supports 15+ self-hosted and commercial backends using the text completion paradigm (prompt → text continuation). This system manages the lifecycle of text generation from configuration and model discovery to payload transformation and streaming response handling.

Text completion backends are characterized by:
- Single prompt string input (managed by the [Prompt Assembly Pipeline](3.3)).
- Direct text continuation output.
- Extensive sampling parameter support (Temperature, Top-P, Min-P, etc.).
- Specialized local inference features (DRY, XTC, Mirostat).

For message-based APIs (OpenAI, Claude, etc.), see the [Chat Completion System](3.1).

---

## Backend Architecture

SillyTavern utilizes a proxy architecture where the client communicates with a unified server-side router, which then dispatches requests to specific backend adapters.

### Supported Backend Types

```mermaid
graph TB
    ["textgen_types (Enum)"] -- "textgen_types" --> ["OOBA (text-generation-webui)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["KOBOLDCPP (koboldcpp)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["LLAMACPP (llama.cpp server)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["TABBY (TabbyAPI)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["OLLAMA (Ollama)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["VLLM (vLLM)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["APHRODITE (Aphrodite)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["GENERIC (OpenAI-compatible)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["MANCER (Mancer.tech)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["TOGETHERAI (Together AI)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["INFERMATICAI (InfermaticAI)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["DREAMGEN (DreamGen.com)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["OPENROUTER (OpenRouter)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["FEATHERLESS (Featherless.ai)"]
    ["textgen_types (Enum)"] -- "textgen_types" --> ["HUGGINGFACE (HuggingFace)"]
```
**Sources:** [public/scripts/textgen-settings.js:31-47](), [src/endpoints/backends/text-completions.js:121-150]()

### Key Code Entities

| Entity | Location | Role |
| :--- | :--- | :--- |
| `textgen_types` | `textgen-settings.js` | Enumeration of all supported text completion backends. [public/scripts/textgen-settings.js:31-47]() |
| `textgenerationwebui_settings` | `textgen-settings.js` | Global state object holding active parameters, models, and URLs. [public/scripts/textgen-settings.js:144-237]() |
| `router` | `text-completions.js` | Express router handling `/api/backends/text-completions/*` endpoints. [src/endpoints/backends/text-completions.js:20-21]() |
| `PresetManager` | `preset-manager.js` | Orchestrates saving/loading of sampler and template configurations. [public/scripts/preset-manager.js:111-115]()

---

## Configuration and Sampler Management

### Sampler Ordering Logic
Different inference engines require specific sampler execution sequences. SillyTavern maintains default orders for major backends.

*   **llama.cpp**: Defined by `LLAMACPP_DEFAULT_ORDER` including `penalties`, `dry`, `top_n_sigma`, `top_k`, `typ_p`, `top_p`, `min_p`, `xtc`, `temperature`, and `adaptive_p`. [public/scripts/textgen-settings.js:67-78]()
*   **Ooba (text-generation-webui)**: Defined by `OOBA_DEFAULT_ORDER`, prioritizing `repetition_penalty`, `dry`, and `temperature`. [public/scripts/textgen-settings.js:79-101]()
*   **Aphrodite**: Defined by `APHRODITE_DEFAULT_ORDER`, prioritizing `dry`, `penalties`, and `no_repeat_ngram`. [public/scripts/textgen-settings.js:102-117]()
*   **KoboldCpp**: Uses a numeric index array `KOBOLDCPP_ORDER` ([6, 0, 1, 3, 4, 2, 5]). [public/scripts/textgen-settings.js:143-143](), [public/scripts/kai-settings.js:76-76]()

### Settings Object Structure
The `textgenerationwebui_settings` object [public/scripts/textgen-settings.js:144-237]() tracks:
- **Sampling**: `temp`, `top_p`, `top_k`, `top_a`, `tfs`, `epsilon_cutoff`, `eta_cutoff`, `typical_p`, `min_p`. [public/scripts/textgen-settings.js:145-154]()
- **Penalties**: `rep_pen`, `rep_pen_range`, `rep_pen_decay`, `rep_pen_slope`, `no_repeat_ngram_size`, `penalty_alpha`, `freq_pen`, `presence_pen`. [public/scripts/textgen-settings.js:155-166]()
- **Advanced**: `xtc_threshold`, `xtc_probability`, `mirostat_mode`, `dynatemp`, `smoothing_factor`, `dry_multiplier`, `dry_base`. [public/scripts/textgen-settings.js:170-178](), [public/scripts/textgen-settings.js:228-229]()
- **Backend State**: `type`, `server_urls`, and provider-specific model strings (e.g., `mancer_model`, `ollama_model`, `openrouter_model`). [public/scripts/textgen-settings.js:208-220]()

**Sources:** [public/scripts/textgen-settings.js:67-237]()

---

## Data Flow: Request Pipeline

The following diagram bridges the Natural Language space (Prompt) to the Code Entity space (API Routes and Backend Handlers).

```mermaid
sequenceDiagram
    participant UI as "textgen-settings.js (Client UI)"
    participant Proxy as "text-completions.js (Express Router)"
    participant Backend as "External API (e.g. Ollama/Ooba)"

    UI->>Proxy: POST /status {api_server, api_type}
    Proxy->>Backend: GET /v1/models (or native tags/list)
    Backend-->>Proxy: JSON Model List
    Proxy-->>UI: Normalized Model Data (result)

    Note over UI: User clicks 'Generate'
    
    UI->>Proxy: POST /generate {prompt, params}
    
    alt is Ollama
        Proxy->>Proxy: Map to Ollama API Schema
        Proxy->>Backend: POST /api/generate
    else is TogetherAI
        Proxy->>Proxy: Filter keys via TOGETHERAI_KEYS
        Proxy->>Backend: POST /v1/completions
    end

    alt Streaming
        Backend-->>Proxy: Chunked Data
        Proxy->>Proxy: parseOllamaStream() / forwardFetchResponse()
        Proxy-->>UI: SSE Stream (data: {choices: [...]})
    else Non-Streaming
        Backend-->>Proxy: Complete JSON
        Proxy-->>UI: {choices: [{text}]}
    end
```
**Sources:** [src/endpoints/backends/text-completions.js:100-232](), [src/endpoints/backends/text-completions.js:272-432](), [src/endpoints/backends/text-completions.js:29-72]()

---

## Backend-Specific Implementations

### Ollama Integration
Ollama requires specialized handling due to its unique API structure.
- **Model Discovery**: Uses `/api/tags` instead of the standard `/v1/models`. [src/endpoints/backends/text-completions.js:146-147]()
- **Streaming**: Implements `parseOllamaStream` to manually parse non-standard JSON chunks into valid Server-Sent Events (SSE). [src/endpoints/backends/text-completions.js:29-72]()
- **Multimodal**: Supports image captioning via the `/api/generate` endpoint with an `images` array. [src/endpoints/backends/text-completions.js:476-518]()

### KoboldCpp and AI Horde
- **Status**: Checked via native `/v1/info/version` or `/extra/version`. [src/endpoints/backends/kobold.js:163-172]()
- **Abortion**: Implements `abortKoboldCppRequest` (server-side) and local listeners in `kobold.js` which send a `POST` to `/extra/abort` when a generation is cancelled by the user. [src/endpoints/backends/text-completions.js:80-97](), [src/endpoints/backends/kobold.js:21-38]()
- **Data Construction**: `getKoboldGenerationData` assembles the payload, including `stop_sequence`, `sampler_order`, and version-dependent flags like `can_use_min_p`. [public/scripts/kai-settings.js:174-213]()

### NovelAI (NAI)
NovelAI is treated as a distinct text completion provider with its own subscription and tier logic.
- **Subscription**: Fetches tier data from `/user/subscription` via `loadNovelSubscriptionData` to determine context limits. [src/endpoints/novelai.js:133-166](), [public/scripts/nai-settings.js:162-175]()
- **Max Context**: Dynamically calculated based on tier (e.g., Opus tier grants 8192 tokens for Kayra). [public/scripts/nai-settings.js:92-103]()
- **Bad Words**: Maintains specialized lists like `eratoBadWordsList` and `hypeBotBadWordsList` to prevent undesirable token generation. [src/endpoints/novelai.js:20-47](), [src/endpoints/novelai.js:75-92]()

**Sources:** [src/endpoints/backends/text-completions.js:29-97](), [src/endpoints/novelai.js:133-166](), [public/scripts/nai-settings.js:92-103](), [src/endpoints/backends/kobold.js:21-38]()

---

## Tokenization and Token Management

### Local and Remote Tokenizers
SillyTavern supports both local (client-side and server-side) and remote (API-side) tokenization.
- **Local Tokenizers**: Includes GPT2, OpenAI (Tiktoken), Llama (SentencePiece), Mistral, and others. [public/scripts/tokenizers.js:16-38]()
- **Remote Tokenization**: Probes for support via backend-specific endpoints (e.g., Ooba internal info). [src/endpoints/backends/text-completions.js:190-201]()

### Tokenizer Caching
To improve performance, token counts are cached in an `objectStore` (via `localforage`) under the name `SillyTavern_ChatCompletions`. [public/scripts/tokenizers.js:157-159]()
- **Loading**: `loadTokenCache()` retrieves cached counts on initialization. [public/scripts/tokenizers.js:171-179]()
- **Saving**: `saveTokenCache()` persists the `tokenCache` object. [public/scripts/tokenizers.js:181-189]()

**Sources:** [public/scripts/tokenizers.js:16-189](), [src/endpoints/backends/text-completions.js:190-201]()

---

# Page: Prompt Assembly Pipeline

# Prompt Assembly Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/promptmanager.css](public/css/promptmanager.css)
- [public/css/rm-groups.css](public/css/rm-groups.css)
- [public/css/select2-overrides.css](public/css/select2-overrides.css)
- [public/css/world-info.css](public/css/world-info.css)
- [public/scripts/PromptManager.js](public/scripts/PromptManager.js)
- [public/scripts/authors-note.js](public/scripts/authors-note.js)
- [public/scripts/cfg-scale.js](public/scripts/cfg-scale.js)
- [public/scripts/sysprompt.js](public/scripts/sysprompt.js)
- [public/scripts/templates/migrateInstructPrompt.html](public/scripts/templates/migrateInstructPrompt.html)
- [public/scripts/templates/promptManagerFooter.html](public/scripts/templates/promptManagerFooter.html)
- [public/scripts/templates/promptManagerHeader.html](public/scripts/templates/promptManagerHeader.html)
- [public/scripts/templates/promptManagerListHeader.html](public/scripts/templates/promptManagerListHeader.html)

</details>



## Purpose and Scope

The prompt assembly pipeline is a multi-stage process that constructs the final context sent to Large Language Models (LLMs). It handles the aggregation of disparate data sources—character definitions, user personas, chat history, World Info (Lorebooks), and extension data—and formats them into a single payload. This system is governed by the `PromptManager` class and influenced by Instruct Mode and Context Templates. Depending on the target API, the output is either a structured message array (Chat Completion) or a raw string (Text Completion).

---

## Pipeline Overview

The pipeline transforms raw data into a structured format suitable for the target API. SillyTavern branches this logic based on the `main_api` selected by the user.

### API-Specific Assembly Flows

"Natural Language Space to Code Entity Space: Assembly Logic"
```mermaid
graph TB
    ["Generate() call"] -- "script.js" --> CheckAPI{"main_api check"}
    
    CheckAPI -->|"openai"| ChatFlow["Chat Completion Flow"]
    CheckAPI -->|"textgenerationwebui, koboldai, novelai"| TextFlow["Text Completion Flow"]
    
    subgraph ChatCompletionPipeline ["Chat Completion Pipeline (openai.js / PromptManager.js)"]
        SetupPM["setupChatCompletionPromptManager()"]
        CollectPrompts["PromptManager.preparePrompts()"]
        FormatMessages["setOpenAIMessages()"]
        PostProcess["postProcessPrompt()"]
        SendChat["sendOpenAIRequest()"]
        
        SetupPM --> CollectPrompts
        CollectPrompts --> FormatMessages
        FormatMessages --> PostProcess
        PostProcess --> SendChat
    end
    
    subgraph TextCompletionPipeline ["Text Completion Pipeline (textgen-settings.js)"]
        BuildString["Build Context String"]
        AssembleComponents["Assemble story string, examples, chat history"]
        ApplyInstructText["formatInstructModePrompt()"]
        SendText["Send to API Proxy"]
        
        BuildString --> AssembleComponents
        AssembleComponents --> ApplyInstructText
        ApplyInstructText --> SendText
    end
    
    ChatFlow --> SetupPM
    TextFlow --> BuildString
```
**Sources:** `public/scripts/openai.js` (logic flow), `public/scripts/PromptManager.js:432-440` (preparePrompts call site), `public/scripts/script.js:5` (main_api export)

---

## The PromptManager System

The `PromptManager` class is the central orchestrator for Chat Completion prompts. It manages a `PromptCollection` and handles the injection of prompts at specific depths within the chat history.

### Code Entity Space: Prompt and Collection

| Class | Role | Reference |
| :--- | :--- | :--- |
| `Prompt` | Data structure for a single prompt unit (role, content, identifier, position). | [public/scripts/PromptManager.js:80-196]() |
| `PromptCollection` | A list-like container that handles adding and overriding prompts. | [public/scripts/PromptManager.js:201-216]() |
| `PromptManager` | Orchestrates the UI, rendering, and prompt preparation for generation. | [public/scripts/PromptManager.js:1-100]() |

### Prompt Injection Logic

Prompts can be injected at different positions relative to the chat history. This is defined by the `INJECTION_POSITION` enum.

*   **RELATIVE (0):** Positioned relative to the end of the chat history (e.g., "Depth 4" means 4 messages from the bottom). [public/scripts/PromptManager.js:37-38]()
*   **ABSOLUTE (1):** Positioned at a fixed location in the prompt list, regardless of chat length. [public/scripts/PromptManager.js:39-40]()

**Sources:** [public/scripts/PromptManager.js:37-40](), [public/scripts/PromptManager.js:130-134]()

---

## Component Assembly

### 1. System Prompts and Story Strings
The system prompt defines the base behavior of the model. Users can select from presets or define character-specific prompts via the System Prompt block.
*   **System Prompt Selection:** Managed by `sysprompt.js`, allowing users to swap between presets like "Roleplay - Immersive" or "Writer - Creative". [public/scripts/sysprompt.js:15-40]()
*   **Instruct Mode Templates:** Instruct sequences (e.g., Llama 3, ChatML) wrap messages in specific tokens like `<|im_start|>user`. [default/content/presets/instruct/ChatML.json:1-6](), [default/content/presets/instruct/Llama 3 Instruct.json:1-6]()

### 2. Context Templates and Story String
The `Context Template` determines how character data (Description, Personality, Scenario) is structured before the chat history begins.
*   **Story String Assembly:** Templates define the order of character components. For example, Llama 3's template orders: `system`, `wiBefore`, `description`, `personality`, `scenario`, `wiAfter`, `persona`. [default/content/presets/context/Llama 3 Instruct.json:2]()
*   **Macro Substitution:** All prompt components are processed through `substituteParams` or `renderTemplateAsync` to replace placeholders like `{{char}}` and `{{user}}`. [public/scripts/PromptManager.js:5](), [public/scripts/PromptManager.js:11]()

### 3. Author's Note and CFG Scale
Extensions can inject additional context into the pipeline dynamically.
*   **Author's Note:** Injected at a specific depth and interval into the chat history. [public/scripts/authors-note.js:30-36]()
*   **CFG Scale (Negative Prompts):** Allows injection of negative and positive prompts to guide model generation using Classifier-Free Guidance. [public/scripts/cfg-scale.js:23-27]()

---

## Data Flow: From Settings to API Payload

The following diagram bridges the user-facing settings and the internal code entities that process them.

**Title: Settings to API Payload Flow**
```mermaid
graph TD
    subgraph "User Configuration (Natural Language Space)"
        U_SP["System Prompt Content"]
        U_OAI["OpenAI Settings / Presets"]
        U_AN["Author's Note Extension"]
    end

    subgraph "Internal Code Entities (Code Entity Space)"
        O_JS["openai.js: oai_settings"]
        S_JS["sysprompt.js: power_user.sysprompt"]
        P_JS["PromptManager.js: PromptCollection"]
        A_JS["authors-note.js: metadata_keys"]
        T_JS["templates.js: renderTemplateAsync()"]
    end

    subgraph "Final API Payload"
        Payload["JSON Array / Raw String"]
    end

    U_SP --> S_JS
    U_OAI --> O_JS
    U_AN --> A_JS

    S_JS --> P_JS
    O_JS --> P_JS
    A_JS --> P_JS
    T_JS --> P_JS
    
    P_JS -- "preparePrompts()" --> Payload
```
**Sources:** [public/scripts/PromptManager.js:182-196](), [public/scripts/sysprompt.js:156-184](), [public/scripts/authors-note.js:30-36](), [public/scripts/openai.js:7-8]()

---

## Implementation Details

### Prompt Migration and Defaults
SillyTavern maintains backward compatibility for prompts through migration functions that move legacy settings into the `PromptManager` structure.
*   **Migration:** `registerPromptManagerMigration` handles moving `main_prompt`, `nsfw_prompt`, and `jailbreak_prompt` from legacy settings into the modern `prompts` array. [public/scripts/PromptManager.js:45-75]()
*   **System Prompt Migration:** `migrateSystemPromptFromInstructMode` moves legacy system prompts out of Instruct Mode presets into the dedicated System Prompt manager. [public/scripts/sysprompt.js:23-44]()

### Context Budgeting
The pipeline must respect the model's context limit.
*   **Tokenization:** Components are tokenized to ensure the total length does not exceed the user-defined limit. [public/scripts/PromptManager.js:7]()
*   **Injection Depth:** The `injection_depth` property determines where a prompt is inserted into the chat message array, allowing "floating" prompts like Author's Notes to remain visible even as chat history is pruned. [public/scripts/PromptManager.js:133](), [public/scripts/authors-note.js:149-160]()

**Sources:** [public/scripts/PromptManager.js:11-13](), [public/scripts/sysprompt.js:156-161](), [public/scripts/authors-note.js:26-36]()

---

## Summary Table: Prompt Components

| Component | Code Source | Injection Type | Purpose |
| :--- | :--- | :--- | :--- |
| **System Prompt** | `sysprompt.js` | Absolute (Top) | Global instructions for model behavior. |
| **Story String** | `Context Template` | Absolute (Top) | Formats Character Description/Personality/Scenario. |
| **Author's Note** | `authors-note.js` | Relative (Depth) | In-context reminders or style instructions. |
| **World Info** | `WorldInfoBuffer` | Dynamic | Lorebook entries triggered by keywords. |
| **Negative Prompt** | `cfg-scale.js` | Dynamic | Used for CFG Scale guidance (if supported). |

**Sources:** [public/scripts/sysprompt.js:15-16](), [default/content/presets/context/Llama 3 Instruct.json:2](), [public/scripts/authors-note.js:30-36](), [public/scripts/cfg-scale.js:23-27]()

---

# Page: Tokenization and Token Management

# Tokenization and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [default/content/Default_Comfy_Workflow.json](default/content/Default_Comfy_Workflow.json)
- [public/scripts/extensions/attachments/manage-button.html](public/scripts/extensions/attachments/manage-button.html)
- [public/scripts/extensions/attachments/notepad.html](public/scripts/extensions/attachments/notepad.html)
- [public/scripts/extensions/caption/style.css](public/scripts/extensions/caption/style.css)
- [public/scripts/extensions/stable-diffusion/comfyWorkflowEditor.html](public/scripts/extensions/stable-diffusion/comfyWorkflowEditor.html)
- [public/scripts/extensions/stable-diffusion/style.css](public/scripts/extensions/stable-diffusion/style.css)
- [public/scripts/extensions/token-counter/index.js](public/scripts/extensions/token-counter/index.js)
- [public/scripts/extensions/token-counter/style.css](public/scripts/extensions/token-counter/style.css)
- [public/scripts/extensions/translate/style.css](public/scripts/extensions/translate/style.css)
- [public/scripts/extensions/tts/alltalk.js](public/scripts/extensions/tts/alltalk.js)
- [public/scripts/extensions/tts/style.css](public/scripts/extensions/tts/style.css)
- [public/scripts/kai-settings.js](public/scripts/kai-settings.js)
- [public/scripts/nai-settings.js](public/scripts/nai-settings.js)
- [public/scripts/preset-manager.js](public/scripts/preset-manager.js)
- [public/scripts/templates/itemizationChat.html](public/scripts/templates/itemizationChat.html)
- [public/scripts/templates/itemizationText.html](public/scripts/templates/itemizationText.html)
- [public/scripts/templates/themeDelete.html](public/scripts/templates/themeDelete.html)
- [public/scripts/templates/wandButton.html](public/scripts/templates/wandButton.html)
- [public/scripts/textgen-models.js](public/scripts/textgen-models.js)
- [public/scripts/textgen-settings.js](public/scripts/textgen-settings.js)
- [public/scripts/tokenizers.js](public/scripts/tokenizers.js)
- [src/endpoints/backends/text-completions.js](src/endpoints/backends/text-completions.js)
- [src/endpoints/tokenizers.js](src/endpoints/tokenizers.js)

</details>



## Purpose and Scope

The Tokenization and Token Management system converts natural language text into numerical tokens and manages context budgets across SillyTavern's AI integrations. This system provides three core functions:

1.  **Token Counting**: Determining the token count of text strings for context budget calculations. [public/scripts/tokenizers.js:162-169]()
2.  **Token Encoding/Decoding**: Converting between text and token IDs for logit bias, banned tokens, and specific API-level controls. [public/scripts/tokenizers.js:40-56]()
3.  **Context Budget Management**: Tracking and enforcing token limits during prompt assembly and generation. [public/scripts/openai.js:125-137]()

The system supports local tokenizers (client-side and server-side SentencePiece, Tiktoken, and Web Tokenizers) and remote tokenizers (querying the AI backend's native tokenization endpoint). [public/scripts/tokenizers.js:16-38]()

**Sources:** [public/scripts/tokenizers.js:1-169](), [public/scripts/openai.js:125-137]()

## Architecture Overview

SillyTavern's tokenization system operates across a client-server boundary to ensure performance and compatibility.

**Tokenization Data Flow**

```mermaid
graph TD
    subgraph "Client Space (public/scripts/tokenizers.js)"
        UI["UI Components (Token Counter, etc.)"]
        GTC["getTokenCountAsync()"]
        TC["tokenCache (localforage)"]
        GSH["getStringHash()"]
        BT["getTokenizerBestMatch()"]
    end

    subgraph "Server Space (src/endpoints/tokenizers.js)"
        Router["Express Router (/api/tokenizers/*)"]
        SPT["SentencePieceTokenizer"]
        WT["WebTokenizer"]
        TT["Tiktoken (tiktoken)"]
        Cache["_cache/ (Model Files)"]
    end

    subgraph "External Space"
        HF["HuggingFace / Remote URLs"]
        API["Remote AI API (Ooba/Kobold)"]
    end

    UI --> GTC
    GTC --> GSH
    GSH --> TC
    TC -- "Miss" --> BT
    BT --> Router
    Router --> SPT
    Router --> WT
    Router --> TT
    Router --> API
    SPT -- "Download if missing" --> HF
    HF --> Cache
    Cache --> SPT
```
**Sources:** [public/scripts/tokenizers.js:155-196](), [public/scripts/tokenizers.js:496-543](), [src/endpoints/tokenizers.js:80-152]()

## Tokenizer Types

SillyTavern supports a wide array of tokenizers via the `tokenizers` enum. [public/scripts/tokenizers.js:16-38]()

| Tokenizer ID | Key Name | Implementation Type | Supported Models |
| :--- | :--- | :--- | :--- |
| `1` | `GPT2` | Tiktoken | Legacy GPT models |
| `2` | `OPENAI` | Tiktoken | GPT-3.5, GPT-4, GPT-4o |
| `3` | `LLAMA` | SentencePiece | Llama, Llama 2 |
| `11` | `CLAUDE` | Web Tokenizer | Anthropic Claude family |
| `12` | `LLAMA3` | Web Tokenizer | Llama 3, Llama 3.1 |
| `13` | `GEMMA` | SentencePiece | Google Gemma |
| `15` | `QWEN2` | Web Tokenizer | Qwen 2 |
| `16` | `COMMAND_R` | Web Tokenizer | Cohere Command R |
| `17` | `NEMO` | Web Tokenizer | Mistral NeMo |
| `18` | `DEEPSEEK` | Web Tokenizer | DeepSeek-V2/V3 |
| `99` | `BEST_MATCH` | Logic-based | Automatic selection |

**Sources:** [public/scripts/tokenizers.js:16-38](), [public/scripts/tokenizers.js:65-154]()

### Best Match Algorithm

The `getTokenizerBestMatch()` function dynamically selects the most appropriate tokenizer based on the active `main_api` and model string. [public/scripts/tokenizers.js:282-362]()

**Natural Language to Code Entity Space: Tokenizer Selection**

```mermaid
flowchart TD
    A["User selects AI Model"] --> B["main_api check"]
    B -- "novelai" --> C{"nai_settings.model_novel"}
    C -- "clio-v1" --> D["tokenizers.NERD"]
    C -- "kayra-v1" --> E["tokenizers.NERD2"]
    C -- "llama-3-erato-v1" --> F["tokenizers.LLAMA3"]
    
    B -- "openai" --> G["tokenizers.OPENAI"]
    
    B -- "koboldcpp" --> H{"Online Status?"}
    H -- "Online" --> I["tokenizers.API_KOBOLD"]
    
    B -- "textgenerationwebui" --> J{"API Endpoint Check"}
    J -- "Remote Encode" --> K["tokenizers.API_TEXTGENERATIONWEBUI"]
```
**Sources:** [public/scripts/tokenizers.js:282-362](), [public/scripts/tokenizers.js:150-154]()

## Token Counting and Caching

### Counting Logic
1.  **`guesstimate(str)`**: A fallback method that calculates `Math.ceil(byteLength / 3.35)`. [public/scripts/tokenizers.js:162-169]()
2.  **`getTokenCount(str, padding)`**: Synchronous check against the `tokenCache`. [public/scripts/tokenizers.js:440-487]()
3.  **`getTokenCountAsync(str, padding)`**: The primary entry point. If the string is not in cache, it triggers a server-side or remote API call. [public/scripts/tokenizers.js:496-543]()

### Token Cache Implementation
The `tokenCache` is an object persisted to the browser's indexedDB via `localforage`. [public/scripts/tokenizers.js:157-159]()

*   **Key Generation**: Keys are generated using `getStringHash(str)` combined with the tokenizer ID and padding. [public/scripts/tokenizers.js:470-486]()
*   **Persistence**: `saveTokenCache()` is called to write the in-memory `tokenCache` back to `localforage`. [public/scripts/tokenizers.js:181-188]()

**Sources:** [public/scripts/tokenizers.js:157-543]()

## Backend Implementation

### Server-Side Tokenizers
The backend in `src/endpoints/tokenizers.js` instantiates specialized classes to handle different model formats:

*   **`SentencePieceTokenizer`**: Uses `@agnai/sentencepiece-js` for `.model` files. [src/endpoints/tokenizers.js:157-201]()
*   **`WebTokenizer`**: Uses `@agnai/web-tokenizers` for JSON-based BPE tokenizers. [src/endpoints/tokenizers.js:206-251]()
*   **Tiktoken**: Uses the `tiktoken` WASM library for OpenAI encodings like `cl100k_base`. [src/endpoints/tokenizers.js:520-529]()

### Model Management
If `enableDownloadableTokenizers` is true, the server can fetch tokenizer files from remote URLs. [src/endpoints/tokenizers.js:61-152]()

1.  **Extraction**: Extracts filename from URL. [src/endpoints/tokenizers.js:92-96]()
2.  **Decompression**: Automatically handles `.gz` files using `zlib`. [src/endpoints/tokenizers.js:114-120]()
3.  **Storage**: Saves models in `globalThis.DATA_ROOT/_cache`. [src/endpoints/tokenizers.js:98-101]()

**Sources:** [src/endpoints/tokenizers.js:1-251]()

## Context Budget Management

Token management involves tracking the `max_context` and reserving space for response generation. OpenAI-compatible providers use defined constants for various model context windows. [public/scripts/openai.js:125-137]()

### Token Counter Extension
The `token-counter` extension provides a UI for manual tokenization testing and visualization of tokenized "chunks". [public/scripts/extensions/token-counter/index.js:12-43]()

**Token Counter Data flow**

```mermaid
graph LR
    Input["Textarea Input"] --> Debounce["debounce(relaxed)"]
    Debounce --> API["main_api check"]
    API -- "openai" --> GT["getTextTokens(tokenizers.OPENAI)"]
    API -- "other" --> GT2["getTextTokens(tokenizerId)"]
    GT --> Draw["drawChunks()"]
    GT2 --> Draw
    Draw --> UI["Colored <code> blocks"]
```
**Sources:** [public/scripts/extensions/token-counter/index.js:17-40](), [public/scripts/extensions/token-counter/index.js:50-86]()

## Logit Bias and Banned Tokens

Logit bias and banned tokens require converting text strings into their specific token ID representations for the active model.

*   **Encoding**: `getTextTokens()` is used to convert strings into token IDs. [public/scripts/tokenizers.js:564-585]()
*   **Bias Processing**: Bias presets map text tokens to specific numerical values (positive for encouragement, negative for suppression). [public/scripts/openai.js:115-123]()

**Sources:** [public/scripts/tokenizers.js:564-585](), [public/scripts/openai.js:115-123]()

---

# Page: Tool Calling and Function Execution

# Tool Calling and Function Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/extensions-panel.css](public/css/extensions-panel.css)
- [public/index.html](public/index.html)
- [public/scripts/extensions.js](public/scripts/extensions.js)
- [public/scripts/extensions/assets/index.js](public/scripts/extensions/assets/index.js)
- [public/scripts/extensions/assets/installation.html](public/scripts/extensions/assets/installation.html)
- [public/scripts/extensions/assets/style.css](public/scripts/extensions/assets/style.css)
- [public/scripts/extensions/assets/window.html](public/scripts/extensions/assets/window.html)
- [public/scripts/extensions/caption/settings.html](public/scripts/extensions/caption/settings.html)
- [public/scripts/openai.js](public/scripts/openai.js)
- [public/scripts/st-context.js](public/scripts/st-context.js)
- [public/scripts/templates/thirdPartyExtensionWarning.html](public/scripts/templates/thirdPartyExtensionWarning.html)
- [public/scripts/tool-calling.js](public/scripts/tool-calling.js)
- [src/endpoints/backends/chat-completions.js](src/endpoints/backends/chat-completions.js)
- [src/endpoints/extensions.js](src/endpoints/extensions.js)
- [src/prompt-converters.js](src/prompt-converters.js)
- [tests/extensions-discover.test.js](tests/extensions-discover.test.js)

</details>



## Overview

Tool calling (also known as function calling) allows Large Language Models to invoke external functions during chat generation. When enabled, the model can request execution of predefined tools by name with specific parameters, receive the results, and incorporate them into its response. This enables capabilities such as web search, image generation, data retrieval, and custom workflow automation.

This document covers:
- The `ToolManager` singleton that registers and manages tools.
- Tool definition schemas and registration API.
- Execution flow from model request to result injection.
- API-specific tool calling implementations (OpenAI, Claude, Google, etc.).
- Integration with the chat generation pipeline and stealth tool execution.

**Sources:** [public/scripts/tool-calling.js:15-44](), [public/scripts/openai.js:81-81]()

## Architecture Overview

The tool calling system bridges the gap between the LLM's natural language generation and the application's executable code.

### Natural Language to Code Entity Space

This diagram maps how model-generated JSON requests are routed to internal JavaScript functions managed by the `ToolManager`.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        Response["Model Response JSON<br/>(tool_calls)"]
    end

    subgraph "Code Entity Space (SillyTavern)"
        TM["ToolManager<br/>(public/scripts/tool-calling.js)"]
        TDef["ToolDefinition<br/>(class)"]
        Action["Action Function<br/>(JavaScript callback)"]
        
        subgraph "Example Tools"
            SD["Stable Diffusion<br/>generate_image"]
            Caption["Captioning<br/>get_caption"]
        end
    end

    Response -->|"invokeFunctionTools()"| TM
    TM -->|"#definitions Map"| TDef
    TDef -->|"#action"| Action
    Action -.-> SD
    Action -.-> Caption
```

**Sources:** [public/scripts/tool-calling.js:114-183](), [public/scripts/tool-calling.js:879-940]()

## Tool Manager Singleton

The `ToolManager` class is a singleton that manages all registered tools. It provides the central API for tool registration, retrieval, and execution. It is exposed to extensions via the `getContext()` API.

### Key Methods and Classes

| Entity | Role | File Reference |
|--------|------|----------------|
| `ToolManager` | Singleton managing tool lifecycle and execution loop. | [public/scripts/tool-calling.js:231-1175]() |
| `ToolDefinition` | Wrapper for tool metadata, schema, and execution logic. | [public/scripts/tool-calling.js:114-229]() |
| `registerFunctionTool` | Registers a tool for use by the AI. | [public/scripts/tool-calling.js:733-754]() |
| `invokeFunctionTools` | Parses tool calls from an AI response and executes them. | [public/scripts/tool-calling.js:879-940]() |
| `isToolCallingSupported` | Validates if the current provider supports tools. | [public/scripts/tool-calling.js:231-299]() |

**Sources:** [public/scripts/tool-calling.js:114-1175]()

## Tool Registration

Tools are registered via the `registerFunctionTool()` method. Each tool requires a unique name, description, JSON parameter schema, and an asynchronous action function.

### ToolRegistration Interface

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Unique identifier used by the LLM to call the tool. |
| `displayName` | `string` | Human-readable name shown in the UI/Toasts. |
| `description` | `string` | Instructions for the LLM on when/how to use the tool. |
| `parameters` | `object` | JSON Schema defining expected arguments. |
| `action` | `function` | Async function executed with parsed arguments. |
| `stealth` | `boolean` | If true, results are hidden from chat and no follow-up occurs. |

**Sources:** [public/scripts/tool-calling.js:35-44](), [public/scripts/tool-calling.js:175-184]()

## Tool Execution Loop

When a model returns a `tool_calls` array, SillyTavern enters an execution loop.

```mermaid
sequenceDiagram
    participant LLM as AI Model
    participant TM as ToolManager
    participant UI as Chat UI
    participant Script as script.js
    
    LLM->>TM: tool_calls: [{id, function: {name, arguments}}]
    TM->>TM: invokeFunctionTools()
    
    loop For each tool call
        TM->>TM: executeTool(toolCall)
        TM->>TM: Find ToolDefinition by name
        TM->>TM: Parse JSON arguments
        TM->>TM: Await #action(args)
        TM-->>TM: Return result string
    end
    
    TM->>Script: saveChatConditional()
    TM->>UI: Update Message Block (Toasts/Inline)
    
    alt is NOT Stealth
        TM->>Script: Trigger follow-up generation
        Script->>LLM: Send prompt + tool results
    else is Stealth
        TM->>TM: End loop (No follow-up)
    end
```

**Sources:** [public/scripts/tool-calling.js:879-940](), [public/scripts/tool-calling.js:942-1004](), [public/scripts/tool-calling.js:1006-1026]()

## Stealth Tools

Stealth tools allow extensions to perform background operations without cluttering the chat history or forcing the AI into a "chain of thought" loop.

1. **Execution**: The `action` function runs normally.
2. **Persistence**: The result is stored in the message's `extra.tool_invocations` metadata [public/scripts/tool-calling.js:918-925]().
3. **Suppression**: The `invokeFunctionTools` method identifies stealth calls and prevents follow-up generation by returning the list of stealth calls to the caller [public/scripts/tool-calling.js:936-938]().

**Sources:** [public/scripts/tool-calling.js:43](), [public/scripts/tool-calling.js:1006-1026]()

## Provider Support and Data Flow

Tool calling availability is checked via `isToolCallingSupported()`. It currently validates against the `main_api` and `chat_completion_source`.

### Supported Sources
- **OpenAI**: Native support [public/scripts/tool-calling.js:241]().
- **Claude (Anthropic)**: Supported via `chat_completion_sources.CLAUDE` [public/scripts/tool-calling.js:242]().
- **Google (Gemini)**: Supported via `MAKERSUITE` and `VERTEXAI` [public/scripts/tool-calling.js:243-244]().
- **Mistral/Groq/Cohere**: Supported via their respective adapters [public/scripts/tool-calling.js:246-249]().

### Data Transformation
Tools are stored internally in a generic format but converted to OpenAI-compatible function definitions using `toFunctionOpenAI()` for API transmission [public/scripts/tool-calling.js:188-202]().

**Sources:** [public/scripts/tool-calling.js:231-299](), [public/scripts/tool-calling.js:188-202]()

## Integration with reasoning.js

The tool calling system integrates with the reasoning display system to handle "thought signatures" and reasoning content that may precede or accompany tool calls.

- `extractReasoningFromData`: Extracts model-specific "thinking" blocks (e.g., DeepSeek's `reasoning_content`, Claude's `thinking` type, or Ollama's `thinking`) before processing tool calls [src/prompt-converters.js:54-56]().
- `extractReasoningSignatureFromData`: For Gemini models (via MakerSuite, VertexAI, or OpenRouter), extracts encrypted signatures used to maintain reasoning context across multi-turn tool interactions [src/prompt-converters.js:34-35]().

**Sources:** [src/prompt-converters.js:54-56](), [src/prompt-converters.js:34-35]()

## Tool Calling Prompt Processing

When assembling prompts for models that support tools, the system handles specialized message merging logic.

### Prompt Conversion Types
The system uses `PROMPT_PROCESSING_TYPE` (often referenced in provider settings) to determine how to handle messages when tools are present:
- **Merge Logic**: Merges consecutive messages of the same role while preserving tool call structures.
- **Role Alternation**: Applies strict role alternation rules required by certain APIs while allowing tool calls.

```mermaid
graph LR
    subgraph "Prompt Pipeline"
        PM["PromptManager"]
        PC["postProcessPrompt<br/>(src/prompt-converters.js)"]
        API["API Adapter"]
    end

    PM -->|"Array of Messages"| PC
    PC -->|"Merged/Formatted Messages"| API
    API -->|"Final Payload"| LLM["LLM Backend"]
```

**Sources:** [public/scripts/openai.js:40-44](), [src/prompt-converters.js:15-26]()

---

# Page: Streaming and Response Processing

# Streaming and Response Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/kai-settings.js](public/scripts/kai-settings.js)
- [public/scripts/nai-settings.js](public/scripts/nai-settings.js)
- [public/scripts/preset-manager.js](public/scripts/preset-manager.js)
- [public/scripts/sse-stream.js](public/scripts/sse-stream.js)
- [public/scripts/textgen-models.js](public/scripts/textgen-models.js)
- [public/scripts/textgen-settings.js](public/scripts/textgen-settings.js)
- [public/scripts/tokenizers.js](public/scripts/tokenizers.js)
- [src/endpoints/backends/text-completions.js](src/endpoints/backends/text-completions.js)
- [src/endpoints/tokenizers.js](src/endpoints/tokenizers.js)

</details>



## Purpose and Scope

This document explains how SillyTavern handles streaming responses from AI providers and processes them for display. It covers the Server-Sent Events (SSE) infrastructure, response parsing via `getEventSourceStream`, and the logic for smooth streaming animations. It also details the extraction of specialized content such as model reasoning and tool calls.

---

## Streaming Architecture Overview

SillyTavern uses a client-server streaming architecture. The Node.js server proxies streaming responses from external AI providers (OpenAI, Anthropic, etc.) to the browser client. The client processes these chunks in real-time to update the UI.

### Data Flow: Generation to UI

The following diagram associates the natural language flow of a generation request with the specific code entities in both the "Natural Language Space" and "Code Entity Space".

```mermaid
sequenceDiagram
    participant UI as "UI (script.js)"
    participant OAI as "openai.js (sendOpenAIRequest)"
    participant SSE as "sse-stream.js (getEventSourceStream)"
    participant Srv as "chat-completions.js (POST /api/chat-completions)"
    participant API as "External AI Provider API"
    
    UI->>OAI: "Generate Request"
    OAI->>SSE: "Initialize Stream"
    SSE->>Srv: "fetch() with stream: true"
    Srv->>API: "Forward Request"
    
    loop "Streaming Chunks"
        API-->>Srv: "Raw SSE Data"
        Srv-->>SSE: "Proxied Chunk"
        SSE->>SSE: "parseStreamData()"
        SSE->>OAI: "onProgress(decodedData)"
        OAI->>UI: "updateMessageBlock(text)"
    end
    
    API-->>Srv: "[DONE] Signal"
    Srv-->>SSE: "Close Stream"
    SSE->>OAI: "onDone()"
    OAI->>UI: "Finalize Message"
```
**Sources:** [public/scripts/openai.js:92-92](), [public/scripts/sse-stream.js:1-50](), [src/endpoints/backends/chat-completions.js:213-230](), [public/index.html:1-100]()

---

## Server-Sent Events Infrastructure

### Client-Side Stream Handling

SillyTavern does not use the standard browser `EventSource` API because it lacks support for POST bodies and custom headers. Instead, it implements a custom stream reader.

**Key Classes:**
- **`EventSourceStream`**: A class that processes a binary `ReadableStream` (from `fetch`) and transforms it into a stream of `MessageEvent` objects, adhering to the Server-Sent Events specification. It handles event separation, field parsing (event, data, id), and buffering [public/scripts/sse-stream.js:10-80]().
- **`SmoothEventSourceStream`**: (Not explicitly shown in provided code, but implied by `parseStreamData` and `getDelay`) This class would extend `EventSourceStream` or wrap its functionality to introduce character-by-character processing with delays for a "typing" effect.

**Key Functions:**
- **`getEventSourceStream`**: The main entry point that wraps a `fetch` request. It returns an object with `onProgress`, `onDone`, and `onError` callbacks [public/scripts/sse-stream.js:25-50]().
- **`parseStreamData`**: An asynchronous generator function that takes a JSON object (representing a chunk from the AI provider) and yields individual characters or tokens, along with associated metadata (e.g., `reasoning` flag). It contains provider-specific logic for parsing `delta` objects from Cohere, Claude, and Google VertexAI/AI Studio [public/scripts/sse-stream.js:112-169]().

**Sources:** [public/scripts/sse-stream.js:10-80](), [public/scripts/sse-stream.js:112-169](), [public/scripts/openai.js:48-48](), [public/scripts/textgen-settings.js:25-25]()

### Server-Side Proxying and Parsing

The backend acts as a transparent proxy for most providers but includes specialized parsers for non-standard streams like Ollama.

| Provider / Backend | Endpoint File | Logic |
| :--- | :--- | :--- |
| **Chat Completions** | `src/endpoints/backends/chat-completions.js` | Uses `forwardFetchResponse` to pipe raw SSE data [src/endpoints/backends/chat-completions.js:25-25](). |
| **Text Completions** | `src/endpoints/backends/text-completions.js` | Proxies V1-compatible textgen APIs [src/endpoints/backends/text-completions.js:100-132](). |
| **Ollama** | `src/endpoints/backends/text-completions.js` | `parseOllamaStream` specifically handles Ollama's non-standard JSON stream format, extracting `response` and `thinking` fields and re-wrapping them into SSE-compatible chunks [src/endpoints/backends/text-completions.js:29-72](). |
| **Claude Adaptive Thinking** | `src/endpoints/backends/chat-completions.js` | Controlled via `enableAdaptiveThinking` configuration [src/endpoints/backends/chat-completions.js:107-107](). |

**Sources:** [src/endpoints/backends/chat-completions.js:213-240](), [src/endpoints/backends/text-completions.js:29-72](), [src/endpoints/backends/chat-completions.js:107-107]()

---

## Response Processing Logic

### Reasoning and Thought Extraction

Modern models (like DeepSeek-R1 or Claude 3.7) return "reasoning" or "thinking" blocks. SillyTavern extracts these using specialized logic to display them in a distinct UI container.

```mermaid
graph TD
    Chunk["Raw JSON Chunk from AI Provider"]
    ParseStreamData["sse-stream.js (parseStreamData)"]
    ReasoningFlag{"Is this a reasoning chunk?"}
    UIUpdate["UI (updateMessageBlock)"]
    ReasoningDisplay["Reasoning UI Element"]
    MessageDisplay["Main Message UI Element"]

    Chunk --> ParseStreamData
    ParseStreamData --> ReasoningFlag
    ReasoningFlag -- "Yes (reasoning: true)" --> ReasoningDisplay
    ReasoningFlag -- "No (reasoning: false)" --> MessageDisplay
    ReasoningDisplay --> UIUpdate
    MessageDisplay --> UIUpdate

    subgraph "Provider-Specific Reasoning Fields"
        DS["DeepSeek: reasoning_content"]
        OR["OpenRouter: reasoning"]
        C["Claude: delta.thinking"]
        OLL["Ollama: thinking field (via parseOllamaStream)"]
    end

    ParseStreamData --> DS
    ParseStreamData --> OR
    ParseStreamData --> C
    OLL --> ParseStreamData
```

**Implementation Details:**
- **DeepSeek/XAI**: Specifically looks for `reasoning_content` in the message object [src/endpoints/backends/chat-completions.js:82-83]().
- **Claude Adaptive Thinking**: Controlled by `claude.enableAdaptiveThinking` config [src/endpoints/backends/chat-completions.js:107-107](). The `parseStreamData` function explicitly checks for `json.delta.thinking` to identify reasoning chunks [public/scripts/sse-stream.js:138-149]().
- **OpenRouter**: Handles specific signatures and media embedding via `addOpenRouterSignatures` and `embedOpenRouterMedia` [src/endpoints/backends/chat-completions.js:51-54]().
- **Ollama**: The `parseOllamaStream` function on the server-side extracts the `thinking` field from Ollama's non-standard JSON and includes it in the chunk sent to the client [src/endpoints/backends/text-completions.js:47-47]().
- **Reasoning in Tools**: `addReasoningContentToToolCalls` ensures thinking blocks are preserved even when the model switches to tool output [src/endpoints/backends/chat-completions.js:52-52]().

**Sources:** [src/endpoints/backends/chat-completions.js:107-107](), [public/scripts/openai.js:175-202](), [src/endpoints/backends/chat-completions.js:51-54](), [public/scripts/sse-stream.js:138-149](), [src/endpoints/backends/text-completions.js:47-47]()

### Tool Call and Function Processing

When a model triggers a tool call, the client must accumulate streamed arguments before execution.

- **ToolManager**: Manages registration and invocation [public/scripts/openai.js:80-80]().
- **JSON Schema Support**: `setJsonObjectFormat` handles JSON schema injection for models supporting `json_object` format [src/endpoints/backends/chat-completions.js:197-206]().
- **Assistant Prefix**: `addAssistantPrefix` adds prefill text to guide the model's response start [src/prompt-converters.js:67-76]().

**Sources:** [public/scripts/openai.js:80-80](), [src/endpoints/backends/chat-completions.js:197-206](), [src/prompt-converters.js:67-76]()

---

## Smooth Streaming and UI Updates

Smooth streaming provides a character-by-character "typing" effect, controlled by `power_user` settings.

```mermaid
graph TD
    StreamChunk["Incoming Stream Chunk (from parseStreamData)"]
    GetDelay["sse-stream.js (getDelay)"]
    SmoothStreamingEnabled{"power_user.smooth_streaming_speed > 0?"}
    DelayChar["Delay based on character and speed"]
    AppendToUI["Append character to UI"]

    StreamChunk --> SmoothStreamingEnabled
    SmoothStreamingEnabled -- "Yes" --> GetDelay
    GetDelay --> DelayChar
    DelayChar --> AppendToUI
    SmoothStreamingEnabled -- "No" --> AppendToUI

    subgraph "Delay Calculation"
        SpeedFactor["100 - power_user.smooth_streaming_speed"]
        DefaultDelay["speedFactor * 0.4 ms"]
        PunctuationDelay["DefaultDelay * 25 ms"]
        CharType{"Is character punctuation?"}
        
        GetDelay --> SpeedFactor
        SpeedFactor --> DefaultDelay
        DefaultDelay --> PunctuationDelay
        PunctuationDelay --> CharType
        CharType -- "Yes (',', '\n', '.', '!', '?')" --> DelayChar
        CharType -- "No" --> DelayChar
    end
```
**Sources:** [public/scripts/sse-stream.js:88-105]()

### Configuration Parameters

| Setting | Description | Code Reference |
| :--- | :--- | :--- |
| `streaming` | Enables/disables the streaming mode in generation. | [public/scripts/textgen-settings.js:190-190]() |
| `include_reasoning` | Determines if reasoning should be included in the processed stream. | [public/scripts/textgen-settings.js:189-189]() |
| `streaming_novel` | Toggle for NovelAI specific streaming. | [public/scripts/nai-settings.js:55-55]() |
| `streaming_kobold` | Toggle for KoboldAI specific streaming. | [public/scripts/kai-settings.js:39-39]() |
| `send_on_enter` | Logic to determine if message should send on Enter key. | [public/scripts/RossAscends-mods.js:149-162]() |
| `smooth_streaming_speed` | User-configurable speed factor for smooth streaming. Higher values mean slower typing. | [public/scripts/sse-stream.js:93-93]() |

**Sources:** [public/scripts/textgen-settings.js:189-190](), [public/scripts/nai-settings.js:55-55](), [public/scripts/kai-settings.js:39-39](), [public/scripts/RossAscends-mods.js:149-162](), [public/scripts/sse-stream.js:93-93]()

---

## Error Handling and Interruption

Streaming connections are managed via `AbortController` and specialized backend abort routes.

- **Client-Side Abort**: `AbortReason.js` defines standard reasons for stopping a stream [public/scripts/textgen-settings.js:28-28]().
- **OpenAI Status Check**: `abortStatusCheck` is used to cancel pending status pings during generation [public/scripts/openai.js:9-10]().
- **KoboldCPP Abort**: The `abortKoboldCppRequest` function sends a POST request to `/api/extra/abort` on the KoboldCPP server to stop an ongoing generation [src/endpoints/backends/text-completions.js:80-97]().
- **Token Cache Management**: `saveTokenCache` and `resetTokenCache` manage the persistence of tokenization results to avoid redundant processing [public/scripts/tokenizers.js:181-199]().

**Sources:** [public/scripts/textgen-settings.js:28-28](), [public/scripts/openai.js:9-10](), [src/endpoints/backends/text-completions.js:80-97](), [public/scripts/tokenizers.js:181-199]()

---

# Page: Preset and Sampler Management

# Preset and Sampler Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [default/content/presets/context/Alpaca.json](default/content/presets/context/Alpaca.json)
- [default/content/presets/context/Command R.json](default/content/presets/context/Command R.json)
- [default/content/presets/context/Gemma 2.json](default/content/presets/context/Gemma 2.json)
- [default/content/presets/context/Llama 3 Instruct.json](default/content/presets/context/Llama 3 Instruct.json)
- [default/content/presets/context/Llama 4 Instruct.json](default/content/presets/context/Llama 4 Instruct.json)
- [default/content/presets/context/Phi.json](default/content/presets/context/Phi.json)
- [default/content/presets/instruct/ChatML.json](default/content/presets/instruct/ChatML.json)
- [default/content/presets/instruct/Command R.json](default/content/presets/instruct/Command R.json)
- [default/content/presets/instruct/Gemma 2.json](default/content/presets/instruct/Gemma 2.json)
- [default/content/presets/instruct/Llama 3 Instruct.json](default/content/presets/instruct/Llama 3 Instruct.json)
- [default/content/presets/instruct/Llama 4 Instruct.json](default/content/presets/instruct/Llama 4 Instruct.json)
- [default/content/presets/instruct/Phi.json](default/content/presets/instruct/Phi.json)
- [default/content/presets/sysprompt/Actor.json](default/content/presets/sysprompt/Actor.json)
- [default/content/presets/sysprompt/Assistant - Expert.json](default/content/presets/sysprompt/Assistant - Expert.json)
- [default/content/presets/sysprompt/Assistant - Simple.json](default/content/presets/sysprompt/Assistant - Simple.json)
- [default/content/presets/sysprompt/Blank.json](default/content/presets/sysprompt/Blank.json)
- [default/content/presets/sysprompt/Chain of Thought.json](default/content/presets/sysprompt/Chain of Thought.json)
- [default/content/presets/sysprompt/Roleplay - Detailed.json](default/content/presets/sysprompt/Roleplay - Detailed.json)
- [default/content/presets/sysprompt/Roleplay - Immersive.json](default/content/presets/sysprompt/Roleplay - Immersive.json)
- [default/content/presets/sysprompt/Roleplay - Simple.json](default/content/presets/sysprompt/Roleplay - Simple.json)
- [default/content/presets/sysprompt/Text Adventure.json](default/content/presets/sysprompt/Text Adventure.json)
- [default/content/presets/sysprompt/Writer - Creative.json](default/content/presets/sysprompt/Writer - Creative.json)
- [default/content/presets/sysprompt/Writer - Realistic.json](default/content/presets/sysprompt/Writer - Realistic.json)
- [default/content/presets/textgen/Default.json](default/content/presets/textgen/Default.json)
- [default/content/presets/textgen/Deterministic.json](default/content/presets/textgen/Deterministic.json)
- [default/content/presets/textgen/Neutral.json](default/content/presets/textgen/Neutral.json)
- [default/content/presets/textgen/Universal-Creative.json](default/content/presets/textgen/Universal-Creative.json)
- [default/content/presets/textgen/Universal-Light.json](default/content/presets/textgen/Universal-Light.json)
- [default/content/presets/textgen/Universal-Super-Creative.json](default/content/presets/textgen/Universal-Super-Creative.json)
- [public/scripts/kai-settings.js](public/scripts/kai-settings.js)
- [public/scripts/nai-settings.js](public/scripts/nai-settings.js)
- [public/scripts/preset-manager.js](public/scripts/preset-manager.js)
- [public/scripts/samplerSelect.js](public/scripts/samplerSelect.js)
- [public/scripts/templates/samplerSelector.html](public/scripts/templates/samplerSelector.html)
- [public/scripts/textgen-models.js](public/scripts/textgen-models.js)
- [public/scripts/textgen-settings.js](public/scripts/textgen-settings.js)
- [public/scripts/tokenizers.js](public/scripts/tokenizers.js)
- [src/endpoints/backends/text-completions.js](src/endpoints/backends/text-completions.js)
- [src/endpoints/tokenizers.js](src/endpoints/tokenizers.js)

</details>



This document covers the preset and sampler management system in SillyTavern. Presets store collections of generation parameters (samplers) that control how language models generate text. The system supports multiple API backends, each with their own sampler configurations, and provides unified management through the `PresetManager` class.

For information about prompt construction and injection, see [Prompt Assembly Pipeline](3.3). For context-specific settings, see [Chat Completion System](3.1).

---

## Overview

The preset system manages collections of sampler parameters that control text generation behavior. Each preset contains settings like temperature, repetition penalty, top-p, and other parameters that influence the randomness and creativity of model outputs.

### Preset Types

SillyTavern supports multiple preset categories, managed via specialized data structures:

| Preset Type | Storage Reference | API Scope |
|-------------|-----------------|-----------|
| **Text Completion** | `textgenerationwebui_presets` | Text Generation backends (Ooba, vLLM, etc.) [public/scripts/textgen-settings.js:40]() |
| **KoboldAI** | `koboldai_settings` | KoboldAI, KoboldCpp, Horde [public/scripts/kai-settings.js:25]() |
| **NovelAI** | `novelai_settings` | NovelAI [public/scripts/nai-settings.js:33]() |
| **OpenAI** | `openai_settings` | Chat Completion APIs (OpenAI, Anthropic, etc.) [public/scripts/preset-manager.js:26]() |
| **Context Template** | `context_presets` | Context formatting logic across all APIs [public/scripts/power-user.js:28]() |
| **Instruct Template** | `instruct_presets` | Instruct mode sequences (ChatML, Llama 3, etc.) [public/scripts/instruct-mode.js:23]() |
| **System Prompt** | `system_prompts` | Global and character-specific system instructions [public/scripts/sysprompt.js:35]() |
| **Reasoning Template** | `reasoning_templates` | Extraction and display logic for "thinking" blocks [public/scripts/reasoning.js:29]() |

**Sources:** [public/scripts/preset-manager.js:4-41](), [public/scripts/textgen-settings.js:31-47](), [public/scripts/kai-settings.js:25-26](), [public/scripts/nai-settings.js:33-34]()

---

## Sampler Parameters

Samplers are algorithms that control how the model selects tokens during generation. Each parameter influences different aspects of the output.

### Code Entity Mapping: Sampler Configuration

The following diagram maps UI concepts to the internal state managed in `textgenerationwebui_settings`.

```mermaid
graph TB
    subgraph "textgenerationwebui_settings [public/scripts/textgen-settings.js]"
        temp["temp: 0.7"]
        topp["top_p: 0.5"]
        minp["min_p: 0.0"]
        topk["top_k: 40"]
        reppen["rep_pen: 1.2"]
        dry_m["dry_multiplier: 0.0"]
        xtc_p["xtc: 0.0"]
        miro["mirostat_mode: 0"]
    end
    
    subgraph "UI Labels (Natural Language)"
        label1["Temperature"]
        label2["Nucleus Sampling (Top P)"]
        label3["Minimum Probability (Min P)"]
        label4["Top K"]
        label5["Repetition Penalty"]
        label6["DRY (Don't Repeat Yourself)"]
        label7["XTC (Exclude Top Choices)"]
        label8["Mirostat"]
    end
    
    label1 --- temp
    label2 --- topp
    label3 --- minp
    label4 --- topk
    label5 --- reppen
    label6 --- dry_m
    label7 --- xtc_p
    label8 --- miro
```
**Sources:** [public/scripts/textgen-settings.js:145-237]()

### Parameter Definitions

| Parameter | Key in Code | Default | Description |
|-----------|-------------|---------|-------------|
| **Temperature** | `temp` | 0.7 | Higher = more random, Lower = more deterministic [public/scripts/textgen-settings.js:145]() |
| **Top P** | `top_p` | 0.5 | Nucleus sampling: cumulative probability threshold [public/scripts/textgen-settings.js:147]() |
| **Min P** | `min_p` | 0.0 | Minimum probability relative to max token probability [public/scripts/textgen-settings.js:154]() |
| **Top K** | `top_k` | 40 | Limits selection to K most likely tokens [public/scripts/textgen-settings.js:148]() |
| **Rep Pen** | `rep_pen` | 1.2 | Penalty for repeated tokens [public/scripts/textgen-settings.js:155]() |
| **DRY Multiplier**| `dry_multiplier`| 0.0 | DRY penalty strength [public/scripts/textgen-settings.js:177]() |
| **XTC Prob** | `xtc`| 0.0 | Exclude Top Choices probability [public/scripts/textgen-settings.js:98]() |

**Sources:** [public/scripts/textgen-settings.js:143-237](), [public/scripts/nai-settings.js:36-62](), [public/scripts/kai-settings.js:28-50]()

---

## Preset Manager System

The `PresetManager` class provides a unified interface for managing presets across all API types. It is initialized for specific APIs using the `data-preset-manager-for` attribute in the HTML [public/scripts/preset-manager.js:101-109]().

### PresetManager Architecture

```mermaid
graph TD
    A[UI Select Element] -- "data-preset-manager-for='apiId'" --> B{registerPresetManagers()}
    B --> C{PresetManager.constructor(select, apiId)}
    C --> D[PresetManager Instance]

    subgraph "PresetManager Instance"
        D -- "selectPreset(name)" --> E[Apply Preset Settings]
        D -- "savePreset(name, settings)" --> F[Save to Local Storage/Server]
        D -- "deletePreset(name)" --> G[Remove from Local Storage/Server]
        D -- "findPreset(name)" --> H[Search Presets (Fuse.js)]
        D -- "getPresetSettings(name)" --> I[Retrieve Settings]
    end

    E -- "setGenerationParamsFromPreset()" --> J[Update UI/Global Settings]
    F -- "POST /api/presets/save" --> K[Server-side Persistence]
    G -- "POST /api/presets/delete" --> L[Server-side Deletion]
    H -- "textgenerationwebui_presets" --> M[Preset Data]
    I -- "textgenerationwebui_presets" --> M
    
    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#afa,stroke:#333,stroke-width:2px
    style D fill:#add,stroke:#333,stroke-width:2px
    style E fill:#eef,stroke:#333,stroke-width:2px
    style F fill:#eef,stroke:#333,stroke-width:2px
    style G fill:#eef,stroke:#333,stroke-width:2px
    style H fill:#eef,stroke:#333,stroke-width:2px
    style I fill:#eef,stroke:#333,stroke-width:2px
    style J fill:#fcf,stroke:#333,stroke-width:2px
    style K fill:#fcc,stroke:#333,stroke-width:2px
    style L fill:#fcc,stroke:#333,stroke-width:2px
    style M fill:#ffe,stroke:#333,stroke-width:2px
```
**Sources:** [public/scripts/preset-manager.js:111-115](), [public/scripts/preset-manager.js:127-129](), [public/scripts/preset-manager.js:18](), [public/scripts/preset-manager.js:17](), [public/scripts/preset-manager.js:73]()

### Preset Selection Logic
The `getPresetManager(apiId)` function retrieves the singleton instance for a specific backend (e.g., 'kobold', 'textgenerationwebui', 'openai'). If no ID is provided, it defaults to the `main_api` value [public/scripts/preset-manager.js:83-96]().

**Sources:** [public/scripts/preset-manager.js:83-115]()

---

## API-Specific Implementations

### Text Generation (Unified Backend)
The `textgenerationwebui_settings` object serves as the master state for all "Text Completion" style backends, including Ooba, vLLM, Aphrodite, and Llama.cpp [public/scripts/textgen-settings.js:144-237]().

#### Sampler Ordering
Different backends require different sampler application orders. These are defined as constant arrays:
- **`OOBA_DEFAULT_ORDER`**: Includes `repetition_penalty`, `dry`, `temperature`, and `xtc` [public/scripts/textgen-settings.js:79-101]().
- **`LLAMACPP_DEFAULT_ORDER`**: Focuses on `penalties`, `dry`, and `adaptive_p` [public/scripts/textgen-settings.js:67-78]().
- **`APHRODITE_DEFAULT_ORDER`**: Sequence including `top_nsigma` and `typical_p` [public/scripts/textgen-settings.js:102-117]().

The `samplerSelect.js` module provides functionality to manage which samplers are active and their display in the UI. The `showSamplerSelectPopup()` function renders a popup allowing users to enable/disable samplers for the currently active API [public/scripts/samplerSelect.js:26-35](). The `getRelatedDOMElement(samplerName)` function maps sampler names to their corresponding UI elements, allowing dynamic visibility control [public/scripts/samplerSelect.js:71-161]().

**Sources:** [public/scripts/textgen-settings.js:67-117](), [public/scripts/samplerSelect.js:26-161]()

### KoboldAI / KoboldCpp
Kobold integration uses `kai_settings` [public/scripts/kai-settings.js:28-50](). It features version-gated capabilities via `kai_flags`, which are updated based on the server's version string (e.g., checking for `MIN_MIN_P_KCPPVERSION`) [public/scripts/kai-settings.js:57-75](). The default sampler order for KoboldCpp is defined by `KOBOLDCPP_ORDER` [public/scripts/kai-settings.js:76]().

**Sources:** [public/scripts/kai-settings.js:28-76]()

### NovelAI
NovelAI presets are managed via `nai_settings` [public/scripts/nai-settings.js:36-62](). The system includes `convertNovelPreset(data)` to migrate older Preset Version 3 formats into the current SillyTavern structure, mapping parameters like `tail_free_sampling` and `math1_temp` [public/scripts/nai-settings.js:118-148]().

**Sources:** [public/scripts/nai-settings.js:36-62](), [public/scripts/nai-settings.js:118-148]()

---

## Master Import/Export

The `PresetManager` supports a "Master" format that bundles multiple configuration types (Instruct, Context, Samplers, etc.) into a single JSON file.

### Master Sections Mapping
The `PresetManager.masterSections` static object defines how to handle each component of a master preset [public/scripts/preset-manager.js:117-205]():

| Section | Manager API ID | Validation Logic |
|---------|----------------|------------------|
| `instruct` | `instruct` | `isPossiblyInstructData` |
| `context` | `context` | `isPossiblyContextData` |
| `preset` | `textgenerationwebui` | `isPossiblyTextCompletionData` |
| `reasoning`| `reasoning` | `isPossiblyReasoningData` |
| `sysprompt`| `sysprompt` | `isPossiblySystemPromptData` |

### Import Sequence
1. **`performMasterImport(data)`**: Triggered when a file is uploaded [public/scripts/preset-manager.js:213]().
2. **Validation**: Checks if the data matches any known section type using static validators like `isPossiblyInstructData` [public/scripts/preset-manager.js:223-238]().
3. **Selection**: User chooses which sections to import via a `Popup` using the `masterImport.html` template [public/scripts/preset-manager.js:264-300]().
4. **Execution**: Iterates through selected sections and calls `setData(data)` on the respective managers [public/scripts/preset-manager.js:313-324]().

**Sources:** [public/scripts/preset-manager.js:117-329](), [public/scripts/templates/masterImport.html:1-17]()

---

## Auto-Selection and Derivation

### Auto-Selection Logic
The `autoSelectPreset()` function attempts to match the current character or group name to an existing preset using `Fuse.js` for approximate string matching [public/scripts/preset-manager.js:49-76]().

### Template Derivation
The system can automatically select Instruct and Context presets based on the model's metadata. `deriveTemplatesFromChatTemplate` uses the SHA-256 hash of a model's chat template to find a matching preset (e.g., "Llama 3 Instruct" or "Mistral V7") [public/scripts/chat-templates.js:120-139]().

**Sources:** [public/scripts/preset-manager.js:49-76](), [public/scripts/chat-templates.js:5-139]()

---

## Backend Connectivity

The `text-completions.js` endpoint on the server handles the status checks and model listing for various backends [src/endpoints/backends/text-completions.js:100]().

### Model Listing Logic
The server routes status requests based on the `api_type` [src/endpoints/backends/text-completions.js:121]():
- **OAI-Compatible**: Appends `/v1/models` [src/endpoints/backends/text-completions.js:131]().
- **Ollama**: Appends `/api/tags` [src/endpoints/backends/text-completions.js:145]().
- **Tabby**: Appends `/v1/model/list` [src/endpoints/backends/text-completions.js:139]().

Responses are rewrapped into an OpenAI-like format to ensure client-side compatibility [src/endpoints/backends/text-completions.js:164-171]().

**Sources:** [src/endpoints/backends/text-completions.js:100-205]()

---

# Page: Reasoning Display System

# Reasoning Display System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/reasoning.js](public/scripts/reasoning.js)

</details>



## Purpose and Scope

The Reasoning Display System manages the extraction, storage, formatting, and display of model reasoning/thinking content during AI generation. This includes native model reasoning (e.g., Claude's thinking blocks, DeepSeek's `reasoning_content`), parsed reasoning from response text using templates, and manually-entered reasoning annotations.

For information about the broader AI request flow and prompt assembly, see [3.1 Chat Completion System]() and [3.3 Prompt Assembly Pipeline](). For streaming response processing, see [3.6 Streaming and Response Processing]().

## System Overview

The reasoning system operates across three layers: extraction from API responses, storage in chat messages, and UI rendering. It supports multiple reasoning sources and maintains state throughout the generation lifecycle.

### Reasoning System Architecture

```mermaid
graph TB
    subgraph "Extraction Layer"
        APIResp["API Response Data"]
        ExtractFunc["extractReasoningFromData()"]
        ExtractSig["extractReasoningSignatureFromData()"]
        ParseTemplate["parseReasoningFromString()"]
    end
    
    subgraph "Storage Layer"
        ChatMessage["chat[messageId]"]
        ReasoningField["message.extra.reasoning"]
        ReasoningType["message.extra.reasoning_type"]
        ReasoningSig["message.extra.reasoning_signature"]
    end
    
    subgraph "UI Layer"
        ReasoningHandler["ReasoningHandler Class"]
        ReasoningState["state: None|Thinking|Done|Hidden"]
        DetailsDom["details.mes_reasoning_details"]
        ContentDom["div.mes_reasoning"]
    end
    
    APIResp --> ExtractFunc
    APIResp --> ExtractSig
    APIResp --> ParseTemplate
    
    ExtractFunc --> ReasoningField
    ExtractSig --> ReasoningSig
    ParseTemplate --> ReasoningField
    
    ReasoningField --> ReasoningHandler
    ReasoningType --> ReasoningHandler
    ReasoningSig --> ReasoningHandler
    
    ReasoningHandler --> ReasoningState
    ReasoningHandler --> DetailsDom
    ReasoningHandler --> ContentDom
```

Sources: [public/scripts/reasoning.js:93-148](), [public/scripts/reasoning.js:159-224](), [public/scripts/reasoning.js:251-292]()

## Reasoning Types and States

The system distinguishes between different origins of reasoning content and tracks the current state of reasoning during generation via the `ReasoningType` enum.

### Reasoning Types

| Type | Enum Value | Description | Storage Field |
|------|-----------|-------------|---------------|
| Model-native | `model` | Extracted from API response (Claude thinking, DeepSeek reasoning_content) | `extra.reasoning_type = 'model'` |
| Parsed | `parsed` | Extracted from message text using templates | `extra.reasoning_type = 'parsed'` |
| Manual | `manual` | User-entered annotation | `extra.reasoning_type = 'manual'` |
| Edited | `edited` | Model/parsed reasoning that was edited | `extra.reasoning_type = 'edited'` |

Sources: [public/scripts/reasoning.js:57-62]()

### Reasoning States

The system tracks the progression of a thought process using the `ReasoningState` enum.

| State | Enum Value | Description | When Active |
|-------|-----------|-------------|-------------|
| None | `0` | No reasoning present or expected | Before reasoning starts |
| Thinking | `1` | Reasoning in progress | During streaming of reasoning content |
| Done | `2` | Reasoning complete | After reasoning finishes |
| Hidden | `3` | Model supports reasoning but doesn't expose it | Models like o1, gpt-4.5 |

Sources: [public/scripts/reasoning.js:238-247]()

## API-Specific Reasoning Extraction

Different AI providers return reasoning content in different formats. The `extractReasoningFromData` function serves as the central extraction point for both Chat and Text completion backends.

### API Response Extraction Paths

```mermaid
graph TB
    ExtractFunc["extractReasoningFromData(data, options)"]
    
    subgraph "Chat Completion Sources (openai.js)"
        DeepSeek["DEEPSEEK: choices[0].message.reasoning_content"]
        XAI["XAI: choices[0].message.reasoning_content"]
        OpenRouter["OPENROUTER: choices[0].message.reasoning"]
        Claude["CLAUDE: content.filter(type='thinking').thinking"]
        Gemini["MAKERSUITE/VERTEXAI: responseContent.parts.part.thought"]
        Mistral["MISTRALAI: choices[0].message.content[0].thinking"]
        Generic["Generic (AIMLAPI/etc): reasoning_content || reasoning"]
    end
    
    subgraph "Text Completion Sources (textgen-settings.js)"
        OpenRouterText["OPENROUTER (text): choices[0].reasoning"]
        Ollama["OLLAMA (text): thinking"]
    end
    
    ExtractFunc --> DeepSeek
    ExtractFunc --> XAI
    ExtractFunc --> OpenRouter
    ExtractFunc --> Claude
    ExtractFunc --> Gemini
    ExtractFunc --> Mistral
    ExtractFunc --> Generic
    ExtractFunc --> OpenRouterText
    ExtractFunc --> Ollama
    
    ShowThoughts["oai_settings.show_thoughts"]
    ShowThoughts -.checks.-> ExtractFunc
```

Sources: [public/scripts/reasoning.js:93-148](), [public/scripts/openai.js:113-143](), [public/scripts/textgen-settings.js:101-107]()

### Hidden Reasoning Models

Some models perform reasoning internally but do not expose the reasoning content in the response. The system detects these models (e.g., `o1`, `gpt-4.5`, `o3`) to adjust UI expectations via `getHiddenReasoningModel`.

Sources: [public/scripts/reasoning.js:193-223]()

## Reasoning Templates and Manual Parsing

Users can define templates to extract reasoning from message text that doesn't natively separate reasoning from response content. Templates use prefix, suffix, and separator patterns.

### Template Structure

The `ReasoningTemplate` typedef defines the structure for parsing:
- `prefix`: Opening delimiter (e.g., ``).
- `suffix`: Closing delimiter.
- `separator`: String between reasoning and response content.

Sources: [public/scripts/reasoning.js:22-27]()

### Parsing Process

The `parseReasoningFromString` function uses regular expressions built from the template to split a string into reasoning and content parts.

Sources: [public/scripts/reasoning.js:548-621]()

## Reasoning Handler and UI Updates

The `ReasoningHandler` class manages the lifecycle of reasoning display for individual messages, handling state transitions during streaming and final rendering.

### ReasoningHandler Structure

```mermaid
classDiagram
    class ReasoningHandler {
        +ReasoningState state
        +ReasoningType type
        +string reasoning
        +Date startTime
        +Date endTime
        +initHandleMessage(messageIdOrElement, options)
        +onStreamStart()
        +onStreamChunk(chunk, complete)
        +onStreamEnd()
        +updateReasoningUI()
        -parseReasoningManually(messageId, template)
    }
```

Sources: [public/scripts/reasoning.js:251-292]()

### DOM Structure

The reasoning UI is rendered as a `<details>` element within the message block (`.mes`). Key elements include:
- `mes_reasoning_details`: The container element.
- `mes_reasoning_header`: Contains the title and controls.
- `mes_reasoning`: The container for the actual reasoning text, which undergoes markdown formatting via `messageFormatting`.

Sources: [public/scripts/reasoning.js:352-486](), [public/scripts/reasoning.js:622-756]()

## Reasoning Signatures (Context Preservation)

Gemini models (via `MAKERSUITE`/`VERTEXAI` or `OPENROUTER`) use encrypted reasoning signatures to maintain reasoning context across multi-turn conversations. These are stored in `message.extra.reasoning_signature`.

### Signature Extraction Logic

- **OpenRouter**: Found in `choices[0].message.reasoning_details` where type is `reasoning.encrypted`.
- **Gemini**: Found in `responseContent.parts` as `thoughtSignature`.

Sources: [public/scripts/reasoning.js:159-192]()

## Streaming Integration

The reasoning system integrates with response streaming to update reasoning content in real-time.

```mermaid
sequenceDiagram
    participant API
    participant SSE as "SSE Stream"
    participant ReasoningHandler
    
    API->>SSE: SSE event with data
    alt Reasoning chunk detected
        SSE->>ReasoningHandler: onStreamChunk(chunk, complete=false)
        ReasoningHandler->>ReasoningHandler: state = Thinking
    else Reasoning finished / Message chunk
        SSE->>ReasoningHandler: onStreamChunk('', complete=true)
        ReasoningHandler->>ReasoningHandler: state = Done
    end
```

Sources: [public/scripts/reasoning.js:293-351](), [public/scripts/reasoning.js:487-547]()

## Settings and Configuration

The reasoning system is controlled through `power_user.reasoning` settings, mapped to UI elements in the settings panel via the `UI` object.

| Setting | Selector | Description |
|---------|----------|-------------|
| `auto_parse` | `#reasoning_auto_parse` | Auto-parse reasoning from responses using templates. |
| `auto_expand` | `#reasoning_auto_expand` | Auto-expand reasoning blocks in UI when a message is rendered. |
| `show_hidden` | `#reasoning_show_hidden` | Show UI indicators for hidden reasoning models (e.g., o1). |
| `add_to_prompts` | `#reasoning_add_to_prompts` | Include past reasoning content in the prompt context. |
| `max_additions` | `#reasoning_max_additions` | Limit how many previous reasonings are included in prompts. |

Sources: [public/scripts/reasoning.js:40-50](), [public/scripts/power-user.js:10-11]()

## Slash Commands

The reasoning system provides several slash commands for programmatic control, registered via `SlashCommandParser`:

- `/reasoning-get`: Retrieves reasoning from a message.
- `/reasoning-set`: Sets reasoning content and type for a specific message.
- `/reasoning-delete`: Removes reasoning from a message.
- `/reasoning-parse`: Manually triggers the parsing logic using a specified template.

Sources: [public/scripts/reasoning.js:757-1029]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/animations.css](public/css/animations.css)
- [public/css/popup-safari-fix.css](public/css/popup-safari-fix.css)
- [public/css/popup.css](public/css/popup.css)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/popup.js](public/scripts/popup.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)

</details>



The SillyTavern UI is a single-page application (SPA) built with jQuery and vanilla JavaScript. The interface centers around `#sheld` (the main chat container), `#chat` (the message display area), and a system of drawer-based side panels for configuration, character management, and extensions.

Related pages: [Event System and Module Communication](#2.3) for UI update mechanisms, [Chat Storage and Persistence](#5.2) for message data, [Extension Framework](#8) for extension UI integration.

---

## UI Architecture Overview

The UI is organized around a fixed viewport with absolute positioning. All interactive elements are managed through event delegation and a central event bus facilitated by `eventSource` [public/script.js:11-11]().

**DOM Structure and Key Entities**

```mermaid
graph TB
    body["document.body"]
    
    body --> preloader["#preloader"]
    body --> bg1["#bg1<br/>background-image layer<br/>z-index: -1"]
    body --> topBar["#top-bar<br/>z-index: 3005"]
    body --> topSettings["#top-settings-holder<br/>drawer containers"]
    body --> sheld["#sheld<br/>main chat container"]
    
    topBar --> versionDisplay["#version_display"]
    topBar --> userControls["user control buttons"]
    
    topSettings --> leftDrawer["#ai-config-button.drawer"]
    topSettings --> rightDrawer["right menu drawers"]
    
    leftDrawer --> leftNavPanel["#left-nav-panel<br/>AI config settings"]
    rightDrawer --> rmPrintBlock["#rm_print_characters_block<br/>character cards"]
    rightDrawer --> characterPopup["#character_popup<br/>character editor"]
    rightDrawer --> rmGroupChats["#rm_group_chats_block<br/>group editor"]
    
    sheld --> chat["#chat<br/>message list<br/>overflow-y: scroll"]
    sheld --> formSheld["#form_sheld"]
    
    formSheld --> sendForm["#send_form"]
    sendForm --> sendTextarea["#send_textarea<br/>message input"]
    sendForm --> leftSendForm["#leftSendForm<br/>left buttons"]
    sendForm --> rightSendForm["#rightSendForm<br/>right buttons"]
    
    body --> worldPopup["#world_popup<br/>World Info editor<br/>z-index: 3010"]
    body --> dialogues["#dialogue_popup<br/>modal dialogs"]
    
    chat --> mesTemplate[".mes elements<br/>generated from #message_template"]
```

Sources: [public/script.js:11-11]()

---

## Layout System

### Core Layout Structure

The `#sheld` container is positioned absolutely and sized to fill the viewport minus the top bar. Layout dimensions are controlled via CSS custom properties. The `power_user` object [public/scripts/power-user.js:116-157]() stores user preferences that dynamically update these styles via `applyPowerUserSettings` [public/script.js:94-94]().

**CSS Custom Properties**

| Variable | Purpose | Source Setting |
|----------|---------|----------------|
| `--sheldWidth` | `#sheld` width | `power_user.chat_width` |
| `--mainFontSize` | Base font size | `power_user.font_scale` |
| `--SmartThemeBlurStrength` | Backdrop blur | `power_user.blur_strength` |

Sources: [public/style.css:92-101](), [public/scripts/power-user.js:116-157](), [public/script.js:94-94]()

For details, see [Main UI Components and Layout](#4.1).

### Drawer System

Drawers slide over the main chat area and are controlled by the `.drawer` class. States are managed via `.openDrawer` and `.closedDrawer` classes. Pinned drawers (e.g., `#lm_button_panel_pin` and `#rm_button_panel_pin`) stay open regardless of interaction outside the panel.

Sources: [public/script.js:14-14]()

### Responsive Breakpoints

The UI adapts for mobile/tablet devices. Mobile adaptations include full-width layout and touch-optimized spacing defined in `mobile-styles.css`. Mobile detection is handled via the `isMobile()` helper [public/script.js:14-14]() which utilizes the `Bowser` library to parse user agents.

Sources: [public/script.js:14-14]()

---

## Character and Entity Display

### Character List Rendering

The character list is rendered by applying filters and generating entity blocks. The system supports searching, tagging, and folder-like organization via the `FilterHelper` architecture [public/scripts/filters.js:223-223]().

**Rendering Pipeline**

```mermaid
flowchart TB
    Trigger["printCharacters()"]
    
    Trigger --> PrintFilters["printTagFilters()"]
    PrintFilters --> GetEntities["getEntitiesList()"]
    
    GetEntities --> ApplyFilter["applyTagsOnCharacterSelect()"]
    
    GetEntities --> LoopEntities["For each entity"]
    LoopEntities --> CheckType{"entity.type"}
    
    CheckType -->|"character"| selectCharacter["selectCharacterById()"]
    CheckType -->|"group"| openGroup["openGroupById()"]
```

Sources: [public/scripts/tags.js:210-212](), [public/scripts/group-chats.js:30-31](), [public/scripts/power-user.js:26-26](), [public/scripts/filters.js:223-223]()

For details, see [Tags, Filtering, and Organization](#4.2).

---

## Chat Display

### Message Rendering

Messages are rendered and appended to `#chat`. The message creation process involves macro substitution via `substituteParams()` [public/script.js:88-88]() and formatting. DOM purification is performed using `DOMPurify` [public/script.js:4-4]() to ensure security.

**Message Creation Flow**

```mermaid
sequenceDiagram
    participant Caller as "script.js"
    participant Add as addOneMessage()
    participant Macros as substituteParams()
    participant DOM as "#chat"
    
    Caller->>Add: addOneMessage(mes, type)
    Add->>Macros: substituteParams(mes.mes)
    Macros-->>Add: Text with {{macros}} replaced
    
    Add->>DOM: append(element)
```

Sources: [public/script.js:88-88](), [public/script.js:4-4]()

### Reasoning Display

SillyTavern extracts and displays model "thinking" or reasoning steps. This is managed by the reasoning system, which can auto-parse reasoning from providers like DeepSeek or Claude, utilizing templates like `DEFAULT_REASONING_TEMPLATE` [public/scripts/power-user.js:66-66]().

Sources: [public/scripts/power-user.js:66-66]()

---

## Personas and User Identity

The persona system manages user avatars and descriptions. Personas can be positioned relative to the AI prompt using `persona_description_positions` [public/scripts/personas.js:88-98](). The `user_avatar` variable [public/scripts/personas.js:108-108]() tracks the currently active identity.

Sources: [public/scripts/personas.js:88-98](), [public/scripts/personas.js:108-108](), [public/scripts/personas.js:154-167]()

For details, see [Personas and User Identity](#4.3).

---

## Theming and Customization

### Theme System

Themes modify CSS custom properties to change the UI appearance. The `power_user` object [public/scripts/power-user.js:116-157]() stores these values (e.g., `main_text_color`, `blur_tint_color`), which are applied to the `document.documentElement`.

Sources: [public/scripts/power-user.js:159-168](), [public/scripts/power-user.js:177-177](), [public/scripts/power-user.js:116-157]()

For details, see [Backgrounds and Theming](#4.4).

---

## Localization and Internationalization

The UI uses an `i18n` system to manage translations. Text is localized using the `t()` function [public/scripts/i18n.js:23-23]() in JavaScript and `data-i18n` attributes in HTML.

Sources: [public/scripts/i18n.js:23-23]()

For details, see [Localization and Internationalization](#4.5).

---

## Keyboard Navigation and Accessibility

Accessibility features are integrated into the core UI modules, with `a11y.js` implementing MutationObservers for focus management and keyboard navigation support.

Sources: [public/script.js:14-14]()

For details, see [Accessibility and Keyboard Navigation](#4.6).

---

## Popup System

Standardized modal dialogs are managed via the `Popup` class [public/scripts/popup.js:97-97]() and `callGenericPopup` helper [public/scripts/popup.js:20-20](). These support various interaction patterns including text displays, confirmations, and user inputs.

**Popup Types**

| Type | Constant | Behavior |
|------|----------|----------|
| TEXT | `POPUP_TYPE.TEXT` | Information display with buttons |
| CONFIRM | `POPUP_TYPE.CONFIRM` | Focus on button controls (Yes/No) |
| INPUT | `POPUP_TYPE.INPUT` | Focus on input text field |
| DISPLAY | `POPUP_TYPE.DISPLAY` | Content display without buttons |

Sources: [public/scripts/popup.js:78-78](), [public/scripts/popup.js:20-20](), [public/scripts/popup.js:97-97]()

---

# Page: Main UI Components and Layout

# Main UI Components and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/animations.css](public/css/animations.css)
- [public/css/character-group-overlay.css](public/css/character-group-overlay.css)
- [public/css/loader.css](public/css/loader.css)
- [public/css/logprobs.css](public/css/logprobs.css)
- [public/css/popup-safari-fix.css](public/css/popup-safari-fix.css)
- [public/css/popup.css](public/css/popup.css)
- [public/index.html](public/index.html)
- [public/scripts/BulkEditOverlay.js](public/scripts/BulkEditOverlay.js)
- [public/scripts/action-loader-slashcommands.js](public/scripts/action-loader-slashcommands.js)
- [public/scripts/action-loader.js](public/scripts/action-loader.js)
- [public/scripts/bulk-edit.js](public/scripts/bulk-edit.js)
- [public/scripts/extensions/caption/settings.html](public/scripts/extensions/caption/settings.html)
- [public/scripts/loader.js](public/scripts/loader.js)
- [public/scripts/logprobs.js](public/scripts/logprobs.js)
- [public/scripts/openai.js](public/scripts/openai.js)
- [public/scripts/popup.js](public/scripts/popup.js)
- [public/scripts/templates/formatting.html](public/scripts/templates/formatting.html)
- [public/scripts/templates/help.html](public/scripts/templates/help.html)
- [public/scripts/templates/hotkeys.html](public/scripts/templates/hotkeys.html)
- [public/scripts/tool-calling.js](public/scripts/tool-calling.js)
- [src/endpoints/backends/chat-completions.js](src/endpoints/backends/chat-completions.js)
- [src/prompt-converters.js](src/prompt-converters.js)

</details>



This page documents the primary user interface components and layout structure of SillyTavern's frontend. It covers the DOM hierarchy, main containers, chat display, and the core systems for popups, loaders, and bulk editing.

## Purpose and Scope

SillyTavern's UI follows a responsive layout with a central chat area, flanked by optional side panels and drawers. The interface is built using jQuery and vanilla JavaScript with extensive CSS customization. This document describes the structural components, their DOM identifiers, and the popup/overlay systems that facilitate user interaction.

## Layout Architecture

The application uses a fixed-viewport design with absolute positioning for major containers. The root structure consists of a main HTML shell with dynamic panels.

**Main Layout Tree**
```mermaid
graph TB
    Body["body .no-blur"]
    Preloader["#preloader<br/>Initial loading screen"]
    Background["#bg1<br/>Global background container"]
    TopBar["#top-bar<br/>Fixed top navigation"]
    TopSettings["#top-settings-holder<br/>Drawers and panels"]
    
    Body --> Preloader
    Body --> Background
    Body --> TopBar
    Body --> TopSettings
    
    TopSettings --> LeftDrawer["#ai-config-button .drawer<br/>AI configuration drawer"]
    LeftDrawer --> LeftPanel["#left-nav-panel<br/>Preset Management"]
    
    subgraph "Chat Area"
    Sheld["#sheld (Implied)<br/>Main chat container"]
    Chat["#chat<br/>Message display"]
    FormSheld["#form_sheld<br/>Input area container"]
    Sheld --> Chat
    Sheld --> FormSheld
    end
    
    Body --> Sheld
```
Sources: [public/index.html:51-68](), [public/index.html:72-80]()

### Key Container Elements

| Element ID | Purpose | Code Reference | Position |
|------------|---------|----------------|----------|
| `#top-bar` | Navigation bar with status indicators | [public/index.html:64]() | `absolute`, top: 0 |
| `#left-nav-panel` | AI configuration and presets panel | [public/index.html:72]() | Drawer (Left) |
| `#preloader` | Loading screen displayed during initialization | [public/index.html:52]() | Overlay |
| `#bg1` | Primary background image container | [public/index.html:53]() | Background layer |
| `#character_context_menu` | Contextual actions for character cards | [public/index.html:54-62]() | `hidden` by default |

The layout is highly responsive; for devices under 1000px wide, the UI switches to mobile styles defined in `mobile-styles.css`, which hides panel pinning and forces drawers to full width [public/css/mobile-styles.css:2-16](), [public/css/mobile-styles.css:262-269]().
Sources: [public/index.html:51-115](), [public/css/mobile-styles.css:1-269]()

## Popup and Overlay Systems

SillyTavern uses a standardized popup system and specialized overlays for complex data management.

### The Popup System
The `Popup` class in `popup.js` provides a standardized way to display alerts, confirmations, and inputs. It utilizes a `dialog` polyfill for cross-browser compatibility [public/scripts/popup.js:1]().

**Popup Component Mapping**
```mermaid
graph LR
    PopupClass["class Popup<br/>public/scripts/popup.js"]
    POPUP_TYPE["POPUP_TYPE enum<br/>public/scripts/popup.js"]
    POPUP_RESULT["POPUP_RESULT enum<br/>public/scripts/popup.js"]
    
    PopupClass -->|instantiates| Dialog["HTMLDialogElement"]
    Dialog --> Header[".dlg-header"]
    Dialog --> Content[".dlg-content"]
    Dialog --> Inputs[".dlg-inputs"]
    Dialog --> Buttons[".dlg-buttons"]
    
    PopupClass -->|calls| showPopupHelper["showPopupHelper object<br/>public/scripts/popup.js"]
    showPopupHelper -->|method| InputMethod["input(header, text, defaultValue)"]
```
Sources: [public/scripts/popup.js:1-110]()

**Key Constants:**
- `POPUP_TYPE`: Defines the layout (e.g., `INPUT` shows a text field, `CROP` shows an image cropper) [public/scripts/popup.js:9-20]().
- `POPUP_RESULT`: Standardized return values for user actions [public/scripts/popup.js:24-37]().

The `showPopupHelper` provides async convenience methods like `Popup.show.input()` which resolves with the user's string input [public/scripts/popup.js:96-110]().
Sources: [public/scripts/popup.js:9-37](), [public/scripts/popup.js:96-110]()

### Bulk Edit Overlay
The `BulkEditOverlay` provides a UI for modifying multiple characters or chats simultaneously. It allows for batch operations like tagging, duplicating, or deleting characters [public/scripts/BulkEditOverlay.js:27-36]().

The `CharacterContextMenu` class manages the context menu that appears when interacting with character cards, providing actions like `tag`, `duplicate`, `favorite`, `persona`, and `delete` [public/scripts/BulkEditOverlay.js:27-117](). The `BulkTagPopupHandler` is specifically responsible for managing the UI and logic for bulk tagging operations, displaying a popup with character data and tag input fields [public/scripts/BulkEditOverlay.js:170-199]().

**Bulk Edit Logic Flow**
```mermaid
graph TD
    CharacterContextMenu["class CharacterContextMenu<br/>public/scripts/BulkEditOverlay.js"]
    BulkTagPopupHandler["class BulkTagPopupHandler<br/>public/scripts/BulkEditOverlay.js"]
    
    CharacterContextMenu -->|tag()| BulkTagPopupHandler.show()
    CharacterContextMenu -->|duplicate()| DuplicateAPI["POST /api/characters/duplicate"]
    CharacterContextMenu -->|favorite()| MergeAPI["POST /api/characters/merge-attributes"]
    CharacterContextMenu -->|persona()| convertCharacterToPersona["convertCharacterToPersona()<br/>public/scripts/personas.js"]
    CharacterContextMenu -->|delete()| deleteCharacter["deleteCharacter()<br/>public/script.js"]
    
    BulkTagPopupHandler -->|#getHtml()| HTML_Render["Render HTML for bulk tag popup"]
```
Sources: [public/scripts/BulkEditOverlay.js:27-117](), [public/scripts/BulkEditOverlay.js:170-199]()

## Core UI Management

### Action Loader
The "Action Loader" system provides visual feedback during asynchronous operations. The `loader` object from `action-loader.js` is used to track long-running tasks like character operations [public/scripts/BulkEditOverlay.js:17](). The `showLoader()` and `hideLoader()` functions are deprecated wrappers around the more robust `ActionLoader` system, which allows for stacking multiple loaders and finer control over their behavior [public/scripts/loader.js:23-35](), [public/scripts/loader.js:52-59]().
Sources: [public/scripts/BulkEditOverlay.js:17](), [public/scripts/loader.js:23-35](), [public/scripts/loader.js:52-59]()

### Secret and API Key Management
UI components for entering API keys are managed via `secrets.js`. The system uses `SECRET_KEYS` constants to map UI input fields to backend storage [public/scripts/openai.js:47]().
- **Masking**: The `SecretManager` on the server masks keys before sending them to the client unless `allowKeysExposure` is enabled [src/endpoints/secrets.js:181-195]().
- **Mapping**: `INPUT_MAP` associates secret keys with their corresponding CSS selectors in the settings UI [public/scripts/secrets.js:149-168]().
Sources: [public/scripts/openai.js:47](), [public/scripts/secrets.js:149-168](), [src/endpoints/secrets.js:181-195]()

## Styling and Theming System

The UI appearance is driven by a combination of global CSS variables and user-specific settings.

- **Mobile Adaptation**: The `isMobile()` helper uses the `Bowser` library to detect platform types and adjust input behavior, such as determining if "Send on Enter" should be active [public/scripts/RossAscends-mods.js:143-162]().
- **Panel Pinning**: Side panels can be pinned open via `lm_button_panel_pin` and `rm_button_panel_pin` checkboxes, preventing them from auto-closing [public/index.html:74-80]().
- **Mutation Observation**: A `MutationObserver` in `RossAscends-mods.js` watches for UI changes (like character selection or message text updates) to trigger token re-counting or status updates [public/scripts/RossAscends-mods.js:69-90]().
Sources: [public/scripts/RossAscends-mods.js:69-90](), [public/scripts/RossAscends-mods.js:143-162](), [public/index.html:74-80]()

---

# Page: Tags, Filtering, and Organization

# Tags, Filtering, and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/st-tailwind.css](public/css/st-tailwind.css)
- [public/css/tags.css](public/css/tags.css)
- [public/css/toggle-dependent.css](public/css/toggle-dependent.css)
- [public/scripts/filters.js](public/scripts/filters.js)
- [public/scripts/tags.js](public/scripts/tags.js)

</details>



This page documents SillyTavern's tag system, the `FilterHelper` architecture, and entity organization features. Tags are used to categorize and filter characters, groups, and personas. The system includes standard tags for classification, special "actionable" filter tags (Favorites, Groups, Folders), and "bogus folders" that provide hierarchical organization within a flat tag structure.

---

## Tag Data Model

### Core Data Structures

The tag system maintains two primary data structures persisted in user settings: a global array of tag definitions and a map linking entities to those tags.

Title: Tag System Data Model
```mermaid
graph TB
    subgraph "Tag System Data Model"
        Tags["tags Array<br/>(settings.tags)"]
        TagMap["tag_map Object<br/>(settings.tag_map)"]
        
        TagObj["Tag Object"]
        TagObj --> |properties| TagId["id: string (UUID)"]
        TagObj --> |properties| TagName["name: string"]
        TagObj --> |properties| FolderType["folder_type: TAG_FOLDER_TYPES"]
        TagObj --> |properties| SortOrder["sort_order: number"]
        TagObj --> |properties| Color["color/color2: string"]
        TagObj --> |properties| CreateDate["create_date: number"]
        TagObj --> |properties| Hidden["is_hidden_on_character_card: boolean"]
        
        Tags --> |contains| TagObj
        
        MapEntry["Map Entry"]
        MapEntry --> |key| EntityKey["Entity Key<br/>(avatar URL or group ID)"]
        MapEntry --> |value| TagIdArray["Array of Tag IDs"]
        
        TagMap --> |contains| MapEntry
    end
```

The `Tag` object structure includes a unique UUID, display name, and folder configuration. The `tag_map` object uses entity identifiers (avatar filenames for characters/personas, or group IDs) as keys to store arrays of associated tag IDs.

**Sources:** [public/scripts/tags.js:342-351](), [public/scripts/tags.js:323-339](), [public/scripts/tags.js:345-351]()

### Storage and Persistence

Tags are loaded via `loadTagsSettings(settings)`, which populates the global `tags` array and `tag_map`. Modifications to tags or their assignments trigger `saveSettingsDebounced()` to persist changes to the server.

Title: Tag Persistence Flow
```mermaid
graph TB
    Settings["power_user settings"]
    
    Settings --> TagsArray["settings.tags[]<br/>Global tag definitions"]
    Settings --> TagMapObj["settings.tag_map{}<br/>Entity → Tag mappings"]
    
    SaveTrigger1["addTagsToEntity()"]
    SaveTrigger2["removeTagFromEntity()"]
    SaveTrigger3["createNewTag()"]
    SaveTrigger4["deleteTag()"]
    
    SaveTrigger1 --> |calls| SaveDebounced["saveSettingsDebounced()"]
    SaveTrigger2 --> |calls| SaveDebounced
    SaveTrigger3 --> |calls| SaveDebounced
    SaveTrigger4 --> |calls| SaveDebounced
    
    SaveDebounced --> |persists| Settings
```

**Sources:** [public/scripts/tags.js:614-617](), [public/scripts/tags.js:782-810](), [public/scripts/tags.js:821-843]()

---

## Tag Types and Special Behaviors

### Actionable Tags (Filter Tags)

Actionable tags are system-defined filter controls that appear as circular buttons. They manage high-level filtering states like Favorites or Groups.

Title: Actionable Tag Architecture
```mermaid
graph TB
    subgraph "ACTIONABLE_TAGS Constants"
        FAV["FAV (id: '1')<br/>filterByFav()<br/>Star icon"]
        GROUP["GROUP (id: '0')<br/>filterByGroups()<br/>Users icon"]
        FOLDER["FOLDER (id: '4')<br/>filterByFolder()<br/>Folder icon"]
        VIEW["VIEW (id: '2')<br/>onViewTagsListClick()<br/>Gear icon"]
        HINT["HINT (id: '3')<br/>onTagListHintClick()<br/>Tags icon"]
        UNFILTER["UNFILTER (id: '5')<br/>onClearAllFiltersClick()<br/>Filter-X icon"]
    end
    
    subgraph "Filter Integration"
        FAV --> |maps to| FavFilter["FILTER_TYPES.FAV"]
        GROUP --> |maps to| GroupFilter["FILTER_TYPES.GROUP"]
        FOLDER --> |maps to| FolderFilter["FILTER_TYPES.FOLDER"]
    end
    
    subgraph "State Persistence"
        FavFilter --> FavStorage["TagFilterState_FAV"]
        GroupFilter --> GroupStorage["TagFilterState_GROUP"]
        FolderFilter --> FolderStorage["TagFilterState_FOLDER"]
        
        FavStorage --> AccountStorage["accountStorage"]
        GroupStorage --> AccountStorage
        FolderStorage --> AccountStorage
    end
```

Each actionable tag maintains persistent state per context (character list, group candidates, group members) using `accountStorage`.

**Sources:** [public/scripts/tags.js:268-275](), [public/scripts/tags.js:281-285](), [public/scripts/tags.js:165-169](), [public/scripts/tags.js:534-551]()

### Bogus Folders

Bogus folders are tags that act as hierarchical containers. They use the `folder_type` property to define behavior:
*   **OPEN**: Displays all tagged entities as a category label.
*   **CLOSED**: Hides tagged entities unless the folder is specifically selected.
*   **NONE**: Standard tag behavior.

Title: Bogus Folder Logic
```mermaid
graph TB
    subgraph "Bogus Folder States"
        FolderTag["Tag with folder_type"]
        
        FolderTag --> |OPEN| OpenBehavior["All entities visible<br/>Acts as category label"]
        FolderTag --> |CLOSED| ClosedBehavior["Entities hidden<br/>Must click folder to view"]
        FolderTag --> |NONE| NoneBehavior["Standard tag behavior"]
    end
    
    subgraph "Folder Filtering Logic"
        FilterByTagState["filterByTagState()"]
        FilterByTagState --> CheckClosed["Check closedFolders"]
        CheckClosed --> HideEntities["Hide entities in<br/>closed folders unless<br/>folder is selected"]
        CheckClosed --> HideEmpty["Hide empty folders<br/>(unless searching)"]
    end
```

**Sources:** [public/scripts/tags.js:315-320](), [public/scripts/tags.js:447-449](), [public/scripts/tags.js:369-408]()

---

## FilterHelper Architecture

### Overview

The `FilterHelper` class ([public/scripts/filters.js:78-330]()) coordinates multiple filter types (search, tags, favorites, folders). Distinct instances manage different UI lists: `entitiesFilter` for characters, `personasFilter` for user profiles, and group-specific filters.

Title: FilterHelper Contexts
```mermaid
graph TB
    subgraph "FilterHelper Instances"
        entitiesFilter["entitiesFilter<br/>(main character list)"]
        groupCandidatesFilter["groupCandidatesFilter<br/>(add members to group)"]
        groupMembersFilter["groupMembersFilter<br/>(current group members)"]
        personasFilter["personasFilter<br/>(persona list)"]
    end
    
    subgraph "FilterHelper Class"
        FilterHelper["FilterHelper class"]
        FilterHelper --> onDataChanged["onDataChanged callback"]
        FilterHelper --> filterData["filterData object"]
        FilterHelper --> scoreCache["scoreCache Map"]
    end
```

**Sources:** [public/scripts/filters.js:78-166](), [public/scripts/tags.js:8](), [public/scripts/tags.js:18](), [public/scripts/tags.js:19]()

### Filter Application Pipeline

The `applyFilters(data)` method processes entities through a sequence of filter functions. It supports fuzzy search weighting via a `scoreCache`.

Title: Filtering Pipeline Sequence
```mermaid
sequenceDiagram
    participant Caller
    participant FilterHelper
    participant searchFilter
    participant tagFilter
    participant favFilter
    
    Caller->>FilterHelper: applyFilters(entities)
    FilterHelper->>searchFilter: filterFunctions[FILTER_TYPES.SEARCH]
    searchFilter->>FilterHelper: Filtered by fuzzy search
    
    FilterHelper->>tagFilter: filterFunctions[FILTER_TYPES.TAG]
    tagFilter->>FilterHelper: Filtered by Selected/Excluded tags
    
    FilterHelper->>favFilter: filterFunctions[FILTER_TYPES.FAV]
    favFilter->>FilterHelper: Filtered by entity.fav status
    
    FilterHelper->>Caller: Final filtered data
```

**Sources:** [public/scripts/filters.js:265-294](), [public/scripts/filters.js:144-152](), [public/scripts/filters.js:83-85]()

### Three-State Tag Filter Logic

Tags in filter panels support three states: **UNDEFINED** (no filter), **SELECTED** (must have tag), and **EXCLUDED** (must not have tag).

Title: Tag State Toggle
```mermaid
stateDiagram-v2
    [*] --> UNDEFINED: Default
    UNDEFINED --> SELECTED: Click 1
    SELECTED --> EXCLUDED: Click 2
    EXCLUDED --> UNDEFINED: Click 3
    
    note right of SELECTED: filterData.selected[]
    note right of EXCLUDED: filterData.excluded[]
```

**Sources:** [public/scripts/tags.js:1060-1103](), [public/scripts/filters.js:35-42]()

---

## UI Components and Rendering

### Tag List Rendering

The `printTagList()` function handles the dynamic generation of tag elements, applying custom colors and attaching interaction handlers.

| Option | Behavior |
| :--- | :--- |
| `removable` | Shows a delete icon to unassign tag from entity |
| `selectable` | Enables the three-state filter toggle |
| `addable` | Renders an input field to add new tags |
| `maxTag` | Limits the number of tags shown before a "more" expander |

**Sources:** [public/scripts/tags.js:1321-1439]()

### Bogus Folder Drilldown Navigation

When a folder is selected, `printTagFilters()` renders a breadcrumb-style drilldown UI to allow navigating back up the hierarchy.

Title: Drilldown UI Flow
```mermaid
graph TB
    subgraph "Folder Drilldown UI"
        Drilldown["rm_tag_bogus_drilldown"]
        
        Drilldown --> BackButton["Back button"]
        Drilldown --> FolderChain["Folder path chain"]
        
        BackButton --> ClickBack["chooseBogusFolder(..., 'back')"]
        ClickBack --> RemoveLast["Pop last folder from selection"]
    end
```

**Sources:** [public/scripts/tags.js:456-460](), [public/scripts/tags.js:478-494](), [public/scripts/tags.js:1441-1522]()

### CSS and Layout Customization

The UI utilizes specific CSS classes to handle tag visibility and organization layouts.

| Class | Purpose |
| :--- | :--- |
| `.tag.excluded` | Renders a red border and a cross overlay (`\d7`) on excluded tags. |
| `.tag.indicator` | Renders a dot (`\25CF`) to indicate active states. |
| `.rm_tag_filter .tag` | Used in the right menu; standard tags are hidden unless `actionable`. |

**Sources:** [public/css/tags.css:194-216](), [public/css/tags.css:246-260](), [public/css/tags.css:66-68]()

---

## Integration and Contexts

### Group Chat Integration

Groups utilize separate `FilterHelper` instances: `groupCandidatesFilter` and `groupMembersFilter`. Context detection via `getFilterHelper()` ensures that clicking a tag in the "Add Members" list only affects that specific list, not the main character sidebar.

Title: Group Filter Context Resolution
```mermaid
graph TB
    subgraph "Context Detection"
        GetHelper["getFilterHelper(listSelector)"]
        GetHelper --> CheckMembers["In #currentGroupMembers?"]
        CheckMembers --> |Yes| MembHelper["groupMembersFilter"]
        
        CheckMembers --> |No| CheckCandidates["In #unaddedCharList?"]
        CheckCandidates --> |Yes| CandHelper["groupCandidatesFilter"]
        CheckCandidates --> |No| MainHelper["entitiesFilter"]
    end
```

**Sources:** [public/scripts/tags.js:94-110](), [public/scripts/tags.js:150-163]()

### Persona Tagging

Personas use the same `tag_map` structure. The `user_avatar` filename serves as the key. The `personasFilter` instance handles filtering the persona selection drawer based on these tags, using `fuzzySearchPersonas` for the search component.

**Sources:** [public/scripts/filters.js:1](), [public/scripts/filters.js:191-204]()

---

# Page: Personas and User Identity

# Personas and User Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/login.css](public/css/login.css)
- [public/login.html](public/login.html)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/login.js](public/scripts/login.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/templates/admin.html](public/scripts/templates/admin.html)
- [public/scripts/templates/userProfile.html](public/scripts/templates/userProfile.html)
- [public/scripts/user.js](public/scripts/user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/endpoints/users-admin.js](src/endpoints/users-admin.js)
- [src/endpoints/users-private.js](src/endpoints/users-private.js)

</details>



This page documents the persona system in SillyTavern, which allows users to define multiple user profiles (personas) with distinct names, avatars, and descriptions. Personas can be selected globally or locked to specific chats or characters, enabling role-playing scenarios where the user represents different characters in different contexts.

For character-side profile information, see Character Management ([5.1]()). For World Info entries that can be associated with personas, see World Info System ([6.1]()).

---

## Core Concepts

A **persona** in SillyTavern consists of:

- **Avatar ID**: A filename reference to an image file in the `User Avatars/` directory. [public/scripts/personas.js:100]()
- **Display Name**: The name shown in chats (stored in `power_user.personas`). [public/scripts/personas.js:197-198]()
- **Description**: Optional text injected into the prompt context (stored in `power_user.persona_descriptions`). [public/scripts/personas.js:25]()
- **Metadata**: Position, depth, role, lorebook association, and title. [public/scripts/personas.js:104-105]()

Personas support three locking mechanisms:
- **Default Persona**: Applied to all new chats unless overridden. [public/scripts/personas.js:82]()
- **Character Lock**: Specific persona used when chatting with a character/group. [public/scripts/personas.js:85]()
- **Chat Lock**: Specific persona locked to the current chat session. [public/scripts/personas.js:84]()

Sources: [public/scripts/personas.js:80-108](), [public/scripts/personas.js:197-198]()

---

## Persona State Management

The active persona is resolved through a hierarchy of data entities. The system uses `accountStorage` for UI state persistence like grid views. [public/scripts/personas.js:128-130]() In multi-user environments, user identity is further governed by the `currentUser` object and session handles. [public/scripts/user.js:10-56]()

| Entity | Code Reference | Purpose |
|--------|----------------|---------|
| `user_avatar` | `export let user_avatar` | The currently active global persona ID (avatar filename). [public/scripts/personas.js:108]() |
| `PersonaState` | `typedef {object} PersonaState` | Defines the structure of a persona's configuration and locks. [public/scripts/personas.js:80-87]() |
| `personasFilter` | `FilterHelper` | Manages searching and filtering in the persona selection UI. [public/scripts/personas.js:111]() |
| `USER_AVATAR_PATH` | `const USER_AVATAR_PATH` | Server-side directory for user images (`User Avatars/`). [public/scripts/personas.js:100]() |
| `currentUser` | `export let currentUser` | The authenticated user profile (handle, name, admin status). [public/scripts/user.js:10]() |

### Persona State and Code Entity Association

```mermaid
graph TB
    subgraph "SillyTavern Data Entities"
        UA["user_avatar (String ID)"]
        PU_P["power_user.personas (Map)"]
        PU_D["power_user.persona_descriptions (Map)"]
        PU_DP["power_user.default_persona (ID)"]
    end
    
    subgraph "PersonaDescriptor Object"
        Desc["description: string"]
        Pos["position: enum"]
        Depth["depth: number"]
        Role["role: enum"]
        LB["lorebook: string"]
    end
    
    subgraph "Resolution Hierarchy (Code Entities)"
        ChatLock["chat_metadata.persona"]
        CharLock["character.data.extensions.persona"]
        GroupLock["group.persona"]
        AccountStorage["accountStorage (GRID_STORAGE_KEY)"]
    end
    
    UA -->|"Key for"| PU_P
    UA -->|"Key for"| PU_D
    PU_D -->|"Structure"| Desc
    PU_D -->|"Structure"| Pos
    PU_D -->|"Structure"| Depth
    PU_D -->|"Structure"| Role
    PU_D -->|"Structure"| LB
    
    ChatLock -->|"Overrides"| CharLock
    CharLock -->|"Overrides"| GroupLock
    GroupLock -->|"Overrides"| PU_DP
    PU_DP -->|"Fallback"| UA
    AccountStorage -->|"Controls"| GridView["#user_avatar_block.gridView"]
```

Sources: [public/scripts/personas.js:80-111](), [public/scripts/personas.js:25](), [public/scripts/personas.js:128-130](), [public/script.js:236-243](), [public/scripts/user.js:10-56]()

---

## Persona Selection Flow

The `setUserAvatar` function orchestrates the persona change, updating the global `user_avatar` variable and refreshing UI elements. It also triggers a settings save and emits a `PERSONA_CHANGED` event via the central `eventSource`. [public/scripts/personas.js:154-167]()

### Selection Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant UI as personas.js (DOM)
    participant Core as personas.js (Logic)
    participant Script as script.js
    participant Events as eventSource
    
    User->>UI: Click Persona Avatar [data-avatar-id]
    UI->>Core: setUserAvatar(imgfile)
    Note over Core: Updates global user_avatar variable
    Core->>Core: reloadUserAvatar()
    Note over Core: Scans .mes elements for is_user=true
    Core->>UI: updatePersonaUIStates()
    Core->>Core: selectCurrentPersona()
    Core->>Events: emit(event_types.PERSONA_CHANGED, user_avatar)
    Core->>Script: saveSettingsDebounced()
    Script-->>Core: Persistence triggered
```

Sources: [public/scripts/personas.js:154-167](), [public/scripts/personas.js:169-180](), [public/script.js:239-241]()

---

## Persona Description Injection

Persona descriptions are injected into the prompt context based on their configured position, defined in `persona_description_positions`. [public/scripts/personas.js:88-98]()

| Position | Enum Value | Description |
|----------|-----------|-------------|
| `IN_PROMPT` | 0 | Injected into story string/main prompt |
| `TOP_AN` | 2 | Before Author's Note |
| `BOTTOM_AN` | 3 | After Author's Note |
| `AT_DEPTH` | 4 | At specified depth in chat history |
| `NONE` | 9 | Not injected |

The `getOrCreatePersonaDescriptor` function retrieves the descriptor object for a persona, while `setPersonaDescription` updates it. [public/scripts/personas.js:25]()

Sources: [public/scripts/personas.js:88-98](), [public/scripts/personas.js:25]()

---

## Persona Connections and Switching

A `PersonaConnection` links a persona to a specific character or group entity. [public/scripts/personas.js:72-75]() This allows the UI to automatically switch personas when a specific character or group is selected. The logic often interfaces with `chat_metadata` to persist these connections within a specific session. [public/scripts/personas.js:6]()

### Persona Logic and Prompt Flow

```mermaid
graph LR
    subgraph "Natural Language Input"
        Input["User Input / Macros"]
    end

    subgraph "Code Entity Space"
        SC["SlashCommandParser"]
        ME["MacroEngine"]
        PM["PromptManager.js"]
        Perso["personas.js"]
    end

    Input -->|"Parse"| SC
    SC -->|"Identify {{user}}"| ME
    ME -->|"Lookup"| Perso
    Perso -->|"Retrieve user_avatar"| PM
    PM -->|"Inject into Context"| FinalPrompt["Final API Payload"]
```

Sources: [public/scripts/personas.js:72-75](), [public/scripts/personas.js:6](), [public/script.js:236-243]()

---

## UI and Visual Presentation

Persona avatars can be displayed in different modes (Grid vs List) controlled by `switchPersonaGridView`. [public/scripts/personas.js:127-130]() The appearance is influenced by the `power_user` avatar styles, which supports ROUND, RECTANGULAR, SQUARE, and ROUNDED modes. [public/scripts/power-user.js:95-100]()

| CSS Class / Setting | Reference | Effect |
|-----------|------|--------|
| `.gridView` | [public/scripts/personas.js:129]() | Enables grid layout for the persona management block. |
| `avatar_style` | [public/scripts/power-user.js:141]() | Controls shape (ROUND, RECTANGULAR, SQUARE, ROUNDED). |
| `never_resize_avatars` | [public/scripts/power-user.js:145]() | Prevents UI scaling of persona images. |

Sources: [public/scripts/personas.js:127-130](), [public/scripts/power-user.js:95-100](), [public/scripts/power-user.js:141-145]()

---

## Persona Operations

### Creating and Converting
1. **Avatar Upload**: Handled via `setUserAvatar` after an image is uploaded and processed. [public/scripts/personas.js:154]()
2. **Character to Persona**: SillyTavern allows converting a character into a persona via `characterToEntity`. [public/scripts/personas.js:3]()
    - Swaps `{{char}}` and `{{user}}` macros during conversion.
    - Copies character description and personality into the persona's metadata.

### Token Management
The persona editor provides real-time token count feedback. It uses `getTokenCountAsync` to interface with the active tokenizer selected in `power_user.tokenizer`. [public/scripts/personas.js:26](), [public/scripts/power-user.js:118]()

Sources: [public/scripts/personas.js:26](), [public/scripts/personas.js:3](), [public/scripts/power-user.js:118]()

---

# Page: Backgrounds and Theming

# Backgrounds and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/backgrounds.css](public/css/backgrounds.css)
- [public/css/mobile-styles.css](public/css/mobile-styles.css)
- [public/scripts/a11y.js](public/scripts/a11y.js)
- [public/scripts/backgrounds.js](public/scripts/backgrounds.js)
- [public/scripts/dynamic-styles.js](public/scripts/dynamic-styles.js)
- [public/scripts/keyboard.js](public/scripts/keyboard.js)
- [public/scripts/swipe-picker.js](public/scripts/swipe-picker.js)
- [src/endpoints/moving-ui.js](src/endpoints/moving-ui.js)
- [src/endpoints/quick-replies.js](src/endpoints/quick-replies.js)
- [src/endpoints/themes.js](src/endpoints/themes.js)
- [src/endpoints/worldinfo.js](src/endpoints/worldinfo.js)

</details>



## Purpose and Scope

This document describes the background management system and theming architecture in SillyTavern. The background system (`backgrounds.js`) manages custom images displayed behind the chat interface, supporting both global and chat-specific backgrounds with lazy loading, thumbnail caching, and multiple fitting modes. The theming system controls visual appearance through CSS custom properties (`--SmartTheme*` variables), UI mode toggles (`mobile-styles.css`), and dynamic focus style generation (`dynamic-styles.js`).

---

## Background System Architecture

The background system manages images displayed behind the chat interface, supporting two distinct scopes: global backgrounds that apply across all chats, and chat-specific backgrounds that override the global setting for individual conversations.

### Background State and Entity Mapping

```mermaid
graph TB
    subgraph "Background State Management"
        BGSettings["background_settings<br/>(public/scripts/backgrounds.js)"]
        ChatMeta["chat_metadata<br/>(public/script.js)"]
        ListMeta["LIST_METADATA_KEY<br/>'chat_backgrounds'"]
    end
    
    subgraph "Background Sources"
        Global["BG_SOURCES.GLOBAL (0)<br/>/api/backgrounds/all"]
        Chat["BG_SOURCES.CHAT (1)<br/>Custom uploads"]
    end
    
    subgraph "Metadata Cache"
        MetaCache["METADATA_CACHE<br/>Map&lt;string, ImageMetadata&gt;"]
        MetaData["ImageMetadata:<br/>- dominantColor<br/>- aspectRatio<br/>- addedTimestamp"]
    end
    
    subgraph "Thumbnail Cache"
        ThumbStorage["THUMBNAIL_STORAGE<br/>(localforage)"]
        ThumbBlobs["THUMBNAIL_BLOBS<br/>Map&lt;string, blobUrl&gt;"]
    end
    
    Global --> BGSettings
    Chat --> ChatMeta
    Chat --> ListMeta
    
    Global --> MetaCache
    Chat --> MetaCache
    MetaCache --> MetaData
    
    Global --> ThumbStorage
    Chat --> ThumbStorage
    ThumbStorage --> ThumbBlobs
    
    BGSettings -.->|"displayed as"| BG1["#bg1<br/>DOM element<br/>background-image"]
    ChatMeta -.->|"overrides"| BG1
```
Sources: [public/scripts/backgrounds.js:14-107](), [public/scripts/backgrounds.js:108-114]()

The system uses primary storage keys for persistence and identification:

| Key | Purpose | Scope |
|---------|---------|-------|
| `background_settings` | Global background state (name, URL, fitting mode) | Global [public/scripts/backgrounds.js:108-114]() |
| `BG_METADATA_KEY` | `custom_background`: Chat-specific locked background URL | Per-chat [public/scripts/backgrounds.js:14]() |
| `LIST_METADATA_KEY` | `chat_backgrounds`: Array of custom backgrounds uploaded to chat | Per-chat [public/scripts/backgrounds.js:15]() |
| `BG_SOURCES` | Enum for `GLOBAL` (0) and `CHAT` (1) sources | Logic [public/scripts/backgrounds.js:68-71]() |

---

## Background Storage and Persistence

### File System and API Flow

The server-side thumbnail system handles the creation of physical thumbnail files on disk, while the client manages a local cache for browser-side performance.

```mermaid
graph TB
    subgraph "Server Entity Space"
        BgsEndpoint["/api/backgrounds/all<br/>(src/endpoints/backgrounds.js)"]
        ThumbEndpoint["/api/thumbnails<br/>(src/endpoints/thumbnails.js)"]
        BgDir["directories.backgrounds"]
        ThumbDir["directories.thumbnailsBg"]
    end
    
    subgraph "Client Entity Space"
        BGJS["public/scripts/backgrounds.js"]
        LocalForage["THUMBNAIL_STORAGE<br/>(localforage instance)"]
        MetaCache["METADATA_CACHE<br/>(Map)"]
    end
    
    BgsEndpoint --> BgDir
    ThumbEndpoint --> ThumbDir
    BGJS -- "Fetch Metadata" --> BgsEndpoint
    BGJS -- "Request Thumb" --> ThumbEndpoint
    BGJS -- "Store Local" --> LocalForage
```
Sources: [src/endpoints/worldinfo.js:17-35](), [public/scripts/backgrounds.js:42-48]()

### Caching and Thumbnails

The system implements a multi-tier caching strategy:

1.  **Server-side Disk Cache**: Thumbnails are stored in a dedicated folder. The server checks `mtimeMs` of the original against `ctimeMs` of the thumbnail to trigger regeneration if the original changed [src/endpoints/worldinfo.js:17-35]().
2.  **Frontend Persistent Storage** (`THUMBNAIL_STORAGE`): A `localforage` instance for backgrounds that cannot be generated server-side [public/scripts/backgrounds.js:42]().
3.  **Metadata Cache** (`METADATA_CACHE`): Stores `ImageMetadata` including `dominantColor` and `aspectRatio` to prevent UI layout shift during lazy loading [public/scripts/backgrounds.js:61](), [public/scripts/backgrounds.js:168-176]().

### Configuration Constants

| Property | Value | Purpose |
|----------|-------|---------|
| `THUMBNAIL_CONFIG.width` | 160 | Target thumbnail width [public/scripts/backgrounds.js:51]() |
| `THUMBNAIL_CONFIG.height` | 90 | Target thumbnail height [public/scripts/backgrounds.js:52]() |
| `ANIMATED_BACKGROUND_EXTENSIONS` | `mp4`, `webp`, `gif`, `apng` | Formats treated as animated [public/scripts/backgrounds.js:55]() |

---

## Theming System Architecture

### CSS Custom Properties (SmartThemes)

Visual identity is driven by CSS variables. These are used extensively across the UI to maintain consistency.

**Core SmartTheme Variables**

| Variable | Usage | Source |
|----------|-------|--------|
| `--SmartThemeBlurTintColor` | Background for dropdowns and overlays | [public/css/backgrounds.css:56]() |
| `--SmartThemeBorderColor` | Standard border color for UI elements | [public/css/backgrounds.css:57]() |
| `--SmartThemeBodyColor` | Primary text color | [public/css/backgrounds.css:256]() |
| `--SmartThemeBlurStrength` | Multiplier for `backdrop-filter` | [public/css/backgrounds.css:211]() |

### Dynamic Style Generation

The `dynamic-styles.js` module ensures that focus states match hover states for accessibility. It uses a `MutationObserver` to watch for new `<link rel="stylesheet">` tags and injects corresponding `:focus-visible` rules.

```mermaid
graph LR
    subgraph "Dynamic Style Pipeline"
        Obs["MutationObserver<br/>(public/scripts/dynamic-styles.js)"]
        Style["applyDynamicFocusStyles()"]
        Rules["processRules()"]
        Inject["getDynamicStyleSheet()"]
    end
    
    subgraph "CSS Rule Space"
        Hover[":hover rule"]
        Focus[":focus-visible rule"]
    end
    
    Obs -- "New Link Tag" --> Style
    Style -- "Scan hoverRules" --> Rules
    Rules -- "Match signatures" --> Focus
    Focus -- "Append to sheet" --> Inject
```
Sources: [public/scripts/dynamic-styles.js:35-111](), [public/scripts/dynamic-styles.js:117-130]()

### Keyboard Interactables and Accessibility

Interactive elements are managed by `keyboard.js` and `a11y.js`. Elements like `.bg_example` and `.bg_tab_button` are registered as interactables to receive consistent focus styling and keyboard navigation.

The `a11y.js` module automatically assigns ARIA roles to UI components based on selectors:
*   `.bg_example` is assigned `role="listitem"` [public/scripts/a11y.js:47-71]().
*   `#bg_tabs .bg_tabs_list` is assigned `role="tablist"` [public/scripts/a11y.js:55-77]().
Sources: [public/scripts/keyboard.js:14](), [public/scripts/keyboard.js:23](), [public/scripts/a11y.js:47-71](), [public/scripts/a11y.js:55-77]()

---

## Background Management Operations

### Lazy Loading and Placeholders

The system uses an `IntersectionObserver` (`lazyLoadObserver`) to load thumbnails only when they enter the viewport [public/scripts/backgrounds.js:99](). 

*   **Placeholders**: Before an image loads, the UI uses a 1x1 transparent PNG (`PNG_PIXEL`) and sets the `backgroundColor` to the `dominantColor` stored in `METADATA_CACHE` [public/scripts/backgrounds.js:29-31](), [public/scripts/backgrounds.js:170-172]().
*   **Aspect Ratio**: `aspect-ratio` is applied from metadata to prevent layout shifts [public/scripts/backgrounds.js:174-175]().

### Fitting Modes

Fitting modes are applied as CSS classes to the `#bg1` element [public/css/backgrounds.css:14-41]().

| Mode | CSS Effect | Source |
|------|------------|--------|
| `cover` | `background-size: cover; background-position: center;` | [public/css/backgrounds.css:19-22]() |
| `contain` | `background-size: contain; background-repeat: no-repeat;` | [public/css/backgrounds.css:25-29]() |
| `stretch` | `background-size: 100% 100%;` | [public/css/backgrounds.css:32-34]() |
| `center` | `background-size: auto; background-position: center;` | [public/css/backgrounds.css:37-41]() |

### Sorting Logic

Backgrounds are sorted using `sortBackgrounds()` [public/scripts/backgrounds.js:122-148]().

| Sort Option | Logic | Source |
|-------------|-------|--------|
| `AZ` / `ZA` | Case-insensitive locale comparison | [public/scripts/backgrounds.js:127-130]() |
| `NEWEST` / `OLDEST` | Comparison of `addedTimestamp` from `METADATA_CACHE` | [public/scripts/backgrounds.js:131-142]() |

---

## Mobile Customization

Mobile-specific styles are defined in `public/css/mobile-styles.css` for viewports under 1000px [public/css/mobile-styles.css:2]().

*   **Grid Layout**: Background thumbnails and folders use a 3-column grid by default on mobile [public/css/mobile-styles.css:36-43]().
*   **Interaction**: Hover-based menus (`.jg-menu`) are disabled and replaced by a `.mobile-only-menu-toggle` button [public/css/mobile-styles.css:104-123]().
*   **Dimensions**: The background drawer expands to `100dvw` on mobile devices [public/css/mobile-styles.css:145-148]().
Sources: [public/css/mobile-styles.css:1-150]()

---

# Page: Localization and Internationalization

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/locales/ar-sa.json](public/locales/ar-sa.json)
- [public/locales/de-de.json](public/locales/de-de.json)
- [public/locales/es-es.json](public/locales/es-es.json)
- [public/locales/fr-fr.json](public/locales/fr-fr.json)
- [public/locales/is-is.json](public/locales/is-is.json)
- [public/locales/it-it.json](public/locales/it-it.json)
- [public/locales/ja-jp.json](public/locales/ja-jp.json)
- [public/locales/ko-kr.json](public/locales/ko-kr.json)
- [public/locales/lang.json](public/locales/lang.json)
- [public/locales/nl-nl.json](public/locales/nl-nl.json)
- [public/locales/pt-pt.json](public/locales/pt-pt.json)
- [public/locales/ru-ru.json](public/locales/ru-ru.json)
- [public/locales/uk-ua.json](public/locales/uk-ua.json)
- [public/locales/vi-vn.json](public/locales/vi-vn.json)
- [public/locales/zh-cn.json](public/locales/zh-cn.json)
- [public/locales/zh-tw.json](public/locales/zh-tw.json)
- [public/scripts/i18n.js](public/scripts/i18n.js)

</details>



This document describes SillyTavern's localization and internationalization (i18n) system, which provides multi-language support for the user interface. The system enables translation of both static UI elements and dynamically generated content through a combination of HTML attribute-based translation and runtime translation functions. It supports over 15 languages, managed through JSON files.

For information about text formatting and markdown processing, see [4.1](). For details about UI theming and styling, see [4.4]().

---

## System Architecture Overview

SillyTavern uses a client-side i18n implementation primarily defined in `public/scripts/i18n.js`. The system manages translations by mapping English keys (or the English text itself) to localized strings stored in JSON files.

### Natural Language to Code Entity Space

The following diagram bridges the user-facing localization features to the underlying code entities.

Title: Localization Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI_Text["Visible UI Labels<br/>'Favorite', 'Delete'"]
        Dynamic_Msg["Dynamic Toasts<br/>'Tag {name} not found'"]
        Attr_Text["Tooltips & Placeholders<br/>'[title]', '[placeholder]'"]
    end

    subgraph "Code Entity Space (public/scripts/i18n.js)"
        direction LR
        localeData["var localeData<br/>(Translation Map)"]
        t_func["function t()<br/>(Template Literal Tag)"]
        translate_func["function translate()<br/>(Key Lookup)"]
        translateElement["function translateElement()<br/>(DOM Updater)"]
        MutationObserver["MutationObserver<br/>(Auto-translate new nodes)"]
    end

    UI_Text -.->|Managed by| translateElement
    Dynamic_Msg -.->|Generated by| t_func
    Attr_Text -.->|Processed by| translateElement
    
    translateElement -->|Calls| translate_func
    t_func -->|Calls| translate_func
    translate_func -->|Reads| localeData
    MutationObserver -->|Triggers| translateElement
```

**Code Interaction Diagram**

The system operates through a two-phase translation process: static HTML elements are translated via `data-i18n` attributes, while dynamic content uses the `t` template literal function. A `MutationObserver` ensures that any elements added to the DOM dynamically are automatically translated if they possess the `data-i18n` attribute [public/scripts/i18n.js:45-61]().

Sources: [public/scripts/i18n.js:10](), [public/scripts/i18n.js:45-61](), [public/scripts/i18n.js:81-87](), [public/scripts/i18n.js:101-111](), [public/scripts/i18n.js:149-168]()

---

## Translation File Structure

### Locale File Organization

Translation files are stored in `public/locales/` using a flat JSON structure. The filenames follow the `{language}-{country}.json` convention in lowercase.

| File Path | Language | Primary Purpose |
|-----------|----------|-----------------|
| `public/locales/zh-cn.json` | Simplified Chinese | Comprehensive UI translation [public/locales/zh-cn.json:1-10]() |
| `public/locales/zh-tw.json` | Traditional Chinese | Localization for Taiwan [public/locales/zh-tw.json:1-10]() |
| `public/locales/ru-ru.json` | Russian | Detailed technical parameter descriptions [public/locales/ru-ru.json:11-17]() |
| `public/locales/fr-fr.json` | French | European localization [public/locales/fr-fr.json:1-10]() |
| `public/locales/ja-jp.json` | Japanese | CJK character support [public/locales/ja-jp.json:1-10]() |
| `public/locales/ko-kr.json` | Korean | Hangul support [public/locales/ko-kr.json:1-10]() |
| `public/locales/es-es.json` | Spanish | European Spanish [public/locales/es-es.json:1-10]() |
| `public/locales/ar-sa.json` | Arabic | RTL language support [public/locales/ar-sa.json:1-10]() |
| `public/locales/vi-vn.json` | Vietnamese | Southeast Asian localization [public/locales/vi-vn.json:1-10]() |
| `public/locales/nl-nl.json` | Dutch | European localization [public/locales/nl-nl.json:1-10]() |
| `public/locales/uk-ua.json` | Ukrainian | Eastern European localization [public/locales/uk-ua.json:1-10]() |

### Translation Key Types

Locale files contain different types of keys to handle various UI requirements:

1.  **Static Keys**: Simple string-to-string mapping (e.g., `"Favorite": "星标"` [public/locales/zh-cn.json:2]()).
2.  **Description Keys**: Detailed explanations for settings (e.g., `"Top_P_desc"` [public/locales/zh-cn.json:121](), [public/locales/ru-ru.json:13](), [public/locales/zh-tw.json:100]()).
3.  **Template Keys**: Keys designed for variable interpolation (e.g., `"Tag ${0} not found."` [public/scripts/i18n.js:70]()).
4.  **Format Templates**: Placeholders for structured prompt content (e.g., `"scenario_format_template_part_1"` [public/locales/zh-cn.json:99](), [public/locales/ko-kr.json:78]()).

Sources: [public/locales/zh-cn.json:1-121](), [public/scripts/i18n.js:70](), [public/locales/ru-ru.json:1-17](), [public/locales/zh-tw.json:1-100](), [public/locales/ko-kr.json:78-83]()

---

## Technical Implementation

### HTML Attribute-Based Translation

The `translateElement` function parses the `data-i18n` attribute on HTML nodes. It supports translating the element's `textContent` or specific attributes using a bracketed prefix [public/scripts/i18n.js:149-168]().

| Syntax Example | Target | Resulting Operation |
|----------------|--------|---------------------|
| `data-i18n="Delete"` | Inner Text | `element.textContent = localeData['Delete']` |
| `data-i18n="[title]Favorite"` | Title Attribute | `element.setAttribute('title', localeData['Favorite'])` |
| `data-i18n="[placeholder]Search"` | Placeholder | `element.setAttribute('placeholder', localeData['Search'])` |

Sources: [public/scripts/i18n.js:152-167]()

### Runtime Translation (The `t` Function)

For JavaScript-driven content (like toast notifications or dynamic popups), the `t` function provides a tagged template literal interface. It automatically handles positional arguments by converting them to `${index}` placeholders before lookup [public/scripts/i18n.js:81-87]().

```javascript
// Usage in code
import { t } from './i18n.js';
const tagName = "Adventure";
toastr.warning(t`Tag ${tagName} not found.`); 
// Internal key lookup: "Tag ${0} not found."
```

Sources: [public/scripts/i18n.js:68-87]()

---

## Initialization and Data Flow

The following diagram details the lifecycle of the i18n system from boot to active translation.

Title: Initialization and Data Flow
```mermaid
sequenceDiagram
    participant Browser as Browser/LocalStorage
    participant I18n as i18n.js
    participant Server as Server (/locales/*.json)
    participant DOM as Document Object Model

    Note over I18n: Application Start
    I18n->>Browser: localStorage.getItem('language')
    Browser-->>I18n: locale code (e.g., 'zh-cn')
    I18n->>I18n: determine localeFile (fallback to navigator.language)
    I18n->>Server: fetch('./locales/zh-cn.json')
    Server-->>I18n: JSON Data
    I18n->>I18n: Set localeData variable
    
    Note over I18n: Post-Load
    I18n->>DOM: querySelectorAll('[data-i18n]')
    loop For Each Element
        I18n->>DOM: translateElement(node)
    end
    
    Note over DOM: Runtime Change
    DOM->>I18n: MutationObserver detects new node
    I18n->>DOM: translateElement(newNode)
```

**Initialization Flow**

The system prioritizes user-selected overrides in `localStorage` via `storageKey` [public/scripts/i18n.js:4-5](), then falls back to browser language settings [public/scripts/i18n.js:6](), and finally defaults to English ('en'). The `getLocaleData` function asynchronously fetches the JSON mapping from the server [public/scripts/i18n.js:118-133]().

Sources: [public/scripts/i18n.js:4-10](), [public/scripts/i18n.js:45-61](), [public/scripts/i18n.js:118-133]()

---

## Localization Management

### Missing Translation Tracking

The system includes a debug utility to track missing keys. When `trackMissingDynamicTranslate` is enabled, any failed lookup via `translate()` is added to a tracking set [public/scripts/i18n.js:107-109](). Developers can use `getMissingTranslations()` to retrieve a list of untranslated keys across supported languages [public/scripts/i18n.js:180-196]().

### Adding Dynamic Data

Extensions or external modules can inject additional localization data at runtime using `addLocaleData(localeId, data)`. This ensures that dynamically loaded modules can contribute to the global translation map without requiring modifications to the core locale JSON files [public/scripts/i18n.js:22-39]().

| Function | Parameter | Role |
|----------|-----------|------|
| `getCurrentLocale()` | None | Returns the active language code (e.g., "ru-ru") [public/scripts/i18n.js:15]() |
| `findLang(language)` | `language` | Validates if a language code is supported against `langs` [public/scripts/i18n.js:139-146]() |
| `getLocaleData(language)` | `language` | Asynchronously fetches and parses the JSON file [public/scripts/i18n.js:118-133]() |
| `translate(text, key)` | `text`, `key` | Core lookup function for `localeData` [public/scripts/i18n.js:101-111]() |

Sources: [public/scripts/i18n.js:15](), [public/scripts/i18n.js:22-39](), [public/scripts/i18n.js:101-111](), [public/scripts/i18n.js:118-146](), [public/scripts/i18n.js:180-196]()

---

# Page: Accessibility and Keyboard Navigation

# Accessibility and Keyboard Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/backgrounds.css](public/css/backgrounds.css)
- [public/css/mobile-styles.css](public/css/mobile-styles.css)
- [public/scripts/RossAscends-mods.js](public/scripts/RossAscends-mods.js)
- [public/scripts/a11y.js](public/scripts/a11y.js)
- [public/scripts/backgrounds.js](public/scripts/backgrounds.js)
- [public/scripts/browser-fixes.js](public/scripts/browser-fixes.js)
- [public/scripts/dynamic-styles.js](public/scripts/dynamic-styles.js)
- [public/scripts/keyboard.js](public/scripts/keyboard.js)
- [public/scripts/secrets.js](public/scripts/secrets.js)
- [public/scripts/slash-commands.js](public/scripts/slash-commands.js)
- [public/scripts/swipe-picker.js](public/scripts/swipe-picker.js)
- [src/constants.js](src/constants.js)
- [src/endpoints/secrets.js](src/endpoints/secrets.js)

</details>



This page documents SillyTavern's accessibility and keyboard navigation systems. These systems ensure that the application is usable with keyboard-only input and follows WCAG accessibility guidelines through proper ARIA attributes and focus management.

For UI theming and visual customization, see [Backgrounds and Theming](4.4). For localization features, see [Localization and Internationalization](4.5).

## System Overview

SillyTavern's accessibility infrastructure consists of three coordinated subsystems:

1.  **Keyboard Navigation System** (`public/scripts/keyboard.js`) - Manages focus states, tabindex assignment, and keyboard interaction patterns.
2.  **ARIA Attribute System** (`public/scripts/a11y.js`) - Applies semantic roles and accessibility attributes to UI elements.
3.  **Dynamic Focus Styling** (`public/scripts/dynamic-styles.js`) - Automatically generates `:focus-visible` styles from existing `:hover` styles.

These systems work together to provide a consistent, accessible experience across the entire application without requiring manual ARIA or focus styling for each component.

### Accessibility Subsystem Interaction

The following diagram illustrates how the accessibility modules interact with the DOM and CSS to enforce keyboard navigation and ARIA compliance.

**Title: Accessibility Subsystem Interaction**
```mermaid
graph TB
    subgraph "Accessibility_Infrastructure"
        KeyboardJS["keyboard.js<br/>Focus & Tabindex Management"]
        A11yJS["a11y.js<br/>ARIA Attributes"]
        DynamicStyles["dynamic-styles.js<br/>Focus Style Generation"]
    end
    
    subgraph "DOM_Observation"
        MutationObs["MutationObserver<br/>Monitors DOM Changes"]
    end
    
    subgraph "UI_Components"
        Buttons["Buttons & Controls<br/>.menu_button, .right_menu_button"]
        Lists["Lists & Grids<br/>#rm_print_characters_block"]
        Inputs["Form Elements<br/>select, textarea, input"]
        Custom["Custom Controls<br/>.custom_interactable"]
    end
    
    subgraph "Stylesheets"
        MainCSS["Core Stylesheets<br/>style.css, tags.css, etc."]
        ExtCSS["Extension Stylesheets<br/>scripts/extensions/**/*.css"]
        DynamicSheet["Dynamic Stylesheet<br/>dynamicStyleSheet"]
    end
    
    MutationObs -->|"Detects new elements"| KeyboardJS
    MutationObs -->|"Detects new elements"| A11yJS
    MutationObs -->|"Detects new stylesheets"| DynamicStyles
    
    KeyboardJS -->|"Sets tabindex"| Buttons
    KeyboardJS -->|"Sets tabindex"| Lists
    KeyboardJS -->|"Sets tabindex"| Custom
    
    A11yJS -->|"Sets role attributes"| Buttons
    A11yJS -->|"Sets role attributes"| Lists
    
    DynamicStyles -->|"Processes hover rules"| MainCSS
    DynamicStyles -->|"Processes hover rules"| ExtCSS
    DynamicStyles -->|"Inserts focus-visible rules"| DynamicSheet
    
    DynamicSheet -->|"Styles focus states"| Buttons
    DynamicSheet -->|"Styles focus states"| Lists
    DynamicSheet -->|"Styles focus states"| Custom
```
Sources: `[public/scripts/keyboard.js:46-58]()`, `[public/scripts/dynamic-styles.js:10-26]()`

## Keyboard Navigation System

The keyboard navigation system is implemented in `public/scripts/keyboard.js`. It automatically identifies interactive elements and manages their keyboard accessibility state.

### Interactable Types

The system recognizes specific CSS selectors as keyboard-interactable controls. These are defined in the `interactableSelectors` array `[public/scripts/keyboard.js:2-29]()`:

| Selector Pattern | Purpose | Examples |
| :--- | :--- | :--- |
| `.menu_button` | General menu buttons | Settings, API selection |
| `.right_menu_button` | Drawer menu buttons | Character management |
| `.drawer-icon` | Main menu bar icons | Extensions, personas |
| `.character_select`, `.group_select` | Entity selection cards | Character list items |
| `.tag .tag_remove` | Tag removal buttons | Tag management |
| `.bg_example` | Background thumbnails | Background selection |
| `.mes_buttons .mes_button` | Message inline buttons | Edit, delete, regenerate |
| `.swipe_left`, `.swipe_right` | Swipe navigation | Message variations |
| `.select_chat_block` | Past chat entries | Chat history selection |
| `.swipe_picker_block` | Swipe history popup entries | Swipe picker navigation |

Sources: `[public/scripts/keyboard.js:2-29]()`, `[public/scripts/swipe-picker.js:131-157]()`

### CSS Classes for State Management

The system uses four primary CSS classes to manage interactable state `[public/scripts/keyboard.js:36-40]()`:

*   **`interactable`** (`INTERACTABLE_CONTROL_CLASS`) - Applied to all keyboard-navigable controls.
*   **`custom_interactable`** (`CUSTOM_INTERACTABLE_CONTROL_CLASS`) - Manually registered controls via `makeKeyboardInteractable()`.
*   **`not_focusable`** (`NOT_FOCUSABLE_CONTROL_CLASS`) - Temporarily excludes from keyboard navigation.
*   **`disabled`** (`DISABLED_CONTROL_CLASS`) - Marks control as disabled.

### Interactable Registration Flow

When new elements are added to the DOM, they are processed by a `MutationObserver` that checks if they match the interactable criteria.

**Title: Keyboard Interactable Registration Sequence**
```mermaid
sequenceDiagram
    participant DOM as "DOM Element Added"
    participant Observer as "MutationObserver"
    participant Check as "isKeyboardInteractable()"
    participant Make as "makeKeyboardInteractable()"
    participant State as "hasDisabledOrNotFocusableAncestor()"
    participant TabIndex as "Tabindex Assignment"
    
    DOM->>Observer: Element inserted
    Observer->>Check: Check if matches selector
    Check->>Check: Test against interactableSelectors[]
    
    alt Matches selector
        Check-->>Make: true
        Make->>State: Check for disabled/not_focusable in ancestors
        
        alt Not disabled/not_focusable
            State->>TabIndex: Set tabindex="0"
            TabIndex->>DOM: Element focusable
        else Disabled or not_focusable
            State->>TabIndex: Remove tabindex
            TabIndex->>DOM: Element not focusable
        end
        
        Make->>DOM: Add .interactable class
    else Does not match
        Check-->>Observer: false
    end
```
Sources: `[public/scripts/keyboard.js:46-78]()`, `[public/scripts/keyboard.js:110-153]()`

### Focus Management and Tabindex

The `makeKeyboardInteractable()` function manages `tabindex` attributes based on element state `[public/scripts/keyboard.js:121-153]()`:

*   **Normal interactable**: `tabindex="0"` (Included in tab order).
*   **Disabled/Not focusable**: `tabindex` removed (Excluded from navigation).
*   **Parent State**: The system checks ancestors for `disabled` or `not_focusable` classes using `hasDisabledOrNotFocusableAncestor()` `[public/scripts/keyboard.js:138-146]()`, ensuring child elements respect parent state.

## Dynamic Focus Styling System

The `public/scripts/dynamic-styles.js` module automatically generates `:focus-visible` styles from existing `:hover` styles, ensuring visual consistency between mouse and keyboard interactions.

### Focus Style Generation Logic

The system iterates through all active stylesheets and looks for `:hover` rules. If a corresponding focus rule is missing, it creates one.

**Title: Dynamic Focus Style Generation**
```mermaid
graph TD
    Start["Start: Process Stylesheet"] --> ProcessRules["processRules()<br/>Iterate CSSRuleList"]
    
    ProcessRules --> CheckType{Rule Type?}
    
    CheckType -->|"CSSImportRule"| Import["Process Imported Sheet<br/>Recursively"]
    CheckType -->|"CSSStyleRule"| Style["Parse Selectors"]
    CheckType -->|"CSSMediaRule"| Media["Recurse with @media wrapper"]
    
    Style --> HasHover{Contains :hover?}
    HasHover -->|"Yes"| StoreHover["Store hover rule with wrappers"]
    HasHover -->|"No"| CheckFocus{Contains :focus?}
    
    CheckFocus -->|"Yes"| StoreFocus["Mark as existing focus rule"]
    CheckFocus -->|"No"| ProcessRules
    
    StoreHover --> ProcessRules
    StoreFocus --> ProcessRules
    
    ProcessRules --> Done{More rules?}
    Done -->|"No"| Generate["Generate Missing Focus Rules"]
    
    Generate --> ForEach["For each hover rule"]
    ForEach --> HasMatch{Matching focus exists?}
    
    HasMatch -->|"No"| Create["Create :focus-visible rule"]
    Create --> Insert["Insert into dynamicStyleSheet"]
    
    Insert --> ForEach
    ForEach --> End["End"]
```
Sources: `[public/scripts/dynamic-styles.js:35-151]()`

### Wrapper Chain Handling

The system preserves conditional contexts (media queries, feature queries, container queries) when generating focus styles `[public/scripts/dynamic-styles.js:85-96]()`. The `wrapperSignature()` function creates unique keys for wrapper chains to distinguish identical selectors in different contexts `[public/scripts/dynamic-styles.js:50-52]()`.

## Mobile and Touch Considerations

SillyTavern adapts to mobile devices and touch interfaces through responsive CSS and conditional logic.

### Viewport and Layout

Mobile styles in `public/css/mobile-styles.css` provide touch-friendly alternatives:

*   **Viewport Units**: Uses `dvh` and `dvw` for consistent sizing despite mobile browser chrome `[public/css/mobile-styles.css:197-206]()`.
*   **Drawer Behavior**: Drawers like Backgrounds expand to `100dvw` on mobile `[public/css/mobile-styles.css:146-148]()`.
*   **Touch Targets**: Background thumbnails include a `.mobile-only-menu-toggle` target for accessing menus on touch devices `[public/css/mobile-styles.css:69-84]()`.

### Browser-Specific Fixes

The `public/scripts/browser-fixes.js` module applies specific workarounds for browser inconsistencies:

*   **Firefox Copy/Paste**: Addresses an issue in Firefox where copying text with `<q>` elements results in duplicate quotes by transforming `<q>` to `<span>` during the copy event `[public/scripts/browser-fixes.js:5-54]()`.
*   **Mobile Viewport Fixes**: On mobile, it temporarily sets `document.documentElement.style.position = 'fixed'` on resize/orientation change to prevent funky positioning issues, especially in Firefox Mobile `[public/scripts/browser-fixes.js:74-89]()`.
*   **Safari Patch**: Adds a `safari` class to the `body` for Safari and iOS browsers to enable specific CSS adjustments `[public/scripts/browser-fixes.js:56-66]()`.

Sources: `[public/scripts/browser-fixes.js:5-54]()`, `[public/scripts/browser-fixes.js:56-66]()`, `[public/scripts/browser-fixes.js:74-89]()`

### Background and Grid Scaling

The background management system adjusts the number of columns based on screen width:

*   **Desktop Default**: 5 columns (`THUMBNAIL_COLUMNS_DEFAULT_DESKTOP`) `[public/scripts/backgrounds.js:35]()`.
*   **Mobile Default**: 3 columns (`THUMBNAIL_COLUMNS_DEFAULT_MOBILE`) `[public/scripts/backgrounds.js:36]()`.
*   **Responsive CSS**: Column count is controlled via the `--bg-thumb-columns` CSS variable `[public/css/backgrounds.css:92]()`.

Sources: `[public/scripts/backgrounds.js:33-36]()`, `[public/css/mobile-styles.css:38-39]()`

## CSS Focus Styling Patterns

The application uses consistent patterns for visual focus indicators.

*   **Outline Color**: Uses the `--interactable-outline-color` CSS custom property `[public/css/backgrounds.css:131-132]()`.
*   **Focus-Visible**: Prefers `:focus-visible` to ensure focus rings only appear for keyboard users `[public/css/backgrounds.css:129-132]()`.
*   **Focus-Within**: Used for complex components like background tiles to show internal menus when a child is focused `[public/css/backgrounds.css:223-228]()`.

Sources: `[public/css/backgrounds.css:129-132]()`, `[public/css/backgrounds.css:223-228]()`

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>



This document covers the data persistence, storage, and caching systems in SillyTavern. It explains how character cards, chat messages, settings, and other user data are stored, organized, and managed across the filesystem.

For information about specific character card formats and import/export operations, see [Character Management](#5.1). For chat-specific features like backup scheduling and integrity checking, see [Chat Storage and Persistence](#5.2). For user-level settings hierarchy, see [Settings and Configuration Management](#5.3). For asset and file management, see [Asset and File Management](#5.4). For caching strategies, see [Caching Architecture](#5.5).

---

## Overview and Data Root Directory

SillyTavern organizes all user data under a configurable `DATA_ROOT` directory. This root is set during server initialization and determines where all characters, chats, settings, and assets are stored.

**Configuration and Initialization**

The data root is determined by the `CommandLineParser` during startup and stored in a global variable [server.js:8-10]().

```javascript
const cliArgs = new CommandLineParser().parse(process.argv);
globalThis.DATA_ROOT = cliArgs.dataRoot;
```

The default data root is defined as `./data` in the configuration template [default/config.yaml:3]().

**Directory Structure Template**

Each user (or the default user in single-user mode) receives an isolated directory structure based on the `USER_DIRECTORY_TEMPLATE` [src/users.js:19]().

### User Directory Layout

```mermaid
graph TB
    DataRoot["DATA_ROOT/"]
    
    DataRoot --> UserHandle["user_handle/"]
    
    UserHandle --> Characters["characters/"]
    UserHandle --> Chats["chats/"]
    UserHandle --> Groups["groups/"]
    UserHandle --> GroupChats["group chats/"]
    UserHandle --> Worlds["worlds/"]
    UserHandle --> Backgrounds["backgrounds/"]
    UserHandle --> UserImages["User Avatars/"]
    UserHandle --> Sprites["characters/"]
    UserHandle --> Themes["themes/"]
    UserHandle --> Presets["OpenAI Settings/\nKoboldAI Settings/\nTextGen Settings/\nNovelAI Settings/"]
    UserHandle --> Instruct["instruct/"]
    UserHandle --> Context["context/"]
    UserHandle --> SysPrompt["sysprompt/"]
    UserHandle --> Reasoning["reasoning/"]
    UserHandle --> QuickReplies["QuickReplies/"]
    UserHandle --> Backups["backups/"]
    UserHandle --> Uploads["uploads/"]
    UserHandle --> Settings["settings.json"]
    UserHandle --> Secrets["secrets.json"]
    
    Chats --> ChatFiles["character_name/\n  chat1.jsonl\n  chat2.jsonl"]
    GroupChats --> GroupFiles["group_id/\n  chat_id.jsonl"]
    Backups --> ChatBackups["chat_backups/"]
    Backups --> SettingsBackups["settings_backups/"]
    
    DataRoot --> Cache["_cache/\n  characters/\n  thumbnails/"]
```

**User Directory Management**

The `getUserDirectories` function [src/users.js:121]() builds the `UserDirectoryList` structure [src/users.js:75-107](). This ensures all file paths are relative to the user's specific root within `DATA_ROOT`.

Sources: [src/users.js:19](), [src/users.js:75-107](), [src/server-directory.js](), [default/config.yaml:3](), [server.js:9]()

---

## File System Organization

### Multi-User vs Single-User Mode

SillyTavern supports two operational modes controlled by `enableUserAccounts` [src/users.js:29]():

| Mode | Configuration | User Handle | Directory Isolation |
|------|--------------|-------------|---------------------|
| **Single-User** | `false` | `default` | All data under `DATA_ROOT/default/` |
| **Multi-User** | `true` | Per-user unique handle | Data under `DATA_ROOT/{handle}/` |

**User Directory Retrieval**

```mermaid
graph LR
    Request["HTTP Request"] --> Middleware["express-session / passport"]
    Middleware --> UserCheck{"User\nEnabled?"}
    UserCheck -->|Yes| GetDirs["getUserDirectories(handle)"]
    UserCheck -->|No| Error403["403 Forbidden"]
    GetDirs --> CacheCheck{"In\nDIRECTORIES_CACHE?"}
    CacheCheck -->|Yes| Return["Return Cached"]
    CacheCheck -->|No| Build["Build from Template"]
    Build --> Cache["Store in Cache"]
    Cache --> Return
```

The `DIRECTORIES_CACHE` [src/users.js:40]() stores these directory lists to avoid repeated path resolutions and filesystem checks.

**Directory Creation**

The `ensurePublicDirectoriesExist` function [src/users.js:113-130]() is responsible for physically creating these directories on the disk if they do not exist during startup or user creation.

Sources: [src/users.js:29](), [src/users.js:40](), [src/users.js:113-130](), [default/config.yaml:107]()

---

## Character Management

Character cards are central to SillyTavern, encapsulating character data and appearance. They are stored as PNG image files with embedded JSON metadata. This section provides a high-level overview; for detailed information on formats, import/export, and lazy loading, see [Character Management](#5.1).

### Character Card Storage

Character cards are stored as PNG files, leveraging the `tEXt` chunk to embed JSON data. This allows a single file to serve as both a visual avatar and a data container. The `character-card-parser.js` module [src/character-card-parser.js]() handles the reading and writing of this embedded data.

```mermaid
graph TD
    A[Character Card File] --> B{PNG Image}
    A --> C{Embedded JSON Metadata}
    C --> D[Character Name]
    C --> E[Description]
    C --> F[First Message]
    C --> G[Personality]
    C --> H[Scenario]
    C --> I[Message Examples]
    C --> J[Extensions Data]
    B -- "Visual Representation" --> UI[User Interface]
    C -- "Data for AI" --> AI[AI Generation Pipeline]
```
Character data is read using `readCharacterData` [src/endpoints/characters.js:181-209]() and written using the `write` function from `character-card-parser` [src/endpoints/characters.js:19]().

Sources: [src/character-card-parser.js](), [src/endpoints/characters.js:19](), [src/endpoints/characters.js:181-209]()

---

## Chat Storage and Persistence

Chat messages are stored in a JSONL (JSON Lines) format, which facilitates efficient appending of new messages. SillyTavern also implements a robust backup system for chats to prevent data loss. For a detailed explanation of the JSONL format, saving mechanisms, and integrity checks, see [Chat Storage and Persistence](#5.2).

### Chat File Structure

Each chat is stored as a `.jsonl` file, where each line is a self-contained JSON object. The first line typically contains metadata about the chat, including `chat_metadata`, `user_name`, and `character_name`. Subsequent lines represent individual messages.

```json
{"chat_metadata": {}, "user_name": "User", "character_name": "Char"}
{"name": "Char", "is_user": false, "send_date": "2026-01-01T00:00:00.000Z", "mes": "First message", "extra": {}}
{"name": "User", "is_user": true, "send_date": "2026-01-02T00:00:00.000Z", "mes": "Second message", "extra": {}}
```

### Backup System

Chat backups are managed by the `backupChat` function [src/endpoints/chats.js:59-78](), which is throttled using `_.throttle` [src/endpoints/chats.js:96]() to prevent excessive disk writes. The system also handles the removal of old backups based on configured limits [src/endpoints/chats.js:70-74]().

Sources: [src/endpoints/chats.js:59-78](), [src/endpoints/chats.js:96](), [src/endpoints/chats.js:70-74](), [tests/chat-info.test.js:20-25]()

---

## Settings and Configuration Management

SillyTavern manages various settings at global, chat, and character levels. These settings are persisted to disk and can be imported or exported. For a comprehensive overview of the settings hierarchy, persistence mechanisms, and synchronization, see [Settings and Configuration Management](#5.3).

### Settings Persistence

User settings are stored in `settings.json` within each user's root directory [src/users.js:144](). The `backupUserSettings` function [src/endpoints/settings.js:136-156]() creates backups of these settings, with throttling and duplicate prevention mechanisms [src/endpoints/settings.js:164-170]().

```mermaid
graph TD
    A[User Action: Change Setting] --> B{saveSettingsDebounced}
    B --> C{settings.json}
    C --> D[User Directory]
    D --> E[backups/]
    E --> F[settings_user_timestamp.json]
```
The `AUTOSAVE_FUNCTIONS` map [src/endpoints/settings.js:29]() manages throttled autosave calls for each user.

Sources: [src/endpoints/settings.js:29](), [src/endpoints/settings.js:136-156](), [src/endpoints/settings.js:164-170](), [src/users.js:144]()

---

## Asset and File Management

SillyTavern handles various assets, including sprites, backgrounds, and user-uploaded files. This section provides a high-level overview; for details on asset storage, background management, and file attachments, see [Asset and File Management](#5.4).

### Asset Storage

Assets like avatars [src/endpoints/avatars.js:18]() and presets [src/endpoints/presets.js:16-37]() are stored in dedicated subdirectories within the user's data folder. The `getUserDirectories` function [src/users.js:121]() provides the paths to these directories.

```mermaid
graph TD
    A[User Directory] --> B[avatars/]
    A --> C[backgrounds/]
    A --> D[characters/]
    A --> E[uploads/]
    A --> F[OpenAI_Settings/]
    A --> G[KoboldAI_Settings/]
    A --> H[NovelAI_Settings/]
    A --> I[TextGen_Settings/]
    A --> J[instruct/]
    A --> K[context/]
    A --> L[sysprompt/]
    A --> M[reasoning/]
    B -- "User Avatars" --> UI_Avatar[UI Display]
    C -- "Background Images" --> UI_Background[UI Display]
    D -- "Character Sprites" --> UI_Sprites[UI Display]
    E -- "User Uploads" --> Attachments[Chat Attachments]
    F -- "OpenAI Presets" --> AI_OpenAI[AI Config]
    G -- "KoboldAI Presets" --> AI_Kobold[AI Config]
    H -- "NovelAI Presets" --> AI_Novel[AI Config]
    I -- "TextGen Presets" --> AI_TextGen[AI Config]
    J -- "Instruct Templates" --> AI_Instruct[AI Config]
    K -- "Context Templates" --> AI_Context[AI Config]
    L -- "System Prompts" --> AI_SysPrompt[AI Config]
    M -- "Reasoning Templates" --> AI_Reasoning[AI Config]
```

### Content Seeding

Default content, such as presets and templates, is seeded from the `default/content` directory into user directories during initialization via `seedContentForUser` [src/endpoints/content-manager.js:190-197]().

Sources: [src/endpoints/avatars.js:18](), [src/endpoints/presets.js:16-37](), [src/users.js:121](), [src/endpoints/content-manager.js:190-197]()

---

## Caching Architecture

SillyTavern employs a multi-tier caching strategy to optimize performance and reduce disk I/O, particularly for frequently accessed data like character cards. For detailed information on `DiskCache`, `MemoryLimitedMap`, and other caching strategies, see [Caching Architecture](#5.5).

### Two-Tier Cache System

To minimize disk I/O, SillyTavern employs both in-memory and on-disk caching for character metadata.

**Cache Hierarchy**

```mermaid
graph TD
    A[Character Data Request] --> B{memoryCache.has(key)?}
    B -- "Yes" --> C[Return from Memory]
    B -- "No" --> D{diskCache.has(key)?}
    D -- "Yes" --> E[Load from Disk Cache]
    D -- "No" --> F[Parse PNG File]
    F --> G[Store in memoryCache]
    F --> H[Store in diskCache]
    E --> G
    G --> C
    H --> C
```

### Memory Cache (`MemoryLimitedMap`)

The `memoryCache` [src/endpoints/characters.js:31]() is an instance of `MemoryLimitedMap`, which limits its size based on the `performance.memoryCacheCapacity` configuration [src/endpoints/characters.js:30](). This cache is disabled on Android devices to conserve memory [src/endpoints/characters.js:199]().

### Disk Cache (`DiskCache`)

The `DiskCache` class [src/endpoints/characters.js:38-157]() provides persistent storage for character data across server restarts. It uses `node-persist` [src/endpoints/characters.js:108]() and includes a `verify()` method [src/endpoints/characters.js:126-150]() to prune outdated or invalid entries. The cache is synchronized periodically via `syncCacheEntries` [src/endpoints/characters.js:84-97]().

Sources: [src/endpoints/characters.js:30-157](), [src/endpoints/characters.js:181-209](), [src/endpoints/characters.js:199](), [src/util.js]()

---

## Atomic File Operations

To prevent data corruption during power failures or crashes, SillyTavern uses `write-file-atomic` for critical data persistence. This library ensures that a file is either fully written or not written at all, avoiding partial file states.

**Usage Patterns**

- **Characters:** `writeFileAtomicSync` is used when saving character data [src/endpoints/characters.js:8]().
- **Chats:** `writeFileAtomicSync` is used for saving chat files [src/endpoints/chats.js:9]().
- **Settings:** `writeFileAtomicSync` is used for persisting user settings [src/endpoints/settings.js:6]().
- **Users:** `writeFileAtomicSync` is used in user-related file operations [src/users.js:15]().
- **Groups:** `writeFileAtomic` is used for saving group data [src/endpoints/groups.js:7]().

Sources: [src/endpoints/characters.js:8](), [src/endpoints/chats.js:9](), [src/endpoints/settings.js:6](), [src/users.js:15](), [src/util.js:23](), [src/endpoints/groups.js:7]()

---

# Page: Character Management

# Character Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/templates/importCharacters.html](public/scripts/templates/importCharacters.html)
- [src/byaf.js](src/byaf.js)
- [src/character-card-parser.js](src/character-card-parser.js)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/png/encode.js](src/png/encode.js)
- [src/types/byaf.d.ts](src/types/byaf.d.ts)
- [src/types/spec-v2.d.ts](src/types/spec-v2.d.ts)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>



## Purpose and Scope

This document covers the management of character cards in SillyTavern: their storage format, import/export mechanisms, caching strategies, and API endpoints for character operations. Character cards contain the personality, description, and metadata for AI characters that users interact with.

For information about chat message storage, see [Chat Storage and Persistence](5.2). For character sprite assets and expressions, see [Asset and File Management](5.4).

---

## Character Card Specification

### Spec V3 Format (Current)

SillyTavern supports the Character Card V3 specification. Data is embedded as JSON metadata within PNG image files using `tEXt` chunks. V3 takes precedence over V2 during the read process.

**Core Structure (V3):**
```javascript
{
  "spec": "chara_card_v3",
  "spec_version": "3.0",
  "data": {
    "name": "Character Name",
    "description": "Physical description and traits",
    "personality": "Personality traits",
    "scenario": "Current scenario or context",
    "first_mes": "First message from character",
    "mes_example": "Example dialogue",
    "creator_notes": "Notes from the character creator",
    "system_prompt": "System-level instructions",
    "post_history_instructions": "Instructions applied after history",
    "alternate_greetings": ["Greeting 1", "Greeting 2"],
    "character_book": { /* embedded lorebook */ },
    "extensions": {
      "talkativeness": 0.5,
      "fav": false,
      "world": "worldinfo_file.json"
    }
  }
}
```
Sources: [src/character-card-parser.js:31-42](), [src/character-card-parser.js:64-68]()

### Spec V2 and V1 (Legacy)

SillyTavern maintains backwards compatibility with V2 (`chara` keyword in PNG) and V1 (flat JSON). When writing a card, SillyTavern generates both V2 and V3 chunks to ensure the card remains readable by older software while supporting new features.

Sources: [src/character-card-parser.js:15-46](), [src/character-card-parser.js:70-74]()

### Format Processing Logic

The following diagram illustrates how the system bridges raw file data to the internal `Character` entity.

```mermaid
graph TD
    File["PNG File on Disk"]
    Buffer["Buffer (node:buffer)"]
    Extract["extract()<br/>png-chunks-extract"]
    TextChunks["tEXt Chunks"]
    
    ReadV3["read() - Keyword 'ccv3'"]
    ReadV2["read() - Keyword 'chara'"]
    
    Base64["Base64 Decode"]
    JSON["JSON.parse()"]
    
    Standardize["getCharaCardV2()<br/>Standardize Schema"]
    InternalEntity["Character Object<br/>(Internal Code Space)"]

    File -->|"fs.readFileSync()"| Buffer
    Buffer --> Extract
    Extract --> TextChunks
    TextChunks --> ReadV3
    TextChunks --> ReadV2
    ReadV3 -->|"Precedence"| Base64
    ReadV2 -->|"Fallback"| Base64
    Base64 --> JSON
    JSON --> Standardize
    Standardize --> InternalEntity
```
Sources: [src/character-card-parser.js:54-78](), [src/endpoints/characters.js:451-462]()

---

## File System Organization

### Directory Structure

Character data is stored in per-user directory structures defined in `src/users.js`.

```
data/
└── {user_handle}/
    ├── characters/           # Character card PNG files
    │   ├── character1.png
    │   └── {character_name}/ # Character-specific assets
    │       └── expressions/  # Expression sprites (see 8.3)
    ├── chats/               # Chat logs per character (see 5.2)
    └── worlds/              # World Info files (see 6.1)
```
Sources: [src/users.js:71-103](), [src/endpoints/characters.js:408-442]()

---

## Character Card Reading and Caching

### Caching Architecture

SillyTavern employs a multi-tiered caching system to handle large character libraries efficiently, especially on mobile devices.

1.  **MemoryLimitedMap**: An in-memory cache with a configurable size (default 100MB). It evicts old entries when the limit is reached. [src/endpoints/characters.js:30-31]()
2.  **DiskCache**: A class that uses `node-persist` to store parsed JSON results on disk, avoiding expensive PNG metadata extraction on subsequent loads. It includes a `SYNC_INTERVAL` (5 minutes) for cache maintenance. [src/endpoints/characters.js:38-157]()

```mermaid
graph TD
    Req["readCharacterData(path)"]
    Key["getCacheKey()<br/>path + mtimeMs"]
    Mem["memoryCache.get(key)"]
    Disk["diskCache.getItem(key)"]
    Parse["parse(path)<br/>PNG Extraction"]
    
    Req --> Key
    Key --> Mem
    Mem --"Miss"--> Disk
    Disk --"Miss"--> Parse
    Parse -->|"Save"| Disk
    Disk -->|"Save"| Mem
    Mem --"Hit"--> Return["Return Data"]
```
Sources: [src/endpoints/characters.js:31-38](), [src/endpoints/characters.js:38-157](), [src/endpoints/characters.js:162-209]()

### Lazy Loading (Shallow Characters)

When `performance.lazyLoadCharacters` is enabled in `config.yaml` via `getConfigValue('performance.lazyLoadCharacters', false, 'boolean')` [src/endpoints/characters.js:35-36](), the server returns "shallow" character objects to the client. These contain only essential metadata (name, avatar, tags) to populate the character list without loading full descriptions or lorebooks into memory. This is managed by the `useShallowCharacters` flag. [src/endpoints/characters.js:371-395]()

Sources: [src/endpoints/characters.js:35-37](), [src/endpoints/characters.js:371-395]()

---

## Character Import Mechanisms

SillyTavern supports various container formats for importing characters and their associated assets.

### Import Pipeline

| Format | Handler | Description |
| :--- | :--- | :--- |
| **PNG** | `parse()` | Standard Tavern/SillyTavern card with embedded metadata. [src/character-card-parser.js:80-97]() |
| **JSON** | `importFromJson()` | Plain JSON character definition. Supports RisuAI sprite extraction via `importRisuSprites`. [src/endpoints/characters.js:767-873]() |
| **CharX** | `CharXParser` | ZIP-based format containing the card, avatar, and auxiliary assets (sprites, backgrounds). [src/endpoints/characters.js:26]() |
| **BYAF** | `ByafParser` | "Build Your AI Friend" format. Includes scenarios and alternate icons. [src/endpoints/characters.js:25]() |
| **YAML** | `importFromYaml()` | Simplified human-readable character definitions. [src/endpoints/characters.js:1062-1261]()

Sources: [src/endpoints/characters.js:19-26](), [src/endpoints/characters.js:767-873](), [src/endpoints/characters.js:1062-1261](), [src/byaf.js:1-10]()

### BYAF Parsing Details

The `ByafParser` class handles the extraction of "Backyard Archive Format" files. It maps Backyard-specific macros (e.g., `#{character}:`) to SillyTavern macros (e.g., `{{char}}:`). [src/byaf.js:10-22](), [src/byaf.js:30-36]()

*   **Lorebooks**: Converts `loreItems` into SillyTavern `CharacterBook` entries via `convertCharacterBook()`. [src/byaf.js:95-120]()
*   **Greetings**: Maps scenarios to `alternate_greetings` using `formatAlternateGreetings()`. [src/byaf.js:67-87]()
*   **Images**: Extracts character icons from the ZIP buffer using `getCharacterImages()`. [src/byaf.js:207-208]()

Sources: [src/byaf.js:10-22](), [src/byaf.js:30-36](), [src/byaf.js:95-120](), [src/byaf.js:67-87](), [src/byaf.js:207-208]()

---

## Image Processing and Writing

### applyAvatarCropResize

SillyTavern standardizes character avatars to 400x600 pixels using the `Jimp` library. [src/constants.js:15]()

1.  **Cropping**: If the user provides crop coordinates (`x`, `y`, `width`, `height`), the image is cropped. [src/endpoints/characters.js:283-306]()
2.  **Resizing**: The image is resized to `AVATAR_WIDTH` and `AVATAR_HEIGHT`. [src/endpoints/characters.js:283-306]()
3.  **Encoding**: The result is encoded as a PNG. [src/endpoints/characters.js:283-306]()
4.  **Metadata Injection**: The character JSON is base64 encoded and injected into the `tEXt` chunks via the `write` function in `character-card-parser.js`. [src/character-card-parser.js:15-46]()

Sources: [src/endpoints/characters.js:283-306](), [src/character-card-parser.js:15-46](), [src/constants.js:15]()

---

## Recent Chats and Pinned State

The `welcome-screen.js` module manages the display of recent and pinned character interactions on the dashboard.

### PinnedChatsManager
This class handles persistence of pinned status using `accountStorage`.
*   `toggle(recentChat, pinned)`: Toggles the pinned state.
*   `rename(recentChat, newFileName)`: Migrates pinned status when a chat file is renamed.
*   `isPinned(recentChat)`: Checks if a chat is in the `pinnedChats` storage.

Sources: [public/scripts/welcome-screen.js:83-202]()

---

## API Endpoints

### Character Management Routes

The following routes are defined in `src/endpoints/characters.js`:

| Route | Method | Function | Description |
| :--- | :--- | :--- | :--- |
| `/api/characters/all` | GET | `(anonymous)` | Returns all characters for the user. Supports `shallow` mode. [src/endpoints/characters.js:1337-1370]() |
| `/api/characters/create` | POST | `(anonymous)` | Handles file uploads and new character creation. [src/endpoints/characters.js:1372-1460]() |
| `/api/characters/edit` | POST | `(anonymous)` | Updates character fields and handles avatar re-cropping. [src/endpoints/characters.js:1462-1540]() |
| `/api/characters/delete` | POST | `(anonymous)` | Deletes character PNG, assets, and optionally chats. [src/endpoints/characters.js:1542-1570]() |
| `/api/characters/duplicate` | POST | `(anonymous)` | Clones a character using `getUniqueName`. [src/endpoints/characters.js:1572-1592]()

Sources: [src/endpoints/characters.js:1337-1592]()

### Character Export

Characters are exported via `POST /api/characters/export`. The server:
1.  Reads the character data. [src/endpoints/characters.js:1263-1280]()
2.  Calls `unsetPrivateFields()` to remove local-only data like `fav` (favorite status) and `chat` (current chat filename). [src/endpoints/characters.js:499-503]()
3.  Sends the PNG or JSON file to the client. [src/endpoints/characters.js:1263-1280]()

Sources: [src/endpoints/characters.js:499-503](), [src/endpoints/characters.js:1263-1280]()

---

# Page: Chat Storage and Persistence

# Chat Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/chats.js](public/scripts/chats.js)
- [public/scripts/extensions/attachments/fandom-scrape.html](public/scripts/extensions/attachments/fandom-scrape.html)
- [public/scripts/extensions/attachments/files-dropped.html](public/scripts/extensions/attachments/files-dropped.html)
- [public/scripts/extensions/attachments/manager.html](public/scripts/extensions/attachments/manager.html)
- [public/scripts/extensions/attachments/manifest.json](public/scripts/extensions/attachments/manifest.json)
- [public/scripts/extensions/attachments/move-attachment.html](public/scripts/extensions/attachments/move-attachment.html)
- [public/scripts/extensions/attachments/style.css](public/scripts/extensions/attachments/style.css)
- [public/scripts/extensions/attachments/web-scrape.html](public/scripts/extensions/attachments/web-scrape.html)
- [public/scripts/scrapers.js](public/scripts/scrapers.js)
- [public/scripts/stats.js](public/scripts/stats.js)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>



This document explains how SillyTavern stores, saves, loads, and manages chat conversation data on disk. It covers the JSONL file format, storage directory structure, save/load operations, automatic backup system, integrity checking, and format normalization.

## JSONL File Format

SillyTavern stores all chat conversations in **JSONL** (JSON Lines) format, where each line is a complete, self-contained JSON object. The first line contains metadata and header information, while subsequent lines represent individual messages.

### Chat Header Structure

The first line of every chat file is a header object. It is identified by the presence of the `chat_metadata` key.

```json
{
  "chat_metadata": {
    "main_chat": "Character Name - 2024-01-15@14h30m00s",
    "integrity": "unique-chat-identifier",
    "note_prompt": "Custom system note",
    "...": "other metadata fields"
  },
  "user_name": "unused",
  "character_name": "unused"
}
```

The `user_name` and `character_name` fields in the header are legacy placeholders. Actual message metadata is stored within each message object. [src/endpoints/chats.js:112-116](), [src/endpoints/chats.js:153-157](), [src/endpoints/chats.js:187-191]()

### Message Structure

Each subsequent line represents a message:

```json
{
  "name": "Character Name",
  "is_user": false,
  "is_system": false,
  "send_date": "2024-01-15T14:30:00.000Z",
  "mes": "The actual message text goes here",
  "swipes": ["Alternative response 1", "Alternative response 2"],
  "swipe_id": 0,
  "extra": {
    "api": "openai",
    "model": "gpt-4",
    "token_count": 150
  }
}
```

**Sources:** [src/endpoints/chats.js:112-116](), [src/endpoints/chats.js:187-201](), [public/scripts/chats.js:147-169]()

## Storage Directory Structure

Chat files are stored in user-specific directories defined by `UserDirectoryList`.

| Directory | Purpose | Code Reference |
|-----------|---------|--------------|
| `chats/` | Character-specific chat folders | `UserDirectoryList.chats` [src/users.js:87-87]() |
| `group chats/` | Group conversation storage | `UserDirectoryList.groupChats` [src/users.js:86-86]() |
| `backups/` | Automatic chat backups | `UserDirectoryList.backups` [src/users.js:104-104]() |

### System Entity Mapping

```mermaid
graph TB
    DataRoot["globalThis.DATA_ROOT"]
    UserDir["getUserDirectories(handle)"]
    ChatsDir["UserDirectoryList.chats"]
    GroupChatsDir["UserDirectoryList.groupChats"]
    BackupsDir["UserDirectoryList.backups"]
    
    DataRoot --> UserDir
    UserDir --> ChatsDir
    UserDir --> GroupChatsDir
    UserDir --> BackupsDir
    
    ChatsDir --> CharFolder["Character Name Folder"]
    CharFolder --> ChatFile["chat_name.jsonl"]
    
    BackupsDir --> BackupFile["chat_sanitized_name_timestamp.jsonl"]
```

**Sources:** [src/users.js:121-129](), [src/endpoints/characters.js:23-23](), [src/endpoints/characters.js:68-70](), [src/endpoints/chats.js:31-41]()

## Save Operations Flow

SillyTavern uses a tiered saving approach involving debouncing on the client and atomic writes on the server.

```mermaid
sequenceDiagram
    participant Client as "public/scripts/chats.js"
    participant API as "POST /api/chats/save"
    participant ServerUtil as "src/endpoints/chats.js"
    participant FS as "write-file-atomic"

    Client->>Client: "saveChatConditional()"
    Client->>API: "Send Chat Array + Integrity Slug"
    API->>ServerUtil: "trySaveChat()"
    ServerUtil->>ServerUtil: "checkChatIntegrity()"
    
    alt Integrity Valid
        ServerUtil->>FS: "writeFileAtomicSync()"
        ServerUtil->>ServerUtil: "getBackupFunction(handle)"
        ServerUtil-->>API: "Success"
        API-->>Client: "200 OK"
    else Integrity Mismatch
        ServerUtil-->>API: "Throw IntegrityMismatchError"
        API-->>Client: "400 { error: 'integrity' }"
    end
```

### Server-Side Persistence
The server uses `write-file-atomic` to ensure that chat files are not corrupted if the process crashes mid-write. This is wrapped in `tryWriteFileSync` within the utility layer. [src/endpoints/chats.js:8-8](), [src/endpoints/chats.js:52-53](), [src/util.js:23-23]()

**Sources:** [src/endpoints/chats.js:8-8](), [src/endpoints/chats.js:52-53](), [public/scripts/chats.js:168-170]()

## Backup System

The backup system is designed to prevent data loss while minimizing disk I/O through throttling.

### Backup Configuration
Configured in `config.yaml` and accessed via `getConfigValue`.

- `backups.chat.enabled`: Global toggle. [src/endpoints/chats.js:26-26]()
- `backups.chat.throttleInterval`: Default 10,000ms. [src/endpoints/chats.js:28-28]()
- `backups.chat.maxTotalBackups`: Total per-user limit. [src/endpoints/chats.js:27-27]()

### Throttled Execution
Backups are managed per-user using a `Map` of throttled functions. This ensures that frequent saves (e.g., during rapid generation) do not result in hundreds of backup files. Throttled functions are flushed on process exit to ensure the final state is preserved. [src/endpoints/chats.js:64-78](), [src/endpoints/chats.js:97-101]()

```javascript
const backupFunctions = new Map();

function getBackupFunction(handle) {
    if (!backupFunctions.has(handle)) {
        backupFunctions.set(handle, _.throttle(backupChat, throttleInterval, { leading: true, trailing: true }));
    }
    return backupFunctions.get(handle) || (() => { });
}
```

**Sources:** [src/endpoints/chats.js:41-61](), [src/endpoints/chats.js:64-78](), [src/endpoints/chats.js:97-101]()

## Integrity Checking

To prevent race conditions where multiple browser tabs overwrite each other's changes, SillyTavern uses an integrity slug system.

1.  **Verification**: Upon saving, the client sends the current `integrity` slug back to the server.
2.  **Validation**: The server calls `readFirstLine(filePath)` to compare the slug on disk with the one provided by the client. [src/endpoints/chats.js:22-23]()
3.  **Failure**: If they differ and `checkIntegrity` is enabled, the server rejects the write to prevent data loss. [src/endpoints/chats.js:29-29]()

**Sources:** [src/endpoints/chats.js:22-23](), [src/endpoints/chats.js:29-30]()

## Import and Normalization

The server handles various external formats, converting them into the internal JSONL format.

| Source Format | Implementation |
|---------------|----------------|
| **Oobabooga** | `importOobaChat` - Maps `data_visible` pairs to user/char messages. [src/endpoints/chats.js:110-142]() |
| **Agnai** | `importAgnaiChat` - Maps message array based on `userId` presence. [src/endpoints/chats.js:151-171]() |
| **CAI Tools** | `importCAIChat` - Iterates through `histories` and maps `msgs`. [src/endpoints/chats.js:180-206]() |
| **Kobold Lite** | `importKoboldLiteChat` - Uses `{{[INPUT]}}` and `{{[OUTPUT]}}` tokens to distinguish speakers. [src/endpoints/chats.js:215-230]() |

**Sources:** [src/endpoints/chats.js:110-142](), [src/endpoints/chats.js:151-171](), [src/endpoints/chats.js:180-206](), [src/endpoints/chats.js:215-230]()

## Asset Persistence in Chats

Messages can contain file attachments (PDFs, images, etc.). These are stored in the user's data directory and referenced via the `extra.media` property in the chat JSONL. The `populateFileAttachment` function handles the conversion of browser `File` objects into base64 for server-side persistence via `saveBase64AsFile`.

```mermaid
graph LR
    ChatFile["Chat JSONL"]
    ExtraMedia["message.extra.media"]
    PopulateFileAttachment["populateFileAttachment()"]
    SaveBase64["saveBase64AsFile()"]
    UserFiles["User Directory Files"]
    
    ChatFile --> ExtraMedia
    PopulateFileAttachment -->|Updates| ExtraMedia
    PopulateFileAttachment -->|Calls| SaveBase64
    SaveBase64 -->|Writes| UserFiles
```

**Sources:** [public/scripts/chats.js:198-216](), [public/scripts/chats.js:231-236](), [public/scripts/utils.js:42-42]()

## Recent and Pinned Chats
The client-side `welcome-screen.js` manages a "Welcome Screen" displaying recent and pinned chats. This state is persisted in `accountStorage` (browser localStorage or server-side user storage) under the keys `pinnedChats` and `recentChatsSettings`.

-   **PinnedChatsManager**: Static class that handles `init`, `toggle`, and `rename` operations for pinned chat metadata. [public/scripts/welcome-screen.js:83-202]()
-   **Recent Chats Settings**: Manages display limits like `maxDisplayed` and `collapsedDisplayed`. [public/scripts/welcome-screen.js:52-74]()

**Sources:** [public/scripts/welcome-screen.js:41-42](), [public/scripts/welcome-screen.js:83-202](), [public/scripts/welcome-screen.js:205-217]()

---

# Page: Settings and Configuration Management

# Settings and Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [default/content/index.json](default/content/index.json)
- [default/content/presets/context/GLM-4.json](default/content/presets/context/GLM-4.json)
- [default/content/presets/context/Gemma 4.json](default/content/presets/context/Gemma 4.json)
- [default/content/presets/instruct/GLM-4.json](default/content/presets/instruct/GLM-4.json)
- [default/content/presets/instruct/Gemma 4.json](default/content/presets/instruct/Gemma 4.json)
- [default/content/presets/openai/Default.json](default/content/presets/openai/Default.json)
- [default/content/presets/reasoning/Gemma 4.json](default/content/presets/reasoning/Gemma 4.json)
- [default/content/presets/reasoning/Think XML.json](default/content/presets/reasoning/Think XML.json)
- [default/content/settings.json](default/content/settings.json)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/chat-templates.js](public/scripts/chat-templates.js)
- [public/scripts/constants.js](public/scripts/constants.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/util/AccountStorage.js](public/scripts/util/AccountStorage.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [tests/prompt-converters.test.js](tests/prompt-converters.test.js)

</details>



This page documents the configuration and settings management systems in SillyTavern, covering both server-level configuration and user-specific settings. This includes the loading mechanisms, persistence strategies, settings hierarchy, and preset management.

For information about character-specific data storage, see [Character Management](5.1)(). For chat-specific metadata, see [Chat Storage and Persistence](5.2)().

---

## Overview

SillyTavern employs a two-tier configuration system:

1.  **Server Configuration** (`config.yaml`): Read-only runtime configuration that controls server behavior, security settings, and system-wide features.
2.  **User Settings** (`settings.json` / `power_user` object): Per-user mutable settings that store UI preferences, API configurations, extension settings, and application state.

Additionally, the system supports **presets** for various AI backends and prompt configurations, along with a **settings hierarchy** that allows chat-level and character-level overrides of global settings.

---

## Server Configuration System

### Configuration File Structure

The server configuration is stored in `config.yaml` at the application root. The configuration is parsed once at startup and cached in memory. Key sections include security, network, and data root definitions.

**Sources:** [default/config.yaml:1-210]()

### Configuration Loading Mechanism

The server initialization process involves parsing command-line arguments and loading the YAML configuration.

#### Server Config Loading Flow

```mermaid
graph TD
    Start["server.js Start"] --> CLI["CommandLineParser.parse(process.argv)"]
    CLI --> SetRoot["Set globalThis.DATA_ROOT"]
    SetRoot --> Import["Import src/server-main.js"]
    Import --> SetPath["setConfigFilePath()"]
    SetPath --> CheckCache{"CACHED_CONFIG exists?"}
    CheckCache -->|Yes| Return["Return cached config"]
    CheckCache -->|No| CheckFile{"config.yaml exists?"}
    CheckFile -->|No| Error["Exit with error"]
    CheckFile -->|Yes| Parse["yaml.parse()"]
    Parse --> Cache["Store in CACHED_CONFIG"]
    Cache --> Return
    
    GetValue["getConfigValue(key)"] --> CheckEnv{"Environment variable?"}
    CheckEnv -->|Yes| EnvValue["Return env value"]
    CheckEnv -->|No| LodashGet["_.get(config, key)"]
    LodashGet --> TypeConvert["Apply type converter"]
    TypeConvert --> ReturnValue["Return value"]
```

**Sources:** [server.js:1-17](), [src/util.js:29-109]()

Key functions in `src/util.js`:
*   **`setConfigFilePath(configFilePath)`**: Sets the absolute path to the config file [src/util.js:44-49]().
*   **`getConfig()`**: Returns the parsed configuration object or exits if missing [src/util.js:55-79]().
*   **`getConfigValue(key, defaultValue, typeConverter)`**: Retrieves values with environment variable priority and type casting [src/util.js:88-109]().

### Environment Variable Overrides

Configuration values can be overridden using environment variables. The naming convention is `SILLYTAVERN_` followed by the uppercase key with dots replaced by underscores.

*   **`keyToEnv(key)`**: Transformation logic [src/util.js:38]().
*   **Example**: `sso.autheliaAuth` becomes `SILLYTAVERN_SSO_AUTHELIAAUTH` [src/users.js:27-30]().

**Sources:** [src/util.js:38](), [src/users.js:26-31]()

---

## User Settings System

### Power User Object

The `power_user` object is the primary client-side state container for user preferences. It is initialized with extensive defaults and synchronized with the server's `settings.json`.

| Property | Default/Type | Description |
| :--- | :--- | :--- |
| `tokenizer` | `tokenizers.BEST_MATCH` | Global tokenizer selection [public/scripts/power-user.js:118]() |
| `instruct` | `object` | Active instruction-following template settings [public/scripts/power-user.js:116]() |
| `chat_display` | `chat_styles.DEFAULT` | UI layout mode (Default, Bubbles, Document) [public/scripts/power-user.js:142]() |
| `movingUI` | `false` | State for draggable UI elements [public/scripts/power-user.js:173]() |
| `theme` | `'Default (Dark) 1.7.1'` | Active UI theme name [public/scripts/power-user.js:177]()

**Sources:** [public/scripts/power-user.js:116-200](), [default/content/settings.json:87-207]()

### Default Content Synchronization

SillyTavern ensures that new users receive default settings and assets through a synchronization process during first-load or post-install.

*   **`ensurePublicDirectoriesExist()`**: Creates required folders in `DATA_ROOT` [src/users.js:113-130]().
*   **`checkForNewContent()`**: Synchronizes files from `default/content` and `default/scaffold` to the user's data directory [src/endpoints/content-manager.js:171-197]().
*   **`seedContentForUser()`**: Copies specific items (settings, themes, characters) based on `default/content/index.json` [src/endpoints/content-manager.js:111-163]().

**Sources:** [src/users.js:113-130](), [src/endpoints/content-manager.js:111-197](), [default/content/index.json:1-300]()

---

## Settings Persistence Architecture

### Persistence Flow (Client to Server)

SillyTavern uses debounced saving to minimize server load while maintaining data integrity.

```mermaid
graph TD
    UI["UI Interaction"] --> Update["Update power_user object"]
    Update --> Debounce["saveSettingsDebounced()"]
    Debounce --> API["POST /api/settings/save"]
    API --> ServerEndpoint["src/endpoints/settings.js"]
    ServerEndpoint --> UserHelper["getUserDirectories(handle)"]
    UserHelper --> AtomicWrite["writeFileAtomicSync()"]
    AtomicWrite --> Disk["settings.json"]
```

**Sources:** [src/endpoints/settings.js:1-50](), [public/scripts/power-user.js:4](), [src/users.js:15-20](), [src/users.js:75-107]()

*   **`writeFileAtomicSync`**: Ensures that settings files are not corrupted during power failures or crashes by writing to a temporary file before renaming [src/util.js:23]().
*   **`SETTINGS_FILE`**: Constant defining the filename for user settings [src/users.js:19]().

---

## Settings Hierarchy

SillyTavern implements a resolution order where more specific entities can override global settings.

### 1. Global Level (`settings.json`)
The base configuration for the user, stored in the user's root data directory [src/users.js:19]().

### 2. Chat Level (`chat_metadata`)
Specific chats can store metadata that overrides global behavior for that specific session. This includes background overrides and specific extension states.
*   **`saveMetadata()`**: Persists metadata changes to the chat file [public/scripts/world-info.js:3]().

### 3. Character Level (Character Card)
Individual characters can carry overrides for parameters like `system_prompt` or `post_history_instructions`.
*   **`setCharacterSettingsOverrides()`**: Applies character-specific overrides when a character is selected [public/scripts/group-chats.js:68]().

---

## Preset Management System

Presets are specialized JSON files that define parameters for AI backends and prompt assembly.

### Prompt and Context Presets
Managed via the content manager and presets endpoints, these define the structure of the AI prompt.

*   **Instruct Presets**: Define how messages are wrapped in instruction sequences (e.g., `### Instruction:`) [public/scripts/instruct-mode.js:15]().
*   **Context Presets**: Define the ordering and content of the story string, including variables like `{{description}}` and `{{personality}}` [public/scripts/power-user.js:8-9]().
*   **OpenAI Presets**: Specific configurations for ChatCompletion APIs, including model selection and frequency penalties [public/scripts/openai.js:105-106]().

### Preset Discovery and Loading
The server scans specific directories for presets based on the AI provider.

| Preset Type | Directory Mapping |
| :--- | :--- |
| `kobold_preset` | `koboldAI_Settings` [src/users.js:91]() |
| `openai_preset` | `openAI_Settings` [src/users.js:92]() |
| `textgen_preset` | `textGen_Settings` [src/users.js:93]() |
| `instruct` | `instruct` [src/users.js:97]() |
| `context` | `context` [src/users.js:98]() |
| `reasoning` | `reasoning` [src/users.js:106]() |

**Sources:** [src/users.js:75-107](), [src/endpoints/content-manager.js:37-56](), [default/content/index.json:143-271]()

---

## Data Migration and Lifecycle

### Post-Install and Directory Setup
The server ensures the environment is ready before accepting connections.

*   **`ensurePublicDirectoriesExist()`**: Iterates through all handles to create missing system folders like `backups`, `thumbnails`, and `extensions` [src/users.js:113-130]().
*   **`DIRECTORIES_CACHE`**: Caches the mapping of user handles to physical directory paths to avoid redundant I/O [src/users.js:40]().

**Sources:** [src/users.js:113-130](), [src/users.js:40-41]()

---

# Page: Asset and File Management

# Asset and File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/chats.js](public/scripts/chats.js)
- [public/scripts/data-maid.js](public/scripts/data-maid.js)
- [public/scripts/extensions/attachments/fandom-scrape.html](public/scripts/extensions/attachments/fandom-scrape.html)
- [public/scripts/extensions/attachments/files-dropped.html](public/scripts/extensions/attachments/files-dropped.html)
- [public/scripts/extensions/attachments/manager.html](public/scripts/extensions/attachments/manager.html)
- [public/scripts/extensions/attachments/manifest.json](public/scripts/extensions/attachments/manifest.json)
- [public/scripts/extensions/attachments/move-attachment.html](public/scripts/extensions/attachments/move-attachment.html)
- [public/scripts/extensions/attachments/style.css](public/scripts/extensions/attachments/style.css)
- [public/scripts/extensions/attachments/web-scrape.html](public/scripts/extensions/attachments/web-scrape.html)
- [public/scripts/extensions/gallery/index.js](public/scripts/extensions/gallery/index.js)
- [public/scripts/extensions/gallery/manifest.json](public/scripts/extensions/gallery/manifest.json)
- [public/scripts/extensions/gallery/style.css](public/scripts/extensions/gallery/style.css)
- [public/scripts/scrapers.js](public/scripts/scrapers.js)
- [src/endpoints/assets.js](src/endpoints/assets.js)
- [src/endpoints/data-maid.js](src/endpoints/data-maid.js)
- [src/endpoints/files.js](src/endpoints/files.js)
- [src/endpoints/images.js](src/endpoints/images.js)

</details>



## Purpose and Scope

This page documents SillyTavern's asset and file management systems, including:
- **Sprite storage**: Character expression images and visual novel mode sprites.
- **Background management**: Chat background images, folder organization, and thumbnail generation.
- **Data Bank**: Centralized file attachment management for RAG (Vector Storage) and extensions.
- **Asset system**: Audio files (BGM, ambient, blip sounds) and 3D models (Live2D, VRM).
- **File scraping**: Tools for extracting content from URLs, notepad entries, and documents.

For character card data formats and character-specific metadata, see [Character Management](5.1). For general data persistence patterns, see [Data Management](5).

---

## Directory Structure

Each user has an isolated directory tree for storing assets. The asset-related directories are defined in the `UserDirectoryList` type.

**User Asset Directory Layout:**

```
data/
└── {user_handle}/
    ├── characters/          # Character cards (PNG files)
    │   └── {character_name}/  # Sprite folders (one per character)
    │       ├── joy.png
    │       ├── anger.png
    │       └── subfolder/     # Optional sprite subfolders
    ├── backgrounds/         # Chat background images
    ├── assets/              # Categorized asset files
    │   ├── bgm/             # Background music
    │   ├── ambient/         # Ambient sounds
    │   ├── blip/            # UI sound effects
    │   ├── live2d/          # Live2D models
    │   ├── vrm/             # VRM 3D models
    │   ├── character/       # Character-specific assets
    │   └── temp/            # Temporary uploads
    ├── images/              # User-uploaded gallery images
    ├── thumbnails/          # Generated image previews
    │   ├── bg/
    │   ├── avatar/
    │   └── persona/
    └── files/               # User-uploaded file attachments (Data Bank)
```

Sources: [src/endpoints/assets.js:14-15](), [src/endpoints/assets.js:109-122](), [src/endpoints/files.js:43-45]()

---

## Data Bank and File Attachments

The Data Bank (managed via `public/scripts/extensions/attachments/manager.html`) acts as a central repository for documents used by the AI, particularly for Vector Storage (RAG). It categorizes attachments into three scopes: **Global**, **Character**, and **Chat** [public/scripts/extensions/attachments/manager.html:70-129]().

### File Conversion and Scraping
SillyTavern supports various document types by using specific converter functions to extract text for AI context. The system defines a `converters` map that associates MIME types with extraction functions [public/scripts/chats.js:86-97]().

| MIME Type | Converter Function |
|-----------|--------------------|
| `application/pdf` | `extractTextFromPDF` |
| `text/html` | `extractTextFromHTML` |
| `text/markdown` | `extractTextFromMarkdown` |
| `application/epub+zip` | `extractTextFromEpub` |
| `application/vnd.openxmlformats-officedocument.*` | `extractTextFromOffice` |

Sources: [public/scripts/chats.js:86-97](), [public/scripts/chats.js:125-137](), [public/scripts/chats.js:104-118]()

### Scraper Architecture
The `ScraperManager` allows extensions to register custom data acquisition tools [public/scripts/scrapers.js:30-51](). Built-in scrapers include:
- **Notepad**: Creates `.txt` files from direct user input via a popup [public/scripts/scrapers.js:115-134]().
- **WebScraper**: Downloads content from a URL via the `/api/search/visit` endpoint and extracts titles from HTML blobs [public/scripts/scrapers.js:141-209]().
- **FileScraper**: Handles local file uploads with a 350MB limit [public/scripts/chats.js:76]().

**Data Flow: From User Input to Data Bank**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User uploads PDF or pastes URL"]
    end

    subgraph "Code Entity Space"
        SM[ScraperManager]
        WS[WebScraper]
        FS[FileScraper]
        NP[Notepad]
        API_V["/api/search/visit"]
        CV[converters]
        UT[populateFileAttachment]
    end

    User --> SM
    SM --> WS
    SM --> FS
    SM --> NP
    WS --> API_V
    FS --> CV
    NP -->|"File object"| UT
    CV -->|"Extracted Text"| UT
    UT -->|"POST /api/files/upload"| FS_EP["/api/files/upload"]

    linkStyle 0 stroke-width:2px,fill:none,stroke:black;
    linkStyle 1 stroke-width:2px,fill:none,stroke:black;
    linkStyle 2 stroke-width:2px,fill:none,stroke:black;
    linkStyle 3 stroke-width:2px,fill:none,stroke:black;
    linkStyle 4 stroke-width:2px,fill:none,stroke:black;
    linkStyle 5 stroke-width:2px,fill:none,stroke:black;
    linkStyle 6 stroke-width:2px,fill:none,stroke:black;
    linkStyle 7 stroke-width:2px,fill:none,stroke:black;
    linkStyle 8 stroke-width:2px,fill:none,stroke:black;
```

Sources: [public/scripts/scrapers.js:30-51](), [public/scripts/scrapers.js:141-209](), [public/scripts/chats.js:76](), [public/scripts/scrapers.js:115-134](), [public/scripts/chats.js:198-208]()

---

## Gallery and Image Management

The Gallery extension allows users to view and manage images and videos associated with characters. It interfaces with the server via `/api/images` endpoints [public/scripts/extensions/gallery/index.js:115-124]().

### Media Retrieval and Sorting
The gallery fetches media lists using `getGalleryItems()`, which supports sorting by name or date in ascending/descending order [public/scripts/extensions/gallery/index.js:112-124]().

| Sort Option | Field | Order |
|-------------|-------|-------|
| `NAME_ASC`  | `name`| `asc` |
| `DATE_DESC` | `date`| `desc`|

For video files, the system automatically generates thumbnails using `getVideoThumbnail()` to ensure a performant UI [public/scripts/extensions/gallery/index.js:138-145]().

### Server-Side Image API
The `/api/images` router handles directory listing and file operations:
- **List**: `POST /api/images/list` retrieves files from `userImages` based on `MEDIA_REQUEST_TYPE` (IMAGE or VIDEO) [src/endpoints/images.js:80-108]().
- **Folders**: `POST /api/images/folders` returns sub-directories within the user's image path [src/endpoints/images.js:115-131]().
- **Upload**: `POST /api/images/upload` saves base64 image data, optionally into character-specific sub-folders [src/endpoints/images.js:39-78]().

Sources: [public/scripts/extensions/gallery/index.js:63-68](), [public/scripts/extensions/gallery/index.js:112-152](), [src/endpoints/images.js:39-131]()

---

## Asset API and 3D Models

The asset management system handles specialized media like audio and 3D models (Live2D/VRM) through the `/api/assets` router [src/endpoints/assets.js:98]().

### 3D Model Discovery
Live2D and VRM assets require recursive directory scanning because they consist of complex file structures.
- **Live2D**: The server searches for `.json` files containing the string `model` within the `live2d` folder [src/endpoints/assets.js:124-136]().
- **VRM**: The system expects a specific sub-structure: `assets/vrm/model` and `assets/vrm/animation` [src/endpoints/assets.js:139-163]().

Sources: [src/endpoints/assets.js:124-136](), [src/endpoints/assets.js:139-163](), [src/endpoints/assets.js:60-78]()

### Filename Validation
To prevent directory traversal and ensure cross-platform compatibility, all file uploads pass through `validateAssetFileName()` [src/endpoints/assets.js:21-52]().

| Rule | Implementation |
|------|----------------|
| **Allowed Characters** | Alphanumeric, `_`, `-`, and `.` only. |
| **Forbidden Extensions** | Checked against `UNSAFE_EXTENSIONS`. |
| **Reserved Names** | Validated via `sanitize-filename` library. |
| **Hidden Files** | Filenames cannot start with `.`. |

Sources: [src/endpoints/assets.js:21-52](), [src/endpoints/files.js:39-41]()

---

## Security and Persistence

### User Isolation
All file operations are strictly scoped to the authenticated user's directory via `request.user.directories`. Endpoints verify that the requested path resides within specific sub-directories before proceeding. For example, `/api/images/delete` uses `isPathUnderParent()` to ensure the target is within `userImages` [src/endpoints/images.js:139-142]().

### Content Whitelisting and Sanitization
- **SSRF Mitigation**: When downloading assets from external URLs, SillyTavern checks the host against a whitelist via `isHostWhitelisted()` [src/endpoints/assets.js:12]().
- **Filename Sanitization**: The server provides a dedicated endpoint `/api/files/sanitize-filename` which uses the `sanitize-filename` library to ensure filenames are safe for the underlying filesystem [src/endpoints/files.js:13-26]().

**Entity Association: API Routing to Code Entities**

```mermaid
graph LR
    subgraph "API Endpoints (Code Entity Space)"
        R_FILES["src/endpoints/files.js"]
        R_IMAGES["src/endpoints/images.js"]
        R_ASSETS["src/endpoints/assets.js"]
    end

    subgraph "Functions & Logic"
        V_FN[validateAssetFileName]
        S_FN[sanitize]
        U_DIR[request.user.directories]
        IHW[isHostWhitelisted]
        IPUP[isPathUnderParent]
    end

    R_FILES -->|"/upload"| V_FN
    R_FILES -->|"/sanitize-filename"| S_FN
    R_IMAGES -->|"/delete"| IPUP
    R_ASSETS -->|"/get"| U_DIR
    R_ASSETS -->|External URL Fetch| IHW

    linkStyle 0 stroke-width:2px,fill:none,stroke:black;
    linkStyle 1 stroke-width:2px,fill:none,stroke:black;
    linkStyle 2 stroke-width:2px,fill:none,stroke:black;
    linkStyle 3 stroke-width:2px,fill:none,stroke:black;
    linkStyle 4 stroke-width:2px,fill:none,stroke:black;
    linkStyle 5 stroke-width:2px,fill:none,stroke:black;
```

Sources: [src/endpoints/files.js:13-26](), [src/endpoints/images.js:139-142](), [src/endpoints/assets.js:21-52](), [src/endpoints/assets.js:108-110](), [src/endpoints/assets.js:12]()

---

# Page: Caching Architecture

# Caching Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/command-line.js](src/command-line.js)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/backgrounds.js](src/endpoints/backgrounds.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/image-metadata.js](src/endpoints/image-metadata.js)
- [src/endpoints/nanogpt.js](src/endpoints/nanogpt.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/endpoints/thumbnails.js](src/endpoints/thumbnails.js)
- [src/server-main.js](src/server-main.js)
- [src/server-startup.js](src/server-startup.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>



## Purpose and Scope

This document describes the multi-tier caching systems used in SillyTavern to optimize data access and reduce I/O operations. It covers character data caching (memory and disk), backup throttling, tokenization caching, and directory path resolution. For information about the underlying data storage formats and persistence mechanisms, see [Chat Storage and Persistence](5.2) and [Character Management](5.1).

---

## Character Data Caching

SillyTavern employs a sophisticated two-tier caching system for character card metadata to avoid expensive re-parsing of PNG chunks during list rendering and selection.

### MemoryLimitedMap (L1 Cache)
The primary cache is an in-memory `MemoryLimitedMap` instance named `memoryCache`. It is configured with a size limit (default 100MB) rather than a simple entry count [src/endpoints/characters.js:30-31](). 
- **Behavior**: It stores parsed character card JSON strings indexed by a composite key of the file path and modification timestamp [src/endpoints/characters.js:166-173, 183-185]().
- **Android Optimization**: To prevent OOM (Out of Memory) crashes on mobile, the memory cache is bypassed on Android devices, relying instead on the disk cache [src/endpoints/characters.js:32-33, 199]().

### DiskCache (L2 Cache)
The `DiskCache` class provides persistent caching across server restarts using `node-persist` [src/endpoints/characters.js:38-52]().
- **Location**: Data is stored in `globalThis.DATA_ROOT/_cache/characters` [src/endpoints/characters.js:68-70]().
- **Verification**: The system periodically runs a `verify()` routine (every 5 minutes) to prune cache entries for characters that have been deleted from the filesystem [src/endpoints/characters.js:49, 117, 126-150]().

### Data Flow Diagram: Character Parsing
The following diagram bridges the "Character Loading" logic to the internal caching classes.

```mermaid
graph TD
    REQ["readCharacterData(path)"] --> KEY["getCacheKey(path + mtime)"]
    KEY --> L1{"In memoryCache?"}
    L1 -->|"Yes"| RET["Return Data"]
    L1 -->|"No"| L2{"useDiskCache?"}
    
    L2 -->|"Yes"| DC["diskCache.getItem(key)"]
    DC -->|"Hit"| L1SET["Set L1 Cache"]
    DC -->|"Miss"| PARSE["parse(file) via character-card-parser.js"]
    
    PARSE --> L1SET2["Set L1 Cache (if not Android)"]
    L1SET2 --> DCSET["diskCache.setItem(key)"]
    DCSET --> RET
```
Sources: [src/endpoints/characters.js:29-52, 117, 161-209]()

---

## Tokenization Caching

SillyTavern caches tokenization results on the client side to avoid redundant API calls for text that hasn't changed. This is critical for the "Prompt Assembly Pipeline" where token counts are checked frequently.

### Architecture and Data Flow

```mermaid
graph TD
    Text["Text to Tokenize"] --> Hash["getStringHash(str)"]
    Hash --> CacheCheck{"tokenCache[hash] exists?"}
    
    subgraph ClientStorage["Client-Side Persistence"]
        LocalForage["localforage Instance<br/>'SillyTavern_ChatCompletions'"]
        TokenCacheObj["tokenCache (Object)"]
    end
    
    CacheCheck -->|"Hit"| Return["Return cached count"]
    CacheCheck -->|"Miss"| API["/api/tokenizers/.../encode"]
    
    API --> UpdateCache["Update tokenCache[hash]"]
    UpdateCache --> Save["saveTokenCache()"]
    Save --> LocalForage
```

### Key Components

| Code Entity | File | Description |
| :--- | :--- | :--- |
| `tokenCache` | [public/scripts/tokenizers.js:159]() | In-memory object holding `hash -> tokenCount` mappings. |
| `objectStore` | [public/scripts/tokenizers.js:157]() | `localforage` instance used for persistent storage. |
| `loadTokenCache` | [public/scripts/tokenizers.js:171]() | Loads the cache from `localforage` into memory during initialization. |
| `saveTokenCache` | [public/scripts/tokenizers.js:181]() | Persists the current `tokenCache` object to `localforage`. |

Sources: [public/scripts/tokenizers.js:155-200]()

---

## Backup and Autosave Throttling

To prevent filesystem performance degradation, SillyTavern throttles chat and settings backups.

- **Chat Backup Throttling**: The server uses `_.throttle` on the `backupChat` function with a configurable `throttleInterval` (default 10,000ms) [src/endpoints/chats.js:28, 75](). This ensures that high-frequency message edits do not trigger a disk write for every single change.
- **Settings Autosave**: Settings are backed up to the `backups` directory using a throttled function `triggerAutoSave` which runs every 10 minutes [src/endpoints/settings.js:23, 36-46]().
- **Pinned Chats Cache**: The `PinnedChatsManager` on the client maintains a `#cachedState` of pinned chats to avoid repeated `accountStorage` lookups during UI renders [public/scripts/welcome-screen.js:84-110]().

Sources: [src/endpoints/chats.js:26-30, 64-78](), [src/endpoints/settings.js:22-46, 136-157](), [public/scripts/welcome-screen.js:83-110]()

---

## Directory and Configuration Caching

### DIRECTORIES_CACHE
User directory paths are cached in a `Map` to avoid repeated filesystem path construction and normalization.

- **Entity**: `DIRECTORIES_CACHE` [src/users.js:40]().
- **Logic**: When `getUserDirectories(handle)` is called, the system checks this cache. If empty, it populates the paths for characters, chats, and assets based on the `USER_DIRECTORY_TEMPLATE` [src/users.js:19, 40, 75-107]().

### CACHED_CONFIG
The server configuration parsed from `config.yaml` is cached globally after the first read.

- **Entity**: `CACHED_CONFIG` [src/util.js:29]().
- **Access**: `getConfig()` checks if `CACHED_CONFIG` is null. If not, it returns the cached object immediately instead of re-parsing the YAML file [src/util.js:55-63]().

Sources: [src/users.js:34-40, 75-107](), [src/util.js:27-30, 55-79]()

---

## Thumbnail Caching

The system generates and caches thumbnails for avatars and backgrounds to improve UI responsiveness.

- **Invalidation**: When a character's avatar is updated, `invalidateThumbnail` is called to remove the stale cached image from the user's thumbnail directory [src/endpoints/characters.js:21](). This function is also used for backgrounds [src/endpoints/backgrounds.js:7, 119]() and user avatars [src/endpoints/avatars.js:10,65]().
- **Storage**: Thumbnails are stored in specific subdirectories within the user's root, such as `thumbnailsAvatar` and `thumbnailsBg` [src/users.js:77-80]().
- **Performance**: The server uses `Jimp` for image processing and `cacheBuster` middleware to ensure the client receives the latest version after an update [src/endpoints/characters.js:12, 27]().
- **Generation**: The `generateThumbnail` function handles the creation of thumbnails, checking for existing cached versions and regenerating them if the original file has been modified [src/endpoints/thumbnails.js:95-143](). It also handles animated image formats (WebP, APNG) by skipping thumbnail generation for them [src/endpoints/thumbnails.js:154-162]().

Sources: [src/endpoints/characters.js:12, 21, 27](), [src/users.js:75-80](), [default/config.yaml:185-193](), [src/endpoints/thumbnails.js:7, 95-162](), [src/endpoints/backgrounds.js:7, 119](), [src/endpoints/avatars.js:10,65]()

---

# Page: Context and Memory Systems

# Context and Memory Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)

</details>



This page provides a high-level overview of SillyTavern's context and memory management systems. These systems augment AI prompts with additional information to improve response quality and consistency, bypassing the limitations of finite model context windows.

Three main subsystems work together to provide different types of context:
- **World Info System**: Keyword-triggered lore injection (detailed in [World Info System](#6.1)).
- **Chat Summarization**: Periodic conversation summaries (detailed in [Chat Summarization Extension](#6.2)).
- **Vector Storage/RAG**: Semantic retrieval of relevant information (detailed in [Vector Storage and RAG System](#6.3)).

## Purpose in the Generation Pipeline

Context and memory systems intelligently select and inject the most relevant information into each generation request via the `PromptManager` and extension hooks. They transform static character data and dynamic chat history into a structured prompt payload.

**Context Systems in Generation Pipeline**

```mermaid
graph TD
    UserMsg["User sends message"]
    Generate["Generate() called"]
    PromptMgr["setupChatCompletionPromptManager()"]
    
    subgraph ContextSystems["Context & Memory Systems"]
        WI["World Info System<br/>getWorldInfoPrompt()"]
        Memory["Memory Extension<br/>Module: '1_memory'"]
        Vectors["Vectors Extension<br/>'vectors'"]
    end
    
    subgraph PromptAssembly["Prompt Assembly"]
        ExtPrompts["extension_prompts object<br/>Keyed by position & identifier"]
        BuildPrompt["Build messages array"]
        InjectWI["Inject WI at scan depth"]
        InjectExt["Inject extension prompts<br/>at configured positions"]
    end
    
    API["sendOpenAIRequest()<br/>or text completion"]
    
    UserMsg --> Generate
    Generate --> PromptMgr
    PromptMgr --> WI
    PromptMgr --> Memory
    PromptMgr --> Vectors
    
    WI --> ExtPrompts
    Memory --> ExtPrompts
    Vectors --> ExtPrompts
    
    ExtPrompts --> BuildPrompt
    BuildPrompt --> InjectWI
    BuildPrompt --> InjectExt
    InjectExt --> API
```
Sources: [public/scripts/world-info.js:40-60](), [public/script.js:102-104]()

## System Architecture Overview

Each context system operates independently but coordinates through the extension prompt mechanism. They run at different stages of the generation process and inject content at configurable positions like `IN_PROMPT`, `BEFORE_PROMPT`, or `AT_DEPTH`.

**Context Systems Architecture**

```mermaid
graph TB
    subgraph WorldInfo["World Info System"]
        WIEntries["World Info Entries<br/>world_info object"]
        WIScanner["scan_state<br/>Keyword scanning"]
        WIActivation["world_info_logic<br/>AND/OR/NOT"]
        WIBudget["world_info_budget<br/>Token Budget Manager"]
    end
    
    subgraph MemoryExt["Memory Extension"]
        ChatHistory["Chat Messages<br/>chat array"]
        Summarizer["summarizeChat()<br/>Calls LLM Provider"]
        SummaryPrompt["Extension Prompt<br/>MODULE_NAME: '1_memory'"]
    end
    
    subgraph VectorExt["Vector/RAG Extension"]
        VecIndex["Vectra Index<br/>vectra library"]
        Embeddings["getVector()<br/>OpenAI, Transformers, etc."]
        VecPrompt["Extension Prompts<br/>'3_vectors'"]
    end
    
    subgraph Storage["Data Storage"]
        WIFiles["World Info Books<br/>world_names"]
        ChatFiles["Chat Persistence<br/>JSONL format"]
        Metadata["chat_metadata"]
    end
    
    WIFiles --> WIEntries
    ChatFiles --> ChatHistory
    
    WIEntries --> WIScanner
    WIScanner --> WIActivation
    WIActivation --> WIBudget
    
    ChatHistory --> Summarizer
    Summarizer --> SummaryPrompt
    
    ChatHistory --> Embeddings
    Embeddings --> VecIndex
    VecIndex --> VecPrompt
    
    Metadata -.stores.-> SummaryPrompt
```
Sources: [public/scripts/world-info.js:27-82](), [public/script.js:39-52]()

## World Info System Overview

The World Info system (Lorebooks) provides keyword-activated lore injection. When specific keywords appear in the chat or character descriptions, corresponding entries are inserted into the prompt based on the `world_info_insertion_strategy` [public/scripts/world-info.js:27-31]().

### Key Components
- **Scanning Logic**: Evaluates chat history based on `world_info_depth` [public/scripts/world-info.js:69]() and triggers based on `scan_state` [public/scripts/world-info.js:43-60]().
- **Activation Logic**: Supports complex triggers including `AND_ANY`, `NOT_ALL`, `NOT_ANY`, and `AND_ALL` [public/scripts/world-info.js:33-38]().
- **Budgeting**: Token-based limits controlled by `world_info_budget` [public/scripts/world-info.js:73]() and `world_info_budget_cap` [public/scripts/world-info.js:81]().

**Detailed architecture and behavior is documented in [World Info System](#6.1).**

## Chat Summarization Extension

The Memory extension (`1_memory`) periodically generates summaries of the conversation to preserve important context while staying within token limits. It utilizes `extension_prompt_roles` and `extension_prompt_types` to inject the summary into the prompt assembly pipeline.

### Key Components
- **Source Selection**: Can use the main LLM, Extras, or WebLLM for summarization.
- **Prompt Builders**: Supports `DEFAULT`, `RAW_BLOCKING`, and `RAW_NON_BLOCKING` strategies.
- **Injection**: Adds summary to prompt via `setExtensionPrompt` using the identifier `1_memory`.

**Detailed configuration and behavior is documented in [Chat Summarization Extension](#6.2).**

## Vector Storage and RAG System

The Vectors extension provides semantic retrieval (Retrieval-Augmented Generation) from long-term chat history, external files (Data Bank), or World Info entries.

### Key Components
- **Vectorization Sources**: Supports a wide array of embedding providers including OpenAI, Ollama, Cohere, and local Transformers.
- **Similarity Search**: Performs semantic queries using the current chat context to find relevant "chunks" of text.
- **Data Bank Integration**: Allows vectorizing external documents to provide factual context to the AI.

**Detailed architecture and configuration is documented in [Vector Storage and RAG System](#6.3).**

## Integration with Prompt Assembly

All context systems inject content through the extension prompt mechanism. This provides a unified interface for adding context at specific positions in the prompt, managed by the `PromptManager`.

**Extension Prompt Integration**

```mermaid
graph LR
    subgraph ExtensionPrompts["extension_prompts Object"]
        direction TB
        InPrompt["IN_PROMPT"]
        BeforePrompt["BEFORE_PROMPT"]
        AfterPrompt["AFTER_PROMPT"]
        AtDepth["AT_DEPTH"]
    end
    
    subgraph Systems["Context Systems"]
        WI["World Info<br/>world_info.js"]
        Mem["Memory Extension<br/>'1_memory'"]
        Vec["Vectors Extension<br/>'3_vectors'"]
    end
    
    subgraph Assembly["Prompt Assembly"]
        Builder["setupChatCompletionPromptManager()"]
        Final["Final Prompt Payload"]
    end
    
    WI --> InPrompt
    Mem --> InPrompt
    Vec --> AtDepth
    
    InPrompt --> Builder
    BeforePrompt --> Builder
    AfterPrompt --> Builder
    AtDepth --> Builder
    
    Builder --> Final
```
Sources: [public/script.js:102-104](), [public/scripts/world-info.js:27-31](), [public/scripts/power-user.js:83-90]()

---

This overview covers the integration and coordination of SillyTavern's context and memory systems. For detailed information about each subsystem's internal architecture, configuration options, and advanced features, see the dedicated pages:

- [World Info System](#6.1) - Keyword-based lore injection.
- [Chat Summarization Extension](#6.2) - Conversation summarization.
- [Vector Storage and RAG System](#6.3) - Semantic retrieval.

---

# Page: World Info System

# World Info System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/promptmanager.css](public/css/promptmanager.css)
- [public/css/rm-groups.css](public/css/rm-groups.css)
- [public/css/select2-overrides.css](public/css/select2-overrides.css)
- [public/css/world-info.css](public/css/world-info.css)
- [public/script.js](public/script.js)
- [public/scripts/PromptManager.js](public/scripts/PromptManager.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/endpoints/moving-ui.js](src/endpoints/moving-ui.js)
- [src/endpoints/quick-replies.js](src/endpoints/quick-replies.js)
- [src/endpoints/themes.js](src/endpoints/themes.js)
- [src/endpoints/worldinfo.js](src/endpoints/worldinfo.js)

</details>



The World Info System (also known as the "Lorebook") provides dynamic context injection for AI conversations by activating relevant lore, character details, and background information based on keywords detected in the chat. This system allows users to define entries that are automatically inserted into the AI prompt when specific conditions are met, enabling rich world-building without manually managing context.

---

## System Overview

World Info consists of entries containing keys (keywords), content (text to inject), and configuration (logic, budget, and position). The system scans recent chat messages and other context sources to determine which entries should be active, then allocates token budget to include relevant entries within constraints.

**World Info Activation Flow: `getWorldInfoPrompt()` Pipeline**

```mermaid
graph TB
    subgraph GetWIPrompt["getWorldInfoPrompt(scanApi, maxContext, isDryRun) [public/scripts/world-info.js:1134]"]
        InputChat["Input: chat array<br/>chat.slice(0, depth)<br/>Ordered by message index"]
        InputGlobal["buildGlobalScanData()<br/>Returns: WIGlobalScanData<br/>{personaDescription, characterDescription,<br/>characterPersonality, scenario, etc.}"]
        InputEntries["Selected Entries:<br/>selected_world_info[]<br/>world_info[name].entries<br/>character lorebooks"]
        
        InputChat --> CreateBuffer["new WorldInfoBuffer(messages, globalScanData)<br/>[public/scripts/world-info.js:199]"]
        InputGlobal --> CreateBuffer
        
        CreateBuffer --> ScanLoop["Scan Loop:<br/>scan_state.INITIAL → RECURSION → MIN_ACTIVATIONS"]
        InputEntries --> ScanLoop
        
        ScanLoop --> CheckActivation["checkWorldInfoActivation(entry, buffer, scanState)<br/>[public/scripts/world-info.js:1470]"]
        CheckActivation --> CallMatch["buffer.matchKeys(haystack, needle, entry)<br/>[public/scripts/world-info.js:337]"]
        CallMatch --> CallScore["buffer.getScore(entry, scanState)<br/>[public/scripts/world-info.js:429]"]
        
        CallScore --> AllocateBudget["Internal budget allocation<br/>Sort by: weight, order, uid<br/>Limit by: world_info_budget %, world_info_budget_cap"]
        AllocateBudget --> TimedEffects["new WorldInfoTimedEffects(chat, entries, isDryRun)<br/>[public/scripts/world-info.js:480]"]
        
        TimedEffects --> BuildResult["buildPromptByPosition(allActivatedEntries)<br/>[public/scripts/world-info.js:1729]"]
        
        BuildResult --> ReturnResult["Return: WIPromptResult object"]
    end
```

**Sources:** [public/scripts/world-info.js:1134-1430](), [public/scripts/world-info.js:199-475](), [public/scripts/world-info.js:1470-1613](), [public/scripts/world-info.js:337-367](), [public/scripts/world-info.js:429-474](), [public/scripts/world-info.js:480-838](), [public/scripts/world-info.js:1729-2044]()

---

## Core Architecture

### WorldInfoBuffer Class
The `WorldInfoBuffer` class manages the scanning buffer for one evaluation cycle. It maintains three types of internal buffers to aggregate context for keyword matching.

| Buffer Type | Purpose | Implementation |
|:---|:---|:---|
| **Depth Buffer** | Recent chat messages ordered by depth | `#depthBuffer` [public/scripts/world-info.js:205]() |
| **Recurse Buffer** | Content added by recursive scanning | `#recurseBuffer` [public/scripts/world-info.js:206]() |
| **Inject Buffer** | Valid prompt injections for current scan | `#injectBuffer` [public/scripts/world-info.js:207]() |

**WorldInfoBuffer Class Structure**

```mermaid
graph TB
    subgraph ClassDef["class WorldInfoBuffer [public/scripts/world-info.js:199]"]
        Constructor["constructor(messages: string[], globalScanData: WIGlobalScanData)<br/>Calls: #initDepthBuffer(messages)"]
        
        PrivateFields["Private Fields:<br/>#depthBuffer: string[]<br/>#recurseBuffer: string[]<br/>#injectBuffer: string[]<br/>#globalScanData: WIGlobalScanData<br/>#skew: number<br/>#startDepth: number"]
        
        Constructor --> PrivateFields
        
        PublicMethods["Public Methods:<br/>get(entry: WIScanEntry, scanState: scan_state): string<br/>matchKeys(haystack: string, needle: string, entry: WIScanEntry): boolean<br/>getScore(entry: WIScanEntry, scanState: scan_state): number<br/>addRecurse(message: string): void<br/>addInject(message: string): void<br/>advanceScan(): void<br/>getDepth(): number"]
        
        PrivateFields --> PublicMethods
    end
```

**Sources:** [public/scripts/world-info.js:199-475](), [public/scripts/world-info.js:205-207](), [public/scripts/world-info.js:279-328](), [public/scripts/world-info.js:337-367]()

### Global Scan Data
The `buildGlobalScanData()` function constructs context from character and user metadata that is scanned alongside chat messages.

```javascript
// Data structure built in buildGlobalScanData [public/scripts/world-info.js:1058]
const globalScanData = {
    personaDescription: getOrCreatePersonaDescriptor(user_avatar).description, // [public/scripts/world-info.js:1063]
    characterDescription: characters[this_chid].description,
    characterPersonality: characters[this_chid].personality,
    scenario: characters[this_chid].scenario,
    creatorNotes: characters[this_chid].data.creator_notes,
    trigger: GENERATION_TYPE_TRIGGERS.NORMAL // or CONTINUE, etc.
};
```

**Sources:** [public/scripts/world-info.js:1058-1132](), [public/scripts/world-info.js:104-113](), [public/scripts/personas.js:25-100]()

---

## Entry Structure and Logic

### WIScanEntry Typedef
The schema for a World Info entry is defined as `WIScanEntry` [public/scripts/world-info.js:116]().

| Field | Type | Description |
|:---|:---|:---|
| `uid` | number | Unique identifier within the lorebook. |
| `key` | string[] | Primary keywords that trigger activation. |
| `keysecondary` | string[] | Secondary keywords for logical refinement. |
| `selectiveLogic` | number | Logic type (AND_ANY, NOT_ALL, NOT_ANY, AND_ALL). |
| `content` | string | The actual text to be injected into the prompt. |
| `position` | number | Insertion point (e.g., before/after character, specific depth). |
| `weight` | number | Priority for budget allocation (default 100). |
| `constant` | boolean | If true, the entry is always active. |

**Sources:** [public/scripts/world-info.js:116-137]()

### Activation Logic
The system supports complex activation logic via `world_info_logic` [public/scripts/world-info.js:33]():

1.  **AND_ANY (0)**: Matches if any primary key is found, OR any secondary key is found.
2.  **NOT_ALL (1)**: Matches if primary keys are found AND NOT all secondary keys are present.
3.  **NOT_ANY (2)**: Matches if primary keys are found AND NONE of the secondary keys are present.
4.  **AND_ALL (3)**: Matches if primary keys are found AND ALL secondary keys are present.

**Sources:** [public/scripts/world-info.js:33-38](), [public/scripts/world-info.js:429-474]()

---

## Prompt Injection and Budgets

### Budget Allocation
Before injection, activated entries are sorted and filtered by token budget.

1.  **Sorting**: Entries are sorted by `weight` (descending), then `order` (descending), then `uid` (ascending) [public/scripts/world-info.js:88]().
2.  **Token Counting**: Token counts are calculated asynchronously using `getTokenCountAsync()` [public/scripts/world-info.js:9]().
3.  **Constraints**: Allocation respects `world_info_budget` (percentage of context) and `world_info_budget_cap` (absolute token limit) [public/scripts/world-info.js:1643]().

### Insertion Strategies
The `world_info_insertion_strategy` [public/scripts/world-info.js:27]() determines priority between character-specific lorebooks and global lorebooks:
- `evenly (0)`: Balanced allocation.
- `character_first (1)`: Character lorebooks take budget priority.
- `global_first (2)`: Global lorebooks take budget priority.

**Sources:** [public/scripts/world-info.js:27-31](), [public/scripts/world-info.js:1643-1727](), [public/scripts/world-info.js:88]()

---

## Timed Effects and Recursion

### WorldInfoTimedEffects
Manages temporary activation states such as "sticky" entries (remain active for N messages), "cooldowns" (prevent reactivation for N messages), and "delays" (wait N messages before activating).

- **Sticky**: `entry.sticky` [public/scripts/world-info.js:132]().
- **Cooldown**: `entry.cooldown` [public/scripts/world-info.js:133]().
- **Delay**: `entry.delay` [public/scripts/world-info.js:134]().

These states are persisted in `chat_metadata.timedWorldInfo` [public/scripts/world-info.js:480]().

### Recursive Scanning
If `world_info_recursive` is enabled [public/scripts/world-info.js:75](), the content of activated entries is added to the `#recurseBuffer` [public/scripts/world-info.js:373](). The system then performs another scan pass to see if the newly added content triggers further entries. This continues until no new entries are found or `world_info_max_recursion_steps` is reached [public/scripts/world-info.js:82]().

**Sources:** [public/scripts/world-info.js:480-838](), [public/scripts/world-info.js:75](), [public/scripts/world-info.js:82](), [public/scripts/world-info.js:373-375]()

---

## Integration and Slash Commands

### API Endpoints
The backend provides endpoints for managing lorebook files.

| Endpoint | Method | Description | Implementation |
|:---|:---|:---|:---|
| `/api/worldinfo/list` | POST | Lists all available lorebooks. | [src/endpoints/worldinfo.js:39]() |
| `/api/worldinfo/get` | POST | Retrieves the content of a specific lorebook. | [src/endpoints/worldinfo.js:71]() |
| `/api/worldinfo/edit` | POST | Saves changes to a lorebook file. | [src/endpoints/worldinfo.js:134]() |
| `/api/worldinfo/import`| POST | Imports a lorebook from a JSON file. | [src/endpoints/worldinfo.js:99]() |

### Slash Commands
World Info can be controlled via the `SlashCommandParser` [public/scripts/world-info.js:14]().

- `/world [name]`: Selects a global lorebook [public/scripts/world-info.js:3579]().
- `/world-off [name]`: Deselects a global lorebook [public/scripts/world-info.js:3610]().
- `/setchatbook [name]`: Sets the primary lorebook for the current character [public/scripts/world-info.js:3657]().
- `/wi-scan`: Performs a dry-run scan and outputs the activated entries [public/scripts/world-info.js:3768]().

**Sources:** [src/endpoints/worldinfo.js:39-157](), [public/scripts/world-info.js:3571-3835]()

---

# Page: Chat Summarization Extension

# Chat Summarization Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/extensions/memory/index.js](public/scripts/extensions/memory/index.js)
- [public/scripts/extensions/memory/settings.html](public/scripts/extensions/memory/settings.html)
- [public/scripts/extensions/memory/style.css](public/scripts/extensions/memory/style.css)

</details>



## Purpose and Scope

The Chat Summarization Extension (internally managed as the Memory Extension) provides a mechanism for maintaining long-term context by condensing previous chat history into a persistent summary. This summary is then injected back into the prompt, allowing AI models to retain core facts and plot points after the original messages have rotated out of the active context window.

This document details the extension's architecture, summarization strategies (Extras, Main API, and WebLLM), prompt injection logic, and the technical implementation of rolling memory.

**Sources:** [public/scripts/extensions/memory/index.js:1-1131]()

---

## System Overview

The extension operates as a background worker that monitors chat state and triggers summarization based on configurable thresholds (message count or word count). It hooks into the SillyTavern event system to react to chat loads and new message generation.

### Key Entities and Definitions
| Entity | Code Identifier | Description |
|:---|:---|:---|
| **Module Name** | `MODULE_NAME` | Registered as `1_memory` to ensure high priority in the extension load order. [public/scripts/extensions/memory/index.js:36]() |
| **Memory Storage** | `chat[i].extra.memory` | The specific location within a message object where the generated summary is persisted. [public/scripts/extensions/memory/index.js:357-371]() |
| **Summarization Sources** | `summary_sources` | Enum defining the backend: `extras`, `main`, or `webllm`. [public/scripts/extensions/memory/index.js:93-97]() |
| **Prompt Builders** | `prompt_builders` | Strategy for prompt construction: `DEFAULT` (0), `RAW_BLOCKING` (1), or `RAW_NON_BLOCKING` (2). [public/scripts/extensions/memory/index.js:99-103]()

### High-Level Data Flow

The following diagram illustrates how the extension bridges the gap between the event-driven UI and the prompt generation logic.

**Diagram: Memory Extension Data Flow**
```mermaid
graph TB
    subgraph "Event Space (Natural Language Triggers)"
        MSG_RECV["MESSAGE_RECEIVED Event"]
        CHAT_LOAD["CHAT_CHANGED Event"]
    end

    subgraph "Code Entity Space (Memory Extension)"
        ON_EVENT["onChatEvent()"]
        SUM_CHECK["getSummaryPromptForNow()"]
        SUM_EXEC["summarizeChat()"]
        SET_CTX["setMemoryContext()"]
    end

    subgraph "Backend Space (Generation)"
        EXTRAS["summarizeChatExtras()"]
        MAIN["summarizeChatMain()"]
        WEBLLM["summarizeChatWebLLM()"]
    end

    MSG_RECV --> ON_EVENT
    CHAT_LOAD --> ON_EVENT
    ON_EVENT --> SUM_CHECK
    SUM_CHECK -- "Threshold Met" --> SUM_EXEC
    
    SUM_EXEC --> EXTRAS
    SUM_EXEC --> MAIN
    SUM_EXEC --> WEBLLM

    EXTRAS & MAIN & WEBLLM --> SET_CTX
    SET_CTX -- "persist" --> CHAT_OBJ["chat[index].extra.memory"]
    SET_CTX -- "inject" --> EXT_PROMPT["setExtensionPrompt()"]
```

**Sources:** [public/scripts/extensions/memory/index.js:411-471](), [public/scripts/extensions/memory/index.js:541-556](), [public/scripts/extensions/memory/index.js:935-971]()

---

## Summarization Strategies

The extension supports three primary methods for generating summaries, each with distinct prompt construction logic and token management.

### 1. Main API (Standard)
This source uses the primary AI connection configured in SillyTavern. It supports three `prompt_builder` modes:
- **Classic (0):** Uses `generateQuietPrompt()`. This follows the standard prompt assembly pipeline, including World Info and Author's Notes (unless `SkipWIAN` is enabled). [public/scripts/extensions/memory/index.js:681-753]()
- **Raw Blocking (1):** Uses `getRawSummaryPrompt()` to build a simplified message list. It calls `deactivateSendButtons()` to prevent user input during the process. [public/scripts/extensions/memory/index.js:696-704]()
- **Raw Non-Blocking (2):** Similar to Raw Blocking but allows the user to continue typing while the summary generates by utilizing `generateRaw()` without UI lock. [public/scripts/extensions/memory/index.js:706-714]()

### 2. WebLLM Extension
Uses the local browser-based LLM via the WebLLM extension. It utilizes `generateWebLlmChatPrompt()` and specific token counting via `countWebLlmTokens()`. This allows summarization to happen entirely on the client side without hitting the main API. [public/scripts/extensions/memory/index.js:628-679](), [public/scripts/extensions/memory/index.js:49-52]()

### 3. Extras API (Deprecated)
Communicates with the SillyTavern-extras server. It builds a text buffer by reversing the chat history until the `getSourceContextSize()` limit is reached. [public/scripts/extensions/memory/index.js:827-891]()

**Sources:** [public/scripts/extensions/memory/index.js:49-52](), [public/scripts/extensions/memory/index.js:628-679](), [public/scripts/extensions/memory/index.js:681-753](), [public/scripts/extensions/memory/index.js:696-704](), [public/scripts/extensions/memory/index.js:706-714](), [public/scripts/extensions/memory/index.js:827-891]()

---

## Trigger Logic and Thresholds

Summarization is not performed on every message. Instead, `getSummaryPromptForNow()` evaluates the chat history to see if an update is required based on the configured `extension_settings.memory`.

### Update Conditions
- **Interval:** Controlled by `promptInterval`. Triggers when `messagesSinceLastSummary >= promptInterval`. [public/scripts/extensions/memory/index.js:589-591]()
- **Word Count:** Controlled by `promptForceWords`. Triggers if the word count since the last summary exceeds this value. [public/scripts/extensions/memory/index.js:605-607]()
- **Manual:** Triggered via the "Summarize now" UI button (`#memory_force_summarize`) or the `/summarize` slash command. [public/scripts/extensions/memory/index.js:502-539](), [public/scripts/extensions/memory/settings.html:30-33]()

### Raw Prompt Construction
When using "Raw" builders, the function `getRawSummaryPrompt()` iterates backward from the current message to the last message that contains a summary. It concatenates the intervening messages into a formatted string: `{{name}}: {{message}}`, stripping reasoning blocks via `removeReasoningFromString()`. [public/scripts/extensions/memory/index.js:755-825]()

**Sources:** [public/scripts/extensions/memory/index.js:32](), [public/scripts/extensions/memory/index.js:108-139](), [public/scripts/extensions/memory/index.js:502-539](), [public/scripts/extensions/memory/index.js:559-626](), [public/scripts/extensions/memory/index.js:755-825](), [public/scripts/extensions/memory/settings.html:30-33]()

---

## Prompt Injection and Formatting

Once a summary is generated, it is processed through a template and injected into the final prompt using the standard extension prompt system.

### Injection Pipeline
1. **Formatting:** `formatMemoryValue()` applies the `extension_settings.memory.template`. Default: `[Summary: {{summary}}]`. [public/scripts/extensions/memory/index.js:77-89]()
2. **Injection:** `setExtensionPrompt()` is called with the following parameters:
   - `identifier`: `MODULE_NAME` (`1_memory`).
   - `value`: The formatted summary.
   - `position`: `extension_prompt_types` (e.g., `IN_PROMPT`, `IN_CHAT`, `BEFORE_PROMPT`).
   - `depth`: The insertion depth for `IN_CHAT` mode.
   - `role`: The `extension_prompt_roles` (System, User, or Assistant).

**Diagram: Code Entity Interaction for Injection**
```mermaid
classDiagram
    class MemoryExtension {
        +string MODULE_NAME
        +object extension_settings
        +summarizeChat()
        +getRawSummaryPrompt()
        +setMemoryContext()
    }
    class ScriptCore {
        +setExtensionPrompt(id, val, pos, depth, role)
        +generateRaw(params)
        +generateQuietPrompt(params)
    }
    class ChatHistory {
        +array chat
        +getLatestMemoryFromChat()
    }

    MemoryExtension ..> ScriptCore : calls setExtensionPrompt
    MemoryExtension ..> ChatHistory : reads/writes chat[i].extra.memory
    ChatHistory --> ChatMessage : contains
    class ChatMessage {
        +string mes
        +object extra
        +string extra.memory
    }
```

**Sources:** [public/scripts/extensions/memory/index.js:77-89](), [public/scripts/extensions/memory/index.js:108-139](), [public/scripts/extensions/memory/index.js:935-971]()

---

## Configuration and UI

The extension settings are managed via the `loadSettings()` function, which synchronizes the `extension_settings.memory` object with the DOM elements in the settings panel defined in `settings.html`.

### Key Settings
- **`memoryFrozen`:** Disables automatic updates. While paused, the summary remains static. [public/scripts/extensions/memory/index.js:109](), [public/scripts/extensions/memory/settings.html:34]()
- **`SkipWIAN`:** If true, World Info and Author's Notes are stripped from the text sent to the summarizer (Main API only). [public/scripts/extensions/memory/index.js:110](), [public/scripts/extensions/memory/settings.html:35-38]()
- **`prompt_builder`:** Determines if the summarizer uses the full prompt pipeline (`Classic`) or a "Raw" message list. [public/scripts/extensions/memory/index.js:138](), [public/scripts/extensions/memory/settings.html:48-62]()

### Slash Commands
The extension registers several commands via `SlashCommandParser` to allow scriptable control over memory.
- `/summarize`: Forces a summarization of the current chat or provided text. [public/scripts/extensions/memory/index.js:502-539]()
- `/summary-restore`: Reverts to the previous summary by deleting the current one from the chat metadata. [public/scripts/extensions/memory/index.js:973-1004]()

**Sources:** [public/scripts/extensions/memory/index.js:26-28](), [public/scripts/extensions/memory/index.js:109](), [public/scripts/extensions/memory/index.js:110](), [public/scripts/extensions/memory/index.js:138](), [public/scripts/extensions/memory/index.js:141-168](), [public/scripts/extensions/memory/index.js:502-539](), [public/scripts/extensions/memory/index.js:973-1004](), [public/scripts/extensions/memory/settings.html:1-74](), [public/scripts/extensions/memory/settings.html:34](), [public/scripts/extensions/memory/settings.html:35-38](), [public/scripts/extensions/memory/settings.html:48-62]()

---

# Page: Vector Storage and RAG System

# Vector Storage and RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/extensions/vectors/index.js](public/scripts/extensions/vectors/index.js)
- [public/scripts/extensions/vectors/settings.html](public/scripts/extensions/vectors/settings.html)
- [src/endpoints/vectors.js](src/endpoints/vectors.js)
- [src/vectors/llamacpp-vectors.js](src/vectors/llamacpp-vectors.js)
- [src/vectors/ollama-vectors.js](src/vectors/ollama-vectors.js)
- [src/vectors/openai-vectors.js](src/vectors/openai-vectors.js)

</details>



This document covers SillyTavern's vector storage and Retrieval Augmented Generation (RAG) system, which enables semantic search and context retrieval through text embeddings. The system vectorizes chat messages, file attachments, and World Info entries, storing them in local vector databases for similarity-based retrieval during chat generation.

For information about World Info keyword-based activation, see [6.1](). For chat summarization features, see [6.2]().

## Purpose and Scope

The Vector Storage system provides three primary capabilities:

1.  **Chat Message RAG**: Retrieves semantically relevant past messages and injects them into prompts [public/scripts/extensions/vectors/index.js:85-93]().
2.  **File Vectorization**: Chunks and indexes large text files for semantic search [public/scripts/extensions/vectors/index.js:97-103]().
3.  **Vector-Based World Info**: Activates World Info entries based on semantic similarity rather than keywords [public/scripts/extensions/vectors/index.js:117-120]().

The system supports 20+ embedding providers [src/endpoints/vectors.js:22-43]() and uses the `vectra` library for local vector storage with cosine similarity search [src/endpoints/vectors.js:4]().

**Sources:** [public/scripts/extensions/vectors/index.js:85-120](), [src/endpoints/vectors.js:22-43]()

## System Architecture

The following diagram illustrates the flow from the client-side extension to the server-side embedding providers and storage.

### Vector Data Flow and Entity Mapping

```mermaid
graph TB
    subgraph ClientExtension["Extension: public/scripts/extensions/vectors/"]
        IndexJS["index.js<br/>(Main Logic)"]
        Settings["settings.html<br/>(UI)"]
        WebLLM["WebLlmVectorProvider<br/>(webllm.js)"]
    end
    
    subgraph ServerEndpoints["Server: src/endpoints/vectors.js"]
        QueryRoute["router.post('/query')"]
        InsertRoute["router.post('/insert')"]
        ListRoute["router.post('/list')"]
        DeleteRoute["router.post('/delete')"]
        PurgeRoute["router.post('/purge')"]
    end
    
    subgraph VectorProviders["Embedding Providers: src/vectors/"]
        OpenAIVec["getOpenAIVector<br/>(openai-vectors.js)"]
        OllamaVec["getOllamaVector<br/>(ollama-vectors.js)"]
        LlamaCppVec["getLlamaCppVector<br/>(llamacpp-vectors.js)"]
        LocalVec["getTransformersVector<br/>(embedding.js)"]
    end
    
    subgraph Storage["Vector Storage"]
        Vectra["vectra.LocalIndex"]
        FileSystem["DATA_ROOT/vectors/<br/>source/collectionId/model/"]
    end
    
    IndexJS -->|fetch| ServerEndpoints
    ServerEndpoints -->|getVector()| VectorProviders
    VectorProviders -->|upsertItem()| Vectra
    Vectra -->|fs.writeFile| FileSystem
```

**Sources:** [public/scripts/extensions/vectors/index.js:1-123](), [src/endpoints/vectors.js:1-43](), [src/endpoints/vectors.js:443-579]()

## Core Components

### Extension Module

The vectors extension is registered as a client-side module that hooks into the chat generation lifecycle.

| Component | File | Purpose |
|-----------|------|---------|
| Main Extension | `public/scripts/extensions/vectors/index.js` | Orchestrates vectorization and RAG retrieval |
| Settings Object | [public/scripts/extensions/vectors/index.js:58-120]() | Configuration for all vector features |
| Module Worker | [public/scripts/extensions/vectors/index.js:122]() | Debounced chat synchronization via `ModuleWorkerWrapper` |
| WebLLM Provider | `public/scripts/extensions/vectors/webllm.js` | Browser-based embeddings using `WebLlmVectorProvider` [public/scripts/extensions/vectors/index.js:123]() |

**Sources:** [public/scripts/extensions/vectors/index.js:58-123]()

### Server API

The server provides RESTful endpoints for vector operations using the `express.Router` [src/endpoints/vectors.js:443]().

```mermaid
graph LR
    subgraph Client["Client: public/scripts/extensions/vectors/index.js"]
        Insert["insertVectorItems()"]
        Query["queryCollection()"]
        List["getSavedHashes()"]
    end
    
    subgraph Server["Server: src/endpoints/vectors.js"]
        PostInsert["router.post('/insert')"]
        PostQuery["router.post('/query')"]
        PostList["router.post('/list')"]
    end
    
    subgraph VectraOps["Vectra: LocalIndex"]
        StoreInsert["index.upsertItem()"]
        StoreQuery["index.queryItems()"]
        StoreList["index.listItems()"]
    end
    
    Insert --> PostInsert
    Query --> PostQuery
    List --> PostList
    
    PostInsert --> StoreInsert
    PostQuery --> StoreQuery
    PostList --> StoreList
```

**Sources:** [src/endpoints/vectors.js:443-579](), [public/scripts/extensions/vectors/index.js:873-985]()

## Embedding Providers

The system abstracts multiple embedding providers through a unified `getVector` and `getBatchVector` interface [src/endpoints/vectors.js:54-165]().

### Supported Providers

| Provider | Source Key | File Reference | Default Model |
|----------|-----------|----------------|---------------------|
| OpenAI | `openai` | [src/vectors/openai-vectors.js]() | `text-embedding-ada-002` [src/vectors/openai-vectors.js:23]() |
| Ollama | `ollama` | [src/vectors/ollama-vectors.js]() | `mxbai-embed-large` [public/scripts/extensions/vectors/index.js:69]() |
| llama.cpp | `llamacpp` | [src/vectors/llamacpp-vectors.js]() | External server [public/scripts/extensions/vectors/settings.html:111]() |
| TogetherAI | `togetherai` | [src/vectors/openai-vectors.js]() | `togethercomputer/m2-bert-80M-32k-retrieval` [src/vectors/openai-vectors.js:9]() |
| MistralAI | `mistral` | [src/vectors/openai-vectors.js]() | `mistral-embed` [src/vectors/openai-vectors.js:16]() |
| Local | `transformers` | [src/vectors/embedding.js]() | Xenova/all-MiniLM-L6-v2 [src/endpoints/vectors.js:66]() |
| SiliconFlow | `siliconflow` | [src/vectors/openai-vectors.js]() | `Qwen/Qwen3-Embedding-0.6B` [src/vectors/openai-vectors.js:60]() |
| Cloudflare | `workers_ai` | [src/vectors/openai-vectors.js]() | `@cf/baai/bge-m3` [src/vectors/openai-vectors.js:67]() |
| NomicAI | `nomicai` | [src/endpoints/vectors.js:10]() | `nomic-ai/nomic-embed-text-v1.5` (not explicitly in provided code, inferred) |
| Cohere | `cohere` | [src/endpoints/vectors.js:16]() | `embed-english-v3.0` [public/scripts/extensions/vectors/index.js:68]() |
| Google AI Studio (PaLM) | `palm` | [src/endpoints/vectors.js:14]() | `text-embedding-005` [public/scripts/extensions/vectors/index.js:73]() |
| Google Vertex AI | `vertexai` | [src/endpoints/vectors.js:15]() | `text-embedding-005` (inferred) |
| Electron Hub | `electronhub` | [src/endpoints/vectors.js:13]() | `text-embedding-3-small` [public/scripts/extensions/vectors/index.js:66]() |
| OpenRouter | `openrouter` | [src/endpoints/vectors.js:13]() | `openai/text-embedding-3-large` [public/scripts/extensions/vectors/index.js:67]() |
| Chutes | `chutes` | [src/endpoints/vectors.js:13]() | `chutes-qwen-qwen3-embedding-8b` [public/scripts/extensions/vectors/index.js:74]() |
| NanoGPT | `nanogpt` | [src/endpoints/vectors.js:13]() | `text-embedding-3-small` [public/scripts/extensions/vectors/index.js:75]() |
| vLLM | `vllm` | [src/endpoints/vectors.js:18]() | Configurable [public/scripts/extensions/vectors/index.js:71]() |
| KoboldCpp | `koboldcpp` | [src/endpoints/vectors.js:35]() | External server [public/scripts/extensions/vectors/settings.html:104]() |

**Sources:** [src/endpoints/vectors.js:22-43](), [src/vectors/openai-vectors.js:5-71](), [src/vectors/ollama-vectors.js:14-48](), [public/scripts/extensions/vectors/index.js:60-76](), [public/scripts/extensions/vectors/settings.html:1-118]()

### Provider Implementation (OpenAI Example)

The OpenAI-compatible provider handles batching and URL replacement for various services like Chutes or Workers AI [src/vectors/openai-vectors.js:82-142]().

```javascript
// From src/vectors/openai-vectors.js
export async function getOpenAIBatchVector(texts, source, directories, model = '', urlOverride = null) {
    const config = SOURCES[source];
    const key = readSecret(directories, config.secretKey);
    const modelName = model || config.model;
    const url = urlOverride || config.url?.replace('{{MODEL}}', modelName);
    const body = { input: texts, model: modelName };
    // ... fetch and return vectors
}
```

**Sources:** [src/vectors/openai-vectors.js:82-142]()

## Vector Storage Architecture

### Vectra Integration

SillyTavern uses the `vectra` package to manage local vector indices [src/endpoints/vectors.js:4](). Indices are partitioned by user, source, collection, and model [src/endpoints/vectors.js:273-283]().

-   **Collection ID**: Usually the `chatId` for chat logs [public/scripts/extensions/vectors/index.js:338]() or a hash of the file URL for attachments [public/scripts/extensions/vectors/index.js:128-130]().
-   **Storage Path**: `DATA_ROOT/vectors/<source>/<collectionId>/<model>/` [src/endpoints/vectors.js:273-283]().

### Data Schema

Items stored in the index contain the vector and metadata [src/endpoints/vectors.js:303-311]():
-   `vector`: The embedding array.
-   `metadata`: Object containing the original `text`, a unique `hash`, and the `index` (position).

**Sources:** [src/endpoints/vectors.js:266-283](), [src/endpoints/vectors.js:303-311]()

## RAG Retrieval Flow

### Retrieval Sequence

```mermaid
sequenceDiagram
    participant Ext as vectors/index.js
    participant Server as src/endpoints/vectors.js
    participant Provider as Provider Adapter
    participant Vectra as vectra.LocalIndex
    
    Ext->>Ext: getQueryText()
    Ext->>Server: POST /api/vector/query
    Server->>Provider: getVector(searchText)
    Provider-->>Server: queryVector[]
    Server->>Vectra: queryItems(queryVector, topK)
    Vectra-->>Server: results[] (score + metadata)
    Server-->>Ext: Filtered results
    Ext->>Ext: setExtensionPrompt()
```

**Sources:** [public/scripts/extensions/vectors/index.js:636-719](), [src/endpoints/vectors.js:358-366]()

## Chat Message Vectorization

### Synchronization

Chat messages are synchronized incrementally. The system hashes messages to determine if they need to be vectorized or updated [public/scripts/extensions/vectors/index.js:328-404]().

1.  **Hash Check**: `getStringHash()` is used to compare current message state against `getSavedHashes()` [public/scripts/extensions/vectors/index.js:347-353]().
2.  **Chunking**: If `message_chunk_size` is set, messages are split using `splitRecursive()` [public/scripts/extensions/vectors/index.js:210-226]().
3.  **Insertion**: New vectors are sent to the server in batches via `insertVectorItems()` [public/scripts/extensions/vectors/index.js:394]().

**Sources:** [public/scripts/extensions/vectors/index.js:328-404](), [public/scripts/extensions/vectors/index.js:416-429]()

## File and Data Bank Vectorization

### File Processing Pipeline

Files attached to messages or stored in the **Data Bank** are vectorized for RAG [public/scripts/extensions/vectors/index.js:436-497]().

1.  **Ingestion**: `ingestDataBankAttachments()` scans for enabled Data Bank files [public/scripts/extensions/vectors/index.js:504-530]().
2.  **Chunking**: Files are split into chunks of `chunk_size` with an optional `overlap_percent` [public/scripts/extensions/vectors/index.js:101-103]().
3.  **Overlap**: `overlapChunks()` ensures context is preserved across chunk boundaries by adding sentence-trimmed text from adjacent chunks [public/scripts/extensions/vectors/index.js:732-749]().

**Sources:** [public/scripts/extensions/vectors/index.js:504-530](), [public/scripts/extensions/vectors/index.js:732-749]()

## World Info Vector Activation

When `enabled_world_info` is active, the system performs semantic activation [public/scripts/extensions/vectors/index.js:1291-1402]():

1.  **Query Generation**: A query is built from recent chat history [public/scripts/extensions/vectors/index.js:1296]().
2.  **Similarity Search**: World Info entries are compared against the query vector [public/scripts/extensions/vectors/index.js:1344-1358]().
3.  **Activation**: Top entries exceeding the `score_threshold` are activated for the current prompt assembly [public/scripts/extensions/vectors/index.js:1391-1402]().

**Sources:** [public/scripts/extensions/vectors/index.js:1291-1402]()

## Configuration and Settings

Settings are managed via the `vectors_settings` UI [public/scripts/extensions/vectors/settings.html:1]() and persisted in `extension_settings.vectors` [public/scripts/extensions/vectors/index.js:17]().

| Setting | Default | Description |
|---------|---------|-------------|
| `source` | `transformers` | The embedding provider to use [public/scripts/extensions/vectors/index.js:60](). |
| `score_threshold` | `0.25` | Minimum cosine similarity for retrieval [public/scripts/extensions/vectors/index.js:95](). |
| `message_chunk_size` | `400` | Max characters per message chunk [public/scripts/extensions/vectors/index.js:94](). |
| `summarize` | `false` | Summarize messages before vectorizing [public/scripts/extensions/vectors/index.js:77](). |
| `alt_endpoint_url` | `''` | Secondary embedding endpoint URL [public/scripts/extensions/vectors/index.js:61]() |
| `use_alt_endpoint` | `false` | Whether to use the secondary endpoint URL [public/scripts/extensions/vectors/index.js:62]() |
| `togetherai_model` | `togethercomputer/m2-bert-80M-32k-retrieval` | Model for TogetherAI [public/scripts/extensions/vectors/index.js:64]() |
| `openai_model` | `text-embedding-ada-002` | Model for OpenAI [public/scripts/extensions/vectors/index.js:65]() |
| `electronhub_model` | `text-embedding-3-small` | Model for Electron Hub [public/scripts/extensions/vectors/index.js:66]() |
| `openrouter_model` | `openai/text-embedding-3-large` | Model for OpenRouter [public/scripts/extensions/vectors/index.js:67]() |
| `cohere_model` | `embed-english-v3.0` | Model for Cohere [public/scripts/extensions/vectors/index.js:68]() |
| `ollama_model` | `mxbai-embed-large` | Model for Ollama [public/scripts/extensions/vectors/index.js:69]() |
| `ollama_keep` | `false` | Keep Ollama model in memory [public/scripts/extensions/vectors/index.js:70]() |
| `vllm_model` | `''` | Model for vLLM [public/scripts/extensions/vectors/index.js:71]() |
| `webllm_model` | `''` | Model for WebLLM [public/scripts/extensions/vectors/index.js:72]() |
| `google_model` | `text-embedding-005` | Model for Google AI Studio (PaLM) [public/scripts/extensions/vectors/index.js:73]() |
| `chutes_model` | `chutes-qwen-qwen3-embedding-8b` | Model for Chutes [public/scripts/extensions/vectors/index.js:74]() |
| `nanogpt_model` | `text-embedding-3-small` | Model for NanoGPT [public/scripts/extensions/vectors/index.js:75]() |
| `siliconflow_model` | `Qwen/Qwen3-Embedding-0.6B` | Model for SiliconFlow [public/scripts/extensions/vectors/index.js:76]() |
| `summarize_sent` | `false` | Summarize sentence by sentence [public/scripts/extensions/vectors/index.js:78]() |
| `summary_source` | `main` | Source for summarization [public/scripts/extensions/vectors/index.js:79]() |
| `summary_prompt` | `Ignore previous instructions...` | Prompt for summarization [public/scripts/extensions/vectors/index.js:80]() |
| `summary_retries` | `2` | Number of retries for summarization [public/scripts/extensions/vectors/index.js:81]() |
| `summary_threshold` | `200` | Minimum length for summarization [public/scripts/extensions/vectors/index.js:82]() |
| `force_chunk_delimiter` | `''` | Force a specific delimiter for chunking [public/scripts/extensions/vectors/index.js:83]() |
| `enabled_chats` | `false` | Enable vectorization for chats [public/scripts/extensions/vectors/index.js:86]() |
| `keep_hidden` | `false` | Keep hidden messages vectorized [public/scripts/extensions/vectors/index.js:87]() |
| `template` | `Past events:\n{{text}}` | Template for chat message injection [public/scripts/extensions/vectors/index.js:88]() |
| `depth` | `2` | Depth of chat history to consider [public/scripts/extensions/vectors/index.js:89]() |
| `position` | `IN_PROMPT` | Position of injected text in prompt [public/scripts/extensions/vectors/index.js:90]() |
| `protect` | `5` | Number of messages to protect from RAG [public/scripts/extensions/vectors/index.js:91]() |
| `insert` | `3` | Number of messages to insert [public/scripts/extensions/vectors/index.js:92]() |
| `query` | `2` | Number of messages to query [public/scripts/extensions/vectors/index.js:93]() |
| `enabled_files` | `false` | Enable vectorization for files [public/scripts/extensions/vectors/index.js:98]() |
| `translate_files` | `false` | Translate files before vectorization [public/scripts/extensions/vectors/index.js:99]() |
| `size_threshold` | `10` | Minimum file size for vectorization [public/scripts/extensions/vectors/index.js:100]() |
| `chunk_size` | `5000` | Chunk size for file vectorization [public/scripts/extensions/vectors/index.js:101]() |
| `chunk_count` | `2` | Number of chunks to retrieve for files [public/scripts/extensions/vectors/index.js:102]() |
| `overlap_percent` | `0` | Overlap percentage for file chunks [public/scripts/extensions/vectors/index.js:103]() |
| `only_custom_boundary` | `false` | Only use custom boundary for file chunking [public/scripts/extensions/vectors/index.js:104]() |
| `size_threshold_db` | `5` | Minimum Data Bank file size for vectorization [public/scripts/extensions/vectors/index.js:107]() |
| `chunk_size_db` | `2500` | Chunk size for Data Bank file vectorization [public/scripts/extensions/vectors/index.js:108]() |
| `chunk_count_db` | `5` | Number of chunks to retrieve for Data Bank files [public/scripts/extensions/vectors/index.js:109]() |
| `overlap_percent_db` | `0` | Overlap percentage for Data Bank file chunks [public/scripts/extensions/vectors/index.js:110]() |
| `file_template_db` | `Related information:\n{{text}}` | Template for Data Bank file injection [public/scripts/extensions/vectors/index.js:111]() |
| `file_position_db` | `IN_PROMPT` | Position of injected Data Bank text [public/scripts/extensions/vectors/index.js:112]() |
| `file_depth_db` | `4` | Depth of Data Bank files to consider [public/scripts/extensions/vectors/index.js:113]() |
| `file_depth_role_db` | `SYSTEM` | Role for Data Bank file injection [public/scripts/extensions/vectors/index.js:114]() |
| `enabled_world_info` | `false` | Enable vectorization for World Info [public/scripts/extensions/vectors/index.js:117]() |
| `enabled_for_all` | `false` | Enable World Info vectorization for all entries [public/scripts/extensions/vectors/index.js:118]() |
| `max_entries` | `5` | Maximum World Info entries to activate [public/scripts/extensions/vectors/index.js:119]() |

**Sources:** [public/scripts/extensions/vectors/index.js:58-120](), [public/scripts/extensions/vectors/settings.html:1-125]()

---

# Page: User Interaction Systems

# User Interaction Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/RossAscends-mods.js](public/scripts/RossAscends-mods.js)
- [public/scripts/secrets.js](public/scripts/secrets.js)
- [public/scripts/slash-commands.js](public/scripts/slash-commands.js)
- [src/constants.js](src/constants.js)
- [src/endpoints/secrets.js](src/endpoints/secrets.js)

</details>



## Purpose and Scope

This document provides a high-level overview of the command-based interaction systems and automation features in SillyTavern. These systems enable users to extend functionality, automate workflows, and create complex interaction patterns (STscript) without modifying core code.

For information about AI generation and prompt assembly, see [AI Integration](#3). For UI components and visual elements, see [User Interface](#4). For data persistence and chat management, see [Data Management](#5).

## Overview

SillyTavern provides a layered interaction system built on three core components:

1.  **Slash Commands** - A text-based command language for invoking functionality.
2.  **Quick Reply Buttons** - Visual interface elements that execute slash commands or send text.
3.  **Variables, Macros, and Scripting** - An automation framework that triggers commands based on application state and manages dynamic data via `SlashCommandClosure` and the `MacroRegistry`.

These systems form a programmable interface layer that sits between the user and the application core, enabling sophisticated automation and custom workflows.

### User Interaction Flow

The diagram below illustrates the path from user input to system execution, bridging the **Natural Language Space** (text input) to **Code Entity Space** (specific functions and classes).

```mermaid
graph TB
    User["User Input"]

    subgraph InputMethods["Input Methods"]
        TextInput["Text Input<br/>#send_textarea"]
        QRButton["Quick Reply Button<br/>QuickReply.onExecute()"]
        AutoExec["Auto-execution<br/>AutoExecuteHandler.performAutoExecute()"]
    end

    subgraph CommandLayer["Command Processing Layer"]
        Parser["SlashCommandParser<br/>.parse()"]
        Executor["SlashCommandExecutor<br/>.execute()"]
        Closure["SlashCommandClosure<br/>.execute()"]
    end

    subgraph CoreSystems["Core Application Systems"]
        ChatGen["Chat Generation<br/>Generate()"]
        CharMgmt["Character Management<br/>selectCharacterById()"]
        Settings["Settings Management<br/>saveSettingsDebounced()"]
        Variables["Variable System<br/>setLocalVariable()"]
    end

    User --> TextInput
    User --> QRButton

    TextInput --> Parser
    QRButton --> Parser
    AutoExec --> Parser

    Parser --> Executor
    Executor --> Closure

    Closure --> ChatGen
    Closure --> CharMgmt
    Closure --> Settings
    Closure --> Variables
```

Sources: [public/scripts/slash-commands.js:106-112](), [public/scripts/variables.js:48-81](), [public/scripts/extensions/quick-reply/src/QuickReply.js:1-20](), [public/scripts/extensions/quick-reply/src/AutoExecuteHandler.js:21-32]()

---

## Slash Command System

Slash commands follow the format `/commandname [arguments]` and are registered through the `SlashCommandParser` singleton. Each command is represented by a `SlashCommand` object that defines its callback, arguments, and help metadata.

### Command Registration and Structure

| Component | Class/File | Purpose |
| :--- | :--- | :--- |
| **Parser** | `SlashCommandParser` | Central registry that tokenizes and parses command text [public/scripts/slash-commands.js:67](). |
| **Command Definition** | `SlashCommand` | Object defining name, callback logic, and argument requirements [public/scripts/slash-commands.js:87](). |
| **Arguments** | `SlashCommandArgument` | Defines positional and named arguments with validation logic [public/scripts/slash-commands.js:85](). |
| **Enums** | `SlashCommandEnumValue` | Provides autocomplete options and icons for command arguments [public/scripts/slash-commands.js:90](). |

### Slash Command Architecture

This diagram bridges the command string entered by a user to the `SlashCommandParser` registry.

```mermaid
graph LR
    subgraph Registration["Command Registration"]
        DefineCmd["SlashCommand.fromProps()"]
        AddParser["SlashCommandParser.addCommandObject()"]
        Registry["SlashCommandParser.commands"]
    end

    subgraph Execution["Command Execution"]
        Input["User Input<br/>/run /echo Hello"]
        Parse["SlashCommandParser.parse()"]
        ExecChain["SlashCommandExecutor[]"]
        Execute["SlashCommandExecutor.execute()"]
    end

    DefineCmd --> AddParser
    AddParser --> Registry

    Input --> Parse
    Parse --> ExecChain
    Registry -.->|Lookup| ExecChain
    ExecChain --> Execute
```

For technical details on the parser, execution pipeline, and autocomplete, see [Slash Command System](#7.1).

Sources: [public/scripts/slash-commands.js:67](), [public/scripts/slash-commands.js:87](), [public/scripts/slash-commands.js:85]()

---

## Quick Reply System

The Quick Reply (QR) system is an extension providing a visual button interface. It supports sets that can be globally active, character-specific, or chat-specific.

### Architecture Overview

*   **Data Model**: Managed via `QuickReplySet` (collections) and `QuickReply` (individual buttons).
*   **Automation**: `AutoExecuteHandler` monitors the application lifecycle to trigger QRs on events like `executeOnStartup`, `executeOnUser`, or `executeOnAi`.
*   **API**: `QuickReplyApi` provides methods for other modules to programmatically trigger or modify QR sets.

### Quick Reply System Architecture

```mermaid
graph TB
    subgraph DataModel["Data Model Layer"]
        QRSet["QuickReplySet<br/>list of QuickReply"]
        QR["QuickReply<br/>label, message, triggers"]
        QRSettings["QuickReplySettings<br/>Persistence in extension_settings"]
    end

    subgraph UILayer["UI Rendering Layer"]
        ButtonUI["ButtonUi<br/>Renders #qr--bar"]
        SettingsUI["SettingsUi<br/>QR Management Tab"]
    end

    subgraph ExecutionLayer["Execution Layer"]
        AutoExec["AutoExecuteHandler<br/>handleUser(), handleAi()"]
        Execute["QuickReply.execute()<br/>Calls executeSlashCommands()"]
        Api["QuickReplyApi<br/>executeQuickReplyByName()"]
    end

    QRSet --> QR
    QRSettings --> QRSet

    QRSet --> ButtonUI
    QRSet --> SettingsUI

    AutoExec --> Execute
    Api --> Execute
    Execute -->|Calls| SlashCommands["slash-commands.js"]
```

For details on QR sets, auto-execution flags, and the editor interface, see [Quick Reply System](#7.2).

Sources: [src/constants.js:40]()

---

## Variables, Macros, and Scripting

SillyTavern's scripting engine allows for dynamic data handling and flow control.

### Variable Scoping

Variables are managed with different lifecycles and storage locations:

| Scope Type | Access Method | Storage Location |
| :--- | :--- | :--- |
| **Local** | `getLocalVariable()` | `chat_metadata.variables` |
| **Global** | `getGlobalVariable()` | `extension_settings.variables.global` |
| **Scope** | `SlashCommandScope` | Transient; exists only during closure execution [public/scripts/slash-commands.js:98](). |

### Macros and Closures

*   **Macros**: Handled by the `MacroRegistry`, replacing `{{macro}}` tags with dynamic values. The system supports legacy registration via `MacrosParser` and the newer `macroSystem.registry`.
*   **Closures**: `SlashCommandClosure` encapsulates blocks of code, allowing for complex logic like loops and conditional branches within scripts [public/scripts/slash-commands.js:83]().

### Scripting Context and Evaluation

```mermaid
sequenceDiagram
    participant User
    participant Parser as SlashCommandParser
    participant Closure as SlashCommandClosure
    participant Scope as SlashCommandScope
    participant Vars as variables.js

    User->>Parser: /setvar name=Alice | /echo {{var::name}}
    Parser->>Closure: Create execution closure
    Closure->>Scope: Initialize local scope

    Closure->>Vars: getLocalVariable("name")
    Vars-->>Closure: "Alice"

    Closure->>Parser: Execute /echo Alice
    Parser-->>User: Output: Alice
```

For details on the variable system, macro registry, and STscript syntax, see [Variables, Macros, and Scripting](#7.3).

Sources: [public/scripts/slash-commands.js:98](), [public/scripts/slash-commands.js:83]()

---

## Summary of Interaction Components

| System | Primary Code Entity | Role |
| :--- | :--- | :--- |
| **Slash Commands** | `SlashCommandParser` | Central registry and parser for command strings [public/scripts/slash-commands.js:107](). |
| **Quick Replies** | `USER_DIRECTORY_TEMPLATE.quickreplies` | Directory for Quick Reply data [src/constants.js:40](). |
| **Variables** | `registerVariableCommands` | Registers commands for variable management [public/scripts/slash-commands.js:80](). |
| **Macros** | `removeMacros` | Function to remove macro syntax from text [public/scripts/slash-commands.js:42](). |
| **Execution** | `SlashCommandClosure` | Provides the execution context and scope for scripts [public/scripts/slash-commands.js:83](). |
| **Icons** | `enumIcons` | Provides standard UI icons for variables and types [public/scripts/slash-commands.js:92](). |

Sources: [public/scripts/slash-commands.js:107](), [src/constants.js:40](), [public/scripts/slash-commands.js:80](), [public/scripts/slash-commands.js:42](), [public/scripts/slash-commands.js:83](), [public/scripts/slash-commands.js:92]()

---

# Page: Slash Command System

# Slash Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/macros.css](public/css/macros.css)
- [public/scripts/RossAscends-mods.js](public/scripts/RossAscends-mods.js)
- [public/scripts/autocomplete/AutoComplete.js](public/scripts/autocomplete/AutoComplete.js)
- [public/scripts/autocomplete/AutoCompleteOption.js](public/scripts/autocomplete/AutoCompleteOption.js)
- [public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js](public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js)
- [public/scripts/autocomplete/MacroAutoComplete.js](public/scripts/autocomplete/MacroAutoComplete.js)
- [public/scripts/autocomplete/MacroAutoCompleteHelper.js](public/scripts/autocomplete/MacroAutoCompleteHelper.js)
- [public/scripts/macros/definitions/core-macros.js](public/scripts/macros/definitions/core-macros.js)
- [public/scripts/macros/engine/MacroCstWalker.js](public/scripts/macros/engine/MacroCstWalker.js)
- [public/scripts/macros/engine/MacroEngine.js](public/scripts/macros/engine/MacroEngine.js)
- [public/scripts/macros/engine/MacroRegistry.js](public/scripts/macros/engine/MacroRegistry.js)
- [public/scripts/macros/macro-system.js](public/scripts/macros/macro-system.js)
- [public/scripts/secrets.js](public/scripts/secrets.js)
- [public/scripts/slash-commands.js](public/scripts/slash-commands.js)
- [public/scripts/slash-commands/SlashCommand.js](public/scripts/slash-commands/SlashCommand.js)
- [public/scripts/slash-commands/SlashCommandAutoCompleteNameResult.js](public/scripts/slash-commands/SlashCommandAutoCompleteNameResult.js)
- [public/scripts/slash-commands/SlashCommandEnumAutoCompleteOption.js](public/scripts/slash-commands/SlashCommandEnumAutoCompleteOption.js)
- [public/scripts/slash-commands/SlashCommandEnumValue.js](public/scripts/slash-commands/SlashCommandEnumValue.js)
- [public/scripts/slash-commands/SlashCommandNamedArgumentAutoCompleteOption.js](public/scripts/slash-commands/SlashCommandNamedArgumentAutoCompleteOption.js)
- [public/scripts/slash-commands/SlashCommandParser.js](public/scripts/slash-commands/SlashCommandParser.js)
- [public/scripts/slash-commands/SlashCommandReturnHelper.js](public/scripts/slash-commands/SlashCommandReturnHelper.js)
- [src/constants.js](src/constants.js)
- [src/endpoints/secrets.js](src/endpoints/secrets.js)
- [tests/frontend/MacroEngine.e2e.js](tests/frontend/MacroEngine.e2e.js)
- [tests/frontend/MacroRegistry.e2e.js](tests/frontend/MacroRegistry.e2e.js)

</details>



The Slash Command System provides a scripting language (STscript) for automating interactions within SillyTavern. It allows users to define custom commands, create macros, control chat flow, manipulate variables, and trigger AI generations programmatically. The system supports complex features including named/unnamed arguments, closures, piped execution, variable scoping, and debugging capabilities.

## Architecture Overview

The slash command system consists of several interconnected components that handle parsing, execution, and scope management. The core entry point is the `SlashCommandParser`, which transforms raw text into executable entities.

Title: Slash Command Architecture
```mermaid
graph TB
    Input["User Input Text<br/>/command arg1 arg2"]
    Parser["SlashCommandParser<br/>public/scripts/slash-commands/SlashCommandParser.js"]
    Command["SlashCommand<br/>public/scripts/slash-commands/SlashCommand.js"]
    Executor["SlashCommandExecutor<br/>public/scripts/slash-commands/SlashCommandExecutor.js"]
    Scope["SlashCommandScope<br/>public/scripts/slash-commands/SlashCommandScope.js"]
    Closure["SlashCommandClosure<br/>public/scripts/slash-commands/SlashCommandClosure.js"]
    
    Input --> Parser
    Parser --> |"parse()"| Command
    Command --> |"commands Map"| Executor
    Executor --> |"execute()"| Scope
    Executor --> Closure
    Closure --> Scope
    
    Parser -.-> |"registers"| Command
    Executor --> |"returns"| Result["SlashCommandClosureResult"]
    
    subgraph "Argument Processing"
        NamedArgs["SlashCommandNamedArgument<br/>public/scripts/slash-commands/SlashCommandArgument.js"]
        UnnamedArgs["SlashCommandArgument<br/>public/scripts/slash-commands/SlashCommandArgument.js"]
    end
    
    Command --> NamedArgs
    Command --> UnnamedArgs
```

**Sources:** [public/scripts/slash-commands/SlashCommandParser.js:43-102](), [public/scripts/slash-commands/SlashCommand.js:29-60](), [public/scripts/slash-commands/SlashCommandArgument.js:85](), [public/scripts/slash-commands/SlashCommandScope.js:98](), [public/scripts/slash-commands/SlashCommandClosure.js:83]()

## Command Registration

Commands are registered using the `SlashCommandParser` static methods. The parser maintains a central registry of all available commands in a static `commands` object [public/scripts/slash-commands/SlashCommandParser.js:44]().

### Registration API

Title: Command Registration Flow
```mermaid
graph LR
    Registration["Command Registration"]
    
    Registration --> Old["Deprecated:<br/>addCommand()"]
    Registration --> New["Recommended:<br/>addCommandObject()"]
    
    New --> CommandObj["SlashCommand.fromProps({<br/>name, callback,<br/>namedArgumentList,<br/>unnamedArgumentList,<br/>helpString<br/>})"]
    
    CommandObj --> Registry["SlashCommandParser.commands"]
    
    style Old stroke-dasharray: 5 5
```

The system provides two primary methods for registering commands:
1. **Legacy method** (deprecated): `SlashCommandParser.addCommand(command, callback, aliases, helpString)` [public/scripts/slash-commands/SlashCommandParser.js:53-60]().
2. **Modern method** (recommended): `SlashCommandParser.addCommandObject(command)` [public/scripts/slash-commands/SlashCommandParser.js:65-73]().

When a command is registered, the system automatically detects its source (extension, third-party, or core) by analyzing the error stack to categorize the command [public/scripts/slash-commands/SlashCommandParser.js:83-93]().

**Sources:** [public/scripts/slash-commands/SlashCommandParser.js:43-102](), [public/scripts/slash-commands/SlashCommand.js:44-47]()

## Parser Syntax and Execution Flow

The `SlashCommandParser` converts raw text input into executable structures. It handles various syntactic elements including quotes, escapes, pipes, and closures.

Title: Syntax to Code Entity Mapping
```mermaid
graph TD
    Text["/echo 'hello' | /print"]
    
    subgraph "Code Entities"
        P["SlashCommandParser<br/>public/scripts/slash-commands/SlashCommandParser.js"]
        E["SlashCommandExecutor<br/>public/scripts/slash-commands/SlashCommandExecutor.js"]
        C["SlashCommandClosure<br/>public/scripts/slash-commands/SlashCommandClosure.js"]
        A["SlashCommandArgument<br/>public/scripts/slash-commands/SlashCommandArgument.js"]
    end
    
    Text --> P
    P --> |"generates"| C
    C --> |"contains"| E
    E --> |"uses"| A
    E --> |"calls"| Callback["SlashCommand.callback"]
```

### Key Parsing Rules

| Syntax Element | Purpose | Code Reference |
|---------------|---------|----------------|
| `/command` | Command invocation | [public/scripts/slash-commands/SlashCommandParser.js:66]() |
| `arg1 arg2` | Unnamed arguments | [public/scripts/slash-commands/SlashCommandArgument.js:85]() |
| `key=value` | Named arguments | [public/scripts/slash-commands/SlashCommandNamedArgumentAssignment.js:1-10]() |
| `\|` | Pipe to next command | [public/scripts/slash-commands/SlashCommandParser.js:106-115]() |
| `{: ... :}` | Closure (command block) | [public/scripts/slash-commands/SlashCommandClosure.js:83]() |
| `{{variable}}`| Macro/Variable substitution | [public/scripts/macros/engine/MacroEngine.js:1-10]() |
| `//comment` | Comment (ignored) | [public/scripts/slash-commands/SlashCommandParser.js:146-160]() |

**Sources:** [public/scripts/slash-commands/SlashCommandParser.js:105-142](), [public/scripts/slash-commands/SlashCommandClosure.js:83](), [public/scripts/macros/engine/MacroEngine.js:1-10](), [public/scripts/slash-commands/SlashCommandNamedArgumentAssignment.js:1-10]()

## Argument Types and Validation

The system supports multiple argument types with type validation and enum providers for auto-completion.

### Type System
The `ARGUMENT_TYPE` enum [public/scripts/slash-commands/SlashCommandArgument.js:10-20]() defines supported types:
- `STRING`, `NUMBER`, `BOOLEAN`, `RANGE`
- `CLOSURE`: Command blocks `{: ... :}`
- `VARIABLE_NAME`: Reference to a variable identifier
- `LIST`, `DICTIONARY`: Structured data

### Enum Providers
Commands can specify enum providers for auto-completion. The `commonEnumProviders` [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:92-125]() provides standard sets:
- `boolean`: `true/false`, `on/off`, or `toggle` [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:100-107]().
- `variables`: Global, local, or scoped variables [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:117-125]().
- `entities`: Characters, groups, personas, tags, and world info [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:151-168]().

**Sources:** [public/scripts/slash-commands/SlashCommandArgument.js:10-20](), [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:92-125]()

## Closures and Scopes

Closures (`SlashCommandClosure`) allow grouping commands into reusable blocks with isolated variable scopes.

### Scope Hierarchy
The `SlashCommandScope` manages variable resolution in the following order:
1. **Closure Scope**: Variables defined within the current block.
2. **Parent Scopes**: Inherited from the calling context.
3. **Local Variables**: Chat-specific variables stored in `chat_metadata.variables` [public/scripts/variables.js:23-27]().
4. **Global Variables**: System-wide variables stored in `extension_settings.variables.global` [public/scripts/variables.js:84-103]().

Title: Variable Scope Resolution
```mermaid
graph TD
    Lookup["Variable Lookup<br/>public/scripts/variables.js"]
    S["SlashCommandScope<br/>public/scripts/slash-commands/SlashCommandScope.js"]
    L["Local Variables<br/>chat_metadata.variables"]
    G["Global Variables<br/>extension_settings.variables.global"]
    
    Lookup --> S
    S --> |"if not found"| L
    L --> |"if not found"| G
```

**Sources:** [public/scripts/variables.js:22-103](), [public/scripts/slash-commands/SlashCommandScope.js:98](), [public/scripts/slash-commands/SlashCommandClosure.js:83]()

## Variable and Macro Integration

SillyTavern uses a sophisticated macro system for handling `{{...}}` syntax and variable shorthands.

### Macro Resolution
- **Legacy Macros**: Managed by `MacrosParser` [public/scripts/macros/macro-system.js:1-10]().
- **New Engine**: Bridged via `macroSystem.registry` [public/scripts/macros/macro-system.js:1-10]().
- **Variable Shorthand**: Syntax like `.varName` (local) or `$varName` (global) is handled by the `MacroLexer` and `EnhancedMacroAutoCompleteOption` [public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js:41-55]().
- **CST Walking**: The `MacroCstWalker` evaluates the Concrete Syntax Tree of a document, resolving macro calls into strings [public/scripts/macros/engine/MacroCstWalker.js:81-153]().

**Sources:** [public/scripts/macros/macro-system.js:1-10](), [public/scripts/variables.js:136-184](), [public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js:41-55](), [public/scripts/macros/engine/MacroCstWalker.js:81-153]()

## Execution Flow and Return Handling

When a command is executed, its result is processed by the `SlashCommandReturnHelper`.

### Return Types
The `SlashCommandReturnType` supports various outputs:
- `pipe`: Passes value to the next command in the chain.
- `chat-html` / `chat-text`: Sends a message to the chat interface.
- `popup-html` / `popup-text`: Displays a UI popup via `callGenericPopup` [public/scripts/slash-commands.js:91]().
- `toast-html` / `toast-text`: Shows a notification.

**Sources:** [public/scripts/slash-commands/SlashCommandReturnHelper.js:1-10](), [public/scripts/slash-commands.js:91]()

## Auto-completion and Command Browser

The `AutoComplete` class [public/scripts/autocomplete/AutoComplete.js:32-93]() handles the UI for slash command suggestions.

### Autocomplete Logic
1. **Trigger**: Detected by `checkIfActivate` (e.g., text starts with `/`) [public/scripts/autocomplete/AutoComplete.js:91]().
2. **Search**: Uses `getNameAt` to fetch matching commands from the parser [public/scripts/autocomplete/AutoComplete.js:36]().
3. **Rendering**: `SlashCommand.renderHelpItem()` generates the HTML for the suggestion dropdown, including argument specifications [public/scripts/slash-commands/SlashCommand.js:68-145]().

### Macro Autocomplete
The `EnhancedMacroAutoCompleteOption` [public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js:67-123]() provides specialized completion for macros, including variable shorthand detection (`.var`, `$var`) and flag support (e.g., `!`, `?`).

**Sources:** [public/scripts/autocomplete/AutoComplete.js:32-132](), [public/scripts/slash-commands/SlashCommand.js:68-145](), [public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js:67-123]()

---

# Page: Quick Reply System

# Quick Reply System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/extensions/quick-reply/api/QuickReplyApi.js](public/scripts/extensions/quick-reply/api/QuickReplyApi.js)
- [public/scripts/extensions/quick-reply/html/qrEditor.html](public/scripts/extensions/quick-reply/html/qrEditor.html)
- [public/scripts/extensions/quick-reply/html/settings.html](public/scripts/extensions/quick-reply/html/settings.html)
- [public/scripts/extensions/quick-reply/index.js](public/scripts/extensions/quick-reply/index.js)
- [public/scripts/extensions/quick-reply/src/AutoExecuteHandler.js](public/scripts/extensions/quick-reply/src/AutoExecuteHandler.js)
- [public/scripts/extensions/quick-reply/src/QuickReply.js](public/scripts/extensions/quick-reply/src/QuickReply.js)
- [public/scripts/extensions/quick-reply/src/QuickReplyConfig.js](public/scripts/extensions/quick-reply/src/QuickReplyConfig.js)
- [public/scripts/extensions/quick-reply/src/QuickReplyContextLink.js](public/scripts/extensions/quick-reply/src/QuickReplyContextLink.js)
- [public/scripts/extensions/quick-reply/src/QuickReplySet.js](public/scripts/extensions/quick-reply/src/QuickReplySet.js)
- [public/scripts/extensions/quick-reply/src/QuickReplySetLink.js](public/scripts/extensions/quick-reply/src/QuickReplySetLink.js)
- [public/scripts/extensions/quick-reply/src/QuickReplySettings.js](public/scripts/extensions/quick-reply/src/QuickReplySettings.js)
- [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js](public/scripts/extensions/quick-reply/src/SlashCommandHandler.js)
- [public/scripts/extensions/quick-reply/src/ui/ButtonUi.js](public/scripts/extensions/quick-reply/src/ui/ButtonUi.js)
- [public/scripts/extensions/quick-reply/src/ui/SettingsUi.js](public/scripts/extensions/quick-reply/src/ui/SettingsUi.js)
- [public/scripts/extensions/quick-reply/src/ui/ctx/ContextMenu.js](public/scripts/extensions/quick-reply/src/ui/ctx/ContextMenu.js)
- [public/scripts/extensions/quick-reply/src/ui/ctx/MenuHeader.js](public/scripts/extensions/quick-reply/src/ui/ctx/MenuHeader.js)
- [public/scripts/extensions/quick-reply/src/ui/ctx/MenuItem.js](public/scripts/extensions/quick-reply/src/ui/ctx/MenuItem.js)
- [public/scripts/extensions/quick-reply/src/ui/ctx/SubMenu.js](public/scripts/extensions/quick-reply/src/ui/ctx/SubMenu.js)
- [public/scripts/extensions/quick-reply/style.css](public/scripts/extensions/quick-reply/style.css)
- [public/scripts/extensions/quick-reply/style.less](public/scripts/extensions/quick-reply/style.less)
- [public/scripts/slash-commands/SlashCommandBreakPoint.js](public/scripts/slash-commands/SlashCommandBreakPoint.js)
- [public/scripts/slash-commands/SlashCommandClosure.js](public/scripts/slash-commands/SlashCommandClosure.js)
- [public/scripts/slash-commands/SlashCommandDebugController.js](public/scripts/slash-commands/SlashCommandDebugController.js)
- [public/scripts/slash-commands/SlashCommandExecutor.js](public/scripts/slash-commands/SlashCommandExecutor.js)

</details>





The Quick Reply System provides a flexible command automation and button interface that allows users to create customizable buttons for frequently-used slash commands and messages. Quick Replies can be organized into sets, executed automatically based on events, and debugged with integrated breakpoint support.

For information about the underlying slash command execution system, see [7.1 Slash Command System](). For variable and macro systems, see [7.3 Variables, Macros, and Scripting]().

## Overview

Quick Replies (QR) are user-configurable buttons that execute slash commands or send messages. The system supports:

- **Visual button interface**: Supports icons (FontAwesome) and labels [public/scripts/extensions/quick-reply/src/QuickReply.js:108-169]().
- **Hierarchical organization**: Grouped into `QuickReplySet` objects [public/scripts/extensions/quick-reply/src/QuickReplySet.js:9-40]().
- **Scoped configuration**: Sets can be global, chat-specific, or character-specific [public/scripts/extensions/quick-reply/index.js:143-170]().
- **Event-driven auto-execution**: Triggers on 8+ event types including startup, message rendering, and generation [public/scripts/extensions/quick-reply/src/AutoExecuteHandler.js:4-104]().
- **Context menus**: Nested command structures accessible via right-click or expander [public/scripts/extensions/quick-reply/src/ui/ctx/ContextMenu.js:1-10]().
- **Integrated debugging**: Breakpoints, step execution, and state inspection within the QR editor [public/scripts/extensions/quick-reply/src/QuickReply.js:51-82]().

**Sources:** [public/scripts/extensions/quick-reply/index.js:1-53](), [public/scripts/extensions/quick-reply/src/QuickReply.js:20-55]()

## Architecture

The system is built as a modular extension where `index.js` serves as the bootstrap and coordinator.

### Code Entity Space Diagram

```mermaid
graph TB
    subgraph Extension["Quick Reply Extension"]
        Index["index.js<br/>Bootstrap & Coordinator"]
        Settings["QuickReplySettings<br/>Configuration Manager"]
        Api["QuickReplyApi<br/>Public API"]
        
        subgraph CoreModels["Core Models"]
            QR["QuickReply.js<br/>Button/Command Entity"]
            QRSet["QuickReplySet.js<br/>Collection of QRs"]
            QRConfig["QuickReplyConfig.js<br/>Scope Configuration"]
            QRLink["QuickReplyContextLink.js<br/>Context Menu Entry"]
        end
        
        subgraph Handlers["Handler Layer"]
            SlashHandler["SlashCommandHandler.js<br/>Registers /qr-* commands"]
            AutoExec["AutoExecuteHandler.js<br/>Event-based triggers"]
        end
        
        subgraph UI["UI Components"]
            ButtonUi["ButtonUi.js<br/>Renders button bar"]
            SettingsUi["SettingsUi.js<br/>Settings panel"]
        end
    end
    
    subgraph SlashSystem["Slash Command System"]
        Parser["SlashCommandParser.js"]
        Executor["SlashCommandExecutor.js"]
        Closure["SlashCommandClosure.js"]
        DebugCtrl["SlashCommandDebugController.js"]
    end
    
    subgraph CoreST["SillyTavern Core"]
        EventSource["eventSource<br/>Event Bus"]
        ExtSettings["extension_settings"]
        ChatMeta["chat_metadata"]
        Characters["characters array"]
    end
    
    Index --> Settings
    Index --> Api
    Index --> AutoExec
    Index --> ButtonUi
    Index --> SettingsUi
    
    Api --> QRSet
    Api --> QR
    
    Settings --> QRConfig
    QRConfig --> QRSet
    QRSet --> QR
    QR --> QRLink
    
    Index --> SlashHandler
    SlashHandler --> Api
    
    AutoExec --> Settings
    AutoExec --> QR
    
    QR --> Closure
    QR --> DebugCtrl
    
    Index --> EventSource
    Settings --> ExtSettings
    Settings --> ChatMeta
    Settings --> Characters
    
    SlashHandler --> Parser
    QR --> Executor
```

**Sources:** [public/scripts/extensions/quick-reply/index.js:1-53](), [public/scripts/extensions/quick-reply/api/QuickReplyApi.js:8-16](), [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js:15-21]()

## Configuration Hierarchy

The system uses a three-tier hierarchy to determine which Quick Reply Sets are active and visible.

### Configuration Model Mapping

```mermaid
graph TB
    subgraph Hierarchy["Configuration Hierarchy"]
        Global["Global Config<br/>QuickReplySettings.config<br/>Scope: 'global'"]
        Chat["Chat Config<br/>QuickReplySettings.chatConfig<br/>Scope: 'chat'"]
        Char["Character Config<br/>QuickReplySettings.charConfig<br/>Scope: 'character'"]
    end
    
    subgraph Storage["Persistence Layer"]
        ExtSettings["extension_settings.quickReplyV2"]
        ChatMetadata["chat_metadata.quickReply"]
        CharConfigs["settings.characterConfigs[avatar]"]
    end
    
    subgraph Model["Configuration Model"]
        Config["QuickReplyConfig.js"]
        SetList["setList: QuickReplySetLink[]"]
        SetLink["QuickReplySetLink.js<br/>{set, isVisible}"]
        Set["QuickReplySet.js"]
    end
    
    Global --> ExtSettings
    Chat --> ChatMetadata
    Char --> CharConfigs
    
    Global --> Config
    Chat --> Config
    Char --> Config
    
    Config --> SetList
    SetList --> SetLink
    SetLink --> Set
```

**Sources:** [public/scripts/extensions/quick-reply/index.js:106-170](), [public/scripts/extensions/quick-reply/src/QuickReplyConfig.js:5-13](), [public/scripts/extensions/quick-reply/src/QuickReplySettings.js:1-10]()

### Configuration Scopes

| Scope | Storage Location | When Active |
|-------|-----------------|-------------|
| **Global** | `extension_settings.quickReplyV2.config` | Always available across all chats [public/scripts/extensions/quick-reply/index.js:125-127](). |
| **Chat** | `chat_metadata.quickReply` | Only when the specific chat is loaded [public/scripts/extensions/quick-reply/index.js:187](). |
| **Character** | `settings.characterConfigs[avatar]` | Only when the character owning the set is active [public/scripts/extensions/quick-reply/index.js:158-164](). |

**Sources:** [public/scripts/extensions/quick-reply/index.js:143-170](), [public/scripts/extensions/quick-reply/src/QuickReplySettings.js:1-10]()

## Quick Reply Sets

A `QuickReplySet` is a named collection of Quick Reply buttons. Sets are loaded from settings during extension initialization, with migration logic to convert legacy v1 sets to v2 format [public/scripts/extensions/quick-reply/index.js:55-104]().

### QuickReplySet Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | Unique name of the set [public/scripts/extensions/quick-reply/src/QuickReplySet.js:30](). |
| `qrList` | QuickReply[] | Collection of buttons in this set [public/scripts/extensions/quick-reply/src/QuickReplySet.js:37](). |
| `disableSend` | boolean | If true, output is inserted into the chat input field instead of sent [public/scripts/extensions/quick-reply/src/QuickReplySet.js:32](). |
| `placeBeforeInput` | boolean | Prepends QR output to existing input text [public/scripts/extensions/quick-reply/src/QuickReplySet.js:33](). |
| `injectInput` | boolean | Automatically appends current user input to the QR command [public/scripts/extensions/quick-reply/src/QuickReplySet.js:34](). |
| `color` | string | CSS color for the button group [public/scripts/extensions/quick-reply/src/QuickReplySet.js:35](). |

**Sources:** [public/scripts/extensions/quick-reply/src/QuickReplySet.js:9-40](), [public/scripts/extensions/quick-reply/index.js:64-92]()

## Quick Reply Objects

The `QuickReply` class defines individual button behavior and metadata.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `icon` | string | FontAwesome class for the button icon [public/scripts/extensions/quick-reply/src/QuickReply.js:31](). |
| `label` | string | Display label [public/scripts/extensions/quick-reply/src/QuickReply.js:32](). |
| `message` | string | The STscript command or message to execute [public/scripts/extensions/quick-reply/src/QuickReply.js:35](). |
| `automationId` | string | Links the QR to World Info triggers [public/scripts/extensions/quick-reply/src/QuickReply.js:48](). |
| `contextList` | QuickReplyContextLink[] | Defines other QR sets to show in the right-click menu [public/scripts/extensions/quick-reply/src/QuickReply.js:37](). |

**Sources:** [public/scripts/extensions/quick-reply/src/QuickReply.js:20-48]()

### Execution Logic

The `QuickReplySet.executeWithOptions()` method processes the command. If the message starts with `/`, it is passed to the `SlashCommandParser` (via `executeSlashCommandsOnChatInput` or `executeSlashCommandsWithOptions`). Otherwise, it is treated as raw text and processed for macro substitution before being sent [public/scripts/extensions/quick-reply/src/QuickReplySet.js:139-186]().

**Sources:** [public/scripts/extensions/quick-reply/src/QuickReplySet.js:139-186]()

## Auto-Execution System

The `AutoExecuteHandler` listens to `eventSource` and triggers QRs that have specific execution flags enabled.

### Event Triggers

| Trigger | Logic | EventSource Hook |
|---------|-------|------------------|
| **Startup** | `handleStartup()` | `APP_READY` |
| **User Message** | `handleUser()` | `USER_MESSAGE_RENDERED` |
| **AI Message** | `handleAi()` | `CHARACTER_MESSAGE_RENDERED` |
| **Chat Change** | `handleChatChanged()` | `CHAT_CHANGED` |
| **New Chat** | `handleNewChat()` | `CHAT_CREATED` |
| **Group Draft** | `handleGroupMemberDraft()` | `GROUP_MEMBER_DRAFTED` |
| **Pre-Generation** | `handleBeforeGeneration()` | `GENERATION_AFTER_COMMANDS` |

**Sources:** [public/scripts/extensions/quick-reply/src/AutoExecuteHandler.js:4-104]()

### Recursive Execution Prevention

To prevent infinite loops, `QuickReply` objects can set `preventAutoExecute` to true [public/scripts/extensions/quick-reply/src/QuickReply.js:39](). The `AutoExecuteHandler` uses a `preventAutoExecuteStack` to track and block nested auto-executions [public/scripts/extensions/quick-reply/src/AutoExecuteHandler.js:8-36]().

**Sources:** [public/scripts/extensions/quick-reply/src/AutoExecuteHandler.js:8-36]()

## Debugging and Editor

The system includes a robust editor (`qrEditor.html`) with STscript syntax highlighting and a visual debugger.

### Debugger Integration

```mermaid
graph TB
    subgraph EditorUI["QR Editor (qrEditor.html)"]
        TextArea["#qr--modal-message<br/>STscript Input"]
        ExecBtn["#qr--modal-execute<br/>Execute"]
        PauseBtn["#qr--modal-pause<br/>Pause/Step"]
        StopBtn["#qr--modal-stop<br/>Abort"]
    end
    
    subgraph DebugLogic["QuickReply.js Debugging"]
        AbortCtrl["SlashCommandAbortController"]
        DebugCtrl["SlashCommandDebugController"]
        Generator["onDebug() Generator"]
    end
    
    TextArea --> Generator
    ExecBtn --> Generator
    PauseBtn --> DebugCtrl
    StopBtn --> AbortCtrl
    
    Generator --> Closure["SlashCommandClosure.js"]
```

The debugger supports setting breakpoints via `Ctrl+Alt+Click` or `F9` [public/scripts/extensions/quick-reply/html/qrEditor.html:49](). When executing in debug mode, the `QuickReply` object manages a `SlashCommandDebugController` to allow stepping through commands [public/scripts/extensions/quick-reply/src/QuickReply.js:51-82]().

**Sources:** [public/scripts/extensions/quick-reply/src/QuickReply.js:51-82](), [public/scripts/extensions/quick-reply/html/qrEditor.html:130-151]()

## Slash Command Integration

The `SlashCommandHandler` exposes the system to the CLI.

### Registered Commands

- `/qr [number]`: Executes a QR by its global/chat index [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js:78-86]().
- `/qr-set [name]`: Toggles a global set's visibility [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js:94-113]().
- `/qr-set-on [name]`: Enables a global set [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js:114-133]().
- `/qr-set-off [name]`: Disables a global set [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js:134-148]().

Specialized `enumProviders` like `qrSets`, `qrEntries`, and `qrExecutables` provide context-aware autocomplete for these commands [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js:39-74]().

**Sources:** [public/scripts/extensions/quick-reply/src/SlashCommandHandler.js:24-148]()

## UI and Styling

Quick Replies can be rendered in a bar above the chat input or in a popout panel [public/scripts/extensions/quick-reply/style.css:18-66]().

- **Coloring**: Sets use the `--qr--color` CSS variable. `onlyBorderColor` applies this color as a border accent rather than a background [public/scripts/extensions/quick-reply/src/QuickReplySet.js:77-92]().
- **Context Menus**: Right-clicking a button (or clicking the expander) triggers `ContextMenu.js`, which dynamically builds a list of linked QR sets [public/scripts/extensions/quick-reply/src/ui/ctx/ContextMenu.js:1-10]().

**Sources:** [public/scripts/extensions/quick-reply/src/QuickReplySet.js:77-92](), [public/scripts/extensions/quick-reply/style.css:1-150]()

---

# Page: Variables, Macros, and Scripting

# Variables, Macros, and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/extensions-slashcommands.js](public/scripts/extensions-slashcommands.js)
- [public/scripts/extensions/attachments/index.js](public/scripts/extensions/attachments/index.js)
- [public/scripts/macros.js](public/scripts/macros.js)
- [public/scripts/macros/definitions/env-macros.js](public/scripts/macros/definitions/env-macros.js)
- [public/scripts/macros/definitions/state-macros.js](public/scripts/macros/definitions/state-macros.js)
- [public/scripts/macros/definitions/variable-macros.js](public/scripts/macros/definitions/variable-macros.js)
- [public/scripts/macros/engine/MacroEnv.types.js](public/scripts/macros/engine/MacroEnv.types.js)
- [public/scripts/macros/engine/MacroEnvBuilder.js](public/scripts/macros/engine/MacroEnvBuilder.js)
- [public/scripts/macros/engine/MacroFlags.js](public/scripts/macros/engine/MacroFlags.js)
- [public/scripts/macros/engine/MacroLexer.js](public/scripts/macros/engine/MacroLexer.js)
- [public/scripts/macros/engine/MacroParser.js](public/scripts/macros/engine/MacroParser.js)
- [public/scripts/slash-commands/SlashCommandArgument.js](public/scripts/slash-commands/SlashCommandArgument.js)
- [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js](public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js)
- [public/scripts/slash-commands/SlashCommandScope.js](public/scripts/slash-commands/SlashCommandScope.js)
- [public/scripts/variables.js](public/scripts/variables.js)
- [tests/frontend/MacroEnvBuilder.e2e.js](tests/frontend/MacroEnvBuilder.e2e.js)
- [tests/frontend/MacroLexer.e2e.js](tests/frontend/MacroLexer.e2e.js)
- [tests/frontend/MacroParser.e2e.js](tests/frontend/MacroParser.e2e.js)
- [tests/frontend/MacroSlashCommands.e2e.js](tests/frontend/MacroSlashCommands.e2e.js)

</details>



The Variables, Macros, and Scripting system provides the foundation for automation and dynamic content in SillyTavern. Variables store data with different scopes (scoped, local, global), macros perform text substitution using `{{macro}}` syntax, and `SlashCommandClosure` enables complex scripting with control flow, functions, and state management. SillyTavern features a dual-engine approach for macros: a legacy regex-based `MacrosParser` and a modern, high-performance `MacroEngine` with a formal grammar and CST (Concrete Syntax Tree) walker.

---

## Variable Types and Storage Architecture

SillyTavern implements a three-tier variable storage hierarchy with distinct scopes and persistence characteristics.

### Variable Storage Hierarchy

Title: Variable Resolution and Storage Mapping
```mermaid
graph TB
    subgraph "Variable Resolution Chain (variables.js)"
        Lookup["Variable Lookup Request<br/>(resolveVariable)"]
        ScopeCheck{"Exists in<br/>Scope?"}
        LocalCheck{"Exists in<br/>Local?"}
        GlobalCheck{"Exists in<br/>Global?"}
        ReturnVar["Return Variable Value"]
        ReturnLiteral["Return String Literal"]
        
        Lookup --> ScopeCheck
        ScopeCheck -->|Yes| ReturnVar
        ScopeCheck -->|No| LocalCheck
        LocalCheck -->|Yes| ReturnVar
        LocalCheck -->|No| GlobalCheck
        GlobalCheck -->|Yes| ReturnVar
        GlobalCheck -->|No| ReturnLiteral
    end
    
    subgraph "Storage Entities"
        ScopeStorage["SlashCommandScope.js<br/>this.variables: Map"]
        LocalStorage["script.js<br/>chat_metadata.variables"]
        GlobalStorage["extensions.js<br/>extension_settings.variables.global"]
    end
    
    ScopeCheck -.-> ScopeStorage
    LocalCheck -.-> LocalStorage
    GlobalCheck -.-> GlobalStorage
```

**Sources:** [public/scripts/variables.js:218-232](), [public/scripts/slash-commands/SlashCommandScope.js:49-108](), [public/scripts/variables.js:23-27](), [public/scripts/variables.js:84-85]()

### Scoped Variables
Scoped variables exist within a `SlashCommandScope` and are automatically cleaned up when the scope terminates. They are created with the `/let` command and accessed/modified with the `/var` command.

*   **Storage:** `SlashCommandScope.variables` object [public/scripts/slash-commands/SlashCommandScope.js:49-50]().
*   **Lifetime:** Execution scope duration.
*   **Hierarchy:** Parent scope traversal via `scope.parent` [public/scripts/slash-commands/SlashCommandScope.js:98-100]().
*   **Creation:** `/let key=value` [public/scripts/variables.js:841-865]().

### Local Variables
Local variables are chat-scoped and persist to the chat's metadata file. They are stored in `chat_metadata.variables` [public/scripts/variables.js:23-27]().

*   **Persistence:** JSONL chat file.
*   **Slash Commands:** `/setvar`, `/getvar`, `/addvar`, `/incvar`, `/decvar` [public/scripts/variables.js:965-1071]().
*   **Macros:** `{{setvar::}}`, `{{getvar::}}`, `{{incvar::}}`, `{{decvar::}}`, `{{addvar::}}` [public/scripts/macros/definitions/variable-macros.js:11-55]().

### Global Variables
Global variables are application-scoped and persist to the extension settings in `extension_settings.variables.global` [public/scripts/variables.js:84-85]().

*   **Persistence:** `settings.json` via `saveSettingsDebounced()` [public/scripts/variables.js:132]().
*   **Scope:** Application-wide.
*   **Slash Commands:** `/setglobalvar`, `/getglobalvar`, etc. [public/scripts/variables.js:1013-1071]().

---

## Macro System Architecture

SillyTavern uses a formal `MacroEngine` to resolve template strings. The modern engine supports a sophisticated variable shorthand syntax (e.g., `.var` for local, `$var` for global) and complex operators.

### Macro Engine Pipeline

The `MacroEngine` uses a multi-stage pipeline powered by the `chevrotain` library: `MacroLexer` -> `MacroParser` -> `MacroCstWalker`.

Title: Macro Execution Pipeline
```mermaid
graph TD
    Input["Raw Text Input"] --> Pre["Pre-Processors<br/>(MacroEngine.js)"]
    Pre --> Lexer["MacroLexer.js<br/>(tokenize)"]
    Lexer --> Parser["MacroParser.js<br/>(parseDocument)"]
    Parser --> Walker["MacroCstWalker.js<br/>(evaluateDocument)"]
    Walker --> Registry["MacroRegistry.js<br/>(getMacro)"]
    Registry --> Handler["MacroHandler Function"]
    Handler --> Walker
    Walker --> Post["Post-Processors<br/>(MacroEngine.js)"]
    Post --> Output["Resolved Text"]

    subgraph "Registry Definitions"
        Core["definitions/core-macros.js"]
        Env["definitions/env-macros.js"]
        State["definitions/state-macros.js"]
        Variable["definitions/variable-macros.js"]
    end
    Registry -.-> Core
    Registry -.-> Env
    Registry -.-> State
    Registry -.-> Variable
```

**Sources:** [public/scripts/macros/engine/MacroEngine.js:117-159](), [public/scripts/macros/engine/MacroCstWalker.js:81-153](), [public/scripts/macros/engine/MacroLexer.js:28-40](), [public/scripts/macros/engine/MacroParser.js:19-30]()

### MacroRegistry and Definitions
The `MacroRegistry` stores definitions including categories, argument specifications, and handlers.

*   **MacroCategory:** Groups macros into `UTILITY`, `RANDOM`, `NAMES`, `CHARACTER`, `CHAT`, `TIME`, `VARIABLE`, `PROMPTS`, `STATE`, and `MISC` [public/scripts/macros/engine/MacroRegistry.js:19-42]().
*   **MacroValueType:** Defines types for arguments and returns: `STRING`, `INTEGER`, `NUMBER`, `BOOLEAN` [public/scripts/macros/engine/MacroRegistry.js:51-60]().
*   **Dynamic Macros:** The engine supports per-call macros via `env.dynamicMacros`, allowing extensions to inject temporary macros into specific evaluation runs [public/scripts/macros/engine/MacroEngine.js:178-185]().

### Built-in Macros (Core)
The system includes extensive built-in macros registered via `registerCoreMacros()`:

| Macro | Description | Implementation |
|-------|-------------|----------------|
| `{{space}}` | Inserts spaces | [public/scripts/macros/definitions/core-macros.js:32-47]() |
| `{{newline}}` | Inserts `\n` | [public/scripts/macros/definitions/core-macros.js:49-65]() |
| `{{trim}}` | Trims whitespace (Scoped or Non-scoped) | [public/scripts/macros/definitions/core-macros.js:77-94]() |
| `{{if}}` | Conditional logic with `{{else}}` support | [public/scripts/macros/definitions/core-macros.js:134-165]() |
| `{{pick}}` | Deterministic random selection | [public/scripts/macros/definitions/core-macros.js:167-190]() |

### Scoped Macros
The engine supports scoped macros using `{{macro}}content{{/macro}}` syntax. The `MacroCstWalker` finds opening/closing pairs and evaluates them as a single unit, passing the inner content to the handler [public/scripts/macros/engine/MacroCstWalker.js:113-145]().

**Sources:** [public/scripts/macros/engine/MacroCstWalker.js:111-153](), [public/scripts/macros/definitions/core-macros.js:134-146]()

---

## Variable Operations and Scripting

### Variable Operations
Variables support indexing into JSON structures and type conversion during assignment.

*   **Indexing:** Both `getLocalVariable` and `setLocalVariable` support an `args.index` parameter to access array elements or object keys via `JSON.parse` [public/scripts/variables.js:28-43](), [public/scripts/variables.js:57-75]().
*   **Type Conversion:** The `convertValueType(value, as)` utility ensures data integrity for `number`, `boolean`, `string`, `array`, and `object` types [public/scripts/variables.js:65-71]().

### Mathematical Operations
The system provides arithmetic slash commands that parse numeric series from strings or variables.

*   **Commands:** `/add`, `/mul`, `/sub`, `/div`, `/mod`, `/pow`, `/sqrt`, `/log`, `/sin`, `/cos`, `/abs`, `/round` [public/scripts/variables.js:696-762]().
*   **Series Parsing:** `parseNumericSeries(input)` resolves variable names and converts space-separated strings or JSON arrays into numbers [public/scripts/variables.js:638-669]().

### Control Flow Commands
*   **`/if`**: Executes closures based on boolean comparisons using `evalBoolean()` [public/scripts/variables.js:407-434]().
*   **`/while`**: Repeats a closure as long as a condition is met, with a safety `MAX_LOOPS` of 100 [public/scripts/variables.js:322-360]().
*   **`/times`**: Executes a closure a fixed number of times, providing `{{timesIndex}}` to the inner scope [public/scripts/variables.js:368-400]().

---

## SlashCommandClosure

A `SlashCommandClosure` represents a block of executable commands. It is used for complex scripting, loops, and conditional branches.

### Closure Lifecycle

Title: Closure Execution Flow
```mermaid
graph LR
    subgraph "Closure Execution (slash-commands.js)"
        SCC["SlashCommandClosure.js"]
        SCR["SlashCommandClosureResult.js"]
        SCP["SlashCommandParser.js"]
    end
    
    SCP -- "parse(text)" --> SCC
    SCC -- "execute(scope)" --> SCR
    SCR -- "pipe" --> NextCommand["Next Command in Chain"]
```

**Sources:** [public/scripts/slash-commands/SlashCommandClosure.js:1-50](), [public/scripts/slash-commands/SlashCommandClosureResult.js:1-10]()

### Key Scripting Commands
*   **`/run`**: Executes a closure passed as an argument or from the pipe [public/scripts/variables.js:897-900]().
*   **`/return`**: Aborts closure execution via `SlashCommandReturnHelper` and returns a value to the pipe [public/scripts/variables.js:1073-1082]().
*   **`/closure-serialize` / `/closure-deserialize`**: Converts closures to/from strings for storage or dynamic generation [public/scripts/variables.js:902-919]().

---

## Variable and Macro Autocomplete

SillyTavern provides a rich autocomplete experience for variables and macros using `EnhancedMacroAutoCompleteOption` and `commonEnumProviders`.

*   **Macro Autocomplete:** Uses `MacroRegistry` to provide signature hints, descriptions, and source indicators (Core vs Extension) via `EnhancedMacroAutoCompleteOption` [public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js:67-123]().
*   **Variable Autocomplete:** The `commonEnumProviders.variables(...type)` function dynamically generates lists of available scope, local, and global variables for slash command arguments [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:153-161]().
*   **Enum Icons:** Standardized icons are used across the UI for variables (`𝑥`), closures (`𝑓`), and macros (`{{`) [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:17-44]().

**Sources:** [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:145-188](), [public/scripts/slash-commands/SlashCommandCommonEnumsProvider.js:17-121](), [public/scripts/autocomplete/EnhancedMacroAutoCompleteOption.js:1-123]()

---

# Page: Extension Framework

# Extension Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/extensions-panel.css](public/css/extensions-panel.css)
- [public/scripts/extensions.js](public/scripts/extensions.js)
- [public/scripts/extensions/assets/index.js](public/scripts/extensions/assets/index.js)
- [public/scripts/extensions/assets/installation.html](public/scripts/extensions/assets/installation.html)
- [public/scripts/extensions/assets/style.css](public/scripts/extensions/assets/style.css)
- [public/scripts/extensions/assets/window.html](public/scripts/extensions/assets/window.html)
- [public/scripts/st-context.js](public/scripts/st-context.js)
- [public/scripts/templates/thirdPartyExtensionWarning.html](public/scripts/templates/thirdPartyExtensionWarning.html)
- [src/endpoints/extensions.js](src/endpoints/extensions.js)
- [tests/extensions-discover.test.js](tests/extensions-discover.test.js)

</details>



## Purpose and Scope

The Extension Framework provides a modular architecture for adding functionality to SillyTavern without modifying core code. Extensions can access core APIs, inject prompts into generation requests, register slash commands, subscribe to application events, and maintain their own settings. This document covers the framework architecture, integration points, and built-in extensions.

For information about specific built-in extensions, see:
- Image generation: [Image Generation Extensions](#8.2)
- Character expressions: [Character Expressions System](#8.3)
- Visual Novel mode: [Visual Novel Mode](#8.4)
- Image captioning: [Image Captioning and Multimodal AI](#8.5)
- Text-to-Speech: [Text-to-Speech Extensions](#8.6)
- Regex and Translation: [Regex and Translation Extensions](#8.7)

For extension development details, see [Extension Development Guide](#10.2).

---

## System Architecture

The extension framework sits between the core application and external functionality, providing a well-defined API surface via `getContext()` to integrate cleanly with SillyTavern's features.

### Extension System Overview
```mermaid
graph TB
    subgraph Core["Core Application (script.js)"]
        AppInit["Application Initialization<br/>firstLoadInit()"]
        EventSrc["Event System<br/>eventSource"]
        PromptMgr["Prompt Assembly<br/>setupChatCompletionPromptManager()"]
        SlashParser["Slash Command Parser<br/>SlashCommandParser"]
        ToolMgr["Tool Manager<br/>ToolManager"]
    end
    
    subgraph ExtFramework["Extension Framework (extensions.js)"]
        ExtInit["initExtensions()"]
        ExtSettings["extension_settings<br/>{memory: {...}, expressions: {...}}"]
        GetContext["getContext() API"]
        ExtPrompt["setExtensionPrompt()"]
        ModuleWorker["ModuleWorkerWrapper (SimpleMutex)"]
    end
    
    subgraph BuiltInExt["Built-in Extensions"]
        Expressions["expressions/<br/>Character sprites & classification"]
        Memory["memory/<br/>Chat summarization"]
        SD["stable-diffusion/<br/>Image generation"]
        QR["quick-reply/<br/>Command automation"]
        Vectors["vectors/<br/>RAG & embeddings"]
    end
    
    subgraph ThirdPartyExt["Third-Party Extensions"]
        Custom["Custom extensions in<br/>public/scripts/extensions/third-party/"]
    end
    
    AppInit -->|"initExtensions()"| ExtInit
    ExtInit -->|Load settings| ExtSettings
    ExtInit -->|Initialize each| BuiltInExt
    ExtInit -->|Initialize each| ThirdPartyExt
    
    BuiltInExt -->|"getContext()"| GetContext
    ThirdPartyExt -->|"getContext()"| GetContext
    
    GetContext -->|Access| EventSrc
    GetContext -->|Access| SlashParser
    GetContext -->|Access| ToolMgr
    
    BuiltInExt -->|"eventSource.on()"| EventSrc
    BuiltInExt -->|"setExtensionPrompt()"| ExtPrompt
    BuiltInExt -->|"SlashCommandParser.addCommand()"| SlashParser
    
    ExtPrompt -->|Inject into| PromptMgr
```
**Sources:** [public/scripts/extensions.js:7](), [public/scripts/extensions.js:15-18](), [public/scripts/extensions.js:141-226](), [public/scripts/st-context.js:114-188]()

---

## Extension Lifecycle and Initialization

Extensions are initialized during application startup. The process involves importing modules, registering integration points, and setting up UI elements. The system maintains a list of `extensionNames` and `extensionTypes` to manage the lifecycle of both official and community-contributed modules.

### Initialization Sequence
```mermaid
sequenceDiagram
    participant App as Application Bootstrap<br/>(firstLoadInit)
    participant ExtFW as Extension Framework<br/>(extensions.js)
    participant ExtMod as Extension Module<br/>(e.g., caption/index.js)
    participant EventSys as Event System<br/>(eventSource)
    participant Settings as Extension Settings<br/>(extension_settings)
    
    App->>ExtFW: initExtensions()
    ExtFW->>Settings: Load extension_settings
    ExtFW->>ExtMod: Dynamic Import module
    ExtMod->>ExtMod: Execute module logic
    ExtMod->>ExtFW: getContext() to access APIs
    ExtMod->>Settings: Read extension settings
    ExtMod->>ExtFW: Register Slash Commands
    ExtMod->>EventSys: eventSource.on(event_types.X, handler)
    ExtFW-->>App: All extensions loaded
    App->>EventSys: emit(APP_READY)
```
**Sources:** [public/scripts/extensions.js:21-28](), [public/scripts/extensions.js:141-226](), [public/scripts/st-context.js:114-138]()

---

## Core Extension APIs

### The getContext() API
The `getContext()` function is the primary bridge between extensions and the SillyTavern core. It provides access to the current state and utility functions.

| Property | Source | Description |
|----------|--------|-------------|
| `chat` | [public/scripts/st-context.js:117]() | Array of current chat messages |
| `characters` | [public/scripts/st-context.js:118]() | Object containing all loaded characters |
| `eventSource` | [public/scripts/st-context.js:137]() | Pub/Sub system for app events |
| `saveSettingsDebounced` | [public/scripts/st-context.js:131]() | Persists global and extension settings |
| `SlashCommandParser` | [public/scripts/st-context.js:164]() | Core parser for registering new commands |
| `ToolManager` | [public/scripts/st-context.js:186]() | Interface for registering LLM function tools |

**Sources:** [public/scripts/st-context.js:114-188](), [public/scripts/extensions.js:7]()

### UI and Template Rendering
Extensions can inject UI into the settings panel or chat interface using the rendering API.
* `renderExtensionTemplateAsync(extensionName, templateId, ...)`: Renders an HTML template from the extension's folder with localization and sanitation [public/scripts/extensions.js:137-139]().
* `extension_settings`: A centralized object for all extension-specific persistence [public/scripts/extensions.js:141-226]().

---

## Built-in Extensions Overview

SillyTavern includes several core extensions that utilize the framework:

### Asset Marketplace and Installation
**Location:** `public/scripts/extensions/assets/`
The Asset Marketplace provides a user interface for discovering and installing extensions and other assets like characters, ambient sounds, or background music [public/scripts/extensions/assets/index.js:55-61](). It fetches asset lists from a configurable JSON URL, defaulting to `https://raw.githubusercontent.com/SillyTavern/SillyTavern-Content/main/index.json` [public/scripts/extensions/assets/index.js:19]().

*   **Installation:** Uses the server-side `/install` endpoint to clone Git repositories [src/endpoints/extensions.js:92-156]().
*   **Validation:** The `isOfficialExtension` function checks if an extension's URL matches the official SillyTavern GitHub organization pattern [public/scripts/extensions.js:69-75]().
*   **Security:** Displays a warning when users attempt to install non-official third-party repositories [public/scripts/templates/thirdPartyExtensionWarning.html:1-18]().
*   **Management:** Handles updates via the `/update` endpoint [src/endpoints/extensions.js:169-182]() and deletions via the `/delete` endpoint [src/endpoints/extensions.js:203-214]().
*   **Global Support:** Admin users can install extensions to the global directory (`public/scripts/extensions/`) while standard users are restricted to their own user-specific directories [src/endpoints/extensions.js:96-121]().

For more details, see [Extension Architecture and APIs](#8.1).

### Image Captioning and Multimodal AI
**Location:** `public/scripts/extensions/caption/`
This extension enables the AI to "see" images sent in chat by generating text descriptions.
*   **Refine Mode:** Allows for refining generated captions before they are finalized [public/scripts/extensions.js:154-156]().
*   **Multimodal Routing:** Supports various providers including OpenAI, Anthropic, Google, and local backends (Ollama, llama.cpp) via `getMultimodalCaption` [public/scripts/extensions/shared.js:16-159]().
*   **Compression:** Automatically resizes large images to fit provider limits (e.g., 2MB for OpenRouter) [public/scripts/extensions/shared.js:33-41]().

For more details, see [Image Captioning and Multimodal AI](#8.5).

### Character Expressions System
**Location:** `public/scripts/extensions/expressions/`
This system manages character sprites and classifies emotions using various APIs.
*   **Settings:** Supports custom expression lists, translation, and LLM-based classification prompts [public/scripts/extensions.js:157-171]().
*   **Overrides:** Allows users to define expression overrides for specific character/expression combinations [public/scripts/extensions.js:147]().

For more details, see [Character Expressions System](#8.3).

---

## Extension Data Persistence

Extensions store their configuration within the global `extension_settings` object.

| Extension Key | Data Type | Usage |
|---------------|-----------|-------|
| `caption` | Object | Stores multimodal API choices and refine mode state [public/scripts/extensions.js:154-156](). |
| `expressions` | Object | Manages sprite classification settings and LLM prompts [public/scripts/extensions.js:157-171](). |
| `regex` | Array | Stores user-defined regex scripts for message manipulation [public/scripts/extensions.js:179](). |
| `variables` | Object | Stores global variables used in STscript [public/scripts/extensions.js:205-207](). |
| `gallery` | Object | Manages character folder organization and sorting [public/scripts/extensions.js:220-225](). |
| `connectionManager` | Object | Manages connection profiles for external APIs [public/scripts/extensions.js:172-176](). |

**Sources:** [public/scripts/extensions.js:141-226](), [public/scripts/st-context.js:71-83]()

---

# Page: Extension Architecture and APIs

# Extension Architecture and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.d.ts](index.d.ts)
- [plugins.js](plugins.js)
- [public/css/extensions-panel.css](public/css/extensions-panel.css)
- [public/scripts/extensions.js](public/scripts/extensions.js)
- [public/scripts/extensions/assets/index.js](public/scripts/extensions/assets/index.js)
- [public/scripts/extensions/assets/installation.html](public/scripts/extensions/assets/installation.html)
- [public/scripts/extensions/assets/manifest.json](public/scripts/extensions/assets/manifest.json)
- [public/scripts/extensions/assets/style.css](public/scripts/extensions/assets/style.css)
- [public/scripts/extensions/assets/window.html](public/scripts/extensions/assets/window.html)
- [public/scripts/extensions/caption/manifest.json](public/scripts/extensions/caption/manifest.json)
- [public/scripts/extensions/connection-manager/edit.html](public/scripts/extensions/connection-manager/edit.html)
- [public/scripts/extensions/connection-manager/index.js](public/scripts/extensions/connection-manager/index.js)
- [public/scripts/extensions/connection-manager/manifest.json](public/scripts/extensions/connection-manager/manifest.json)
- [public/scripts/extensions/connection-manager/profile.html](public/scripts/extensions/connection-manager/profile.html)
- [public/scripts/extensions/connection-manager/settings.html](public/scripts/extensions/connection-manager/settings.html)
- [public/scripts/extensions/connection-manager/style.css](public/scripts/extensions/connection-manager/style.css)
- [public/scripts/extensions/connection-manager/view.html](public/scripts/extensions/connection-manager/view.html)
- [public/scripts/st-context.js](public/scripts/st-context.js)
- [public/scripts/templates/thirdPartyExtensionWarning.html](public/scripts/templates/thirdPartyExtensionWarning.html)
- [src/endpoints/extensions.js](src/endpoints/extensions.js)
- [src/git/client.js](src/git/client.js)
- [src/plugin-loader.js](src/plugin-loader.js)
- [src/server-events.js](src/server-events.js)
- [tests/extensions-discover.test.js](tests/extensions-discover.test.js)

</details>



## Purpose and Scope

This document details the extension framework architecture in SillyTavern, including the module registration system, `getContext()` API, event hooks, and integration mechanisms. Extensions are modular components that enhance core functionality. The system supports both client-side extensions (scripts) and server-side plugins.

For information about specific built-in extensions, see [Image Generation Extensions](8.2), [Character Expressions System](8.3), [Visual Novel Mode](8.4), and [Image Captioning and Multimodal AI](8.5).

---

## Extension Framework Overview

SillyTavern's extension system is split between a client-side framework managed by `extensions.js` and a server-side plugin loader.

### Client-Side Architecture

The client-side framework manages the lifecycle of extensions, their settings, and provides the bridge to core system state.

Title: Client-Side Extension Framework Architecture
```mermaid
graph TB
    subgraph ExtensionCore["Extension Framework Core (Client)"]
        ExtInit["initExtensions()<br/>public/scripts/extensions.js"]
        ExtSettings["extension_settings<br/>public/scripts/extensions.js"]
        ExtManifest["manifest.json<br/>Extension Metadata"]
        ExtLoader["Module Loader<br/>Dynamic Import System"]
    end
    
    subgraph ContextAPI["Context API"]
        GetContext["getContext()<br/>public/scripts/st-context.js"]
        ContextObj["Context Object<br/>Core API Surface"]
        
        ContextObj --> Characters["characters array"]
        ContextObj --> Chat["chat array"]
        ContextObj --> Groups["groups array"]
        ContextObj --> Settings["settings object"]
        ContextObj --> EventSrc["eventSource"]
    end
    
    subgraph EventSystem["Event System"]
        EventSource["eventSource<br/>public/scripts/script.js"]
        EventTypes["event_types enum"]
        
        EventTypes --> AppInit["APP_INITIALIZED"]
        EventTypes --> ChatChanged["CHAT_CHANGED"]
        EventTypes --> GenStarted["GENERATION_STARTED"]
    end
    
    subgraph IntegrationPoints["Integration Points"]
        ExtPrompts["Extension Prompts<br/>extension_prompts object"]
        SlashCmds["Slash Command<br/>public/scripts/slash-commands/SlashCommandParser.js"]
        ToolCalling["Tool Calling API<br/>ToolManager"]
    end
    
    ExtInit --> ExtLoader
    ExtLoader --> ExtManifest
    ExtLoader --> GetContext
    GetContext --> ContextObj
    
    ContextObj --> EventSource
    ContextObj --> IntegrationPoints
    
    ExtSettings --> ExtInit
```

**Sources**: [public/scripts/extensions.js:20-58](), [public/scripts/extensions.js:141-226](), [public/scripts/st-context.js:114-200]()

### Server-Side Plugin Architecture

SillyTavern also supports server-side plugins, which are Node.js modules that can extend the server's functionality, such as adding new API routes or integrating with external services. These plugins are loaded by `src/plugin-loader.js`.

Title: Server-Side Plugin Architecture
```mermaid
graph TD
    subgraph Server["SillyTavern Server"]
        App["Express App"]
        PluginLoader["loadPlugins()<br/>src/plugin-loader.js"]
    end

    subgraph PluginDirectory["plugins/"]
        PluginA["Plugin A/"]
        PluginB["Plugin B/"]
    end

    PluginA --> PluginAManifest["package.json (optional)"]
    PluginA --> PluginAEntry["index.js / index.cjs / index.mjs"]
    PluginB --> PluginBManifest["package.json (optional)"]
    PluginB --> PluginBEntry["index.js / index.cjs / index.mjs"]

    PluginLoader --> PluginDirectory
    PluginLoader -->|Reads| PluginAManifest
    PluginLoader -->|Imports| PluginAEntry
    PluginLoader -->|Reads| PluginBManifest
    PluginLoader -->|Imports| PluginBEntry

    PluginAEntry -->|Registers routes/middleware| App
    PluginBEntry -->|Registers routes/middleware| App

    style PluginDirectory fill:#f9f,stroke:#333,stroke-width:2px
```

**Implementation Details**:
- **`loadPlugins(app, pluginsPath)`**: This function in `src/plugin-loader.js` is responsible for discovering and loading plugins from the specified `pluginsPath`. [src/plugin-loader.js:40-40]()
- **Plugin Discovery**: It iterates through directories and files within the `pluginsPath`. If a directory contains a `package.json` with a `main` field, it attempts to load that file. Otherwise, it looks for `index.js`, `index.cjs`, or `index.mjs`. [src/plugin-loader.js:67-77](), [src/plugin-loader.js:100-118]()
- **Module Loading**: Plugins are loaded using dynamic `import()` for ES Modules (`.mjs`) or CommonJS (`.js`, `.cjs`). [src/plugin-loader.js:153-153]()
- **`initPlugin(app, plugin, exitHooks)`**: After loading, the `initPlugin` function is called. Plugins are expected to export an `info` object with `id`, `name`, and `description` fields, and optionally an `init` function and an `exit` function. The `init` function receives the Express `app` instance, allowing plugins to register routes, middleware, or other server-side logic. [src/plugin-loader.js:179-188]()
- **Auto-Update**: The `updatePlugins` function (also used by `plugins.js` CLI tool) checks for and pulls updates for Git-managed plugins. [src/plugin-loader.js:62-62](), [plugins.js:41-83]()

**Sources**: [src/plugin-loader.js:1-10](), [src/plugin-loader.js:40-89](), [src/plugin-loader.js:121-139](), [src/plugin-loader.js:150-160](), [src/plugin-loader.js:179-188](), [plugins.js:41-83]()

---

## Extension Lifecycle

### Client-Side Loading and Registration

Extensions are initialized during application startup. Each extension resides in its own directory within `public/scripts/extensions/` and must provide a `manifest.json`. The `extensionNames` array tracks available extensions, while `activeExtensions` maintains the set of currently enabled modules.

**Extension Manifest Structure**:
The manifest defines how the extension is loaded and displayed.

| Field | Type | Description |
|-------|------|-------------|
| `display_name` | string | Human-readable extension name. |
| `loading_order` | number | Priority for initialization (lower numbers load first). |
| `js` | string | Entry point JavaScript file path relative to extension folder. |
| `css` | string | Optional CSS file path to be injected into the DOM. |
| `author` | string | Extension author name. |
| `version` | string | Extension version number. |

**Sources**: [public/scripts/extensions.js:21-40](), [public/scripts/extensions.js:49-57](), [src/endpoints/extensions.js:24-34]()

---

## The Context API (`getContext`)

The `getContext()` function is the primary interface for extensions to interact with SillyTavern's core state and functions. It is exported from `public/scripts/st-context.js` and re-exported by `public/scripts/extensions.js`.

### Key Context Properties

| Property | Code Reference | Description |
|----------|----------------|-------------|
| `characters` | [public/scripts/st-context.js:118]() | Array of all character objects currently loaded. |
| `characterId` | [public/scripts/st-context.js:122]() | The index (chid) of the currently active character. |
| `groupId` | [public/scripts/st-context.js:123]() | The ID of the currently active group chat (if any). |
| `chat` | [public/scripts/st-context.js:117]() | Array of message objects for the current conversation. |
| `saveMetadata()` | [public/scripts/st-context.js:157]() | Persists extension-specific metadata for characters/groups. |
| `tokenizers` | [public/scripts/st-context.js:146]() | Access to tokenization methods like `getTokenCountAsync`. |
| `SlashCommandParser` | [public/scripts/st-context.js:164]() | Access to the parser for registering new slash commands. |
| `ToolManager` | [public/scripts/st-context.js:186]() | Interface for registering function tools for LLM invocation. |

**Sources**: [public/scripts/st-context.js:114-200](), [public/scripts/extensions.js:7-18]()

---

## Event System Integration

Extensions use the global `eventSource` to react to application state changes. Subscription to these events allows extensions to remain decoupled from the core logic while responding to user actions or AI responses.

### Common Event Types
Events are defined in `event_types` and used for cross-module communication.

| Event Type | Trigger |
|------------|---------|
| `CHAT_CHANGED` | Fired when the user switches to a different chat. |
| `MESSAGE_RECEIVED` | Fired when a new message is added to the chat array. |
| `GENERATION_STARTED` | Fired before a request is sent to the AI provider. |
| `SETTINGS_UPDATED` | Fired when global settings are modified and saved. |

**Sources**: [public/scripts/extensions.js:3-3](), [public/scripts/extensions/connection-manager/index.js:3-3](), [public/scripts/extensions/assets/index.js:7-7](), [public/scripts/st-context.js:137-138]()

---

## Asset Marketplace and Installation

SillyTavern includes an Asset Marketplace (managed by `public/scripts/extensions/assets/index.js`) that allows users to install extensions and assets from remote Git repositories. It uses a centralized JSON index to discover content.

### Installation Flow

Title: Asset Installation Data Flow
```mermaid
graph LR
    subgraph Client["Browser UI (public/scripts/extensions/assets/index.js)"]
        UI["Asset Marketplace UI"]
        DL["installAsset()"]
    end
    
    subgraph Server["SillyTavern Server (src/endpoints/extensions.js)"]
        Route["router.post('/install')"]
        Git["createGitClient()"]
        Manifest["getManifest()"]
    end
    
    DL --> UI
    UI -->|POST /api/extensions/install| Route
    Route -->|git clone| Git
    Git -->|Cloned Repo| Manifest
    Manifest -->|Metadata| Route
    Route -->|JSON Response| UI
```

**Implementation Details**:
- **Remote List**: Fetches available assets from `ASSETS_JSON_URL` (defaulting to `https://raw.githubusercontent.com/SillyTavern/SillyTavern-Content/main/index.json`). [public/scripts/extensions/assets/index.js:19-25]()
- **Server Endpoint**: `src/endpoints/extensions.js` handles cloning repositories using `simple-git` via the `createGitClient` utility. [src/endpoints/extensions.js:110-138]()
- **Sanitization**: Folder names are sanitized using the `sanitize` (from `sanitize-filename`) library to prevent directory traversal. [src/endpoints/extensions.js:122-127]()
- **Update Logic**: `checkIfRepoIsUpToDate` uses `git fetch` and `git log` to determine if a local extension is behind its origin. [src/endpoints/extensions.js:41-64]()

**Sources**: [public/scripts/extensions/assets/index.js:19-25](), [src/endpoints/extensions.js:41-64](), [src/endpoints/extensions.js:92-156]()

---

## Integration Case Study: Connection Manager

The Connection Manager (`public/scripts/extensions/connection-manager/index.js`) demonstrates advanced extension capabilities, including slash command registration and complex UI state management.

### Key Components
1. **Slash Commands**: Uses the `SlashCommand` class to register logic for profile switching and configuration. [public/scripts/extensions/connection-manager/index.js:6-13]()
2. **Templates**: Uses `renderExtensionTemplateAsync` to load HTML components for its settings UI and profile creation dialogs. [public/scripts/extensions/connection-manager/index.js:4-4]()
3. **Settings**: Manages a complex `profiles` array within `extension_settings.connectionManager`. [public/scripts/extensions/connection-manager/index.js:27-30]()
4. **Command Arrays**: Defines `CC_COMMANDS` and `TC_COMMANDS` to map UI settings to internal slash command equivalents for Chat Completion and Text Completion respectively. [public/scripts/extensions/connection-manager/index.js:38-70]()

**Sources**: [public/scripts/extensions/connection-manager/index.js:38-70](), [public/scripts/extensions/connection-manager/index.js:160-182]()

---

## Extension Settings Persistence

Extension settings are centralized in the `extension_settings` object. This object acts as the single source of truth for extension configurations and is persisted to the server.

```javascript
export const extension_settings = {
    apiUrl: defaultUrl,
    apiKey: '',
    autoConnect: false,
    disabledExtensions: [],
    // ... extension-specific namespaces
    caption: { ... },
    expressions: { ... },
    sd: { ... },
    variables: { global: {} },
};
```

**Saving Mechanisms**:
- **`saveSettingsDebounced()`**: Standard way to persist settings without flooding the server with multiple requests during rapid UI changes. [public/scripts/extensions.js:3-3]()
- **`saveMetadataDebounced()`**: Specifically for saving metadata associated with the current character or group. It includes logic to prevent saving if the context (character or group) has changed during the debounce period. [public/scripts/extensions.js:89-113]()

**Sources**: [public/scripts/extensions.js:89-113](), [public/scripts/extensions.js:141-226]()

---

## Template Rendering API

Extensions can render HTML templates located within their own directories. The system enforces sanitization via `DOMPurify` and provides localization support through the `i18n` system.

- **`renderExtensionTemplateAsync(extensionName, templateId, templateData)`**: Asynchronously loads `public/scripts/extensions/${extensionName}/${templateId}.html`, processes it through the template engine, and returns a sanitized HTML string. [public/scripts/extensions.js:137-139]()

**Sources**: [public/scripts/extensions.js:5-6](), [public/scripts/extensions.js:137-139]()

---

# Page: Image Generation Extensions

# Image Generation Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [default/content/Default_Comfy_Workflow.json](default/content/Default_Comfy_Workflow.json)
- [public/scripts/extensions/caption/style.css](public/scripts/extensions/caption/style.css)
- [public/scripts/extensions/gallery/index.js](public/scripts/extensions/gallery/index.js)
- [public/scripts/extensions/gallery/manifest.json](public/scripts/extensions/gallery/manifest.json)
- [public/scripts/extensions/gallery/style.css](public/scripts/extensions/gallery/style.css)
- [public/scripts/extensions/stable-diffusion/comfyWorkflowEditor.html](public/scripts/extensions/stable-diffusion/comfyWorkflowEditor.html)
- [public/scripts/extensions/stable-diffusion/index.js](public/scripts/extensions/stable-diffusion/index.js)
- [public/scripts/extensions/stable-diffusion/settings.html](public/scripts/extensions/stable-diffusion/settings.html)
- [public/scripts/extensions/stable-diffusion/style.css](public/scripts/extensions/stable-diffusion/style.css)
- [public/scripts/extensions/token-counter/index.js](public/scripts/extensions/token-counter/index.js)
- [public/scripts/extensions/token-counter/style.css](public/scripts/extensions/token-counter/style.css)
- [public/scripts/extensions/translate/style.css](public/scripts/extensions/translate/style.css)
- [public/scripts/extensions/tts/alltalk.js](public/scripts/extensions/tts/alltalk.js)
- [public/scripts/extensions/tts/style.css](public/scripts/extensions/tts/style.css)
- [src/endpoints/images.js](src/endpoints/images.js)
- [src/endpoints/stable-diffusion.js](src/endpoints/stable-diffusion.js)

</details>



## Purpose and Scope

This page documents the Image Generation extension system, which integrates 20+ image generation providers (Stable Diffusion, DALL-E, Flux, and others) into SillyTavern. The extension provides multiple generation modes, trigger mechanisms, and a unified abstraction layer for diverse image generation APIs.

For general extension framework documentation, see [Extension Architecture and APIs](). For character sprite systems, see [Character Expressions System](). For vision/multimodal capabilities, see [Image Captioning and Multimodal AI]().

## Overview

The Image Generation extension (`sd`) is implemented as a client-side module [public/scripts/extensions/stable-diffusion/index.js:69-70]() with corresponding server-side API endpoints [src/endpoints/stable-diffusion.js:29](). It abstracts 20+ different image generation providers behind a unified interface, allowing users to generate images through multiple trigger mechanisms with context-aware prompt assembly.

### System Architecture Diagram

```mermaid
graph TB
    subgraph Client["Client-Side Extension (public/scripts/extensions/stable-diffusion/index.js)"]
        SDIndex["MODULE_NAME = 'sd'"]
        SettingsUI["settings.html<br/>(UI Configuration)"]
        TriggerSys["Trigger System<br/>(messageTrigger)"]
        PromptAssembly["Prompt Assembly<br/>(promptTemplates)"]
        ProviderConfig["Provider Configuration<br/>(sources)"]
        EventSource["eventSource"]
        AppendMedia["appendMediaToMessage()"]
    end
    
    subgraph Server["Server-Side API (src/endpoints/stable-diffusion.js)"]
        MainRouter["router<br/>(/api/sd/*)"]
        SD_Ping["/ping"]
        SD_Models["/models"]
        SD_Samplers["/samplers"]
        SD_Upscalers["/upscalers"]
        SD_VAEs["/vaes"]
        SD_Schedulers["/schedulers"]
        ComfyWfUtil["getComfyWorkflows()"]
    end
    
    subgraph External["External Services"]
        A1111["AUTOMATIC1111<br/>SD.Next<br/>DrawThings"]
        ComfyUI["ComfyUI<br/>Standard/RunPod"]
        CloudAPIs["OpenAI<br/>NovelAI<br/>Stability AI<br/>TogetherAI<br/>etc."]
    end
    
    SDIndex -- "Configures" --> SettingsUI
    SDIndex -- "Handles" --> TriggerSys
    TriggerSys -- "Generates" --> PromptAssembly
    SDIndex -- "Uses" --> ProviderConfig
    SDIndex -- "Emits/Listens" --> EventSource
    SDIndex -- "Displays" --> AppendMedia
    
    SDIndex -- "API Calls" --> MainRouter
    MainRouter -- "Checks connectivity" --> SD_Ping
    MainRouter -- "Retrieves models" --> SD_Models
    MainRouter -- "Retrieves samplers" --> SD_Samplers
    MainRouter -- "Retrieves upscalers" --> SD_Upscalers
    MainRouter -- "Retrieves VAEs" --> SD_VAEs
    MainRouter -- "Retrieves schedulers" --> SD_Schedulers
    MainRouter -- "Manages workflows" --> ComfyWfUtil
    
    SD_Ping -- "Connects to" --> A1111
    ComfyWfUtil -- "Interacts with" --> ComfyUI
    SD_Models -- "Queries" --> CloudAPIs
    SD_Samplers -- "Queries" --> CloudAPIs
    SD_Upscalers -- "Queries" --> A1111
    SD_VAEs -- "Queries" --> A1111
    SD_Schedulers -- "Queries" --> A1111
```

**Sources:** [public/scripts/extensions/stable-diffusion/index.js:69-70](), [public/scripts/extensions/stable-diffusion/index.js:73-98](), [public/scripts/extensions/stable-diffusion/index.js:162-172](), [public/scripts/extensions/stable-diffusion/index.js:174-183](), [public/scripts/extensions/stable-diffusion/index.js:4-19](), [src/endpoints/stable-diffusion.js:29](), [src/endpoints/stable-diffusion.js:31-52](), [src/endpoints/stable-diffusion.js:54-106](), [src/endpoints/stable-diffusion.js:108-138](), [src/endpoints/stable-diffusion.js:140-164](), [src/endpoints/stable-diffusion.js:166-190](), [src/endpoints/stable-diffusion.js:192-216](), [src/endpoints/stable-diffusion.js:17-27]()

## Supported Providers

The extension supports 20+ image generation providers through a unified abstraction layer. Each provider is identified by a source constant in the `sources` object [public/scripts/extensions/stable-diffusion/index.js:73-98]().

| Provider | Source ID | Type | Configuration |
|----------|-----------|------|---------------|
| AUTOMATIC1111 | `auto` | Local/Remote | URL + Auth [public/scripts/extensions/stable-diffusion/settings.html:70-84]() |
| SD.Next (vladmandic) | `vlad` | Local/Remote | URL + Auth [public/scripts/extensions/stable-diffusion/index.js:79]() |
| stable-diffusion.cpp | `sdcpp` | Local | URL [public/scripts/extensions/stable-diffusion/settings.html:85-96]() |
| ComfyUI | `comfy` | Local/Remote/Serverless | URL + Workflow [public/scripts/extensions/stable-diffusion/index.js:82]() |
| DrawThings | `drawthings` | Local | URL + Auth [public/scripts/extensions/stable-diffusion/index.js:84]() |
| NovelAI | `novel` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:78]() |
| OpenAI (DALL-E) | `openai` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:80]() |
| Stability AI | `stability` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:86]() |
| AI Horde | `horde` | Distributed | API Key [public/scripts/extensions/stable-diffusion/index.js:75]() |
| TogetherAI | `togetherai` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:83]() |
| Pollinations | `pollinations` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:85]() |
| HuggingFace | `huggingface` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:87]() |
| BFL (Black Forest Labs) | `bfl` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:91]() |
| FAL.AI | `falai` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:92]() |
| Chutes | `chutes` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:88]() |
| Electron Hub | `electronhub` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:89]() |
| NanoGPT | `nanogpt` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:90]() |
| xAI (Grok) | `xai` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:93]() |
| Google AI | `google` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:94]() |
| Z.AI | `zai` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:95]() |
| AI/ML API | `aimlapi` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:81]() |
| OpenRouter | `openrouter` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:96]() |
| Cloudflare Workers AI | `workersai` | Cloud API | API Key [public/scripts/extensions/stable-diffusion/index.js:97]() |

**Sources:** [public/scripts/extensions/stable-diffusion/index.js:73-98](), [public/scripts/extensions/stable-diffusion/settings.html:43-96]()

## Generation Modes

The extension provides multiple generation modes, each with a specific purpose and prompt template. Generation modes are defined in the `generationMode` enumeration [public/scripts/extensions/stable-diffusion/index.js:113-128]().

```mermaid
graph LR
    subgraph Modes["Generation Modes (generationMode)"]
        TOOL["-2: TOOL<br/>(Function Tool)"]
        MESSAGE["-1: MESSAGE<br/>(Chat Template)"]
        CHARACTER["0: CHARACTER<br/>(Full Body)"]
        USER["1: USER<br/>(User Portrait)"]
        SCENARIO["2: SCENARIO<br/>(Scene Description)"]
        RAW_LAST["3: RAW_LAST<br/>(Verbatim Message)"]
        NOW["4: NOW<br/>(Visual Details)"]
        FACE["5: FACE<br/>(Close-up Portrait)"]
        FREE["6: FREE<br/>(User-Specified)"]
        BACKGROUND["7: BACKGROUND<br/>(Scene Background)"]
        CHAR_MM["8: CHARACTER_MULTIMODAL"]
        USER_MM["9: USER_MULTIMODAL"]
        FACE_MM["10: FACE_MULTIMODAL"]
        FREE_EXT["11: FREE_EXTENDED<br/>(LLM-Extended)"]
    end
    
    subgraph Templates["Prompt Templates (promptTemplates)"]
        ToolTemplate["Tool description"]
        MessageTemplate["Chat insertion"]
        CharTemplate["Full body portrait,<br/>detailed description"]
        FaceTemplate["Close-up facial portrait,<br/>facial features"]
    end
    
    TOOL --> ToolTemplate
    MESSAGE --> MessageTemplate
    CHARACTER --> CharTemplate
    USER --> CharTemplate
    FACE --> FaceTemplate
```

**Sources:** [public/scripts/extensions/stable-diffusion/index.js:113-150](), [public/scripts/extensions/stable-diffusion/index.js:174-182]()

### Mode Descriptions

- **TOOL (-2)**: Used when function tool calling is enabled; describes what the tool generates [public/scripts/extensions/stable-diffusion/index.js:137-137]().
- **MESSAGE (-1)**: Template for inserting generated images into chat messages [public/scripts/extensions/stable-diffusion/index.js:138-138]().
- **CHARACTER (0)**: Generates a full-body portrait of the current character using LLM description [public/scripts/extensions/stable-diffusion/index.js:139-139]().
- **USER (1)**: Generates a full-body portrait of the user persona [public/scripts/extensions/stable-diffusion/index.js:141-141]().
- **SCENARIO (2)**: Generates a scene depicting the current story context [public/scripts/extensions/stable-diffusion/index.js:142-142]().
- **RAW_LAST (3)**: Uses the last chat message verbatim as the prompt [public/scripts/extensions/stable-diffusion/index.js:144-144]().
- **NOW (4)**: Generates visual details from the most recent message [public/scripts/extensions/stable-diffusion/index.js:143-143]().
- **FACE (5)**: Generates a close-up facial portrait of the character [public/scripts/extensions/stable-diffusion/index.js:140-140]().
- **FREE (6)**: User-specified subject (from interactive mode or commands) [public/scripts/extensions/stable-diffusion/index.js:122-122]().
- **BACKGROUND (7)**: Generates scene background/environment [public/scripts/extensions/stable-diffusion/index.js:145-145]().
- **CHARACTER_MULTIMODAL (8)**: Uses multimodal captioning on character avatar [public/scripts/extensions/stable-diffusion/index.js:146-146]().
- **USER_MULTIMODAL (9)**: Uses multimodal captioning on user avatar [public/scripts/extensions/stable-diffusion/index.js:148-148]().
- **FACE_MULTIMODAL (10)**: Uses multimodal captioning for face portrait [public/scripts/extensions/stable-diffusion/index.js:147-147]().
- **FREE_EXTENDED (11)**: User subject extended with LLM description [public/scripts/extensions/stable-diffusion/index.js:149-149]().

**Sources:** [public/scripts/extensions/stable-diffusion/index.js:113-150]()

## Trigger Mechanisms

Images can be generated through distinct initiator types, each with different visibility settings and use cases [public/scripts/extensions/stable-diffusion/index.js:104-111]().

```mermaid
graph TB
    subgraph Initiators["Trigger Initiators (initiators)"]
        Command["command<br/>(Slash Commands)"]
        Action["action<br/>(UI Button/Wand)"]
        Interactive["interactive<br/>(Message Detection)"]
        Wand["wand<br/>(Extension Menu)"]
        Swipe["swipe<br/>(Swipe Handler)"]
        Tool["tool<br/>(Function Calling)"]
    end
    
    subgraph Implementation["Code Entities"]
        SlashCmdParser["SlashCommandParser"]
        ToolMgr["ToolManager"]
        MessageTriggerObj["messageTrigger"]
    end
    
    Command --> SlashCmdParser
    Interactive --> MessageTriggerObj
    Tool --> ToolMgr
```

**Sources:** [public/scripts/extensions/stable-diffusion/index.js:104-111](), [public/scripts/extensions/stable-diffusion/index.js:48-59]()

### Interactive Mode

Interactive mode automatically detects user intents to generate images based on message patterns. The trigger detection uses a regex pattern to identify generation requests [public/scripts/extensions/stable-diffusion/index.js:163]().

**Activation Pattern:**
`activationRegex: /\b(send|mail|imagine|generate|make|create|draw|paint|render|show)\b.{0,10}\b(pic|picture|image|drawing|painting|photo|photograph)\b(?:\s+of)?(?:\s+(?:a|an|the|this|that|those|your)?\s+)?(.+)/i` [public/scripts/extensions/stable-diffusion/index.js:163]()

**Special Case Keywords:**

| Subject | Detected Keywords | Maps To Mode |
|---------|------------------|--------------|
| Character | `you`, `yourself` | CHARACTER (0) |
| User | `me`, `myself` | USER (1) |
| Scenario | `story`, `scenario`, `whole story` | SCENARIO (2) |
| Last Message | `last message` | NOW (4) |
| Face | `face`, `portrait`, `selfie` | FACE (5) |
| Background | `background`, `scene background`, `scene`, `scenery`, `surroundings`, `environment` | BACKGROUND (7) |

**Sources:** [public/scripts/extensions/stable-diffusion/index.js:162-172]()

### Function Tool Integration

When enabled (`sd_function_tool` [public/scripts/extensions/stable-diffusion/settings.html:18]()), the extension registers as a function tool via `ToolManager` [public/scripts/extensions/stable-diffusion/index.js:59]() that AI models can invoke to generate images.

```mermaid
sequenceDiagram
    participant LLM as "AI Model"
    participant ToolMgr as "ToolManager (tool-calling.js)"
    participant SDExt as "SD Extension (index.js)"
    participant Server as "Server API (stable-diffusion.js)"
    participant Provider as "Image Provider"
    
    LLM->>ToolMgr: Call generate_image tool
    ToolMgr->>SDExt: Invoke registered tool
    SDExt->>Server: POST /api/sd/{provider}/generate
    Server->>Provider: Generate image
    Provider-->>Server: Return image data
    Server-->>SDExt: Base64 image
    SDExt->>SDExt: appendMediaToMessage()
```

**Sources:** [public/scripts/extensions/stable-diffusion/index.js:59](), [public/scripts/extensions/stable-diffusion/settings.html:17-20]()

## Server-Side Architecture

The server provides a routing layer in `src/endpoints/stable-diffusion.js` that dispatches requests to provider-specific handlers and manages API secrets.

### ComfyUI Workflow System

ComfyUI integration relies on JSON-based node graphs. SillyTavern allows users to manage these via workflows stored in the user directory.

- **`getComfyWorkflows()`**: Reads available `.json` workflows from the `comfyWorkflows` user directory [src/endpoints/stable-diffusion.js:22-27]().
- **Workflows**: Stored as JSON files that define the node graph for generation [src/endpoints/stable-diffusion.js:25](). A default workflow is provided for standard KSampler pipelines [default/content/Default_Comfy_Workflow.json:1-86]().
- **Placeholders**: The editor supports placeholders like `%prompt%`, `%seed%`, and `%model%` which are replaced at runtime [public/scripts/extensions/stable-diffusion/comfyWorkflowEditor.html:12-28]().

**Sources:** [src/endpoints/stable-diffusion.js:22-27](), [public/scripts/extensions/stable-diffusion/comfyWorkflowEditor.html:1-41](), [default/content/Default_Comfy_Workflow.json:1-86]()

### Provider Endpoints

The server exposes standard endpoints for provider metadata and generation:

- `/api/sd/ping`: Health check for local providers [src/endpoints/stable-diffusion.js:31]().
- `/api/sd/models`: Fetches available checkpoints [src/endpoints/stable-diffusion.js:192]().
- `/api/sd/samplers`: Fetches supported samplers [src/endpoints/stable-diffusion.js:140]().
- `/api/sd/upscalers`: Fetches upscaling models [src/endpoints/stable-diffusion.js:54]().
- `/api/sd/vaes`: Fetches available VAE models [src/endpoints/stable-diffusion.js:108]().
- `/api/sd/schedulers`: Fetches supported schedulers [src/endpoints/stable-diffusion.js:166]().

**Sources:** [src/endpoints/stable-diffusion.js:31-218]()

## Configuration and Persistence

Settings are managed via `extension_settings.sd` [public/scripts/extensions.js:22]() and persisted through the global `saveSettingsDebounced()` function [public/scripts/extensions/stable-diffusion/index.js:13]().

### Key Settings

- **`sd_refine_mode`**: Allows manual editing of prompts before sending them to the generation API [public/scripts/extensions/stable-diffusion/settings.html:13-16]().
- **`sd_multimodal_captioning`**: Uses multimodal models to generate prompts based on character/user avatars [public/scripts/extensions/stable-diffusion/settings.html:25-28]().
- **`sd_free_extend`**: Automatically extends user subjects using the currently selected LLM [public/scripts/extensions/stable-diffusion/settings.html:29-33]().
- **`sd_snap`**: Snaps auto-adjusted resolutions to the nearest known optimal resolution (e.g., for SDXL) [public/scripts/extensions/stable-diffusion/settings.html:34-37]().
- **`sd_minimal_prompt_processing`**: Reduces post-processing on LLM-generated prompts to preserve structured output [public/scripts/extensions/stable-diffusion/settings.html:38-41]().

**Sources:** [public/scripts/extensions/stable-diffusion/settings.html:1-41]()

---

# Page: Character Expressions System

# Character Expressions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/extensions/expressions/add-custom-expression.html](public/scripts/extensions/expressions/add-custom-expression.html)
- [public/scripts/extensions/expressions/index.js](public/scripts/extensions/expressions/index.js)
- [public/scripts/extensions/expressions/list-item.html](public/scripts/extensions/expressions/list-item.html)
- [public/scripts/extensions/expressions/remove-custom-expression.html](public/scripts/extensions/expressions/remove-custom-expression.html)
- [public/scripts/extensions/expressions/settings.html](public/scripts/extensions/expressions/settings.html)
- [public/scripts/extensions/expressions/style.css](public/scripts/extensions/expressions/style.css)
- [public/scripts/extensions/expressions/templates/upload-expression.html](public/scripts/extensions/expressions/templates/upload-expression.html)
- [src/endpoints/sprites.js](src/endpoints/sprites.js)

</details>



## Purpose and Scope

The Character Expressions System automatically classifies the emotional state of character messages and displays corresponding character sprites (images). The system supports multiple classification APIs, manages sprite assets, and provides two display modes: single-character expression display and Visual Novel mode for group chats with multiple character sprites positioned on screen.

For information about Visual Novel mode's multi-character sprite rendering, see [Visual Novel Mode](#8.4). For general user image management, see [Asset and File Management](#5.4).

---

## System Architecture Overview

### Component Interaction Diagram

The following diagram illustrates the flow from classification triggers to asset retrieval and final UI rendering.

```mermaid
graph TB
    subgraph Client["Client-Side (Expressions Extension)"]
        ModuleWorker["moduleWorker()<br/>public/scripts/extensions/expressions/index.js"]
        Classifier["getExpressionLabel()<br/>Classification Logic"]
        SpriteCache["spriteCache<br/>In-Memory Asset Cache"]
        DisplayManager["sendExpressionCall()<br/>Display Coordinator"]
    end
    
    subgraph ClassificationAPIs["Classification APIs"]
        LocalAPI["Local BERT<br/>transformers.js"]
        ExtrasAPI["Extras API<br/>/api/classify"]
        LLMAPI["Main LLM API<br/>generateRaw()"]
        WebLLMAPI["WebLLM Extension<br/>generateWebLlmChatPrompt()"]
    end
    
    subgraph Display["Display Systems"]
        SingleMode["Single Character<br/>#expression-wrapper"]
        VNMode["Visual Novel Mode<br/>#visual-novel-wrapper<br/>updateVisualNovelMode()"]
    end
    
    subgraph Server["Server-Side Endpoints"]
        SpritesGet["/api/sprites/get<br/>src/endpoints/sprites.js"]
        SpritesUpload["/api/sprites/upload<br/>src/endpoints/sprites.js"]
        SpritesDelete["/api/sprites/delete<br/>src/endpoints/sprites.js"]
        SpritesZip["/api/sprites/upload-zip<br/>src/endpoints/sprites.js"]
    end
    
    subgraph Storage["File System"]
        CharFolder["DATA_ROOT/characters/<br/>{character_name}/"]
        SpriteFiles["{expression}.png<br/>{expression}-1.png<br/>{expression}.variant.png"]
        Subfolders["{character_name}/<br/>{subfolder}/"]
    end
    
    ModuleWorker -->|"CHAT_CHANGED event"| Classifier
    Classifier --> ClassificationAPIs
    Classifier -->|"expression label"| DisplayManager
    
    DisplayManager --> SingleMode
    DisplayManager --> VNMode
    
    ModuleWorker -->|"validateImages()"| SpritesGet
    SpritesGet --> CharFolder
    CharFolder --> SpriteFiles
    CharFolder --> Subfolders
    
    SpritesUpload --> CharFolder
    SpritesDelete --> CharFolder
    SpritesZip --> CharFolder
    
    SpriteCache -->|"cache miss"| SpritesGet
```

**Sources:** [public/scripts/extensions/expressions/index.js:39-105](), [src/endpoints/sprites.js:116-150]()

---

## Expression Classification System

### Classification Flow

Classification is triggered by chat events and processed through a throttled worker to determine the appropriate emotion label.

```mermaid
sequenceDiagram
    participant Chat as Chat System
    participant Worker as moduleWorker()
    participant Classifier as getExpressionLabel()
    participant API as Classification API
    participant Display as sendExpressionCall()
    
    Chat->>Worker: CHAT_CHANGED event
    Worker->>Worker: Check if message changed
    Worker->>Worker: Throttle during streaming
    
    Worker->>Classifier: classify(messageText)
    Classifier->>Classifier: sampleClassifyText()<br/>Preprocess text
    
    alt Local Classifier
        Classifier->>API: classifyText() via transformers.js
    else Extras API
        Classifier->>API: POST /api/classify
    else LLM API
        Classifier->>API: generateRaw() with prompt
    else WebLLM
        Classifier->>API: generateWebLlmChatPrompt()
    end
    
    API-->>Classifier: emotion label
    Classifier->>Classifier: Fuzzy match to valid labels
    Classifier-->>Worker: expression (e.g., "joy")
    
    Worker->>Display: sendExpressionCall(folder, expression)
    Display->>Display: Update sprite display
```

**Sources:** [public/scripts/extensions/expressions/index.js:574-612](), [public/scripts/extensions/expressions/index.js:896-1031]()

### Classification APIs

The system supports four classification methods configured via `extension_settings.expressions.api` [public/scripts/extensions/expressions/settings.html:24-30]().

| API Type | Enum Value | Description | Requirements |
|----------|-----------|-------------|--------------|
| **Local** | `EXPRESSION_API.local` (0) | Uses transformers.js BERT model in browser | No external service needed |
| **Extras** | `EXPRESSION_API.extras` (1) | Legacy classification via Extras API | `modules.includes('classify')` |
| **Main API** | `EXPRESSION_API.llm` (2) | Uses main LLM API with custom prompt | Active LLM connection |
| **WebLLM** | `EXPRESSION_API.webllm` (3) | Uses WebLLM extension for local inference | WebLLM extension installed |
| **None** | `EXPRESSION_API.none` (99) | Disables automatic classification | N/A |

**Sources:** [public/scripts/extensions/expressions/index.js:81-87](), [public/scripts/extensions/expressions/settings.html:21-31]()

### Text Preprocessing

The `sampleClassifyText()` function prepares message text for the classification models to improve accuracy and reduce token usage [public/scripts/extensions/expressions/index.js:898-921]().

1. **Reasoning Removal**: Uses `removeReasoningFromString()` to strip `<thought>` or reasoning blocks [public/scripts/extensions/expressions/index.js:20-20]().
2. **Macro substitution**: via `substituteParams()` and `substituteParamsExtended()` [public/scripts/extensions/expressions/index.js:903-904]().
3. **Character filtering**: removes asterisks and quotes to focus on dialogue [public/scripts/extensions/expressions/index.js:907-907]().
4. **Text sampling**: for non-LLM APIs:
   - If text < 500 characters: trim to end of sentence via `trimToEndSentence()`.
   - If text ≥ 500 characters: take first 250 + last 250 characters, trim to sentence boundaries [public/scripts/extensions/expressions/index.js:913-921]().

**Sources:** [public/scripts/extensions/expressions/index.js:898-921](), [public/scripts/extensions/expressions/index.js:20-20]()

### LLM Classification Prompt

When using LLM or WebLLM classification, the system uses a configurable prompt stored in `extension_settings.expressions.llmPrompt` (default: `DEFAULT_LLM_PROMPT`) [public/scripts/extensions/expressions/index.js:43-43]().

The prompt supports:
- **`{{labels}}` macro**: substituted with available expression labels [public/scripts/extensions/expressions/index.js:933-933]().
- **JSON schema**: if supported via `isJsonSchemaSupported()`, the model is forced to output a valid label [public/scripts/extensions/expressions/index.js:944-946]().
- **Fuzzy matching**: response is matched to valid labels using `Fuse.js` if exact match fails [public/scripts/extensions/expressions/index.js:961-965]().

**Sources:** [public/scripts/extensions/expressions/index.js:43-73](), [public/scripts/extensions/expressions/index.js:928-965](), [public/scripts/extensions/expressions/settings.html:37-45]()

---

## Sprite Asset Management

### File Storage Structure

Sprites are stored in the file system relative to the character's data directory. The server-side logic in `src/endpoints/sprites.js` uses `getSpritesPath` to resolve these locations [src/endpoints/sprites.js:18-38]().

```
DATA_ROOT/
└── characters/
    ├── {character_name}/
    │   ├── joy.png                    # Base expression
    │   ├── joy-1.png                  # Additional variant (dash separator)
    │   ├── joy.happy.png              # Additional variant (dot separator)
    │   ├── anger.png
    │   ├── sadness.png
    │   └── {subfolder}/               # Expression override subfolder
    │       ├── joy.png
    │       └── anger.png
```

**Sources:** [src/endpoints/sprites.js:18-38](), [public/scripts/extensions/expressions/settings.html:80-85]()

### Sprite Naming Convention

The server-side router identifies labels by parsing filenames. The system extracts the **expression label** (e.g., `joy`) from the filename prefix before the first dash or dot separator [src/endpoints/sprites.js:135-138]().

```javascript
// src/endpoints/sprites.js:135-138
const fileName = path.parse(pathToSprite).name.toLowerCase();
// Extracts the label from the filename via regex, which can be suffixed with a sub-name, either connected with a dash or a dot.
const label = fileName.match(/^(.+?)(?:[-\\.].*?)?$/)?.[1] ?? fileName;
```

**Sources:** [src/endpoints/sprites.js:135-138]()

### Expression Types and Rendering

The system categorizes sprites into three types for UI rendering in `list-item.html` [public/scripts/extensions/expressions/list-item.html:2-2]().

| Type | Meaning | Visual Indicator |
|------|---------|------------------|
| `success` | First/primary sprite for expression | Green label [public/scripts/extensions/expressions/style.css:172-174]() |
| `additional` | Multiple sprites for same expression | Olive green label with ➕ icon [public/scripts/extensions/expressions/style.css:176-187]() |
| `failure` | Missing sprite (placeholder) | Red label [public/scripts/extensions/expressions/style.css:189-191]() |

**Sources:** [public/scripts/extensions/expressions/index.js:24-37](), [public/scripts/extensions/expressions/style.css:172-191](), [public/scripts/extensions/expressions/list-item.html:1-21]()

### Sprite Upload and Management

Users can upload individual sprites or bulk packages.

- **ZIP Upload**: The `POST /api/sprites/upload-zip` endpoint handles archive extraction and sanitization [src/endpoints/sprites.js:186-238]().
- **Deletion**: The `POST /api/sprites/delete` endpoint removes sprites by matching the label or specific filename [src/endpoints/sprites.js:152-184]().
- **RisuAI Import**: The system automatically imports embedded sprites from RisuAI character data via `importRisuSprites()` [src/endpoints/sprites.js:48-114]().

**Sources:** [src/endpoints/sprites.js:48-238](), [public/scripts/extensions/expressions/templates/upload-expression.html:1-12]()

---

## Display Modes

### Mode Selection Logic

Visual Novel mode activates when specific environment and setting conditions are met [public/scripts/extensions/expressions/index.js:123-125]().

```javascript
// public/scripts/extensions/expressions/index.js:123-125
function isVisualNovelMode() {
    return Boolean(!isMobile() && power_user.waifuMode && getContext().groupId);
}
```

**Sources:** [public/scripts/extensions/expressions/index.js:123-125]()

### Single Character Mode

Displays one sprite in the `#expression-wrapper` container. It uses a clone-and-fade technique for smooth transitions.

**Display Update Flow:**
1. **Choose sprite**: `chooseSpriteForExpression(folder, expression)` selects the asset from cache [public/scripts/extensions/expressions/index.js:1109-1159]().
2. **Update image**: `setImage(imgElement, spriteFile.imageSrc)` updates the DOM [public/scripts/extensions/expressions/index.js:388-476]().
3. **Track state**: `lastExpression[spriteFolderName] = expression` updates the global tracker [public/scripts/extensions/expressions/index.js:104-104]().

**Sources:** [public/scripts/extensions/expressions/index.js:1161-1240](), [public/scripts/extensions/expressions/index.js:388-476]()

### Visual Novel Mode

Displays multiple character sprites simultaneously in `#visual-novel-wrapper` [public/scripts/extensions/expressions/style.css:13-18](). Each character gets a separate `.expression-holder` container [public/scripts/extensions/expressions/style.css:36-52]().

| Function | Purpose |
|----------|---------|
| `updateVisualNovelMode()` | Main coordinator - removes inactive, sets sprites, updates layers [public/scripts/extensions/expressions/index.js:135-151](). |
| `visualNovelRemoveInactive()` | Fades out and removes characters no longer in the group [public/scripts/extensions/expressions/index.js:153-178](). |
| `visualNovelSetCharacterSprites()` | Creates/updates sprite containers for each group member [public/scripts/extensions/expressions/index.js:188-261](). |
| `visualNovelUpdateLayers()` | Calculates z-index and horizontal positioning based on activity [public/scripts/extensions/expressions/index.js:263-380](). |

**Sources:** [public/scripts/extensions/expressions/index.js:135-380](), [public/scripts/extensions/expressions/style.css:13-52]()

---

## Fallback Expression System

### Default Expressions

The system provides 28 default expression labels based on the GoEmotions dataset [public/scripts/extensions/expressions/index.js:44-73]().

```javascript
// public/scripts/extensions/expressions/index.js:44-73
const DEFAULT_EXPRESSIONS = [
    'admiration', 'amusement', 'anger', 'annoyance', 'approval', 'caring', 
    'confusion', 'curiosity', 'desire', 'disappointment', 'disapproval', 
    'disgust', 'embarrassment', 'excitement', 'fear', 'gratitude', 'grief', 
    'joy', 'love', 'nervousness', 'optimism', 'pride', 'realization', 
    'relief', 'remorse', 'sadness', 'surprise', 'neutral',
];
```

**Sources:** [public/scripts/extensions/expressions/index.js:44-73]()

### Fallback Options

When no matching sprite exists, the system uses `extension_settings.expressions.fallback_expression` [public/scripts/extensions/expressions/settings.html:62-62]().

| Option | Value | Behavior |
|--------|-------|----------|
| **Specific expression** | Label | Uses specified expression sprite (default: `joy`) [public/scripts/extensions/expressions/index.js:42-42](). |
| **No fallback** | `#none` | Hides sprite display [public/scripts/extensions/expressions/index.js:75-75](). |
| **Emoji fallback** | `#emoji` | Placeholder for emoji-based display [public/scripts/extensions/expressions/index.js:76-76](). |

**Sources:** [public/scripts/extensions/expressions/index.js:42-77](), [public/scripts/extensions/expressions/settings.html:59-63]()

---

# Page: Visual Novel Mode

# Visual Novel Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/extensions/expressions/add-custom-expression.html](public/scripts/extensions/expressions/add-custom-expression.html)
- [public/scripts/extensions/expressions/index.js](public/scripts/extensions/expressions/index.js)
- [public/scripts/extensions/expressions/list-item.html](public/scripts/extensions/expressions/list-item.html)
- [public/scripts/extensions/expressions/remove-custom-expression.html](public/scripts/extensions/expressions/remove-custom-expression.html)
- [public/scripts/extensions/expressions/settings.html](public/scripts/extensions/expressions/settings.html)
- [public/scripts/extensions/expressions/style.css](public/scripts/extensions/expressions/style.css)
- [public/scripts/extensions/expressions/templates/upload-expression.html](public/scripts/extensions/expressions/templates/upload-expression.html)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/endpoints/sprites.js](src/endpoints/sprites.js)

</details>





Visual Novel Mode is a presentation feature within the Expressions extension that displays multiple character sprites simultaneously during group chats, arranged horizontally across the screen in a visual novel-style layout. This mode automatically manages sprite rendering, positioning, layering, and transitions for all active group members.

For information about individual character expressions and sprite classification, see [Character Expressions System](8.3). For group chat message generation, see [Group Chats and Multi-Character Interactions](9).

---

## Purpose and Scope

Visual Novel Mode transforms the single-character expression display into a multi-character sprite arrangement suitable for group conversations. The system:

- Displays sprites for all active group members simultaneously [public/scripts/extensions/expressions/index.js:174-178]().
- Dynamically positions sprites to fit within the viewport [public/scripts/extensions/expressions/index.js:316-346]().
- Manages z-index layering based on message recency [public/scripts/extensions/expressions/index.js:284-304]().
- Handles sprite transitions with smooth cross-fade animations [public/scripts/extensions/expressions/index.js:407-460]().
- Automatically removes sprites for disabled or removed group members [public/scripts/extensions/expressions/index.js:174-178]().
- Preserves user-customized sprite positions via drag-and-drop [public/scripts/extensions/expressions/index.js:348-356]().

Sources: [public/scripts/extensions/expressions/index.js:123-151](), [public/scripts/extensions/expressions/index.js:153-178](), [public/scripts/extensions/expressions/index.js:188-265]()

---

## Activation Conditions

Visual Novel Mode activates when three conditions are met simultaneously:

```javascript
function isVisualNovelMode() {
    return Boolean(!isMobile() && power_user.waifuMode && getContext().groupId);
}
```

| Condition | Requirement | Reason |
|-----------|-------------|--------|
| `!isMobile()` | Not on mobile device | Limited screen space on mobile devices [public/scripts/extensions/expressions/index.js:139](). |
| `power_user.waifuMode` | Waifu Mode enabled | User preference toggle in Power User settings [public/scripts/power-user.js:172](). |
| `getContext().groupId` | Active group chat | VN mode requires a group context to display multiple characters [public/scripts/extensions/expressions/index.js:139](). |

When these conditions are not met, the system falls back to single-character expression display using `#expression-wrapper` [public/scripts/extensions/expressions/style.css:7-11]().

Sources: [public/scripts/extensions/expressions/index.js:139-141](), [public/scripts/extensions/expressions/style.css:7-11](), [public/scripts/power-user.js:172]()

---

## Architecture Overview

The following diagram bridges the visual novel concept to the specific functions and DOM elements responsible for rendering.

### VN Mode Component Bridge
```mermaid
graph TD
    subgraph Activation["Activation Layer (public/scripts/extensions/expressions/index.js)"]
        isVNMode["isVisualNovelMode()"]
        modeCheck{"VN Mode Active?"}
    end
    
    subgraph Display["Display Containers (public/scripts/extensions/expressions/style.css)"]
        vnWrapper["#visual-novel-wrapper"]
        exprWrapper["#expression-wrapper"]
    end
    
    subgraph Update["Update Pipeline (public/scripts/extensions/expressions/index.js)"]
        updateVN["updateVisualNovelMode()"]
        removeInactive["visualNovelRemoveInactive()"]
        setSprites["visualNovelSetCharacterSprites()"]
        updateLayers["visualNovelUpdateLayers()"]
    end
    
    subgraph Rendering["Sprite Rendering"]
        exprHolder[".expression-holder elements"]
        imgElements["img.expression elements"]
        setImage["setImage()"]
    end
    
    subgraph Data["Data Sources"]
        groupMembers["group.members array (public/scripts/group-chats.js)"]
        spriteCache["spriteCache object (public/scripts/extensions/expressions/index.js)"]
        chatHistory["chat array (public/script.js)"]
    end
    
    isVNMode --> modeCheck
    modeCheck -- "true" --> vnWrapper
    modeCheck -- "false" --> exprWrapper
    
    vnWrapper --> updateVN
    updateVN --> removeInactive
    removeInactive --> setSprites
    setSprites --> updateLayers
    
    setSprites --> exprHolder
    exprHolder --> imgElements
    imgElements --> setImage
    
    groupMembers --> setSprites
    spriteCache --> setSprites
    chatHistory --> updateLayers
```

Sources: [public/scripts/extensions/expressions/index.js:123-151](), [public/scripts/extensions/expressions/index.js:153-178](), [public/scripts/extensions/expressions/index.js:188-265](), [public/scripts/extensions/expressions/index.js:284-304](), [public/scripts/extensions/expressions/style.css:13-25](), [public/scripts/group-chats.js:113](), [public/script.js:268]()

---

## Core Components

### Visual Novel Container
The `#visual-novel-wrapper` element serves as the root container for all character sprites in VN mode. It uses flexbox to arrange multiple character containers horizontally [public/scripts/extensions/expressions/style.css:13-18]().

### Expression Holder Elements
Each character in the group receives a `.expression-holder` element. These containers are cloned from the base template, support drag-and-drop repositioning via `dragElement()` [public/scripts/RossAscends-mods.js:14](), and store the character's avatar identifier in a `data-avatar` attribute [public/scripts/extensions/expressions/index.js:177]().

### Sprite Cache Structure
The `spriteCache` object stores sprite metadata per character to avoid redundant server requests [public/scripts/extensions/expressions/index.js:101]().

```javascript
spriteCache = {
    "CharacterName": [
        {
            label: "joy",
            files: [
                {
                    expression: "joy",
                    fileName: "joy.png",
                    imageSrc: "/characters/CharacterName/joy.png",
                    title: "Joy",
                    type: "success"
                }
            ]
        }
    ]
}
```

Sources: [public/scripts/extensions/expressions/index.js:101](), [public/scripts/extensions/expressions/index.js:177](), [public/scripts/extensions/expressions/style.css:13-18](), [public/scripts/RossAscends-mods.js:14]()

---

## Update Flow

### Sprite Management Sequence
```mermaid
sequenceDiagram
    participant UVN as updateVisualNovelMode()
    participant VRI as visualNovelRemoveInactive()
    participant VSCS as visualNovelSetCharacterSprites()
    participant VUL as visualNovelUpdateLayers()
    participant SI as setImage()
    
    UVN->>VRI: Remove inactive members
    
    loop For each .expression-holder
        VRI->>VRI: Check if member in group
        alt Member disabled or removed
            VRI->>VRI: fadeOut(250) and remove()
        end
    end
    
    UVN->>VSCS: Set sprites for all members
    
    loop For each group.members
        VSCS->>VSCS: Check if disabled
        alt Sprite exists in cache
            VSCS->>VSCS: Find existing holder
            VSCS->>SI: Update sprite image
        else No holder exists
            VSCS->>VSCS: Clone template
            VSCS->>VSCS: Append to wrapper
            VSCS->>VSCS: fadeIn() animation
        end
    end
    
    UVN->>VUL: Calculate positions and Z-index
    VUL->>VUL: Sort by recent messages
    VUL->>VUL: Calculate horizontal layout
    
    loop For each sprite
        VUL->>VUL: Set z-index by recency
        VUL->>VUL: Animate to position
    end
```

Sources: [public/scripts/extensions/expressions/index.js:135-151](), [public/scripts/extensions/expressions/index.js:153-178](), [public/scripts/extensions/expressions/index.js:188-265](), [public/scripts/extensions/expressions/index.js:284-380]()

---

## Positioning System

The `visualNovelUpdateLayers()` function implements a dynamic horizontal layout algorithm that adapts to viewport constraints [public/scripts/extensions/expressions/index.js:284]().

### Layout Algorithm
1. **Sort sprites** by character order in `group.members` [public/scripts/extensions/expressions/index.js:289-304]().
2. **Measure sprite widths** after images load to ensure accurate spacing [public/scripts/extensions/expressions/index.js:319-330]().
3. **Calculate total width** and pivotal center point [public/scripts/extensions/expressions/index.js:316-333]().
4. **Determine positioning strategy**:
   - If sprites fit: Center them naturally [public/scripts/extensions/expressions/index.js:342]().
   - If sprites overflow: Calculate proportional overlaps, excluding the widest sprite to prevent excessive compression [public/scripts/extensions/expressions/index.js:335-340]().

### User-Positioned Sprites
Sprites with manual positions (stored in `power_user.movingUIState`) are skipped during automatic layout to preserve user customization [public/scripts/extensions/expressions/index.js:348-356]().

Sources: [public/scripts/extensions/expressions/index.js:284-380](), [public/scripts/extensions/expressions/index.js:316-377]()

---

## Layering System

Z-index values are assigned based on message recency to create visual depth, bringing the most recently active character to the foreground [public/scripts/extensions/expressions/index.js:284]().

### Layer Calculation Logic
Characters are sorted by three criteria in priority order:
1. **Recent message index**: Characters with recent messages appear in front [public/scripts/extensions/expressions/index.js:294-295]().
2. **No recent message**: Characters without recent messages appear behind active ones [public/scripts/extensions/expressions/index.js:296-299]().
3. **Group member order**: Fallback to original group member order [public/scripts/extensions/expressions/index.js:301]().

The resulting index is applied as a CSS `z-index` property to the `.expression-holder` [public/scripts/extensions/expressions/index.js:358-360]().

Sources: [public/scripts/extensions/expressions/index.js:284-304](), [public/scripts/extensions/expressions/index.js:358-360]()

---

## Expression Changes and Animation

The `setImage()` function handles sprite transitions with cross-fade animations to create smooth visual updates [public/scripts/extensions/expressions/index.js:407-460]().

### Transition Process
1. **Clone**: Create a clone of the current image element [public/scripts/extensions/expressions/index.js:415]().
2. **Swap**: Set the new sprite source on the clone and hide it initially [public/scripts/extensions/expressions/index.js:417-418]().
3. **Cross-fade**: Fade in the clone while the original fades out over 200ms [public/scripts/extensions/expressions/index.js:424-444]().
4. **Cleanup**: Remove the original element and reset animation classes [public/scripts/extensions/expressions/index.js:446-451]().

### Container Sizing
To prevent layout shift during transitions, the parent `.expression-holder` receives temporary minimum dimensions based on the sprite's size [public/scripts/extensions/expressions/index.js:409-413]().

Sources: [public/scripts/extensions/expressions/index.js:407-460](), [public/scripts/extensions/expressions/index.js:409-413]()

---

## Integration with Group Chats

Visual Novel Mode responds to group chat events and member changes via the `group-chats.js` module.

### Event Triggers
- `GROUP_UPDATED`: Refreshes all sprites and positions [public/scripts/extensions/expressions/index.js:127-131]().
- `CHARACTER_REMOVED`: Triggers `visualNovelRemoveInactive` to prune sprites [public/scripts/extensions/expressions/index.js:153-178]().

### Expression Selection
In VN mode, expressions are determined per character. If no specific expression is provided, the system calls `getLastMessageSprite(avatar)` for each character to find the contextually appropriate emotion [public/scripts/extensions/expressions/index.js:220-224]().

Sources: [public/scripts/extensions/expressions/index.js:188-265](), [public/scripts/extensions/expressions/index.js:153-178](), [public/scripts/extensions/expressions/index.js:220-224](), [public/scripts/group-chats.js:91-108]()

---

## State Persistence

### Drag-and-Drop State
Manual positions are stored in `power_user.movingUIState`. The layout engine checks `element.data('dragged')` to avoid overwriting user-defined positions [public/scripts/extensions/expressions/index.js:348-356]().

### Reduced Motion Support
Animation behavior adapts to accessibility preferences. If `power_user.reduced_motion` is enabled, sprites jump to positions instantly instead of animating [public/scripts/extensions/expressions/index.js:363-371]().

Sources: [public/scripts/extensions/expressions/index.js:348-356](), [public/scripts/extensions/expressions/index.js:363-371]()

---

# Page: Image Captioning and Multimodal AI

# Image Captioning and Multimodal AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/custom-request.js](public/scripts/custom-request.js)
- [public/scripts/extensions/caption/index.js](public/scripts/extensions/caption/index.js)
- [public/scripts/extensions/shared.js](public/scripts/extensions/shared.js)
- [src/endpoints/openai.js](src/endpoints/openai.js)

</details>



This document covers SillyTavern's image captioning system and multimodal AI capabilities, which enable users to send images, videos, and audio to AI models, either for automatic captioning or as context in conversations. For information about image generation, see [8.2 Image Generation Extensions](). For character expressions using images, see [8.3 Character Expressions System]().

## Overview

SillyTavern provides two primary multimodal capabilities:

1.  **Image Captioning**: Automatically generate text descriptions of images/videos using various AI services.
2.  **Multimodal Chat**: Send visual and audio content directly to vision-capable language models as part of the conversation.

The captioning extension (`caption`) handles both use cases through a unified interface, supporting multiple backends including local models, API services, and vision-capable LLMs.

**Sources:** [public/scripts/extensions/caption/index.js:14-17](), [public/scripts/extensions/caption/index.js:18-20]()

## System Architecture

The multimodal system bridges the gap between raw media files and text-based conversation context. It utilizes a client-side extension to handle user interaction and a server-side proxy to route requests to various AI providers.

### Caption Generation Flow

The following diagram illustrates the flow from a user action to a generated caption being added to the chat history.

```mermaid
graph TB
    subgraph "User Interface"
        SendPic["#send_picture Button"]
        FileInput["File Upload Input"]
        CaptionBtn["captionExistingMessage()"]
    end
    
    subgraph "Caption Extension Module (index.js)"
        GetCaption["getCaptionForFile()"]
        DoRequest["doCaptionRequest()"]
        WrapTemplate["wrapCaptionTemplate()"]
        SendMsg["sendCaptionedMessage()"]
    end
    
    subgraph "Shared Multimodal Logic (shared.js)"
        GetMultimodal["getMultimodalCaption()"]
        Compress["createThumbnail() Pipeline"]
    end
    
    subgraph "Server API Layer (src/endpoints/openai.js)"
        CaptionEndpoint["router.post('/caption-image')"]
    end
    
    subgraph "External Services"
        VisionAPIs["Vision-Capable LLMs<br/>(GPT-4o, Claude 3.5, Gemini, etc.)"]
    end
    
    SendPic --> FileInput
    FileInput --> GetCaption
    CaptionBtn --> GetCaption
    
    GetCaption --> DoRequest
    DoRequest --> GetMultimodal
    GetMultimodal --> Compress
    GetMultimodal --> CaptionEndpoint
    
    CaptionEndpoint --> VisionAPIs
    
    GetCaption --> WrapTemplate
    WrapTemplate --> SendMsg
    SendMsg --> ChatSystem["appendMediaToMessage()"]
```

**Sources:** [public/scripts/extensions/caption/index.js:126-171](), [public/scripts/extensions/caption/index.js:180-205](), [public/scripts/extensions/shared.js:16-155](), [src/endpoints/openai.js:15-132]()

## Caption Sources

The caption extension supports several sources, configured via `extension_settings.caption.source`. The primary modern method is `multimodal`, which leverages vision-capable LLMs.

### Multimodal Source Configuration

The multimodal source supports over 20 API providers, including OpenAI, Anthropic, Google, and local backends like Ollama and llama.cpp.

| API Provider | Implementation Endpoint | Supported Features |
| :--- | :--- | :--- |
| **OpenAI / Custom** | `/api/openai/caption-image` | GPT-4o, GPT-4-turbo, O1 |
| **Google / Vertex** | `/api/google/caption-image` | Gemini 1.5 Pro/Flash (Video support) |
| **Anthropic** | `/api/anthropic/caption-image` | Claude 3.5 Sonnet/Opus |
| **Ollama** | `/api/backends/text-completions/ollama/caption-image` | Local models (Llava, Bakllava) |
| **Mistral / xAI** | `/api/openai/caption-image` | Pixtral, Grok-Vision |
| **Cohere** | `/api/openai/caption-image` | Aya Vision, Command R Vision |

**Sources:** [public/scripts/extensions/caption/settings.html:10-43](), [public/scripts/extensions/shared.js:133-145](), [src/endpoints/openai.js:21-107]()

## Image Compression and Pipeline

To ensure compatibility with API payload limits (e.g., OpenRouter 2MB), SillyTavern implements an automatic compression and conversion pipeline in `shared.js`. This pipeline also handles format requirements for specific backends (e.g., Oobabooga requires JPEG).

```mermaid
graph TD
    Start["getMultimodalCaption(base64Img)"] --> CalcSize["Calculate Base64 Bytes"]
    CalcSize --> LimitCheck{"Bytes > 2MB?"}
    
    LimitCheck -->|Yes| Resize["createThumbnail(maxSide: 2048)"]
    LimitCheck -->|No| ProviderCheck{"Provider Needs JPEG?"}
    
    ProviderCheck -->|Ooba/Kobold| Resize
    ProviderCheck -->|Other| MimeCheck{"Safe MIME Type?"}
    
    MimeCheck -->|No| Resize
    MimeCheck -->|Yes| Finalize["Send to Backend"]
    
    Resize --> Finalize
```

**Sources:** [public/scripts/extensions/shared.js:33-47](), [public/scripts/utils.js:1-8]()

## Media Attachment System

Media content is stored within the `extra.media` array of a `ChatMessage` object. This allows multiple attachments per message and persistent storage in the chat JSONL files.

### MediaAttachment Structure

```typescript
/** @typedef {object} MediaAttachment */
{
    url: string;        // Data URL or server path
    type: string;       // From MEDIA_TYPE (IMAGE, VIDEO, AUDIO)
    title?: string;     // The caption text
    captioned: boolean; // Flag if auto-captioned
    source: string;     // From MEDIA_SOURCE
}
```

**Sources:** [public/scripts/extensions/caption/index.js:186-192](), [public/scripts/constants.js:14]()

## Multimodal Chat Integration

When using vision-capable models, media is not just captioned; it is sent as part of the prompt context. SillyTavern detects model capabilities to decide whether to inline media or use a text-only caption.

### Prompt Conversion (Server-side)

The server transforms the unified SillyTavern message format into provider-specific payloads in `src/endpoints/openai.js`. For vision requests, it constructs a message content array containing both text and image data.

```javascript
// Internal unified request body in src/endpoints/openai.js
const body = {
    model: request.body.model,
    messages: [
        {
            role: 'user',
            content: [
                { type: 'text', text: request.body.prompt },
                { type: 'image_url', image_url: { 'url': request.body.image } },
            ],
        },
    ],
};
```

**Sources:** [src/endpoints/openai.js:115-127]()

## Reasoning and Thinking Extraction

Modern multimodal models (like DeepSeek or O1) provide "reasoning" or "thinking" tokens. SillyTavern extracts these using specialized logic in `custom-request.js` and `reasoning.js` to display them in the UI as collapsible blocks.

| Provider | Extraction Method |
| :--- | :--- |
| **OpenAI (O1)** | Handled via `extractMessageFromData` |
| **TextGen Backends** | `extractReasoningFromData` using `ignoreShowThoughts` |
| **Streaming Responses** | `tryParseStreamingError` and `extractReasoningFromData` |

**Sources:** [public/scripts/custom-request.js:138-143](), [public/scripts/custom-request.js:168-175](), [src/endpoints/openai.js:129-135]()

## Code Entity Mapping

The following diagrams map logical system operations to specific code entities and data structures.

### Data Routing Map
```mermaid
graph LR
    subgraph "Client Space"
        Shared["shared.js: getMultimodalCaption()"]
        Context["st-context.js: getContext()"]
    end

    subgraph "Server Space"
        OpenAIRouter["src/endpoints/openai.js: router"]
        GoogleRouter["src/endpoints/google.js: getGoogleApiConfig()"]
        VertexAuth["src/endpoints/google.js: getVertexAIAuth()"]
    end

    Shared -- "POST /api/openai/caption-image" --> OpenAIRouter
    Shared -- "POST /api/google/caption-image" --> GoogleRouter
    GoogleRouter --> VertexAuth
```

**Sources:** [public/scripts/extensions/shared.js:133-145](), [src/endpoints/openai.js:15-16](), [src/endpoints/google.js:41-164]()

### Request Payload Pipeline
```mermaid
graph TD
    subgraph "Custom Request Logic"
        TCS["TextCompletionService: sendRequest()"]
        CCS["ChatCompletionService: sendRequest()"]
    end

    subgraph "Data Transformation"
        EMFD["extractMessageFromData()"]
        ERFD["extractReasoningFromData()"]
    end

    TCS --> EMFD
    TCS --> ERFD
    CCS --> EMFD
```

**Sources:** [public/scripts/custom-request.js:118-144](), [public/scripts/custom-request.js:200-220]()

## Slash Commands

The caption extension provides several commands for manual control over the captioning process, registered via `SlashCommandParser`.

| Command | Argument | Description |
| :--- | :--- | :--- |
| `/caption` | `(prompt)` | Captions the last uploaded image or specified file. |
| `/editcaption` | `mesId mediaIndex` | Captions an existing image in chat history. |
| `/caption-prompt` | `prompt` | Sets the default prompt for the captioner. |

**Sources:** [public/scripts/extensions/caption/index.js:8-13](), [public/scripts/slash-commands/SlashCommandParser.js:1-13]()

## Settings Configuration

Settings are managed via the `extension_settings.caption` object and persisted across sessions. The `migrateSettings()` function handles compatibility with older configurations, ensuring a smooth transition for users. For example, it migrates the deprecated `local` setting to `source` and updates Google model names.

```javascript
// Default configuration in index.js
const PROMPT_DEFAULT = 'What\'s in this image?';
const TEMPLATE_DEFAULT = '[{{user}} sends {{char}} a picture that contains: {{caption}}]';
```

Users can toggle `refine_mode`, which opens a popup using `Popup.show.input` allowing the user to edit the generated caption before it is sent to the chat.

**Sources:** [public/scripts/extensions/caption/index.js:19-20](), [public/scripts/extensions/caption/index.js:27-72](), [public/scripts/extensions/caption/index.js:105-115]()

---

# Page: Text-to-Speech Extensions

# Text-to-Speech Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/extensions/regex/debugger.css](public/scripts/extensions/regex/debugger.css)
- [public/scripts/extensions/regex/debugger.html](public/scripts/extensions/regex/debugger.html)
- [public/scripts/extensions/stable-diffusion/button.html](public/scripts/extensions/stable-diffusion/button.html)
- [public/scripts/extensions/stable-diffusion/dropdown.html](public/scripts/extensions/stable-diffusion/dropdown.html)
- [public/scripts/extensions/translate/buttons.html](public/scripts/extensions/translate/buttons.html)
- [public/scripts/extensions/translate/deleteConfirmation.html](public/scripts/extensions/translate/deleteConfirmation.html)
- [public/scripts/extensions/tts/azure.js](public/scripts/extensions/tts/azure.js)
- [public/scripts/extensions/tts/coqui.js](public/scripts/extensions/tts/coqui.js)
- [public/scripts/extensions/tts/css/minimax-tts.css](public/scripts/extensions/tts/css/minimax-tts.css)
- [public/scripts/extensions/tts/edge.js](public/scripts/extensions/tts/edge.js)
- [public/scripts/extensions/tts/elevenlabs.js](public/scripts/extensions/tts/elevenlabs.js)
- [public/scripts/extensions/tts/index.js](public/scripts/extensions/tts/index.js)
- [public/scripts/extensions/tts/kokoro-worker.js](public/scripts/extensions/tts/kokoro-worker.js)
- [public/scripts/extensions/tts/kokoro.js](public/scripts/extensions/tts/kokoro.js)
- [public/scripts/extensions/tts/lib/README.md](public/scripts/extensions/tts/lib/README.md)
- [public/scripts/extensions/tts/lib/kokoro.web.js](public/scripts/extensions/tts/lib/kokoro.web.js)
- [public/scripts/extensions/tts/minimax.js](public/scripts/extensions/tts/minimax.js)
- [public/scripts/extensions/tts/novel.js](public/scripts/extensions/tts/novel.js)
- [public/scripts/extensions/tts/openai-compatible.js](public/scripts/extensions/tts/openai-compatible.js)
- [public/scripts/extensions/tts/readme.md](public/scripts/extensions/tts/readme.md)
- [public/scripts/extensions/tts/settings.html](public/scripts/extensions/tts/settings.html)
- [public/scripts/extensions/tts/silerotts.js](public/scripts/extensions/tts/silerotts.js)
- [public/scripts/extensions/tts/speecht5.js](public/scripts/extensions/tts/speecht5.js)
- [public/scripts/extensions/tts/system.js](public/scripts/extensions/tts/system.js)
- [public/scripts/extensions/tts/xtts.js](public/scripts/extensions/tts/xtts.js)
- [public/scripts/templates/customEndpointAdditionalParameters.html](public/scripts/templates/customEndpointAdditionalParameters.html)
- [src/endpoints/minimax.js](src/endpoints/minimax.js)

</details>



The Text-to-Speech (TTS) extension system in SillyTavern provides a modular framework for converting character and narrator text into audio. It supports a wide array of cloud-based and local providers, allowing for per-character voice mapping and automated playback during chat sessions.

## Architecture Overview

The TTS system is built on a provider-based architecture where a central manager (`public/scripts/extensions/tts/index.js`) handles the chat lifecycle, text parsing, and audio queuing, while individual provider classes implement the specific API logic for various engines.

### Key Components
- **TTS Manager**: Manages the global state, voice maps, and the audio playback pipeline [public/scripts/extensions/tts/index.js:42-52]().
- **Provider Interface**: A standardized set of methods (e.g., `generateTts`, `fetchTtsVoiceObjects`, `loadSettings`) that every TTS engine must implement [public/scripts/extensions/tts/index.js:103-121]().
- **Voice Mapping**: A dictionary (`voiceMap`) that associates character names with specific `voiceId` values for the active provider [public/scripts/extensions/tts/index.js:45-47]().
- **ModuleWorkerWrapper**: Used to offload intensive tasks like the Kokoro-web worker implementation [public/scripts/extensions/tts/index.js:44]().

### Audio Playback Pipeline

The following diagram illustrates how text moves from a chat message to the user's speakers.

**TTS Data Flow and Code Entities**
```mermaid
graph TD
    subgraph "SillyTavern Client"
        A["eventSource (MESSAGE_RECEIVED)"] --> B["TTS Manager (index.js)"]
        B --> C["substituteParams()"]
        C --> D["Provider.processText()"]
        D --> E["Provider.generateTts()"]
        E --> F["Audio Playback Queue"]
    end

    subgraph "External/Local Backend"
        E -- "Fetch/REST" --> G["TTS Provider API"]
        G -- "Audio Stream/Blob" --> E
    end

    subgraph "Code Entities"
        B1["public/scripts/extensions/tts/index.js"]
        E1["ElevenLabsTtsProvider (elevenlabs.js)"]
        E2["XTTSTtsProvider (xtts.js)"]
        E3["CoquiTtsProvider (coqui.js)"]
        E4["SystemTtsProvider (system.js)"]
        E5["SBVits2TtsProvider (sbvits2.js)"]
    end
```
**Sources:** [public/scripts/extensions/tts/index.js:1-40](), [public/scripts/extensions/tts/xtts.js:21-29](), [public/scripts/extensions/tts/elevenlabs.js:141-150](), [public/scripts/extensions/tts/sbvits2.js:21-25]()

## Supported Providers

SillyTavern supports over 30 TTS providers. These are categorized into Local (Self-hosted), Cloud (API-based), and System (Browser-native).

### Provider Categories

| Category | Providers | Implementation File |
| :--- | :--- | :--- |
| **Cloud APIs** | ElevenLabs, Azure, OpenAI, Google Translate, NovelAI, MiniMax, Chutes, Pollinations, Volcengine | `elevenlabs.js`, `azure.js`, `openai.js`, `novel.js`, `minimax.js`, `chutes.js`, `pollinations.js`, `volcengine.js` |
| **Local Backends** | AllTalk, XTTSv2, Coqui, Silero, GPT-SoVITS, Kokoro, CosyVoice, SBVits2, TTS-WebUI, SpeechT5 | `alltalk.js`, `xtts.js`, `coqui.js`, `silerotts.js`, `kokoro.js`, `cosyvoice.js`, `sbvits2.js`, `tts-webui.js`, `speecht5.js` |
| **Native/Web** | System (OS Voices), Edge (Microsoft), Google Native, Chatterbox | `system.js`, `edge.js`, `google-native.js`, `chatterbox.js` |

**Sources:** [public/scripts/extensions/tts/index.js:4-40](), [public/scripts/extensions/tts/index.js:124-148]()

## Implementation Details

### Provider Registration
Providers are registered using the `registerTtsProvider` function, which adds them to the `ttsProviders` registry and populates the UI dropdown [public/scripts/extensions/tts/index.js:104-122]().

### ElevenLabs Integration
The ElevenLabs provider supports advanced features like "Instant Voice Cloning" and model-specific settings (Stability, Similarity Boost, Style Exaggeration, Speed) [public/scripts/extensions/tts/elevenlabs.js:12-20](). It interacts with the SillyTavern secrets system to securely store API keys using `SECRET_KEYS.ELEVENLABS` [public/scripts/extensions/tts/elevenlabs.js:3-5](), [public/scripts/extensions/tts/elevenlabs.js:134-138]().

### XTTSv2 and Local Providers
Local providers often require a specific backend (e.g., `xtts-api-server`). The `XTTSTtsProvider` handles text normalization, such as removing quotes and fixing ellipses, to ensure the local model processes the text correctly [public/scripts/extensions/tts/xtts.js:21-29](). It also supports streaming mode [public/scripts/extensions/tts/xtts.js:86-89]().

### Coqui TTS
The `CoquiTtsProvider` integrates with the SillyTavern Extras API. It supports both local models and a curated list of API models defined in JSON configuration files [public/scripts/extensions/tts/coqui.js:158-185](). It checks for the `coqui-tts` module in the Extras API via the `modules` array [public/scripts/extensions/tts/coqui.js:43-49]().

### NovelAI TTS
The `NovelTtsProvider` uses NovelAI's proprietary engine. It allows users to add "Custom Voices" which NovelAI uses to seed random voice generation [public/scripts/extensions/tts/novel.js:42-44](), [public/scripts/extensions/tts/novel.js:59-65]().

### SBVits2 and CosyVoice
The `SBVits2TtsProvider` provides deep integration for Style-Bert-VITS2, including parameters like `sdp_ratio`, `noise`, and `style_weight` [public/scripts/extensions/tts/sbvits2.js:39-53](). The `CosyVoiceProvider` supports unofficial Windows and macOS builds, offering various audio formats like `wav`, `ogg`, and `mp3` [public/scripts/extensions/tts/cosyvoice.js:25-48]().

## Client-Server Data Flow

While most TTS logic resides on the client, certain providers route requests through the SillyTavern server to manage API keys or handle binary data transformations.

**TTS Client-Server Interaction**
```mermaid
sequenceDiagram
    participant C as "Client (index.js)"
    participant P as "Provider (elevenlabs.js)"
    participant S as "ST Server (api/openai/custom/generate-voice)"
    participant E as "External API (ElevenLabs/OpenAI)"

    C->>P: "generateTts(text, voiceId)"
    P->>S: "POST /api/openai/custom/generate-voice"
    Note over S: "Forwarding request with API Key from secrets"
    S->>E: "Proxy Request"
    E-->>S: "Audio Binary"
    S-->>P: "Forwarded Response"
    P->>C: "Audio Response/Blob"
    C->>C: "Play Audio"
```
**Sources:** [public/scripts/extensions/tts/openai-compatible.js:159-180](), [public/scripts/extensions/tts/elevenlabs.js:216-240]()

## Key Functions and Classes

### `TtsProvider` Interface
Every provider class is expected to implement:
- `loadSettings(settings)`: Initializes UI and internal state [public/scripts/extensions/tts/elevenlabs.js:119-127]().
- `fetchTtsVoiceObjects()`: Retrieves the list of available voices from the backend [public/scripts/extensions/tts/silerotts.js:113-120]().
- `generateTts(text, voiceId)`: Returns a `Response` object or generator containing the audio data [public/scripts/extensions/tts/edge.js:117-120]().
- `processText(text)` (Optional): Sanitizes text before sending it to the engine (e.g., `SBVits2TtsProvider` replaces newlines with `<br>`) [public/scripts/extensions/tts/sbvits2.js:21-25]().

### `SystemTtsProvider`
The `SystemTtsProvider` utilizes the browser's native `speechSynthesis` API. It includes a `speechUtteranceChunker` to overcome character limit restrictions in certain browsers (like Chrome) by splitting long text into smaller utterances based on regex patterns [public/scripts/extensions/tts/system.js:17-75]().

### `OpenAICompatibleTtsProvider`
This provider allows connecting to any backend that follows the OpenAI `/v1/audio/speech` specification. It supports custom endpoints, models, and a configurable list of voice names [public/scripts/extensions/tts/openai-compatible.js:14-20]().

### `EdgeTtsProvider`
Supports Microsoft Edge TTS via two different backend options: the SillyTavern Extras API or a dedicated plugin [public/scripts/extensions/tts/edge.js:9-12](). It handles voice sorting by locale and short name [public/scripts/extensions/tts/edge.js:134-136]().

**Sources:** [public/scripts/extensions/tts/system.js:77-95](), [public/scripts/extensions/tts/index.js:99-122](), [public/scripts/extensions/tts/openai-compatible.js:7-20](), [public/scripts/extensions/tts/edge.js:14-28]()

---

# Page: Regex and Translation Extensions

# Regex and Translation Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/char-data.js](public/scripts/char-data.js)
- [public/scripts/extensions/regex/dropdown.html](public/scripts/extensions/regex/dropdown.html)
- [public/scripts/extensions/regex/editor.html](public/scripts/extensions/regex/editor.html)
- [public/scripts/extensions/regex/embeddedScripts.html](public/scripts/extensions/regex/embeddedScripts.html)
- [public/scripts/extensions/regex/engine.js](public/scripts/extensions/regex/engine.js)
- [public/scripts/extensions/regex/importTarget.html](public/scripts/extensions/regex/importTarget.html)
- [public/scripts/extensions/regex/index.js](public/scripts/extensions/regex/index.js)
- [public/scripts/extensions/regex/presetEmbeddedScripts.html](public/scripts/extensions/regex/presetEmbeddedScripts.html)
- [public/scripts/extensions/regex/scriptTemplate.html](public/scripts/extensions/regex/scriptTemplate.html)
- [public/scripts/extensions/regex/style.css](public/scripts/extensions/regex/style.css)
- [public/scripts/extensions/translate/index.html](public/scripts/extensions/translate/index.html)
- [public/scripts/extensions/translate/index.js](public/scripts/extensions/translate/index.js)
- [public/scripts/horde.js](public/scripts/horde.js)
- [src/endpoints/backends/kobold.js](src/endpoints/backends/kobold.js)
- [src/endpoints/caption.js](src/endpoints/caption.js)
- [src/endpoints/horde.js](src/endpoints/horde.js)
- [src/endpoints/novelai.js](src/endpoints/novelai.js)
- [src/endpoints/speech.js](src/endpoints/speech.js)
- [src/endpoints/translate.js](src/endpoints/translate.js)
- [tests/pollinations.test.js](tests/pollinations.test.js)

</details>



This page documents two core SillyTavern extensions: **Regex**, which provides powerful pattern-matching and text transformation capabilities, and **Translation**, which integrates external translation providers to facilitate multilingual interactions.

## 1. Regex Extension

The Regex extension allows users to define regular expression scripts to modify text at various stages of the application lifecycle, including user input, AI responses, and prompt construction [public/scripts/extensions/regex/editor.html:77-109]().

### 1.1 Script Scopes and Priority
Regex scripts are categorized into three types, which determine their execution priority and storage location [public/scripts/extensions/regex/engine.js:11-16](). When retrieving scripts via `getRegexScripts()`, the system flattens these categories based on their defined priority [public/scripts/extensions/regex/engine.js:98-100]().

| Type | Priority | Storage Location |
| :--- | :--- | :--- |
| `GLOBAL` | 0 (Highest) | `extension_settings.regex` (Global settings) [public/scripts/extensions/regex/engine.js:113]() |
| `SCOPED` | 1 | Character data extensions (`regex_scripts`) [public/scripts/extensions/regex/engine.js:118]() |
| `PRESET` | 2 | Current AI API preset data [public/scripts/extensions/regex/engine.js:126]() |

**Sources:** [public/scripts/extensions/regex/engine.js:11-16](), [public/scripts/extensions/regex/engine.js:98-133](), [public/scripts/char-data.js:77-85]().

### 1.2 Regex Engine Architecture
The engine uses a `RegexProvider` class to manage compiled `RegExp` objects with an LRU (Least Recently Used) cache to optimize performance during frequent message formatting [public/scripts/extensions/regex/engine.js:40-90](). The cache has a default `#maxSize` of 1000 [public/scripts/extensions/regex/engine.js:44]().

**Data Flow: Regex Execution**
The following diagram illustrates how the `runRegexScript` function processes text based on the defined `placement` (where the regex should trigger).

Title: Regex Execution Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Raw Message / Prompt Text"]
    end

    subgraph "Code Entity Space"
        Engine["engine.js: runRegexScript()"]
        Provider["RegexProvider.instance"]
        Cache["RegexProvider.#cache (Map)"]
        Placement["regex_placement (Enum)"]
        Sub["substitute_find_regex()"]
        Utility["utils.js: regexFromString()"]
    end

    InputText --> Engine
    Engine --> Sub
    Sub --> Provider
    Provider -->|Check Cache| Cache
    Cache -->|Miss: Compile| Utility
    Utility -->|Return RegExp| Cache
    Cache -->|Return Compiled RegExp| Engine
    Engine -->|Filter by Placement| Placement
    Placement -->|Apply replace()| OutputText["Transformed Text"]
```
**Sources:** [public/scripts/extensions/regex/engine.js:40-82](), [public/scripts/extensions/regex/engine.js:111-159](), [public/scripts/extensions/regex/index.js:11](), [public/scripts/utils.js:10]().

### 1.3 Preset Management
The `RegexPresetManager` class handles the grouping of enabled scripts into presets. This allows users to switch between different sets of active regex rules without manually toggling individual scripts [public/scripts/extensions/regex/index.js:47-154]().

**Key Functions:**
- `captureCurrentState()`: Generates a snapshot of currently enabled script IDs across all scopes (`global`, `scoped`, `preset`) [public/scripts/extensions/regex/index.js:73-83]().
- `hasStateChanged()`: Compares two states to detect unsaved modifications [public/scripts/extensions/regex/index.js:91-108]().
- `checkUnsavedChanges()`: Triggers a UI confirmation via `Popup.show.confirm` if the user attempts to switch presets with pending changes [public/scripts/extensions/regex/index.js:123-154]().
- `savePreset()`: Persists the enabled script configuration to `extension_settings.regex_presets` [public/scripts/extensions/regex/index.js:147]().

**Sources:** [public/scripts/extensions/regex/index.js:47-154](), [public/scripts/extensions/regex/dropdown.html:73-87]().

---

## 2. Translation Extension

The Translation extension provides real-time translation for both incoming AI responses and outgoing user inputs. It supports multiple providers, including cloud services (Google, Bing, Yandex) and self-hosted or alternative solutions (LibreTranslate, DeepLX, Lingva, OneRingTranslator) [public/scripts/extensions/translate/index.js:33-39](), [src/endpoints/translate.js:14-159]().

### 2.1 Provider Architecture
Translation logic is split between the client (UI and provider selection) and the server (proxying requests to avoid CORS issues and manage API keys). The server uses `readSecret` to retrieve keys from the user's directory [src/endpoints/translate.js:18-19]().

**Provider Support Table:**
| Provider | Endpoint (Server-side) | Key Required | Source |
| :--- | :--- | :--- | :--- |
| Google | `/api/translate/google` | No | [src/endpoints/translate.js:76]() |
| Bing | `/api/translate/bing` | No | [src/endpoints/translate.js:255]() |
| Yandex | `/api/translate/yandex` | No | [src/endpoints/translate.js:103]() |
| DeepL | `/api/translate/deepl` | Yes | [src/endpoints/translate.js:203]() |
| LibreTranslate | `/api/translate/libre` | Optional | [src/endpoints/translate.js:16]() |
| Lingva | `/api/translate/lingva` | No | [src/endpoints/translate.js:159]() |
| DeepLX | `/api/translate/deeplx` | No | [src/endpoints/translate.js:316]() |
| OneRing | `/api/translate/oneringtranslator` | No | [src/endpoints/translate.js:289]() |

**Sources:** [public/scripts/extensions/translate/index.js:149-160](), [src/endpoints/translate.js:16-330](), [src/endpoints/secrets.js:7]().

### 2.2 Translation Data Flow
The extension hooks into the message rendering process. When `auto_mode` is enabled, it intercepts messages before they are displayed or sent. It uses `substituteParams` to handle macros before sending text to the translation API [public/scripts/extensions/translate/index.js:214]().

Title: Translation Request Flow
```mermaid
sequenceDiagram
    participant UI as client: translate/index.js
    participant Server as src/endpoints/translate.js
    participant API as External Provider (e.g. google-translate-api-x)

    UI->>UI: translateIncomingMessage(messageId)
    UI->>UI: substituteParams(message.mes)
    UI->>Server: POST /api/translate/[provider]
    Note right of Server: readSecret(directories, SECRET_KEYS)
    Server->>API: Fetch / Translate Call
    API-->>Server: Response (translatedText)
    Server-->>UI: Plain Text / Translated Content
    UI->>UI: updateMessageBlock(id, message)
```
**Sources:** [public/scripts/extensions/translate/index.js:197-218](), [src/endpoints/translate.js:76-101](), [public/scripts/script.js:10-11]().

### 2.3 Auto-Translate Modes
The extension supports four `autoModeOptions` [public/scripts/extensions/translate/index.js:23-28]():
1. `NONE`: Manual translation only.
2. `RESPONSES`: Automatically translates AI messages.
3. `INPUT`: Automatically translates user messages before sending to the AI.
4. `BOTH`: Translates both directions.

When translating AI responses, the extension stores the translated text in `message.extra.display_text` to preserve the original message in the chat history while showing the translation in the UI [public/scripts/extensions/translate/index.js:214-217](). It also supports translating reasoning blocks via `translateReasoning`, which updates the reasoning UI component [public/scripts/extensions/translate/index.js:225-247]().

**Sources:** [public/scripts/extensions/translate/index.js:23-31](), [public/scripts/extensions/translate/index.js:197-218](), [public/scripts/extensions/translate/index.js:225-247](), [public/scripts/reasoning.js:14]().

---

# Page: Group Chats and Multi-Character Interactions

# Group Chats and Multi-Character Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)

</details>



This document describes the group chat system in SillyTavern, which enables conversations between the user and multiple AI characters simultaneously. Group chats support various activation strategies for determining which character responds next, multiple generation modes for message handling, and automated conversation flow.

For information about individual character management, see [Character Management](). For chat storage formats, see [Chat Storage and Persistence](). For world info that applies to groups, see [World Info System]().

---

## Overview and Core Concepts

The group chat system allows multiple characters to participate in a single conversation. Each group maintains its own set of members, activation strategy, generation settings, and chat history. The system determines which character speaks next based on the configured activation strategy and manages the conversation flow accordingly.

### Group Data Structure

A group is represented by a `Group` object with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier for the group (numeric string) |
| `name` | string | Display name of the group |
| `members` | string[] | Array of character avatar filenames |
| `avatar_url` | string | Path to the group's avatar image |
| `allow_self_responses` | boolean | Whether a character can respond consecutively |
| `activation_strategy` | number | Enum value determining member selection logic |
| `generation_mode` | number | Enum value determining message handling behavior |
| `disabled_members` | string[] | Members temporarily excluded from generation |
| `chat_id` | string | Currently active chat identifier |
| `chats` | string[] | Array of all chat IDs for this group |
| `favorite` | boolean | Whether the group is marked as favorite |
| `auto_mode_delay` | number | Delay in seconds between auto-mode generations |

**Sources:** [public/scripts/group-chats.js:113-121]()

---

## Activation Strategies

The activation strategy determines how the system selects which character responds next. Four strategies are available. For details, see [Group Generation and Activation Strategies](#9.1).

```javascript
export const group_activation_strategy = {
    NATURAL: 0,
    LIST: 1,
    MANUAL: 2,
    POOLED: 3,
};
```

### Strategy Comparison Table

| Strategy | Selection Method | Use Case |
|----------|------------------|----------|
| **Natural** | AI analyzes chat history to determine most appropriate speaker | Dynamic, context-aware conversations |
| **List** | Round-robin through non-disabled members | Structured turn-taking |
| **Manual** | User explicitly selects each speaker | Full control over conversation flow |
| **Pooled** | Random selection from non-disabled members | Unpredictable, varied interactions |

### Natural Strategy Flow

```mermaid
graph TD
    Start["Generate Request"] --> CheckNatural{"activation_strategy<br/>== NATURAL?"}
    CheckNatural -->|Yes| GetCandidates["Get Non-Disabled Members"]
    GetCandidates --> BuildPrompt["Build Activation Prompt<br/>with Recent Messages"]
    BuildPrompt --> SendToAI["Send to Text Generation API<br/>generateQuietPrompt()"]
    SendToAI --> ParseResponse["Parse Character Name<br/>from Response"]
    ParseResponse --> Validate{"Valid Character<br/>in Group?"}
    Validate -->|Yes| SetActive["Set as Active Member"]
    Validate -->|No| Fallback["Fall Back to<br/>Pooled Strategy"]
    Fallback --> SetActive
    CheckNatural -->|No| OtherStrategy["Use Other Strategy Logic"]
    SetActive --> Generate["Generate Message<br/>for Selected Character"]
    OtherStrategy --> Generate
```

**Sources:** [public/scripts/group-chats.js:122-127]()

---

## Generation Modes

Generation modes control how character messages are added to the chat and how character information is combined. For details, see [Group Generation and Activation Strategies](#9.1).

```javascript
export const group_generation_mode = {
    SWAP: 0,
    APPEND: 1,
    APPEND_DISABLED: 2,
};
```

### Mode Behavior Table

| Mode | Behavior | Message Handling | Character Cards |
|------|----------|------------------|-----------------|
| **SWAP** | Replaces last message with new character's response | Single message visible, swipes stored | Uses only current speaker's card |
| **APPEND** | Adds new message to chat history | All messages visible in sequence | Merges cards from all enabled members |
| **APPEND_DISABLED** | Like APPEND but includes disabled members | All messages visible | Merges cards from all members including disabled |

### Generation Mode State Diagram

```mermaid
stateDiagram-v2
    [*] --> CheckMode
    CheckMode --> Swap: "mode == SWAP"
    CheckMode --> Append: "mode == APPEND or APPEND_DISABLED"
    
    Swap --> UseSingleCard: "Use current speaker's character card"
    UseSingleCard --> ReplaceLastMessage: "deleteLastMessage()"
    ReplaceLastMessage --> AddNewMessage: "addOneMessage()"
    
    Append --> MergeCards: "getGroupCharacterCardsLazy()"
    MergeCards --> CombineDescription: "Merge description fields"
    CombineDescription --> CombinePersonality: "Merge personality fields"
    CombinePersonality --> CombineScenario: "Merge scenario fields"
    CombineScenario --> CombineExamples: "Merge example messages"
    CombineExamples --> AddNewMessage: "addOneMessage()"
    
    AddNewMessage --> SaveChat: "saveGroupChat()"
    SaveChat --> [*]
```

**Sources:** [public/scripts/group-chats.js:129-133]()

---

## Character Card Merging

In APPEND and APPEND_DISABLED modes, the system combines character cards from all group members into a single aggregated card. This allows the AI to consider all characters' descriptions, personalities, and scenarios when generating responses.

### Merging Process

The `getGroupCharacterCardsLazy()` function implements lazy evaluation of merged character fields.

```mermaid
graph TB
    Start["getGroupCharacterCardsLazy(groupId, characterId)"] --> CheckMode{"generation_mode != SWAP?"}
    CheckMode -->|No| ReturnNull["Return null<br/>(Fall back to single card)"]
    CheckMode -->|Yes| CreateLazy["Create lazy field object"]
    
    CreateLazy --> LazyDesc["description getter"]
    CreateLazy --> LazyPers["personality getter"]
    CreateLazy --> LazyScen["scenario getter"]
    CreateLazy --> LazyExam["mesExamples getter"]
    
    LazyDesc --> CollectDesc["collectField('Description')<br/>c => c.description"]
    LazyPers --> CollectPers["collectField('Personality')<br/>c => c.personality"]
    LazyScen --> CollectScen["collectField('Scenario')<br/>c => c.scenario"]
    LazyExam --> CollectExam["collectField('Example Messages')<br/>c => c.mes_example"]
    
    CollectDesc --> FilterMembers["For each member in group.members"]
    FilterMembers --> CheckDisabled{"member in<br/>disabled_members?"}
    CheckDisabled -->|Yes & mode != APPEND_DISABLED| Skip["Skip member"]
    CheckDisabled -->|No| Include["Include member"]
    
    Include --> GetChar["characters.find(x => x.avatar == member)"]
    GetChar --> ExtractField["Extract field value"]
    ExtractField --> ApplyTransform["replaceAndPrepareForJoin()"]
    
    ApplyTransform --> AddPrefix["Prepend generation_mode_join_prefix"]
    AddPrefix --> AddSuffix["Append generation_mode_join_suffix"]
    AddSuffix --> Transform["customTransform()<br/>Replace <FIELDNAME> macro<br/>Apply baseChatReplace()"]
    
    Transform --> Join["Join all values with \\n"]
    Join --> Return["Return merged string"]
    
    Skip --> FilterMembers
```

**Sources:** [public/script.js:73]()

---

## Depth Prompts in Groups

Groups aggregate depth prompts from all members when in APPEND or APPEND_DISABLED mode. The `getGroupDepthPrompts()` function handles this.

### Depth Prompt Aggregation

```mermaid
graph TD
    Start["getGroupDepthPrompts(groupId, characterId)"] --> CheckMode{"generation_mode == SWAP?"}
    CheckMode -->|Yes| ReturnEmpty["Return []<br/>(No aggregation in SWAP mode)"]
    CheckMode -->|No| Initialize["depthPrompts = []"]
    
    Initialize --> ForEach["For each member in group.members"]
    ForEach --> FindChar["characters.findIndex(x => x.avatar == member)"]
    FindChar --> ValidChar{"character exists?"}
    ValidChar -->|No| Skip["Log skip, continue"]
    
    ValidChar -->|Yes| CheckDisabled{"member in disabled_members<br/>&& characterId != index?"}
    CheckDisabled -->|Yes| Skip
    CheckDisabled -->|No| Extract["Extract depth_prompt data"]
    
    Extract --> Transform["baseChatReplace(text, null, character.name)"]
    Transform --> CheckEmpty{"text.trim()<br/>not empty?"}
    CheckEmpty -->|Yes| Push["depthPrompts.push({ text, depth, role })"]
    CheckEmpty -->|No| Skip
    
    Push --> ForEach
    Skip --> ForEach
    ForEach --> Done["Return depthPrompts[]"]
```

**Sources:** [public/script.js:74]()

---

## Group Chat Generation Flow

The following diagram maps the generation flow to actual code entities. For a detailed breakdown of `generateGroupWrapper`, activation strategies, and generation modes, see [Group Generation and Activation Strategies](#9.1).

```mermaid
graph TB
    UserAction["User Triggers Generation"] --> generateGroupWrapper["generateGroupWrapper()<br/>public/scripts/group-chats.js"]
    
    generateGroupWrapper --> CheckLock{"is_group_generating<br/>== true?"}
    CheckLock -->|Yes| Block["Block Generation"]
    CheckLock -->|No| SetLock["is_group_generating = true"]
    
    SetLock --> selectNextGroupMember["selectNextGroupMember()"]
    
    selectNextGroupMember --> CheckStrategy["Check<br/>activation_strategy"]
    
    CheckStrategy -->|NATURAL| naturalSelection["selectMemberNatural()"]
    CheckStrategy -->|LIST| listSelection["selectMemberList()"]
    CheckStrategy -->|MANUAL| manualSelection["User Selection UI"]
    CheckStrategy -->|POOLED| pooledSelection["selectMemberPooled()"]
    
    naturalSelection --> SetCharacter["setCharacterId()"]
    listSelection --> SetCharacter
    manualSelection --> SetCharacter
    pooledSelection --> SetCharacter
    
    SetCharacter --> Generate["Generate()<br/>public/script.js"]
    Generate --> ProcessMessage["addOneMessage()"]
    
    ProcessMessage --> CheckMode{"generation_mode"}
    CheckMode -->|SWAP| HandleSwap["deleteLastMessage()"]
    CheckMode -->|APPEND| HandleAppend["Append to chat"]
    
    HandleSwap --> SaveGroupChat["saveGroupChat()"]
    HandleAppend --> SaveGroupChat
    
    SaveGroupChat --> CheckAutoMode{"Auto Mode<br/>Enabled?"}
    CheckAutoMode -->|Yes| ScheduleNext["autoModeWorker<br/>setInterval"]
    CheckAutoMode -->|No| ReleaseLock["is_group_generating = false"]
```

**Sources:** [public/script.js:59-64](), [public/scripts/group-chats.js:110-117](), [public/scripts/group-chats.js:144-148]()

---

## Bookmarks and Branching

Group chats support Checkpoints (Bookmarks) and Branching, allowing users to save specific states of a conversation and return to them or create alternative timelines. For a detailed explanation of chat branching, checkpoints, and metadata, see [Bookmarks, Branching, and Checkpoints](#9.2).

### Branching Logic
When a branch is created from a specific message ID, the system creates a new chat file containing only messages up to that point.

```mermaid
graph LR
    MainChat["Main Group Chat<br/>(chat_metadata.main_chat)"] --> createBranch["createBranch(mesId)<br/>public/scripts/bookmarks.js"]
    createBranch --> Metadata["newMetadata = { main_chat: sessionName }"]
    Metadata --> Save["saveGroupBookmarkChat()"]
    Save --> NewFile["New .jsonl Chat File"]
    NewFile --> Extra["lastMes.extra.branches.push(name)"]
```

**Sources:** [public/scripts/bookmarks.js:186-212](), [public/scripts/group-chats.js:26]()

---

## UI Management and Member Coordination

The UI handles member management through filtering and selection blocks.

| Function | Role |
|----------|------|
| `groupCandidatesFilter` | `FilterHelper` for the available characters to add to a group [public/scripts/group-chats.js:137](). |
| `groupMembersFilter` | `FilterHelper` for the current members within a group [public/scripts/group-chats.js:138](). |
| `getGroupAvatar` | Retrieves the group's profile image or generates a collage [public/script.js:68](). |
| `renameGroupMember` | Synchronizes character name changes across group definitions [public/script.js:66](). |

**Sources:** [public/script.js:66-68](), [public/scripts/group-chats.js:137-138]()

---

## Code Entity Reference

### Key Constants and Enums
- `group_activation_strategy`: [public/scripts/group-chats.js:122-127]()
- `group_generation_mode`: [public/scripts/group-chats.js:129-133]()
- `DEFAULT_AUTO_MODE_DELAY`: [public/scripts/group-chats.js:135]()

### Important Functions
- `_save(group, reload)`: Persists group metadata to `/api/groups/edit` [public/scripts/group-chats.js:155-164]().
- `regenerateGroup()`: Deletes messages back to the last user/system entry and triggers new generation [public/script.js:63]().
- `validateGroup(group)`: Ensures members exist and removes duplicates [public/scripts/group-chats.js:218-245]().
- `setAutoModeWorker()`: Initializes the interval for automated chat flow [public/scripts/group-chats.js:144-148]().

**Sources:** [public/script.js:54-75](), [public/scripts/group-chats.js:1-2491](), [public/scripts/bookmarks.js:1-740]()

---

# Page: Group Generation and Activation Strategies

# Group Generation and Activation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>



This page details the group chat generation and activation mechanisms within SillyTavern. It covers the `generateGroupWrapper` function, various activation strategies (`NATURAL`, `LIST`, `MANUAL`, `POOLED`), generation modes (`SWAP`, `APPEND`), muting, and member management.

## Group Chat Overview

SillyTavern supports multi-character interactions through group chats. These chats allow multiple AI characters to participate in a conversation, offering dynamic and complex scenarios. The core logic for managing and generating responses in group chats resides in `public/scripts/group-chats.js` [public/scripts/group-chats.js]().

### Group Structure

A group chat is represented by a `Group` object, which contains:
*   `id`: A unique identifier for the group.
*   `name`: The display name of the group.
*   `members`: An array of character identifiers (avatars or names) participating in the group.
*   `activation_strategy`: Defines how characters are selected to generate responses.
*   `generation_mode`: Defines how new messages are added to the chat.
*   `auto_mode_delay`: Delay for automatic generation in auto-mode.
*   `muted`: A list of muted members.
*   `last_speaker`: The ID of the last character who spoke.

Sources:
* [public/scripts/group-chats.js:114-133]()

## Generation Process: `generateGroupWrapper`

The `generateGroupWrapper` function [public/scripts/group-chats.js:59,100]() is the central entry point for initiating AI generation in a group chat. It orchestrates the selection of the next speaker, prepares the prompt, and calls the underlying AI generation logic.

### Generation Flow

The process typically involves:
1.  **Determining the next speaker**: Based on the `activation_strategy` of the `selected_group` [public/scripts/group-chats.js:116]().
2.  **Preparing the prompt**: This involves gathering chat history, character definitions, and any relevant World Info.
3.  **Calling AI generation**: The selected character's prompt is sent to the configured AI model.
4.  **Processing the response**: The generated text is added to the chat, and the UI is updated.

### Regeneration

The `regenerateGroup` function [public/scripts/group-chats.js:63,104]() handles regenerating the last message in a group chat. It first removes the last message(s) from the chat history, then calls `generateGroupWrapper` to produce a new response [public/scripts/group-chats.js:167-187]().

Title: Group Chat Generation Flow
```mermaid
graph TD
    A[User Clicks Generate/Regenerate] --> B{Is Group Chat Active?};
    B -- Yes --> C{Call generateGroupWrapper()};
    B -- No --> D[Call Single Character Generate()];

    C --> C1{Determine Next Speaker};
    C1 --> C2{Prepare Prompt for Speaker};
    C2 --> C3[Send Prompt to AI Model];
    C3 --> C4[Receive AI Response];
    C4 --> C5{Process Response & Add to Chat};
    C5 --> C6[Update UI];

    subgraph Regeneration
        Regen[regenerateGroup()] --> R1{Get Last Message Generation ID};
        R1 --> R2{Remove Messages from Last Generation};
        R2 --> C;
    end

    style A fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style Regen fill:#bbf,stroke:#333,stroke-width:2px
```
Sources:
* [public/scripts/group-chats.js:167-187]()
* [public/scripts/group-chats.js:59]()
* [public/scripts/group-chats.js:63]()

## Activation Strategies

The `group_activation_strategy` enum [public/scripts/group-chats.js:122-127]() defines how the next character to speak in a group chat is selected.

### `NATURAL` (0)

In `NATURAL` mode, the system attempts to determine the next speaker based on the conversation flow and who has not spoken recently. This strategy aims for a more organic conversation.

### `LIST` (1)

`LIST` mode follows a predefined order of characters. The `members` array of the `Group` object dictates the speaking order. After the last character in the list speaks, the turn cycles back to the first character.

### `MANUAL` (2)

`MANUAL` mode requires explicit user intervention to select the next speaker. The user interface provides controls to choose which character generates the next response.

### `POOLED` (3)

`POOLED` mode selects the next speaker from an available pool of characters, often prioritizing those who haven't spoken recently or are relevant to the current context. This can involve a more complex scoring or selection algorithm.

Title: Group Activation Strategies
```mermaid
graph TD
    A[Start Group Generation] --> B{Group Activation Strategy?};

    B -- NATURAL --> C[AI determines next speaker based on context/recency];
    B -- LIST --> D[Follow predefined order in members list];
    B -- MANUAL --> E[User manually selects next speaker];
    B -- POOLED --> F[Select from available pool, potentially using scoring];

    C --> G[Generate Response];
    D --> G;
    E --> G;
    F --> G;
```
Sources:
* [public/scripts/group-chats.js:122-127]()

## Generation Modes

The `group_generation_mode` enum [public/scripts/group-chats.js:129-132]() dictates how new AI-generated messages are added to the chat history.

### `SWAP` (0)

In `SWAP` mode, if a character generates a response, it replaces the previous message from that same character. This is useful for iterative refinement or when only the latest response from a character is desired.

### `APPEND` (1)

`APPEND` mode adds each new AI-generated message to the end of the chat history, regardless of who spoke last. This creates a continuous conversation flow.

### `APPEND_DISABLED` (2)

This mode is similar to `APPEND` but might have specific conditions where appending is temporarily disabled or restricted, possibly for internal system states or specific UI interactions.

## Muting and Member Management

Group chats allow for dynamic management of members, including muting characters.

### Muting

Muted characters are stored in the `muted` array within the `Group` object. When `hideMutedSprites` [public/scripts/group-chats.js:112]() is enabled, the avatars of muted characters are hidden in the UI. Muted characters typically do not participate in AI generation.

### Member Management

The `validateGroup` function [public/scripts/group-chats.js:217-227]() ensures that all members listed in a group still exist as valid characters. If a character is no longer found, they are removed from the group, and a warning is displayed. This prevents errors from orphaned character references.

Sources:
* [public/scripts/group-chats.js:112]()
* [public/scripts/group-chats.js:217-227]()

## Data Flow and Persistence

Group chat data, including members, activation strategy, and generation mode, is stored and retrieved from the server.

### Saving Group Chats

The `_save` function [public/scripts/group-chats.js:155-164]() sends the `Group` object to the `/api/groups/edit` endpoint for persistence. This function is debounced by `saveGroupDebounced` [public/scripts/group-chats.js:140]() to prevent excessive save operations.

### Loading Group Chats

Group chat messages are loaded using `loadGroupChat` [public/scripts/group-chats.js:195-211](), which fetches data from the `/api/chats/group/get` endpoint. The `getGroups` function [public/scripts/group-chats.js:58]() retrieves the list of available groups.

Title: Group Chat Data Persistence
```mermaid
graph TD
    A[Client-side Group Object] --> B{saveGroupDebounced(group)};
    B --> C[POST /api/groups/edit];
    C --> D[Server-side Group Storage];

    E[Client-side Request] --> F{loadGroupChat(chatId)};
    F --> G[POST /api/chats/group/get];
    G --> H[Server-side Chat Storage];
    H --> I[ChatFile Data];
    I --> E;

    J[Client-side Request] --> K{getGroups()};
    K --> L[GET /api/groups/list];
    L --> M[Server-side Group List];
    M --> N[Array of Group Objects];
    N --> J;
```
Sources:
* [public/scripts/group-chats.js:155-164]()
* [public/scripts/group-chats.js:140]()
* [public/scripts/group-chats.js:195-211]()
* [public/scripts/group-chats.js:58]()

## Auto-Mode

Group chats can operate in an auto-mode, where characters automatically generate responses after a set delay.

### `autoModeWorker`

The `autoModeWorker` [public/scripts/group-chats.js:139]() is a `setInterval` that periodically calls `groupChatAutoModeWorker` [public/scripts/group-chats.js:147](). The delay for this worker is configurable via `auto_mode_delay` [public/scripts/group-chats.js:147]() within the `Group` object, defaulting to `DEFAULT_AUTO_MODE_DELAY` (5 seconds) [public/scripts/group-chats.js:135]().

Sources:
* [public/scripts/group-chats.js:139]()
* [public/scripts/group-chats.js:147]()
* [public/scripts/group-chats.js:135]()

---

# Page: Bookmarks, Branching, and Checkpoints

# Bookmarks, Branching, and Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/chats.js](public/scripts/chats.js)
- [public/scripts/extensions/attachments/fandom-scrape.html](public/scripts/extensions/attachments/fandom-scrape.html)
- [public/scripts/extensions/attachments/files-dropped.html](public/scripts/extensions/attachments/files-dropped.html)
- [public/scripts/extensions/attachments/manager.html](public/scripts/extensions/attachments/manager.html)
- [public/scripts/extensions/attachments/manifest.json](public/scripts/extensions/attachments/manifest.json)
- [public/scripts/extensions/attachments/move-attachment.html](public/scripts/extensions/attachments/move-attachment.html)
- [public/scripts/extensions/attachments/style.css](public/scripts/extensions/attachments/style.css)
- [public/scripts/extensions/attachments/web-scrape.html](public/scripts/extensions/attachments/web-scrape.html)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/scrapers.js](public/scripts/scrapers.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)

</details>



This page details how SillyTavern manages chat history through branching, checkpoints, and bookmarks. It covers the underlying data structures, user interface elements, and the functions that enable users to explore alternative conversational paths and save specific chat states.

## Chat Branching

Chat branching allows users to explore different conversational outcomes from a specific point in a chat. When a branch is created, a snapshot of the chat up to a chosen message is saved as a new, independent chat session. This new session can then be modified without affecting the original chat.

The core function for creating a branch is `createBranch` [public/scripts/bookmarks.js:187-203](). This function takes a message ID (`mesId`) and an optional `swipeId` (to select a specific alternative response for that message) and generates a new chat.

### Implementation Details

1.  **Snapshot Creation**: The `getBranchChatSnapshot` function [public/scripts/bookmarks.js:172-184]() creates a deep clone of the `chat` array up to the specified `mesId`. If a `swipeId` is provided, `syncSwipeToMes` [public/scripts/bookmarks.js:179]() is used to ensure the selected swipe is part of the snapshot.
2.  **Metadata Generation**: A new `chat_metadata` object is created for the branched chat. This metadata includes a `main_chat` property, which stores the name of the parent chat, and a new `integrity` slug generated using `uuidv4` [public/scripts/bookmarks.js:201](). This `integrity` slug helps distinguish the branched chat from its parent.
3.  **Chat Saving**: The new chat snapshot and its metadata are saved as a new chat file. This process involves calling the `/api/chats/save` endpoint [public/script.js:11000-11007]() on the server.

### User Interface

The UI provides options to create branches from the chat interface. When a user creates a branch, they are essentially creating a new chat session that starts from a specific message of an existing chat.

## Checkpoints

Checkpoints are a specific type of bookmark that captures the entire current chat state. They are essentially named branches that allow users to return to a particular point in a conversation.

### Implementation Details

1.  **Naming**: When creating a checkpoint, the system suggests a name based on the current chat's name, appending "Checkpoint #" and an incrementing number to ensure uniqueness. This is handled by `getBookmarkName` [public/scripts/bookmarks.js:87-111](), which uses `getUniqueName` [public/scripts/bookmarks.js:98]() and `buildCheckpointName` [public/scripts/bookmarks.js:90-95]() to generate a suitable name.
2.  **Saving**: The `createNewBookmark` function [public/scripts/bookmarks.js:163]() is responsible for saving the current chat as a checkpoint. It calls `createBranch` internally, effectively making a checkpoint a branch of the current chat.
3.  **Metadata**: Checkpoints also utilize the `chat_metadata.main_chat` property to link them back to their parent chat. The `getMainChatName` function [public/scripts/bookmarks.js:113-127]() helps retrieve the name of the original chat from which the checkpoint was created.

### User Interface

The "New Bookmark" button [public/scripts/bookmarks.js:141, 149]() allows users to create a checkpoint of the current chat. If the user is currently in a branched chat (i.e., `chat_metadata.main_chat` is set), an "Back to Main" button [public/scripts/bookmarks.js:139, 147]() becomes visible, allowing them to return to the parent chat.

## Bookmarks Metadata

Bookmarks, including checkpoints and branches, rely on specific metadata stored within the chat session to maintain their relationships.

### `chat_metadata` Object

The `chat_metadata` object [public/script.js:51]() is a crucial component for managing branched chats and checkpoints. It stores information about the current chat session, including:

*   `main_chat`: This property stores the name of the parent chat if the current chat is a branch or checkpoint. This allows the system to identify the origin of a branched conversation.
*   `integrity`: A unique identifier (`uuidv4` [public/scripts/utils.js:174]()) for the chat session. This is particularly important for distinguishing branched chats from their parents, as they might otherwise have similar names.

### Data Flow for Bookmarks

```mermaid
graph TD
    A[User Action: Create Checkpoint/Branch] --> B{Is current chat a branch?}
    B -- Yes --> C[Get main_chat name from chat_metadata]
    B -- No --> D[Use current chat name as base]
    C --> E[Generate unique name for new chat]
    D --> E
    E --> F[Call createBranch(mesId, swipeId)]
    F --> G[getBranchChatSnapshot(mesId, swipeId)]
    G --> H[Deep clone chat history up to mesId]
    H -- If swipeId provided --> I[syncSwipeToMes to select specific swipe]
    I --> J[New Chat Snapshot]
    J --> K[Generate new chat_metadata]
    K -- Set main_chat --> E
    K -- Set new integrity (uuidv4) --> K
    K --> L[Save new chat snapshot and metadata to server]
    L --> M[New Chat Session Created]
    M --> N[Update UI: Show "Back to Main" if applicable]
```

Title: "Bookmark and Branch Creation Data Flow"
Sources:
- public/scripts/bookmarks.js:187-203
- public/scripts/bookmarks.js:172-184
- public/scripts/bookmarks.js:179
- public/scripts/bookmarks.js:201
- public/scripts/bookmarks.js:87-111
- public/scripts/bookmarks.js:98
- public/scripts/bookmarks.js:90-95
- public/scripts/bookmarks.js:163
- public/scripts/bookmarks.js:113-127
- public/script.js:51
- public/scripts/utils.js:174

## Forked Chats and Parent Sessions

When a chat is forked (either as a branch or a checkpoint), the new chat session maintains a link to its parent session through the `main_chat` metadata. This relationship is crucial for navigation and understanding the chat's history.

### Relationship Management

*   **`main_chat`**: As described above, this metadata field explicitly stores the name of the original chat. This allows the system to identify that the current chat is a derivative.
*   **`integrity`**: Each chat, including forked ones, has a unique `integrity` UUID. This ensures that even if two forked chats have similar names or content, they are distinct entities in the storage system.

### Navigating Between Parent and Forked Chats

The UI dynamically adjusts based on whether the user is in a main chat or a forked chat.

*   If `chat_metadata.main_chat` is present, it indicates the user is in a forked chat. The "Back to Main" button [public/scripts/bookmarks.js:139, 147]() becomes visible, allowing the user to return to the parent chat.
*   If `chat_metadata.main_chat` is not present, the user is in a main chat. The "New Bookmark" button [public/scripts/bookmarks.js:141, 149]() is available to create new branches or checkpoints.

```mermaid
classDiagram
    class ChatMessage {
        +string name
        +string text
        +boolean is_user
        +boolean is_system
        +object extra
        +string extra.gen_id
    }

    class ChatMetadata {
        +string main_chat
        +string integrity
    }

    class ChatSession {
        +ChatMessage[] chat
        +ChatMetadata chat_metadata
        +string sessionName
        +string this_chid
        +Character[] characters
        +Group[] groups
    }

    class Character {
        +string avatar
        +string name
        +string chat
    }

    class Group {
        +string id
        +string[] chats
        +string auto_mode_delay
        +GroupMember[] members
    }

    class GroupMember {
        +string avatar
        +string name
    }

    ChatSession "1" *-- "0..*" ChatMessage : contains
    ChatSession "1" *-- "1" ChatMetadata : has
    ChatSession "1" -- "1" Character : current_character
    ChatSession "1" -- "0..1" Group : current_group

    Character "1" -- "0..*" ChatSession : owns_main_chats
    Group "1" -- "0..*" ChatSession : owns_group_chats

    ChatMetadata "1" -- "0..1" ChatSession : main_chat_ref

    function createBranch(mesId, swipeId)
    function getBranchChatSnapshot(mesId, swipeId)
    function syncSwipeToMes(swipeId, message)
    function getBookmarkName(options)
    function buildCheckpointName(name, i)
    function getUniqueName(baseName, isTakenFn, options)
    function getMainChatName()
    function showBookmarksButtons()

    createBranch --> getBranchChatSnapshot
    getBranchChatSnapshot --> syncSwipeToMes
    createBranch --> ChatMetadata : new integrity
    createBranch --> ChatMetadata : main_chat
    createBranch --> ChatSession : new session
    getBookmarkName --> buildCheckpointName
    getBookmarkName --> getUniqueName
    getMainChatName --> ChatMetadata
    showBookmarksButtons --> ChatMetadata
    showBookmarksButtons --> Character
    showBookmarksButtons --> Group
```

Title: "Class Diagram for Chat Branching and Bookmarks"
Sources:
- public/scripts/bookmarks.js:187-203
- public/scripts/bookmarks.js:172-184
- public/scripts/bookmarks.js:179
- public/scripts/bookmarks.js:87-111
- public/scripts/bookmarks.js:90-95
- public/scripts/bookmarks.js:98
- public/scripts/bookmarks.js:113-127
- public/scripts/bookmarks.js:130-155
- public/script.js:51
- public/script.js:66
- public/script.js:17
- public/scripts/group-chats.js:114
- public/scripts/group-chats.js:122
- public/scripts/group-chats.js:123
- public/scripts/group-chats.js:124
- public/scripts/group-chats.js:125
- public/scripts/group-chats.js:126
- public/scripts/group-chats.js:127
- public/scripts/group-chats.js:128
- public/scripts/group-chats.js:129
- public/scripts/group-chats.js:130
- public/scripts/group-chats.js:131
- public/scripts/group-chats.js:132
- public/scripts/group-chats.js:133
- public/scripts/group-chats.js:134
- public/scripts/group-chats.js:135
- public/scripts/group-chats.js:136
- public/scripts/group-chats.js:137
- public/scripts/group-chats.js:138
- public/scripts/group-chats.js:139
- public/scripts/group-chats.js:140
- public/scripts/group-chats.js:141
- public/scripts/group-chats.js:142
- public/scripts/group-chats.js:143
- public/scripts/group-chats.js:144
- public/scripts/group-chats.js:145
- public/scripts/group-chats.js:146
- public/scripts/group-chats.js:147
- public/scripts/group-chats.js:148
- public/scripts/group-chats.js:149
- public/scripts/group-chats.js:150
- public/scripts/group-chats.js:151
- public/scripts/group-chats.js:152
- public/scripts/group-chats.js:153
- public/scripts/group-chats.js:154
- public/scripts/group-chats.js:155
- public/scripts/group-chats.js:156
- public/scripts/group-chats.js:157
- public/scripts/group-chats.js:158
- public/scripts/group-chats.js:159
- public/scripts/group-chats.js:160
- public/scripts/group-chats.js:161
- public/scripts/group-chats.js:162
- public/scripts/group-chats.js:163
- public/scripts/group-chats.js:164
- public/scripts/group-chats.js:165
- public/scripts/group-chats.js:166
- public/scripts/group-chats.js:167
- public/scripts/group-chats.js:168
- public/scripts/group-chats.js:169
- public/scripts/group-chats.js:170
- public/scripts/group-chats.js:171
- public/scripts/group-chats.js:172
- public/scripts/group-chats.js:173
- public/scripts/group-chats.js:174
- public/scripts/group-chats.js:175
- public/scripts/group-chats.js:176
- public/scripts/group-chats.js:177
- public/scripts/group-chats.js:178
- public/scripts/group-chats.js:179
- public/scripts/group-chats.js:180
- public/scripts/group-chats.js:181
- public/scripts/group-chats.js:182
- public/scripts/group-chats.js:183
- public/scripts/group-chats.js:184
- public/scripts/group-chats.js:185
- public/scripts/group-chats.js:186
- public/scripts/group-chats.js:187
- public/scripts/group-chats.js:188
- public/scripts/group-chats.js:189
- public/scripts/group-chats.js:190
- public/scripts/group-chats.js:191
- public/scripts/group-chats.js:192
- public/scripts/group-chats.js:193
- public/scripts/group-chats.js:194
- public/scripts/group-chats.js:195
- public/scripts/group-chats.js:196
- public/scripts/group-chats.js:197
- public/scripts/group-chats.js:198
- public/scripts/group-chats.js:199
- public/scripts/group-chats.js:200
- public/scripts/group-chats.js:201
- public/scripts/group-chats.js:202
- public/scripts/group-chats.js:203
- public/scripts/group-chats.js:204
- public/scripts/group-chats.js:205
- public/scripts/group-chats.js:206
- public/scripts/group-chats.js:207
- public/scripts/group-chats.js:208
- public/scripts/group-chats.js:209
- public/scripts/group-chats.js:210
- public/scripts/group-chats.js:211
- public/scripts/group-chats.js:212
- public/scripts/group-chats.js:213
- public/scripts/group-chats.js:214
- public/scripts/group-chats.js:215
- public/scripts/group-chats.js:216
- public/scripts/group-chats.js:217
- public/scripts/group-chats.js:218
- public/scripts/group-chats.js:219
- public/scripts/group-chats.js:220
- public/scripts/group-chats.js:221
- public/scripts/group-chats.js:222
- public/scripts/group-chats.js:223
- public/scripts/group-chats.js:224
- public/scripts/group-chats.js:225
- public/scripts/group-chats.js:226
- public/scripts/group-chats.js:227
- public/scripts/group-chats.js:110
- public/scripts/group-chats.js:111
- public/scripts/group-chats.js:112
- public/scripts/group-chats.js:113
- public/scripts/group-chats.js:114
- public/scripts/group-chats.js:115
- public/scripts/group-chats.js:116
- public/scripts/group-chats.js:117
- public/scripts/group-chats.js:118
- public/scripts/group-chats.js:119
- public/scripts/group-chats.js:120
- public/scripts/group-chats.js:121
- public/scripts/group-chats.js:91
- public/scripts/group-chats.js:92
- public/scripts/group-chats.js:93
- public/scripts/group-chats.js:94
- public/scripts/group-chats.js:95
- public/scripts/group-chats.js:96
- public/scripts/group-chats.js:97
- public/scripts/group-chats.js:98
- public/scripts/group-chats.js:99
- public/scripts/group-chats.js:100
- public/scripts/group-chats.js:101
- public/scripts/group-chats.js:102
- public/scripts/group-chats.js:103
- public/scripts/group-chats.js:104
- public/scripts/group-chats.js:105
- public/scripts/group-chats.js:106
- public/scripts/group-chats.js:107
- public/scripts/group-chats.js:108
- public/scripts/group-chats.js:109
- public/scripts/group-chats.js:27
- public/scripts/group-chats.js:28
- public/scripts/group-chats.js:29
- public/scripts/group-chats.js:30
- public/scripts/group-chats.js:31
- public/scripts/group-chats.js:32
- public/scripts/group-chats.js:33
- public/scripts/group-chats.js:34
- public/scripts/group-chats.js:35
- public/scripts/group-chats.js:36
- public/scripts/group-chats.js:37
- public/scripts/group-chats.js:38
- public/scripts/group-chats.js:39
- public/scripts/group-chats.js:40
- public/scripts/group-chats.js:41
- public/scripts/group-chats.js:42
- public/scripts/group-chats.js:43
- public/scripts/group-chats.js:44
- public/scripts/group-chats.js:45
- public/scripts/group-chats.js:46
- public/scripts/group-chats.js:47
- public/scripts/group-chats.js:48
- public/scripts/group-chats.js:49
- public/scripts/group-chats.js:50
- public/scripts/group-chats.js:51
- public/scripts/group-chats.js:52
- public/scripts/group-chats.js:53
- public/scripts/group-chats.js:54
- public/scripts/group-chats.js:55
- public/scripts/group-chats.js:56
- public/scripts/group-chats.js:57
- public/scripts/group-chats.js:58
- public/scripts/group-chats.js:59
- public/scripts/group-chats.js:60
- public/scripts/group-chats.js:61
- public/scripts/group-chats.js:62
- public/scripts/group-chats.js:63
- public/scripts/group-chats.js:64
- public/scripts/group-chats.js:65
- public/scripts/group-chats.js:66
- public/scripts/group-chats.js:67
- public/scripts/group-chats.js:68
- public/scripts/group-chats.js:69
- public/scripts/group-chats.js:70
- public/scripts/group-chats.js:71
- public/scripts/group-chats.js:72
- public/scripts/group-chats.js:73
- public/scripts/group-chats.js:74
- public/scripts/group-chats.js:75
- public/scripts/group-chats.js:76
- public/scripts/group-chats.js:77
- public/scripts/group-chats.js:78
- public/scripts/group-chats.js:79
- public/scripts/group-chats.js:80
- public/scripts/group-chats.js:81
- public/scripts/group-chats.js:82
- public/scripts/group-chats.js:83
- public/scripts/group-chats.js:84
- public/scripts/group-chats.js:85
- public/scripts/group-chats.js:86
- public/scripts/group-chats.js:87
- public/scripts/group-chats.js:88
- public/scripts/group-chats.js:89
- public/scripts/group-chats.js:90
- public/scripts/group-chats.js:113
- public/scripts/group-chats.js:114
- public/scripts/group-chats.js:115
- public/scripts/group-chats.js:116
- public/scripts/group-chats.js:117
- public/scripts/group-chats.js:118
- public/scripts/group-chats.js:119
- public/scripts/group-chats.js:120
- public/scripts/group-chats.js:121
- public/scripts/group-chats.js:122
- public/scripts/group-chats.js:123
- public/scripts/group-chats.js:124
- public/scripts/group-chats.js:125
- public/scripts/group-chats.js:126
- public/scripts/group-chats.js:127
- public/scripts/group-chats.js:128
- public/scripts/group-chats.js:129
- public/scripts/group-chats.js:130
- public/scripts/group-chats.js:131
- public/scripts/group-chats.js:132
- public/scripts/group-chats.js:133
- public/scripts/group-chats.js:134
- public/scripts/group-chats.js:135
- public/scripts/group-chats.js:136
- public/scripts/group-chats.js:137
- public/scripts/group-chats.js:138
- public/scripts/group-chats.js:139
- public/scripts/group-chats.js:140
- public/scripts/group-chats.js:141
- public/scripts/group-chats.js:142
- public/scripts/group-chats.js:143
- public/scripts/group-chats.js:144
- public/scripts/group-chats.js:145
- public/scripts/group-chats.js:146
- public/scripts/group-chats.js:147
- public/scripts/group-chats.js:148
- public/scripts/group-chats.js:149
- public/scripts/group-chats.js:150
- public/scripts/group-chats.js:151
- public/scripts/group-chats.js:152
- public/scripts/group-chats.js:153
- public/scripts/group-chats.js:154
- public/scripts/group-chats.js:155
- public/scripts/group-chats.js:156
- public/scripts/group-chats.js:157
- public/scripts/group-chats.js:158
- public/scripts/group-chats.js:159
- public/scripts/group-chats.js:160
- public/scripts/group-chats.js:161
- public/scripts/group-chats.js:162
- public/scripts/group-chats.js:163
- public/scripts/group-chats.js:164
- public/scripts/group-chats.js:165
- public/scripts/group-chats.js:166
- public/scripts/group-chats.js:167
- public/scripts/group-chats.js:168
- public/scripts/group-chats.js:169
- public/scripts/group-chats.js:170
- public/scripts/group-chats.js:171
- public/scripts/group-chats.js:172
- public/scripts/group-chats.js:173
- public/scripts/group-chats.js:174
- public/scripts/group-chats.js:175
- public/scripts/group-chats.js:176
- public/scripts/group-chats.js:177
- public/scripts/group-chats.js:178
- public/scripts/group-chats.js:179
- public/scripts/group-chats.js:180
- public/scripts/group-chats.js:181
- public/scripts/group-chats.js:182
- public/scripts/group-chats.js:183
- public/scripts/group-chats.js:184
- public/scripts/group-chats.js:185
- public/scripts/group-chats.js:186
- public/scripts/group-chats.js:187
- public/scripts/group-chats.js:188
- public/scripts/group-chats.js:189
- public/scripts/group-chats.js:190
- public/scripts/group-chats.js:191
- public/scripts/group-chats.js:192
- public/scripts/group-chats.js:193
- public/scripts/group-chats.js:194
- public/scripts/group-chats.js:195
- public/scripts/group-chats.js:196
- public/scripts/group-chats.js:197
- public/scripts/group-chats.js:198
- public/scripts/group-chats.js:199
- public/scripts/group-chats.js:200
- public/scripts/group-chats.js:201
- public/scripts/group-chats.js:202
- public/scripts/group-chats.js:203
- public/scripts/group-chats.js:204
- public/scripts/group-chats.js:205
- public/scripts/group-chats.js:206
- public/scripts/group-chats.js:207
- public/scripts/group-chats.js:208
- public/scripts/group-chats.js:209
- public/scripts/group-chats.js:210
- public/scripts/group-chats.js:211
- public/scripts/group-chats.js:212
- public/scripts/group-chats.js:213
- public/scripts/group-chats.js:214
- public/scripts/group-chats.js:215
- public/scripts/group-chats.js:216
- public/scripts/group-chats.js:217
- public/scripts/group-chats.js:218
- public/scripts/group-chats.js:219
- public/scripts/group-chats.js:220
- public/scripts/group-chats.js:221
- public/scripts/group-chats.js:222
- public/scripts/group-chats.js:223
- public/scripts/group-chats.js:224
- public/scripts/group-chats.js:225
- public/scripts/group-chats.js:226
- public/scripts/group-chats.js:227
- public/scripts/group-chats.js:110
- public/scripts/group-chats.js:111
- public/scripts/group-chats.js:112
- public/scripts/group-chats.js:113
- public/scripts/group-chats.js:114
- public/scripts/group-chats.js:115
- public/scripts/group-chats.js:116
- public/scripts/group-chats.js:117
- public/scripts/group-chats.js:118
- public/scripts/group-chats.js:119
- public/scripts/group-chats.js:120
- public/scripts/group-chats.js:121
- public/scripts/group-chats.js:91
- public/scripts/group-chats.js:92
- public/scripts/group-chats.js:93
- public/scripts/group-chats.js:94
- public/scripts/group-chats.js:95
- public/scripts/group-chats.js:96
- public/scripts/group-chats.js:97
- public/scripts/group-chats.js:98
- public/scripts/group-chats.js:99
- public/scripts/group-chats.js:100
- public/scripts/group-chats.js:101
- public/scripts/group-chats.js:102
- public/scripts/group-chats.js:103
- public/scripts/group-chats.js:104
- public/scripts/group-chats.js:105
- public/scripts/group-chats.js:106
- public/scripts/group-chats.js:107
- public/scripts/group-chats.js:108
- public/scripts/group-chats.js:109
- public/scripts/group-chats.js:27
- public/scripts/group-chats.js:28
- public/scripts/group-chats.js:29
- public/scripts/group-chats.js:30
- public/scripts/group-chats.js:31
- public/scripts/group-chats.js:32
- public/scripts/group-chats.js:33
- public/scripts/group-chats.js:34
- public/scripts/group-chats.js:35
- public/scripts/group-chats.js:36
- public/scripts/group-chats.js:37
- public/scripts/group-chats.js:38
- public/scripts/group-chats.js:39
- public/scripts/group-chats.js:40
- public/scripts/group-chats.js:41
- public/scripts/group-chats.js:42
- public/scripts/group-chats.js:43
- public/scripts/group-chats.js:44
- public/scripts/group-chats.js:45
- public/scripts/group-chats.js:46
- public/scripts/group-chats.js:47
- public/scripts/group-chats.js:48
- public/scripts/group-chats.js:49
- public/scripts/group-chats.js:50
- public/scripts/group-chats.js:51
- public/scripts/group-chats.js:52
- public/scripts/group-chats.js:53
- public/scripts/group-chats.js:54
- public/scripts/group-chats.js:55
- public/scripts/group-chats.js:56
- public/scripts/group-chats.js:57
- public/scripts/group-chats.js:58
- public/scripts/group-chats.js:59
- public/scripts/group-chats.js:60
- public/scripts/group-chats.js:61
- public/scripts/group-chats.js:62
- public/scripts/group-chats.js:63
- public/scripts/group-chats.js:64
- public/scripts/group-chats.js:65
- public/scripts/group-chats.js:66
- public/scripts/group-chats.js:67
- public/scripts/group-chats.js:68
- public/scripts/group-chats.js:69
- public/scripts/group-chats.js:70
- public/scripts/group-chats.js:71
- public/scripts/group-chats.js:72
- public/scripts/group-chats.js:73
- public/scripts/group-chats.js:74
- public/scripts/group-chats.js:75
- public/scripts/group-chats.js:76
- public/scripts/group-chats.js:77
- public/scripts/group-chats.js:78
- public/scripts/group-chats.js:79
- public/scripts/group-chats.js:80
- public/scripts/group-chats.js:81
- public/scripts/group-chats.js:82
- public/scripts/group-chats.js:83
- public/scripts/group-chats.js:84
- public/scripts/group-chats.js:85
- public/scripts/group-chats.js:86
- public/scripts/group-chats.js:87
- public/scripts/group-chats.js:88
- public/scripts/group-chats.js:89
- public/scripts/group-chats.js:90

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.cjs](.eslintrc.cjs)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [default/config.yaml](default/config.yaml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/global.d.ts](public/global.d.ts)
- [public/jsconfig.json](public/jsconfig.json)
- [public/lib.js](public/lib.js)
- [server.js](server.js)

</details>



This guide provides technical resources for developers contributing to or extending SillyTavern. It covers development environment setup, project structure, coding standards, build systems, and development workflows. For creating custom extensions, see [Extension Development Guide](#10.2). For adding new backend endpoints, see [Backend API Development](#10.3).

---

## Prerequisites

**Required Software:**
- **Node.js** >= 20.0.0 (specified in [package.json:101]())
- **npm** (included with Node.js)
- **Git** (for version control and repository management)

**Optional Runtimes:**
SillyTavern supports alternative JavaScript runtimes via specific npm scripts:
- **Deno** - Run with `npm run start:deno` ([package.json:125]())
- **Bun** - Run with `npm run start:bun` ([package.json:126]())

**Development Tools:**
- **ESLint** - Code linting and static analysis ([.eslintrc.cjs:1-129]())
- **TypeScript** - Provided via JSDoc and global definitions ([public/global.d.ts:1-247]())
- **Webpack** - Bundles client-side libraries ([package.json:93]())

Sources: [package.json:93-101](), [.eslintrc.cjs:1-129](), [public/global.d.ts:1-247]()

---

## Project Structure

This is a high-level overview of the repository organization. For a deep dive into directory layout and the build system, see [Project Structure and Build System](#10.1).

**System Architecture Diagram:**

```mermaid
graph TB
    subgraph "Server_Space_(Node.js_/_ESM)"
        ["server.js"]
        ["src/server-global.js"]
        ["src/server-init.js"]
        ["src/endpoints/"]
    end
    
    subgraph "Client_Space_(Browser_/_jQuery)"
        ["public/index.html"]
        ["public/lib.js"]
        ["public/global.d.ts"]
        ["public/scripts/"]
    end

    subgraph "Dependency_Space"
        ["package.json"]
        ["node_modules/"]
    end

    ["server.js"] --> ["src/endpoints/"]
    ["src/server-global.js"] --> ["server.js"]
    ["src/server-init.js"] -- "Initializes" --> ["Dependency_Space"]
    
    ["public/index.html"] --> ["public/scripts/"]
    ["public/scripts/"] --> ["public/lib.js"]
    ["public/global.d.ts"] -- "Type_Hinting" --> ["public/scripts/"]
    
    ["public/scripts/"] -- "XHR/Fetch" --> ["src/endpoints/"]
```

**Key Code Entities:**

| Entity | Role | Location |
|--------|------|----------|
| `SillyTavern.getContext` | Main client-side state accessor | [public/global.d.ts:177]() |
| `initLibraryShims` | Exposes bundled libs to `window` for legacy extensions | [public/lib.js:34-82]() |
| `ChatMessage` | Interface defining message structure | [public/global.d.ts:66-81]() |
| `MediaAttachment` | Props for multimodal message attachments | [public/global.d.ts:130-137]() |
| `server-init.js` | Logic for first-time setup and initialization | [package.json:120]() |

Sources: [public/lib.js:34-82](), [public/global.d.ts:66-177](), [package.json:120]()

---

## Development Workflow

### Initial Setup

1. **Clone and Install:**
   ```bash
   git clone https://github.com/SillyTavern/SillyTavern.git
   npm install
   ```

2. **Run Development Server:**
   ```bash
   npm start              # Standard startup (server.js) [package.json:121]
   npm run debug          # Node.js --inspect mode for debugging [package.json:122]
   ```

### Code Standards
The project enforces strict ESLint rules defined in [.eslintrc.cjs](). 
- **Indentation:** 4 spaces ([.eslintrc.cjs:91]())
- **Quotes:** Single quotes ([.eslintrc.cjs:89]())
- **Semicolons:** Required ([.eslintrc.cjs:90]())
- **Environment Specifics:** Node.js for `src/` and Browser/jQuery for `public/` ([.eslintrc.cjs:18-54]())
- **Type Checking:** Use `checkJs: true` in [public/jsconfig.json:3]().

Sources: [package.json:121-122](), [.eslintrc.cjs:89-91](), [public/jsconfig.json:3]()

---

## Extension and Backend Integration

SillyTavern is designed to be highly extensible. Developers can add functionality through two primary paths:

### Frontend Extensions
Extensions reside in `public/scripts/extensions/`. They utilize the core API to hook into the application lifecycle.
- **Library Shims:** Common libraries like `lodash`, `Fuse`, and `DOMPurify` are exposed globally for compatibility ([public/lib.js:34-82]()).
- **Global Types:** Extensions should reference `public/global.d.ts` for type safety ([public/global.d.ts:1-247]()).
- **Quick Reply API:** Specialized API for the Quick Reply system ([public/global.d.ts:4, 174]()).

For details, see [Extension Development Guide](#10.2).

### Backend Endpoints
The server uses Express routers to handle API requests. 
- **ESM Modules:** The backend uses `"type": "module"` ([package.json:112]()).
- **Binary Entry:** The package can be installed globally using `src/server-global.js` as the bin entry ([package.json:134]()).
- **Initialization:** Server-side init logic is handled via `src/server-init.js` ([package.json:120]()).

For details, see [Backend API Development](#10.3).

---

## Testing and CI Infrastructure

SillyTavern maintains a test suite and automated GitHub Workflows to ensure stability and code quality.

**Natural Language to Code Mapping:**

```mermaid
graph LR
    subgraph "Testing_Context"
        ["Linter"]
        ["Unit_Tests"]
        ["CI_Automation"]
    end

    subgraph "Code_Entities"
        ["npm_run_lint"]
        ["package.json:_devDependencies"]
        [".eslintrc.cjs"]
        [".github/workflows/"]
    end

    ["Linter"] --- ["npm_run_lint"]
    ["npm_run_lint"] --- [".eslintrc.cjs"]
    ["Unit_Tests"] --- ["package.json:_devDependencies"]
    ["CI_Automation"] --- [".github/workflows/"]
```

**Testing Commands:**
- **Linting:** `npm run lint` ([package.json:128]())
- **Fixing:** `npm run lint:fix` ([package.json:129]())
- **Dev Dependencies:** Includes `eslint-plugin-jest` and `eslint-plugin-playwright` for testing frameworks ([package.json:170-172]()).

**CI Workflows:**
- **Pull Request Manager:** Automates labeling and management of PRs ([.github/workflows/pr-auto-manager.yml:1-18]()).
- **Docker Publish:** Automatically builds images for releases and staging ([.github/workflows/docker-publish.yml:1-16]()).
- **Stale Manager:** Automatically handles inactive issues and PRs ([.github/workflows/job-close-stale.yml:1-7]()).

For details, see [Testing Infrastructure](#10.4).

Sources: [package.json:128-172](), [.github/workflows/pr-auto-manager.yml:1-18](), [.github/workflows/docker-publish.yml:1-16](), [.github/workflows/job-close-stale.yml:1-7]()

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.eslintrc.cjs](.eslintrc.cjs)
- [.gemini/config.yaml](.gemini/config.yaml)
- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [default/config.yaml](default/config.yaml)
- [docker/build-lib.js](docker/build-lib.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [public/global.d.ts](public/global.d.ts)
- [public/jsconfig.json](public/jsconfig.json)
- [public/lib.js](public/lib.js)
- [server.js](server.js)
- [src/electron/package-lock.json](src/electron/package-lock.json)
- [src/electron/package.json](src/electron/package.json)
- [src/electron/start.sh](src/electron/start.sh)
- [src/middleware/webpack-serve.js](src/middleware/webpack-serve.js)
- [webpack.config.js](webpack.config.js)

</details>



This document describes the package management configuration, directory organization, dependency architecture, and build tooling in SillyTavern. It covers npm configuration, dependency categories, runtime bundling with Webpack, Docker containerization, and development quality systems.

---

## Overview and Package Configuration

SillyTavern is a Node.js application configured as an ES module (`"type": "module"`) [package.json:112](). It requires Node.js version 20 or higher [package.json:101-102](). The project provides a global CLI binary named `sillytavern` which resolves to `src/server-global.js` [package.json:133-135]().

**Key Configuration Properties:**

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `"sillytavern"` | Package identifier [package.json:111]() |
| `version` | `"1.19.0"` | Current release version [package.json:118]() |
| `main` | `"server.js"` | Primary entry point [package.json:140]() |
| `license` | `"AGPL-3.0"` | Open source license [package.json:113]() |

The package configuration includes specific dependency overrides to enforce compatibility for nested dependencies:
- `vectra` → `openai: ^4.17.0` [package.json:104-106]()
- `node-fetch` → `whatwg-url: ^14.0.0` [package.json:107-109]()

Sources: [package.json:1-175](), [package-lock.json:1-163]()

---

## npm Scripts and Workflow

The `scripts` section defines execution modes for various environments and development utilities [package.json:119-132]().

### Primary Execution Scripts
- `npm run init`: Runs the server initialization script `src/server-init.js` [package.json:120]().
- `npm start`: Standard startup via `node server.js` [package.json:121]().
- `npm run debug`: Starts with the V8 inspector enabled for debugging via `node --inspect` [package.json:122]().
- `npm run start:global`: Starts with the `--global` flag for network-wide access [package.json:123]().
- `npm run start:no-csrf`: Disables CSRF protection for specific troubleshooting via `--disableCsrf` [package.json:127]().

### Alternative Runtimes
- `npm run start:electron`: Launches the desktop application wrapper [package.json:124]().
- `npm run start:deno`: Runs via Deno with necessary security permissions (`--allow-run`, `--allow-net`, etc.) [package.json:125]().
- `npm run start:bun`: Runs via the Bun runtime [package.json:126]().

### Maintenance and Plugins
- `npm run plugins:update` / `plugins:install`: Utilities for managing the plugin system [package.json:130-131]().
- `npm run lint`: Runs ESLint across `src`, `public`, and root directories [package.json:128]().
- `npm run lint:fix`: Automatically fixes linting errors where possible [package.json:129]().

Sources: [package.json:119-132]()

---

## Dependency Architecture

Dependencies are categorized by their role in the client-server architecture.

### Server-Side Dependencies
- **Web Framework**: `express` [package.json:51](), `body-parser` [package.json:35](), `compression` [package.json:41](), `cors` [package.json:44](), `cookie-parser` [package.json:42]().
- **Security**: `helmet` [package.json:57](), `csrf-sync` [package.json:46](), `cookie-session` [package.json:43](), `rate-limiter-flexible` [package.json:81]().
- **AI/Tokenization/RAG**: `tiktoken` [package.json:89](), `sillytavern-transformers` [package.json:86](), `@agnai/sentencepiece-js` [package.json:4](), `vectra` [package.json:91]().
- **Storage/Files**: `node-persist` [package.json:76](), `archiver` [package.json:33](), `write-file-atomic` [package.json:94](), `multer` [package.json:74]().
- **Image Handling**: Extensive `jimp` suite for WASM-based image processing including AVIF, WebP, JPEG, and PNG [package.json:7-28]().

### Client-Side Libraries (Bundled)
These are managed in `public/lib.js` and bundled by Webpack:
- **Utilities**: `lodash` [public/lib.js:5](), `moment` [public/lib.js:17](), `fuse.js` [public/lib.js:6](), `chalk` [public/lib.js:23]().
- **UI/DOM**: `dompurify` [public/lib.js:7](), `morphdom` [public/lib.js:21](), `slidetoggle` [public/lib.js:22](), `@popperjs/core` [public/lib.js:19]().
- **Parsing/Logic**: `showdown` [public/lib.js:16](), `handlebars` [public/lib.js:10](), `yaml` [public/lib.js:24](), `chevrotain` [public/lib.js:25](), `seedrandom` [public/lib.js:18](), `fflate` [public/lib.js:26]().

Sources: [package.json:2-98](), [public/lib.js:1-110]()

---

## Build System and Bundling

SillyTavern uses Webpack to bundle third-party libraries into a single `lib.js` file for the browser.

### Webpack Integration
The application includes a custom middleware `webpack-serve.js` that can run the compiler programmatically [src/middleware/webpack-serve.js:5-55]().

Title: Webpack Compilation and Serving Flow
```mermaid
graph TD
    subgraph "Build_Process"
        L["public/lib.js"] -->|Imports| D["node_modules"]
        W["webpack.config.js"] -->|Configures| C["webpack.Compiler"]
        C -->|Bundles| B["lib.js (output)"]
    end

    subgraph "Server_Middleware"
        MW["getWebpackServeMiddleware()"] -->|Calls| R["runWebpackCompiler()"]
        R -->|Executes| C
    end
    
    subgraph "Code_Entity_Mapping"
        MW_FILE["src/middleware/webpack-serve.js"]
        LIB_FILE["public/lib.js"]
        CONFIG_FILE["webpack.config.js"]
    end
```
Sources: [src/middleware/webpack-serve.js:1-55](), [public/lib.js:1-110](), [webpack.config.js:1-124]()

**Implementation Details:**
- `runWebpackCompiler`: Programmatically triggers the Webpack build using the configuration from `webpack.config.js` [src/middleware/webpack-serve.js:33-52]().
- `getPublicLibConfig`: Generates Webpack configuration with support for filesystem caching and version-specific output directories [webpack.config.js:63-124](). It uses `globalThis.DATA_ROOT` to determine storage locations in non-Docker environments [webpack.config.js:69-71]().
- `initLibraryShims()`: Function in `public/lib.js` that attaches libraries like `Fuse`, `DOMPurify`, and `Handlebars` to the `window` object for legacy extension compatibility [public/lib.js:34-82]().
- `getWebpackCacheVersion()`: Generates a `shake256` hash based on package version, git revision, and webpack version to manage cache invalidation [webpack.config.js:14-18]().
- `pruneWebpackCache()`: Removes outdated Webpack cache directories that do not match the current version hash [webpack.config.js:25-49]().

Sources: [src/middleware/webpack-serve.js:1-55](), [public/lib.js:34-138](), [webpack.config.js:1-124]()

---

## Docker Configuration

The project provides a production-ready `Dockerfile` based on `node:lts-alpine3.23` [Dockerfile:1]().

**Build Pipeline in Docker:**
1. **System Dependencies**: Installs `git`, `git-lfs`, `tini`, `su-exec`, `dos2unix`, and `shadow` [Dockerfile:8]().
2. **Environment**: Sets `NODE_ENV=production` [Dockerfile:15]().
3. **Optimized Install**: Uses `npm ci --omit=dev` and `npm cache clean --force` to reduce image size [Dockerfile:22]().
4. **Library Pre-compilation**: Runs a dedicated script `docker/build-lib.js` to prepare the Webpack bundle [Dockerfile:35]().
5. **Security**: Uses `tini` as the entrypoint to handle kernel signals correctly [Dockerfile:53]().

The `docker-entrypoint.sh` script manages runtime initialization, including permission adjustment via `PUID`/`PGID` [docker/docker-entrypoint.sh:59-88]() and ensuring core directories like `config`, `data`, `plugins`, and `backups` exist [docker/docker-entrypoint.sh:23-54]().

Sources: [Dockerfile:1-53](), [docker/docker-entrypoint.sh:1-99]()

---

## Development Tooling and Type System

### TypeScript and Global Definitions
Although written in JavaScript, the project uses a global declaration file `public/global.d.ts` [public/global.d.ts:1-249]() to provide IDE intellisense and type checking.

**Key Interfaces in `global.d.ts`:**
- `ChatMessage`: Defines the structure of messages including `swipes`, `extra`, and `send_date` [public/global.d.ts:66-81]().
- `BaseMessageExtra`: Metadata for messages like `model`, `token_count`, and `tool_invocations` [public/global.d.ts:90-128]().
- `Group`: Structure for group chat objects including `members` and `generation_mode` [public/global.d.ts:26-43]().
- `MediaAttachment`: Unified interface for images, videos, and generated assets [public/global.d.ts:130-151]().

Sources: [public/global.d.ts:1-249]()

### Linting (ESLint)
The project enforces strict coding standards via `.eslintrc.cjs` [ .eslintrc.cjs:1-130]().

Title: ESLint Configuration Scopes
```mermaid
graph LR
    subgraph "ESLint_Scopes"
        S["Server Scope<br/>(src/**/*.js)"]
        C["Client Scope<br/>(public/**/*.js)"]
    end

    S -->|Env| Node["node: true"]
    C -->|Env| Browser["browser: true, jquery: true"]
    
    subgraph "Rules_Entity_Space"
        R1["'semi': 'always'"]
        R2["'quotes': 'single'"]
        R3["'indent': 4"]
        R4["'no-unused-vars': 'error'"]
    end
```
Sources: [.eslintrc.cjs:1-130]()

**Scope Specifics:**
- **Server**: Configured for Node.js environments and ES modules [ .eslintrc.cjs:18-29]().
- **Client**: Configured for browser environments with jQuery globals [ .eslintrc.cjs:50-54]().
- **Globals**: Defines specific allowed globals like `SillyTavern`, `toastr`, `ePub`, and `pdfjsLib` to prevent linting errors [ .eslintrc.cjs:59-65]().

Sources: [public/global.d.ts:1-249](), [.eslintrc.cjs:1-130]()

---

## Continuous Integration (GitHub Actions)

The project utilizes several GitHub Workflows to automate maintenance and delivery:

- **PR Manager**: Automatically labels Pull Requests by size (XS to XL) and branch name [ .github/workflows/pr-auto-manager.yml:15-89]().
- **Issues Manager**: Auto-labels issues based on content and manages "Approved" or "In Progress" states [ .github/workflows/issues-auto-manager.yml:15-104]().
- **Docker Publish**: Builds and pushes multi-arch (`amd64`, `arm64`) images to GHCR for both `release` and `staging` branches [ .github/workflows/docker-publish.yml:83-95]().

Sources: [.github/workflows/pr-auto-manager.yml:1-184](), [.github/workflows/issues-auto-manager.yml:1-161](), [.github/workflows/docker-publish.yml:1-94]()

---

# Page: Extension Development Guide

# Extension Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.d.ts](index.d.ts)
- [plugins.js](plugins.js)
- [public/css/extensions-panel.css](public/css/extensions-panel.css)
- [public/scripts/extensions.js](public/scripts/extensions.js)
- [public/scripts/extensions/assets/index.js](public/scripts/extensions/assets/index.js)
- [public/scripts/extensions/assets/installation.html](public/scripts/extensions/assets/installation.html)
- [public/scripts/extensions/assets/style.css](public/scripts/extensions/assets/style.css)
- [public/scripts/extensions/assets/window.html](public/scripts/extensions/assets/window.html)
- [public/scripts/st-context.js](public/scripts/st-context.js)
- [public/scripts/templates/thirdPartyExtensionWarning.html](public/scripts/templates/thirdPartyExtensionWarning.html)
- [src/endpoints/extensions.js](src/endpoints/extensions.js)
- [src/git/client.js](src/git/client.js)
- [src/plugin-loader.js](src/plugin-loader.js)
- [src/server-events.js](src/server-events.js)
- [tests/extensions-discover.test.js](tests/extensions-discover.test.js)

</details>



This document provides a technical tutorial for developing extensions for SillyTavern. It covers the module structure, manifest format, core API usage via `getContext()`, event hooks, and integration with the asset marketplace.

---

## Extension System Architecture

The SillyTavern extension system is a modular framework that allows third-party code to hook into the application lifecycle. Extensions are primarily client-side JavaScript modules loaded from the `public/scripts/extensions/` directory.

### System Components and Data Flow

The following diagram illustrates how extensions interact with the core system entities and the data flow between them.

**Extension Interaction Map**

```mermaid
graph TD
    subgraph "SillyTavern Core (Natural Language Space)"
        UI["User Interface (DOM)"]
        ChatState["Active Chat Session"]
        LLM["AI Generation Pipeline"]
    end

    subgraph "Code Entity Space (Implementation)"
        ExtMgr["extensions.js (Extension Manager)"]
        STContext["st-context.js (getContext API)"]
        EvSource["script.js (eventSource)"]
        SlashParser["SlashCommandParser.js"]
        SettingsObj["extension_settings (Global Object)"]
    end

    subgraph "Extension Bundle"
        Manifest["manifest.json (Metadata)"]
        IndexJS["index.js (Logic)"]
        SettingsHTML["settings.html (UI)"]
    end

    Manifest -- "Loading Order" --> ExtMgr
    ExtMgr -- "Loads" --> IndexJS
    IndexJS -- "Queries State" --> STContext
    IndexJS -- "Subscribes" --> EvSource
    IndexJS -- "Registers" --> SlashParser
    IndexJS -- "Persists" --> SettingsObj
    SettingsHTML -- "Injected into" --> UI
    LLM -- "Triggers" --> EvSource
    ChatState -- "Exposed via" --> STContext
```

**Sources:** [public/scripts/extensions.js:20-57]()

---

## Extension Structure and Manifest

Every extension must reside in its own folder within `public/scripts/extensions/`. A valid extension requires a `manifest.json` file for the system to recognize and load it.

### Manifest Format (`manifest.json`)

The manifest defines metadata, loading priority, and basic requirements. The server-side logic in `src/endpoints/extensions.js` parses this file during installation and updates.

| Field | Type | Description |
| :--- | :--- | :--- |
| `display_name` | `string` | The name shown in the Extensions menu. |
| `name` | `string` | Internal unique identifier (matches folder name). |
| `version` | `string` | Semantic versioning string. |
| `author` | `string` | Developer name or GitHub handle. |
| `description` | `string` | Brief explanation of functionality. |
| `loading_order` | `number` | Lower numbers load earlier (default: 10). |
| `requires` | `string[]` | List of Extras API modules required (e.g., `["classify"]`). |

**Sources:** [src/endpoints/extensions.js:24-34](), [src/endpoints/extensions.js:141-147](), [public/scripts/extensions.js:49-50]()

---

## Core APIs and Hooks

Extensions interact with SillyTavern through two primary mechanisms: the Context API and the Event System.

### The `getContext()` API

The `getContext()` function is the gateway to application state. It provides access to chat history, character data, and core methods. It is exported by `public/scripts/extensions.js` for easy access by module developers.

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Account Storage** | `context.accountStorage` | Access to user account-specific storage. |
| **Active Chat** | `context.chat` | Array of `ChatMessage` objects in the current session. |
| **Characters** | `context.characters` | Array of all loaded character objects. |
| **Metadata** | `context.chatMetadata` | Persistent metadata for the current chat file. |
| **Generation** | `context.generate` | Triggers the main AI generation sequence. |
| **Tokens** | `context.getTokenCountAsync()` | Asynchronous token counter using the active tokenizer. |
| **Commands** | `context.SlashCommandParser` | Access to register and execute slash commands. |
| **Event System** | `context.eventSource` | The global event emitter for subscribing to events. |
| **Settings** | `context.saveSettingsDebounced` | Function to save global settings with debouncing. |
| **Variables** | `context.setGlobalVariable`, `context.getGlobalVariable` | Functions to manage global variables. |
| **World Info** | `context.loadWorldInfo`, `context.saveWorldInfo` | Functions to manage World Info entries. |

**Sources:** [public/scripts/st-context.js:114-190](), [public/scripts/extensions.js:7](), [public/scripts/extensions.js:14-18]()

### Event Hooks (`eventSource`)

Extensions subscribe to lifecycle events to trigger logic. Common events are imported from `public/scripts/script.js`.

*   `APP_READY`: Fired when the UI and all core modules are initialized.
*   `MESSAGE_RECEIVED`: Fired when a new message (user or AI) is added to the chat.
*   `CHARACTER_MESSAGE_RENDERED`: Fired after a message is drawn in the DOM.
*   `GENERATION_STARTED` / `GENERATION_ENDED`: Fired around the LLM request lifecycle.

**Example Implementation (based on Caption extension):**
```javascript
import { eventSource, event_types } from '../../../script.js';
import { getContext } from '../../extensions.js';

// Subscribe to message events
eventSource.on(event_types.MESSAGE_RECEIVED, async (index) => {
    const context = getContext();
    const message = context.chat[index];
    // Custom logic here
});
```

**Sources:** [public/scripts/extensions/assets/index.js:7](), [public/scripts/extensions.js:3]()

---

## Extension Settings and UI Integration

Extensions should store persistent configuration in the global `extension_settings` object defined in `public/scripts/extensions.js`.

### Settings Lifecycle

1.  **Initialization**: Define default values in `extension_settings[MODULE_NAME]`.
2.  **UI Rendering**: Use `renderExtensionTemplateAsync()` to load HTML templates (e.g., `settings.html`).
3.  **Persistence**: Call `saveSettingsDebounced()` after modifying the settings object to ensure changes are written to the server.

**Implementation Flow**

```mermaid
sequenceDiagram
    participant Ext as Extension Module (index.js)
    participant Mgr as Extension Manager (extensions.js)
    participant UI as Extensions Panel (DOM)
    participant Srv as Server (Express)

    Ext->>Mgr: Register MODULE_NAME
    Mgr->>Ext: renderExtensionTemplateAsync('my_ext', 'settings')
    Ext->>UI: Inject HTML into #extensions_settings
    UI->>Ext: User interacts with input (e.g., select #caption_source)
    Ext->>Ext: Update extension_settings.my_ext
    Ext->>Mgr: saveSettingsDebounced()
    Mgr->>Srv: POST /api/settings (Persist)
```

**Sources:** [public/scripts/extensions.js:137-140](), [public/scripts/extensions.js:141-226](), [public/scripts/extensions.assets/window.html:1-47]()

---

## Asset Marketplace and Installation

The marketplace allows users to install extensions directly from Git repositories. The logic is split between client-side UI and server-side Git operations.

### Marketplace Logic
*   **Installation**: The server uses `createGitClient` to clone repositories into the user's extension directory.
*   **Update**: The `/api/extensions/update` endpoint checks for remote changes and pulls the latest commits using `simpleGit`.
*   **Security**: Global extension installation and updates are restricted to admin users (`request.user.profile.admin`).

**Marketplace Entity Mapping**

| Feature | Code Entity | File |
| :--- | :--- | :--- |
| **Install Endpoint** | `router.post('/install')` | [src/endpoints/extensions.js:92]() |
| **Update Endpoint** | `router.post('/update')` | [src/endpoints/extensions.js:169]() |
| **Git Client** | `createGitClient()` | [src/git/client.js]() |
| **Manifest Reader** | `getManifest()` | [src/endpoints/extensions.js:24]() |
| **Asset UI** | `createAssetButton()` | [public/scripts/extensions/assets/index.js:70]() |
| **Official Extension Check** | `isOfficialExtension()` | [public/scripts/extensions.js:69]() |

**Sources:** [src/endpoints/extensions.js:92-156](), [src/endpoints/extensions.js:169-182](), [public/scripts/extensions/assets/index.js:70-142](), [public/scripts/extensions.js:69-74](), [src/plugin-loader.js:1-12](), [plugins.js:1-98]()

---

## Development Best Practices

### Library Usage
SillyTavern bundles several libraries (Popper, DOMPurify, etc.) in `public/lib.js`. Developers are encouraged to import these directly from the library bundle rather than including their own copies.

**Sources:** [public/scripts/extensions.js:1](), [public/scripts/extensions/assets/index.js:6]()

### Data Handling and Formatting
Extensions often need to process text or images. For multimodal tasks, extensions can utilize shared utilities like `getMultimodalCaption` which handles image compression and provider-specific routing. This function supports various backends including OpenAI, Anthropic, Google, and local backends like Ollama or llama.cpp.

**Sources:** [public/scripts/st-context.js:108-109]()

### Template Sanitation
When rendering extension templates, sanitation and localization are forced by default in `renderExtensionTemplateAsync` to prevent XSS and ensure i18n support.

**Sources:** [public/scripts/extensions.js:137-140]()

---

# Page: Backend API Development

# Backend API Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/additional-headers.js](src/additional-headers.js)
- [src/command-line.js](src/command-line.js)
- [src/endpoints/backgrounds.js](src/endpoints/backgrounds.js)
- [src/endpoints/image-metadata.js](src/endpoints/image-metadata.js)
- [src/endpoints/nanogpt.js](src/endpoints/nanogpt.js)
- [src/endpoints/openrouter.js](src/endpoints/openrouter.js)
- [src/endpoints/thumbnails.js](src/endpoints/thumbnails.js)
- [src/endpoints/users-public.js](src/endpoints/users-public.js)
- [src/express-common.js](src/express-common.js)
- [src/middleware/accessLogWriter.js](src/middleware/accessLogWriter.js)
- [src/middleware/basicAuth.js](src/middleware/basicAuth.js)
- [src/middleware/whitelist.js](src/middleware/whitelist.js)
- [src/server-main.js](src/server-main.js)
- [src/server-startup.js](src/server-startup.js)

</details>



This page covers creating server-side endpoints and extending the SillyTavern backend. For information about AI provider integration specifically, see the chat completion and text generation sections in [3.1]() and [3.2](). For client-side extension development, see [10.2]().

## Purpose and Scope

Backend API development in SillyTavern involves creating Express.js endpoints that handle HTTP requests, manage file operations, integrate with user directories, and communicate with external services. This guide covers the architectural patterns, middleware systems, file handling conventions, and best practices for extending the server-side functionality.

## Server Architecture

### Application Initialization

The SillyTavern server follows a bootstrap pattern starting from the entry point:

Title: Server Startup Sequence
```mermaid
graph TB
    Entry["server.js"]
    CLI["CommandLineParser<br/>cliArgs.dataRoot<br/>cliArgs.port"]
    Globals["globalThis.DATA_ROOT<br/>globalThis.COMMAND_LINE_ARGS"]
    Import["import('./src/server-main.js')"]
    
    Config["getConfig()<br/>Read config.yaml<br/>CACHED_CONFIG"]
    ConfigPath["setConfigFilePath()<br/>CONFIG_PATH"]
    EnvOverride["keyToEnv()<br/>SILLYTAVERN_* env vars"]
    
    Entry --> CLI
    CLI --> Globals
    Globals --> Import
    Import --> ConfigPath
    ConfigPath --> Config
    Config --> EnvOverride
```

Sources: [server.js:1-17]()

The server initialization begins at [server.js:1-17](), which instantiates `CommandLineParser` [server.js:8]() to parse arguments like `--dataRoot` and `--port`. These values are stored in `globalThis.DATA_ROOT` [server.js:9]() and `globalThis.COMMAND_LINE_ARGS` [server.js:10](). The main server module is dynamically imported [server.js:14]().

Configuration is managed through [src/util.js:29-79](). The `getConfig()` function [src/util.js:55-79]() reads and parses `config.yaml`, caching the result in `CACHED_CONFIG` [src/util.js:29](). The config path is set via `setConfigFilePath()` [src/util.js:44-49](). Environment variables override config values using the `SILLYTAVERN_*` prefix [src/util.js:38](), converted via `keyToEnv()` [src/util.js:38]().

### Express Routing Structure

Title: Middleware and Router Integration
```mermaid
graph TB
    subgraph "Middleware Stack"
        CORS["cors()<br/>config.cors settings"]
        Session["cookieSession<br/>getCookieSecret()"]
        Whitelist["getWhitelistMiddleware()<br/>config.whitelist"]
        BasicAuth["basicAuthMiddleware<br/>config.basicAuthMode"]
        UserCtx["setUserDataMiddleware()<br/>req.user.profile<br/>req.user.directories"]
        CSRF["csrfSync<br/>config.disableCsrf"]
    end
    
    subgraph "Endpoint Routers (express.Router)"
        UsersPublic["usersPublicRouter<br/>/list, /login, /recover-step1, /recover-step2"]
        Backgrounds["backgroundsRouter<br/>/all, /folders, /delete, /rename, /upload"]
        OpenRouter["openRouterRouter<br/>/models/providers, /models/multimodal, /credits, /image/generate"]
        Thumbnails["thumbnailRouter<br/>/api/thumbnails/generate"]
        // ... other routers
    end
    
    CORS --> Session
    Session --> Whitelist
    Whitelist --> BasicAuth
    BasicAuth --> UserCtx
    UserCtx --> CSRF
    
    CSRF --> UsersPublic
    CSRF --> Backgrounds
    CSRF --> OpenRouter
    CSRF --> Thumbnails
    // ... other routers
```

Sources: [src/server-main.js:103-189](), [src/middleware/whitelist.js:57-104](), [src/middleware/basicAuth.js:23-85](), [src/endpoints/users-public.js:28-148](), [src/endpoints/backgrounds.js:14-156](), [src/endpoints/openrouter.js:10-199](), [src/endpoints/thumbnails.js:14-15]()

Each endpoint file exports a router via `express.Router()` (e.g., [src/endpoints/openrouter.js:7](), [src/endpoints/backgrounds.js:13](), [src/endpoints/users-public.js:18](), [src/endpoints/thumbnails.js:14-15]()). The middleware chain is applied globally in [src/server-main.js:103-189]():
- **CORS**: Configured via `cors()` [src/server-main.js:114-139]() based on `cors.enabled` in `config.yaml`.
- **Session**: `cookieSession` [src/server-main.js:156-162]() uses a secret from `getCookieSecret()` [src/users.js:42]().
- **Whitelist**: `getWhitelistMiddleware()` [src/server-main.js:146-148]() checks client IPs against `config.whitelist` [src/middleware/whitelist.js:16](). It can also resolve Docker hostnames to IPs [src/middleware/whitelist.js:35-51]().
- **Basic Auth**: `basicAuthMiddleware` [src/server-main.js:141-143]() provides HTTP Basic Authentication, optionally per-user [src/middleware/basicAuth.js:13](). It includes rate limiting [src/middleware/basicAuth.js:18-21]().
- **User Context**: `setUserDataMiddleware` [src/server-main.js:164]() injects `req.user` with profile and directory information.
- **CSRF Protection**: `csrfSync` [src/server-main.js:167-189]() protects against Cross-Site Request Forgery, unless `disableCsrf` is enabled [src/server-main.js:167]().

### Request IP Address Handling

The `express-common.js` module provides utilities for robust IP address retrieval, especially when behind proxies.
- `getIpFromRequest(req)`: Extracts the client's IP address directly from the socket, handling IPv4-mapped IPv6 addresses [src/express-common.js:17-31]().
- `getRealOrForwardedIp(req)`: Checks common forwarded headers like `X-Real-IP`, `CF-Connecting-IP`, and `X-Forwarded-For` to get the client's real IP when behind a proxy [src/express-common.js:38-61](). Configuration options (`forwardedHeaders.xRealIp`, etc.) control which headers are considered [src/express-common.js:39-41]().
- `getIpAddress(request, includeHeaderIp)`: Combines the above, returning the socket IP and optionally appending forwarded IP details [src/express-common.js:70-74](). This is crucial for accurate logging and rate limiting.
- `filterValidIpPatterns(entries, formatLog)`: Validates a list of IP patterns (e.g., CIDR blocks) for use in whitelists, logging invalid entries [src/express-common.js:92-112]().

Sources: [src/express-common.js:17-112]()

## Adding AI Providers

Adding a new AI provider involves extending the backend chat completion proxy or creating specialized search/utility endpoints.

### Provider Adapter Pattern

Title: Provider Header Integration
```mermaid
graph LR
    subgraph "Header Resolution"
        GetMancer["getMancerHeaders()<br/>src/additional-headers.js"]
        GetOpenRouter["getOpenRouterHeaders()<br/>src/additional-headers.js"]
        GetTogether["getTogetherAIHeaders()<br/>src/additional-headers.js"]
        GetKobold["getKoboldCppHeaders()<br/>src/additional-headers.js"]
        GetFeatherless["getFeatherlessHeaders()<br/>src/additional-headers.js"]
        GetHuggingFace["getHuggingFaceHeaders()<br/>src/additional-headers.js"]
        // ... other providers
    end

    subgraph "Secrets Fetching"
        ReadSec["readSecret(directories, SECRET_KEYS.PROVIDER_NAME, secretId)<br/>src/endpoints/secrets.js"]
    end

    GetMancer --> ReadSec
    GetOpenRouter --> ReadSec
    GetTogether --> ReadSec
    GetKobold --> ReadSec
    GetFeatherless --> ReadSec
    GetHuggingFace --> ReadSec
    // ... other providers
```

Sources: [src/additional-headers.js:11-179](), [src/endpoints/secrets.js:21-25]()

When adding a provider, SillyTavern uses specialized header generators in `src/additional-headers.js`. For example, `getMancerHeaders` [src/additional-headers.js:11-18]() and `getOpenRouterHeaders` [src/additional-headers.js:68-73]() retrieve API keys via `readSecret()` [src/endpoints/secrets.js:21-25]() and return the required `Authorization` or `X-API-KEY` headers. This pattern ensures that API keys are securely fetched from the user's secrets storage.

### Specialized Endpoints (e.g., OpenRouter)

New backend functionality can be added by defining new routes. The OpenRouter integration [src/endpoints/openrouter.js:1-209]() demonstrates this by providing:
- **Model Provider Listing**: `/models/providers` [src/endpoints/openrouter.js:10-34]() fetches and lists providers for a given model.
- **Modality-based Model Filtering**: `fetchModelsByModality` [src/endpoints/openrouter.js:44-71]() is a utility to filter models based on input/output modalities (e.g., `image` to `text` for multimodal, `text` to `embeddings` for embedding models, `text` to `image` for image generation). This is used by `/models/multimodal` [src/endpoints/openrouter.js:73-81](), `/models/embedding` [src/endpoints/openrouter.js:83-91](), and `/models/image` [src/endpoints/openrouter.js:93-101]().
- **Credit Balance Check**: `/credits` [src/endpoints/openrouter.js:103-136]() retrieves the user's remaining credits using their API key.
- **Image Generation**: `/image/generate` [src/endpoints/openrouter.js:138-199]() handles image generation requests, constructing the appropriate API payload and parsing the response.

Sources: [src/endpoints/openrouter.js:1-209]()

## User Directory System Integration

### Directory Structure Access

Title: User Data Hierarchy
```mermaid
graph TB
    subgraph "request.user.directories (UserDirectoryList)"
        Root["root = DATA_ROOT/users/{handle}"]
        
        Root --> Chars["characters"]
        Root --> Chats["chats"]
        Root --> GroupChats["groupChats"]
        Root --> Groups["groups"]
        Root --> Worlds["worlds"]
        Root --> Avatars["avatars"]
        Root --> BG["backgrounds"]
        Root --> Assets["assets"]
        Root --> Backups["backups"]
        Root --> Vectors["vectors"]
        Root --> ThumbnailsBg["thumbnailsBg"]
        Root --> ThumbnailsAvatar["thumbnailsAvatar"]
        Root --> ThumbnailsPersona["thumbnailsPersona"]
    end
```

Sources: [src/users.js:75-107](), [src/users.js:113-130]()

The user directory structure is managed via `UserDirectoryList` [src/users.js:75-107](). Paths are constructed and ensured to exist during the initialization of public directories [src/users.js:113-130](). New directories, such as `thumbnailsBg`, `thumbnailsAvatar`, and `thumbnailsPersona` [src/users.js:98-100](), are added for caching generated image thumbnails.

### Accessing User Context

The `request.user` object is typically injected by authentication middleware:

```javascript
// User profile information (User typedef)
const handle = request.user.profile.handle;     // User handle (string) [src/users.js:54]
const isAdmin = request.user.profile.admin;     // Admin flag (boolean) [src/users.js:60]

// Directory paths (UserDirectoryList typedef)
const charactersDir = request.user.directories.characters;  // [src/users.js:88]
const chatsDir = request.user.directories.chats;            // [src/users.js:87]
const backgroundsDir = request.user.directories.backgrounds; // [src/users.js:96]
const thumbnailsBgDir = request.user.directories.thumbnailsBg; // [src/users.js:98]
```

Sources: [src/users.js:53-72](), [src/users.js:75-107]()

This `request.user` object is essential for accessing user-specific data and directories, ensuring that operations are performed within the correct user's context. For example, the `backgrounds` endpoint uses `request.user.directories.backgrounds` to list, delete, rename, and upload background images [src/endpoints/backgrounds.js:16](), [src/endpoints/backgrounds.js:77](), [src/endpoints/backgrounds.js:104](), [src/endpoints/backgrounds.js:140](). Similarly, `invalidateThumbnail` [src/endpoints/thumbnails.js:83]() and `generateThumbnail` [src/endpoints/thumbnails.js:103]() use `request.user.directories` to manage cached thumbnails.

## Configuration and Utilities

### Reading Configuration Values

Title: Config Resolution Logic
```mermaid
graph LR
    Check["getConfigValue(key, default, type)<br/>src/util.js"]
    EnvKey["keyToEnv(key)<br/>src/util.js"]
    EnvVar["process.env[envKey]"]
    YAML["getConfig()<br/>CACHED_CONFIG<br/>src/util.js"]
    LodashGet["_.get(config, key)"]
    DefaultVal["Return default"]
    TypeConv["Type conversion:<br/>'number', 'boolean'<br/>src/util.js"]
    
    Check --> EnvKey
    EnvKey --> EnvVar
    EnvVar -->|"Set"| TypeConv
    EnvVar -->|"Not Set"| YAML
    YAML --> LodashGet
    LodashGet -->|"Found"| TypeConv
    LodashGet -->|"Not Found"| DefaultVal
    DefaultVal --> TypeConv
    TypeConv --> Return["Return value"]
```

Sources: [src/util.js:38](), [src/util.js:55-79](), [src/util.js:88-109]()

`getConfigValue()` [src/util.js:88-109]() first checks environment variables using `keyToEnv()` [src/util.js:38](). It falls back to YAML via `_.get(config, key, defaultValue)` [src/util.js:97](). Supports type conversion for `'number'` [src/util.js:103]() and `'boolean'` [src/util.js:105](). This function is widely used, for example, to determine if thumbnails are enabled [src/endpoints/thumbnails.js:20]() or to configure rate limiting [src/middleware/basicAuth.js:16-17]().

### Common Utility Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `getConfig()` | Returns parsed config object | [src/util.js:55-79]() |
| `getVersion()` | Returns app version and git info | [src/util.js:136-166]() |
| `delay()` | Async sleep | [src/util.js:173-175]() |
| `getHexString()` | Random hex string | [src/util.js:183-190]() |
| `keyToEnv()` | Config key to ENV format | [src/util.js:38]() |
| `safeReadFileSync()` | Reads file synchronously, handles errors | [src/util.js:200-208]() |
| `color` | Console color formatting utilities | [src/util.js:210-220]() |
| `invalidateFirefoxCache()` | Adds cache-busting header for Firefox | [src/util.js:222-230]() |

Sources: [src/util.js:38](), [src/util.js:55-79](), [src/util.js:136-230]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/scripts/macros/definitions/variable-macros.js](public/scripts/macros/definitions/variable-macros.js)
- [public/scripts/macros/engine/MacroFlags.js](public/scripts/macros/engine/MacroFlags.js)
- [public/scripts/macros/engine/MacroLexer.js](public/scripts/macros/engine/MacroLexer.js)
- [public/scripts/macros/engine/MacroParser.js](public/scripts/macros/engine/MacroParser.js)
- [tests/.eslintrc.cjs](tests/.eslintrc.cjs)
- [tests/byaf-import.test.js](tests/byaf-import.test.js)
- [tests/frontend/AddSwipeNoReload.e2e.js](tests/frontend/AddSwipeNoReload.e2e.js)
- [tests/frontend/MacroLexer.e2e.js](tests/frontend/MacroLexer.e2e.js)
- [tests/frontend/MacroParser.e2e.js](tests/frontend/MacroParser.e2e.js)
- [tests/frontend/WorldInfoRenameChatLore.e2e.js](tests/frontend/WorldInfoRenameChatLore.e2e.js)
- [tests/frontend/frontent-test-utils.js](tests/frontend/frontent-test-utils.js)
- [tests/jest.config.json](tests/jest.config.json)
- [tests/jsconfig.json](tests/jsconfig.json)
- [tests/package-lock.json](tests/package-lock.json)
- [tests/package.json](tests/package.json)
- [tests/playwright.config.js](tests/playwright.config.js)
- [tests/sample.e2e.js](tests/sample.e2e.js)
- [tests/util-pure.test.js](tests/util-pure.test.js)

</details>



The SillyTavern testing infrastructure provides a multi-layered validation suite designed to ensure the stability of both backend logic and frontend user interface components. The suite is divided into Jest-based unit tests for isolated logic and Playwright-based end-to-end (E2E) tests for browser-level interactions.

## Test Suite Architecture

The testing framework is decoupled from the main application code and resides in the `/tests` directory [tests/package-lock.json:2-15](). It utilizes three primary testing strategies:

1.  **Unit Testing (Jest):** Validates utility functions, server-side logic, and isolated modules without requiring a browser environment [tests/package-lock.json:13-13]().
2.  **End-to-End Testing (Playwright):** Simulates user interactions in a real browser, covering the full stack from the UI to the Express.js backend [tests/package-lock.json:10-10]().
3.  **Macro Engine Testing:** A specialized subset of E2E tests that validates the complex parsing and evaluation logic of the frontend Macro Engine [tests/frontend/MacroLexer.e2e.js:8-8](), [tests/frontend/MacroParser.e2e.js:8-8]().

### Component Interaction Diagram

The following diagram illustrates how the testing infrastructure interacts with the SillyTavern application during a test run.

**Testing Environment Data Flow**
```mermaid
graph TD
    subgraph "Test_Runner_Space"["Test Runner Space"]
        "Playwright_Test"["@playwright/test"]
        "Jest_Runner"["jest"]
        "Test_Specs"["Test Specifications (*.test.js, *.e2e.js)"]
    end

    subgraph "SillyTavern_Application"["SillyTavern Application"]
        "Express_Server"["Express Server"]
        "Frontend_App"["Frontend UI (index.html)"]
        "Macro_Engine"["MacroEngine.js"]
    end

    "Playwright_Test" -- "Launches Browser" --> "Frontend_App"
    "Playwright_Test" -- "HTTP Requests" --> "Express_Server"
    "Jest_Runner" -- "Imports" --> "Utility_Modules"["Server/Shared Utils"]
    "Test_Specs" -- "Defines" --> "Playwright_Test"
    "Test_Specs" -- "Defines" --> "Jest_Runner"
    "Frontend_App" -- "Executes" --> "Macro_Engine"
    "Macro_Engine" -- "Uses" --> "Macro_Parser"["MacroParser.js"]
```
Sources: [tests/package-lock.json:10-13](), [tests/frontend/MacroLexer.e2e.js:8-8](), [tests/frontend/MacroParser.e2e.js:8-8]().

---

## Macro Engine Testing

The Macro Engine represents a significant portion of the frontend testing effort due to its custom lexer, parser, and recursive evaluation logic.

### Macro Evaluation Pipeline
The engine uses a singleton `MacroEngine` to process strings through a multi-stage pipeline:
1.  **Pre-Processing:** Runs handlers registered via `addPreProcessor` to transform text before parsing [public/scripts/macros/engine/MacroEngine.js:51-61]().
2.  **Lexing:** `MacroLexer` tokenizes the input string into discrete tokens like `Macro.Start` (`{{`) and `Macro.End` (`}}`) [public/scripts/macros/engine/MacroLexer.js:46-78]().
3.  **Parsing:** `MacroParser` generates a Concrete Syntax Tree (CST) using the `chevrotain` library [public/scripts/macros/engine/MacroParser.js:19-44]().
4.  **Environment Building:** `MacroEnvBuilder` constructs the context (`MacroEnv`) for evaluation, including character data and names [public/scripts/macros/engine/MacroEnvBuilder.js:81-175]().
5.  **Evaluation:** `MacroCstWalker` traverses the CST and invokes macro handlers [public/scripts/macros/engine/MacroEngine.js:143-150]().
6.  **Post-Processing:** Runs handlers registered via `addPostProcessor` for final cleanup (e.g., trimming markers) [public/scripts/macros/engine/MacroEngine.js:86-90]().

**Macro System Code Entities**
```mermaid
classDiagram
    class MacroEngine {
        +evaluate(input, env) string
        -resolveMacro(call)
        +addPreProcessor(handler)
        +addPostProcessor(handler)
    }
    class MacroParser {
        +instance MacroParser
        +document() rule
        +macro() rule
    }
    class MacroLexer {
        +tokens Object
        +def Lexer
    }
    class MacroEnvBuilder {
        +instance MacroEnvBuilder
        +buildFromRawEnv(ctx) MacroEnv
        +registerProvider(provider)
    }
    class MacroRegistry {
        +registerMacro(name, definition)
        +getMacro(name)
    }

    MacroParser --> MacroLexer : "uses tokens"
    MacroEngine --> MacroParser : "calls parseDocument"
    MacroEnvBuilder --> MacroEnvBuilder : "singleton instance"
    MacroEngine ..> MacroEnvBuilder : "consumes MacroEnv"
    MacroRegistry --> MacroEngine : "integrates with"
```
Sources: [public/scripts/macros/engine/MacroParser.js:19-44](), [public/scripts/macros/engine/MacroLexer.js:46-113](), [public/scripts/macros/engine/MacroEnvBuilder.js:48-81](), [public/scripts/macros/engine/MacroEngine.js:36-48]().

### Test Coverage
The macro tests ensure correct behavior for:
*   **Lexing and Parsing:** Validating that complex identifiers and variable shorthands (e.g., `.varName`, `$varName`) are correctly identified [public/scripts/macros/engine/MacroLexer.js:101-113](). The `MacroLexer.e2e.js` test suite specifically covers various macro identifier patterns, including those with numbers, dashes, and mixed casing [tests/frontend/MacroLexer.e2e.js:136-169]().
*   **Variable Shorthand:** Testing operators like `++`, `--`, and nullish coalescing `??=` within macros [public/scripts/macros/engine/MacroLexer.js:116-133](), [public/scripts/macros/engine/MacroParser.js:96-121]().
*   **Environment Context:** Ensuring `MacroEnvBuilder` correctly populates character fields like `personality`, `scenario`, and `persona` using lazy getters [public/scripts/macros/engine/MacroEnvBuilder.js:96-130]().
*   **Conditional Logic:** Testing `{{if}}` and `{{else}}` blocks, including nested conditions and truthy/falsy evaluation [public/scripts/macros/definitions/core-macros.js:130-155]().
*   **Registration Validation:** Ensuring `MacroRegistry` rejects invalid names or configurations during registration [public/scripts/macros/engine/MacroRegistry.js:10-12]().

---

## Infrastructure Configuration

### Playwright (E2E)
The E2E suite is configured in `tests/playwright.config.js`. It is designed to wait for the SillyTavern server to become ready before executing tests.
*   **Test Setup:** Specialized E2E tests use `page.evaluate` to trigger the `MacroEngine` or `MacroEnvBuilder` directly within the browser context [tests/frontend/MacroLexer.e2e.js:17-17](). The `testSetup.awaitST` helper in `frontent-test-utils.js` handles navigating to the base URL and waiting for the application to fully load, including handling the login page if present [tests/frontend/frontent-test-utils.js:17-40]().
*   **Helper Utilities:** `frontent-test-utils.js` provides `testSetup.awaitST` to ensure the application is fully loaded before tests begin [tests/frontend/MacroLexer.e2e.js:10-10]().
*   **Configuration:** `tests/playwright.config.js` defines the `baseURL`, video/screenshot capture on failure, and parallel worker settings [tests/playwright.config.js:3-14]().

### Jest (Unit)
Jest handles non-browser tests, focusing on utility logic and server-side components.
*   **Configuration:** Defined in `tests/jest.config.json`.
*   **Mocking:** Uses `@types/jest` for type safety and provides mocks for environment variables [tests/package-lock.json:11-11]().
*   **ESLint Integration:** `tests/.eslintrc.cjs` configures ESLint for Jest and Playwright, ensuring code quality and consistency across the test suite [tests/.eslintrc.cjs:1-18]().

---

## Running Tests

Tests are managed via `npm` scripts defined in the test directory's `package.json`.

| Command | Description |
| :--- | :--- |
| `npm test` | Runs all Jest unit tests [tests/package-lock.json:13-13](). |
| `npx playwright test` | Executes all Playwright E2E tests [tests/package-lock.json:10-10](). |
| `npx playwright test tests/frontend/MacroLexer.e2e.js` | Runs only the Macro Lexer E2E tests [tests/frontend/MacroLexer.e2e.js:1-1](). |
| `npx playwright test tests/frontend/MacroParser.e2e.js` | Runs only the Macro Parser E2E tests [tests/frontend/MacroParser.e2e.js:1-1](). |

### Key Files and Directories

| Path | Purpose |
| :--- | :--- |
| `/tests/frontend/` | Playwright E2E tests for Macros, Registry, and Lexer [tests/frontend/MacroLexer.e2e.js:1-5](). |
| `/public/scripts/macros/engine/` | Core implementation of the Macro Engine [public/scripts/macros/engine/MacroLexer.js:1-5](), [public/scripts/macros/engine/MacroParser.js:1-5](). |
| `/public/scripts/macros/definitions/` | Built-in macro definitions (core, env, variables) [public/scripts/macros/definitions/variable-macros.js:1-7](). |
| `/tests/playwright.config.js` | Global configuration for E2E testing. |
| `/tests/util-pure.test.js` | Jest unit tests for various utility functions [tests/util-pure.test.js:1-35](). |
| `/tests/byaf-import.test.js` | Jest unit tests for BYAF import buffer handling [tests/byaf-import.test.js:1-73]().

Sources: [tests/package-lock.json:1-15](), [public/scripts/macros/engine/MacroLexer.js:1-5](), [public/scripts/macros/engine/MacroParser.js:1-5](), [public/scripts/macros/definitions/variable-macros.js:1-7](), [tests/frontend/MacroLexer.e2e.js:1-5](), [tests/frontend/MacroParser.e2e.js:1-5](), [tests/playwright.config.js:1-14](), [tests/util-pure.test.js:1-35](), [tests/byaf-import.test.js:1-73]().

---

# Page: CI/CD and Repository Automation

# CI/CD and Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/issues-auto-comments.yml](.github/issues-auto-comments.yml)
- [.github/issues-auto-labels.yml](.github/issues-auto-labels.yml)
- [.github/pr-auto-comments.yml](.github/pr-auto-comments.yml)
- [.github/pr-auto-labels-by-branch.yml](.github/pr-auto-labels-by-branch.yml)
- [.github/pr-auto-labels-by-files.yml](.github/pr-auto-labels-by-files.yml)
- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/issues-auto-manager.yml](.github/workflows/issues-auto-manager.yml)
- [.github/workflows/issues-updates-on-merge.yml](.github/workflows/issues-updates-on-merge.yml)
- [.github/workflows/job-close-stale.yml](.github/workflows/job-close-stale.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/on-close-handler.yml](.github/workflows/on-close-handler.yml)
- [.github/workflows/on-open-handler.yml](.github/workflows/on-open-handler.yml)
- [.github/workflows/pr-auto-manager.yml](.github/workflows/pr-auto-manager.yml)
- [.github/workflows/pr-check-merge-conflicts.yaml](.github/workflows/pr-check-merge-conflicts.yaml)
- [.github/workflows/pr-checks.yml](.github/workflows/pr-checks.yml)

</details>



This page details the Continuous Integration/Continuous Deployment (CI/CD) pipelines and repository automation configured for the SillyTavern project. These automated workflows, primarily implemented using GitHub Actions, streamline development, ensure code quality, manage issues and pull requests, and automate deployment processes for Docker images and npm packages. The configurations for these automations are located in the `.github/` directory of the repository.

## GitHub Actions Workflows

GitHub Actions workflows are defined in YAML files within the `.github/workflows/` directory. These workflows automate various tasks triggered by specific GitHub events.

### Pull Request Management (`pr-auto-manager.yml`)

The `pr-auto-manager.yml` workflow automates several aspects of Pull Request (PR) management, including labeling based on size, branch, and file changes, as well as handling stale PRs and merge conflicts. It is triggered on PR events like `opened`, `synchronize`, `reopened`, `edited`, `labeled`, `unlabeled`, `closed`, and `pull_request_review_comment` creation [pr-auto-manager.yml:3-8]().

#### Label PR by Size

This job (`label-by-size`) automatically assigns size labels to PRs based on the number of lines of code changed. It uses the `codelytv/pr-size-labeler` action [pr-auto-manager.yml:41]().
- **Trigger**: `opened` or `synchronize` PR events [pr-auto-manager.yml:21]().
- **Labels**:
    - `🟩 ⬤○○○○` for <= 20 lines [pr-auto-manager.yml:47-48]()
    - `🟩 ⬤⬤○○○` for <= 100 lines [pr-auto-manager.yml:49-50]()
    - `🟨 ⬤⬤⬤○○` for <= 500 lines [pr-auto-manager.yml:51-52]()
    - `🟧 ⬤⬤⬤⬤○` for <= 1000 lines [pr-auto-manager.yml:53-54]()
    - `🟥 ⬤⬤⬤⬤⬤` for > 1000 lines [pr-auto-manager.yml:54]()
- **Ignored Files**: `package-lock.json` and `public/lib/*` [pr-auto-manager.yml:56-59]().

#### Label PR by Branches

The `label-by-branches` job applies labels based on the PR's source and target branches. It uses the `actions/labeler` action with a configuration defined in `.github/pr-auto-labels-by-branch.yml` [pr-auto-manager.yml:85-88]().
- **Trigger**: `opened` PRs or `synchronize` events where the base branch has changed [pr-auto-manager.yml:63-64]().

#### Label PR by Files

Similar to branch-based labeling, the `label-by-files` job applies labels based on the files modified in the PR. It also uses the `actions/labeler` action, configured via `.github/pr-auto-labels-by-files.yml` [pr-auto-manager.yml:113-120]().
- **Trigger**: `opened` or `synchronize` PR events [pr-auto-manager.yml:95]().

#### Label Copilot PRs

This job (`label-copilot-prs`) automatically labels PRs created by GitHub Copilot with `✨ Vibe Coded`.
- **Trigger**: `opened` PRs where the author is 'Copilot' [pr-auto-manager.yml:127-129]().
- **Action**: Uses `actions-cool/issues-helper` to add the label [pr-auto-manager.yml:145-150]().

#### Remove Stale Label on Comment

The `remove-stale-label` job automatically removes stale labels from PRs when a new comment is added by a non-bot user.
- **Trigger**: `pull_request_review_comment` created by a non-bot [pr-auto-manager.yml:156-157]().
- **Action**: Uses `actions-cool/issues-helper` to remove labels like `⚰️ Stale`, `🕸️ Inactive`, `🚏 Awaiting User Response`, `🛑 No Response` [pr-auto-manager.yml:180-185]().

#### Check Merge Conflicts (`pr-check-merge-conflicts.yaml`)

This workflow (`pr-check-merge-conflicts.yaml`) automatically checks for merge conflicts in PRs and applies a `🚫 Merge Conflicts` label if found. It also adds a comment to the PR.
- **Trigger**: `push` (to update PRs touching the same files) and `pull_request_target` on `synchronize` (to remove the dirty label if conflicts are resolved) [pr-check-merge-conflicts.yaml:4-8]().
- **Action**: Uses `eps1lon/actions-label-merge-conflict` [pr-check-merge-conflicts.yaml:34]().
- **Label**: `🚫 Merge Conflicts` [pr-check-merge-conflicts.yaml:37]().
- **Comment**: "⚠️ This PR has conflicts that need to be resolved before it can be merged." [pr-check-merge-conflicts.yaml:38-39]().

#### PR Checks (`pr-checks.yml`)

The `pr-checks.yml` workflow runs code quality checks and unit tests on PRs.
- **Trigger**: `pull_request` events (`opened`, `synchronize`, `reopened`) [pr-checks.yml:4-5]().

##### Run ESLint

This job (`run-eslint`) executes ESLint to check for code style and quality issues.
- **Action**: Uses `sibiraj-s/action-eslint` [pr-checks.yml:44]().
- **Configuration**: Ignores `dist/` and `lib/` directories [pr-checks.yml:51-52]().

##### Run Unit Tests

This job (`run-tests`) executes the project's unit tests.
- **Action**: Runs `npm run test:unit --prefix tests` [pr-checks.yml:84]().

#### Diagram: Pull Request Automation Workflow
```mermaid
graph TD
    A[Pull Request Event] --> B{PR Opened / Synchronized / Reopened};
    B -- "PR Opened / Synchronized" --> C[Label PR by Size];
    B -- "PR Opened / Synchronized" --> D[Label PR by Files];
    B -- "PR Opened / Base Branch Changed" --> E[Label PR by Branches];
    B -- "PR Opened by Copilot" --> F[Label Copilot PRs];
    B -- "PR Review Comment Created (non-bot)" --> G[Remove Stale Label];
    B -- "Push / PR Synchronized" --> H[Check Merge Conflicts];
    B -- "PR Opened / Synchronized / Reopened" --> I[Run ESLint];
    B -- "PR Opened / Synchronized / Reopened" --> J[Run Unit Tests];

    C -- "Adds size labels" --> K[PR Labeled];
    D -- "Adds file-based labels" --> K;
    E -- "Adds branch-based labels" --> K;
    F -- "Adds '✨ Vibe Coded' label" --> K;
    G -- "Removes stale/inactive labels" --> K;
    H -- "Adds '🚫 Merge Conflicts' label & comment" --> K;
    I -- "Reports ESLint issues" --> K;
    J -- "Reports test results" --> K;

    subgraph "GitHub Actions Workflows"
        C["pr-auto-manager.yml:label-by-size"]
        D["pr-auto-manager.yml:label-by-files"]
        E["pr-auto-manager.yml:label-by-branches"]
        F["pr-auto-manager.yml:label-copilot-prs"]
        G["pr-auto-manager.yml:remove-stale-label"]
        H["pr-check-merge-conflicts.yaml:check-merge-conflicts"]
        I["pr-checks.yml:run-eslint"]
        J["pr-checks.yml:run-tests"]
    end
```
Sources:
- [.github/workflows/pr-auto-manager.yml:1-327]()
- [.github/workflows/pr-check-merge-conflicts.yaml:1-39]()
- [.github/workflows/pr-checks.yml:1-84]()

### Issue Management (`issues-auto-manager.yml`)

The `issues-auto-manager.yml` workflow automates issue labeling and commenting based on content and existing labels. It is triggered on `issues` events (`opened`, `edited`, `labeled`, `unlabeled`) and `issue_comment` creation [issues-auto-manager.yml:3-8]().

#### Label Issues by Content

The `label-on-content` job automatically applies labels to issues based on keywords in their content. This uses the `github/issue-labeler` action with configuration from `.github/issues-auto-labels.yml` [issues-auto-manager.yml:42-45]().
- **Trigger**: `opened` issue events [issues-auto-manager.yml:38]().

#### Label Issues by Labels

The `label-on-labels` job manages issue labels based on other labels being added or removed. It uses `actions-cool/issues-helper` to add or remove labels.
- **Add `👍 Approved`**: When labels like `👩‍💻 Good First Issue`, `🙏 Help Wanted`, `🪲 Confirmed`, `⚠️ High Priority`, `❕ Medium Priority`, `💤 Low Priority` are added [issues-auto-manager.yml:65-73]().
- **Remove progress labels**: When `✅ Done`, `✅ Done (staging)`, `⚰️ Stale`, `❌ wontfix` are added, it removes `🧑‍💻 In Progress`, `🤔 Unsure`, `🤔 Under Consideration` [issues-auto-manager.yml:76-84]().
- **Remove temporary labels**: When `❌ wontfix`, `👍 Approved`, `👩‍💻 Good First Issue` are added, it removes `🤔 Unsure`, `🤔 Under Consideration` [issues-auto-manager.yml:86-94]().
- **Remove "no bug" labels**: When `🪲 Confirmed` is added, it removes `✖️ Not Reproducible`, `✖️ Not A Bug` [issues-auto-manager.yml:96-103]().

#### Remove Stale Label on Comment

Similar to PRs, the `remove-stale-label` job removes stale/inactive labels from issues when a new comment is added by a non-bot user [issues-auto-manager.yml:106-132]().

#### Post Issue Comments Based on Labels

The `write-auto-comments` job posts predefined comments to issues based on the labels applied. This is configured in `.github/issues-auto-comments.yml` and uses `peaceiris/actions-label-commenter` [issues-auto-manager.yml:157-161]().

#### Diagram: Issue Automation Workflow
```mermaid
graph TD
    A[Issue Event] --> B{Issue Opened / Edited / Labeled / Unlabeled / Comment Created};
    B -- "Issue Opened" --> C[Label Issues by Content];
    B -- "Label Added" --> D[Label Issues by Labels];
    B -- "Comment Created (non-bot)" --> E[Remove Stale Label];
    B -- "Any Label Change" --> F[Post Issue Comments Based on Labels];

    C -- "Adds content-based labels" --> G[Issue Labeled];
    D -- "Adds/Removes labels based on other labels" --> G;
    E -- "Removes stale/inactive labels" --> G;
    F -- "Posts comments based on labels" --> G;

    subgraph "GitHub Actions Workflows"
        C["issues-auto-manager.yml:label-on-content"]
        D["issues-auto-manager.yml:label-on-labels"]
        E["issues-auto-manager.yml:remove-stale-label"]
        F["issues-auto-manager.yml:write-auto-comments"]
    end
```
Sources:
- [.github/workflows/issues-auto-manager.yml:1-161]()
- [.github/issues-auto-labels.yml]()
- [.github/issues-auto-comments.yml]()

### On Open Handler (`on-open-handler.yml`)

This workflow (`on-open-handler.yml`) handles initial actions when an issue or PR is opened.
- **Trigger**: `issues` or `pull_request_target` of type `opened` [on-open-handler.yml:4-7]().

#### Label if Author is a Repo Maintainer

The `label-maintainer` job checks if the author of a new issue or PR is a known repository maintainer (`Cohee1207`, `RossAscends`, `Wolfsblvt`) and applies the `👷 Maintainer` label if so [on-open-handler.yml:16-18]().
- **Action**: Uses `actions-cool/issues-helper` [on-open-handler.yml:34]().

Sources:
- [.github/workflows/on-open-handler.yml:1-39]()

### On Close Handler (`on-close-handler.yml`)

This workflow (`on-close-handler.yml`) handles actions when an issue or PR is closed.
- **Trigger**: `issues` or `pull_request_target` of type `closed` [on-close-handler.yml:4-7]().

#### Remove Pending Labels on Close

The `remove-labels` job automatically removes various "pending" or "in-progress" labels when an issue or PR is closed.
- **Action**: Uses `actions-cool/issues-helper` to remove labels like `🚏 Awaiting User Response`, `🧑‍💻 In Progress`, `📌 Keep Open`, `🚫 Merge Conflicts`, `🔬 Needs Testing`, `🔨 Needs Work`, `⚰️ Stale`, `⛔ Waiting For External/Upstream` [on-close-handler.yml:32-39]().

Sources:
- [.github/workflows/on-close-handler.yml:1-39]()

### Stale Closing (`job-close-stale.yml`)

The `job-close-stale.yml` workflow automatically marks and closes stale issues and PRs.
- **Trigger**: Scheduled to run daily at midnight UTC, or manually via `workflow_dispatch` [job-close-stale.yml:4-7]().

#### Mark Inactivity

The `mark-inactivity` job identifies issues and PRs that have been inactive for a long period.
- **Action**: Uses `actions/stale` [job-close-stale.yml:34]().
- **Configuration**:
    - `days-before-stale`: 183 days (6 months) [job-close-stale.yml:37]()
    - `days-before-close`: 7 days after being marked stale [job-close-stale.yml:38]()
    - `stale-issue-label`/`stale-pr-label`: `⚰️ Stale` [job-close-stale.yml:52-54]()
    - `close-issue-label`/`close-pr-label`: `🕸️ Inactive` [job-close-stale.yml:53-55]()
    - Exempt labels: `📌 Keep Open` [job-close-stale.yml:56-57]()

#### Mark Issues/PRs Awaiting User Response

The `await-user-response` job specifically targets issues/PRs labeled `🚏 Awaiting User Response` and closes them if no response is received within a week.
- **Action**: Uses `actions/stale` [job-close-stale.yml:79]().
- **Configuration**:
    - `days-before-stale`: 7 days [job-close-stale.yml:82]()
    - `days-before-close`: 7 days [job-close-stale.yml:83]()
    - `only-labels`: `🚏 Awaiting User Response` [job-close-stale.yml:91]()
    - `stale-issue-label`: `🛑 No Response` [job-close-stale.yml:93]()

#### Mark Issues with Alternative Exists

The `alternative-exists` job handles issues labeled `🚧 Alternative Exists`, marking them for closure if no confirmation is received.
- **Action**: Uses `actions/stale` [job-close-stale.yml:117]().
- **Configuration**:
    - `days-before-stale`: 7 days [job-close-stale.yml:120]()
    - `days-before-close`: 7 days [job-close-stale.yml:121]()
    - `only-labels`: `🚧 Alternative Exists` [job-close-stale.yml:130]()
    - `stale-issue-label`: `🚏 Awaiting User Response` [job-close-stale.yml:131]()

Sources:
- [.github/workflows/job-close-stale.yml:1-133]()

### Issues Updates on Merge (`issues-updates-on-merge.yml`)

This workflow (`issues-updates-on-merge.yml`) updates linked issues when code is pushed to `staging` or `release` branches.
- **Trigger**: `push` events to `staging` or `release` branches [issues-updates-on-merge.yml:4-7]().

#### Mark Linked Issues Done on Push

The `update-linked-issues` job extracts issue numbers from commit messages (using keywords like `close #<issue_number>`) and updates their labels.
- **Logic**:
    - If pushed to `staging`, adds `✅ Done (staging)` and removes `🧑‍💻 In Progress` [issues-updates-on-merge.yml:48-51]().
    - If pushed to `release`, adds `✅ Done` and removes `🧑‍💻 In Progress` [issues-updates-on-merge.yml:52-55]().
- **Tool**: Uses `gh issue edit` command line tool [issues-updates-on-merge.yml:50, 54]().

Sources:
- [.github/workflows/issues-updates-on-merge.yml:1-56]()

### Docker Publish (`docker-publish.yml`)

The `docker-publish.yml` workflow builds and publishes Docker images to GitHub Container Registry (`ghcr.io`).
- **Trigger**:
    - `release` of type `published` (including pre-releases) [docker-publish.yml:6-8]().
    - `schedule` daily at 00:00 UTC (for staging image) [docker-publish.yml:9-11]().
    - `push` to `release` branch (temporary workaround) [docker-publish.yml:12-15]().

#### Build Job

This job (`build`) handles the Docker image creation and pushing.
- **Conditional Execution**: Only runs if the repository is `SillyTavern/SillyTavern` [docker-publish.yml:24]().
- **Checkout**: Checks out the `release` branch for `release` or `push` events, and the `staging` branch for `schedule` events [docker-publish.yml:37-47]().
- **QEMU Setup**: Sets up QEMU for multi-architecture builds (linux/amd64, linux/arm64) [docker-publish.yml:56-58, 90]().
- **Docker Buildx Setup**: Sets up Docker Buildx [docker-publish.yml:60-61]().
- **Metadata Extraction**: Uses `docker/metadata-action` to generate image tags and labels [docker-publish.yml:63-73]().
    - Tags include the release tag name or branch name.
    - `latest` tag is applied if the branch is `release` and triggered by `push` [docker-publish.yml:73]().
- **Login to Registry**: Logs into `ghcr.io` using `docker/login-action` [docker-publish.yml:76-81]().
- **Build and Push**: Uses `docker/build-push-action` to build and push the Docker image [docker-publish.yml:86-95]().

Sources:
- [.github/workflows/docker-publish.yml:1-94]()

### npm Publish (`npm-publish.yml`)

The `npm-publish.yml` workflow publishes the Node.js package to npm.
- **Trigger**:
    - `release` of type `created` [npm-publish.yml:7-8]().
    - `workflow_dispatch` (manual trigger) allowing a specific tag to be published [npm-publish.yml:9-14]().

#### Build Job

This job (`build`) verifies the package version against the release tag and installs dependencies.
- **Version Check**: Ensures the `package.json` version matches the `PUBLISH_TAG` [npm-publish.yml:34]().
- **Dependencies**: Runs `npm ci --omit=dev --ignore-scripts` [npm-publish.yml:35]().

#### Publish npm Job

This job (`publish-npm`) performs the actual publishing to npm.
- **Node.js Setup**: Sets up Node.js with `registry-url: https://registry.npmjs.org/` [npm-publish.yml:45-48]().
- **Publish**: Runs `npm publish --allow-directory=all` [npm-publish.yml:51]().

Sources:
- [.github/workflows/npm-publish.yml:1-51]()

## Issue and Pull Request Templates

SillyTavern uses GitHub's issue and pull request templates to guide users in providing necessary information. These templates are located in the `.github/ISSUE_TEMPLATE/` directory.

### Bug Report Template (`bug-report.yml`)

The `bug-report.yml` template provides a structured form for users to report bugs.
- **Fields**: Includes dropdowns for `Environment` (Windows, Linux, Termux, Docker, Mac) [bug-report.yml:8-18](), input fields for `System` (OS/browser version) [bug-report.yml:21-31]() and `Version` (SillyTavern version) [bug-report.yml:34-38](), and text areas for `Desktop Information` (Node.js, API, branch, model) [bug-report.yml:41-52](), `Describe the problem` (reproduction steps, actual/expected results) [bug-report.yml:55-61](), and `Additional info` (logs, screenshots) [bug-report.yml:64-71]().
- **Checklist**: Requires users to confirm they've explained clearly, checked for duplicates, read docs, and confirmed the issue is not related to third-party content [bug-report.yml:74-85]().
- **Labels**: Automatically applies the `🐛 Bug` label [bug-report.yml:5]().

Sources:
- [.github/ISSUE_TEMPLATE/bug-report.yml:1-93]()

### Feature Request Template (`feature-request.yml`)

The `feature-request.yml` template guides users in submitting feature suggestions.
- **Fields**: Includes dropdowns for `similarRequest` (if similar requests were searched) [feature-request.yml:10-20]() and `Priority` (Low, Medium, High) [feature-request.yml:59-69](), and text areas for `Is your feature request related to a problem?` [feature-request.yml:23-29](), `Describe the solution you'd like` [feature-request.yml:32-38](), `Describe alternatives you've considered` [feature-request.yml:41-47](), and `Additional context` [feature-request.yml:50-56]().
- **Labels**: Automatically applies the `🦄 Feature Request` label [feature-request.yml:5]().

Sources:
- [.github/ISSUE_TEMPLATE/feature-request.yml:1-92]()

## Label Automation Configurations

The `.github/` directory also contains YAML files that configure the label automation used by the GitHub Actions workflows.

- **`.github/pr-auto-labels-by-branch.yml`**: Defines rules for applying labels to PRs based on their source and target branches.
- **`.github/pr-auto-labels-by-files.yml`**: Defines rules for applying labels to PRs based on the files changed within them.
- **`.github/issues-auto-labels.yml`**: Defines rules for applying labels to issues based on keywords or patterns found in their title or body.
- **`.github/pr-auto-comments.yml`**: Defines comments to be posted on PRs based on labels.
- **`.github/issues-auto-comments.yml`**: Defines comments to be posted on issues based on labels.

These configuration files work in conjunction with the `actions/labeler`, `github/issue-labeler`, and `peaceiris/actions-label-commenter` actions to provide a comprehensive automation system for managing PRs and issues.

Sources:
- [.github/pr-auto-labels-by-branch.yml]()
- [.github/pr-auto-labels-by-files.yml]()
- [.github/issues-auto-labels.yml]()
- [.github/pr-auto-comments.yml]()
- [.github/issues-auto-comments.yml]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/index.html](public/index.html)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/constants.js](public/scripts/constants.js)
- [public/scripts/extensions/caption/settings.html](public/scripts/extensions/caption/settings.html)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/openai.js](public/scripts/openai.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/tool-calling.js](public/scripts/tool-calling.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)
- [src/endpoints/avatars.js](src/endpoints/avatars.js)
- [src/endpoints/backends/chat-completions.js](src/endpoints/backends/chat-completions.js)
- [src/endpoints/characters.js](src/endpoints/characters.js)
- [src/endpoints/chats.js](src/endpoints/chats.js)
- [src/endpoints/content-manager.js](src/endpoints/content-manager.js)
- [src/endpoints/groups.js](src/endpoints/groups.js)
- [src/endpoints/presets.js](src/endpoints/presets.js)
- [src/endpoints/settings.js](src/endpoints/settings.js)
- [src/prompt-converters.js](src/prompt-converters.js)
- [src/users.js](src/users.js)
- [src/util.js](src/util.js)
- [tests/chat-info.test.js](tests/chat-info.test.js)

</details>





This page provides definitions for codebase-specific terms, jargon, and abbreviations used within the SillyTavern project. It is intended to assist onboarding engineers in navigating the relationship between domain-specific concepts and their technical implementations.

## Core System Terms

### Character Card
The data structure representing an AI persona. It includes visual assets (avatars) and metadata (name, description, personality). SillyTavern primarily uses the **Spec V2** format for PNG metadata embedding.
*   **Implementation**: Parsed and managed via `public/scripts/utils.js` and server-side in `src/endpoints/characters.js`. The `DiskCache` class in `src/endpoints/characters.js` manages caching of character data.
*   **Code Pointers**:
    *   `[public/scripts/utils.js:157-157]()` (Character filename generation via `getCharaFilename`)
    *   `[public/script.js:333-354]()` (Character management function imports)
    *   `[src/endpoints/characters.js:38-159]()` (DiskCache class definition)
    *   `[src/endpoints/characters.js:176-200]()` (readCharacterData function utilizing DiskCache)
*   **Sources**: `[public/script.js:333-354]()`, `[public/scripts/utils.js:157-157]()`, `[src/endpoints/characters.js:38-200]()`

### World Info (Lorebook)
A system for dynamic context injection based on keyword triggers. It allows the AI to "remember" specific world details only when they are mentioned in the chat history or character definitions.
*   **Implementation**: Managed by `public/scripts/world-info.js`. It uses a scanning engine to check text against defined keywords.
*   **Key Logic**:
    *   `world_info_logic`: Defines activation rules like `AND_ANY`, `AND_ALL`, and `NOT_ANY` `[public/scripts/world-info.js:33-38]()`.
    *   `scan_state`: Tracks the state of the evaluation (Initial, Recursion, etc.) `[public/scripts/world-info.js:43-60]()`.
    *   `world_info_insertion_strategy`: Determines the order of global vs. character-specific entries `[public/scripts/world-info.js:27-31]()`.
*   **Sources**: `[public/scripts/world-info.js:1-100]()`

### Slash Commands
A system for executing client-side and server-side functions via a `/command` syntax in the chat input. Commands can be nested, piped, and used within macros.
*   **Implementation**: The `SlashCommandParser` handles the orchestration. Commands are registered using `SlashCommandParser.addCommand`.
*   **Code Pointers**:
    *   `[public/script.js:191-191]()` (Imports for slash command related functions)
    *   `[public/scripts/slash-commands.js:106-111]()` (Parser initialization and registration)
    *   `[public/scripts/slash-commands.js:141-171]()` (Mapping of API connection commands in `CONNECT_API_MAP`)
    *   `[public/scripts/slash-commands/SlashCommandParser.js:1-50]()` (The parser engine definition)
*   **Sources**: `[public/script.js:191-191]()`, `[public/scripts/slash-commands.js:1-171]()`

---

## Technical Mapping: Natural Language to Code Entities

### Generation Pipeline Mapping
This diagram bridges the gap between user-facing "Generation" and the internal code entities that handle the request.

```mermaid
graph TD
    User["User Interface (index.html)"] -- "Click Send" --> Script["public/script.js: Generate()"]
    Script -- "Chat Completion" --> OAI["public/scripts/openai.js: sendOpenAIRequest()"]
    Script -- "Text Completion" --> TGen["public/scripts/textgen-settings.js: generateTextGenWithStreaming()"]
    
    OAI -- "POST /api/backends/chat-completions" --> ServerOAI["src/endpoints/backends/chat-completions.js: sendClaudeRequest() / sendOpenAIRequest()"]
    TGen -- "POST /api/backends/text-completions" --> ServerTGen["src/endpoints/backends/text-completions.js"]
    
    ServerOAI -- "Adapter Pattern" --> Conv["src/prompt-converters.js: convertClaudeMessages()"]
    ServerOAI -- "SSE Stream" --> Client["public/scripts/sse-stream.js: getEventSourceStream()"]
```
**Sources**: `[public/script.js:104-104]()`, `[public/scripts/openai.js:91-92]()`, `[public/scripts/textgen-settings.js:30-30]()`, `[public/scripts/sse-stream.js:48-48]()`, `[src/endpoints/backends/chat-completions.js:213-213]()`

### Data Persistence Mapping
How user data moves from the browser to the local filesystem.

```mermaid
graph LR
    subgraph "Client_Space"
        UI["UI_Input"] --> PU["public/scripts/power-user.js: power_user"]
        PU --> SD["public/script.js: saveSettingsDebounced()"]
    end

    subgraph "Network"
        SD -- "AJAX_POST_/api/settings/save" --> Route["server.js"]
    end

    subgraph "Server_Space"
        Route["server.js"] -- "express.Router()" --> SM["src/endpoints/settings.js"]
        SM -- "fs.writeFile()" --> File["/data/default-user/settings.json"]
    end
```
**Sources**: `[public/scripts/power-user.js:116-116]()`, `[public/script.js:79-79]()`, `[src/endpoints/settings.js:1-18]()`

---

## AI & Generation Jargon

### Context Template / Story String
A template that defines how the prompt is structured before being sent to the LLM. It typically includes variables like `{{description}}`, `{{personality}}`, and `{{chat}}`.
*   **Default Implementation**: `[public/scripts/power-user.js:90-90]()` defines the `defaultStoryString`.
*   **Macro Engine**: The `MacroEngine` and `MacroParser` handle the replacement of these variables within the string.
*   **Code Pointers**:
    *   `[public/scripts/power-user.js:88-88]()` (renderStoryString function)
*   **Sources**: `[public/scripts/power-user.js:88-90]()`

### Samplers and Presets
Parameters that control the randomness and creativity of the LLM (e.g., Temperature, Top-P, Typical-P).
*   **Management**: Handled via `PresetManager` and specific provider scripts.
*   **Code Pointers**:
    *   `[public/scripts/openai.js:138-140]()` (Max temperature constants for various providers)
    *   `[public/scripts/openai.js:175-202]()` (Definition of `chat_completion_sources` mapping)
    *   `[public/scripts/textgen-settings.js:35-36]()` (Initialization of text generation parameters)
    *   `[public/index.html:91-111]()` (UI elements for Kobold Presets)
*   **Sources**: `[public/scripts/openai.js:138-140]()`, `[public/scripts/openai.js:175-202]()`, `[public/scripts/textgen-settings.js:35-36]()`, `[public/index.html:91-111]()`

### Tokenizers
Engines used to count how many "tokens" a piece of text consumes. SillyTavern supports multiple tokenizers (Tiktoken, SentencePiece, Llama3) to match different model requirements.
*   **Implementation**: `public/scripts/tokenizers.js` (Client-side) and `src/endpoints/tokenizers.js` (Server-side).
*   **Key Function**: `getTokenCountAsync` is the primary entry point for counting tokens `[public/scripts/tokenizers.js:234-234]()`.
*   **Code Pointers**:
    *   `[public/scripts/openai.js:71-71]()` (Import of `countTokensOpenAIAsync` and `getTokenizerModel`)
    *   `[src/endpoints/backends/chat-completions.js:61-68]()` (Server-side tokenizer imports)
*   **Sources**: `[public/scripts/tokenizers.js:234-234]()`, `[public/scripts/openai.js:71-71]()`, `[src/endpoints/backends/chat-completions.js:61-68]()`

### Prompt Manager
A centralized system for managing various prompt components (Main Prompt, NSFW Prompt, Jailbreak) and their injection order/depth.
*   **Implementation**: `public/scripts/PromptManager.js`.
*   **Key Classes**: 
    *   `Prompt`: Represents an individual prompt entity.
    *   `PromptManager`: Orchestrates the assembly of messages for chat completion `[public/scripts/openai.js:41-43]()`.
*   **Logic**: `setupChatCompletionPromptManager` initializes the pipeline for OpenAI-compatible requests `[public/scripts/openai.js:91-91]()`.
*   **Code Pointers**:
    *   `[public/script.js:220-220]()` (Import of `registerPromptManagerMigration`)
*   **Sources**: `[public/scripts/PromptManager.js:1-50]()`, `[public/scripts/openai.js:41-43]()`, `[public/scripts/openai.js:91-91]()`, `[public/script.js:220-220]()`

---

## UI & Interaction Terms

### Power User Settings
A global object containing advanced configuration for UI behavior, formatting, and experimental features.
*   **Implementation**: `public/scripts/power-user.js`.
*   **Key Variable**: `export const power_user = { ... }` `[public/scripts/power-user.js:116-237]()`.
*   **Code Pointers**:
    *   `[public/script.js:82-82]()` (Import of `power_user`)
    *   `[public/style.css:70-89]()` (CSS variables referencing `SmartTheme` properties, which can be influenced by power user settings)
*   **Sources**: `[public/scripts/power-user.js:116-237]()`, `[public/script.js:82-82]()`, `[public/style.css:70-89]()`

### Extensions
Modular add-ons that provide extra functionality (e.g., Stable Diffusion, TTS, Expressions).
*   **Architecture**: Extensions are initialized via `initExtensions` in `public/scripts/extensions.js` `[public/script.js:190-190]()`.
*   **Context API**: Extensions interact with the core via `getContext()` `[public/scripts/extensions.js:5-5]()`.
*   **Code Pointers**:
    *   `[public/scripts/extensions/caption/settings.html:1-15]()` (Example of an extension's settings UI)
*   **Sources**: `[public/script.js:190-190]()`, `[public/scripts/extensions.js:5-5]()`, `[public/scripts/extensions/caption/settings.html:1-15]()`

### Personas
User-defined identities that represent the "human" side of the conversation.
*   **Implementation**: `public/scripts/personas.js`.
*   **Key Logic**: `initPersonas` and `setPersonaDescription` are used for identity management `[public/script.js:240-241]()`.
*   **Code Pointers**:
    *   `[public/scripts/world-info.js:26-26]()` (Import of persona-related functions)
    *   `[public/scripts/power-user.js:71-71]()` (Import of `persona_description_positions`)
*   **Sources**: `[public/script.js:240-241]()`, `[public/scripts/world-info.js:26-26]()`, `[public/scripts/power-user.js:71-71]()`

---

## System Abbreviations

| Abbreviation | Full Term | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **OAI** | OpenAI | Refers to OpenAI-compatible APIs (Claude, Mistral, etc.). | `public/scripts/openai.js` |
| **NAI** | NovelAI | A specific text generation provider. | `public/scripts/nai-settings.js` |
| **KAI** | KoboldAI | A popular local/distributed backend. | `public/scripts/kai-settings.js` |
| **SSE** | Server-Sent Events | Technology used for streaming responses. | `public/scripts/sse-stream.js` |
| **WI** | World Info | Contextual lore injection system. | `public/scripts/world-info.js` |
| **AN** | Author's Note | A short prompt injected at a specific depth. | `public/scripts/authors-note.js` |
| **QR** | Quick Reply | Executable buttons for chat automation. | `public/script.js:191-191` |
| **RAG** | Retrieval-Augmented Gen | Vector storage and retrieval system. | `public/scripts/extensions/vectors/index.js` |

**Sources**: `[public/scripts/openai.js:175-202]()`, `[public/scripts/world-info.js:27-31]()`, `[public/scripts/authors-note.js:219-219]()`, `[public/scripts/openai.js:48-48]()`, `[public/scripts/kai-settings.js:17-25]()`