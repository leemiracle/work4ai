<!-- source: DeepWiki mcp.deepwiki.com · repo xcanwin/KeepChatGPT · page 3 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [assets/logo2.png](assets/logo2.png)

</details>



This page provides a technical overview of KeepChatGPT's internal architecture, execution model, and major subsystems. It is the entry point for developers seeking to understand how the userscript works at a structural level.

For detailed information about specific subsystems, see:
- Core initialization and utilities: [Core Systems](#3.1)
- Keep-alive mechanism: [Session Management](#3.2)
- Regex-based input filtering: [Data Security](#3.3)
- CSS injection and DOM manipulation: [UI Enhancements](#3.4)
- Multi-language translation system: [Localization System](#3.5)

## Execution Model

KeepChatGPT is a single-file userscript (~2000 lines) that runs as an Immediately Invoked Function Expression (IIFE) within the browser's JavaScript environment. The userscript manager (Tampermonkey or Stay) injects the code into matching domains (`chat.openai.com` and `chatgpt.com`) at the `document-body` phase, ensuring the DOM is available but before full page load.

The execution model is:
1. **Injection**: Userscript manager injects code based on `@match` directives [KeepChatGPT.user.js:45-48]()
2. **IIFE Initialization**: Code executes immediately within an isolated scope [KeepChatGPT.user.js:68-70]()
3. **Strict Mode**: All execution occurs in `'use strict'` mode [KeepChatGPT.user.js:69]()
4. **Global State**: A single `global` object stores runtime state [KeepChatGPT.user.js:71]()
5. **Feature Activation**: Features initialize based on stored preferences and DOM availability

The `@grant` directives provide access to privileged userscript APIs: `GM_setValue`, `GM_getValue`, `GM_xmlhttpRequest`, `GM_addStyle`, `GM_addElement`, `GM_cookie`, `GM_info`, and `unsafeWindow` [KeepChatGPT.user.js:53-60]().

**Sources:** [KeepChatGPT.user.js:1-70]()

## Architectural Overview

```mermaid
graph TB
    subgraph "Browser Environment"
        TM["Tampermonkey/Stay<br/>Userscript Manager"]
        DOM["ChatGPT DOM<br/>React Application"]
        STORAGE["Browser Storage<br/>GM_setValue/getValue"]
    end
    
    subgraph "KeepChatGPT Core [KeepChatGPT.user.js:68-2000]"
        IIFE["IIFE Wrapper<br/>global object"]
        
        subgraph "Infrastructure Layer"
            UTIL["Utility Functions<br/>$, $$, muob"]
            STORE["Storage Wrappers<br/>sv, gv"]
            I18N["Localization<br/>getLang, tl"]
            IDB["IndexedDB Class<br/>structured data"]
        end
        
        subgraph "UI Layer"
            MENU["Menu System<br/>loadMenu, toggleMenu"]
            DIALOG["Dialog System<br/>ndialog, ncheckbox"]
            STYLE["Style Injection<br/>addStyle, GM_addStyle"]
        end
        
        subgraph "Feature Layer"
            KEEP["keepChat<br/>Session Management"]
            DATASEC["Data Security<br/>Regex Monitoring"]
            CLONE["cloneChat<br/>Conversation Cloning"]
            COMPLETE["Complete Response<br/>Auto-continue"]
            PURIFY["purifyPage<br/>UI Cleanup"]
            WIDE["Wide Display<br/>Layout Expansion"]
            INTERCEPT["interceptTracking<br/>Privacy Protection"]
            EVER["everChanging<br/>Sidebar Enhancement"]
            KEEN["Keen Observation<br/>Chat Styling"]
            CANCEL["Cancel Audit<br/>Policy Avoidance"]
        end
        
        INIT["loadKCG<br/>Initialization"]
    end
    
    TM -->|"injects at document-body"| IIFE
    IIFE -->|"initializes"| UTIL
    IIFE -->|"initializes"| STORE
    IIFE -->|"initializes"| I18N
    IIFE -->|"initializes"| IDB
    
    UTIL -->|"DOM queries"| DOM
    STORE -->|"persist preferences"| STORAGE
    I18N -->|"localizes UI"| MENU
    
    INIT -->|"creates"| MENU
    INIT -->|"applies"| STYLE
    INIT -->|"activates"| KEEP
    
    MENU -->|"user interactions"| DIALOG
    MENU -->|"toggle features"| DATASEC
    MENU -->|"toggle features"| CLONE
    
    KEEP -->|"XHR ping"| API["ChatGPT API<br/>/api/auth/session"]
    DATASEC -->|"monitors"| DOM
    CLONE -->|"manipulates"| DOM
    STYLE -->|"injects CSS"| DOM
    
    STORE -.->|"reads config"| KEEP
    STORE -.->|"reads config"| DATASEC
    STORE -.->|"reads blocklist"| DATASEC
```

**Sources:** [KeepChatGPT.user.js:68-758](), [KeepChatGPT.user.js:372-394](), [KeepChatGPT.user.js:451-758]()

## Code Organization

The single source file is organized into logical sections:

| Section | Line Range | Purpose |
|---------|------------|---------|
| **Metadata Block** | [1-65]() | Userscript configuration, descriptions in 37 languages, `@grant` directives |
| **IIFE & Global Setup** | [68-71]() | Function wrapper, global state object |
| **Utility Functions** | [73-102]() | DOM selectors (`$`, `$$`), mutation observer (`muob`), storage wrappers (`sv`, `gv`) |
| **Constants & Selectors** | [102-106]() | API endpoint construction, CSS selectors for ChatGPT elements |
| **Localization Data** | [108-186]() | `getLang` function with embedded 37-language JSON, `tl` translation function |
| **IndexedDB Class** | [188-298]() | Structured data storage abstraction |
| **Helper Functions** | [300-370]() | Date formatting, JSON formatting, HTML encoding, iframe management |
| **Session Management** | [372-394]() | `keepChat` function for keep-alive pinging |
| **UI Components** | [396-449]() | `ncheckbox` SVG generator, `ndialog` modal system |
| **Menu System** | [451-637]() | `loadMenu` with feature toggles, event handlers |
| **Configuration Loader** | [639-701]() | `setUserOptions` to restore saved preferences |
| **Menu Toggle** | [703-714]() | `toggleMenu` show/hide logic |
| **Main Initialization** | [716-758]() | `loadKCG` entry point, DOM injection |
| **Style Definitions** | [760-1500+]() | CSS via `addStyle`, multiple themes and features |
| **Feature Implementations** | [1500-2000]() | Individual feature functions |

The naming convention uses prefixed keys for storage: `k_*` for all persisted settings (e.g., `k_theme`, `k_interval`, `k_clonechat`) and `nmenuid_*` for menu item IDs [KeepChatGPT.user.js:459-474]().

**Sources:** [KeepChatGPT.user.js:1-2000]()

## Key Subsystems

### 1. Storage Layer

```mermaid
graph LR
    subgraph "Storage Wrappers"
        SV["sv(key, value)<br/>[94-96]"]
        GV["gv(key, value='')<br/>[98-100]"]
    end
    
    subgraph "GM API"
        GMSET["GM_setValue"]
        GMGET["GM_getValue"]
    end
    
    subgraph "Stored Configuration"
        THEME["k_theme: 'dark'/'light'"]
        INTERVAL["k_interval: 50-900"]
        FEATURES["k_clonechat<br/>k_cleanlyhome<br/>k_largescreen<br/>k_speakcompletely<br/>k_intercepttracking<br/>k_everchanging<br/>k_closeModer<br/>k_keenObservation"]
        BLOCKLIST["k_datasecblocklist<br/>regex patterns"]
        META["k_language<br/>k_lastupdate<br/>k_last_support_author<br/>k_showDebug"]
    end
    
    SV -->|"wraps"| GMSET
    GV -->|"wraps"| GMGET
    
    GMSET -.->|"persists"| THEME
    GMSET -.->|"persists"| INTERVAL
    GMSET -.->|"persists"| FEATURES
    GMSET -.->|"persists"| BLOCKLIST
    GMSET -.->|"persists"| META
```

The storage layer uses `GM_setValue` and `GM_getValue` for persistent key-value storage. All configuration keys use the `k_` prefix convention. The `sv` and `gv` wrapper functions provide a simplified API used throughout the codebase.

**Sources:** [KeepChatGPT.user.js:94-100]()

### 2. Localization System

```mermaid
graph TB
    NAVLANG["navigator.languages"]
    
    GETLANG["getLang()<br/>[108-172]"]
    LANGDATA["Embedded JSON<br/>lang.index + lang.local"]
    
    LANGINDEX["langIndex<br/>key mappings"]
    LANGLOCAL["langLocal<br/>translations for selected language"]
    LANGUAGE["language<br/>selected code"]
    
    TL["tl(s)<br/>[176-186]"]
    
    UI["UI Strings"]
    
    NAVLANG -->|"detects locale"| GETLANG
    GETLANG -->|"parses"| LANGDATA
    GETLANG -->|"returns tuple"| LANGINDEX
    GETLANG -->|"returns tuple"| LANGLOCAL
    GETLANG -->|"returns tuple"| LANGUAGE
    
    LANGINDEX -.->|"used by"| TL
    LANGLOCAL -.->|"used by"| TL
    TL -->|"translates"| UI
    
    STORAGE["k_language<br/>override"]
    STORAGE -.->|"overrides"| GETLANG
```

The system detects the user's preferred language from `navigator.languages`, falling back to Chinese if no match is found [KeepChatGPT.user.js:157-171](). The `tl` function translates strings by looking up the index and retrieving the localized value [KeepChatGPT.user.js:176-186]().

**Sources:** [KeepChatGPT.user.js:108-186]()

### 3. UI Component System

| Component | Function | Purpose |
|-----------|----------|---------|
| **Checkbox SVG** | `ncheckbox()` [396-402]() | Generates toggle switch SVG for menu items |
| **Modal Dialog** | `ndialog(title, content, buttonvalue, buttonfun, inputtype, inputvalue)` [404-449]() | Creates Tailwind-styled modal with configurable input types |
| **Menu System** | `loadMenu()` [451-637]() | Builds feature toggle menu with event handlers |
| **Menu Toggle** | `toggleMenu(action)` [703-714]() | Shows/hides menu with positioning |

The dialog system supports multiple input types: `'br'` (no input), `'img'` (image display), `'textarea'` (multi-line), and `'input'` (single-line) [KeepChatGPT.user.js:429-440]().

**Sources:** [KeepChatGPT.user.js:396-714]()

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant KCG as "KeepChatGPT<br/>loadKCG()"
    participant Menu as "Menu System"
    participant Storage as "GM Storage"
    participant Features as "Feature Functions"
    participant DOM as "ChatGPT DOM"
    
    Note over Browser,KCG: Initialization Phase
    Browser->>KCG: Inject at document-body
    KCG->>KCG: Initialize utilities ($, $$, muob)
    KCG->>KCG: Initialize i18n (getLang, tl)
    KCG->>KCG: Load IndexedDB class
    KCG->>DOM: Create iframe (#xcanwin)
    KCG->>DOM: Inject menu element (#kcg)
    KCG->>Menu: loadMenu() - build UI
    KCG->>Storage: Load preferences (gv)
    KCG->>KCG: setUserOptions() - restore state
    KCG->>Features: Activate enabled features
    
    Note over User,DOM: Runtime Phase
    User->>Menu: Click feature toggle
    Menu->>Storage: Save preference (sv)
    Menu->>Features: Activate/deactivate
    Features->>DOM: Apply changes (CSS/JS)
    
    Note over KCG,DOM: Keep-Alive Loop
    loop Every 50-900s
        KCG->>DOM: keepChat() via GM_xmlhttpRequest
    end
```

The initialization sequence in `loadKCG` creates the menu UI, loads stored preferences, and activates features. User interactions flow through the menu system to storage and feature functions. The keep-alive loop runs independently via `setInterval`.

**Sources:** [KeepChatGPT.user.js:716-758](), [KeepChatGPT.user.js:639-701]()

## Feature Implementation Pattern

All features follow a consistent architectural pattern:

```mermaid
graph TB
    MENU["Menu Item<br/>#nmenuid_XX"]
    CHECKBOX["Checkbox Toggle<br/>.checkbutton"]
    STORAGE["Storage Key<br/>k_featurename"]
    FUNCTION["Feature Function<br/>featureFunction(enabled)"]
    DOM["DOM Manipulation"]
    CSS["CSS Class Toggle"]
    
    MENU -->|"click event"| CHECKBOX
    CHECKBOX -->|"toggle .checked"| CHECKBOX
    CHECKBOX -->|"sv(key, value)"| STORAGE
    CHECKBOX -->|"call with boolean"| FUNCTION
    
    FUNCTION -->|"add/remove class"| CSS
    FUNCTION -->|"modify elements"| DOM
    
    RESTORE["setUserOptions()<br/>Restore on load"]
    STORAGE -.->|"gv(key)"| RESTORE
    RESTORE -.->|"add .checked"| CHECKBOX
    RESTORE -.->|"activate"| FUNCTION
```

**Example: Wide Display Feature**

The "展示大屏" (Wide Display) feature demonstrates this pattern:

1. **Menu item creation**: `<li id=nmenuid_ls>` with checkbox [KeepChatGPT.user.js:466-483]()
2. **Click handler**: Toggles `k_largescreen` storage and `.largescreen` CSS class [KeepChatGPT.user.js:584-592]()
3. **State restoration**: `setUserOptions` checks `gv("k_largescreen")` and applies on load [KeepChatGPT.user.js:672-675]()
4. **DOM effect**: CSS targeting `main.w-full.largescreen` expands layout [KeepChatGPT.user.js:1000+]()

**Sources:** [KeepChatGPT.user.js:451-637](), [KeepChatGPT.user.js:639-701]()

## Initialization Sequence

```mermaid
graph TD
    START["Userscript Injection<br/>@run-at document-body"]
    IIFE["IIFE Execution<br/>[68-70]"]
    GLOBAL["Create global object<br/>[71]"]
    UTILS["Define utilities<br/>$, $$, muob, sv, gv<br/>[73-100]"]
    CONST["Define constants<br/>u, selectors<br/>[102-106]"]
    I18N["Initialize i18n<br/>getLang(), tl()<br/>[108-186]"]
    IDB["Define IndexedDB class<br/>[188-298]"]
    HELPERS["Define helpers<br/>formatDate, setIfr, etc<br/>[300-370]"]
    KEEPCHAT["Define keepChat<br/>[372-394]"]
    UICOMP["Define UI components<br/>ncheckbox, ndialog<br/>[396-449]"]
    LOADMENU["Define loadMenu<br/>[451-637]"]
    SETOPTS["Define setUserOptions<br/>[639-701]"]
    TOGGLEMENU["Define toggleMenu<br/>[703-714]"]
    
    LOADKCG["Define loadKCG<br/>[716-758]"]
    
    EXEC_LOADKCG["Execute loadKCG"]
    WAIT_DOM["Wait for DOM<br/>muob symbol1_selector"]
    CREATE_UI["Create #kcg element"]
    CALL_LOADMENU["Call loadMenu()"]
    CALL_SETOPTS["Call setUserOptions()"]
    START_INTERVAL["Start keepChat interval"]
    
    START --> IIFE
    IIFE --> GLOBAL
    GLOBAL --> UTILS
    UTILS --> CONST
    CONST --> I18N
    I18N --> IDB
    IDB --> HELPERS
    HELPERS --> KEEPCHAT
    KEEPCHAT --> UICOMP
    UICOMP --> LOADMENU
    LOADMENU --> SETOPTS
    SETOPTS --> TOGGLEMENU
    TOGGLEMENU --> LOADKCG
    
    LOADKCG --> EXEC_LOADKCG
    EXEC_LOADKCG --> WAIT_DOM
    WAIT_DOM --> CREATE_UI
    CREATE_UI --> CALL_LOADMENU
    CALL_LOADMENU --> CALL_SETOPTS
    CALL_SETOPTS --> START_INTERVAL
```

The initialization is a two-phase process:

**Phase 1: Function Definition** (immediate on injection)
- All utility functions, classes, and feature implementations are defined but not executed
- This happens synchronously when the IIFE runs [KeepChatGPT.user.js:68-758]()

**Phase 2: DOM Integration** (waits for ChatGPT UI)
- The code waits for the ChatGPT navigation element via `muob` (mutation observer) monitoring `symbol1_selector` ("nav.flex") [KeepChatGPT.user.js:103-104]()
- Once detected, `loadKCG` is called to inject the KeepChatGPT menu [KeepChatGPT.user.js:716-758]()
- `loadMenu` builds the feature menu [KeepChatGPT.user.js:451-637]()
- `setUserOptions` restores saved preferences and activates features [KeepChatGPT.user.js:639-701]()
- Keep-alive interval begins based on `k_interval` setting

**Sources:** [KeepChatGPT.user.js:68-758]()

## Architectural Patterns

### 1. Mutation Observer Pattern

The `muob` utility wraps `MutationObserver` to react to DOM changes [KeepChatGPT.user.js:76-92]():

```javascript
muob(Selector, el, func)
```

This pattern is used to wait for ChatGPT elements to appear before injecting KeepChatGPT UI, avoiding race conditions with React's rendering.

### 2. Class-based CSS Toggling

Features manipulate the DOM by adding/removing CSS classes on `<body>` or specific elements:
- `body.kdark` - Dark theme [KeepChatGPT.user.js:895]()
- `body.kpurifypage` - Purified page [KeepChatGPT.user.js:1094]()
- `body.kkeenobservation` - Keen observation styling [KeepChatGPT.user.js:1108]()
- `main.w-full.largescreen` - Wide display [KeepChatGPT.user.js:1003]()

This approach keeps feature logic separate from styling and allows easy state management.

### 3. Storage-Driven State

All feature states persist to `GM_setValue` storage, making the system stateless across page reloads. The initialization code reads from storage to restore the previous configuration [KeepChatGPT.user.js:639-701]().

### 4. Iframe-based Cloudflare Bypass

The session management system uses a hidden iframe (`#xcanwin`) to handle Cloudflare challenges when pinging the session endpoint [KeepChatGPT.user.js:337-370](). If the API returns HTML instead of JSON, the iframe loads the URL to complete the challenge.

**Sources:** [KeepChatGPT.user.js:76-92](), [KeepChatGPT.user.js:337-370](), [KeepChatGPT.user.js:639-701](), [KeepChatGPT.user.js:760-1500]()

## Extension Points

Developers can extend KeepChatGPT by:

1. **Adding new features**: Follow the pattern in [Feature Implementation Pattern](#feature-implementation-pattern) above
2. **Adding languages**: Extend the `lang.local` object in `getLang` [KeepChatGPT.user.js:112-147]() (see [Localization System](#3.5) for workflow)
3. **Adding UI components**: Create new dialog types by extending `ndialog` input types [KeepChatGPT.user.js:429-440]()
4. **Adding storage keys**: Use the `k_*` prefix convention and access via `sv`/`gv` wrappers

For information about modifying the codebase or contributing, see [Development Guide](#5) and [Code Structure](#5.1).

**Sources:** [KeepChatGPT.user.js:108-186](), [KeepChatGPT.user.js:404-449](), [KeepChatGPT.user.js:94-100]()

---

