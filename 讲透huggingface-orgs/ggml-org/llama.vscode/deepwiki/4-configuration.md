<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.vscode · page 4 Configuration · fetched 2026-11-18 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [src/configuration.ts](src/configuration.ts)

</details>



This page provides a high-level overview of the **llama-vscode** configuration system. The extension uses a centralized configuration model to manage connections to `llama.cpp` servers, model parameters, Retrieval-Augmented Generation (RAG) settings, and the agentic tool-calling system.

## Overview

The configuration system is anchored by the `Configuration` class [src/configuration.ts:9-164](). This class acts as a service locator for all settings defined in the `package.json` [package.json:234-235](). It synchronizes state between VS Code's workspace settings and the internal runtime components like `LlamaServer`, `Completion`, and `LlamaAgent`.

The system is categorized into four primary areas, each detailed in its own sub-page:

### 1. Extension Settings
Comprehensive reference for all standard VS Code settings. This includes fine-tuning the Fill-In-the-Middle (FIM) engine (e.g., `n_prefix`, `n_suffix`, `t_max_predict_ms`), configuring the RAG pipeline limits, and toggling specific agent tools (e.g., `tool_run_terminal_command_enabled`).
*   **Key Class:** `Configuration` [src/configuration.ts:9-107]()
*   **For details, see [Extension Settings](#4.1).**

### 2. Language Model Setup
Covers the "Four Pillars" of model roles: **Completion/FIM**, **Chat**, **Embeddings**, and **Tools**. It explains how to point the extension to different backends, whether they are local `llama.cpp` instances started via shell commands (`launch_completion`) or external OpenAI-compatible endpoints.
*   **Key Properties:** `endpoint`, `endpoint_chat`, `endpoint_embeddings`, `endpoint_tools` [src/configuration.ts:20-23]()
*   **For details, see [Language Model Setup](#4.2).**

### 3. Environments
Introduces the `Env` (Environment) abstraction. An environment is a saved preset containing a specific combination of models and settings. This allows users to quickly swap between a "Heavyweight" local setup and a "Lightweight" remote setup.
*   **Key Properties:** `envs_list`, `env_start_last_used` [src/configuration.ts:125-126]()
*   **For details, see [Environments](#4.3).**

### 4. UI and Translations
Documents the internationalization (i18n) system. The extension supports multiple languages (English, Bulgarian, German, Russian, Spanish, Chinese, French) using a static translation matrix.
*   **Key Logic:** `initUiLanguages` [src/configuration.ts:185-192]() and `translations` [src/translations.ts:1-5]()
*   **For details, see [UI and Translations](#4.4).**

## Configuration Data Flow

The following diagram illustrates how user settings flow from the VS Code UI into the core logic of the extension.

**Diagram: Configuration Resolution Flow**
```mermaid
graph TD
    subgraph "VS Code Space"
        User["User Settings UI"]
        JSON["settings.json"]
    end

    subgraph "Extension Logic (Configuration Class)"
        Config["Configuration Instance"]
        Update["updateConfigs()"]
        UI_Lang["initUiLanguages()"]
    end

    subgraph "Consumer Components"
        LS["LlamaServer"]
        Comp["Completion Provider"]
        Agent["LlamaAgent"]
        Webview["LlamaWebviewProvider"]
    end

    User --> JSON
    JSON -- "vscode.workspace.getConfiguration" --> Config
    Config --> Update
    Update -- "n_prefix / n_predict" --> Comp
    Update -- "endpoints / api_keys" --> LS
    Update -- "tool_enabled_flags" --> Agent
    Config --> UI_Lang
    UI_Lang -- "getUiText()" --> Webview
```
**Sources:** [src/configuration.ts:177-197](), [src/configuration.ts:185-192]()

## Model Role Mapping

The extension distinguishes between different model capabilities to optimize performance. A single `llama.cpp` server can handle multiple roles, or they can be distributed across different instances.

| Role | Configuration Property | Primary Use Case |
| :--- | :--- | :--- |
| **Completion** | `endpoint` | Inline code suggestions (FIM) |
| **Chat** | `endpoint_chat` | Sidebar chat conversations |
| **Embeddings** | `endpoint_embeddings` | RAG (Local file indexing) |
| **Tools** | `endpoint_tools` | Agentic tool-calling logic |

**Diagram: Entity Mapping - Config to Code**
```mermaid
classDiagram
    class "Configuration" {
        "endpoint" : string
        "endpoint_chat" : string
        "endpoint_embeddings" : string
        "endpoint_tools" : string
        "updateConfigs(config)" : void
    }

    class "LlamaServer" {
        "completion_endpoint" : string
        "chat_endpoint" : string
        "healthCheck()" : Promise
    }

    class "package.json" {
        "llama-vscode.endpoint" : default
        "llama-vscode.n_prefix" : 256
    }

    "package.json" ..> "Configuration" : defines properties
    "Configuration" --|> "LlamaServer" : provides endpoints
```
**Sources:** [src/configuration.ts:20-31](), [package.json:234-235]()

## Summary of Settings

| Category | Key Files | Purpose |
| :--- | :--- | :--- |
| **Definitions** | `package.json` | Declares settings visible in VS Code UI. |
| **Runtime State** | `src/configuration.ts` | Loads and provides settings to the app. |
| **Localization** | `src/translations.ts` | Contains the string matrix for supported languages. |

**Sources:** [src/configuration.ts:9-61](), [package.json:234-300](), [src/translations.ts:1-10]()

---

