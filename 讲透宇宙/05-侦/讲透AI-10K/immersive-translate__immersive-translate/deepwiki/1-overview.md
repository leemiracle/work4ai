<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_english.md](README_english.md)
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

</details>



Immersive Translate is a closed-source browser extension that provides bilingual translation for web pages, PDFs, videos, e-books, and images. This repository serves as a **release and feedback hub** for the extension, hosting pre-built distribution packages and tracking user feedback through GitHub Issues.

## Repository Purpose

This repository contains:
- **Pre-built extension packages** in `dist/chrome/`, `dist/firefox/`, and `dist/userscript/`
- **Release distributions** via [GitHub Releases](https://github.com/immersive-translate/immersive-translate/releases)
- **User feedback tracking** through [GitHub Issues](https://github.com/immersive-translate/immersive-translate/issues)

**This repository does not contain source code.** The original open-source version was archived on January 17, 2023. See [Project History](page:1.2) for details.

## What This Documentation Covers

This wiki documents the extension's:
- Architecture and component interactions
- Configuration systems and data flows
- User interface components
- Translation pipeline and service integrations
- Cross-platform distribution strategy

The documentation is based on analysis of the distributed artifacts in the `dist/` directory.

Sources: [README.md:1-12](), [README_english.md:1-14]()

## High-Level Architecture

Immersive Translate follows a standard browser extension architecture with specialized components for translation processing.

### Extension Component Structure

```mermaid
graph TB
    subgraph "Distribution Packages"
        CHROME["dist/chrome/"]
        FIREFOX["dist/firefox/"]
        USERSCRIPT["dist/userscript/"]
    end
    
    subgraph "Core Scripts"
        BG["background.js<br/>(Service Worker/Background Page)"]
        CS["content_script.js<br/>(Injected into all pages)"]
        POPUP["popup.js<br/>(Extension Popup UI)"]
        OPTIONS["options.js<br/>(Settings Page)"]
    end
    
    subgraph "Specialized Injectors"
        VIDEO["video-subtitle/inject.js"]
        IMAGE["image/inject.js"]
        BRIDGE["browser-bridge/inject.js"]
        PDF["pdf/index.html"]
    end
    
    subgraph "Configuration & Resources"
        MANIFEST["manifest.json"]
        DEFAULT_CFG["default_config.json"]
        INJECT_CSS["styles/inject.css"]
        LOCALES["locales.json"]
    end
    
    CHROME --> MANIFEST
    FIREFOX --> MANIFEST
    MANIFEST --> BG
    MANIFEST --> CS
    MANIFEST --> POPUP
    MANIFEST --> OPTIONS
    
    BG -.->|orchestrates| CS
    CS -->|injects| VIDEO
    CS -->|injects| IMAGE
    CS -->|injects| BRIDGE
    CS -->|injects| PDF
    CS -->|applies| INJECT_CSS
    
    OPTIONS -->|reads| DEFAULT_CFG
    POPUP -->|reads| LOCALES
```

**Component File Locations:**
| Component | Chrome Path | Firefox Path | Key Differences |
|-----------|-------------|--------------|-----------------|
| Manifest | `dist/chrome/manifest.json` | `dist/firefox/manifest.json` | MV3 vs MV2 |
| Background | `dist/chrome/background.js` | `dist/firefox/background.js` | Service Worker vs Background Scripts |
| Content Script | `dist/chrome/content_script.js` | `dist/firefox/content_script.js` | Platform detection flags |
| Popup | `dist/chrome/popup.js` | `dist/firefox/popup.js` | UI differences |
| Options | `dist/chrome/options.js` | `dist/firefox/options.js` | Browser-specific settings |

Sources: [dist/chrome/manifest.json:1-171](), [dist/firefox/manifest.json:1-179](), High-level diagrams from prompt

### Translation Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant CS as "content_script.js"
    participant BG as "background.js"
    participant API as "Translation API<br/>(Google/DeepL/OpenAI/etc)"
    participant DOM as "Web Page DOM"
    
    User->>DOM: Loads page or triggers translation
    DOM->>CS: Page content available
    CS->>CS: Extract translatable content<br/>Segment paragraphs
    CS->>BG: Send translation request<br/>with text segments
    BG->>API: Forward to selected service
    API-->>BG: Return translations
    BG-->>CS: Send translated segments
    CS->>CS: Apply styles from inject.css<br/>Set imt-state attributes
    CS->>DOM: Insert translated elements<br/>into page structure
    DOM-->>User: Display dual-language content
```

Sources: [dist/chrome/content_script.js:1-50](), [dist/chrome/background.js:1-50](), content processing flow from prompt

## Core Extension Components

### Content Script (`content_script.js`)

The main script injected into all web pages with `"run_at": "document_start"` and `"all_frames": true`.

**Primary Responsibilities:**
- Detect page content type (regular web, PDF, video, e-book, image)
- Extract translatable text segments from DOM
- Send translation requests to `background.js` via message passing
- Inject translated content back into page DOM
- Apply styling via `styles/inject.css`
- Manage translation state attributes (`imt-state`, `imt-trans-position`)

**Specialized Content Handlers:**
The content script dynamically loads specialized injectors based on content type:
- `video-subtitle/inject.js` - Intercepts video subtitle APIs
- `image/inject.js` - Handles image OCR and translation
- `browser-bridge/inject.js` - WebView communication for mobile apps
- `pdf/index.html` - PDF viewer with translation overlay

Sources: [dist/chrome/manifest.json:35-47](), [dist/chrome/content_script.js:1-100](), Content Scripts section from Architecture page plan

### Background Script (`background.js`)

Central orchestrator running as:
- **Chrome**: Service Worker (Manifest V3)
- **Firefox**: Background Script (Manifest V2)

**Primary Responsibilities:**
- Route translation requests to appropriate service APIs
- Manage extension state and user preferences
- Handle browser action clicks and keyboard shortcuts
- Coordinate message passing between content scripts and UI components
- Fetch remote configuration from `config.immersivetranslate.com`
- Store settings in `browser.storage.sync`

**Key Permissions:**
```json
"permissions": [
  "storage",
  "activeTab",
  "contextMenus",
  "webRequest",
  "declarativeNetRequestWithHostAccess"
]
```

Sources: [dist/chrome/manifest.json:7-9](), [dist/firefox/manifest.json:7-11](), [dist/chrome/background.js:1-100](), Background Script section from Architecture page plan

### User Interface Components

**Popup (`popup.js` + `popup.html`)**
- Quick toggle for translation on/off
- Language pair selection
- Translation service switching
- Access to settings and user account

**Options Page (`options.js` + `options.html`)**
- Comprehensive settings interface
- Service configuration and API keys
- Custom translation rules
- Display mode preferences
- Advanced features configuration

**Context Menu**
Registered via `contextMenus` permission in background script:
- Translate selected text
- Toggle translation for current page
- Switch translation services

Sources: [dist/chrome/manifest.json:153-162](), [dist/chrome/popup.js:1-50](), [dist/chrome/options.js:1-50](), User Interface section from Architecture page plan

### Cross-Platform Bridge (`browser-bridge/inject.js`)

Enables extension functionality in WebView environments (iOS/Android apps):
- Implements `WebViewJavascriptBridge` protocol
- Uses `CustomEvent` messaging for native app communication
- Handles platform-specific API differences
- Provides consistent interface across environments

Sources: [dist/chrome/manifest.json:19](), Browser Bridge section from Architecture page plan

## Supported Content Types

Immersive Translate handles diverse content types through specialized processing pipelines:

| Content Type | Injector | Key Features | Access Level |
|--------------|----------|--------------|--------------|
| Web Pages | `content_script.js` | Dual-language display, paragraph segmentation | Free |
| PDF Documents | `pdf/index.html` | Layout preservation, overlay rendering | Pro |
| Video Subtitles | `video-subtitle/inject.js` | Real-time bilingual subtitles, 30+ platforms | Free/Pro |
| Images & Manga | `image/inject.js` | OCR via Tesseract, text overlay | Pro |
| EPUB E-books | Built-in viewer | Chapter-by-chapter translation | Free |
| Input Fields | `content_script.js` | Real-time translation as user types | Free |

**Translation Display Modes:**

Controlled via DOM attributes set by `content_script.js`:
- `imt-state="dual"` - Shows original + translation
- `imt-state="translation"` - Translation only
- `imt-state="original"` - Original only
- `imt-trans-position="before"` - Translation placement

Sources: [dist/chrome/manifest.json:10-31](), Translation Pipeline section from Architecture page plan

## Translation Service Architecture

The extension routes translation requests through `background.js` to 60+ translation providers:

```mermaid
graph LR
    subgraph "Content Sources"
        CS["content_script.js"]
        VS["video-subtitle/inject.js"]
        IMG["image/inject.js"]
    end
    
    subgraph "Background Orchestration"
        BG["background.js"]
        CFG["Service Configuration<br/>from default_config.json"]
    end
    
    subgraph "Free Services"
        BING["Bing Translator"]
        GOOGLE["Google Translate"]
        BABEL["BabelLite"]
    end
    
    subgraph "Pro Services"
        DEEPL["DeepL"]
        OPENAI["OpenAI GPT"]
        CLAUDE["Anthropic Claude"]
        GEMINI["Google Gemini"]
    end
    
    subgraph "Custom Endpoints"
        CUSTOM["User-configured APIs"]
        OLLAMA["Ollama Local Models"]
    end
    
    CS -->|"translation request"| BG
    VS -->|"subtitle translation"| BG
    IMG -->|"OCR + translation"| BG
    
    BG --> CFG
    CFG -->|"route based on<br/>service selection"| BING
    CFG --> GOOGLE
    CFG --> BABEL
    CFG --> DEEPL
    CFG --> OPENAI
    CFG --> CLAUDE
    CFG --> GEMINI
    CFG --> CUSTOM
    CFG --> OLLAMA
```

**Service Selection Logic:**
1. User configures default service in `options.js`
2. Settings stored in `browser.storage.sync`
3. `background.js` reads service configuration
4. Requests routed to appropriate API endpoint
5. Responses formatted and returned to content script

**API Configuration:**
Service endpoints and parameters defined in `default_config.json`:
- API URLs and authentication methods
- Rate limiting and retry logic
- Language-specific overrides
- Prompt templates for AI models

Sources: [dist/chrome/background.js:1-100](), Translation Services section from Architecture page plan

## Styling and Display System

The extension injects `styles/inject.css` into web pages to style translated content.

**DOM Attribute-Based Styling:**

`content_script.js` adds attributes to translated elements:
```html
<span imt-state="dual" imt-trans-position="after">
  <span class="notranslate">Original text</span>
  <span class="immersive-translate-target">Translated text</span>
</span>
```

**Translation Themes:**

CSS custom properties control visual appearance:
```css
--immersive-translate-theme-underline-borderColor
--immersive-translate-theme-highlight-backgroundColor
--immersive-translate-theme-marker-backgroundColor
--immersive-translate-theme-mask-backgroundColor
```

**Available Themes:**
- Underline - Subtle underline beneath translations
- Highlight - Background color highlight
- Marker - Marker-style highlighting
- Mask - Blurred until hover (for learning)
- Dashed Border - Dashed border around translations

Sources: [dist/chrome/manifest.json:13](), Styling System section from UI page plan

## Cross-Platform Distribution

The extension is built for three distribution channels from a unified codebase:

### Chrome (Manifest V3)

**Package:** `dist/chrome/`

**Key Characteristics:**
- Manifest version 3 with service worker
- `"background": { "service_worker": "background.js" }`
- Uses `declarativeNetRequest` for request modification
- Includes `offscreen` document for audio features
- Side panel support via `sidePanel` permission

**Platform Detection:**
```javascript
// Build constants in background.js
INSTALL_FROM: "chrome_zip"
```

### Firefox (Manifest V2)

**Package:** `dist/firefox/`

**Key Characteristics:**
- Manifest version 2 with background scripts
- `"background": { "scripts": ["background.js"] }`
- Uses `webRequestBlocking` for request modification
- Theme icons for light/dark mode
- Browser-specific settings ID: `{5efceaa7-f3a2-4e59-a54b-85319448e305}`

**Platform Detection:**
```javascript
// Build constants in background.js
INSTALL_FROM: "firefox_zip"
IMMERSIVE_TRANSLATE_FIREFOX: "1"
```

### Userscript

**Package:** `dist/userscript/immersive-translate.user.js`

**Key Characteristics:**
- Single-file distribution for Tampermonkey/Greasemonkey
- Implements browser extension APIs using GM_* functions
- `GM.xmlHttpRequest` for cross-origin requests
- `GM.getValue`/`GM.setValue` for storage
- Requires userscript manager to be installed

**Platform Detection:**
```javascript
// Build constants in userscript
INSTALL_FROM: "official_userscript"
IMMERSIVE_TRANSLATE_USERSCRIPT: "1"
```

**Compatibility Table:**

| Feature | Chrome | Firefox | Userscript |
|---------|--------|---------|------------|
| Web Translation | ✓ | ✓ | ✓ |
| PDF Translation | ✓ | ✓ | ✓ |
| Video Subtitles | ✓ | ✓ | ✓ |
| Side Panel | ✓ | ✗ | ✗ |
| Offscreen Audio | ✓ | ✗ | ✗ |
| Context Menu | ✓ | ✓ | ✓ |

Sources: [dist/chrome/manifest.json:1-171](), [dist/firefox/manifest.json:1-179](), [dist/userscript/immersive-translate.user.js:1-131](), Cross-Platform Distribution section from Architecture page plan

## Project Status

Immersive Translate is not currently an open-source software. The original open-source version of the project was archived on January 17, 2023. This documentation explains the extension's architecture and features but does not include access to the source code.

For information about contributing feedback or reporting issues, see [Contributing](#7).

Sources: README.md, README_english.md

---

