<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 7 User Interaction Systems · fetched 2026-11-19 -->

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

