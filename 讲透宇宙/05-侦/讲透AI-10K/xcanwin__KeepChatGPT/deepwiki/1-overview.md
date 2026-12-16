<!-- source: DeepWiki mcp.deepwiki.com · repo xcanwin/KeepChatGPT · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/logo2.png](assets/logo2.png)
- [docs/README_EN.md](docs/README_EN.md)
- [docs/README_ES.md](docs/README_ES.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to KeepChatGPT, a userscript that enhances ChatGPT's stability, security, and user experience. KeepChatGPT addresses critical issues such as `NetworkError` interruptions, session timeouts, and content audit warnings while adding 11 innovative features to improve workflow efficiency.

For platform-specific installation instructions, see [Installation Guide](#2). For detailed technical architecture and subsystem documentation, see [Architecture](#3). For feature-by-feature usage documentation, see [Features Guide](#4).

## What is KeepChatGPT

KeepChatGPT is a browser userscript (~2000 lines) that runs via Tampermonkey or Stay and injects functionality into `chat.openai.com` and `chatgpt.com`. It is distributed under the GPL-2.0 license and has no funding—it is developed purely as an open-source project.

The userscript operates entirely client-side, modifying the ChatGPT web interface through DOM manipulation, CSS injection, and HTTP request interception. It requires no backend services and stores all configuration locally using the Greasemonkey storage API.

**Sources:** [KeepChatGPT.user.js:1-65](), [README.md:23-27]()

## Problem Statement

ChatGPT users experience significant disruptions due to:

| Error Type | Impact | Steps to Recover (Without KeepChatGPT) |
|------------|--------|----------------------------------------|
| `NetworkError when attempting to fetch resource` | Session timeout | 13 steps: Copy prompt → Refresh page → Navigate to conversation → Re-paste → Retry |
| `Something went wrong` | Generic failure | 10+ steps: Similar recovery workflow |
| `Conversation not found` | Lost context | Must start new conversation |
| `This content may violate our content policy` | Content blocked | Must rephrase or abandon query |

Additional issues include:
- Cloudflare risk control triggering false positives for certain IP ranges
- Session expiration requiring frequent page refreshes
- Heavy tracking/analytics requests (15-65 per page load) slowing performance
- Incomplete responses requiring manual "Continue" clicks

**Sources:** [README.md:54-65](), [docs/README_EN.md:58-65]()

## Core Value Proposition

KeepChatGPT reduces the 13-step error recovery workflow to 3 steps (77% reduction):

```mermaid
graph LR
    subgraph "Without KeepChatGPT"
        W1["User sends prompt"]
        W2["NetworkError occurs"]
        W3["Copy prompt<br/>Refresh page<br/>Wait for load<br/>Open conversation<br/>Paste prompt<br/>Resend<br/>...10 more steps"]
        W4["Get response"]
        W1 --> W2 --> W3 --> W4
    end
    
    subgraph "With KeepChatGPT"
        K1["User sends prompt"]
        K2["keepChat()<br/>maintains session"]
        K3["Get response"]
        K1 --> K2 --> K3
    end
```

**Diagram: Error Recovery Workflow Comparison**

This is achieved through proactive session management via the `keepChat()` function, which pings `/api/auth/session` at configurable intervals (default: 50-900 seconds) to prevent session expiration.

**Sources:** [README.md:117-136](), [KeepChatGPT.user.js:102]()

## System Architecture Overview

KeepChatGPT follows a monolithic userscript architecture with distinct functional subsystems:

```mermaid
graph TB
    subgraph "Browser Environment"
        TM["Tampermonkey/Stay<br/>Userscript Manager"]
        DOM["ChatGPT DOM<br/>chat.openai.com"]
    end
    
    subgraph "KeepChatGPT Core"
        INIT["loadKCG()<br/>Initialization"]
        
        subgraph "Infrastructure Layer"
            LANG["getLang() + tl()<br/>37-Language i18n"]
            STORAGE["sv() / gv()<br/>GM Storage Wrapper"]
            UI["ndialog() / ncheckbox()<br/>UI Components"]
            UTIL["$() / $$() / muob()<br/>DOM Utilities"]
        end
        
        subgraph "Feature Layer"
            KEEP["keepChat()<br/>Session Management"]
            DATASEC["nDataSecurity()<br/>Regex Filtering"]
            CLONE["nclonechat()<br/>Quick Edit"]
            COMPLETE["ncomplete()<br/>Auto-continue"]
            PURIFY["npurify()<br/>CSS Injection"]
            WIDESCREEN["nlargescreen()<br/>Layout Mod"]
            INTERCEPT["nintercept()<br/>Request Blocking"]
            EVERCHANGE["neverchanging()<br/>Sidebar++"]
            KEEN["nkeenobc()<br/>Bubble Style"]
            CANCELAUDIT["ncancelaudit()<br/>Policy Bypass"]
        end
        
        MENU["loadMenu()<br/>Settings Interface"]
    end
    
    subgraph "Persistence"
        GM["GM_setValue/getValue<br/>k_theme, k_interval,<br/>k_clonechat, etc."]
        IDB["IndexedDB<br/>Structured Data"]
    end
    
    subgraph "External Services"
        API["/api/auth/session<br/>Keep-alive Endpoint"]
    end
    
    TM -->|"@run-at document-body"| INIT
    INIT --> LANG
    INIT --> STORAGE
    INIT --> UI
    INIT --> UTIL
    
    STORAGE --> GM
    STORAGE --> IDB
    
    INIT --> KEEP
    INIT --> DATASEC
    INIT --> CLONE
    INIT --> COMPLETE
    INIT --> PURIFY
    INIT --> WIDESCREEN
    INIT --> INTERCEPT
    INIT --> EVERCHANGE
    INIT --> KEEN
    INIT --> CANCELAUDIT
    
    INIT --> MENU
    MENU --> UI
    
    KEEP -->|"Periodic ping"| API
    
    KEEP --> DOM
    DATASEC --> DOM
    CLONE --> DOM
    COMPLETE --> DOM
    PURIFY --> DOM
    WIDESCREEN --> DOM
    INTERCEPT --> DOM
    EVERCHANGE --> DOM
    KEEN --> DOM
```

**Diagram: KeepChatGPT System Architecture and Code Entity Map**

Key architectural patterns:
- **IIFE Execution**: Entire script wrapped in `(function() { 'use strict'; })()` for scope isolation
- **Utility-First**: Core DOM helpers (`$`, `$$`, `muob`) abstract common operations
- **Feature Toggles**: Each feature stores state with `k_*` prefix (e.g., `k_clonechat`, `k_datasecurity`)
- **Menu-Driven Configuration**: `loadMenu()` generates checkbox UI for all toggleable features
- **Localization by Detection**: `getLang()` detects browser language, falls back through language hierarchy

**Sources:** [KeepChatGPT.user.js:68-101](), [KeepChatGPT.user.js:108-172]()

## The 11 Core Features

KeepChatGPT's features are organized into five functional categories:

### Stability Features

| Feature | Function | Storage Key | Impact |
|---------|----------|-------------|--------|
| **Keep Active** | Session management via `keepChat()` | `k_interval` | Prevents NetworkError; 77% step reduction |
| **Modify Interval** | Configurable ping interval (50-900s) | `k_interval` | Balances stability vs. request frequency |

### Privacy Features

| Feature | Function | Storage Key | Impact |
|---------|----------|-------------|--------|
| **Intercept Tracking** | Blocks analytics/tracking requests | `k_nointercept` | Blocks 15-65 requests per page load |
| **Cancel Audit** | Bypasses content policy checks | `k_cancelaudit` | Reduces policy violation warnings |

### Productivity Features

| Feature | Function | Storage Key | Impact |
|---------|----------|-------------|--------|
| **Clone Conversation** | One-click edit via avatar click | `k_clonechat` | 10→4 step reduction for editing |
| **Complete Response** | Auto-clicks "Continue" button | `k_complete` | Extends response time from 60s to 330s |

### UI Enhancement Features

| Feature | Function | Storage Key | Impact |
|---------|----------|-------------|--------|
| **Purify Page** | Removes clutter elements | `k_cleanlyhome` | Cleaner interface |
| **Wide Display** | Expands chat container width | `k_largescreen` | Better readability |
| **Ever-changing** | Sidebar metadata (date, model) | `k_everchanging` | Quick conversation navigation |
| **Keen Observation** | Chat bubble styling | `k_keenobservation` | Visual distinction |

### Security Features

| Feature | Function | Storage Key | Impact |
|---------|----------|-------------|--------|
| **Data Security** | Regex-based PII filtering | `k_datasecurity` | Real-time sanitization & warnings |

**Sources:** [README.md:38-57](), [docs/README_EN.md:39-58]()

## Feature Initialization Flow

```mermaid
sequenceDiagram
    participant Browser
    participant TM as "Tampermonkey"
    participant loadKCG as "loadKCG()"
    participant getLang as "getLang()"
    participant loadMenu as "loadMenu()"
    participant Features as "Feature Functions"
    participant DOM as "ChatGPT DOM"
    participant Storage as "GM Storage"
    
    Browser->>TM: "Load chat.openai.com"
    TM->>loadKCG: "@run-at document-body"
    
    loadKCG->>getLang: "Detect language"
    getLang->>Storage: "gv('k_language')"
    Storage-->>getLang: "Language code"
    getLang-->>loadKCG: "[langIndex, langLocal, language]"
    
    loadKCG->>Storage: "Load feature toggles<br/>gv('k_clonechat'), etc."
    Storage-->>loadKCG: "Feature states"
    
    loadKCG->>loadMenu: "Build settings UI"
    loadMenu->>DOM: "Inject menu HTML"
    
    loadKCG->>Features: "Initialize enabled features<br/>keepChat(), nclonechat(), etc."
    Features->>DOM: "Attach event listeners<br/>Inject CSS<br/>Modify elements"
    
    loop "Every k_interval seconds"
        Features->>DOM: "keepChat() pings /api/auth/session"
    end
    
    loop "On user input"
        Features->>DOM: "nDataSecurity() scans input"
        Features->>DOM: "Display warnings if needed"
    end
```

**Diagram: Feature Initialization Sequence**

The initialization process follows this order:
1. Language detection via `navigator.languages` → `getLang()` → `tl()` for all UI strings
2. Storage hydration via `gv()` wrapper around `GM_getValue()`
3. UI construction via `loadMenu()` → `ncheckbox()` for each feature
4. Feature activation based on stored toggle states
5. Event listener registration for interactive features

**Sources:** [KeepChatGPT.user.js:174-186](), [KeepChatGPT.user.js:188-216]()

## Technical Stack

**Execution Environment:**
- Platform: Browser userscript (Tampermonkey, Violentmonkey, Stay)
- Runtime: JavaScript ES13+
- Target Sites: `chat.openai.com`, `chatgpt.com`
- Execution Timing: `@run-at document-body`

**APIs Used:**
- `GM_addStyle` - CSS injection
- `GM_addElement` - DOM element creation
- `GM_setValue` / `GM_getValue` - Persistent storage
- `GM_xmlhttpRequest` - Cross-origin requests
- `GM_cookie` - Cookie management
- `GM_info` - Script metadata
- `unsafeWindow` - Page context access

**Core Dependencies:**
- MutationObserver API - DOM change detection
- IndexedDB - Structured data storage
- Fetch API - HTTP requests (intercepted via proxy)
- CSS Custom Properties - Theme system

**Storage Schema:**

| Key Pattern | Example | Purpose |
|-------------|---------|---------|
| `k_theme` | `"light"` / `"dark"` | UI theme preference |
| `k_interval` | `900` | Keep-alive interval (seconds) |
| `k_language` | `"en"` / `"zh-CN"` | UI language code |
| `k_<feature>` | `k_clonechat: "true"` | Feature toggle state |
| `k_datasecblocklist` | Regex patterns | Data security rules |
| `k_lastupdate` | Unix timestamp | Last update check time |

**Sources:** [KeepChatGPT.user.js:44-65](), [KeepChatGPT.user.js:94-100]()

## Distribution Model

```mermaid
graph TD
    subgraph "Official Sources"
        GH["GitHub Raw<br/>xcanwin/KeepChatGPT/main/<br/>KeepChatGPT.user.js"]
        GF["GreasyFork<br/>Script ID: 462804"]
    end
    
    subgraph "Installation Methods"
        PC["PC: Tampermonkey<br/>Chrome/Firefox/Edge/Safari"]
        IOS["iOS: Stay App<br/>Safari"]
        ANDROID["Android: Firefox<br/>+ Tampermonkey"]
        HARMONY["HarmonyOS: Firefox<br/>+ Tampermonkey"]
    end
    
    subgraph "Unauthorized Copies"
        CHROME["Chrome Web Store<br/>⚠️ Paid clones"]
        EDGE["Edge Add-ons<br/>⚠️ Paid clones"]
    end
    
    GH -->|"Direct install"| PC
    GH -->|"Direct install"| IOS
    GH -->|"Direct install"| ANDROID
    GH -->|"Direct install"| HARMONY
    
    GF -->|"Direct install"| PC
    GF -->|"Direct install"| IOS
    GF -->|"Direct install"| ANDROID
    GF -->|"Direct install"| HARMONY
    
    style CHROME fill:#f99
    style EDGE fill:#f99
```

**Diagram: Distribution Channels and Installation Targets**

**Official Channels:**
- GitHub: [https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js]()
- GreasyFork: Script ID 462804

**Warning:** Chrome Web Store and Microsoft Edge Add-ons contain unauthorized paid copies of KeepChatGPT. These are not published by the original author and violate the GPL-2.0 license.

**Version Management:**
- Current version declared in userscript metadata: `// @version 32.5`
- Update checks via `GM_xmlhttpRequest` to GitHub/GreasyFork
- Version comparison logic in update checker

**Sources:** [README.md:77-96](), [KeepChatGPT.user.js:4](), [KeepChatGPT.user.js:63-64]()

## Localization System

KeepChatGPT supports 37 languages through an embedded JSON structure:

```mermaid
graph LR
    subgraph "Language Detection"
        NAV["navigator.languages"]
        GETLANG["getLang()"]
        STORAGE["gv('k_language')"]
    end
    
    subgraph "Language Data"
        INDEX["langIndex<br/>{Chinese: key}"]
        LOCAL["langLocal<br/>{key: translation}"]
    end
    
    subgraph "Translation Function"
        TL["tl(chinese_string)"]
        LOOKUP["Index lookup"]
        FALLBACK["Fallback to original"]
    end
    
    NAV --> GETLANG
    STORAGE --> GETLANG
    GETLANG --> INDEX
    GETLANG --> LOCAL
    
    TL --> LOOKUP
    LOOKUP --> INDEX
    INDEX --> LOCAL
    LOCAL --> FALLBACK
```

**Diagram: Localization System Architecture**

Supported languages include: Arabic, Bulgarian, Czech, Danish, German, Greek, English, Esperanto, Spanish, Finnish, French (France & Canada), Hebrew, Hungarian, Indonesian, Italian, Japanese, Georgian, Korean, Norwegian, Dutch, Polish, Portuguese (Brazil), Romanian, Russian, Slovak, Serbian, Swedish, Thai, Turkish, Ukrainian, Uyghur, Vietnamese, Chinese (Simplified & Traditional).

The translation function `tl(s)` accepts Chinese strings and returns the appropriate translation based on `langLocal`. If no translation exists, it returns the original string.

**Sources:** [KeepChatGPT.user.js:108-172](), [KeepChatGPT.user.js:176-186]()

## Update Mechanism

The userscript includes built-in update checking:

1. **Metadata declarations**: `@downloadURL` and `@updateURL` point to GitHub raw URLs
2. **Manual checks**: Menu option "Check for updates" triggers version comparison
3. **Version display**: Shows current version vs. latest available
4. **Auto-update**: Tampermonkey handles automatic updates if enabled

User is notified when:
- Current version: `cv` (当前版本)
- Latest discovered: `dl` (发现最新版)
- Already latest: `lv` (已是最新版)

**Sources:** [KeepChatGPT.user.js:63-64](), [README.md:40]()

## Development Context

**Project Metrics:**
- Single-file implementation: ~2000 lines
- Importance score: 395.84 (88% of repository)
- License: GPL-2.0-only
- Funding: None (passion project)
- Community: GitHub stars, GreasyFork users

**Development Tools:**
- `tools/kcg_i18n.py` - Manages 37-language translations using ChatGPT API
- `tools/kcg_doc_cdn.py` - Generates CDN-linked documentation

**Repository Structure:**
- `/KeepChatGPT.user.js` - Main script (88% importance)
- `/README.md` - Chinese documentation (28% importance)
- `/docs/README_EN.md` - English documentation
- `/docs/README_ES.md` - Spanish documentation
- `/assets/*` - Screenshots, logos, QR codes
- `/tools/*` - Development utilities (4% importance)

**Sources:** [README.md:1-296](), [docs/README_EN.md:1-298]()

---

**Next Steps:**
- For installation instructions, see [Installation Guide](#2)
- For architectural deep-dive, see [Architecture](#3)
- For feature documentation, see [Features Guide](#4)
- For development contributions, see [Development Guide](#5)

---

