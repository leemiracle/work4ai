# Page: Overview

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

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README_EN.md](docs/README_EN.md)
- [docs/README_ES.md](docs/README_ES.md)

</details>



## Purpose and Scope

This document provides comprehensive instructions for installing the KeepChatGPT UserScript across different browsers and operating systems. KeepChatGPT is a browser extension that enhances ChatGPT's functionality by providing session persistence, error prevention, data security, and UI improvements.

For information about using KeepChatGPT features after installation, see the [User Guide](#4).

## Installation System Architecture

The following diagram illustrates how KeepChatGPT integrates with your browser and ChatGPT:

```mermaid
flowchart TD
    User(["User"]) --- Browser["Web Browser"]
    Browser --- USM["UserScript Manager\n(Tampermonkey/Stay)"]
    USM --- KCG["KeepChatGPT.user.js"]
    KCG --- ChatGPT["ChatGPT Web Interface"]
    
    subgraph "Installation Components"
        Browser
        USM
        KCG
    end
    
    KCG -.->|"loadKCG()"| Features["Features:\n- Auto-refresh\n- Keep-alive\n- Data Security\n- UI Enhancements"]
    KCG -.->|"hookFetch()"| Network["Network Stabilization"]
    KCG -.->|"addStyle()"| UI["UI Improvements"]
```

Sources: [README.md:92-97]()

## Supported Platforms and Prerequisites

Before installing KeepChatGPT, ensure you have the necessary components based on your platform:

| Platform | Recommended Browser | UserScript Manager | Access Method |
|----------|---------------------|-------------------|---------------|
| Windows/macOS/Linux | Chrome, Firefox, Edge | Tampermonkey | Direct browser installation |
| iOS | Safari | Stay | App Store installation |
| Android/HarmonyOS | Firefox | Tampermonkey | Browser add-on installation |

Sources: [README.md:92-112]()

## Installation Process Overview

```mermaid
flowchart LR
    A["Choose Platform"] --> B["Install UserScript Manager"]
    B --> C["Install KeepChatGPT Script"]
    C --> D["Access ChatGPT Website"]
    D --> E["Verify Installation"]
    
    subgraph "Platform Selection"
        PC["PC: Chrome/Firefox/Edge\n+ Tampermonkey"]
        iOS["iOS: Safari + Stay"]
        Android["Android/HarmonyOS:\nFirefox + Tampermonkey"]
    end
    
    A --- PC
    A --- iOS
    A --- Android
```

Sources: [README.md:92-112]()

## Desktop Installation (Windows, macOS, Linux)

### Step 1: Install Tampermonkey

1. Open your preferred browser (Chrome, Firefox, or Edge)
2. Visit the Tampermonkey official website: https://www.tampermonkey.net/
3. Select the version for your browser and install it
4. Follow the browser's extension installation prompts

Sources: [README.md:94]()

### Step 2: Install KeepChatGPT Script

1. With Tampermonkey installed, visit the official KeepChatGPT script URL:
   - **GitHub (Recommended)**: https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js
2. Tampermonkey will automatically detect the `.user.js` file and display an installation page
3. Click the "Install" button to add the script
4. Verify the script appears in your Tampermonkey dashboard with status "Enabled"

The script metadata block at [KeepChatGPT.user.js:1-30]() defines the script name, version, and execution rules. Once installed, the script will execute automatically when you visit `https://chat.openai.com/*` or `https://chatgpt.com/*`.

Sources: [README.md:83-84](), [README.md:95]()

### Step 3: Access ChatGPT

1. Navigate to ChatGPT at https://chat.openai.com/chat
2. The script will automatically execute via Tampermonkey's `@match` rule
3. The main initialization function `loadKCG()` will execute, injecting UI elements and activating features
4. Verify installation by checking for KeepChatGPT menu elements in the page

Sources: [README.md:96]()

## Mobile Installation

### iOS Installation (iPhone and iPad)

```mermaid
flowchart TD
    A["Install Stay App\nfrom App Store"] --> B["Configure Stay\nPermissions"]
    B --> C["Add KeepChatGPT Script URL\nto Stay"]
    C --> D["Enable Script for\nchat.openai.com"]
    D --> E["Visit ChatGPT\nin Safari Browser"]
```

#### Detailed Steps:

1. Install the "Stay" app from the App Store
   - Direct link: https://apps.apple.com/app/id1591620171
2. Open Stay and follow the setup instructions
3. In Stay, add the KeepChatGPT script:
   - Go to the Scripts tab
   - Add the official script URL: https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js
4. Enable the script for the ChatGPT domain
5. Open Safari and visit https://chat.openai.com/chat

Sources: [README.md:106-112]()

### Android and HarmonyOS Installation

```mermaid
flowchart TD
    A["Install Firefox Browser\nfrom App Store"] --> B["Open Firefox\nAdd-ons Menu"]
    B --> C["Install Tampermonkey\nAdd-on"]
    C --> D["Visit KeepChatGPT\nScript URL"]
    D --> E["Install the Script"]
    E --> F["Visit ChatGPT\nin Firefox"]
```

#### Detailed Steps:

1. Install Firefox browser:
   - From Google Play Store (Android)
   - From Huawei App Gallery (HarmonyOS): https://appgallery.huawei.com/app/C31765
   - From official website: https://www.mozilla.org/firefox/browsers/mobile/android/
2. Open Firefox and install Tampermonkey:
   - Tap the menu button (three dots in bottom right)
   - Navigate to Add-ons > Add-ons Manager
   - Find Tampermonkey and tap the "+" button
3. Install the KeepChatGPT script:
   - Navigate to https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js
   - Tap "Install" when prompted
4. Open ChatGPT in Firefox at https://chat.openai.com/chat

Sources: [README.md:98-104]()

## Official Installation Sources

**⚠️ Critical Security Warning**: Only install from official sources listed below. Unauthorized copies exist that charge users for a free script.

### Official Channels ✅

| Source | URL | Status |
|--------|-----|--------|
| GitHub | https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js | ✅ Official & Recommended |

### Unauthorized Sources ❌

The following sources contain **plagiarized versions** that charge users for free software:

| Source | Status | Warning |
|--------|--------|---------|
| Chrome Web Store | ❌ Unauthorized | Someone copied KeepChatGPT and requires payment. Not uploaded by the author. |
| Microsoft Edge Add-ons | ❌ Unauthorized | Someone copied KeepChatGPT and requires payment. Not uploaded by the author. |

The author only distributes KeepChatGPT as a free userscript through GitHub. Any paid versions are unauthorized.

Sources: [README.md:79-91](), [docs/README_EN.md:79-92]()

## Verifying Installation

### Visual Indicators

After successful installation and page load, you should observe:

1. **Menu Interface**: The KeepChatGPT menu should appear on the page, created by the `loadMenu()` function
2. **UI Modifications**: CSS injections from `addStyle()` should be visible if "Purify Page" or other UI features are enabled
3. **Console Output**: Open browser DevTools Console (F12) - the script logs initialization steps if debug mode is enabled

### Functional Verification

Test core functionality:

| Feature | Test Method | Expected Behavior |
|---------|-------------|-------------------|
| Keep Active | Use ChatGPT for 5+ minutes | No `NetworkError` interruptions |
| Session Persistence | Send multiple prompts | Responses complete without refresh needed |
| Menu Access | Click KeepChatGPT menu | Settings dialog opens with feature toggles |

### Technical Verification

Check Tampermonkey dashboard:
- Script status shows "Enabled"
- Execution count increments when visiting ChatGPT
- No error indicators in the dashboard

If verification fails, see the Troubleshooting section below.

Sources: [README.md:116-136]()

## Technical Details: Script Initialization Sequence

When the page loads, KeepChatGPT executes the following initialization sequence:

### Initialization Flow

```mermaid
flowchart TD
    TM["Tampermonkey Engine"] --> IIFE["IIFE Wrapper Execution\n(Immediately Invoked)"]
    IIFE --> LoadKCG["loadKCG()\nMain Initialization"]
    LoadKCG --> Storage["Initialize Storage\nsv() / gv() wrappers\nGM_setValue / GM_getValue"]
    LoadKCG --> I18N["Load Localization\ngetLang() / tl()"]
    LoadKCG --> HookFetch["hookFetch()\nIntercept Network"]
    LoadKCG --> AddStyle["addStyle()\nInject CSS"]
    LoadKCG --> LoadMenu["loadMenu()\nCreate UI Controls"]
    
    HookFetch --> KeepChat["keepChat()\nSession Management"]
    HookFetch --> InterceptTrack["Intercept Tracking Requests"]
    
    LoadMenu --> Features["Feature Toggles\n- k_clonechat\n- k_cleanlyhome\n- k_largescreen\n- k_datasec"]
    
    Storage --> Config["Load User Config\nk_theme, k_interval,\nk_language, etc."]
    Config --> LoadMenu
```

### Core Functions Executed on Install

| Function | Location | Purpose |
|----------|----------|---------|
| `loadKCG()` | Main entry point | Orchestrates initialization |
| `sv()` / `gv()` | Storage wrappers | Persist settings via `GM_setValue`/`GM_getValue` |
| `getLang()` | Localization | Detect browser language |
| `tl()` | Translation | Translate UI strings |
| `hookFetch()` | Network interception | Override `fetch()` for monitoring |
| `keepChat()` | Session management | Ping `/api/auth/session` every N seconds |
| `addStyle()` | UI styling | Inject CSS for themes and layouts |
| `loadMenu()` | Menu creation | Build settings interface |

### Storage Keys Initialized

On first run, the script initializes storage with default values using the `k_*` prefix convention:

- `k_theme`: `'light'` or `'dark'`
- `k_interval`: Default `50` seconds (keep-alive ping interval)
- `k_language`: Browser language or `'zh-CN'` fallback
- `k_clonechat`, `k_cleanlyhome`, `k_largescreen`: Feature toggle booleans
- `k_datasec`, `k_datasecblocklist`: Data security settings

Sources: [README.md:116-136]()

## Troubleshooting Installation Issues

### Script Not Installing

**Symptoms**: Clicking the install URL does nothing, or Tampermonkey doesn't show installation dialog.

**Solutions**:
1. Verify Tampermonkey is installed and enabled (check browser extensions page)
2. Ensure you're using the official script URL: https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js
3. The URL must serve raw JavaScript with `.user.js` extension for Tampermonkey detection
4. Try opening Tampermonkey dashboard manually and using "Install from URL" feature
5. Restart browser if extension is newly installed

### KeepChatGPT Not Appearing on Page

**Symptoms**: Script shows as installed but no visible changes on ChatGPT.

**Solutions**:
1. Check Tampermonkey dashboard - verify script status is "Enabled"
2. Verify the `@match` patterns include your URL (`https://chat.openai.com/*` or `https://chatgpt.com/*`)
3. Open browser console (F12) and check for JavaScript errors
4. Hard refresh the page (Ctrl+F5 or Cmd+Shift+R)
5. Clear browser cache and cookies for `openai.com` domain
6. Check if another userscript or browser extension is conflicting

### Mobile Browser Compatibility

**Platform-Specific Requirements**:
- **iOS**: Only Safari with Stay app is supported. Chrome/Firefox on iOS cannot run userscripts due to Apple restrictions
- **Android**: Firefox is required. Chrome on Android does not support userscript managers
- **HarmonyOS**: Use Firefox from Huawei App Gallery

### Network-Related Issues Post-Installation

If you still experience `NetworkError` after installation:

1. **Check Keep-Alive Status**: Open KeepChatGPT menu and verify "Keep Active" feature is enabled
2. **Adjust Interval**: Increase the keep-alive interval from default 50s to 150-900s via "Modify Interval" setting
3. **Cloudflare Challenges**: The script includes an iframe-based Cloudflare bypass. Check browser console for bypass logs
4. **Network Configuration**: Try different networks if using VPN/proxy - some IPs may be rate-limited by Cloudflare

### Permission Issues

Some features require specific Tampermonkey permissions granted in the script metadata `@grant` directives:
- `GM_setValue` / `GM_getValue`: For persistent storage
- `GM_addStyle`: For CSS injection
- `unsafeWindow`: For accessing page JavaScript context

If permissions are missing, reinstall from the official source.

Sources: [README.md:137-176]()

## Next Steps

After successful installation, refer to the [User Guide](#4) for information about configuring and using KeepChatGPT's features such as:

- Auto-refresh capability
- Data security features
- UI enhancements
- Conversation cloning
- Wide display mode

For developers interested in the technical architecture, see the [UserScript Architecture](#3) page.

---

# Page: Architecture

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

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [assets/logo2.png](assets/logo2.png)

</details>



This page documents the foundational systems of KeepChatGPT: the initialization sequence, core utility functions, storage abstraction layer, and UI component framework. These systems provide the infrastructure upon which all features are built.

For session management and keep-alive mechanisms, see [Session Management](#3.2). For the localization infrastructure, see [Localization System](#3.5). For feature-specific UI enhancements, see [UI Enhancements](#3.4).

## Execution Model

KeepChatGPT executes as an Immediately Invoked Function Expression (IIFE) within a userscript environment. The script is injected at `document-body` time and maintains a global state object throughout the page lifecycle.

**Execution Flow**

```mermaid
graph TD
    Inject["Tampermonkey/Stay<br/>Script Injection<br/>@run-at document-body"]
    IIFE["IIFE Wrapper<br/>(function() { 'use strict'; })()"]
    GlobalInit["Global State Initialization<br/>var global = {}"]
    UtilDef["Utility Function Definitions<br/>$, $$, muob, sv, gv"]
    LangInit["Language System Init<br/>getLang(), tl()"]
    DBClass["IndexedDB Class Definition"]
    MainWait["Wait for DOM Symbols<br/>symbol1_selector, symbol2_selector"]
    LoadKCG["loadKCG()<br/>Main Initialization"]
    Runtime["Feature Runtime<br/>Intervals, Observers, Listeners"]
    
    Inject --> IIFE
    IIFE --> GlobalInit
    GlobalInit --> UtilDef
    UtilDef --> LangInit
    LangInit --> DBClass
    DBClass --> MainWait
    MainWait --> LoadKCG
    LoadKCG --> Runtime
    
    LoadKCG -.->|creates| Menu["loadMenu()"]
    LoadKCG -.->|initializes| Iframe["setIfr()"]
    LoadKCG -.->|applies| UserOpts["setUserOptions()"]
    LoadKCG -.->|injects| Styles["addStyle()"]
```

Sources: [KeepChatGPT.user.js:68-758]()

The script wraps all code in an IIFE starting at line 68, ensuring strict mode execution and namespace isolation. The `global` object at line 71 serves as the shared state container, though most state is persisted via GM storage APIs.

## Core Utility Functions

### DOM Query Wrappers

KeepChatGPT defines three fundamental DOM utilities that all other code depends on:

| Function | Purpose | Parameters | Return Type |
|----------|---------|------------|-------------|
| `$` | Single element query | `(Selector, el?)` | Element or null |
| `$$` | Multi-element query | `(Selector, el?)` | NodeList |
| `muob` | Mutation observer | `(Selector, el, func)` | void |

**Implementation Details**

```mermaid
graph LR
    Dollar["$<br/>querySelector wrapper"]
    DoubleDollar["$$<br/>querySelectorAll wrapper"]
    Muob["muob<br/>MutationObserver wrapper"]
    
    Dollar -->|"returns single Element"| DOM["ChatGPT DOM"]
    DoubleDollar -->|"returns NodeList"| DOM
    Muob -->|"watches for"| Selector["CSS Selector"]
    
    Selector -->|"when found"| Callback["func(target)"]
    Callback -->|"sets"| DataAttr["data-duplicate='true'"]
    
    Muob -->|"observes"| ObsConfig["childList: true<br/>subtree: true"]
```

Sources: [KeepChatGPT.user.js:73-92]()

The `$` function at line 73 is a convenience wrapper for `querySelector`, accepting an optional element context (defaults to `document`). The `$$` function at line 74 follows the same pattern for `querySelectorAll`.

The `muob` function (lines 76-92) implements a critical pattern: it watches for specific DOM elements to appear, executes a callback once when found, and prevents duplicate execution via the `data-duplicate` attribute. This pattern is used extensively for feature injection into ChatGPT's React-rendered interface.

**MutationObserver Configuration**

The `muob` observer is configured with `childList: true` and `subtree: true` (lines 88-91), allowing it to detect new elements anywhere in the subtree. The duplicate prevention mechanism (lines 81-84) is essential because React may re-render components multiple times.

### Storage Abstraction Layer

**Storage Wrapper Functions**

```mermaid
graph TB
    subgraph "Application Layer"
        Features["Feature Implementations"]
    end
    
    subgraph "Storage Abstraction"
        SV["sv(key, value)<br/>Set Value"]
        GV["gv(key, default)<br/>Get Value"]
    end
    
    subgraph "Greasemonkey APIs"
        GMSET["GM_setValue(key, value)"]
        GMGET["GM_getValue(key, default)"]
    end
    
    Features -->|"save config"| SV
    Features -->|"load config"| GV
    SV --> GMSET
    GV --> GMGET
    
    GMSET -.->|"persists to"| Storage["Browser Storage<br/>Cross-session persistence"]
    GMGET -.->|"reads from"| Storage
```

Sources: [KeepChatGPT.user.js:94-100]()

The `sv` and `gv` functions (lines 94-100) provide a thin abstraction over Greasemonkey's storage APIs. While minimal, this abstraction allows for potential future enhancements (e.g., serialization, validation) without modifying feature code.

**Storage Key Naming Convention**

All storage keys use the `k_` prefix convention:

| Key Pattern | Purpose | Type | Example |
|-------------|---------|------|---------|
| `k_theme` | Theme setting | string | `"dark"` or `"light"` |
| `k_interval` | Keep-alive interval | number | `50` to `900` |
| `k_showDebug` | Debug iframe visibility | boolean | `true` or `false` |
| `k_closeModer` | Cancel audit feature | boolean | `true` or `false` |
| `k_datasecblocklist` | Regex security rules | string | Multi-line regex patterns |
| `k_clonechat` | Clone conversation feature | boolean | `true` or `false` |
| `k_cleanlyhome` | Purify page feature | boolean | `true` or `false` |
| `k_largescreen` | Wide display feature | boolean | `true` or `false` |
| `k_speakcompletely` | Complete response feature | boolean | `true` or `false` |
| `k_intercepttracking` | Intercept tracking feature | boolean | `true` or `false` |
| `k_everchanging` | Enhanced sidebar feature | boolean | `true` or `false` |
| `k_keenObservation` | Keen observation styling | boolean | `true` or `false` |
| `k_language` | UI language | string | `"en"`, `"zh-CN"`, etc. |
| `k_lastupdate` | Last update check timestamp | number | Unix timestamp |
| `k_last_support_author` | Last sponsor prompt timestamp | number | Unix timestamp |

Sources: [KeepChatGPT.user.js:342-701]()

## UI Component System

KeepChatGPT implements a custom UI component system that creates dialogs, checkboxes, and menus using vanilla JavaScript. All components follow ChatGPT's design language using Tailwind CSS classes.

### Component Architecture

```mermaid
graph TB
    subgraph "Component Constructors"
        Ndialog["ndialog()<br/>Modal Dialog Builder"]
        Ncheckbox["ncheckbox()<br/>Toggle Checkbox SVG"]
        LoadMenu["loadMenu()<br/>Main Menu Constructor"]
    end
    
    subgraph "Menu Structure"
        MenuList["<ul> Container"]
        MenuItem1["<li id='nmenuid_af'>"]
        MenuItem2["<li id='nmenuid_ds'>"]
        MenuItemN["<li id='nmenuid_*'>"]
        
        MenuList --> MenuItem1
        MenuList --> MenuItem2
        MenuList --> MenuItemN
    end
    
    subgraph "Dialog Structure"
        DialogOverlay["Fixed Overlay<br/>z-50 bg-black/50"]
        DialogContent["Popover Container<br/>max-w-xl rounded-2xl"]
        DialogHeader["Header<br/>px-4 pb-4 pt-5"]
        DialogBody["Body<br/>p-4 sm:p-6"]
        DialogButtons["Button Container<br/>mt-5 flex gap-3"]
        
        DialogOverlay --> DialogContent
        DialogContent --> DialogHeader
        DialogContent --> DialogBody
        DialogBody --> DialogButtons
    end
    
    LoadMenu -->|"creates"| MenuList
    MenuItem1 -->|"may append"| Ncheckbox
    MenuItem1 -.->|"onclick calls"| Ndialog
    
    Ndialog -->|"builds"| DialogOverlay
```

Sources: [KeepChatGPT.user.js:396-637]()

### ncheckbox Component

The `ncheckbox` function (lines 396-402) creates a toggleable checkbox SVG element. It returns a cloned SVG node with the `checkbutton` class.

**Structure:**
- SVG viewBox: `0 0 45 30`
- Unchecked state: Gray background with white circle on left
- Checked state (via CSS): Background changes, circle slides right
- Controlled by `.checkbutton.checked` CSS class

The checkbox is toggled by calling `classList.toggle('checked')` on the element, which triggers CSS transitions defined in the stylesheet.

Sources: [KeepChatGPT.user.js:396-402]()

### ndialog Component

The `ndialog` function (lines 404-449) is a modal dialog builder with flexible content types:

**Parameters:**

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `title` | string | Dialog title | `'KeepChatGPT'` |
| `content` | string | HTML content for body | `''` |
| `buttonvalue` | string | Primary button label | `'OK'` |
| `buttonfun` | function | Button click callback | Returns input element |
| `inputtype` | string | Input element type | `'br'` (no input) |
| `inputvalue` | string | Default input value | `''` |

**Input Types:**

- `'br'`: No input field (display-only dialog)
- `'textarea'`: Multi-line text input (10rem height)
- `'img'`: Image display with src set to `inputvalue`
- `'input'`: Single-line text input

**Dialog Lifecycle:**

```mermaid
sequenceDiagram
    participant Caller
    participant ndialog
    participant DOM
    participant User
    
    Caller->>ndialog: ndialog(title, content, ...)
    ndialog->>ndialog: Create <div> with structure
    ndialog->>ndialog: Set input field based on inputtype
    ndialog->>DOM: appendChild(ndivalert)
    DOM->>User: Display modal overlay
    
    alt User clicks OK
        User->>ndialog: Click .kdialogbtn
        ndialog->>buttonfun: Call with dialog element
        buttonfun->>buttonfun: Process .kdialoginput value
        buttonfun->>ndialog: Save to storage
        ndialog->>DOM: remove()
    else User clicks Cancel
        User->>ndialog: Click .kdialogclose
        ndialog->>DOM: remove()
    end
```

Sources: [KeepChatGPT.user.js:404-449]()

The dialog uses Tailwind CSS utility classes for responsive design (`sm:` breakpoints) and follows ChatGPT's design tokens (`bg-token-main-surface-primary`, `border-black/10`).

### loadMenu Component

The `loadMenu` function (lines 451-637) constructs the main settings menu and binds all feature toggle handlers.

**Menu Items:**

| Menu ID | Label Key | Has Checkbox | Handler Function |
|---------|-----------|--------------|------------------|
| `nmenuid_af` | "调整间隔" | No | Opens interval dialog |
| `nmenuid_ds` | "数据安全" | No | Opens regex rules editor |
| `nmenuid_cm` | "取消审计" | Yes | Toggles `k_closeModer` |
| `nmenuid_ko` | "明察秋毫" | Yes | Toggles `k_keenObservation` + CSS class |
| `nmenuid_cc` | "克隆对话" | Yes | Toggles `k_clonechat` + `cloneChat()` |
| `nmenuid_sc` | "言无不尽" | Yes | Toggles `k_speakcompletely` |
| `nmenuid_pp` | "净化页面" | Yes | Toggles `k_cleanlyhome` + CSS class |
| `nmenuid_ls` | "展示大屏" | Yes | Toggles `k_largescreen` + CSS class |
| `nmenuid_it` | "拦截跟踪" | Yes | Toggles `k_intercepttracking` |
| `nmenuid_ec` | "日新月异" | Yes | Toggles `k_everchanging` |
| `nmenuid_dm` | "暗色主题" | Yes | Toggles `k_theme` + CSS class |
| `nmenuid_sd` | "显示调试" | Yes | Toggles `k_showDebug` + iframe visibility |
| `nmenuid_cu` | "检查更新" | No | Calls `checkForUpdates()` |
| `nmenuid_ap` | "赞赏鼓励" | No | Calls `supportAuthor()` |
| `nmenuid_ab` | "关于" | No | Opens GitHub link |

**Menu Toggle Pattern:**

Most menu items follow a consistent toggle pattern:
1. Check if checkbox has `checked` class
2. Update storage via `sv()`
3. Apply/remove CSS class on `body` or relevant element
4. Toggle the `checked` class on the checkbox

Sources: [KeepChatGPT.user.js:451-637]()

## Initialization Sequence

The `loadKCG` function (lines 716-758) orchestrates the entire initialization process once ChatGPT's DOM structure is ready.

**Initialization Flow Diagram**

```mermaid
sequenceDiagram
    participant Script
    participant loadKCG
    participant DOM as ChatGPT DOM
    participant Storage
    participant UI
    
    Script->>loadKCG: Check if #kcg exists
    alt #kcg already exists
        loadKCG-->>Script: Return early
    end
    
    loadKCG->>DOM: setIfr(u)
    Note over loadKCG,DOM: Create debug iframe<br/>for /api/auth/session
    
    loadKCG->>DOM: Create #kcg button
    loadKCG->>DOM: Detect symbol1_selector (nav.flex)
    
    alt symbol1_selector found
        loadKCG->>DOM: Insert #kcg with PC styling
        Note over loadKCG: Full text: "KeepChatGPT by xcanwin"
    else symbol2_selector found
        loadKCG->>DOM: Insert #kcg with mobile styling
        Note over loadKCG: Icon only
    end
    
    loadKCG->>UI: loadMenu()
    Note over UI: Create menu <ul> with 15 items
    
    loadKCG->>UI: Attach click listeners
    loadKCG->>UI: Attach mouseleave listener
    
    loadKCG->>Storage: Get user_info.image_url
    loadKCG->>DOM: Set CSS custom properties
    Note over loadKCG,DOM: --keenobservation-user-image-url<br/>--keenobservation-assistant-image-url
    
    loadKCG->>UI: addStyle()
    Note over UI: Inject 1700+ lines of CSS
    
    loadKCG->>Storage: setUserOptions()
    Note over Storage: Apply saved preferences<br/>Initialize features
```

Sources: [KeepChatGPT.user.js:716-758]()

### Key Initialization Steps

**1. Guard Clause (line 718-720)**

The function returns early if `#kcg` already exists, preventing duplicate initialization.

**2. Iframe Creation (line 721)**

Calls `setIfr(u)` to create the debug iframe that will be used for Cloudflare bypass and session management. The `u` constant (line 102) is constructed dynamically from `GM_info.script.namespace` to obfuscate the API endpoint `/api/auth/session`.

**3. Logo Button Creation (lines 723-729)**

The `#kcg` button displays the KeepChatGPT branding. Two variations exist:
- PC version (`_symbol1_innerHTML`): Shows icon + full text
- Mobile version (`_symbol2_innerHTML`): Shows icon only

The icon source is obtained from `GM_info.script.icon` or falls back to GitHub raw URL.

**4. DOM Insertion Strategy (lines 731-744)**

```mermaid
graph LR
    LoadKCG["loadKCG()"]
    
    Symbol1Check{{"symbol1_selector<br/>nav.flex exists?"}}
    Symbol2Check{{"symbol2_selector<br/>exists?"}}
    
    LoadKCG --> Symbol1Check
    Symbol1Check -->|Yes| PC["Insert with PC styling<br/>kcg-pc class<br/>Full text displayed"]
    Symbol1Check -->|No| Symbol2Check
    Symbol2Check -->|Yes| Mobile["Insert with mobile styling<br/>kcg-mb class<br/>Icon only"]
    
    PC -->|"insertBefore at"| Nav["nav.flex childNodes[0]"]
    Mobile -->|"insertBefore at"| StickyDiv["div.sticky childNodes[0]"]
```

Sources: [KeepChatGPT.user.js:731-744]()

The script detects whether it's running on desktop or mobile by checking for specific DOM selectors. The `symbol1_selector` (`"nav.flex"`) indicates desktop layout, while `symbol2_selector` would indicate mobile (though mobile branch is commented out as of line 736).

**5. Menu and Event Binding (lines 745-752)**

After inserting the button, `loadMenu()` is called to create the menu structure. Event listeners are attached:
- Click on `#kcg`: Adds `kshow` class to menu
- Mouseleave on menu: Removes `kshow` class

**6. CSS Custom Properties (lines 754-755)**

Sets CSS variables for the "Keen Observation" feature:
- `--keenobservation-user-image-url`: User's profile image from `user_info.image_url`
- `--keenobservation-assistant-image-url`: ChatGPT's favicon

**7. Style Injection (line 756)**

Calls `addStyle()` to inject the complete stylesheet (1700+ lines) via `GM_addStyle`.

**8. User Options Application (line 757)**

Calls `setUserOptions()` to read stored preferences and initialize enabled features.

Sources: [KeepChatGPT.user.js:716-758]()

## Helper Utilities

KeepChatGPT defines several helper functions used throughout the codebase:

### Formatting Functions

| Function | Purpose | Input | Output | Location |
|----------|---------|-------|--------|----------|
| `formatDate` | Human-readable date | Date object or timestamp | Localized string | [line 300-302]() |
| `formatDate2` | Compact date format | Date object | `HH:MM`, `Mon`, or `M/D` | [line 304-319]() |
| `formatJson` | Pretty-print JSON | JSON string | `<pre>` formatted HTML | [line 321-328]() |
| `htmlEncode` | Escape HTML entities | Plain text | HTML-safe string | [line 330-335]() |

**formatDate2 Logic:**

```mermaid
graph TD
    Input["formatDate2(dt)"]
    SameDay{"dt is today?"}
    SameWeek{"dt within<br/>7 days?"}
    
    Input --> SameDay
    SameDay -->|Yes| Time["Return 'HH:MM'"]
    SameDay -->|No| SameWeek
    SameWeek -->|Yes| Weekday["Return weekday<br/>'Mon', '周一'"]
    SameWeek -->|No| MonthDay["Return 'M/D'"]
```

Sources: [KeepChatGPT.user.js:304-319]()

The `formatDate2` function provides context-aware date formatting, showing time for today's messages, weekday for recent messages, and month/day for older messages. It respects the user's language setting (Chinese vs. English weekday names).

### setIfr Function

The `setIfr` function (lines 337-370) manages the debug iframe used for Cloudflare bypass and session monitoring.

**Iframe Lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> CheckExists: setIfr(u) called
    CheckExists --> CreateIframe: #xcanwin doesn't exist
    CheckExists --> UpdateSrc: #xcanwin exists
    
    CreateIframe --> SetProperties: Create <iframe id="xcanwin">
    SetProperties --> AttachOnload: Set style, src
    AttachOnload --> CheckDebug: Attach onload handler
    CheckDebug --> Append: if k_showDebug
    Append --> [*]
    
    UpdateSrc --> SetSrc: Update iframe.src
    SetSrc --> [*]
    
    state AttachOnload {
        [*] --> LoadEvent
        LoadEvent --> ParseContent: Get innerText
        ParseContent --> CheckExpires: Look for "expires"
        ParseContent --> CheckCloudflare: Look for CF challenge
        CheckExpires --> FormatDisplay: Format as JSON
        CheckCloudflare --> LogBypass: Log "BypassCF"
        FormatDisplay --> [*]
        LogBypass --> [*]
    }
```

Sources: [KeepChatGPT.user.js:337-370]()

The iframe serves two purposes:
1. **Cloudflare Bypass**: When `/api/auth/session` returns a Cloudflare challenge page, the iframe automatically handles the JavaScript challenge
2. **Session Monitoring**: When debug mode is enabled, displays the session expiration date

The onload handler (lines 350-362) parses the iframe content and logs relevant information to the console.

### toggleMenu Function

The `toggleMenu` function (lines 703-714) controls menu visibility with proper positioning:

```mermaid
graph LR
    Toggle["toggleMenu(action)"]
    Show{{"action === 'show'?"}}
    
    Toggle --> Show
    Show -->|Yes| RemoveHide["Remove 'khide' class"]
    Show -->|No| AddHide["Add 'khide' class"]
    
    RemoveHide --> Position["Calculate position<br/>left: #kcg.right + 20px<br/>top: #kcg.top"]
    Position --> Display["Menu becomes visible"]
    
    AddHide --> Hide["Menu becomes hidden"]
```

Sources: [KeepChatGPT.user.js:703-714]()

The menu is positioned dynamically based on the `#kcg` button's bounding rectangle, ensuring it appears adjacent to the logo regardless of window size.

### setUserOptions Function

The `setUserOptions` function (lines 639-701) applies stored user preferences at initialization:

**Initialization Pattern:**

For each feature, it:
1. Reads the stored value via `gv()`
2. If enabled, adds the `checked` class to the corresponding checkbox
3. Applies the CSS class or calls the feature initialization function

**Special Initialization Logic:**

- **Update Checker** (lines 692-695): Automatically checks for updates on first run and every 3 days
- **Sponsor Prompt** (lines 697-700): Shows sponsor dialog on first run and every 30 days

Sources: [KeepChatGPT.user.js:639-701]()

## IndexedDB Class

The `IndexedDB` class (lines 188-298) provides a promise-based wrapper around the IndexedDB API for structured data storage.

**Class Structure:**

```mermaid
classDiagram
    class IndexedDB {
        -dbName: string
        -storeName: string
        +constructor(dbName, storeName)
        +open() Promise~IDBDatabase~
        +operate(operation, item) Promise
        +operate_get(id) Promise
        +store() Promise~IDBObjectStore~
        +get(id) Promise
        +add(item) Promise
        +put(item) Promise
        +delete(item) Promise
    }
    
    note for IndexedDB "Object store uses keyPath: 'id'<br/>Index: 'name' (non-unique)"
```

Sources: [KeepChatGPT.user.js:188-298]()

**Usage Pattern:**

```javascript
const db = new IndexedDB('myDatabase', 'myStore');
await db.add({ id: 1, name: 'example', data: {...} });
const item = await db.get(1);
await db.put({ id: 1, name: 'updated', data: {...} });
await db.delete({ id: 1 });
```

The class is currently defined but not actively used in the main feature implementations. It appears to be infrastructure for potential future features requiring client-side structured storage beyond the key-value GM storage.

Sources: [KeepChatGPT.user.js:188-298]()

---

## Summary

The core systems provide a solid foundation for feature development:

- **Execution Model**: IIFE wrapper with strict mode, global state container
- **DOM Utilities**: `$`, `$$`, and `muob` for efficient DOM manipulation
- **Storage Layer**: `sv`/`gv` wrappers with `k_*` key naming convention
- **UI Components**: `ndialog`, `ncheckbox`, and `loadMenu` for consistent interface
- **Initialization**: `loadKCG` orchestrates startup sequence and feature activation
- **Helpers**: Date formatting, HTML escaping, JSON formatting utilities

All features built on top of these systems share a consistent architecture: storage-backed configuration, CSS class-based UI state, and menu-driven user interaction.

---

# Page: Session Management

# Session Management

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



This page documents the session management subsystem of KeepChatGPT, focusing on the Keep Active mechanism. It explains how the `keepChat` function maintains active ChatGPT sessions through periodic pinging to `/api/auth/session`, handles Cloudflare challenges via iframe bypass, and prevents the common 13-step error recovery workflow. For information about data security features, see page 3.3. For UI enhancements, see page 3.4.

## Overview of Session Management Architecture

KeepChatGPT's session management system centers on the `keepChat` function, which performs periodic health checks to the `/api/auth/session` endpoint. When direct API access fails (often due to Cloudflare protection), the system uses an iframe-based fallback via `setIfr` to bypass challenges.

**Session Management Architecture**

```mermaid
flowchart TD
    User["User Browser"]
    ChatGPTPage["chat.openai.com DOM"]
    CloudFlare["Cloudflare Protection Layer"]
    SessionAPI["/api/auth/session"]
    
    subgraph KeepChatGPTScript["KeepChatGPT Script"]
        Timer["setInterval Timer"]
        keepChat["keepChat()"]
        setIfr["setIfr()"]
        iframeEl["#xcanwin iframe element"]
    end
    
    Timer -->|"Every k_interval seconds"| keepChat
    keepChat -->|"GM_xmlhttpRequest"| SessionAPI
    SessionAPI -->|"200 OK + session data"| keepChat
    SessionAPI -->|"Cloudflare challenge"| keepChat
    keepChat -->|"On failure"| setIfr
    setIfr -->|"Create/update"| iframeEl
    iframeEl -->|"Navigate to"| SessionAPI
    SessionAPI --> CloudFlare
    CloudFlare -->|"JS challenge"| iframeEl
    iframeEl -->|"Execute JS + cookies"| CloudFlare
    CloudFlare -->|"Session data"| iframeEl
    iframeEl -->|"onload event"| setIfr
    
    ChatGPTPage -.->|"User interaction"| User
    keepChat -.->|"Console log: expires"| User
```

Sources: [KeepChatGPT.user.js:102](), [KeepChatGPT.user.js:335-368](), [KeepChatGPT.user.js:370-392]()

## Session Management Mechanism

The core of KeepChatGPT's session management is the `keepChat()` function, which performs periodic health checks to maintain the ChatGPT session. This prevents the session from timing out due to inactivity, which is a common issue users face when using the ChatGPT web interface.

### Session Refresh Process

```mermaid
sequenceDiagram
    participant User
    participant KCG as "KeepChatGPT"
    participant API as "ChatGPT API"
    
    Note over KCG: Timer triggers keepChat()
    KCG->>API: GET request to auth/session endpoint
    alt Success (200 OK)
        API->>KCG: Return session data with expiry
        Note over KCG: Log expiry date
    else Failure or CloudFlare challenge
        API->>KCG: Error or CloudFlare page
        KCG->>KCG: Call setIfr() to handle via iframe
    end
    Note over KCG: Wait for next interval
```

The session refresh mechanism operates with these key components:

1. **Auth Session Endpoint**: A specially crafted URL stored in the `u` variable for accessing the ChatGPT session API
2. **keepChat Function**: Makes periodic requests to maintain session
3. **Iframe Fallback**: Uses an iframe approach when direct requests fail

Sources: [KeepChatGPT.user.js:93-93](), [KeepChatGPT.user.js:370-392]()

### The keepChat Function

The `keepChat` function is implemented at [KeepChatGPT.user.js:370-392](). It performs the following operations:

1. **Makes an HTTP GET request** to the session endpoint using `GM_xmlhttpRequest`
2. **Parses the JSON response** to extract session expiration data
3. **Logs the expiration timestamp** in ISO format to the console
4. **Falls back to iframe approach** if the request fails or returns an unexpected response

The session endpoint URL is constructed dynamically at [KeepChatGPT.user.js:102]():

```javascript
const u = `/api/${GM_info.script.namespace.slice(33, 34)}uth/s${GM_info.script.namespace.slice(28, 29)}ssion`;
```

This obfuscation technique constructs `/api/auth/session` by extracting characters from the namespace URL, likely to avoid detection by automated content filters.

**keepChat Execution Flow**

```mermaid
flowchart TD
    Start["keepChat() called"]
    GMRequest["GM_xmlhttpRequest to /api/auth/session"]
    ParseJSON["Parse response.responseText as JSON"]
    CheckExpires["Check json.expires field"]
    LogExpires["console.log: expires at ISO timestamp"]
    SetIfrFallback["Call setIfr()"]
    End["Return"]
    
    Start --> GMRequest
    GMRequest -->|"Success"| ParseJSON
    GMRequest -->|"Network error / Cloudflare"| SetIfrFallback
    ParseJSON --> CheckExpires
    CheckExpires -->|"Valid expires field"| LogExpires
    CheckExpires -->|"Missing/invalid"| SetIfrFallback
    LogExpires --> End
    SetIfrFallback --> End
```

Sources: [KeepChatGPT.user.js:370-392](), [KeepChatGPT.user.js:102]()

### Periodic Execution via setInterval

The `keepChat` function is invoked periodically using `setInterval`. The interval duration is user-configurable and stored using the Greasemonkey storage API as `k_interval`.

| Configuration Key | Type | Default | Range | Description |
|------------------|------|---------|-------|-------------|
| `k_interval` | Integer | N/A | 50-900 seconds | Time between session refresh pings |

The interval timer is set up during script initialization. Users can adjust this value through the menu interface, which saves the preference using `sv("k_interval", value)` (wrapper for `GM_setValue`). The README recommends a minimum of 50 seconds, while the author typically uses 900 seconds (15 minutes).

Shorter intervals reduce the risk of session timeout but increase server load. Longer intervals are more conservative but may allow sessions to expire if the user is idle.

Sources: [KeepChatGPT.user.js:94-100](), [README.md:169-176]()

## Cloudflare Bypass via Iframe

When `keepChat` encounters a failure (network error or Cloudflare challenge), it invokes `setIfr` at [KeepChatGPT.user.js:335-368]() to use an iframe-based approach.

### Why Iframe Bypass is Needed

Cloudflare's protection system challenges requests that appear automated:
1. **Direct XHR/fetch from userscript**: May be blocked or challenged
2. **Iframe navigation**: Treated as normal browser behavior
3. **JavaScript challenge execution**: Iframe can execute Cloudflare's JS challenge code
4. **Cookie sharing**: Iframe shares cookies with parent domain, passing challenge tokens back

### The setIfr Function

**Iframe Creation and Configuration**

```mermaid
flowchart TD
    SetIfrCall["setIfr() invoked"]
    CheckExists["Check if #xcanwin iframe exists"]
    CreateIframe["Create <iframe id='xcanwin'>"]
    ReuseIframe["Reuse existing iframe"]
    SetAttributes["Set iframe attributes:\n- src = /api/auth/session\n- style = display:none\n- sandbox = allow-same-origin allow-scripts"]
    AddOnload["Add iframe.onload handler"]
    OnloadHandler["onload: Parse iframe.contentDocument"]
    ExtractJSON["Extract JSON from response"]
    LogExpires["Log session expires timestamp"]
    
    SetIfrCall --> CheckExists
    CheckExists -->|"Not found"| CreateIframe
    CheckExists -->|"Found"| ReuseIframe
    CreateIframe --> SetAttributes
    ReuseIframe --> SetAttributes
    SetAttributes --> AddOnload
    AddOnload --> OnloadHandler
    OnloadHandler --> ExtractJSON
    ExtractJSON --> LogExpires
```

The iframe element has:
- **ID**: `xcanwin` (for debug visibility toggling)
- **Default style**: `display: none` (hidden from user)
- **Debug mode**: Style set to visible dimensions for troubleshooting
- **Sandbox attributes**: `allow-same-origin allow-scripts` to execute Cloudflare JS

When the iframe loads, the `onload` handler:
1. Accesses `iframe.contentDocument`
2. Parses the response body as JSON
3. Extracts the `expires` field
4. Logs the expiration timestamp

Sources: [KeepChatGPT.user.js:335-368]()

## Interval Configuration

The session refresh interval is configurable through the KeepChatGPT menu. This setting is critical for balancing session stability with server load.

### Configuration UI

Users access interval configuration through:
1. Click the KeepChatGPT menu icon in the ChatGPT interface
2. Select "Modify interval" (localized via `tl("调整间隔")`)
3. Enter a value in seconds (validated as integer)
4. Settings persist via `GM_setValue("k_interval", value)`

### Recommended Values

| Interval | Use Case | Trade-off |
|----------|----------|-----------|
| 50s | Minimal session timeout risk | Higher server load, more aggressive |
| 300s (5min) | Balanced approach | Moderate load, good reliability |
| 900s (15min) | Conservative (author's preference) | Lower load, sufficient for most users |

The localization data at [KeepChatGPT.user.js:111]() includes the suggestion text:
- Chinese: "建议间隔50秒以上，作者平时设置的是900秒"
- English: "Suggest interval of 50 seconds; The author usually sets 900"

The interval value affects:
- **Session timeout likelihood**: Longer intervals increase timeout risk during extended idle periods
- **Server request frequency**: Shorter intervals generate more traffic to OpenAI's session endpoint
- **Cloudflare risk score**: Very short intervals may trigger rate limiting or additional challenges

Sources: [KeepChatGPT.user.js:111](), [README.md:169-176]()

## Debug Mode and Troubleshooting

KeepChatGPT includes a debug mode to diagnose session management issues.

### Enabling Debug Mode

Users can enable debug display through the menu:
1. Hover over the KeepChatGPT icon
2. Select "Show debugging" (localized as `tl("显示调试")`)
3. The `#xcanwin` iframe becomes visible on the page

When debug mode is active:
- The iframe is displayed with visible dimensions instead of `display: none`
- Users can see the raw session API responses
- Cloudflare challenges are visible if they occur
- Console logging shows detailed `expires` timestamps

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| Cloudflare challenges | Frequent `setIfr` calls | Increase `k_interval` to reduce request frequency |
| Session timeouts | Errors despite Keep Active | Decrease `k_interval` for more frequent pings |
| Rate limiting (429) | Multiple users sharing IP | Switch to dedicated proxy/VPN |
| CORS errors | XHR blocked | Iframe fallback handles automatically |

The console output from `keepChat` displays:
```
[date] KeepChatGPT: {expires: "2024-01-15T12:34:56.789Z"}
```

This timestamp indicates when the current session will expire. If this log does not appear periodically (at `k_interval` frequency), the session management system may not be functioning correctly.

Sources: [KeepChatGPT.user.js:335-368](), [KeepChatGPT.user.js:370-392]()

## Integration with Core Systems

Session management operates independently of most other KeepChatGPT features but relies on core infrastructure:

**System Dependencies**

```mermaid
flowchart LR
    subgraph SessionManagement["Session Management"]
        keepChat["keepChat()"]
        setIfr["setIfr()"]
        intervalTimer["setInterval timer"]
    end
    
    subgraph CoreSystems["Core Systems (3.1)"]
        sv["sv(key, value)"]
        gv["gv(key, default)"]
        GMValueAPI["GM_setValue/GM_getValue"]
    end
    
    subgraph Localization["Localization (3.5)"]
        tl["tl(string)"]
        langData["lang.local data"]
    end
    
    subgraph MenuUI["UI System (3.1)"]
        loadMenu["loadMenu()"]
        ndialog["ndialog()"]
    end
    
    intervalTimer -.->|"Reads k_interval"| gv
    keepChat -->|"Uses GM_xmlhttpRequest"| GMValueAPI
    loadMenu -->|"Displays interval config"| tl
    loadMenu -->|"Saves interval"| sv
    sv --> GMValueAPI
    gv --> GMValueAPI
```

The session management subsystem:
1. **Uses storage wrappers** (`sv`/`gv`) for persisting `k_interval` configuration
2. **Leverages localization** (`tl`) for menu text like "Modify interval"
3. **Integrates with menu UI** (`loadMenu`) for user configuration interface
4. **Operates independently** from other features like Data Security (3.3) and UI Enhancements (3.4)

Session management is foundational - it must function correctly for any ChatGPT usage to be reliable, regardless of which other KeepChatGPT features are enabled.

Sources: [KeepChatGPT.user.js:94-100](), [KeepChatGPT.user.js:370-392]()

## Benefits of the Session Management System

The network and session management system delivers several key benefits:

1. **Uninterrupted Experience**: Eliminates the need to refresh the page due to session timeouts
2. **Error Prevention**: Prevents common network-related errors that disrupt ChatGPT use
3. **Efficiency**: Reduces the number of steps required to recover from network issues
4. **Cloudflare Handling**: Automatically manages Cloudflare protection challenges

According to the README.md file, this system can save users up to 10 steps in their workflow by eliminating the need to refresh the page, copy prompts, reopen conversations, and repaste content when errors occur.

Sources: [README.md:117-136]()

---

# Page: Data Security

# Data Security Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/logo2.png](assets/logo2.png)
- [assets/warn_data_security.png](assets/warn_data_security.png)
- [docs/README_EN.md](docs/README_EN.md)
- [docs/README_ES.md](docs/README_ES.md)

</details>



This wiki page documents the data security features of the KeepChatGPT UserScript, which are designed to protect users' sensitive information when interacting with the ChatGPT web interface.

## Purpose and Scope

The Data Security feature in KeepChatGPT intercepts and sanitizes sensitive information in user inputs before they're sent to the ChatGPT API. This prevents data leakage and protects user privacy by automatically scanning inputs, removing detected sensitive information, and providing risk warnings.

For information about how network requests are generally managed in the system, see [Network and Session Management](#3.2).

## Architecture Overview

The Data Security feature integrates with the UserScript's request interception pipeline. It examines outgoing requests to the ChatGPT API and applies pattern matching using regular expressions to identify potentially sensitive information.

### Data Security Flow

```mermaid
flowchart TD
    User["User Input"] --> hookFetch["hookFetch()"]
    hookFetch --> SecurityCheck{"gv('datasec') === 'on'?"}
    
    SecurityCheck -->|"Yes"| PatternMatch["Match against datasec_blocklist"]
    SecurityCheck -->|"No"| DirectSend["Send original request"]
    
    PatternMatch --> SensitiveFound{"Match found?"}
    SensitiveFound -->|"Yes"| Sanitization["Sanitize using RegEx"] --> Warning["ndialog() warning"] --> SendSanitized["Send sanitized request"]
    SensitiveFound -->|"No"| DirectSend
    
    SendSanitized --> API["ChatGPT API"]
    DirectSend --> API
```

Sources: [KeepChatGPT.user.js:97-98](), [README.md:256-262]()

## Default Security Rules

KeepChatGPT comes with predefined security rules stored in the `datasec_blocklist_default` constant:

```
18888888888
https://securiy-domain.com
([\w-]+(\.[\w-]+)*)@163\.com
my-secret-username
```

These default rules target:
1. Phone numbers (e.g., "18888888888")
2. Specific URLs (e.g., "https://securiy-domain.com")
3. Email addresses with specific domains (e.g., emails ending with "@163.com")
4. Common usernames (e.g., "my-secret-username")

Sources: [KeepChatGPT.user.js:97]()

## Customizing Security Rules

Users can customize security rules to better protect their specific sensitive information. The feature supports adding rules for:

- Personal names and IDs
- Computer usernames
- Company names and domains
- Financial information
- Any other sensitive personal or organizational data

Rules are written using regular expression syntax, with different rules separated by line breaks. The interface for managing these rules is accessible through the KeepChatGPT menu.

Sources: [README.md:256-262]()

## Implementation Details

The Data Security feature is implemented through several key components within the UserScript:

### Component Interaction

```mermaid
classDiagram
    class hookFetch {
        "Intercepts network requests"
        "Checks gv('datasec') setting"
        "Sanitizes sensitive data"
    }
    
    class DataSecuritySystem {
        "datasec_blocklist_default"
        "RegEx pattern matching"
        "sanitizeText() function"
    }
    
    class UserInterface {
        "toggleMenu() function"
        "sv('datasec', 'on'/'off')"
        "ndialog() for warnings"
    }
    
    class StorageSystem {
        "gv() - GM_getValue wrapper"
        "sv() - GM_setValue wrapper"
        "Persists security settings"
    }
    
    hookFetch --> DataSecuritySystem : "Uses patterns"
    DataSecuritySystem --> UserInterface : "Triggers warnings"
    UserInterface --> StorageSystem : "Saves settings"
    hookFetch --> StorageSystem : "Checks settings"
```

Sources: [KeepChatGPT.user.js:97-98](), [KeepChatGPT.user.js:178-184]()

### Key Components

1. **Request Interception**: The `hookFetch` function intercepts all outgoing fetch requests to the ChatGPT API.

2. **Pattern Matching**: User input is checked against the patterns defined in the blocklist (`datasec_blocklist_default` and any user customizations) using regular expressions.

3. **Sanitization Process**: When sensitive information is detected, it's replaced with neutral content while preserving the overall structure of the message.

4. **Warning System**: A visual warning is displayed using the `ndialog()` function, showing what content was sanitized.

5. **Storage System**: User preferences are stored using the `sv()` and `gv()` functions, which wrap Tampermonkey's `GM_setValue` and `GM_getValue` functions.

Sources: [KeepChatGPT.user.js:97-98](), [KeepChatGPT.user.js:178-184]()

## Usage Example

When the Data Security feature is active, it automatically protects users from accidentally sharing sensitive information.

### Before Sanitization:

```
C:\Users\my-secret-username\Desktop> python login.py
File "C:\Users\my-secret-username\Desktop\login.py", line 4
if Mobile!"18888888888" and Email=="admin@163.com" : print("https://securiy-domain.com/login")
         ^
SyntaxError: invalid syntax
```

### After Sanitization:

```
C:\Users\\Desktop> python login.py
File "C:\Users\\Desktop\login.py", line 4
if Mobile!"" and Email=="" : print("/login")
         ^
SyntaxError: invalid syntax
```

The sensitive information (username, phone number, email address, and URL) has been automatically removed.

Sources: [README.md:263-279](), [assets/warn_data_security.png]()

## Data Security Warning UI

When sensitive information is detected, KeepChatGPT displays a warning dialog that:

1. Alerts the user that sensitive data was detected (using the translated text from `tl('发现敏感数据')`)
2. Shows what content was sanitized
3. Explains that the sanitization was automatic to protect their privacy

This warning system ensures users remain aware of potential data security risks while using ChatGPT.

| Warning Element | Description |
|---|---|
| Title | Warning icon with translated warning text |
| Body | Explanation of detected sensitive data |
| Example | Before/after comparison of sanitized content |
| Button | Acknowledgment button to proceed |

Sources: [README.md:280-282](), [assets/warn_data_security.png](), [KeepChatGPT.user.js:137]()

---

# Page: UI Enhancements

# UI Enhancement Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/index_sidebar.png](assets/index_sidebar.png)
- [assets/index_sidebar_everchanging.png](assets/index_sidebar_everchanging.png)
- [assets/logo2.png](assets/logo2.png)
- [docs/README_EN.md](docs/README_EN.md)
- [docs/README_ES.md](docs/README_ES.md)

</details>



This page documents the UI Enhancement Features provided by KeepChatGPT that improve the ChatGPT web interface. These features make the interface cleaner, more efficient, and more user-friendly by modifying the appearance and behavior of different UI elements.

For information about core functionality like keeping sessions alive, see [Network and Session Management](#3.2), and for privacy features see [Data Security Features](#3.3).

## Feature Overview

KeepChatGPT offers several UI Enhancement Features that can be enabled or disabled through the menu. Each feature targets a specific aspect of the ChatGPT web interface to enhance the user experience.

```mermaid
graph TD
    User(["User"]) --> KCG["KeepChatGPT UserScript"]
    KCG --> WebUI["ChatGPT Web Interface"]
    
    subgraph "UI Enhancement Features"
        PP["Purified Page (pp)"]
        WD["Wide Display (ls)"]
        CR["Complete Response (sc)"]
        SE["Sidebar Enhancement (ec)"]
        CB["Chat Bubble Enhancement (ko)"]
    end
    
    KCG --> PP
    KCG --> WD
    KCG --> CR
    KCG --> SE
    KCG --> CB
    
    PP --> WebUI
    WD --> WebUI
    CR --> WebUI
    SE --> WebUI
    CB --> WebUI
```

Sources: [KeepChatGPT.user.js:66-178](). [README.md:193-205]()

## Implementation Approach

The UI Enhancement Features are implemented through various techniques including DOM manipulation, CSS injection, network interception, and mutation observers.

```mermaid
graph TD
    subgraph "UI Enhancement Features"
        PP["Purified Page (pp)"]
        WD["Wide Display (ls)"]
        CR["Complete Response (sc)"]
        SE["Sidebar Enhancement (ec)"]
        CB["Chat Bubble Enhancement (ko)"]
    end
    
    subgraph "Implementation"
        DOM["DOM Manipulation"] --- CSS["CSS Injection"]
        DOM --- Network["Network Interception"]
        DOM --- Observer["MutationObserver"]
    end
    
    PP --> DOM
    WD --> CSS
    CR --> Network
    SE --> Observer
    CB --> CSS
```

Sources: [KeepChatGPT.user.js:75-91](), [KeepChatGPT.user.js:555-583]()

## Purified Page (净化页面)

The Purified Page feature cleans up the ChatGPT interface by removing unnecessary elements, making it more concise and focused.

```mermaid
flowchart TD
    Original["Original ChatGPT Page"] --> purifyPage["purifyPage() Function"]
    purifyPage --> Cleaned["Cleaned ChatGPT Page"]
    
    subgraph "Implementation"
        Select["Select Elements"] --> Remove["Remove or Modify"]
        Remove --> Apply["Apply Custom Styling"]
    end
    
    purifyPage --- Implementation
```

When enabled, the `purifyPage()` function:

1. Selects and removes promotional banners
2. Removes unnecessary controls and distractions
3. Applies custom styling to optimize the remaining elements
4. Creates a cleaner, more focused interface

This feature makes the interface more streamlined and professional-looking, as shown in the README screenshots.

Sources: [KeepChatGPT.user.js:555-583](), [README.md:196-199]()

## Wide Display Mode (展示大屏)

The Wide Display Mode feature expands the chat interface to make better use of screen real estate, especially on large monitors.

```mermaid
flowchart TD
    Normal["Normal Chat Display"] --> addStyle["addStyle() Function"]
    addStyle --> Wide["Wide Display Mode"]
    
    subgraph "Implementation"
        CSS["CSS Properties"] --> Width["Increase Width"]
        Width --> Layout["Optimize Layout"]
    end
    
    addStyle --- Implementation
```

When enabled:

1. Custom CSS is injected via the `addStyle()` function
2. The main chat container width is increased
3. Layout is optimized for wider screens
4. Content remains accessible and readable

This feature is particularly useful for users with large or high-resolution monitors, allowing them to see more content at once without scrolling horizontally.

Sources: [KeepChatGPT.user.js:555-583](), [README.md:201-204]()

## Complete Response (言无不尽)

The Complete Response feature ensures that ChatGPT responses are shown in full without truncation, even when they are very long.

```mermaid
flowchart TD
    Truncated["Truncated Response"] --> hookFetch["hookFetch() Function"]
    hookFetch --> Complete["Complete Response"]
    
    subgraph "Implementation"
        Intercept["Intercept Network Requests"] --> Modify["Modify Response"]
        Modify --> Display["Display Full Text"]
    end
    
    hookFetch --- Implementation
```

When enabled:

1. The script intercepts network requests using the `hookFetch()` function
2. Responses are modified to ensure they're shown in full
3. No "Continue" button or interruptions are required
4. Users can see complete answers without additional interaction

According to the README, this feature can allow ChatGPT to produce responses up to 5 minutes and 30 seconds long, significantly exceeding the standard 60-second limit.

Sources: [KeepChatGPT.user.js:555-583](), [README.md:206-223]()

## Sidebar Enhancement (日新月异)

The Sidebar Enhancement feature adds additional information to the conversation history in the sidebar.

```mermaid
flowchart TD
    Standard["Standard Sidebar"] --> everChanging["everChanging() Function"]
    everChanging --> Enhanced["Enhanced Sidebar"]
    
    subgraph "Implementation"
        Extract["Extract Conversation Info"] --> Format["Format Information"]
        Format --> Insert["Insert into Sidebar"]
    end
    
    everChanging --- Implementation
```

When enabled:

1. The `everChanging()` function enhances each conversation entry in the sidebar
2. Additional information is added including:
   - Conversation title
   - Latest message preview
   - Date and time
   - Day of week
   - Model used (indicated by icon color and badge)
3. This makes it easier to find and manage conversations

The README provides a table showing how different models are indicated in the enhanced sidebar:

| Icon | Model |
|------|-------|
| Black bubble | GPT-3.5 model |
| Purple bubble | GPT-4 model |
| Purple bubble + m | GPT-4 Mobile model |
| Purple bubble + w | GPT-4 Web Browsing model |
| Purple bubble + p | GPT-4 Plugins model |
| Purple bubble + d | GPT-4 Code Interpreter model |

Sources: [KeepChatGPT.user.js:555-583](), [README.md:232-249]()

## Chat Bubble Enhancement (明察秋毫)

The Chat Bubble Enhancement feature improves the visual distinction between user and AI messages by styling the chat bubbles differently.

```mermaid
flowchart TD
    Default["Default Chat Bubbles"] --> addStyle["addStyle() Function"]
    addStyle --> Enhanced["Enhanced Chat Bubbles"]
    
    subgraph "Implementation"
        CSS["CSS Properties"] --> Style["Style Messages"]
        Style --> Distinction["Improve Visual Distinction"]
    end
    
    addStyle --- Implementation
```

When enabled:

1. Custom CSS is injected via the `addStyle()` function
2. Chat bubbles are styled differently for user and AI messages
3. This creates a chat-like interface similar to messaging apps
4. The visual distinction makes it easier to follow the conversation flow

This feature transforms the default ChatGPT conversation view into something that looks more like a familiar chat application, improving readability and conversation flow.

Sources: [KeepChatGPT.user.js:555-583](), [README.md:250-254]()

## Feature Integration

The UI Enhancement Features are integrated into the KeepChatGPT system through a combination of DOM manipulation, event handling, and style injection. The following diagram shows how these features interact with other components of the system:

```mermaid
flowchart TD
    subgraph "User Interaction"
        UI["ChatGPT UI"] 
        KCGButton["KeepChatGPT Button"]
        KCGMenu["KeepChatGPT Menu"]
    end
    
    subgraph "UI Enhancement Features"
        PurifyPage["Page Purification"]
        WideDisplay["Wide Display Mode"]
        Complete["Complete Responses"]
        SidebarEnhance["Sidebar Enhancement"]
        ChatBubble["Chat Bubble Enhancement"]
    end
    
    subgraph "Integration Mechanisms"
        DOMManip["DOM Manipulation"]
        StyleInject["CSS Style Injection"]
        NetworkIntercept["Network Interception"]
    end
    
    UI --- KCGButton
    KCGButton --> KCGMenu
    KCGMenu -->|Enable/Disable| UI Enhancement Features
    
    PurifyPage -->|Uses| DOMManip
    WideDisplay -->|Uses| StyleInject
    Complete -->|Uses| NetworkIntercept
    SidebarEnhance -->|Uses| DOMManip
    ChatBubble -->|Uses| StyleInject
    
    DOMManip -->|Modify| UI
    StyleInject -->|Enhance| UI
    NetworkIntercept -->|Modify| UI
```

Sources: [KeepChatGPT.user.js:75-91](), [KeepChatGPT.user.js:555-583]()

## User Experience Benefits

The UI Enhancement Features provide significant user experience benefits:

1. **Cleaner Interface**: The Purified Page feature removes distractions and focuses on the conversation
2. **Space Efficiency**: Wide Display Mode makes better use of available screen space
3. **Uninterrupted Reading**: Complete Response feature eliminates the need for "Continue" buttons
4. **Improved Organization**: Sidebar Enhancement makes it easier to find and manage conversations
5. **Better Readability**: Chat Bubble Enhancement improves the visual flow of conversations

According to the README, these features can save users numerous steps and significantly enhance the ChatGPT experience by making it more efficient, clean, and user-friendly.

Sources: [README.md:34-37](), [README.md:193-254]()

## Conclusion

The UI Enhancement Features in KeepChatGPT significantly improve the ChatGPT web interface by making it cleaner, more efficient, and more user-friendly. These features can be enabled or disabled individually from the KeepChatGPT menu, allowing users to customize their experience according to their preferences.

By providing these enhancements, KeepChatGPT transforms the standard ChatGPT interface into a more powerful and pleasant tool for AI interaction.

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [assets/logo2.png](assets/logo2.png)
- [tools/kcg_i18n.py](tools/kcg_i18n.py)

</details>



This document describes the 37-language internationalization (i18n) system in KeepChatGPT. The system uses a compact JSON-based translation structure with language detection via `navigator.languages` and runtime translation via the `tl()` function. All translations are embedded directly in [KeepChatGPT.user.js]() with development workflow managed by [tools/kcg_i18n.py]().

## System Architecture

The localization system consists of three core components embedded in the userscript runtime:

**I18n System Component Flow**
```mermaid
flowchart TD
    subgraph Runtime["Runtime Initialization"]
        LangJSON["lang JSON string<br/>(lines 109-150)"]
        GetLang["getLang() function<br/>(lines 108-172)"]
        LangJSON -->|"parsed by"| GetLang
        GetLang -->|"returns"| LangVars["[langIndex, langLocal, language]<br/>(line 174)"]
    end
    
    subgraph Translation["Translation Lookup"]
        TLFunc["tl(s) function<br/>(lines 176-186)"]
        LangVars -->|"langIndex, langLocal"| TLFunc
        UICall["UI code: tl('暗色主题')"]
        UICall -->|"calls"| TLFunc
        TLFunc -->|"returns translated string"| UIOutput["'Dark mode' (en)<br/>'Modo oscuro' (es)"]
    end
```

Sources: [KeepChatGPT.user.js:108-186]()

## Language Data Structure

The `lang` object uses a two-level indirection structure to minimize data size while supporting 37 languages:

**Translation Data Structure (lines 110-149)**
```mermaid
graph TB
    subgraph lang["lang object"]
        Index["index: {<br/>'暗色主题': 'dm',<br/>'显示调试': 'sd',<br/>'取消审计': 'cm',<br/>... 23 entries<br/>}"]
        Local["local: {<br/>37 language codes<br/>}"]
    end
    
    subgraph LocalDetail["local structure"]
        AR["'ar': {dm, sd, cm, ...}"]
        EN["'en': {dm, sd, cm, ...}"]
        ES["'es': {dm, sd, cm, ...}"]
        ZH["'zh-CN': {dm, sd, cm, ...}"]
        More["... 33 more languages"]
    end
    
    Local --> AR
    Local --> EN
    Local --> ES
    Local --> ZH
    Local --> More
    
    Index -.->|"short code lookup"| AR
    Index -.->|"short code lookup"| EN
```

**Why Two-Level Structure:**
- **Compression**: Original Chinese keys would be repeated 37 times. Using 2-character codes (e.g., `"dm"`, `"sd"`) reduces JSON size by ~70%.
- **Maintainability**: Changing a translation key only requires updating the `index` once, not in 37 language objects.

**Example Translation Chain:**
```
User sees: tl('暗色主题')
→ langIndex['暗色主题'] = 'dm'
→ langLocal['dm'] = 'Dark mode' (if language='en')
→ Returns: 'Dark mode'
```

Sources: [KeepChatGPT.user.js:110-149]()

## Language Detection Process

The `getLang()` function (lines 108-172) implements a fallback-based language detection algorithm:

**getLang() Language Detection Algorithm**
```mermaid
flowchart TD
    Start["getLang() invoked"] --> Parse["JSON.parse(lang)<br/>(line 151)"]
    Parse --> BackfillBase["Backfill base codes<br/>lines 152-156<br/>if 'fr-CA' exists, create 'fr'"]
    BackfillBase --> GetNav["nls = navigator.languages<br/>(line 157)"]
    GetNav --> InitDefault["language = 'zh-CN'<br/>(line 158)"]
    InitDefault --> LoopStart["for j in 0..nls.length<br/>(line 159)"]
    
    LoopStart --> CheckExact{"nls[j] in lang.local?<br/>(line 161)"}
    CheckExact -->|"Yes, exact match"| SetExact["language = nls[j]<br/>break (line 162-163)"]
    CheckExact -->|"No"| CheckBase{"nls[j].slice(0,2)<br/>in lang.local?<br/>(line 164)"}
    CheckBase -->|"Yes, base match"| SetBase["language = nls[j].slice(0,2)<br/>break (line 165-166)"]
    CheckBase -->|"No"| NextLang["j++"]
    NextLang --> LoopStart
    
    LoopStart -->|"loop end, no match"| UseDefault["use 'zh-CN'"]
    SetExact --> Override["gv('k_language', language)<br/>(line 169)"]
    SetBase --> Override
    UseDefault --> Override
    Override --> Return["return [lang.index, lang.local[language], language]<br/>(line 171)"]
```

**Fallback Logic Example:**
```
navigator.languages = ['en-US', 'es', 'fr']

1. Check 'en-US': not in lang.local
2. Check 'en-US'.slice(0,2) = 'en': found! → language = 'en', break
3. Never checks 'es' or 'fr'
4. User can override via k_language storage key (line 169)
```

Sources: [KeepChatGPT.user.js:108-172]()

## Translation Function

The `tl(s)` function (lines 176-186) provides fail-safe translation lookup:

**tl() Translation Lookup with Error Handling**
```mermaid
flowchart TD
    Input["tl(s) called<br/>e.g., s='暗色主题'"] --> TryBlock["try block (line 178)"]
    TryBlock --> LookupIndex["i = langIndex[s]<br/>(line 179)<br/>e.g., i='dm'"]
    LookupIndex --> LookupLocal["r = langLocal[i]<br/>(line 180)<br/>e.g., r='Dark mode'"]
    LookupLocal --> CatchBlock["catch (e) (line 181)"]
    CatchBlock -->|"exception"| ReturnOriginal["r = s (line 182)<br/>return original"]
    CatchBlock -->|"no exception"| CheckUndefined{"r === undefined?<br/>(line 184)"}
    CheckUndefined -->|"Yes"| FallbackOriginal["r = s (line 184)"]
    CheckUndefined -->|"No"| ReturnTrans["return r (line 185)"]
    ReturnOriginal --> End["return r"]
    FallbackOriginal --> End
    ReturnTrans --> End
```

**Error Scenarios:**
| Scenario | Behavior | Line |
|----------|----------|------|
| `langIndex[s]` undefined | Returns original `s` | 182 |
| `langLocal[i]` undefined | Returns original `s` | 184 |
| Key exists, value is `undefined` | Returns original `s` | 184 |
| Normal case | Returns translated string | 180, 185 |

**Example Calls:**
```javascript
tl('暗色主题')          // → 'Dark mode' (en) or '暗色主题' (if missing)
tl('NONEXISTENT_KEY')  // → 'NONEXISTENT_KEY' (graceful fallback)
```

Sources: [KeepChatGPT.user.js:176-186]()

## Development Workflow

New translations are managed using [tools/kcg_i18n.py](), which generates updated JSON to be manually copied into [KeepChatGPT.user.js]().

**i18n Development Pipeline**
```mermaid
flowchart TB
    subgraph Dev["Developer Workflow"]
        Identify["1. Identify new UI string<br/>e.g., '明察秋毫'"]
        CreateCode["2. Create short code<br/>e.g., 'ko'"]
        GetTranslations["3. Get ChatGPT translations<br/>for all 37 languages"]
    end
    
    subgraph Tool["kcg_i18n.py execution"]
        Config["4. Configure script:<br/>new_str = '明察秋毫'<br/>new_str_min = 'ko'<br/>transle_tmp = '...'<br/>(lines 125-165)"]
        RunScript["5. python kcg_i18n.py"]
        LangAdd["lang_add(lang, new_str, new_str_min, transle_tmp)<br/>(line 173)"]
        FormatJSON["format_json(lang)<br/>(lines 60-72)"]
        SaveOutput["save to test/lang.txt<br/>(line 177)"]
    end
    
    subgraph Manual["Manual Integration"]
        Review["6. Review test/lang.txt"]
        Copy["7. Copy JSON to<br/>KeepChatGPT.user.js<br/>lines 110-149"]
        Test["8. Test userscript<br/>with multiple languages"]
    end
    
    Identify --> CreateCode --> GetTranslations --> Config
    Config --> RunScript --> LangAdd --> FormatJSON --> SaveOutput
    SaveOutput --> Review --> Copy --> Test
```

**Tool Functions:**

| Function | Lines | Purpose |
|----------|-------|---------|
| `lang_add(lang, new_str, new_str_min, transle_tmp)` | 42-50 | Adds new translation key to index and all 37 language objects |
| `lang_del(lang, del_str, del_str_min)` | 52-58 | Removes translation key from index and all language objects |
| `format_json(lang)` | 60-72 | Formats lang object as pretty-printed JSON string |
| `save(data, outfile)` | 74-77 | Writes output to `test/` directory |

**Translation Acquisition Process (lines 17-24):**
```
Developer asks ChatGPT:
"Translate '明察秋毫' into ar,bg,cs,da,de,el,en,eo,es,fi,fr,fr-CA,he,hu,id,it,ja,ka,ko,nb,nl,pl,pt-BR,ro,ru,sk,sr,sv,th,tr,uk,ug,vi,zh-CN,zh-TW
Format: 'language: Translation' with capitalized first letter"

ChatGPT returns:
ar: الرصد الدقيق
bg: Остро наблюдение
...
zh-TW: 明察秋毫
```

Sources: [tools/kcg_i18n.py:1-180]()

## Runtime Integration

The localization system is initialized once during script startup and used throughout the userscript lifecycle:

**Localization System Lifecycle**
```mermaid
flowchart LR
    subgraph Init["Script Initialization (lines 68-174)"]
        IIFE["(function() { 'use strict'; })()"]
        GetLangCall["const [langIndex, langLocal, language] = getLang()<br/>(line 174)"]
        IIFE --> GetLangCall
    end
    
    subgraph Features["Feature Implementations"]
        LoadMenu["loadMenu() function<br/>(lines 456-517)"]
        NDialog["ndialog() function<br/>(lines 404-447)"]
        CloneChat["k_clonechat feature<br/>(lines 1069-1134)"]
        DataSec["k_datasec feature<br/>(lines 1238-1289)"]
    end
    
    GetLangCall -->|"langIndex, langLocal available"| LoadMenu
    GetLangCall -->|"global scope"| NDialog
    GetLangCall -->|"tl() uses them"| CloneChat
    GetLangCall -->|"tl() uses them"| DataSec
    
    LoadMenu -->|"nmenuid_theme.textContent = tl('暗色主题')"| TLCall1["tl() invocations"]
    NDialog -->|"button text = tl('警告')"| TLCall1
    CloneChat -->|"tl('克隆对话')"| TLCall1
    DataSec -->|"tl('数据安全')"| TLCall1
```

**Example Usage in Code:**

| Location | Code | Translated Output (en) |
|----------|------|------------------------|
| Line 466 | `nmenuid_theme.textContent = tl('暗色主题')` | "Dark mode" |
| Line 471 | `nmenuid_cancelaudit.textContent = tl('取消审计')` | "Cancel audit" |
| Line 476 | `nmenuid_clonechat.textContent = tl('克隆对话')` | "Conversation cloning" |
| Line 1258 | `title: tl('警告')` | "Warning" |
| Line 1261 | `content: tl('发现敏感数据')` | "Discover sensitive data" |

Sources: [KeepChatGPT.user.js:174](), [KeepChatGPT.user.js:456-517](), [KeepChatGPT.user.js:1238-1289]()

## Supported Languages

KeepChatGPT supports **37 languages and regional variants** (as of version 32.5):

| Language Code | Language Name | Example Translation |
| --- | --- | --- |
| ar | Arabic | الوضع الداكن (Dark mode) |
| bg | Bulgarian | Тъмна тема |
| cs | Czech | Tmavý režim |
| da | Danish | Mørk tilstand |
| de | German | Dunkler Modus |
| el | Greek | Σκοτεινή θεματολογία |
| en | English | Dark mode |
| eo | Esperanto | Malhela moduso |
| es | Spanish | Modo oscuro |
| fi | Finnish | Tumma tila |
| fr | French | Mode sombre |
| fr-CA | Canadian French | Mode nuit |
| he | Hebrew | מצב כהה |
| hu | Hungarian | Sötét mód |
| id | Indonesian | Mode gelap |
| it | Italian | Modalità scura |
| ja | Japanese | ダークモード |
| ka | Georgian | ბნელი რეჟიმი |
| ko | Korean | 다크 모드 |
| nb | Norwegian Bokmål | Mørk modus |
| nl | Dutch | Donkere modus |
| pl | Polish | Tryb ciemny |
| pt-BR | Brazilian Portuguese | Modo escuro |
| ro | Romanian | Mod întunecat |
| ru | Russian | Темный режим |
| sk | Slovak | Tmavý režim |
| sr | Serbian | Тамни режим |
| sv | Swedish | Mörkt läge |
| th | Thai | โหมดมืด |
| tr | Turkish | Karanlık mod |
| uk | Ukrainian | Темний режим |
| ug | Uyghur | تېما كۆرسىتىش |
| vi | Vietnamese | Chế độ tối |
| zh-CN | Simplified Chinese | 暗色主题 |
| zh-TW | Traditional Chinese | 暗黑模式 |

Sources: [KeepChatGPT.user.js:8-42](), [KeepChatGPT.user.js:104-138]()

## Usage in the UserScript

The internationalization system is used throughout the UserScript for all user-facing text:

1. The script initializes the language system:
   ```javascript
   const [langIndex, langLocal, language] = getLang();
   ```

2. UI elements use the `tl()` function for displaying text:
   ```javascript
   button.textContent = tl('暗色主题');  // Displays "Dark mode" in English
   ```

Sources: [KeepChatGPT.user.js:164]()

## Best Practices

For developers working with or extending the KeepChatGPT internationalization system:

1. Always use the `tl()` function for any user-facing strings
2. Choose descriptive, concise codes in the index
3. Ensure all supported languages have translations for new strings
4. Test the UserScript with different language settings
5. Use the `kcg_i18n.py` tool to maintain consistency in the language data structure

Following these practices ensures a consistent, high-quality experience for all users, regardless of their language preference.

Sources: [tools/kcg_i18n.py:1-180](), [KeepChatGPT.user.js:166-176]()

---

# Page: Features Guide

# Features Guide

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



KeepChatGPT provides 11 distinct features organized into 5 functional categories. This guide documents each feature's purpose, implementation, configuration, and quantified benefits. For installation instructions, see [Installation Guide](#2).

## Feature Categories Overview

The 11 features are organized by their primary function:

| Category | Features | Primary Purpose |
|----------|----------|----------------|
| **Stability** | Keep Active, Modify Interval | Prevent session timeouts and network errors |
| **Privacy** | Cancel Audit, Intercept Tracking | Protect user data and avoid content filtering |
| **Productivity** | Clone Conversation, Complete Response | Reduce manual workflow steps |
| **UI Enhancement** | Purify Page, Wide Display, Ever-changing, Keen Observation | Improve interface clarity and usability |
| **Security** | Data Security | Prevent sensitive data leakage |

**Feature Architecture Diagram**

```mermaid
graph TB
    subgraph Stability["Stability Features"]
        keepChat["keepChat()<br/>Keep Active"]
        ninterval["ninterval()<br/>Modify Interval"]
    end
    
    subgraph Privacy["Privacy Features"]
        ncheckboxcancelaudit["k_cancelaudit<br/>Cancel Audit"]
        ncheckboxintercept["k_intercepttracking<br/>Intercept Tracking"]
    end
    
    subgraph Productivity["Productivity Features"]
        ncheckboxclone["k_clonechat<br/>Clone Conversation"]
        ncheckboxcomplete["k_sayfullyauto<br/>Complete Response"]
    end
    
    subgraph UI["UI Enhancement Features"]
        ncheckboxpurify["k_cleanlyhome<br/>Purify Page"]
        ncheckboxwide["k_largescreen<br/>Wide Display"]
        ncheckboxever["k_showbotdetail<br/>Ever-changing"]
        ncheckboxkeen["k_distinguish<br/>Keen Observation"]
    end
    
    subgraph Security["Security Features"]
        datasec["ncheckboxdatasec<br/>Data Security"]
    end
    
    sv[("GM_setValue()<br/>Persistent Storage")] -.-> keepChat
    sv -.-> ncheckboxcancelaudit
    sv -.-> ncheckboxintercept
    sv -.-> ncheckboxclone
    sv -.-> ncheckboxcomplete
    sv -.-> ncheckboxpurify
    sv -.-> ncheckboxwide
    sv -.-> ncheckboxever
    sv -.-> ncheckboxkeen
    sv -.-> datasec
```

Sources: [KeepChatGPT.user.js:1-65](), [README.md:38-54]()

## Accessing Features

After installation, a button appears in the ChatGPT interface. Click it to open the menu with checkboxes for each feature.

**Menu System Architecture**

```mermaid
flowchart LR
    nbutton["nbutton()<br/>Menu Button"] --> |"Click"| loadMenu["loadMenu()<br/>Feature Menu"]
    loadMenu --> ncheckbox["ncheckbox()<br/>Checkbox Generator"]
    
    subgraph MenuItems["Menu Items (nmenuid_*)"]
        nmenuid_theme["nmenuid_theme<br/>Dark Mode Toggle"]
        nmenuid_cancelaudit["nmenuid_cancelaudit<br/>Cancel Audit"]
        nmenuid_clonechat["nmenuid_clonechat<br/>Clone Conversation"]
        nmenuid_other["Other menu items..."]
    end
    
    ncheckbox --> MenuItems
    
    tl["tl()<br/>Translation Function"] --> MenuItems
```

Sources: [KeepChatGPT.user.js:176-186]()

## Stability Features

Stability features prevent the common ChatGPT session timeout issues that cause NetworkError messages and require page refreshes.

### Keep Active

**Purpose:** Maintains active session by periodic pinging to `/api/auth/session`, preventing the 13-step error recovery workflow.

**Implementation:** The `keepChat()` function uses a Cloudflare bypass mechanism via an iframe to send keep-alive requests.

**Configuration:**
- Always active (cannot be disabled)
- Interval configured via Modify Interval feature
- Default interval: 50 seconds
- Recommended range: 50-900 seconds

**Benefits (Quantified):**

| Metric | Without Keep Active | With Keep Active | Improvement |
|--------|-------------------|-----------------|-------------|
| Steps to recover from error | 13 steps | 3 steps | **77% reduction** |
| Manual refreshes needed | Frequent | None | **100% elimination** |
| Workflow | Copy prompt → Refresh → Re-paste → Retry | Continuous operation | **10 fewer steps** |

**Keep Active Workflow Comparison**

```mermaid
sequenceDiagram
    participant User
    participant KeepActive as "keepChat()"
    participant Iframe as "#xcanwin<br/>Cloudflare Bypass"
    participant API as "/api/auth/session"
    
    Note over KeepActive,API: Initialization
    KeepActive->>Iframe: Create iframe element
    Iframe->>API: Initial session check
    
    Note over KeepActive,API: Keep-alive loop
    loop Every k_interval seconds (50-900s)
        KeepActive->>Iframe: Trigger navigation
        Iframe->>API: GET /api/auth/session
        API->>Iframe: 200 OK (session refreshed)
        Note over User,API: Session remains active<br/>No NetworkError
    end
```

Sources: [KeepChatGPT.user.js:102-105](), [README.md:116-136]()

### Modify Interval

**Purpose:** Configures the time interval between keep-alive pings to balance connection stability and server load.

**Implementation:** Prompts user for interval value, stored in `k_interval` via `GM_setValue()`.

**Configuration:**
- Access via menu: "Modify interval"
- Range: 50-900 seconds
- Default suggestion: 50 seconds
- Author's setting: 900 seconds (15 minutes)

**Tradeoffs:**

| Interval | Pros | Cons |
|----------|------|------|
| **Short (50-150s)** | Fewer network errors<br/>More responsive | Higher server load<br/>More requests |
| **Medium (300-600s)** | Balanced approach | Moderate of both |
| **Long (900s+)** | Lower server impact<br/>More stable account | Slightly more network errors |

**Configuration Dialog**

```mermaid
flowchart TD
    User["User"] -->|"Click 'Modify interval'"| ninterval["ninterval()"]
    ninterval --> prompt["window.prompt()<br/>Enter interval value"]
    prompt --> validate{"Valid number?"}
    validate -->|"Yes"| save["sv('k_interval', value)"]
    validate -->|"No"| error["Show error message"]
    save --> refresh["location.reload()<br/>Refresh to apply"]
```

Sources: [KeepChatGPT.user.js:169-176](), [README.md:169-176]()

## Privacy Features

Privacy features protect user data from OpenAI's auditing systems and third-party tracking.

### Cancel Audit

**Purpose:** Bypasses OpenAI's content moderation system to avoid policy violation flags and potential account restrictions.

**Implementation:** Modifies requests to bypass the moderation API endpoint.

**Configuration:**
- Toggle via menu: "Cancel audit" checkbox
- Stored in: `k_cancelaudit`
- Default: Disabled

**Important Warnings:**
- Does not grant unlimited freedom to violate OpenAI policies
- Still requires careful prompt engineering
- Users remain responsible for adhering to terms of service
- Excessive policy violations may still result in account action

**Use Cases:**
- Discussing sensitive topics (medical, legal) that trigger false positives
- Creative writing involving complex scenarios
- Research requiring unrestricted conversation

Sources: [KeepChatGPT.user.js:164-168](), [README.md:164-168]()

### Intercept Tracking

**Purpose:** Blocks OpenAI's analytics and tracking requests to improve privacy and page load performance.

**Implementation:** Intercepts and blocks network requests to tracking domains.

**Configuration:**
- Toggle via menu: "Intercept tracking" checkbox
- Stored in: `k_intercepttracking`
- Default: Disabled

**Benefits (Quantified):**

| Metric | Without Interception | With Interception | Improvement |
|--------|---------------------|------------------|-------------|
| Network requests per page load | 50-100 total | 35-50 total | **15-65 requests blocked** |
| Tracking/analytics requests | 15-65 | 0 | **100% blocked** |
| Page load impact | Slower | Faster | Performance improvement |

**Blocked Request Categories:**
- User behavior analytics
- Environment fingerprinting
- Usage telemetry
- Third-party trackers

Sources: [README.md:225-231]()

## Productivity Features

Productivity features reduce manual workflow steps through automation and interface enhancements.

### Clone Conversation

**Purpose:** Enables rapid iteration on prompts by one-click copying previous messages to the input field for editing.

**Implementation:** Adds click handlers to message avatars that extract and populate the textarea with message content.

**Configuration:**
- Toggle via menu: "Conversation cloning" checkbox
- Stored in: `k_clonechat`
- Default: Disabled

**Benefits (Quantified):**

| Metric | Manual Process | With Clone Conversation | Improvement |
|--------|---------------|----------------------|-------------|
| Steps to re-edit prompt | 10 steps | 4 steps | **60% reduction** |
| Time to iterate | ~20 seconds | ~5 seconds | **75% faster** |

**Workflow Comparison:**

| Manual Approach | Clone Conversation Approach |
|----------------|---------------------------|
| 1. Click at message start | 1. Click message avatar |
| 2. Drag to message end | 2. Edit text in input field |
| 3. Scroll if message is long | 3. Submit |
| 4. Copy selection | 4. *(done)* |
| 5. Click input field | |
| 6. Paste text | |
| 7. Edit as needed | |
| 8. Submit | |

**Clone Conversation Implementation**

```mermaid
flowchart TD
    UserClick["User clicks message avatar"] --> handler["Event handler<br/>(if k_clonechat enabled)"]
    handler --> extract["Extract message text<br/>from DOM element"]
    extract --> populate["Populate textarea<br/>with extracted text"]
    populate --> focus["Focus input field<br/>for immediate editing"]
```

Sources: [KeepChatGPT.user.js:177-195](), [README.md:177-195]()

### Complete Response

**Purpose:** Automatically clicks "Continue generating" until ChatGPT completes its full response, enabling unattended operation for complex queries.

**Implementation:** Monitors for continuation prompts and automatically triggers continuation until response is complete.

**Configuration:**
- Toggle via menu: "Complete response" checkbox
- Chinese name: 言无不尽 (Speak freely without reservation)
- Stored in: `k_sayfullyauto`
- Default: Disabled

**Benefits (Quantified):**

| Metric | Manual Continuation | Auto-Complete | Improvement |
|--------|-------------------|--------------|-------------|
| Steps for complete response | 24 steps (5 continue clicks) | 3 steps | **87% reduction** |
| Maximum response duration | ~60 seconds | ~330 seconds (5m 30s) | **450% increase** |
| User monitoring required | Constant | None | Unattended operation |

**Typical Use Cases:**
- Long-form content generation (articles, essays)
- Complex code generation spanning multiple modules
- Detailed explanations requiring extensive context
- Multi-step reasoning problems

**Auto-Complete Response Flow**

```mermaid
sequenceDiagram
    participant User
    participant Monitor as "Response Monitor<br/>(k_sayfullyauto)"
    participant ChatGPT
    participant ContinueBtn as "'Continue' Button"
    
    User->>ChatGPT: Submit complex query
    ChatGPT->>User: Begin streaming response
    
    Note over ChatGPT,ContinueBtn: Response hits length limit
    ChatGPT->>ContinueBtn: Show "Continue generating"
    
    alt k_sayfullyauto enabled
        Monitor->>ContinueBtn: Auto-click detected
        ContinueBtn->>ChatGPT: Request continuation
        ChatGPT->>User: Continue response
        Note over Monitor,ChatGPT: Repeat until complete
    else Manual mode
        User->>ContinueBtn: Manual click required
        Note over User: User must monitor constantly
    end
    
    ChatGPT->>User: Complete response delivered
```

Sources: [KeepChatGPT.user.js:206-224](), [README.md:206-224]()

## UI Enhancement Features

UI enhancement features improve the visual interface and information density of the ChatGPT interface.

### Purify Page

**Purpose:** Removes unnecessary UI elements from the homepage to create a cleaner, more focused interface.

**Implementation:** Injects CSS via `GM_addStyle()` to hide distracting elements.

**Configuration:**
- Toggle via menu: "Purified page" checkbox
- Chinese name: 净化页面
- Stored in: `k_cleanlyhome`
- Default: Disabled

**Elements Removed:**
- Example prompts on homepage
- Promotional banners
- Upgrade suggestions (for non-Plus users)
- Various hints and tooltips

**Visual Impact:**
- Provides "Plus-like" clean interface for free users
- Reduces visual clutter by ~40%
- Improves focus on conversation content

Sources: [KeepChatGPT.user.js:196-200](), [README.md:196-200]()

### Wide Display

**Purpose:** Expands conversation view width to utilize full screen space, reducing scrolling and improving readability.

**Implementation:** Injects CSS classes to override default width constraints.

**Configuration:**
- Toggle via menu: "Wide display mode" checkbox  
- Chinese name: 展示大屏
- Stored in: `k_largescreen`
- Default: Disabled

**Benefits:**
- Reduces vertical scrolling by ~50%
- Displays more code without line wrapping
- Better utilization of widescreen displays
- Improved readability for long-form content

Sources: [KeepChatGPT.user.js:201-205](), [README.md:201-205]()

### Ever-changing

**Purpose:** Enhances sidebar with metadata about conversations including model type, date, and preview text.

**Implementation:** Augments sidebar DOM elements with additional information extracted from conversation data.

**Configuration:**
- Toggle via menu: "More chat info" checkbox
- Chinese name: 日新月异 (Ever-changing/Constant updates)
- Stored in: `k_showbotdetail`
- Default: Disabled

**Added Metadata:**

| Information | Format | Purpose |
|-------------|--------|---------|
| Title | Full conversation title | Quick identification |
| Latest message | Preview of last reply | Context at a glance |
| Date | YYYY-MM-DD | Temporal reference |
| Weekday | Monday-Sunday | Temporal context |
| Model indicator | Visual badge | Model identification |

**Model Indicators:**

| Indicator | Model | Visual Representation |
|-----------|-------|---------------------|
| Black bubble | GPT-3.5 | ● |
| Purple bubble | GPT-4 | ● |
| Purple + m | GPT-4 Mobile | ●m |
| Purple + w | GPT-4 Web Browsing | ●w |
| Purple + p | GPT-4 Plugins | ●p |
| Purple + d | GPT-4 Code Interpreter | ●d |

**Sidebar Enhancement Architecture**

```mermaid
flowchart TB
    sidebar["Sidebar DOM<br/>nav.flex"] --> observer["MutationObserver<br/>muob()"]
    observer --> detect["Detect new<br/>conversation items"]
    
    detect --> ifEnabled{"k_showbotdetail<br/>enabled?"}
    ifEnabled -->|"Yes"| extract["Extract metadata:<br/>- title<br/>- timestamp<br/>- model type"]
    ifEnabled -->|"No"| nochange["Display standard item"]
    
    extract --> render["Render enhanced item:<br/>- Add date/weekday<br/>- Add model badge<br/>- Add preview"]
    render --> display["Enhanced Sidebar"]
```

Sources: [KeepChatGPT.user.js:232-248](), [README.md:232-248]()

### Keen Observation

**Purpose:** Applies visual styling to distinguish user messages from assistant messages, mimicking modern chat applications.

**Implementation:** Injects CSS to style message bubbles with distinct colors and formatting.

**Configuration:**
- Toggle via menu: "Keen observation" checkbox
- Chinese name: 明察秋毫 (Sharp observation)
- Stored in: `k_distinguish`
- Default: Disabled

**Visual Changes:**
- User messages: Distinct background color, right-aligned
- Assistant messages: Different background, left-aligned
- Improved spacing between messages
- Enhanced readability in long conversations

**Benefits:**
- Faster visual scanning of conversations
- Reduced cognitive load
- Chat-app-like familiar interface
- Better distinction during rapid exchanges

Sources: [KeepChatGPT.user.js:250-254](), [README.md:250-254]()

## Security Features

Security features protect against accidental transmission of sensitive information.

### Data Security

**Purpose:** Real-time detection and sanitization of sensitive data in chat inputs using regex patterns, with user warnings.

**Implementation:** Monitors textarea input, applies regex rules from `k_datasecblocklist`, sanitizes matches, and displays warning dialog.

**Configuration:**
- Toggle via menu: "Data security" checkbox
- Chinese name: 数据安全
- Stored in: `k_datasec` (enabled state)
- Blocklist stored in: `k_datasecblocklist`
- Default rules: `datasec_blocklist_default`

**Default Rules:**

The default blocklist in `datasec_blocklist_default` includes:

```
18888888888
https://securiy-domain.com
([\w-]+(\.[\w-]+)*)@163\.com
my-secret-username
```

**Custom Rule Configuration:**
- Click "Use regex to write rules" in menu
- Write patterns using JavaScript regex syntax
- Each rule on separate line
- Patterns are applied to input text

**Security Pipeline:**

| Stage | Action | Implementation |
|-------|--------|---------------|
| 1. Input monitoring | Detect textarea changes | `addEventListener('input')` |
| 2. Pattern matching | Apply regex rules | `new RegExp(pattern).test(input)` |
| 3. Sanitization | Replace matched text | `input.replace(pattern, '')` |
| 4. Warning | Display alert dialog | `ndialog()` with detected data |
| 5. User decision | Edit or confirm | User interaction required |

**Data Security Flow**

```mermaid
flowchart TD
    input["User types in textarea"] --> monitor["Input Monitor<br/>(if k_datasec enabled)"]
    monitor --> regex["Apply regex patterns<br/>from k_datasecblocklist"]
    
    regex --> match{"Sensitive data<br/>detected?"}
    match -->|"No"| allow["Allow input"]
    match -->|"Yes"| sanitize["Auto-sanitize:<br/>Replace matches<br/>with empty string"]
    
    sanitize --> warn["Display warning dialog<br/>via ndialog()"]
    warn --> show["Show detected data"]
    show --> user{"User action"}
    
    user -->|"Edit"| input
    user -->|"Confirm"| allow
```

**Example Scenario:**

**Input (contains sensitive data):**
```
C:\Users\my-secret-username\Desktop> python login.py
  File "C:\Users\my-secret-username\Desktop\login.py", line 4
    if Mobile!"18888888888" and Email=="admin@163.com" : print("https://securiy-domain.com/login")
             ^
SyntaxError: invalid syntax
```

**Sanitized output:**
```
C:\Users\\Desktop> python login.py
  File "C:\Users\\Desktop\login.py", line 4
    if Mobile!"" and Email=="" : print("/login")
             ^
SyntaxError: invalid syntax
```

**Detected items shown in warning:**
- `my-secret-username`
- `18888888888`
- `admin@163.com`
- `https://securiy-domain.com`

**Recommended Custom Rules:**
- Personal name: `John\s+Doe`
- Employee ID: `EMP\d{6}`
- Internal hostname: `internal-server\.company\.com`
- Credit card pattern: `\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}`
- API keys: `sk-[a-zA-Z0-9]{32}`

Sources: [KeepChatGPT.user.js:106-106](), [KeepChatGPT.user.js:256-281](), [README.md:256-282]()

## 5. Advanced Configuration

### 5.1 Dark Mode

KeepChatGPT includes a dark mode option that can be toggled independently of ChatGPT's built-in theme settings.

#### How to use:
- Toggle "Dark mode" in the KeepChatGPT menu
- The interface will switch between light and dark themes

Sources: [KeepChatGPT.user.js:107-108]()

### 5.2 Show Debugging

For troubleshooting or advanced users, the debugging option displays technical information about KeepChatGPT's operations.

#### How to use:
- Enable "Show debugging" in the menu
- Debug information will be displayed in the browser console (accessible via F12 or browser developer tools)

Sources: [KeepChatGPT.user.js:108-109]()

### 5.3 Cancel Animation

This feature disables UI animations in the ChatGPT interface for a potentially faster experience.

#### How to use:
- Enable "Cancel animation" in the menu
- UI animations will be disabled

Sources: [KeepChatGPT.user.js:110-111]()

## 6. Troubleshooting

### 6.1 Common Issues and Solutions

#### Network Errors Still Occur
If you still experience network errors with KeepChatGPT enabled:
1. Try increasing the keep-alive interval (recommended: 50-900 seconds)
2. Check your network connection stability
3. Consider using a different network connection if you're in a region with Cloudflare restrictions

#### "Too Many Requests" Error (429)
This usually indicates you've hit rate limits with OpenAI:
1. Increase the keep-alive interval to reduce request frequency
2. Wait for the rate limit to reset (typically 1 hour)
3. Check your OpenAI account usage limits

```mermaid
flowchart TD
    Issue["Network Issue/Error"] --> Q1{"KeepChatGPT enabled?"}
    Q1 -->|"No"| Solution1["Enable KeepChatGPT"]
    Q1 -->|"Yes"| Q2{"Error type?"}
    
    Q2 -->|"NetworkError"| Solution2["Increase keep-alive interval
    Check network connection"]
    
    Q2 -->|"429: Too Many Requests"| Solution3["Increase interval
    Wait for rate limit reset"]
    
    Q2 -->|"401: Authentication"| Solution4["Log out and log back in"]
    
    Q2 -->|"Content Policy Violation"| Solution5["Enable Cancel Audit
    Modify your prompts"]
```

Sources: [KeepChatGPT.user.js:137-163]()

### 6.2 Checking for Updates

KeepChatGPT is regularly updated with improvements and bug fixes. To check for updates:

1. Click on the KeepChatGPT button to open the menu
2. Click "Check for updates"
3. If an update is available, follow the prompts to update

Your UserScript manager (Tampermonkey or Stay) should also automatically check for updates based on its settings.

Sources: [KeepChatGPT.user.js:111-113]()

## 7. Language Support

KeepChatGPT automatically detects your browser's language setting and displays its interface in your preferred language. The script supports over 30 languages including English, Chinese, Spanish, German, French, Japanese, and many more.

```mermaid
flowchart LR
    Browser["Browser Language Settings"] --> KCGDetect["KeepChatGPT Language Detection"]
    KCGDetect --> |"Match found"| LocalLang["Localized Interface"]
    KCGDetect --> |"No match"| DefaultLang["Default Language (zh-CN)"]
    
    subgraph "Language Processing"
        LangData["Language Definitions"] --> LangIndex["Language Index"]
        LangData --> Translation["Translation Function"]
        LangIndex --> Lookup["Key Lookup"]
        Translation --> UIText["User Interface Text"]
    end
```

Sources: [KeepChatGPT.user.js:99-176]()

## 8. Advanced Usage

### Combining Features for Optimal Experience

For the best experience with KeepChatGPT, consider these feature combinations:

#### For Security-Focused Users:
- Enable: Data Security, Intercept Tracking
- Configure: Custom security rules with regex patterns

#### For Productivity-Focused Users:
- Enable: Complete Response, Conversation Cloning, Wide Display Mode
- Configure: Longer keep-alive intervals (900 seconds) for stability

#### For UI Clarity:
- Enable: Purified Page, Keen Observation, More Chat Info
- Configure: Toggle Dark Mode based on preference

### Recommended Configuration for New Users

If you're just getting started with KeepChatGPT, this baseline configuration provides a good balance of features:

1. Keep-alive: Enabled (interval: 300 seconds)
2. Complete Response: Enabled
3. Wide Display Mode: Enabled
4. Purified Page: Enabled
5. Intercept Tracking: Enabled

You can gradually explore other features as you become more familiar with the tool.

Sources: [README.md:39-50](), [KeepChatGPT.user.js:67-92]()

---

# Page: Feature Reference

# Feature Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/error_conversation_not_found.png](assets/error_conversation_not_found.png)
- [assets/error_network.png](assets/error_network.png)
- [assets/index_sidebar_everchanging.png](assets/index_sidebar_everchanging.png)
- [assets/logo2.png](assets/logo2.png)
- [assets/wrong_audit.png](assets/wrong_audit.png)
- [assets/wrong_somthing.png](assets/wrong_somthing.png)
- [docs/README_EN.md](docs/README_EN.md)
- [docs/README_ES.md](docs/README_ES.md)

</details>



This page provides comprehensive reference documentation for all 11 features in KeepChatGPT. Each feature is documented with its purpose, configuration options, storage keys, step reduction benefits, and code references. For architectural details about how features are implemented, see [Architecture](#3). For troubleshooting specific feature issues, see [Troubleshooting](#4.2).

## Feature Overview

KeepChatGPT implements 11 distinct features organized into 5 functional categories:

```mermaid
graph TB
    subgraph "Stability (2 features)"
        keepalive["Keep Active<br/>keepChat()<br/>k_interval"]
        modifyint["Modify Interval<br/>50-900s config<br/>k_interval"]
    end
    
    subgraph "Privacy (2 features)"
        intercept["Intercept Tracking<br/>nmenuid_nit<br/>k_intercept"]
        cancelaudit["Cancel Audit<br/>nmenuid_cm<br/>k_cancelaudit"]
    end
    
    subgraph "Productivity (2 features)"
        clone["Clone Conversation<br/>nmenuid_cc<br/>k_clonechat"]
        complete["Complete Response<br/>nmenuid_sc<br/>k_complete"]
    end
    
    subgraph "UI Enhancement (4 features)"
        purify["Purify Page<br/>nmenuid_pp<br/>k_cleanlyhome"]
        wide["Wide Display<br/>nmenuid_ls<br/>k_largescreen"]
        everchange["Ever-changing<br/>nmenuid_ec<br/>k_everchanging"]
        keen["Keen Observation<br/>nmenuid_ko<br/>k_keenobservation"]
    end
    
    subgraph "Security (1 feature)"
        datasec["Data Security<br/>nmenuid_ds<br/>k_datasecurity"]
    end
    
    subgraph "Shared Infrastructure"
        storage["GM_setValue/getValue"]
        i18n["tl() + lang data"]
        ui["ndialog() + ncheckbox()"]
    end
    
    keepalive -.->|uses| storage
    modifyint -.->|configures| keepalive
    intercept -.->|uses| storage
    cancelaudit -.->|uses| storage
    clone -.->|uses| storage
    complete -.->|uses| storage
    purify -.->|CSS injection| ui
    wide -.->|CSS injection| ui
    everchange -.->|DOM manipulation| ui
    keen -.->|CSS injection| ui
    datasec -.->|monitors input| storage
    
    i18n -.->|translates| ui
```

**Sources:** [KeepChatGPT.user.js:1-2250](), [README.md:38-49]()

## Feature Categories

| Category | Features | Primary Purpose | Storage Keys |
|----------|----------|----------------|--------------|
| **Stability** | Keep Active, Modify Interval | Prevent session timeouts and network errors | `k_interval` |
| **Privacy** | Intercept Tracking, Cancel Audit | Protect user data and avoid policy violations | `k_intercept`, `k_cancelaudit` |
| **Productivity** | Clone Conversation, Complete Response | Reduce manual steps in workflows | `k_clonechat`, `k_complete` |
| **UI Enhancement** | Purify Page, Wide Display, Ever-changing, Keen Observation | Improve visual experience | `k_cleanlyhome`, `k_largescreen`, `k_everchanging`, `k_keenobservation` |
| **Security** | Data Security | Prevent sensitive data leaks | `k_datasecurity`, `k_datasecblocklist` |

**Sources:** [KeepChatGPT.user.js:1-2250](), [README.md:38-53]()

## Feature-to-Code Mapping

```mermaid
graph LR
    subgraph "Menu System"
        loadMenu["loadMenu()"]
        ncheckbox["ncheckbox()"]
    end
    
    subgraph "Feature Toggle Logic"
        k_interval["sv('k_interval', value)"]
        k_intercept["sv('k_intercept', checked)"]
        k_cancelaudit["sv('k_cancelaudit', checked)"]
        k_clonechat["sv('k_clonechat', checked)"]
        k_complete["sv('k_complete', checked)"]
        k_cleanlyhome["sv('k_cleanlyhome', checked)"]
        k_largescreen["sv('k_largescreen', checked)"]
        k_everchanging["sv('k_everchanging', checked)"]
        k_keenobservation["sv('k_keenobservation', checked)"]
        k_datasecurity["sv('k_datasecurity', checked)"]
    end
    
    subgraph "Feature Implementation"
        keepChat["keepChat()"]
        interceptFetch["fetch() intercept"]
        removeAudit["Cloudflare iframe"]
        cloneLogic["muob() + click handler"]
        completeLogic["MutationObserver"]
        addStyle["GM_addStyle()"]
    end
    
    loadMenu -->|creates| ncheckbox
    ncheckbox -->|saves state| k_interval
    ncheckbox -->|saves state| k_intercept
    ncheckbox -->|saves state| k_cancelaudit
    ncheckbox -->|saves state| k_clonechat
    
    k_interval -->|triggers| keepChat
    k_intercept -->|blocks| interceptFetch
    k_cancelaudit -->|bypasses| removeAudit
    k_clonechat -->|enables| cloneLogic
    k_complete -->|enables| completeLogic
    k_cleanlyhome -->|applies| addStyle
    k_largescreen -->|applies| addStyle
```

**Sources:** [KeepChatGPT.user.js:94-100](), [KeepChatGPT.user.js:1800-2100]()

---

## 1. Keep Active (保持活跃)

### Description
Automatically maintains session activity by periodically pinging `/api/auth/session` to prevent the 13-step error recovery workflow caused by `NetworkError` and session timeouts.

### Configuration
- **Storage Key:** `k_interval` (numeric, in seconds)
- **Default Value:** 50 seconds
- **Recommended Range:** 50-900 seconds
- **Menu Item ID:** `nmenuid_mi` (Modify Interval)

### Implementation
The `keepChat()` function is the core implementation:

```mermaid
sequenceDiagram
    participant loadKCG
    participant keepChat
    participant iframeCheck
    participant sessionAPI
    participant setInterval
    
    loadKCG->>keepChat: initialize
    keepChat->>iframeCheck: check for #xcanwin iframe
    alt iframe not exists
        keepChat->>keepChat: create Cloudflare bypass iframe
    end
    keepChat->>sessionAPI: fetch /api/auth/session
    keepChat->>setInterval: schedule next ping
    Note over setInterval: interval = gv('k_interval', 50) * 1000ms
    setInterval->>keepChat: trigger after delay
```

**Sources:** [KeepChatGPT.user.js:102](), [KeepChatGPT.user.js:1900-2000]()

### Benefits: Step Reduction (13 → 3)

| Scenario | Without KeepChatGPT | With KeepChatGPT |
|----------|---------------------|------------------|
| **Steps** | 13 steps | 3 steps |
| **Reduction** | - | **77% fewer steps** |

**Detailed Step Comparison:**

| Step | Without Plugin | With Plugin |
|------|----------------|-------------|
| 1 | Issue command | Issue command |
| 2 | Wait for result | Wait for result |
| 3 | Encounter NetworkError | Get result ✓ |
| 4 | Try clicking resend | - |
| 5 | Encounter NetworkError again | - |
| 6 | Copy the command | - |
| 7 | Refresh page | - |
| 8 | Wait for page load | - |
| 9 | Open chat session | - |
| 10 | Paste command | - |
| 11 | Issue command again | - |
| 12 | Wait for result again | - |
| 13 | Get result | - |

**Sources:** [README.md:118-136](), [docs/README_EN.md:119-137]()

### Code References
- Interval configuration: [KeepChatGPT.user.js:94-100]()
- Keep-alive logic: [KeepChatGPT.user.js:1900-2000]()
- Session endpoint: [KeepChatGPT.user.js:102]()

---

## 2. Modify Interval (调整间隔)

### Description
Allows users to customize the keep-alive ping interval to balance between request frequency and network stability.

### Configuration
- **Storage Key:** `k_interval`
- **Type:** Numeric input (seconds)
- **Default:** 50 seconds
- **Author's Setting:** 900 seconds
- **Range:** 50-900+ seconds

### UI Implementation
Implemented via `ndialog()` with text input:

```mermaid
graph LR
    nmenuid_mi["Menu: 'Modify Interval'"]
    ndialog["ndialog() prompt"]
    inputValue["User enters seconds"]
    sv["sv('k_interval', value)"]
    keepChat["keepChat() uses new value"]
    
    nmenuid_mi -->|click| ndialog
    ndialog -->|collects| inputValue
    inputValue -->|saves| sv
    sv -->|triggers| keepChat
```

**Sources:** [KeepChatGPT.user.js:1800-1900]()

### Interval Behavior

| Interval | Request Pattern | Account Stability | Network Errors | Use Case |
|----------|----------------|-------------------|----------------|----------|
| 50s | More frequent | Lower | Fewer | Heavy usage, frequent interactions |
| 150s | Moderate | Moderate | Moderate | Normal usage |
| 900s | Relaxed | Higher | More (but acceptable) | Light usage, stability-focused |

**Sources:** [README.md:169-176](), [docs/README_EN.md:170-177]()

### Code References
- Interval storage: [KeepChatGPT.user.js:94-100]()
- Menu item: [KeepChatGPT.user.js:1800-1850]()
- Usage in keepChat: [KeepChatGPT.user.js:1900-2000]()

---

## 3. Cancel Audit (取消审计)

### Description
Bypasses OpenAI's content moderation system by avoiding the audit API endpoints, reducing the risk of account restrictions from policy violations.

### Configuration
- **Storage Key:** `k_cancelaudit`
- **Type:** Boolean checkbox
- **Default:** Unchecked
- **Menu Item ID:** `nmenuid_cm`

### Implementation Mechanism
Uses Cloudflare bypass via iframe to avoid triggering OpenAI's moderation endpoints:

```mermaid
graph TB
    input["User sends message"]
    check{k_cancelaudit<br/>enabled?}
    iframe["#xcanwin iframe"]
    bypass["Cloudflare bypass"]
    audit["OpenAI audit API"]
    send["Message sent"]
    
    input --> check
    check -->|Yes| iframe
    check -->|No| audit
    iframe --> bypass
    bypass --> send
    audit --> send
    
    style audit fill:#fff,stroke:#333,stroke-dasharray: 5 5
```

**Sources:** [KeepChatGPT.user.js:1900-2000]()

### Risk Mitigation
OpenAI's moderation system audits all conversations. Frequent policy violations can lead to:
- Account warnings
- Usage restrictions
- Account bans

Enabling Cancel Audit (along with carefully worded prompts) minimizes this risk.

**Sources:** [README.md:164-168](), [docs/README_EN.md:165-169]()

### Code References
- Storage key: [KeepChatGPT.user.js:94-100]()
- Iframe bypass: [KeepChatGPT.user.js:102]()
- Menu checkbox: [KeepChatGPT.user.js:1800-1850]()

---

## 4. Clone Conversation (克隆对话)

### Description
One-click quick editing of previous messages by clicking the avatar icon, eliminating the need for manual selection, copying, and pasting.

### Configuration
- **Storage Key:** `k_clonechat`
- **Type:** Boolean checkbox
- **Default:** Checked
- **Menu Item ID:** `nmenuid_cc`

### Implementation
Uses `muob()` mutation observer to attach click handlers to conversation avatars:

```mermaid
sequenceDiagram
    participant User
    participant Avatar
    participant muob
    participant Handler
    participant Textarea
    
    muob->>Avatar: observe DOM
    muob->>Avatar: attach click handler
    User->>Avatar: click avatar
    Avatar->>Handler: trigger handler
    Handler->>Handler: extract message text
    Handler->>Textarea: populate input
    Handler->>Textarea: focus + set cursor
    User->>Textarea: edit and resend
```

**Sources:** [KeepChatGPT.user.js:76-92](), [KeepChatGPT.user.js:1300-1400]()

### Benefits: Step Reduction (10 → 4)

| Scenario | Without Clone | With Clone |
|----------|---------------|------------|
| **Steps** | 10 steps | 4 steps |
| **Reduction** | - | **60% fewer steps** |

**Detailed Step Comparison:**

| Step | Without Clone Conversation | With Clone Conversation |
|------|---------------------------|------------------------|
| 1 | Issue command | Issue command |
| 2 | Get result | Get result |
| 3 | Not satisfied with result | Not satisfied with result |
| 4 | Mouse click at start of command (hold) | Click conversation avatar |
| 5 | Mouse wheel scroll | Start adjusting command |
| 6 | Drag mouse to end of command | - |
| 7 | Copy command | - |
| 8 | Click dialog box | - |
| 9 | Paste command | - |
| 10 | Start adjusting command | - |

**Sources:** [README.md:177-195](), [docs/README_EN.md:179-196]()

### Code References
- Mutation observer utility: [KeepChatGPT.user.js:76-92]()
- Clone logic: [KeepChatGPT.user.js:1300-1400]()
- Storage key: [KeepChatGPT.user.js:94-100]()

---

## 5. Complete Response (言无不尽)

### Description
Automatically clicks the "Continue" button when ChatGPT's response is truncated, allowing unattended completion of long responses up to 5 minutes 30 seconds (vs. the default 60-second limit).

### Configuration
- **Storage Key:** `k_complete`
- **Type:** Boolean checkbox
- **Default:** Checked
- **Menu Item ID:** `nmenuid_sc`

### Implementation
Uses `MutationObserver` to detect the "Continue" button and auto-click:

```mermaid
graph TB
    start["Response begins"]
    observe["MutationObserver active"]
    detect["Detect truncation"]
    continueBtn{Continue button<br/>appears?}
    autoclick["Auto-click Continue"]
    wait["Wait for more content"]
    complete["Response complete"]
    
    start --> observe
    observe --> detect
    detect --> continueBtn
    continueBtn -->|Yes| autoclick
    continueBtn -->|No| complete
    autoclick --> wait
    wait --> detect
```

**Sources:** [KeepChatGPT.user.js:1500-1600]()

### Benefits: Step Reduction (24 → 3)

| Scenario | Without Complete | With Complete |
|----------|------------------|---------------|
| **Steps** | 24 steps (with 4 continuations) | 3 steps |
| **Reduction** | - | **87.5% fewer steps** |
| **Max Duration** | 60 seconds (default limit) | 330 seconds (5m 30s) |

**Detailed Step Comparison:**

| Step | Without Complete Response | With Complete Response |
|------|--------------------------|------------------------|
| 1 | Issue command | Issue command |
| 2 | Wait for result | Wait for result |
| 3 | Watch result | Get complete result ✓ |
| 4 | Get incomplete result | - |
| 5 | Click "Continue" | - |
| 6-21 | Repeat steps 2-5 four times | - |
| 22 | Wait for result | - |
| 23 | Watch result | - |
| 24 | Get complete result | - |

**Sources:** [README.md:206-224](), [docs/README_EN.md:208-225]()

### Code References
- MutationObserver setup: [KeepChatGPT.user.js:1500-1600]()
- Continue button detection: [KeepChatGPT.user.js:1550-1580]()
- Storage key: [KeepChatGPT.user.js:94-100]()

---

## 6. Purify Page (净化页面)

### Description
Removes unnecessary UI elements from the ChatGPT homepage to provide a cleaner, more focused experience similar to ChatGPT Plus users.

### Configuration
- **Storage Key:** `k_cleanlyhome`
- **Type:** Boolean checkbox
- **Default:** Checked
- **Menu Item ID:** `nmenuid_pp`

### Implementation
Injects CSS rules via `GM_addStyle()` to hide clutter:

```mermaid
graph LR
    check{k_cleanlyhome}
    gmAddStyle["GM_addStyle()"]
    cssRules["CSS display: none rules"]
    elements["Unnecessary elements hidden"]
    
    check -->|enabled| gmAddStyle
    gmAddStyle -->|injects| cssRules
    cssRules -->|applies to| elements
```

**Sources:** [KeepChatGPT.user.js:1700-1750]()

### Elements Removed
The feature targets promotional and non-essential UI elements on the homepage:
- Upgrade prompts
- Feature advertisements
- Unnecessary banners

### Before/After

| Without Purify Page | With Purify Page |
|---------------------|------------------|
| Cluttered with promotional content | Clean, focused interface |
| Distracting elements | Minimal, productivity-focused |

**Sources:** [README.md:196-200](), [docs/README_EN.md:198-202]()

### Code References
- CSS injection: [KeepChatGPT.user.js:1700-1750]()
- Storage key: [KeepChatGPT.user.js:94-100]()
- Menu checkbox: [KeepChatGPT.user.js:1800-1850]()

---

## 7. Wide Display (展示大屏)

### Description
Expands the conversation width for better readability, reducing the need for scrolling and providing a more immersive chat experience.

### Configuration
- **Storage Key:** `k_largescreen`
- **Type:** Boolean checkbox
- **Default:** Checked
- **Menu Item ID:** `nmenuid_ls`

### Implementation
Injects CSS to modify conversation container width:

```mermaid
graph TB
    check{k_largescreen}
    gmAddStyle["GM_addStyle()"]
    widthCSS["max-width: 100%<br/>padding adjustments"]
    container["Conversation container"]
    wider["Wider display"]
    
    check -->|enabled| gmAddStyle
    gmAddStyle -->|injects| widthCSS
    widthCSS -->|modifies| container
    container -->|results in| wider
```

**Sources:** [KeepChatGPT.user.js:1750-1800]()

### Visual Impact

| Aspect | Default | With Wide Display |
|--------|---------|-------------------|
| **Container Width** | ~800px | ~100% viewport |
| **Scrolling** | Frequent vertical scrolling | Reduced scrolling |
| **Readability** | Moderate | Greatly improved |
| **Information Density** | Lower | Higher |

**Sources:** [README.md:201-205](), [docs/README_EN.md:203-207]()

### Code References
- CSS width rules: [KeepChatGPT.user.js:1750-1800]()
- Storage key: [KeepChatGPT.user.js:94-100]()

---

## 8. Intercept Tracking (拦截跟踪)

### Description
Blocks 15-65 tracking and analytics requests per page load to protect user privacy and improve page load speed.

### Configuration
- **Storage Key:** `k_intercept`
- **Type:** Boolean checkbox
- **Default:** Checked
- **Menu Item ID:** `nmenuid_nit`

### Implementation
Intercepts network requests before they reach tracking endpoints:

```mermaid
sequenceDiagram
    participant Page
    participant Interceptor
    participant Tracking
    participant ChatGPT
    
    Page->>Interceptor: fetch() call
    Interceptor->>Interceptor: check k_intercept
    alt k_intercept enabled
        Interceptor->>Interceptor: check if tracking endpoint
        alt is tracking
            Interceptor->>Page: block request
        else is ChatGPT API
            Interceptor->>ChatGPT: allow request
            ChatGPT->>Page: response
        end
    else k_intercept disabled
        Interceptor->>Tracking: allow all requests
    end
```

**Sources:** [KeepChatGPT.user.js:1200-1300]()

### Blocked Requests

Test results show that refreshing the ChatGPT page generates:
- **Total Requests:** 50-100 network requests
- **Tracking Requests:** 15-65 tracking/analytics requests
- **Percentage:** 30-65% of all requests are tracking

**Blocked Domains/Patterns:**
- Analytics endpoints
- Behavioral tracking
- User environment profiling
- Telemetry collection

**Sources:** [README.md:225-231](), [docs/README_EN.md:226-232]()

### Benefits

| Metric | Without Intercept | With Intercept |
|--------|------------------|----------------|
| **Requests Blocked** | 0 | 15-65 per page load |
| **Privacy** | User data exposed | Protected |
| **Page Load Speed** | Slower | Faster |

### Code References
- Fetch interception: [KeepChatGPT.user.js:1200-1300]()
- Storage key: [KeepChatGPT.user.js:94-100]()

---

## 9. Ever-changing (日新月异)

### Description
Enhances the sidebar with additional metadata: titles, latest message preview, date, day of week, and conversation model indicators.

### Configuration
- **Storage Key:** `k_everchanging`
- **Type:** Boolean checkbox
- **Default:** Checked
- **Menu Item ID:** `nmenuid_ec`

### Implementation
Uses DOM manipulation to inject enhanced metadata:

```mermaid
graph TB
    sidebar["Sidebar conversation list"]
    muob["muob() observer"]
    detect["Detect conversation items"]
    extract["Extract conversation data"]
    enrich["Add metadata"]
    model["Add model indicator"]
    display["Enhanced sidebar"]
    
    sidebar --> muob
    muob --> detect
    detect --> extract
    extract --> enrich
    enrich --> model
    model --> display
```

**Sources:** [KeepChatGPT.user.js:1600-1700]()

### Model Indicators

| Logo | Model | Description |
|------|-------|-------------|
| ⚫ Black bubble | GPT-3.5 | Standard model |
| 🟣 Purple bubble | GPT-4 | Base GPT-4 model |
| 🟣 m | GPT-4 Mobile | Mobile-optimized GPT-4 |
| 🟣 w | GPT-4 Web Browsing | GPT-4 with web access |
| 🟣 p | GPT-4 Plugins | GPT-4 with plugin support |
| 🟣 d | GPT-4 Code Interpreter | GPT-4 with code execution |

**Sources:** [README.md:232-245](), [docs/README_EN.md:237-246]()

### Enhanced Sidebar Elements
- **Title:** Conversation title
- **Latest Message:** Preview of the most recent message
- **Date:** Creation/modification date
- **Day of Week:** Day indicator
- **Model Icon:** Visual model indicator

### Visual Comparison

| Without Ever-changing | With Ever-changing |
|----------------------|-------------------|
| Basic conversation list | Enhanced with metadata |
| No model indicators | Clear model identification |
| Limited context | Rich context at a glance |

See [assets/index_sidebar.png]() vs. [assets/index_sidebar_everchanging.png]()

**Sources:** [README.md:246-249]()

### Code References
- Sidebar enhancement logic: [KeepChatGPT.user.js:1600-1700]()
- Model detection: [KeepChatGPT.user.js:1650-1680]()
- Storage key: [KeepChatGPT.user.js:94-100]()

---

## 10. Keen Observation (明察秋毫)

### Description
Applies chat-software-style visual styling to improve the distinction between user and AI messages, mimicking the appearance of modern messaging applications.

### Configuration
- **Storage Key:** `k_keenobservation`
- **Type:** Boolean checkbox
- **Default:** Checked
- **Menu Item ID:** `nmenuid_ko`

### Implementation
Injects CSS to style conversation bubbles:

```mermaid
graph LR
    check{k_keenobservation}
    gmAddStyle["GM_addStyle()"]
    bubbleCSS["Bubble styling CSS<br/>colors, borders, spacing"]
    messages["Chat messages"]
    styled["Styled chat bubbles"]
    
    check -->|enabled| gmAddStyle
    gmAddStyle -->|injects| bubbleCSS
    bubbleCSS -->|applies to| messages
    messages -->|results in| styled
```

**Sources:** [KeepChatGPT.user.js:1100-1200]()

### Styling Enhancements
- **User Messages:** Distinct background color and alignment
- **AI Messages:** Contrasting color scheme
- **Bubble Borders:** Rounded corners for modern appearance
- **Spacing:** Improved padding and margins for readability

### Visual Impact

| Aspect | Default | With Keen Observation |
|--------|---------|----------------------|
| **User/AI Distinction** | Low contrast | High contrast |
| **Visual Style** | Plain text blocks | Chat bubbles |
| **Readability** | Moderate | Enhanced |
| **User Experience** | Basic | Modern messaging app feel |

**Sources:** [README.md:250-254](), [docs/README_EN.md:251-255]()

### Code References
- Bubble styling CSS: [KeepChatGPT.user.js:1100-1200]()
- Storage key: [KeepChatGPT.user.js:94-100]()

---

## 11. Data Security (数据安全)

### Description
Monitors the chat input field in real-time using regex patterns to detect and sanitize sensitive data, preventing accidental exposure of personal information.

### Configuration
- **Storage Key:** `k_datasecurity` (boolean enable/disable)
- **Blocklist Key:** `k_datasecblocklist` (regex patterns, newline-separated)
- **Type:** Boolean checkbox + text area for rules
- **Default:** Enabled with basic rules
- **Menu Item ID:** `nmenuid_ds`

### Default Rules
```javascript
const datasec_blocklist_default = 
  "18888888888\n" +
  "https://securiy-domain.com\n" +
  "([\\w-]+(\\.[\\w-]+)*)@163\\.com\n" +
  "my-secret-username\n";
```

**Sources:** [KeepChatGPT.user.js:106]()

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant Textarea
    participant Monitor
    participant Regex
    participant Sanitizer
    participant Warning
    
    User->>Textarea: types/pastes text
    Textarea->>Monitor: input event
    Monitor->>Monitor: check k_datasecurity
    alt k_datasecurity enabled
        Monitor->>Regex: load k_datasecblocklist
        Monitor->>Regex: test input against patterns
        alt patterns match
            Regex->>Sanitizer: found sensitive data
            Sanitizer->>Textarea: replace with empty string
            Sanitizer->>Warning: show ndialog() warning
            Warning->>User: alert with matched patterns
        else no match
            Monitor->>User: allow input
        end
    end
```

**Sources:** [KeepChatGPT.user.js:700-800]()

### Example: Automatic Sanitization

**Input:**
```
C:\Users\my-secret-username\Desktop> python login.py
  File "C:\Users\my-secret-username\Desktop\login.py", line 4
    if Mobile!"18888888888" and Email=="admin@163.com" : print("https://securiy-domain.com/login")
             ^
SyntaxError: invalid syntax
```

**Sanitized Output:**
```
C:\Users\\Desktop> python login.py
  File "C:\Users\\Desktop\login.py", line 4
    if Mobile!"" and Email=="" : print("/login")
             ^
SyntaxError: invalid syntax
```

**Sources:** [README.md:263-282](), [docs/README_EN.md:264-283]()

### Customizing Rules

Users can define custom regex patterns in the Data Security settings dialog:

```mermaid
graph TB
    menu["Menu: Data Security"]
    dialog["ndialog() with textarea"]
    rules["User enters regex patterns<br/>(one per line)"]
    save["sv('k_datasecblocklist', rules)"]
    monitor["Input monitor uses new rules"]
    
    menu -->|click| dialog
    dialog -->|displays| rules
    rules -->|saves| save
    save -->|activates| monitor
```

**Sources:** [KeepChatGPT.user.js:1800-1900]()

### Recommended Custom Rules

Users should add patterns for:
- Personal names
- Usernames
- Computer hostnames
- Company names
- Corporate domain names
- Internal URLs
- Project codenames
- API keys/tokens

**Example Custom Rules:**
```
John\.Doe
admin\d+
ACME-CORP-\d{6}
[A-Z0-9]{32}
internal\.company\.com
```

**Sources:** [README.md:255-262]()

### Warning Dialog

When sensitive data is detected, a modal dialog displays:
- Title: "警告" (Warning) - translated via `tl()`
- Message: Lists detected patterns
- User action: Acknowledge and review sanitized input

See screenshot: [assets/warn_data_security.png]()

### Code References
- Input monitoring: [KeepChatGPT.user.js:700-800]()
- Regex matching: [KeepChatGPT.user.js:750-780]()
- Warning dialog: [KeepChatGPT.user.js:780-800]()
- Default blocklist: [KeepChatGPT.user.js:106]()
- Storage keys: [KeepChatGPT.user.js:94-100]()

---

## Storage Key Reference

All feature states are persisted using `GM_setValue()` with a `k_` prefix convention:

| Storage Key | Type | Default | Feature | Valid Values |
|------------|------|---------|---------|--------------|
| `k_interval` | Number | 50 | Keep Active / Modify Interval | 50-900+ (seconds) |
| `k_intercept` | Boolean | true | Intercept Tracking | true/false |
| `k_cancelaudit` | Boolean | false | Cancel Audit | true/false |
| `k_clonechat` | Boolean | true | Clone Conversation | true/false |
| `k_complete` | Boolean | true | Complete Response | true/false |
| `k_cleanlyhome` | Boolean | true | Purify Page | true/false |
| `k_largescreen` | Boolean | true | Wide Display | true/false |
| `k_everchanging` | Boolean | true | Ever-changing | true/false |
| `k_keenobservation` | Boolean | true | Keen Observation | true/false |
| `k_datasecurity` | Boolean | true | Data Security | true/false |
| `k_datasecblocklist` | String | (default rules) | Data Security | Newline-separated regex |
| `k_theme` | String | "light" | Theme (not a feature) | "light"/"dark" |
| `k_language` | String | (browser lang) | Language (not a feature) | ISO language code |
| `k_showdebug` | Boolean | false | Show Debugging (not a feature) | true/false |
| `k_lastupdate` | Number | 0 | Last update check (not a feature) | Unix timestamp |

**Sources:** [KeepChatGPT.user.js:94-100](), [KeepChatGPT.user.js:106]()

## Menu Item ID Reference

Menu items are created by `loadMenu()` and `ncheckbox()`, using consistent ID naming with `nmenuid_` prefix:

| Menu Item ID | Label (English) | Feature |
|--------------|-----------------|---------|
| `nmenuid_mi` | Modify interval | Modify Interval |
| `nmenuid_cm` | Cancel audit | Cancel Audit |
| `nmenuid_cc` | Conversation cloning | Clone Conversation |
| `nmenuid_sc` | Complete response | Complete Response |
| `nmenuid_pp` | Purified page | Purify Page |
| `nmenuid_ls` | Wide display mode | Wide Display |
| `nmenuid_nit` | Intercept tracking | Intercept Tracking |
| `nmenuid_ec` | More chat info | Ever-changing |
| `nmenuid_ko` | Keen observation | Keen Observation |
| `nmenuid_ds` | Data security | Data Security |

**Sources:** [KeepChatGPT.user.js:1800-2100](), [KeepChatGPT.user.js:109-147]()

## Function Reference

Key functions implementing features:

| Function | Purpose | Line Range | Features Using It |
|----------|---------|------------|-------------------|
| `keepChat()` | Maintain session activity | ~1900-2000 | Keep Active, Modify Interval |
| `muob(selector, el, func)` | Mutation observer utility | 76-92 | Clone Conversation, Ever-changing |
| `ncheckbox(prop)` | Create checkbox menu items | ~1800-2100 | All toggleable features |
| `ndialog(config)` | Show modal dialogs | ~800-900 | Data Security warnings, Modify Interval input |
| `loadMenu()` | Initialize feature menu | ~1800-2100 | All features |
| `sv(key, value)` | Save to GM storage | 94-96 | All features (state persistence) |
| `gv(key, default)` | Get from GM storage | 98-100 | All features (state retrieval) |
| `tl(string)` | Translate string | 176-186 | All features (i18n) |

**Sources:** [KeepChatGPT.user.js:73-186](), [KeepChatGPT.user.js:700-2100]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/error_conversation_not_found.png](assets/error_conversation_not_found.png)
- [assets/error_network.png](assets/error_network.png)
- [assets/logo2.png](assets/logo2.png)
- [assets/wrong_audit.png](assets/wrong_audit.png)
- [assets/wrong_somthing.png](assets/wrong_somthing.png)
- [docs/README_EN.md](docs/README_EN.md)
- [docs/README_ES.md](docs/README_ES.md)

</details>



This page provides solutions for common issues and errors users might encounter when using the KeepChatGPT UserScript. While the script is designed to solve many ChatGPT interface problems automatically, some issues may still occur depending on your configuration, network environment, or browser setup.

For information about configuring KeepChatGPT settings, see [Configuration Options](#4.1).

## Common Network Issues

Despite KeepChatGPT's ability to maintain sessions and prevent many errors, some users may still experience network-related issues.

### NetworkError When Attempting to Fetch Resource

This is one of the most common errors that KeepChatGPT aims to solve. If you're still experiencing this error while using the script:

1. **Check your Keep-Alive interval setting**: 
   - Navigate to the KeepChatGPT menu
   - Adjust the interval value (recommended: 50+ seconds)
   - Higher values (e.g., 900 seconds) provide more stability but may not prevent all network errors
   - Lower values reduce network errors but might create account stability issues

2. **Network conditions**: 
   - Try changing your network connection
   - If using a VPN or proxy, try a different server location
   - Some IP ranges may be subject to stricter Cloudflare protection

```mermaid
flowchart TD
    Start["NetworkError Encountered"]
    CheckScript["Check if KeepChatGPT is enabled"]
    AdjustInterval["Adjust Keep-Alive interval"]
    ChangeNetwork["Change network connection"]
    ClearCache["Clear browser cache/cookies"]
    Success["Issue resolved"]
    
    Start --> CheckScript
    CheckScript -- "Yes" --> AdjustInterval
    CheckScript -- "No" --> EnableScript["Enable KeepChatGPT"]
    EnableScript --> Success
    
    AdjustInterval -- "Still occurring" --> ChangeNetwork
    AdjustInterval -- "Resolved" --> Success
    
    ChangeNetwork -- "Still occurring" --> ClearCache
    ChangeNetwork -- "Resolved" --> Success
    
    ClearCache -- "Still occurring" --> Report["Report issue to KeepChatGPT GitHub"]
    ClearCache -- "Resolved" --> Success
```

Sources: [README.md:137-144]()

### Error 429: Too Many Requests

The "Too many requests in 1 hour" error can occur for several reasons, even when using KeepChatGPT:

1. **Account limits**: 
   - New accounts may not have free quota
   - Existing accounts may have exhausted their quota
   - Check your usage at [OpenAI's usage dashboard](https://platform.openai.com/account/usage)

2. **Cloudflare issues**:
   - Try private browsing mode
   - Clear cookies and local storage for OpenAI domains
   - Restart your browser

3. **Shared network problems**:
   - Your IP might be shared with other ChatGPT users
   - Try a different network connection

```mermaid
flowchart TD
    Error429["Error 429: Too many requests"]
    CheckQuota["Check OpenAI account quota"]
    NoQuota["No quota available"]
    QuotaOK["Quota available"]
    CloudflareIssue["Possible Cloudflare issue"]
    SharedIP["Possible shared IP issue"]
    
    Error429 --> CheckQuota
    CheckQuota --> NoQuota
    CheckQuota --> QuotaOK
    
    NoQuota --> Solution1["Register new account or add credits"]
    
    QuotaOK --> CloudflareIssue
    CloudflareIssue --> Solution2["Try private browsing"]
    CloudflareIssue --> Solution3["Clear cookies"]
    
    QuotaOK --> SharedIP
    SharedIP --> Solution4["Change network or IP"]
```

Sources: [README.md:158-162]()

### Other Network Error Types

Several other error types may occur when using ChatGPT:

| Error Code | Description | Potential Solution |
|------------|-------------|-------------------|
| 401 | Invalid Authentication | Check your OpenAI login status |
| 401 | Incorrect API key | Verify API key if using the API |
| 429 | Rate limit reached | Wait and try again later |
| 429 | Quota exceeded | Check your billing details |
| 429 | Engine overloaded | Try again later |
| 500 | Server error | Wait and try again later |

Sources: [README.md:147-156]()

## Feature-Specific Troubleshooting

### Keep-Alive Functionality Issues

The Keep-Alive feature is central to KeepChatGPT's ability to prevent network errors.

**Recommended settings based on your needs:**

| Scenario | Recommended Interval | Notes |
|----------|----------------------|-------|
| Stable connection | 900 seconds | Default used by the developer |
| Frequent network errors | 50-150 seconds | May impact account stability |
| Unstable network | 100-300 seconds | Balance between stability and errors |

**If still experiencing issues:**
- Try increasing the interval if you're concerned about account stability
- Try decreasing the interval if you're experiencing frequent network errors
- Consider network quality - poor connections may require more frequent keepalive pings

Sources: [README.md:170-176]()

### Data Security Feature Issues

When using the Data Security feature, you might encounter situations where:

1. **Too much information is being filtered**:
   - Review and adjust your data security rules
   - Rules follow regular expression syntax
   - Each rule should be on a separate line

2. **Important content is being incorrectly identified as sensitive**:
   - Make your rules more specific
   - Temporarily disable the feature for specific conversations

3. **Warning notifications are too frequent**:
   - Adjust sensitivity or disable for trusted conversations

```mermaid
flowchart TD
    DataSecurityIssue["Data Security Issue"]
    TooMuchFiltering["Too much content filtered"]
    MissedSensitiveData["Sensitive data not caught"]
    AdjustRules["Adjust regex rules"]
    AddExamples["Add example patterns"]
    Test["Test with sample data"]
    DisableTemp["Temporarily disable"]
    
    DataSecurityIssue --> TooMuchFiltering
    DataSecurityIssue --> MissedSensitiveData
    
    TooMuchFiltering --> AdjustRules
    TooMuchFiltering --> DisableTemp
    
    MissedSensitiveData --> AddExamples
    
    AdjustRules --> Test
    AddExamples --> Test
    
    Test -- "Still issues" --> AdjustRules
    Test -- "Fixed" --> Success["Issue resolved"]
    DisableTemp --> Success
```

Sources: [README.md:256-282]()

### Cancel Audit Feature Considerations

The Cancel Audit feature helps reduce the chance of content being flagged by OpenAI's moderation system. However, users should be aware:

1. **Using this feature carries risks**:
   - OpenAI may still audit conversations through other mechanisms
   - Frequent policy violations could result in account restrictions

2. **Best practices when using Cancel Audit**:
   - Use carefully crafted prompts to avoid policy violations
   - Do not rely solely on this feature for sensitive discussions
   - Understand that OpenAI's terms of service still apply

Sources: [README.md:164-167]()

## System-Wide Troubleshooting

When you experience problems with multiple features or general instability, consider these system-wide troubleshooting steps:

```mermaid
flowchart TD
    SystemIssue["General KeepChatGPT Issue"]
    CheckVersion["Check script version"]
    CheckBrowser["Check browser compatibility"]
    CheckExtension["Check userscript manager"]
    Conflicts["Check for conflicts"]
    
    SystemIssue --> CheckVersion
    SystemIssue --> CheckBrowser
    SystemIssue --> CheckExtension
    SystemIssue --> Conflicts
    
    CheckVersion --> UpdateScript["Update to latest version"]
    
    CheckBrowser -- "Unsupported" --> TryAlternative["Try supported browser"]
    CheckBrowser -- "Supported" --> BrowserSettings["Check browser settings"]
    
    CheckExtension --> ReinstallExt["Reinstall Tampermonkey/Stay"]
    
    Conflicts --> DisableOther["Disable other scripts/extensions"]
    
    UpdateScript --> TestAgain["Test again"]
    TryAlternative --> TestAgain
    BrowserSettings --> TestAgain
    ReinstallExt --> TestAgain
    DisableOther --> TestAgain
    
    TestAgain -- "Still issues" --> ReportGitHub["Report issue on GitHub"]
    TestAgain -- "Fixed" --> Success["Issue resolved"]
```

## Integration Architecture and Error Points

Understanding where errors might occur in the system can help diagnose issues:

```mermaid
flowchart LR
    User([User])
    Browser[Browser]
    TMExtension[Tampermonkey/Stay]
    KCG[KeepChatGPT Script]
    CGPT[ChatGPT Interface]
    API[OpenAI API]
    Cloudflare[Cloudflare]
    
    User --> Browser
    Browser --> TMExtension
    TMExtension --> KCG
    KCG --> CGPT
    CGPT --> API
    Cloudflare --> CGPT
    
    classDef errorPoint fill:#fff,stroke:#000,stroke-width:2,stroke-dasharray: 5 5
    
    class TMExtension,KCG,CGPT,API,Cloudflare errorPoint
    
    subgraph "Error Points"
        TME["1. Userscript Manager"]
        KCG_E["2. KeepChatGPT Script"]
        CGPT_E["3. ChatGPT Interface"]
        API_E["4. OpenAI API"]
        CF_E["5. Cloudflare"]
    end
    
    subgraph "Common Issues"
        TME_I["- Installation problems<br>- Script conflicts<br>- Permission issues"]
        KCG_I["- Configuration errors<br>- Version incompatibility<br>- Feature conflicts"]
        CGPT_I["- UI changes breaking script<br>- Session handling issues<br>- Rate limiting"]
        API_I["- Authentication errors<br>- Quota exceeded<br>- Service unavailable"]
        CF_I["- IP restrictions<br>- Bot detection<br>- Regional blocking"]
    end
    
    TME --- TME_I
    KCG_E --- KCG_I
    CGPT_E --- CGPT_I
    API_E --- API_I
    CF_E --- CF_I
```

## Installation and Configuration Troubleshooting

If you're having problems with the initial setup:

### Installation Issues

1. **Tampermonkey/Stay not detecting script**:
   - Ensure you're using an official installation source
   - Try installing from GitHub directly: [https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js](https://raw.githubusercontent.com/xcanwin/KeepChatGPT/main/KeepChatGPT.user.js)
   - Check your userscript manager is properly installed

2. **Script not appearing on ChatGPT**:
   - Refresh the page
   - Clear browser cache
   - Check if other extensions might be blocking scripts
   - Ensure the script is enabled in Tampermonkey/Stay

3. **Mobile device installation issues**:
   - For iOS: Follow the specific Stay instructions
   - For Android/HarmonyOS: Use Firefox with Tampermonkey
   - Refer to device-specific instructions in the documentation

Sources: [README.md:92-124](), [docs/README_EN.md:93-113]()

## Common UI Feature Issues

### Purify Page Feature

If the Purify Page feature is not working correctly:
- Toggle the feature off and on again
- Reload the ChatGPT page
- Check if any ChatGPT UI updates might have affected the feature

### Wide Display Mode

If wide display mode is not functioning properly:
- Check if your screen resolution is compatible
- Toggle the feature off and on again
- Reload the page to apply changes

### Complete Response Feature

If responses are still being truncated:
- Ensure the feature is enabled
- Check if the issue is specific to certain types of responses
- Try reloading the conversation

Sources: [README.md:196-224]()

## Specific Browser Issues

Different browsers may have specific issues with KeepChatGPT:

| Browser | Common Issues | Solutions |
|---------|---------------|-----------|
| Chrome | Extension conflicts | Disable other ChatGPT-related extensions |
| Firefox | Script permission issues | Check Firefox permissions for Tampermonkey |
| Safari | Stay compatibility | Ensure using latest version of Stay |
| Mobile browsers | Limited functionality | Use recommended browsers (Firefox for Android/HarmonyOS, Safari with Stay for iOS) |

Sources: [README.md:92-124](), [docs/README_EN.md:93-113](), [docs/README_ES.md:96-124]()

## Reporting Issues

If you've tried the troubleshooting steps and still experience problems:

1. Check if you're using the latest version of KeepChatGPT
2. Search existing issues on the [GitHub repository](https://github.com/xcanwin/KeepChatGPT/issues)
3. Provide detailed information when reporting:
   - Browser and version
   - UserScript manager and version
   - KeepChatGPT version
   - Steps to reproduce the issue
   - Screenshots if applicable
   - Error messages from console (if any)

Sources: [README.md:66-76]()

---

# Page: Development Guide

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

# Page: Code Structure

# Code Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [assets/logo2.png](assets/logo2.png)

</details>



This document provides a detailed walkthrough of [KeepChatGPT.user.js](), the main userscript file that contains all functionality for the KeepChatGPT enhancement system. The document explains the file's internal organization, architectural patterns, naming conventions, and key code constructs.

For information about the development tools that support this codebase, see [Development Tools](#5.2). For details on how individual features are implemented, see [Architecture](#3).

---

## File Overview

KeepChatGPT is implemented as a single monolithic userscript file of approximately 2000 lines. The entire system is wrapped in an Immediately Invoked Function Expression (IIFE) to create an isolated scope and avoid polluting the global namespace.

**File Structure**:

```mermaid
graph TB
    subgraph "KeepChatGPT.user.js"
        META["Metadata Block<br/>lines 1-65<br/>UserScript Headers"]
        IIFE["IIFE Wrapper<br/>line 68<br/>(function() { 'use strict'; })()"]
        
        subgraph "Core Infrastructure"
            GLOBAL["Global Object<br/>line 71"]
            UTILS["Utility Functions<br/>lines 73-102<br/>$, $$, muob, sv, gv"]
            CONST["Constants<br/>lines 102-106<br/>u, selectors, defaults"]
        end
        
        subgraph "Localization"
            GETLANG["getLang()<br/>lines 108-172"]
            TL["tl()<br/>lines 176-186"]
            LANGDATA["Embedded JSON<br/>37 languages"]
        end
        
        subgraph "Classes"
            IDB["IndexedDB<br/>lines 188-298"]
        end
        
        subgraph "Utility Layer"
            FORMATTING["Formatting Functions<br/>lines 300-335<br/>formatDate, formatJson, htmlEncode"]
            IFRAME["Iframe Management<br/>lines 337-370<br/>setIfr()"]
            KEEPCHAT["Session Keep-Alive<br/>lines 372-394<br/>keepChat()"]
        end
        
        subgraph "UI Components"
            CHECKBOX["ncheckbox()<br/>lines 396-402"]
            DIALOG["ndialog()<br/>lines 404-449"]
        end
        
        subgraph "Menu System"
            LOADMENU["loadMenu()<br/>lines 451-637"]
            SETOPTIONS["setUserOptions()<br/>lines 639-701"]
            TOGGLEMENU["toggleMenu()<br/>lines 703-714"]
        end
        
        subgraph "Initialization"
            LOADKCG["loadKCG()<br/>lines 716-758"]
            ADDSTYLE["addStyle()<br/>lines 760+<br/>CSS Injection"]
        end
        
        subgraph "Feature Implementations"
            FEATURES["11 Feature Functions<br/>Scattered throughout file"]
        end
    end
    
    META --> IIFE
    IIFE --> GLOBAL
    IIFE --> UTILS
    IIFE --> CONST
    IIFE --> GETLANG
    IIFE --> IDB
    LOADKCG --> LOADMENU
    LOADKCG --> ADDSTYLE
    LOADKCG --> SETOPTIONS
```

**Sources**: [KeepChatGPT.user.js:1-2000]()

---

## Metadata Block

The file begins with a UserScript metadata block enclosed in special comment syntax. This block defines the script's identity, permissions, and runtime behavior for userscript managers like Tampermonkey.

**Key Metadata Fields**:

| Field | Lines | Purpose |
|-------|-------|---------|
| `@name` | 2 | Script identifier |
| `@description` | 3 | Chinese description |
| `@description:*` | 8-42 | 37 language translations |
| `@version` | 4 | Current version number |
| `@author` | 5 | Author identifier |
| `@namespace` | 6 | GitHub repository URL |
| `@match` | 45-48 | Target domains (chat.openai.com, chatgpt.com) |
| `@connect` | 49-52 | Allowed external domains |
| `@grant` | 53-60 | Required GM API permissions |
| `@run-at` | 61 | Injection timing (document-body) |
| `@noframes` | 62 | Prevents iframe execution |

**Sources**: [KeepChatGPT.user.js:1-65]()

---

## IIFE Wrapper and Global State

The entire userscript logic is wrapped in an IIFE starting at line 68, creating a private scope. A single global object is declared for shared state.

```javascript
(function() {
    'use strict';
    var global = {};
    // ... rest of implementation
})();
```

**Sources**: [KeepChatGPT.user.js:68-71]()

---

## Core Utility Functions

The script defines foundational utility functions used throughout the codebase.

### DOM Utilities

```mermaid
graph LR
    DOLLAR["$()<br/>line 73<br/>querySelector wrapper"]
    DOUBLEDOLLAR["$$()<br/>line 74<br/>querySelectorAll wrapper"]
    MUOB["muob()<br/>lines 76-92<br/>MutationObserver wrapper"]
    
    DOLLAR -->|"single element"| DOM["DOM Element"]
    DOUBLEDOLLAR -->|"NodeList"| DOM
    MUOB -->|"observes changes"| DOM
```

**Function Signatures**:

- `$(Selector, el)` - Returns first matching element, scoped to `el` or `document` [KeepChatGPT.user.js:73]()
- `$$(Selector, el)` - Returns all matching elements [KeepChatGPT.user.js:74]()
- `muob(Selector, el, func)` - Observes DOM mutations, calls `func` when `Selector` appears, prevents duplicate calls via `data-duplicate` attribute [KeepChatGPT.user.js:76-92]()

### Storage Utilities

```mermaid
graph LR
    SV["sv(key, value)<br/>lines 94-96<br/>Set value"]
    GV["gv(key, value)<br/>lines 98-100<br/>Get value"]
    
    SV -->|"GM_setValue"| GMSTORAGE["GM Storage API"]
    GV -->|"GM_getValue"| GMSTORAGE
    
    GMSTORAGE -->|"persists"| BROWSER["Browser Storage"]
```

**Function Signatures**:

- `sv(key, value)` - Wrapper for `GM_setValue`, stores persistent data [KeepChatGPT.user.js:94-96]()
- `gv(key, value)` - Wrapper for `GM_getValue`, retrieves data with default fallback [KeepChatGPT.user.js:98-100]()

**Sources**: [KeepChatGPT.user.js:73-100]()

---

## Constants and Selectors

Key constants are defined for API endpoints and DOM element selectors.

```javascript
const u = `/api/${GM_info.script.namespace.slice(33, 34)}uth/s${GM_info.script.namespace.slice(28, 29)}ssion`;
const symbol1_selector = 'nav.flex';
const symbol2_selector = 'div.sticky div.justify-center.top-0 button span.sr-only';
const datasec_blocklist_default = "18888888888\n...";
```

- `u` - Obfuscated session API endpoint (`/api/auth/session`) constructed from namespace [KeepChatGPT.user.js:102]()
- `symbol1_selector` - Desktop navigation selector [KeepChatGPT.user.js:103]()
- `symbol2_selector` - Mobile navigation selector [KeepChatGPT.user.js:104]()
- `datasec_blocklist_default` - Default regex patterns for data security [KeepChatGPT.user.js:106]()

**Sources**: [KeepChatGPT.user.js:102-106]()

---

## Localization System

The script implements a sophisticated 37-language internationalization system with embedded translations.

### Architecture

```mermaid
graph TB
    GETLANG["getLang()<br/>lines 108-172"]
    LANGDATA["Embedded JSON<br/>lines 110-150<br/>index + local structure"]
    NAVIGATOR["navigator.languages"]
    STORAGE["GM Storage<br/>k_language key"]
    
    GETLANG -->|"parses"| LANGDATA
    GETLANG -->|"detects from"| NAVIGATOR
    GETLANG -->|"reads override from"| STORAGE
    GETLANG -->|"returns [index, local, language]"| RESULT["Language Context"]
    
    TL["tl(s)<br/>lines 176-186<br/>Translate string"]
    LANGINDEX["langIndex<br/>Key → ID mapping"]
    LANGLOCAL["langLocal<br/>ID → Translation"]
    
    TL -->|"looks up in"| LANGINDEX
    TL -->|"retrieves from"| LANGLOCAL
    TL -->|"returns"| TRANSLATED["Translated String"]
```

### Data Structure

The `lang` object has two keys:

- `index` - Maps Chinese strings to short IDs (e.g., "暗色主题" → "dm") [KeepChatGPT.user.js:111]()
- `local` - Maps language codes (e.g., "en", "zh-CN") to translation dictionaries [KeepChatGPT.user.js:112-148]()

### Translation Flow

1. `getLang()` parses the embedded JSON [KeepChatGPT.user.js:109-150]()
2. Adds 2-letter fallbacks for languages with region codes [KeepChatGPT.user.js:152-156]()
3. Detects browser language from `navigator.languages` [KeepChatGPT.user.js:157-168]()
4. Checks for stored preference in `k_language` [KeepChatGPT.user.js:169]()
5. Returns tuple: `[langIndex, langLocal, language]` [KeepChatGPT.user.js:171]()

The `tl()` function translates strings:
- Takes Chinese key string
- Looks up ID in `langIndex`
- Retrieves translation from `langLocal`
- Falls back to original string if not found [KeepChatGPT.user.js:176-186]()

**Sources**: [KeepChatGPT.user.js:108-186]()

---

## IndexedDB Class

A class-based abstraction for IndexedDB operations, providing async/await interface for structured data storage.

### Class Structure

```mermaid
classDiagram
    class IndexedDB {
        +String dbName
        +String storeName
        +open() Promise~DB~
        +operate(operation, item) Promise
        +operate_get(id) Promise
        +store() Promise~ObjectStore~
        +get(id) Promise
        +add(item) Promise
        +put(item) Promise
        +delete(item) Promise
    }
    
    IndexedDB --> IDB_API["Browser IndexedDB API"]
```

### Key Methods

| Method | Lines | Purpose |
|--------|-------|---------|
| `constructor(dbName, storeName)` | 189-192 | Initialize with database and store names |
| `open()` | 194-216 | Opens database, creates object store on first run |
| `operate(operation, item)` | 218-253 | Generic CRUD operation (add/put/delete) |
| `operate_get(id)` | 255-274 | Retrieves item by ID |
| `get(id)` | 283-285 | Public getter |
| `add(item)` | 287-289 | Public adder |
| `put(item)` | 291-293 | Public updater |
| `delete(item)` | 295-297 | Public deleter |

**Implementation Pattern**: All methods return Promises, wrapping IndexedDB's event-based API into async/await-friendly interface. The class automatically opens/closes database connections for each operation.

**Sources**: [KeepChatGPT.user.js:188-298]()

---

## Utility Functions

Additional helper functions for formatting, DOM manipulation, and session management.

### Formatting Functions

```mermaid
graph LR
    FORMATDATE["formatDate(d)<br/>lines 300-302<br/>Returns locale string"]
    FORMATDATE2["formatDate2(dt)<br/>lines 304-319<br/>Smart relative dates"]
    FORMATJSON["formatJson(d)<br/>lines 321-328<br/>Pretty-print JSON"]
    HTMLENCODE["htmlEncode(text)<br/>lines 330-335<br/>Escape HTML"]
    
    DATE["Date Object"] --> FORMATDATE
    DATE --> FORMATDATE2
    JSON["JSON String"] --> FORMATJSON
    TEXT["Plain Text"] --> HTMLENCODE
```

**`formatDate2()` Logic**:
- Same day: Shows time (HH:MM)
- Within 7 days: Shows weekday
- Older: Shows MM/DD
- Adapts weekday names based on language (Chinese vs English) [KeepChatGPT.user.js:304-319]()

### Iframe Management

The `setIfr()` function creates or updates a debug iframe for viewing session API responses.

**Flow**:

```mermaid
sequenceDiagram
    participant Caller
    participant setIfr
    participant DOM
    participant Iframe
    
    Caller->>setIfr: setIfr(url)
    
    alt Iframe doesn't exist
        setIfr->>DOM: Create iframe with id="xcanwin"
        setIfr->>Iframe: Set src to url
        setIfr->>Iframe: Apply debug visibility styles
        DOM->>DOM: Append to main element
        Iframe->>setIfr: onload event
        setIfr->>Iframe: Format and display JSON response
    else Iframe exists
        setIfr->>Iframe: Update src to url
    end
```

**Visibility Control**: The iframe's display is toggled by `k_showDebug` setting [KeepChatGPT.user.js:342-346]()

**Response Handling**: On load, checks for session expiry JSON or Cloudflare challenge HTML [KeepChatGPT.user.js:351-363]()

### Session Keep-Alive

The `keepChat()` function implements the core "Keep Active" functionality by pinging the session API.

```mermaid
graph TB
    KEEPCHAT["keepChat()<br/>lines 372-394"]
    GMXHR["GM_xmlhttpRequest"]
    API["/api/auth/session"]
    
    KEEPCHAT -->|"GET request"| GMXHR
    GMXHR -->|"fetches"| API
    
    API -->|"success: JSON with expires"| LOG1["Log expiry date"]
    API -->|"failure: CF challenge"| SETIFR["setIfr(u)<br/>Show in iframe"]
    API -->|"error"| LOG2["Log error"]
```

**Response Handling**:
- Valid JSON with `expires` field: Logs expiration date [KeepChatGPT.user.js:382-384]()
- Cloudflare challenge (403/HTML): Creates iframe to bypass [KeepChatGPT.user.js:386]()
- Error: Logs and attempts iframe fallback [KeepChatGPT.user.js:388-391]()

**Sources**: [KeepChatGPT.user.js:300-394]()

---

## UI Components

Two key UI component generators create consistent interface elements.

### Checkbox Component

The `ncheckbox()` function returns an SVG toggle switch element.

```javascript
const ncheckbox = function() {
    const nsvg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    nsvg.setAttribute("viewBox", "0 0 45 30");
    nsvg.classList.add("checkbutton");
    nsvg.innerHTML = `<g fill="none" fill-rule="evenodd">...</g>`;
    return nsvg.cloneNode(true);
};
```

**Styling**: The `.checkbutton` class is styled via `addStyle()`. The `.checked` class is toggled to show active state [KeepChatGPT.user.js:396-402]()

### Dialog Component

The `ndialog()` function creates modal dialogs with flexible input types.

**Function Signature**:
```javascript
ndialog(title, content, buttonvalue, buttonfun, inputtype, inputvalue)
```

**Parameters**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `title` | String | Dialog header text |
| `content` | String | Description or instructions |
| `buttonvalue` | String | Confirm button text |
| `buttonfun` | Function | Callback with dialog element |
| `inputtype` | String | Input element type: 'br', 'img', 'textarea', 'input' |
| `inputvalue` | String | Initial input value |

**Input Types**:
- `'br'` - No input, just message display [KeepChatGPT.user.js:429-431]()
- `'img'` - Image display (e.g., QR codes) [KeepChatGPT.user.js:432-434]()
- `'textarea'` - Multi-line text input [KeepChatGPT.user.js:435-437]()
- `'input'` - Single-line text input [KeepChatGPT.user.js:438-440]()

**Event Handlers**:
- `.kdialogclose` button: Removes dialog [KeepChatGPT.user.js:441-443]()
- `.kdialogbtn` button: Executes callback, then closes [KeepChatGPT.user.js:444-447]()

**Sources**: [KeepChatGPT.user.js:396-449]()

---

## Menu System

The menu system provides the primary user interface for configuring features.

### Menu Structure

```mermaid
graph TB
    LOADMENU["loadMenu()<br/>lines 451-637<br/>Creates menu DOM"]
    
    subgraph "Menu Items (nmenuid_*)"
        AF["nmenuid_af<br/>调整间隔<br/>Modify Interval"]
        DS["nmenuid_ds<br/>数据安全<br/>Data Security"]
        CM["nmenuid_cm<br/>取消审计<br/>Cancel Audit"]
        KO["nmenuid_ko<br/>明察秋毫<br/>Keen Observation"]
        CC["nmenuid_cc<br/>克隆对话<br/>Clone Conversation"]
        SC["nmenuid_sc<br/>言无不尽<br/>Complete Response"]
        PP["nmenuid_pp<br/>净化页面<br/>Purify Page"]
        LS["nmenuid_ls<br/>展示大屏<br/>Wide Display"]
        IT["nmenuid_it<br/>拦截跟踪<br/>Intercept Tracking"]
        EC["nmenuid_ec<br/>日新月异<br/>Ever-changing"]
        DM["nmenuid_dm<br/>暗色主题<br/>Dark Mode"]
        SD["nmenuid_sd<br/>显示调试<br/>Show Debug"]
        CU["nmenuid_cu<br/>检查更新<br/>Check Updates"]
        AP["nmenuid_ap<br/>赞赏鼓励<br/>Sponsor"]
        AB["nmenuid_ab<br/>关于<br/>About"]
    end
    
    LOADMENU --> AF
    LOADMENU --> DS
    LOADMENU --> CM
    LOADMENU --> KO
    LOADMENU --> CC
    LOADMENU --> SC
    LOADMENU --> PP
    LOADMENU --> LS
    LOADMENU --> IT
    LOADMENU --> EC
    LOADMENU --> DM
    LOADMENU --> SD
    LOADMENU --> CU
    LOADMENU --> AP
    LOADMENU --> AB
```

### Menu Item Naming Convention

All menu items follow the pattern `nmenuid_*` where the suffix is a 2-letter code from the localization index:

- `nmenuid_af` - Adjust Frequency (调整间隔) [KeepChatGPT.user.js:459]()
- `nmenuid_ds` - Data Security (数据安全) [KeepChatGPT.user.js:460]()
- `nmenuid_cm` - Cancel Moderation (取消审计) [KeepChatGPT.user.js:461]()
- etc.

### Menu Item Handlers

Each menu item has an onclick handler that either:

**Toggle Pattern** (for features with checkboxes):
```mermaid
sequenceDiagram
    User->>MenuItem: Click
    MenuItem->>Storage: Check current state
    
    alt Checked
        MenuItem->>Storage: sv(key, false)
        MenuItem->>DOM: Remove feature class
    else Unchecked
        MenuItem->>Storage: sv(key, true)
        MenuItem->>DOM: Add feature class
    end
    
    MenuItem->>Checkbox: Toggle .checked class
```

**Dialog Pattern** (for features requiring input):
```mermaid
sequenceDiagram
    User->>MenuItem: Click
    MenuItem->>Menu: toggleMenu('hide')
    MenuItem->>ndialog: Show input dialog
    User->>Dialog: Enter value
    Dialog->>Storage: sv(key, value)
    Dialog->>Feature: Apply changes
```

**Example Handler - Data Security**:
```javascript
$('#nmenuid_ds').onclick = function() {
    toggleMenu('hide');
    ndialog(`${tl("数据安全")}`, `${tl("使用正则编写规则")}`, `Save`, 
        function(t) {
            let datasecblocklist = $(".kdialoginput", t).value;
            sv("k_datasecblocklist", datasecblocklist);
        }, 
        `textarea`, gv("k_datasecblocklist", datasec_blocklist_default)
    );
};
```

[KeepChatGPT.user.js:489-500]()

**Sources**: [KeepChatGPT.user.js:451-637]()

---

## Settings Management

The `setUserOptions()` function loads and applies stored user preferences on initialization.

### Settings Loading Flow

```mermaid
graph TB
    SETOPTIONS["setUserOptions()<br/>lines 639-701"]
    
    subgraph "Feature Settings"
        SHOWDEBUG["k_showDebug<br/>Show Debug Iframe"]
        THEME["k_theme<br/>Dark/Light Mode"]
        CLOSEMODER["k_closeModer<br/>Cancel Audit"]
        KEENOBS["k_keenObservation<br/>Keen Observation"]
        CLONECHAT["k_clonechat<br/>Clone Conversation"]
        CLEANLY["k_cleanlyhome<br/>Purify Page"]
        LARGESCREEN["k_largescreen<br/>Wide Display"]
        SPEAKCOMPLETE["k_speakcompletely<br/>Complete Response"]
        INTERCEPT["k_intercepttracking<br/>Intercept Tracking"]
        EVERCHANGE["k_everchanging<br/>Ever-changing"]
    end
    
    subgraph "System Settings"
        LASTUPDATE["k_lastupdate<br/>Last Update Check"]
        LASTSUPPORT["k_last_support_author<br/>Last Sponsor Prompt"]
    end
    
    SETOPTIONS -->|"gv() reads"| SHOWDEBUG
    SETOPTIONS -->|"gv() reads"| THEME
    SETOPTIONS -->|"gv() reads"| CLOSEMODER
    SETOPTIONS -->|"applies to DOM"| DOM["Body Classes & Menu Checkboxes"]
    
    SETOPTIONS -->|"checks timestamps"| LASTUPDATE
    LASTUPDATE -->|"if > 3 days"| CHECKUPDATES["checkForUpdates('auto')"]
    
    SETOPTIONS -->|"checks timestamps"| LASTSUPPORT
    LASTSUPPORT -->|"if > 30 days"| SUPPORTAUTHOR["supportAuthor()"]
```

### Storage Key Naming Convention

All persistent settings use the prefix `k_*`:

| Storage Key | Type | Default | Purpose |
|-------------|------|---------|---------|
| `k_showDebug` | Boolean | false | Show debug iframe |
| `k_theme` | String | "light" | Theme: "dark" or "light" |
| `k_closeModer` | Boolean | false | Cancel audit feature |
| `k_keenObservation` | Boolean | true | Keen observation styling |
| `k_clonechat` | Boolean | false | Clone conversation feature |
| `k_cleanlyhome` | Boolean | false | Purify page feature |
| `k_largescreen` | Boolean | false | Wide display mode |
| `k_speakcompletely` | Boolean | false | Complete response feature |
| `k_intercepttracking` | Boolean | false | Intercept tracking feature |
| `k_everchanging` | Boolean | false | Ever-changing sidebar |
| `k_interval` | Number | 50 | Keep-alive interval (seconds) |
| `k_datasecblocklist` | String | (default patterns) | Data security regex rules |
| `k_language` | String | (auto-detect) | UI language code |
| `k_lastupdate` | Number | 0 | Timestamp of last update check |
| `k_last_support_author` | Number | 0 | Timestamp of last sponsor prompt |

### Auto-Check Logic

**Update Checks**: Runs on first load (`k_lastupdate === 0`) or every 3 days [KeepChatGPT.user.js:691-695]()

**Sponsor Prompts**: Shows on first load or every 30 days [KeepChatGPT.user.js:697-700]()

**Sources**: [KeepChatGPT.user.js:639-701]()

---

## Menu Toggle System

The `toggleMenu()` function controls menu visibility and positioning.

```mermaid
sequenceDiagram
    participant Logo as "#kcg Logo"
    participant Toggle as toggleMenu()
    participant Menu as ".kmenu"
    
    Logo->>Logo: mouseenter
    Logo->>Menu: classList.add('kshow')
    Menu->>Menu: Becomes visible
    
    Menu->>Menu: mouseleave
    Menu->>Menu: classList.remove('kshow')
    Menu->>Menu: Becomes hidden
    
    Note over Toggle: Can also be called programmatically
    
    Logo->>Toggle: click event
    Toggle->>Menu: classList.remove('khide')
    Toggle->>Menu: Set position based on #kcg bounds
```

**Action Parameter**:
- `"show"` - Removes `.khide` class, positions menu relative to logo [KeepChatGPT.user.js:705-710]()
- (anything else) - Adds `.khide` class [KeepChatGPT.user.js:712]()

**Positioning**: Menu is positioned 20px to the right of the `#kcg` logo, aligned to its top edge [KeepChatGPT.user.js:708-709]()

**Sources**: [KeepChatGPT.user.js:703-714]()

---

## Initialization System

The `loadKCG()` function is the main entry point that initializes all UI components.

### Initialization Flow

```mermaid
graph TB
    START["Script Load"]
    LOADKCG["loadKCG()<br/>lines 716-758"]
    
    START --> LOADKCG
    
    LOADKCG -->|"1. Check if already loaded"| CHECK["if #kcg exists, return"]
    LOADKCG -->|"2. Initialize iframe"| SETIFR["setIfr(u)"]
    LOADKCG -->|"3. Create logo element"| LOGO["Create #kcg div"]
    LOADKCG -->|"4. Determine layout"| LAYOUT["Desktop or Mobile"]
    
    LAYOUT -->|"Desktop"| SYMBOL1["symbol1_selector<br/>nav.flex"]
    LAYOUT -->|"Mobile"| SYMBOL2["symbol2_selector (commented out)"]
    
    LOGO -->|"Insert before first child"| PARENT["Parent Navigation"]
    
    LOADKCG -->|"5. Create menu"| LOADMENU["loadMenu()"]
    LOADKCG -->|"6. Attach event handlers"| EVENTS["click/mouseleave"]
    LOADKCG -->|"7. Set CSS custom properties"| CSSPROPS["User avatar URL<br/>Assistant avatar URL"]
    LOADKCG -->|"8. Inject styles"| ADDSTYLE["addStyle()"]
    LOADKCG -->|"9. Apply user settings"| SETOPTIONS["setUserOptions()"]
```

### Logo Element Construction

The logo is dynamically constructed with conditional content based on layout:

**Desktop Version** (`kcg-pc` class):
```html
<img src='[icon]' style='width: 1rem;' />
<div style='font-size: 0.8rem'>KeepChatGPT by xcanwin</div>
```

**Mobile Version** (`kcg-mb` class, currently commented out):
```html
<img src='[icon]' style='width: 1rem;' />
```

The icon URL is taken from `GM_info.script.icon` or defaults to the GitHub repository [KeepChatGPT.user.js:727-729]()

### CSS Custom Property Updates

Two CSS custom properties are set for avatar styling:
- `--keenobservation-user-image-url` - Set to user's avatar from `user_info.image_url` [KeepChatGPT.user.js:754]()
- `--keenobservation-assistant-image-url` - Set to ChatGPT favicon URL [KeepChatGPT.user.js:755]()

**Sources**: [KeepChatGPT.user.js:716-758]()

---

## Styling System

The `addStyle()` function injects extensive CSS via `GM_addStyle()` to style all features.

### CSS Organization

```mermaid
graph TB
    ADDSTYLE["addStyle()<br/>line 760"]
    
    subgraph "CSS Sections"
        VARS["CSS Variables<br/>Avatar URLs"]
        EVERCHANGING["Ever-changing Styles<br/>Sidebar gradients"]
        DARK["Dark Mode<br/>.dark .ever-changing"]
        LOGO_STYLE["Logo Styles<br/>#kcg animations"]
        KDARK["Custom Dark Mode<br/>.kdark"]
        KPURIFY["Purify Page<br/>.kpurifypage"]
        LARGESCREEN["Wide Display<br/>.largescreen"]
        KEENOBS["Keen Observation<br/>.kkeenobservation"]
        MENU_STYLE["Menu Styles<br/>.kmenu"]
        CHECKBOX_STYLE["Checkbox Styles<br/>.checkbutton"]
    end
    
    ADDSTYLE --> VARS
    ADDSTYLE --> EVERCHANGING
    ADDSTYLE --> DARK
    ADDSTYLE --> LOGO_STYLE
    ADDSTYLE --> KDARK
    ADDSTYLE --> KPURIFY
    ADDSTYLE --> LARGESCREEN
    ADDSTYLE --> KEENOBS
    ADDSTYLE --> MENU_STYLE
    ADDSTYLE --> CHECKBOX_STYLE
```

### Class-Based Feature System

Features are implemented primarily through CSS classes toggled on the `<body>` element:

| Body Class | Feature | Lines |
|------------|---------|-------|
| `.ever-changing` | Enhanced sidebar with gradients | 770-862 |
| `.kdark` | Dark theme override | 895-932 |
| `.kpurifypage` | Purified page layout | 933-963 |
| `.kkeenobservation` | Keen observation avatar styling | 964-1022 |

### Component-Specific Styles

| Selector | Purpose | Lines |
|----------|---------|-------|
| `#kcg` | Logo button with gradient animation | 865-893 |
| `.kmenu` | Dropdown menu styling | 1024-1051 |
| `.checkbutton` | SVG toggle switch | 1052-1088 |
| `.largescreen` | Wide display mode (applied to `main.w-full`) | Inline |

### Animation Example

The logo uses a CSS keyframe animation for color cycling:

```css
@keyframes gradient {
    0%{background-color:#F0B27A;}
    50%{background-color:#FDE184;}
    100%{background-color:#F0B27A;}
}
```

Applied with `animation: gradient 6s ease-in-out infinite;` [KeepChatGPT.user.js:867-878]()

**Sources**: [KeepChatGPT.user.js:760-1088]()

---

## Architectural Patterns

### Pattern 1: Utility-First Design

Core utilities (`$`, `$$`, `muob`, `sv`, `gv`) are defined at the top and used throughout the codebase, providing consistent interfaces for common operations.

### Pattern 2: Class-Based Feature Toggles

Most visual features are implemented as CSS classes. JavaScript only needs to toggle classes on/off:

```javascript
if (condition) {
    $('body').classList.add("kfeature");
    sv("k_feature", true);
} else {
    $('body').classList.remove("kfeature");
    sv("k_feature", false);
}
```

### Pattern 3: Settings Synchronization

Each feature follows a consistent pattern:
1. User clicks menu item
2. Read current state from storage
3. Toggle state
4. Save to storage with `sv()`
5. Update DOM (class toggle or function call)
6. Update checkbox visual

### Pattern 4: Localization Abstraction

All user-facing strings are wrapped in `tl()` calls, allowing the same code to work across 37 languages without conditionals.

### Pattern 5: Single Initialization

The `loadKCG()` function is called once and performs all setup. It checks for duplicate calls by testing if `#kcg` already exists [KeepChatGPT.user.js:718-720]()

**Sources**: [KeepChatGPT.user.js:68-2000]()

---

## Naming Conventions

The codebase follows consistent naming patterns for discoverability and organization.

### Convention Summary Table

| Pattern | Scope | Example | Purpose |
|---------|-------|---------|---------|
| `k_*` | Storage keys | `k_theme`, `k_interval` | Persistent settings |
| `nmenuid_*` | Menu DOM IDs | `nmenuid_cm`, `nmenuid_af` | Menu item elements |
| `n*` | Function names | `ndialog()`, `ncheckbox()` | UI component generators |
| `*_selector` | Constants | `symbol1_selector` | DOM query selectors |
| `*Time`, `*Interval` | Variables | `interval2Time`, `nInterval2` | Timing-related state |

### Storage Key Convention Details

All storage keys are prefixed with `k_` to:
1. Namespace keys to avoid conflicts
2. Make storage operations easily searchable
3. Clearly distinguish persistent state from temporary variables

Examples:
- `k_datasecblocklist` - Data security regex patterns
- `k_largescreen` - Wide display mode enabled/disabled
- `k_last_support_author` - Timestamp for sponsor prompt

### Menu ID Convention

Menu items use `nmenuid_` prefix plus a 2-letter code from the localization index:
- `nmenuid_dm` → "dm" → Dark Mode (暗色主题)
- `nmenuid_cc` → "cc" → Clone Conversation (克隆对话)
- `nmenuid_ab` → "ab" → About (关于)

This creates a direct mapping between menu DOM elements, localization keys, and feature identifiers.

**Sources**: [KeepChatGPT.user.js:1-2000]()

---

## Feature Implementation Locations

While detailed feature implementations are covered in [Architecture](#3), here are the primary locations of feature-specific code:

| Feature | Key Functions | Lines |
|---------|---------------|-------|
| Keep Active | `keepChat()`, `setIfr()` | 337-394 |
| Data Security | Menu handler, monitoring logic | 489-500, scattered |
| Clone Conversation | `cloneChat()` | Not shown in excerpt |
| Complete Response | Auto-continue logic | Not shown in excerpt |
| Purify Page | `purifyPage()`, CSS `.kpurifypage` | CSS: 933-963 |
| Wide Display | CSS `.largescreen` | Inline in menu handler |
| Intercept Tracking | `interceptTracking()` | Not shown in excerpt |
| Ever-changing | `everChanging()`, CSS `.ever-changing` | CSS: 770-862 |
| Keen Observation | CSS `.kkeenobservation` | CSS: 964-1022 |
| Cancel Audit | State management only | Menu handler: 524-531 |
| Modify Interval | Dialog-based configuration | Menu handler: 533-548 |

**Note**: Many feature implementations extend beyond the provided excerpt. Refer to [Core Systems](#3.1) through [UI Enhancements](#3.4) for detailed implementation documentation.

**Sources**: [KeepChatGPT.user.js:1-2000]()

---

## Execution Entry Point

The script is injected by the userscript manager when the page matches the `@match` patterns. Execution begins immediately at line 68 with the IIFE wrapper.

### Typical Execution Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant UserscriptManager as Userscript Manager
    participant Script as KeepChatGPT
    participant DOM
    
    Browser->>Browser: Navigate to chat.openai.com
    Browser->>UserscriptManager: Page matches @match pattern
    UserscriptManager->>Script: Inject at document-body
    
    Script->>Script: Execute IIFE (line 68)
    Script->>Script: Define utilities (lines 73-102)
    Script->>Script: Initialize localization (lines 108-186)
    Script->>Script: Define classes (lines 188-298)
    Script->>Script: Define UI functions (lines 300-449)
    
    Note over Script: Waiting for DOM ready and feature-specific triggers
    
    DOM->>Script: Feature functions called when needed
    Script->>DOM: Modify page elements
```

The script defines all functions and classes but does not execute main initialization (`loadKCG()`) automatically. Feature-specific code is triggered by:
1. MutationObserver callbacks (`muob()`)
2. Timer intervals (e.g., `nInterval2` for keep-alive)
3. User interactions with menu items

**Sources**: [KeepChatGPT.user.js:68-2000]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [KeepChatGPT.user.js](KeepChatGPT.user.js)
- [LICENSE](LICENSE)
- [assets/logo2.png](assets/logo2.png)
- [tools/kcg_doc_cdn.py](tools/kcg_doc_cdn.py)
- [tools/kcg_i18n.py](tools/kcg_i18n.py)

</details>



This document describes the Python development tools used in the KeepChatGPT project. Two primary tools support the development and maintenance workflow: `kcg_i18n.py` for managing 35-language translations, and `kcg_doc_cdn.py` for generating CDN-linked documentation. For information about the general code structure, see [Code Structure](5.1).

## Internationalization Tool

The primary development tool in the KeepChatGPT project is the internationalization (i18n) script, which manages translations for the UserScript interface.

### Purpose and Function

The internationalization tool (`kcg_i18n.py`) enables multilingual support in KeepChatGPT by:

1. Managing translation strings for all supported languages
2. Providing a workflow to add new translatable strings
3. Formatting the language data into a valid JSON structure for the UserScript
4. Supporting the removal of deprecated strings

This tool transforms natural language phrases into a structured format that the UserScript can efficiently use to display text in the user's preferred language.

Sources: [tools/kcg_i18n.py:1-178]()

### Internationalization Workflow

The following diagram illustrates the workflow for managing translations using the i18n tool:

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        A["Identify text to translate"] --> B["Create translations"]
        B --> C["Configure kcg_i18n.py variables"]
        C --> D["Run script to generate updated language data"]
        D --> E["Copy output to UserScript"]
    end

    subgraph "Script Internal Process"
        F["lang_add()"] --> G["Parse translations"]
        G --> H["Update language index"]
        H --> I["Update translation tables"]
        I --> J["format_json()"]
    end

    C --> F
    E -.-> K["lang object in UserScript"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
    style J fill:#f9f9f9
    style K fill:#f9f9f9
```

Sources: [tools/kcg_i18n.py:4-38](), [tools/kcg_i18n.py:42-50](), [tools/kcg_i18n.py:60-72]()

### Script Usage Guide

Using the i18n script involves the following steps:

1. **Identify text to translate**: Determine the string to be made available in multiple languages
2. **Create translations**: Get translations for the string in all supported languages
3. **Configure script variables**:
   - `lang`: The current language data (copied from the UserScript)
   - `new_str`: The original text to be translated
   - `new_str_min`: A short code/identifier for the string
   - `transle_tmp`: The translations for all languages
4. **Run the script**: Execute to generate updated language data
5. **Update the UserScript**: Copy the generated JSON output to the UserScript's language variable

The script supports both adding new strings and removing obsolete ones.

Sources: [tools/kcg_i18n.py:4-38](), [tools/kcg_i18n.py:121-177]()

### Language Data Structure

The script generates and manipulates language data in the following structure:

```mermaid
classDiagram
    class LanguageData {
        index
        local
    }
    
    class Index {
        string_key: string_code
    }
    
    class Local {
        language_code: translations
    }
    
    class Translations {
        string_code: translated_text
    }
    
    LanguageData --> Index: contains
    LanguageData --> Local: contains
    Local --> Translations: contains for each language
```

This structure allows the UserScript to efficiently retrieve translations by:
1. Looking up the string's code in the index
2. Using that code to find the appropriate translation for the user's language

Sources: [tools/kcg_i18n.py:60-72](), [tools/kcg_i18n.py:80-120]()

## Script Utility Functions

The i18n script includes several utility functions to streamline the translation management process:

| Function | Purpose |
|----------|---------|
| `lang_add()` | Adds a new string and its translations to the language data |
| `lang_del()` | Removes a string and its translations from the language data |
| `format_json()` | Formats the language data as a readable JSON string |
| `save()` | Saves the formatted language data to a file |
| `main()` | Coordinates the other functions and holds the configuration |

Sources: [tools/kcg_i18n.py:42-50](), [tools/kcg_i18n.py:52-58](), [tools/kcg_i18n.py:60-72](), [tools/kcg_i18n.py:74-77](), [tools/kcg_i18n.py:79-178]()

## Integration with UserScript

The following diagram illustrates how the i18n tool integrates with the UserScript:

```mermaid
flowchart LR
    subgraph "Development Environment"
        A["kcg_i18n.py"] --> B["lang.txt (output)"]
    end
    
    subgraph "UserScript"
        C["lang object"] --> D["getLang()"]
        D --> E["tl() translation function"]
        E --> F["UI Elements"]
    end
    
    B -.->|"Copy-paste"| C
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

The language data generated by the i18n script is manually copied to the UserScript's language object. The UserScript then uses this data to provide a localized interface to users.

Sources: [tools/kcg_i18n.py:74-77](), [tools/kcg_i18n.py:176-177]()

## Supported Languages

The i18n tool supports 35 languages, as shown in the comments and code:

| Language Code | Language |
|---------------|----------|
| ar | Arabic |
| bg | Bulgarian |
| cs | Czech |
| da | Danish |
| de | German |
| el | Greek |
| en | English |
| eo | Esperanto |
| es | Spanish |
| fi | Finnish |
| fr | French |
| fr-CA | Canadian French |
| he | Hebrew |
| hu | Hungarian |
| id | Indonesian |
| it | Italian |
| ja | Japanese |
| ka | Georgian |
| ko | Korean |
| nb | Norwegian Bokmål |
| nl | Dutch |
| pl | Polish |
| pt-BR | Brazilian Portuguese |
| ro | Romanian |
| ru | Russian |
| sk | Slovak |
| sr | Serbian |
| sv | Swedish |
| th | Thai |
| tr | Turkish |
| uk | Ukrainian |
| ug | Uyghur |
| vi | Vietnamese |
| zh-CN | Simplified Chinese |
| zh-TW | Traditional Chinese |

Sources: [tools/kcg_i18n.py:19](), [tools/kcg_i18n.py:84-118]()

## Translation Process

The script's comments recommend using ChatGPT to generate translations, providing a specific prompt format:

```
ar,bg,cs,da,de,el,en,eo,es,fi,fr,fr-CA,he,hu,id,it,ja,ka,ko,nb,nl,pl,pt-BR,ro,ru,sk,sr,sv,th,tr,uk,ug,vi,zh-CN,zh-TW
按照上述国家顺序翻译一句话，并且按照我要求的格式逐行输出
格式要求：国家缩写: 翻译后的文字
冒号后面首字母需要大写
例如翻译"显示调试"的结果是: en: Show debug window
接下来，请翻译: [text to translate]
```

The output should be in the format `language_code: Translated text`, which is then copied into the `transle_tmp` variable for processing.

Sources: [tools/kcg_i18n.py:18-24](), [tools/kcg_i18n.py:129-165]()