<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 5 Data Management · fetched 2026-11-19 -->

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

