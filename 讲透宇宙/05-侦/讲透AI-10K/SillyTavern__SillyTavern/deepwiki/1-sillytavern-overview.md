<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 1 SillyTavern Overview · fetched 2026-11-19 -->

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

