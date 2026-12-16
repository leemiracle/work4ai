<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 8 Extension Framework · fetched 2026-11-19 -->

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

