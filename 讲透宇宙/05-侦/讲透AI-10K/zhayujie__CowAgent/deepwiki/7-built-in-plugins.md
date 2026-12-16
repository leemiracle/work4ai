<!-- source: DeepWiki mcp.deepwiki.com · repo zhayujie/CowAgent · page 7 Built-in Plugins · fetched 2026-11-19 -->

# Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/context.py](bridge/context.py)
- [common/expired_dict.py](common/expired_dict.py)
- [plugins/README.md](plugins/README.md)
- [plugins/config.json.template](plugins/config.json.template)
- [plugins/dungeon/README.md](plugins/dungeon/README.md)
- [plugins/dungeon/dungeon.py](plugins/dungeon/dungeon.py)
- [plugins/finish/finish.py](plugins/finish/finish.py)
- [plugins/godcmd/README.md](plugins/godcmd/README.md)
- [plugins/godcmd/godcmd.py](plugins/godcmd/godcmd.py)
- [plugins/hello/hello.py](plugins/hello/hello.py)
- [plugins/plugin_manager.py](plugins/plugin_manager.py)
- [plugins/role/README.md](plugins/role/README.md)
- [plugins/role/role.py](plugins/role/role.py)
- [plugins/role/roles.json](plugins/role/roles.json)

</details>



CowAgent features a robust, bundled plugin ecosystem designed to extend the bot's functionality without modifying the core message pipeline. Plugins hook into the system via an event-driven architecture, allowing them to intercept, modify, or respond to messages before they reach the LLM or before they are sent back to the user [plugins/README.md:42-51]().

### Plugin Architecture Overview

The plugin system is managed by the `PluginManager` singleton [plugins/plugin_manager.py:36-38](). Plugins are registered using the `@plugins.register` decorator [plugins/plugin_manager.py:46-64]() and interact with the system through `EventContext` objects [plugins/event.py:43-47]().

**Plugin Execution Flow**
The table below describes the primary components involved in the plugin lifecycle.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Manager** | `PluginManager` | Handles scanning, loading, and priority sorting of plugins [plugins/plugin_manager.py:37-161](). |
| **Base Class** | `Plugin` | The abstract base class all plugins must inherit from [plugins/plugin.py:7-11](). |
| **Event Bus** | `Event` | Enum defining hooks like `ON_HANDLE_CONTEXT` and `ON_SEND_REPLY` [plugins/event.py:6-25](). |
| **Action Control** | `EventAction` | Controls if a message continues to the next plugin or breaks the chain [plugins/event.py:30-34](). |

**Natural Language to Code Mapping: Message Pipeline**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["User sends 'Hello'"]
        BotReply["Bot replies 'Hi'"]
    end

    subgraph "CodeEntitySpace"
        Channel["ChatChannel"]
        PM["PluginManager"]
        EC["EventContext"]
        
        subgraph "PluginHooks"
            H1["ON_HANDLE_CONTEXT"]
            H2["ON_DECORATE_REPLY"]
            H3["ON_SEND_REPLY"]
        end
    end

    UserMsg --> Channel
    Channel -->|creates| EC
    EC --> PM
    PM --> H1
    H1 -->|Bot Logic| H2
    H2 --> H3
    H3 --> Channel
    Channel --> BotReply
```
Sources: [plugins/plugin_manager.py:37-161](), [plugins/event.py:6-56](), [plugins/README.md:157-169]()

---

### Administrative Plugins
Administrative plugins provide the command-and-control interface for the bot. They typically use specific prefixes (like `#` or `/`) to distinguish commands from natural language.

*   **Godcmd**: The primary management plugin. It implements a two-tier command system: `COMMANDS` for general users (e.g., `#help`, `#reset`) and `ADMIN_COMMANDS` for authenticated administrators (e.g., `#stop`, `#reconf`, `#installp`) [plugins/godcmd/godcmd.py:20-134](). It handles admin authentication via a password-based `#auth` command [plugins/godcmd/godcmd.py:30-34]().
*   **CowCli**: A specialized management plugin that provides `/` prefix commands for managing skills, context, knowledge bases, and configurations.
*   **Finish**: A catch-all safety plugin with the lowest priority (`-999`). It intercepts any message starting with the plugin trigger prefix (default `$`) that wasn't handled by other plugins [plugins/finish/finish.py:11-38]().

For details, see [Administrative Plugins](#7.1).

Sources: [plugins/godcmd/godcmd.py:20-134](), [plugins/finish/finish.py:11-38]()

---

### Content and Behavior Plugins
These plugins modify how the bot perceives its identity or how it interacts with specific game-like or utility scenarios.

*   **Role**: Enables persona injection by setting the `system_prompt` in the bot's session [plugins/role/role.py:16-22](). It supports fuzzy matching for role names and loads definitions from `roles.json` [plugins/role/role.py:106-125]().
*   **Dungeon**: Transforms the bot into a text-adventure StoryTeller [plugins/dungeon/dungeon.py:15-41](). It uses an `ExpiredDict` to manage active game sessions and handle automatic cleanup [plugins/dungeon/dungeon.py:58-62]().
*   **Hello**: Handles welcome messages for new group members (`JOIN_GROUP`), group exits (`EXIT_GROUP`), and "pat-pat" interactions (`PATPAT`) [plugins/hello/hello.py:45-88]().
*   **Banwords & Keyword**: Provide content filtering using `WordsSearch` and automated replies triggered by specific keywords.

**System Entity Mapping: Role & Behavior Logic**

```mermaid
graph LR
    subgraph "LogicEntities"
        RP["RolePlay"]
        ST["StoryTeller"]
        ED["ExpiredDict"]
        HP["Hello"]
    end

    subgraph "DataStorage"
        RJ["roles.json"]
        PC["plugins/config.json"]
        CT["ContextType"]
    end

    RP -->|loads| RJ
    ST -->|uses| ED
    HP -->|checks| CT
    HP -->|reads| PC
```
Sources: [plugins/role/role.py:16-43](), [plugins/dungeon/dungeon.py:15-62](), [common/expired_dict.py:4-7](), [plugins/hello/hello.py:45-55]()

For details, see [Content and Behavior Plugins](#7.2).

---

### Tool Plugin (chatgpt-tool-hub)
The `Tool` plugin serves as the bridge to the `chatgpt-tool-hub` ecosystem. It allows the bot to utilize external tools like Python interpreters, web search, and terminal access.

*   **Triggers**: Typically uses the `$` prefix (configurable via `plugin_trigger_prefix`) to manually invoke tools.
*   **Safety**: Implements features like `terminal_nsfc_filter` and `think_depth` limits to ensure safe execution environment.
*   **Modes**: Supports "Pure Mode" for direct tool usage and "Multi-tool Mode" for complex task orchestration via `AppFactory`.

For details, see [Tool Plugin (chatgpt-tool-hub)](#7.3).

Sources: [plugins/README.md:15-20](), [plugins/config.json.template:1-48](), [plugins/role/role.py:140-140]()

---

