<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/manifest.json](dist/chrome/manifest.json)
- [dist/chrome/options.js](dist/chrome/options.js)
- [dist/chrome/popup.js](dist/chrome/popup.js)
- [dist/firefox/background.js](dist/firefox/background.js)
- [dist/firefox/content_script.js](dist/firefox/content_script.js)
- [dist/firefox/manifest.json](dist/firefox/manifest.json)
- [dist/firefox/options.js](dist/firefox/options.js)
- [dist/firefox/popup.js](dist/firefox/popup.js)
- [dist/userscript/immersive-translate.user.js](dist/userscript/immersive-translate.user.js)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



This document provides a high-level overview of Immersive Translate's extension architecture, focusing on the separation of execution contexts, inter-component communication patterns, and platform-specific implementations. For detailed information about specific components, see:
- Background script orchestration: [Background Script](#2.2)
- Content script injection and DOM manipulation: [Content Scripts](#2.3)
- Platform-specific builds: [Cross-Platform Distribution](#2.7)

## Purpose and Scope

This page describes the architectural design of Immersive Translate as distributed in the `dist/` directory. Since the source code is proprietary, this documentation covers the built artifacts and their interaction patterns. The extension operates across multiple execution contexts with distinct privileges and capabilities, coordinated through a message-passing architecture.

## Execution Contexts

The extension operates in four primary execution contexts, each with different capabilities and security restrictions:

| Context | Environment | Lifetime | Key Capabilities | Implementation Files |
|---------|------------|----------|------------------|---------------------|
| **Background** | Service Worker (Chrome) / Background Page (Firefox) | Persistent | Full extension APIs, network requests, storage access | [dist/chrome/background.js:1-776199]() |
| **Content Script** | Web page context (isolated) | Per-page | DOM access, limited extension APIs, message passing | [dist/chrome/content_script.js:1-2579029]() |
| **Popup** | Browser action popup | On-demand | Extension APIs, no DOM access | [dist/chrome/popup.js:1-2518510]() |
| **Options** | Settings page | On-demand | Extension APIs, configuration UI | [dist/chrome/options.js:1-2802720]() |

**Sources:** [dist/chrome/manifest.json:1-174](), [dist/firefox/manifest.json:1-175]()

## Component Architecture

### Core Components and File Mapping

```mermaid
graph TB
    subgraph Browser["Browser Environment"]
        subgraph Background["Background Context<br/>(background.js)"]
            BG_ORCHESTRATOR["Central Orchestrator"]
            BG_API["Translation API Handler"]
            BG_CONFIG["Config Manager"]
            BG_STORAGE["Storage Interface"]
        end
        
        subgraph Content["Content Script Context<br/>(content_script.js)"]
            CS_MAIN["Main Content Script"]
            CS_DOM["DOM Manipulator"]
            CS_DETECTOR["Content Type Detector"]
        end
        
        subgraph Inject["Injected Scripts<br/>(Isolated World)"]
            VIDEO_INJECT["video-subtitle/inject.js"]
            IMAGE_INJECT["image/inject.js"]
            BRIDGE_INJECT["browser-bridge/inject.js"]
        end
        
        subgraph UI["User Interface"]
            POPUP["popup.js<br/>Quick Actions"]
            OPTIONS["options.js<br/>Settings Page"]
            SIDE_PANEL["side-panel.html<br/>(Chrome Only)"]
        end
    end
    
    subgraph WebPage["Web Page DOM"]
        PAGE_CONTENT["Page Content"]
        INJECT_CSS["styles/inject.css"]
    end
    
    BG_ORCHESTRATOR -->|"runtime.sendMessage"| CS_MAIN
    CS_MAIN -->|"runtime.sendMessage"| BG_ORCHESTRATOR
    POPUP -->|"runtime.sendMessage"| BG_ORCHESTRATOR
    OPTIONS -->|"runtime.sendMessage"| BG_ORCHESTRATOR
    
    CS_MAIN -->|"injectScript"| VIDEO_INJECT
    CS_MAIN -->|"injectScript"| IMAGE_INJECT
    CS_MAIN -->|"injectScript"| BRIDGE_INJECT
    CS_MAIN -->|"injectCSS"| INJECT_CSS
    
    CS_DOM -->|"manipulates"| PAGE_CONTENT
    VIDEO_INJECT -->|"window.postMessage"| CS_MAIN
    IMAGE_INJECT -->|"window.postMessage"| CS_MAIN
    BRIDGE_INJECT -->|"CustomEvent"| CS_MAIN
    
    BG_API -->|"fetch"| TRANSLATION_API["External Translation APIs"]
    BG_STORAGE -->|"storage.sync/local"| BROWSER_STORAGE["Browser Storage"]
```

**Sources:** [dist/chrome/manifest.json:7-47](), [dist/chrome/manifest.json:10-31]()

### Background Script Structure

The background script serves as the central coordinator, running persistently (Firefox) or as a service worker (Chrome):

**Chrome (Manifest V3):**
```
service_worker: background.js
- Event-driven activation
- Offscreen documents for audio processing
- declarativeNetRequest for request modification
```

**Firefox (Manifest V2):**
```
scripts: [background.js]
- Persistent background page
- webRequest for request interception
- No offscreen document support
```

Key responsibilities:
- Route messages between components via `runtime.onMessage`
- Manage translation API requests and credentials
- Coordinate configuration updates from `config.immersivetranslate.com`
- Handle keyboard shortcuts via `commands` API
- Manage context menus and browser action states

**Sources:** [dist/chrome/manifest.json:7-9](), [dist/firefox/manifest.json:7-11](), [dist/chrome/background.js:1-100]()

### Content Script Injection

Content scripts inject at `document_start` into all frames:

```mermaid
graph LR
    MANIFEST["manifest.json<br/>content_scripts"] -->|"matches: all_urls"| CS_INJECT["content_script.js<br/>injected at document_start"]
    CS_INJECT -->|"DOM Ready"| DETECT["Detect Content Type"]
    
    DETECT -->|"Regular Web"| WEB_HANDLER["Web Page Handler"]
    DETECT -->|"PDF Document"| PDF_HANDLER["PDF Handler<br/>injects pdf/index.html"]
    DETECT -->|"Video Site"| VIDEO_HANDLER["Video Handler<br/>injects video-subtitle/inject.js"]
    DETECT -->|"Image Content"| IMAGE_HANDLER["Image Handler<br/>injects image/inject.js"]
    
    WEB_HANDLER -->|"applies"| INJECT_CSS["styles/inject.css"]
    PDF_HANDLER -->|"creates iframe"| PDF_IFRAME["pdf/index.html iframe"]
    VIDEO_HANDLER -->|"intercepts"| SUBTITLE_API["Platform Subtitle APIs"]
    IMAGE_HANDLER -->|"uses"| TESSERACT["tesseract/worker.min.js"]
```

**Sources:** [dist/chrome/manifest.json:35-47](), [dist/chrome/manifest.json:12-24]()

### Specialized Inject Scripts

The extension dynamically injects specialized scripts for different content types, which run in the page's main world (not isolated):

| Script | Purpose | Communication Method |
|--------|---------|---------------------|
| `video-subtitle/inject.js` | Intercepts subtitle APIs from streaming platforms | `window.postMessage` events |
| `image/inject.js` | OCR processing and image translation overlay | `window.postMessage` events |
| `browser-bridge/inject.js` | Mobile WebView communication (iOS/Android) | `CustomEvent` and `WebViewJavascriptBridge` |

These scripts must be listed in `web_accessible_resources` to be injected:

**Sources:** [dist/chrome/manifest.json:15-19](), [dist/chrome/content_script.js:1-100]()

## Communication Patterns

### Inter-Component Message Passing

```mermaid
sequenceDiagram
    participant User
    participant Popup as popup.js
    participant Background as background.js
    participant Content as content_script.js
    participant Page as Web Page DOM
    
    User->>Popup: Click "Translate"
    Popup->>Background: runtime.sendMessage({type: "toggleTranslate"})
    Background->>Background: Update state
    Background->>Content: tabs.sendMessage(tabId, {type: "translate"})
    Content->>Background: runtime.sendMessage({type: "getConfig"})
    Background-->>Content: return config
    Content->>Page: Manipulate DOM
    Content->>Background: runtime.sendMessage({type: "requestTranslation", text})
    Background->>Background: Call Translation API
    Background-->>Content: return translation
    Content->>Page: Insert translated text
```

**Sources:** [dist/chrome/popup.js:1-100](), [dist/chrome/background.js:1-100](), [dist/chrome/content_script.js:1-100]()

### Content Script to Inject Script Communication

Content scripts use different mechanisms to communicate with injected scripts:

```javascript
// Content script injects script into page
const script = document.createElement('script');
script.src = chrome.runtime.getURL('video-subtitle/inject.js');
document.documentElement.appendChild(script);

// Inject script sends data via postMessage
window.postMessage({
  type: 'SUBTITLE_DATA',
  payload: subtitleInfo
}, '*');

// Content script listens for messages
window.addEventListener('message', (event) => {
  if (event.data.type === 'SUBTITLE_DATA') {
    // Process subtitle data
  }
});
```

**Sources:** [dist/chrome/manifest.json:15](), [dist/chrome/content_script.js:1-100]()

## Platform-Specific Implementations

### Manifest Differences

**Chrome (Manifest V3):**
- `manifest_version: 3`
- `service_worker` for background
- `action` for browser action
- `declarativeNetRequest` for request modification
- `offscreen` permission for audio processing
- `sidePanel` support

**Firefox (Manifest V2):**
- `manifest_version: 2`
- `scripts` array for background
- `browser_action` for toolbar button
- `webRequest` with `webRequestBlocking` for request interception
- No offscreen document support
- No side panel support

**Sources:** [dist/chrome/manifest.json:2-9](), [dist/firefox/manifest.json:2-11]()

### Build-Time Constants

Platform detection is achieved through build-time constants embedded in the code:

```javascript
// From build configuration
const INSTALL_FROM = "chrome_zip";  // or "firefox_zip", "official_userscript"
const IMMERSIVE_TRANSLATE_FIREFOX = "1";  // Firefox builds only

// Runtime detection
function isFirefox() {
  return env.IMMERSIVE_TRANSLATE_FIREFOX === "1";
}
```

**Sources:** [dist/chrome/background.js:1-10](), [dist/firefox/background.js:1-10]()

### Userscript Distribution

The userscript build bundles all functionality into a single file with Greasemonkey API integration:

```javascript
// Userscript metadata block
// @grant       GM.getValue
// @grant       GM.setValue
// @grant       GM.xmlHttpRequest
// @connect     google.com
// @connect     translate.googleapis.com
// [... 50+ domain whitelist entries ...]

// Runtime detection
const IMMERSIVE_TRANSLATE_USERSCRIPT = "1";
```

**Sources:** [dist/userscript/immersive-translate.user.js:1-131]()

## Configuration Management

### Configuration Loading Hierarchy

```mermaid
graph TD
    START["Extension Startup"] --> LOAD_DEFAULT["Load default_config.json<br/>(embedded in build)"]
    LOAD_DEFAULT --> LOAD_LOCAL["Load browser.storage.local"]
    LOAD_LOCAL --> LOAD_SYNC["Load browser.storage.sync"]
    LOAD_SYNC --> FETCH_REMOTE["Fetch config.immersivetranslate.com<br/>(if online options enabled)"]
    FETCH_REMOTE --> MERGE["Merge Configuration<br/>(user > remote > default)"]
    MERGE --> APPLY_CONDITIONAL["Apply Conditional Overrides<br/>(A/B testing, platform, version)"]
    APPLY_CONDITIONAL --> READY["Configuration Ready"]
    
    READY -->|"Update Event"| BROADCAST["Broadcast to all tabs<br/>via runtime.sendMessage"]
```

Configuration sources are documented in detail in [Configuration System](#3).

**Sources:** [dist/chrome/background.js:1-100](), [dist/chrome/manifest.json:21-23]()

## Chrome-Specific Features

### Offscreen Document

Chrome extensions use offscreen documents for audio recording and playback:

```
offscreen.html + offscreen.js
- Provides Web Audio API access
- Handles audio recording for video dubbing
- Runs in hidden document context
- Communicates with background via runtime.sendMessage
```

**Sources:** [dist/chrome/manifest.json:139]()

### Side Panel

Chrome's side panel feature provides a persistent UI:

```
side-panel.html
- Always-available translation interface
- Opened via Alt+S keyboard shortcut
- Separate from popup.html
- Full height of browser window
```

**Sources:** [dist/chrome/manifest.json:20](), [dist/chrome/manifest.json:107-112]()

## Security and Isolation

### Content Security Policy

Chrome extensions enforce strict CSP:

```json
"content_security_policy": {
  "extension_pages": "script-src 'self' 'wasm-unsafe-eval'; object-src 'self'"
}
```

This allows WASM execution (required for Tesseract OCR) while blocking inline scripts.

**Sources:** [dist/chrome/manifest.json:32-34]()

### Cross-Origin Isolation

The extension requires host permissions for translation APIs:

```json
"host_permissions": ["<all_urls>"]
```

Userscripts use `@connect` directives to whitelist allowed domains:

```javascript
// @connect    google.com
// @connect    translate.googleapis.com
// @connect    api.openai.com
// ... (50+ entries)
```

**Sources:** [dist/chrome/manifest.json:141-143](), [dist/userscript/immersive-translate.user.js:34-97]()

## Summary

The Immersive Translate architecture separates concerns across multiple execution contexts:
- **Background script** orchestrates all operations and manages external API communication
- **Content scripts** manipulate page DOM and coordinate specialized handlers
- **Inject scripts** run in page context for deep integration with web applications
- **UI components** (popup, options) provide user interaction points

Communication flows through Chrome's message passing APIs, with platform-specific adaptations for Firefox (Manifest V2) and userscript environments. The modular design allows content-type-specific handlers (PDF, video, images) to be loaded on-demand while maintaining a consistent configuration and translation pipeline.

**Sources:** [dist/chrome/manifest.json:1-174](), [dist/firefox/manifest.json:1-175](), [dist/userscript/immersive-translate.user.js:1-131]()

---

