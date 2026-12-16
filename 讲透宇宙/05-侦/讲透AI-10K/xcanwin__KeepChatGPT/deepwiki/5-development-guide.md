<!-- source: DeepWiki mcp.deepwiki.com · repo xcanwin/KeepChatGPT · page 5 Development Guide · fetched 2026-11-19 -->

# Developer Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [assets/logo2.png](assets/logo2.png)
- [tools/kcg_doc_cdn.py](tools/kcg_doc_cdn.py)
- [tools/kcg_i18n.py](tools/kcg_i18n.py)

</details>



This document provides technical information for developers who want to understand or contribute to the KeepChatGPT codebase. It covers the system architecture, code structure, key components, and development tools. For user-oriented documentation, see [User Guide](#4).

## 1. System Overview

KeepChatGPT is a browser UserScript that enhances the ChatGPT web interface with various features including session persistence, security improvements, UI enhancements, and more. The script runs in browsers via UserScript managers like Tampermonkey, intercepts network requests, modifies the DOM, and adds custom functionality to ChatGPT.

### 1.1. Technical Architecture

```mermaid
flowchart TD
    subgraph "Browser Environment"
        TM["UserScript Manager\n(Tampermonkey/Stay)"]
        KCG["KeepChatGPT.user.js"]
        CGUI["ChatGPT Web Interface"]
    end
    
    subgraph "Core Components"
        Init["Initialization\nloadKCG()"]
        Network["Network Handling\nhookFetch()"]
        Session["Session Management\nkeepChat()"]
        UI["UI Enhancements\naddStyle(), loadMenu()"]
    end
    
    subgraph "Storage & External"
        GM["GM_getValue/GM_setValue"]
        IDB["IndexedDB"]
        API["ChatGPT API"]
    end
    
    TM -->|"Injects"| KCG
    KCG -->|"Enhances"| CGUI
    CGUI <-->|"Communicates with"| API
    
    KCG --> Init
    Init --> Network
    Init --> UI
    Network -->|"Intercepts"| CGUI
    Network --> Session
    Session -->|"Keeps alive"| API
    
    KCG <-->|"Stores settings"| GM
    KCG <-->|"Stores data"| IDB
```

Sources: [KeepChatGPT.user.js:67-90]()

### 1.2. Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant KCG as KeepChatGPT
    participant ChatGPT as ChatGPT Web UI
    participant API as ChatGPT API
    
    Browser->>KCG: Load UserScript
    KCG->>KCG: loadKCG()
    KCG->>Browser: hookFetch()
    KCG->>ChatGPT: addStyle()
    KCG->>ChatGPT: loadMenu()
    
    User->>ChatGPT: Interact
    ChatGPT->>API: Request
    KCG->>API: Intercept & modify request
    API->>ChatGPT: Response
    KCG->>ChatGPT: Intercept & enhance response
    
    loop Session Maintenance
        KCG->>API: keepChat() periodic request
    end
```

Sources: [KeepChatGPT.user.js:67-90]()

## 2. Codebase Structure

The codebase follows a modular approach within a single main script file, with separate logical sections for different features and functionality.

### 2.1. Project Structure

```mermaid
graph TD
    subgraph "Main Script"
        KCG["KeepChatGPT.user.js"]
    end
    
    subgraph "Tools"
        I18N["kcg_i18n.py"]
    end
    
    subgraph "Assets"
        Logo["logo2.png"]
    end
    
    KCG -->|"Uses"| I18N
    KCG -->|"References"| Logo
```

Sources: [KeepChatGPT.user.js:1-10](), [tools/kcg_i18n.py:1-10]()

### 2.2. Main File Organization

The `KeepChatGPT.user.js` file is structured as follows:

| Section | Lines | Purpose |
|---------|-------|---------|
| Metadata | 1-64 | UserScript definition, metadata, and permissions |
| Core Initialization | 67-97 | Main function, utility functions, and startup |
| Internationalization | 99-176 | Language detection and translation system |
| Storage Utilities | 178-372 | Storage functions and IndexedDB implementation |
| Feature Modules | 373-700+ | Individual feature implementations |
| Main UI | 700-900+ | UI elements and menu functionality |
| Network Handling | 900-1100+ | Fetch API interception and request processing |

Sources: [KeepChatGPT.user.js:1-64](), [KeepChatGPT.user.js:67-97](), [KeepChatGPT.user.js:99-176]()

## 3. Core Components

### 3.1. Initialization Process

```mermaid
flowchart TD
    Start["Script Load"]
    LoadKCG["loadKCG()"]
    AddStyle["addStyle()"]
    HookFetch["hookFetch()"]
    LoadMenu["loadMenu()"]
    SetOpts["setUserOptions()"]
    
    Start --> LoadKCG
    LoadKCG --> AddStyle
    LoadKCG --> HookFetch
    LoadKCG --> LoadMenu
    LoadKCG --> SetOpts
    
    subgraph "Feature Initialization"
        SetOpts --> Features["Enable configured features"]
    end
```

Sources: [KeepChatGPT.user.js:67-97]()

The initialization process starts when the UserScript is loaded. The `loadKCG()` function initializes the script's components, including:

1. Adding custom styles with `addStyle()`
2. Hooking into the fetch API with `hookFetch()`
3. Loading the menu interface with `loadMenu()`
4. Setting user options with `setUserOptions()`

### 3.2. Network Request Handling

The network handling system is a critical component that intercepts API requests between the ChatGPT UI and the backend.

```mermaid
flowchart LR
    subgraph "Request Interception"
        Orig["Original fetch"]
        Hook["hookFetch()"]
        Inter["Process Request"]
        Send["Modified fetch"]
    end
    
    subgraph "Response Processing"
        Resp["API Response"]
        Process["Process Response"]
        Complete["completeResponse()"]
        Return["Return to UI"]
    end
    
    Orig -->|"Intercept"| Hook
    Hook --> Inter
    Inter -->|"Security checks"| Send
    Send --> Resp
    Resp --> Process
    Process -->|"If configured"| Complete
    Process --> Return
```

Sources: [KeepChatGPT.user.js:900-1100]()

The `hookFetch()` function replaces the native `fetch()` API to intercept requests and responses. This enables:

- Session management via `keepChat()`
- Data security features
- Response enhancement with `completeResponse()`
- Tracking prevention

### 3.3. Storage System

KeepChatGPT uses multiple storage mechanisms:

```mermaid
flowchart TD
    subgraph "Storage APIs"
        GM["GM_getValue/GM_setValue"]
        IDB["IndexedDB Class"]
    end
    
    subgraph "Helper Functions"
        SV["sv() function"]
        GV["gv() function"]
        IDBO["IndexedDB Operations"]
    end
    
    subgraph "Data Types"
        Settings["User Settings"]
        ConvoData["Conversation Data"]
        Cache["Cache Data"]
    end
    
    SV -->|"Wrapper for"| GM
    GV -->|"Wrapper for"| GM
    IDBO -->|"Methods of"| IDB
    
    Settings -->|"Stored via"| GM
    ConvoData -->|"Stored via"| IDB
    Cache -->|"Stored via"| IDB
```

Sources: [KeepChatGPT.user.js:178-185](), [KeepChatGPT.user.js:186-372]()

The storage system consists of:

1. Simple key-value storage using `GM_getValue`/`GM_setValue` wrapped by `gv()`/`sv()` functions
2. More complex data storage using the custom `IndexedDB` class for structured data storage

## 4. Feature Subsystems

### 4.1. Session Management

```mermaid
flowchart TD
    Hook["hookFetch()"]
    Keep["keepChat()"]
    Timer["setInterval()"]
    API["ChatGPT API"]
    
    Hook -->|"Initializes"| Keep
    Keep -->|"Sets up"| Timer
    Timer -->|"Periodic ping"| Keep
    Keep -->|"Maintains session"| API
```

Sources: [KeepChatGPT.user.js:900-1100]()

The session management system keeps ChatGPT sessions active by periodically sending requests to the server. The main components are:

- `keepChat()`: Manages the session keep-alive logic
- Timer system: Uses `setInterval()` to schedule periodic requests
- Configuration: Allows users to set the interval timing

### 4.2. Data Security

```mermaid
flowchart LR
    Input["User Input"]
    DataSec["Data Security Check"]
    Rules["Security Rules"]
    Process["Process Input"]
    Warn["Warning UI"]
    
    Input -->|"If enabled"| DataSec
    DataSec -->|"Checks against"| Rules
    DataSec -->|"If sensitive data found"| Warn
    DataSec -->|"Sanitize"| Process
    Input -->|"If disabled"| Process
```

Sources: [KeepChatGPT.user.js:373-700]()

The data security system protects sensitive information by:

1. Checking user input against configured security rules
2. Warning about potential sensitive data exposure
3. Sanitizing data before sending to the API
4. Using regular expressions for rule definitions

### 4.3. UI Enhancements

```mermaid
flowchart TD
    subgraph "UI Components"
        Menu["Menu System"]
        Clone["Clone Conversation"]
        Purify["Page Purification"]
        Wide["Wide Display Mode"]
    end
    
    subgraph "Implementation"
        Style["addStyle()"]
        DOM["DOM Manipulation"]
        Observer["Mutation Observer"]
    end
    
    Style -->|"Adds CSS for"| Menu
    Style -->|"Enables"| Wide
    Observer -->|"Triggers"| Clone
    Observer -->|"Enables"| Purify
    DOM -->|"Implements"| Menu
```

Sources: [KeepChatGPT.user.js:700-900]()

UI enhancements include:

- Menu system for configuring features
- Conversation cloning functionality
- Page purification to simplify the interface
- Wide display mode for better screen utilization

## 5. Internationalization System

### 5.1. Language Framework

```mermaid
flowchart TD
    subgraph "Language System"
        GetLang["getLang()"]
        TL["tl() Translation Function"]
        LangData["Language Data JSON"]
    end
    
    subgraph "External Tool"
        I18N["kcg_i18n.py"]
        LangAdd["lang_add()"]
        Format["format_json()"]
    end
    
    GetLang -->|"Selects"| LangData
    TL -->|"Uses"| GetLang
    TL -->|"Translates UI strings"| UI["UI Components"]
    
    I18N -->|"Generates"| LangData
    LangAdd -->|"Updates"| LangData
    LangData -->|"Formatted by"| Format
```

Sources: [KeepChatGPT.user.js:99-176](), [tools/kcg_i18n.py:1-179]()

The internationalization system consists of:

1. `getLang()`: Detects user language and loads appropriate translations
2. `tl()`: Translates UI strings based on the selected language
3. Language data structure: Maintains translations for all supported languages
4. `kcg_i18n.py`: Python tool for managing translations

### 5.2. Translation Management

The `kcg_i18n.py` tool is used for adding and updating translations. It:

1. Takes a new string and its translations
2. Adds it to the language data structure
3. Formats the output for insertion into the script

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Tool as kcg_i18n.py
    participant Lang as Language Data
    participant Script as UserScript
    
    Dev->>Tool: New string + translations
    Tool->>Lang: lang_add() adds to structure
    Tool->>Lang: format_json() formats output
    Dev->>Script: Update language data
    Script->>Script: getLang() loads new translations
```

Sources: [tools/kcg_i18n.py:42-53](), [tools/kcg_i18n.py:60-72]()

## 6. Development Workflow

### 6.1. Adding New Features

To add a new feature to KeepChatGPT:

1. Add necessary functions to the UserScript
2. Implement feature initialization in the loadKCG() flow
3. Add UI elements to the menu system
4. Add strings to the internationalization system
5. Update documentation

### 6.2. Translation Process

```mermaid
flowchart LR
    subgraph "Translation Process"
        New["New UI String"]
        Trans["Generate Translations"]
        Update["Update Language Data"]
        Test["Test in Different Languages"]
    end
    
    New --> Trans
    Trans -->|"Use kcg_i18n.py"| Update
    Update --> Test
```

Sources: [tools/kcg_i18n.py:1-37]()

To add a new translation:

1. Define the string to be translated
2. Generate translations for all supported languages
3. Run `kcg_i18n.py` with the new translations
4. Copy the output into the `lang` variable in the UserScript
5. Test that translations appear correctly in the interface

## 7. Contributing Guidelines

### 7.1. Code Style

The KeepChatGPT project follows these code style guidelines:

1. Use IIFE (Immediately Invoked Function Expression) for script encapsulation
2. Utilize utility functions for common operations
3. Implement feature toggling via the menu system
4. Ensure all UI strings are internationalized

### 7.2. Testing Process

Before submitting changes:

1. Test the script with Tampermonkey in multiple browsers
2. Verify functionality with different ChatGPT UI versions
3. Test with different language settings
4. Ensure no console errors or memory leaks

## 8. Conclusion

This documentation provides an overview of the KeepChatGPT codebase architecture, main components, and development workflow. For specific implementation details, refer to the inline comments in the source code. For user-oriented documentation, see the [User Guide](#4).

---

