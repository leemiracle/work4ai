<!-- source: DeepWiki mcp.deepwiki.com · repo xcanwin/KeepChatGPT · page 2 Installation Guide · fetched 2026-11-19 -->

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

