<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 2 Core Architecture · fetched 2026-11-19 -->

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

