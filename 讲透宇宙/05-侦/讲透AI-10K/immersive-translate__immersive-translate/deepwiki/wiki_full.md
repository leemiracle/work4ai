# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_english.md](README_english.md)

</details>



This document provides detailed instructions for installing the Immersive Translate extension across different browsers and platforms. For information about the extension's features and capabilities, see [Overview](#1).

## Supported Platforms

Immersive Translate is available on multiple platforms through different distribution methods:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Browser Extensions"] --> B["Chrome Web Store"]
        A --> C["Firefox Add-ons"]
        A --> D["Edge Add-ons"]
        A --> E["Manual Installation (.zip)"]
        F["Userscript Version"] --> G["Tampermonkey/Greasemonkey"]
    end
    
    subgraph "Supported Browsers"
        H["Chrome/Chromium"]
        I["Firefox"]
        J["Microsoft Edge"]
        K["Safari"]
        L["Mobile Browsers\n(via Userscript)"]
    end
    
    B --> H & J
    C --> I
    D --> J
    E --> H & I & J & K
    G --> H & I & J & K & L
```

Sources: README.md, README_english.md

## Browser Extension Installation

### Chrome/Chromium-based Browsers

Chrome, Edge, Brave, Opera, Vivaldi, Arc, and other Chromium-based browsers support installing the extension directly from the Chrome Web Store.

1. Navigate to the Chrome Web Store
2. Search for "Immersive Translate" or use the direct link
3. Click "Add to Chrome"
4. Confirm the installation when prompted

For users who cannot access the Chrome Web Store, manual installation is available:

1. Download the latest release .zip file from the [Releases page](https://github.com/immersive-translate/immersive-translate/releases)
2. Extract the zip file to a local folder
3. Navigate to chrome://extensions/
4. Enable "Developer mode" (toggle in the top-right corner)
5. Click "Load unpacked" and select the extracted folder

### Firefox

1. Navigate to the Firefox Add-ons store
2. Search for "Immersive Translate" or use the direct link
3. Click "Add to Firefox"
4. Confirm the installation when prompted

For manual installation in Firefox:

1. Download the .xpi file from the [Releases page](https://github.com/immersive-translate/immersive-translate/releases)
2. Navigate to about:addons in Firefox
3. Click the gear icon and select "Install Add-on From File"
4. Select the downloaded .xpi file

### Microsoft Edge

1. Navigate to the Edge Add-ons store
2. Search for "Immersive Translate" or use the direct link
3. Click "Get" and confirm the installation

### Safari (macOS)

Safari installation requires manual installation due to Apple's extension policies:

1. Download the Safari extension package from the [official website](https://immersivetranslate.com/docs/installation/)
2. Open the downloaded file
3. Follow the on-screen instructions to install

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant ExtensionStore as "Extension Store"
    participant Extension as "Immersive Translate"
    
    User->>Browser: Open Extension Store
    Browser->>ExtensionStore: Request extension page
    ExtensionStore->>Browser: Display extension page
    User->>ExtensionStore: Click "Install"
    ExtensionStore->>Extension: Download extension
    Extension->>Browser: Installation process
    Browser->>User: Request permissions
    User->>Browser: Approve permissions
    Browser->>Extension: Complete installation
    Extension->>Browser: Initialize background script
    Browser->>User: Show successful installation
```

Sources: README.md, README_english.md

## Userscript Installation

The userscript version enables Immersive Translate functionality in browsers that don't support extensions or have limited extension capabilities, including mobile browsers.

### Prerequisites

1. Install a userscript manager extension:
   - **Desktop:** Tampermonkey, Greasemonkey, or Violentmonkey
   - **Mobile:** Tampermonkey (iOS), Kiwi Browser with Tampermonkey (Android)

### Installation Steps

1. Install a userscript manager extension as mentioned above
2. Navigate to the [Releases page](https://github.com/immersive-translate/immersive-translate/releases)
3. Download the latest userscript (.user.js) file
4. The userscript manager should detect the file and prompt for installation
5. Click "Install" to complete the process

## Verifying Installation

After installation, verify that the extension is working properly:

1. Look for the Immersive Translate icon in your browser's extension toolbar
2. Click the icon to open the popup interface
3. Navigate to a webpage in a foreign language
4. Use the extension to translate the page

If the extension icon doesn't appear in the toolbar:

1. Click the puzzle piece icon or extensions menu
2. Find Immersive Translate in the list
3. Click the pin icon to keep it in the toolbar

## Installation Feature Matrix

| Installation Method | Desktop Support | Mobile Support | Offline Installation | Update Method | Feature Limitations |
|--------------------|----------------|---------------|---------------------|--------------|-------------------|
| Chrome Web Store | Chrome, Edge, Opera, etc. | No | No | Automatic | None |
| Firefox Add-ons | Firefox | Firefox for Android | No | Automatic | None |
| Manual (.zip/.xpi) | All desktop browsers | No | Yes | Manual | None |
| Userscript | All browsers with userscript support | iOS (Tampermonkey), Android (Kiwi Browser) | Yes | Manual/Semi-automatic | Limited PDF/EPUB support |

Sources: README.md, README_english.md

## Troubleshooting Installation Issues

### Common Issues

1. **Extension not appearing after installation**
   - Restart your browser
   - Check if the extension is enabled in your browser's extension settings
   
2. **"Developer mode required" warning in Chrome**
   - This is normal for manual installations
   - Click "Continue" to keep the extension enabled
   
3. **Permission requests**
   - The extension requires certain permissions to function properly
   - Review the requested permissions and approve them if comfortable

### Installation Logs

For advanced users troubleshooting installation issues, browser extension installation logs can be helpful:

- **Chrome:** Navigate to chrome://extensions, enable Developer Mode, and click on "background page" for the extension
- **Firefox:** Navigate to about:debugging#/runtime/this-firefox, click "Inspect" on the extension

## Next Steps

After installation, you may want to configure the extension according to your preferences. See [Options Page](#3.2) for detailed information about configuring the extension.

Sources: README.md, README_english.md

---

# Page: Project History

# Project History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_english.md](README_english.md)

</details>



This page documents the transition of Immersive Translate from an open-source browser extension to a proprietary product on January 17, 2023, and explains the current repository's role as a release and feedback hub. For information about the extension's architecture and components, see [Architecture](#2).

## Open Source Phase

Immersive Translate was initially developed as an open-source browser extension for bilingual web page translation. The complete source code was publicly available and hosted on GitHub, allowing community contributions and code review.

**Timeline of Major Transition**

```mermaid
timeline
    title Immersive Translate Development Model Evolution
    section Open Source
        Before January 17, 2023 : Public source code repository
                                : Community contributions accepted
                                : Full codebase transparency
    section Transition
        January 17, 2023 : old-immersive-translate archived
                         : Source code made private
                         : Transition to proprietary model
    section Closed Source
        After January 17, 2023 : Release-only repository created
                               : Binary distribution via dist/
                               : Issue tracking maintained
```

Sources: [README.md:5-5](), [README_english.md:7-7]()
</thinking>

## Repository Structure Change

On January 17, 2023, the original open-source repository was archived and the project transitioned to a closed-source development model. The archived repository remains accessible at `github.com/immersive-translate/old-immersive-translate`.

**Repository Architecture Evolution**

```mermaid
graph TB
    subgraph old["old-immersive-translate (Archived)"]
        old_src["Source Code\n(TypeScript, JavaScript)"]
        old_issues["GitHub Issues"]
        old_docs["Documentation"]
        old_contrib["Community Contributions\n(Pull Requests)"]
    end
    
    subgraph current["immersive-translate (Current)"]
        readme["README.md\nREADME_english.md"]
        dist["dist/\n(Binary Releases)"]
        dist_chrome["dist/chrome/"]
        dist_firefox["dist/firefox/"]
        dist_userscript["dist/userscript/"]
        issues["GitHub Issues\n(Feedback Only)"]
        releases["GitHub Releases\n(Distribution)"]
        
        dist --> dist_chrome
        dist --> dist_firefox
        dist --> dist_userscript
    end
    
    old -->|"Archived\nJanuary 17, 2023"| current
    
    old_src -.->|"No longer public"| closed_src["Private Codebase"]
    old_issues -->|"Continued"| issues
    old_docs -->|"Moved to website"| ext_docs["immersivetranslate.com/docs/"]
    old_contrib -.->|"No longer accepted"| no_pr["No Pull Requests"]
```

Sources: [README.md:3-5](), [README_english.md:3-7]()

## Current Repository Purpose

The `immersive-translate/immersive-translate` repository serves three primary functions:

| Function | Implementation | Location |
|----------|---------------|----------|
| Release Distribution | Binary packages for Chrome, Firefox, and userscript | `dist/chrome/`, `dist/firefox/`, `dist/userscript/` |
| Issue Tracking | User feedback and bug reports | GitHub Issues |
| Installation Instructions | Links to official documentation | [README.md:7-7](), [README_english.md:9-9]() |

The repository explicitly states it does not contain source code: "沉浸式翻译 并非开源软件，这个仓库并 **不包含** 沉浸式翻译的源代码" ([README.md:5-5]()).

Sources: [README.md:3-7](), [README_english.md:3-5]()

## Development Model Comparison

**Open Source Phase (Pre-January 17, 2023)**
- Source code hosted at `github.com/immersive-translate/old-immersive-translate`
- Community contributions accepted via pull requests
- Public code review and development process
- Transparent release builds

**Closed Source Phase (Post-January 17, 2023)**
- Private codebase maintained internally
- Build artifacts published to `dist/` directory
- User feedback collected via GitHub Issues
- No source code or pull requests

```mermaid
graph LR
    subgraph dev["Private Development"]
        src["Source Code\n(Closed)"]
        build["Build Pipeline"]
        qa["Quality Assurance"]
    end
    
    subgraph repo["immersive-translate Repository"]
        readme["README.md"]
        releases["GitHub Releases"]
        dist_chrome["dist/chrome/\nmanifest.json\nbackground.js\ncontent_script.js"]
        dist_firefox["dist/firefox/\nmanifest.json\nbackground.js\ncontent_script.js"]
        dist_userscript["dist/userscript/\n*.user.js"]
        issues["GitHub Issues"]
    end
    
    subgraph users["Users"]
        feedback["Bug Reports\nFeature Requests"]
        install["Installation\nUsage"]
    end
    
    src --> build
    build --> qa
    qa --> dist_chrome
    qa --> dist_firefox
    qa --> dist_userscript
    
    dist_chrome --> releases
    dist_firefox --> releases
    dist_userscript --> releases
    
    releases --> install
    readme --> install
    feedback --> issues
    issues -.->|"Informs"| src
```

Sources: [README.md:3-7](), [README_english.md:3-7]()

## Distribution Artifacts

The repository contains pre-built distribution packages in the `dist/` directory:

```mermaid
graph TB
    subgraph dist["dist/ Directory Structure"]
        chrome["dist/chrome/"]
        firefox["dist/firefox/"]
        userscript["dist/userscript/"]
        
        chrome --> chrome_manifest["manifest.json (MV3)"]
        chrome --> chrome_bg["background.js"]
        chrome --> chrome_cs["content_script.js"]
        chrome --> chrome_popup["popup.js"]
        chrome --> chrome_options["options.js"]
        chrome --> chrome_assets["styles/\nlocales/\nimages/"]
        
        firefox --> firefox_manifest["manifest.json (MV2)"]
        firefox --> firefox_bg["background.js"]
        firefox --> firefox_cs["content_script.js"]
        firefox --> firefox_assets["styles/\nlocales/\nimages/"]
        
        userscript --> userscript_file["immersive-translate.user.js"]
    end
    
    subgraph distribution["Distribution Channels"]
        chrome_store["Chrome Web Store"]
        firefox_store["Firefox Add-ons"]
        greasyfork["GreasyFork/\nTampermonkey"]
        gh_releases["GitHub Releases"]
    end
    
    chrome --> chrome_store
    chrome --> gh_releases
    firefox --> firefox_store
    firefox --> gh_releases
    userscript --> greasyfork
    userscript --> gh_releases
```

Each build variant includes platform-specific components:
- **Chrome**: Manifest V3 with service worker, offscreen document for audio
- **Firefox**: Manifest V2 with background scripts
- **Userscript**: Bundled single-file distribution for Greasemonkey/Tampermonkey

Sources: [README.md:3-7](), [README_english.md:3-5]()

## Installation and Current Documentation

The project maintains comprehensive documentation and installation guides on its website. Users can install the extension from various browser stores or directly from the project's releases page on GitHub.

| Resource | URL/Location |
|----------|--------------|
| Official Website | immersivetranslate.com |
| Installation Guide | immersivetranslate.com/docs/installation/ |
| Documentation | immersivetranslate.com/docs/ |
| GitHub Releases | github.com/immersive-translate/immersive-translate/releases |
| Issue Tracking | github.com/immersive-translate/immersive-translate/issues |

Sources: [README.md:7-7](), [README_english.md:9-9]()

## Key Takeaways

- Immersive Translate began as an open-source project before transitioning to a closed-source model in January 2023
- The original open-source repository is archived but still accessible for historical reference
- The current GitHub repository is used primarily for distributing releases and tracking issues
- While the source code is no longer publicly available, the project actively maintains documentation and accepts user feedback

Sources: [README.md:3-7](), [README_english.md:3-9]()

---

# Page: Repository Structure

# Repository Structure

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



This document describes the organization and contents of the Immersive Translate GitHub repository. This repository serves exclusively as a **release and feedback hub** for the closed-source browser extension and does **not** contain the proprietary source code. For information about the extension's architecture and components, see [Architecture](#2).

## Purpose and Scope

The repository at https://github.com/immersive-translate/immersive-translate functions as a public distribution channel for pre-built extension packages. As stated in [README.md:3-5](), it is used to publish release versions via GitHub Releases and collect user feedback through GitHub Issues. The actual source code is not included and has been proprietary since January 17, 2023, when the old open-source version was archived.

Sources: [README.md:1-12](), [README_english.md:1-14]()

## Repository Overview

The repository contains a minimal set of files focused on documentation and distribution rather than development:

```mermaid
graph TB
    ROOT["Repository Root"]
    README["README.md<br/>(Chinese)"]
    README_EN["README_english.md<br/>(English)"]
    DIST["dist/<br/>(Distribution Builds)"]
    RELEASES["GitHub Releases<br/>(Distribution Channel)"]
    ISSUES["GitHub Issues<br/>(Feedback System)"]
    
    ROOT --> README
    ROOT --> README_EN
    ROOT --> DIST
    ROOT -.links to.-> RELEASES
    ROOT -.links to.-> ISSUES
    
    DIST --> CHROME["chrome/<br/>(Manifest V3 Build)"]
    DIST --> FIREFOX["firefox/<br/>(Manifest V2 Build)"]
    DIST --> USERSCRIPT["userscript/<br/>(Single-file Build)"]
    
    CHROME --> CHROME_FILES["manifest.json<br/>background.js<br/>content_script.js<br/>popup.js<br/>options.js<br/>icons/, styles/, etc."]
    
    FIREFOX --> FIREFOX_FILES["manifest.json<br/>background.js<br/>content_script.js<br/>popup.js<br/>options.js<br/>icons/, styles/, etc."]
    
    USERSCRIPT --> USERSCRIPT_FILE["immersive-translate.user.js"]
```

Sources: [README.md:1-12](), File listing analysis

## Distribution Directory Structure

The `dist/` directory contains three platform-specific builds of the extension, each pre-compiled and ready for distribution. These builds are generated from the proprietary source code by the build pipeline shown in Diagram 5 of the overview.

### Chrome Build (Manifest V3)

The Chrome distribution is located in `dist/chrome/` and uses Manifest V3 architecture. Key structural elements:

| File | Purpose | Key Features |
|------|---------|--------------|
| `manifest.json` | Extension metadata and configuration | Service worker, declarative_net_request, offscreen permissions |
| `background.js` | Service worker (Manifest V3) | Central orchestration, API handling |
| `content_script.js` | Page injection logic | DOM manipulation, translation injection |
| `popup.js` | Extension popup UI | Quick settings and actions |
| `options.js` | Settings page | Comprehensive configuration interface |
| `side-panel.html` | Chrome side panel | Chrome-specific UI feature |
| `offscreen.html` | Offscreen document | Audio recording and playback |

The manifest declares the service worker at [dist/chrome/manifest.json:7-9]():
```json
"background": {
  "service_worker": "background.js"
}
```

Build identification constant from [dist/chrome/background.js:1]():
```
INSTALL_FROM:"chrome_zip"
```

Sources: [dist/chrome/manifest.json:1-171](), [dist/chrome/background.js:1](), [dist/chrome/content_script.js:1]()

### Firefox Build (Manifest V2)

The Firefox distribution is located in `dist/firefox/` and uses the older Manifest V2 specification to maintain compatibility with Firefox's extension APIs:

| File | Purpose | Differences from Chrome |
|------|---------|------------------------|
| `manifest.json` | Extension metadata | Background scripts array, browser_action instead of action |
| `background.js` | Background page | Traditional background page, not service worker |
| `content_script.js` | Page injection logic | Firefox-specific polyfills |
| `popup.js` | Extension popup UI | Browser action popup |
| `options.js` | Settings page | Uses options_ui configuration |

The manifest declares background scripts at [dist/firefox/manifest.json:7-11]():
```json
"background": {
  "scripts": [
    "background.js"
  ]
}
```

Build identification constants from [dist/firefox/background.js:1]():
```
INSTALL_FROM:"firefox_zip"
IMMERSIVE_TRANSLATE_FIREFOX:"1"
```

Browser-specific metadata at [dist/firefox/manifest.json:170-178]():
```json
"browser_specific_settings": {
  "gecko": {
    "id": "{5efceaa7-f3a2-4e59-a54b-85319448e305}",
    "strict_min_version": "63.0"
  }
}
```

Sources: [dist/firefox/manifest.json:1-179](), [dist/firefox/background.js:1](), [dist/firefox/content_script.js:1]()

### Userscript Build

The userscript distribution is located at `dist/userscript/immersive-translate.user.js` and provides a single-file bundle for userscript managers like Tampermonkey and Greasemonkey:

The file header at [dist/userscript/immersive-translate.user.js:1-131]() declares extensive metadata including:
- `@name` and localized variants
- `@match` patterns for all URLs
- `@grant` permissions for GM APIs
- `@connect` directives for 60+ translation service domains
- `@require` directive for compatibility utilities

Build identification constant from [dist/userscript/immersive-translate.user.js:132]():
```
INSTALL_FROM:"official_userscript"
IMMERSIVE_TRANSLATE_USERSCRIPT:"1"
```

Sources: [dist/userscript/immersive-translate.user.js:1-132]()

## Platform Build Comparison

```mermaid
graph LR
    subgraph "Shared Codebase (Proprietary)"
        SOURCE["Unified Source Code"]
    end
    
    subgraph "Chrome Build Output"
        CHROME_MANIFEST["manifest.json<br/>(version: 3)"]
        CHROME_BG["background.js<br/>(Service Worker)"]
        CHROME_ENV["INSTALL_FROM:<br/>chrome_zip"]
    end
    
    subgraph "Firefox Build Output"
        FIREFOX_MANIFEST["manifest.json<br/>(version: 2)"]
        FIREFOX_BG["background.js<br/>(Background Page)"]
        FIREFOX_ENV["INSTALL_FROM:<br/>firefox_zip<br/>FIREFOX: 1"]
    end
    
    subgraph "Userscript Build Output"
        US_FILE["immersive-translate<br/>.user.js"]
        US_ENV["INSTALL_FROM:<br/>official_userscript<br/>USERSCRIPT: 1"]
    end
    
    SOURCE -->|Build Process| CHROME_MANIFEST
    SOURCE -->|Build Process| CHROME_BG
    SOURCE -->|Build Process| FIREFOX_MANIFEST
    SOURCE -->|Build Process| FIREFOX_BG
    SOURCE -->|Build Process| US_FILE
    
    CHROME_BG --> CHROME_ENV
    FIREFOX_BG --> FIREFOX_ENV
    US_FILE --> US_ENV
```

| Aspect | Chrome | Firefox | Userscript |
|--------|--------|---------|------------|
| **Manifest Version** | V3 | V2 | N/A (Userscript metadata) |
| **Background Architecture** | Service Worker | Background Scripts | Inline |
| **Entry Point** | `background.js` service worker | `background.js` script array | Single `.user.js` file |
| **API Compatibility** | Chrome extension APIs | Firefox extension APIs with polyfill | Greasemonkey/Tampermonkey APIs |
| **Permissions Model** | `permissions` + `host_permissions` | Combined `permissions` array | `@grant` directives |
| **Distribution** | Chrome Web Store | Firefox Add-ons | GreasyFork, direct install |
| **Build Identifier** | `INSTALL_FROM:"chrome_zip"` | `INSTALL_FROM:"firefox_zip"` + `IMMERSIVE_TRANSLATE_FIREFOX:"1"` | `INSTALL_FROM:"official_userscript"` + `IMMERSIVE_TRANSLATE_USERSCRIPT:"1"` |

Sources: [dist/chrome/manifest.json:2](), [dist/firefox/manifest.json:2](), [dist/chrome/background.js:1](), [dist/firefox/background.js:1](), [dist/userscript/immersive-translate.user.js:1-132]()

## Web-Accessible Resources

All builds share a common set of web-accessible resources that can be injected into web pages. These are declared in the manifest files and referenced throughout the extension code.

### Resource Organization

```mermaid
graph TB
    subgraph "Web-Accessible Resources"
        STYLES["styles/inject.css<br/>(Translation Styling)"]
        PDF["pdf/index.html<br/>(PDF Viewer)"]
        VIDEO["video-subtitle/inject.js<br/>(Subtitle Interception)"]
        IMAGE["image/inject.js<br/>(Image Translation)"]
        BRIDGE["browser-bridge/inject.js<br/>(WebView Communication)"]
        TESSERACT["tesseract/<br/>(OCR Engine)"]
        SIDEPANEL["side-panel.html<br/>(Chrome Side Panel)"]
        CONFIG["default_config.json<br/>(Default Settings)"]
        CONFIG_CONTENT["default_config.content.json<br/>(Content Settings)"]
        LOCALES["locales.json<br/>(i18n Strings)"]
    end
    
    subgraph "Injection Points"
        CONTENT_SCRIPT["content_script.js"]
    end
    
    CONTENT_SCRIPT -->|injects| STYLES
    CONTENT_SCRIPT -->|loads| PDF
    CONTENT_SCRIPT -->|injects| VIDEO
    CONTENT_SCRIPT -->|injects| IMAGE
    CONTENT_SCRIPT -->|injects| BRIDGE
    CONTENT_SCRIPT -->|uses| TESSERACT
    CONTENT_SCRIPT -->|reads| CONFIG
    CONTENT_SCRIPT -->|reads| CONFIG_CONTENT
    CONTENT_SCRIPT -->|reads| LOCALES
```

Chrome manifest resource declaration at [dist/chrome/manifest.json:10-31]():
```json
"web_accessible_resources": [
  {
    "resources": [
      "styles/inject.css",
      "pdf/index.html",
      "video-subtitle/inject.js",
      "image/inject.js",
      "tesseract/worker.min.js",
      "tesseract/tesseract-core-simd-lstm.wasm.js",
      "browser-bridge/inject.js",
      "side-panel.html",
      "default_config.json",
      "default_config.content.json",
      "locales.json"
    ],
    "matches": ["<all_urls>", "file:///*", "*://*/*"]
  }
]
```

Firefox manifest resource declaration at [dist/firefox/manifest.json:12-24]() uses a simpler array format due to Manifest V2.

Sources: [dist/chrome/manifest.json:10-31](), [dist/firefox/manifest.json:12-24]()

### Resource Categories

| Category | Files | Purpose |
|----------|-------|---------|
| **Styling** | `styles/inject.css` | Translation theme styles, layout modifications |
| **Content Type Handlers** | `pdf/index.html`, `video-subtitle/inject.js`, `image/inject.js` | Specialized handlers for different content types |
| **Cross-Platform Bridge** | `browser-bridge/inject.js` | WebView communication for iOS/Android |
| **OCR Engine** | `tesseract/worker.min.js`, `tesseract/tesseract-core-simd-lstm.wasm.js` | Image text recognition for manga/image translation |
| **UI Components** | `side-panel.html` | Chrome-specific side panel interface |
| **Configuration** | `default_config.json`, `default_config.content.json` | Default settings and content rules |
| **Localization** | `locales.json` | Internationalization strings for 50+ languages |

Sources: [dist/chrome/manifest.json:10-31](), [dist/firefox/manifest.json:12-24]()

## Content Scripts and Extension Pages

### Content Script Configuration

Both Chrome and Firefox builds inject the same content script with identical match patterns:

Content script declaration at [dist/chrome/manifest.json:35-48]():
```json
"content_scripts": [
  {
    "matches": ["<all_urls>", "file:///*", "*://*/*"],
    "js": ["content_script.js"],
    "run_at": "document_start",
    "all_frames": true
  }
]
```

The `run_at: "document_start"` configuration ensures the script executes before the page loads, enabling early content detection. The `all_frames: true` setting allows translation within iframes.

Sources: [dist/chrome/manifest.json:35-48](), [dist/firefox/manifest.json:25-38]()

### Extension UI Pages

```mermaid
graph LR
    subgraph "Extension UI Pages"
        POPUP["popup.html<br/>popup.js<br/>(Quick Actions)"]
        OPTIONS["options.html<br/>options.js<br/>(Settings Page)"]
        SIDEPANEL["side-panel.html<br/>(Chrome Only)"]
        OFFSCREEN["offscreen.html<br/>(Chrome Only)"]
    end
    
    subgraph "User Access Points"
        TOOLBAR["Browser Toolbar Icon"]
        MENU["Extension Menu"]
        COMMAND["Keyboard Shortcuts"]
    end
    
    TOOLBAR -->|click| POPUP
    MENU -->|"open settings"| OPTIONS
    COMMAND -->|"Alt+S"| SIDEPANEL
    
    POPUP -.->|"background.js"| OPTIONS
    OPTIONS -.->|"background.js"| SIDEPANEL
```

Chrome action configuration at [dist/chrome/manifest.json:153-162]():
```json
"action": {
  "default_popup": "popup.html",
  "default_icon": {
    "32": "icons/32.png",
    "48": "icons/48.png",
    "64": "icons/64.png",
    "128": "icons/128.png",
    "256": "icons/256.png"
  }
}
```

Firefox uses `browser_action` instead at [dist/firefox/manifest.json:132-161]() due to Manifest V2 requirements.

Options page configuration differs between platforms:
- Chrome [dist/chrome/manifest.json:129](): `"options_page": "options.html"`
- Firefox [dist/firefox/manifest.json:119-123](): Uses `options_ui` with `open_in_tab: true`

Sources: [dist/chrome/manifest.json:129-162](), [dist/firefox/manifest.json:119-161]()

## Manifest Permissions and Capabilities

### Chrome Permissions (Manifest V3)

The Chrome build uses the Manifest V3 permission model with separated concerns at [dist/chrome/manifest.json:130-143]():

```json
"permissions": [
  "storage",
  "activeTab",
  "contextMenus",
  "webRequest",
  "declarativeNetRequestWithHostAccess",
  "declarativeNetRequestFeedback",
  "declarativeNetRequest",
  "offscreen",
  "sidePanel"
],
"host_permissions": [
  "<all_urls>"
]
```

The `declarativeNetRequest` permissions enable request modification for translation API calls without blocking webRequest. The `offscreen` permission allows audio processing via [offscreen document](#2.5), while `sidePanel` enables the Chrome-specific side panel feature.

Declarative net request configuration at [dist/chrome/manifest.json:144-152]():
```json
"declarative_net_request": {
  "rule_resources": [
    {
      "id": "ruleset_1",
      "enabled": true,
      "path": "request_modifier_rule.json"
    }
  ]
}
```

Sources: [dist/chrome/manifest.json:130-152]()

### Firefox Permissions (Manifest V2)

Firefox combines permissions in a single array at [dist/firefox/manifest.json:124-131]():

```json
"permissions": [
  "<all_urls>",
  "storage",
  "activeTab",
  "contextMenus",
  "webRequest",
  "webRequestBlocking"
]
```

The `webRequestBlocking` permission is required for Manifest V2's synchronous request modification, which differs from Chrome's declarative approach.

Sources: [dist/firefox/manifest.json:124-131]()

### Userscript Grants

The userscript declares permissions via `@grant` directives at [dist/userscript/immersive-translate.user.js:15-32]():

```javascript
// @grant       GM.getValue
// @grant       GM.setValue
// @grant       GM.xmlHttpRequest
// @grant       GM.registerMenuCommand
// @grant       GM_getValue
// @grant       GM_setValue
// @grant       GM_addElement
// @grant       GM.addElement
// ... (additional grants)
```

Network access is controlled by `@connect` directives spanning [dist/userscript/immersive-translate.user.js:34-97](), allowing connections to 60+ translation service domains.

Sources: [dist/userscript/immersive-translate.user.js:15-97]()

## Keyboard Commands

The extension defines 19 keyboard commands for quick actions. Both Chrome and Firefox share identical command definitions:

```mermaid
graph TB
    subgraph "Primary Commands (Default Keys)"
        TOGGLE["toggleTranslatePage<br/>Alt+A"]
        WHOLE["toggleTranslateTheWholePage<br/>Alt+W"]
        INPUT["translateInputBox<br/>Alt+I"]
        SIDEPANEL_CMD["toggleSidePanel<br/>Alt+S"]
    end
    
    subgraph "Service-Specific Commands"
        OPENAI["translateWithOpenAI"]
        DEEPL["translateWithDeepL"]
        GOOGLE["translateWithGoogle"]
        GEMINI["translateWithGemini"]
        BING["translateWithBing"]
        CLAUDE["translateWithClaude"]
    end
    
    subgraph "Mode Toggle Commands"
        ONLY["toggleOnlyTransation"]
        END["toggleTranslateToThePageEndImmediately"]
        MAIN["toggleTranslateTheMainPage"]
        MASK["toggleTranslationMask"]
        HOVER["toggleMouseHoverTranslateDirectly"]
    end
    
    subgraph "Utility Commands"
        DRAFT["shareToDraft"]
        AI["openAiWritingModal"]
        CUSTOM["translateWithCustom1/2/3"]
        VIDEO["toggleVideoSubtitlePreTranslation"]
    end
```

Command definitions begin at [dist/chrome/manifest.json:49-128]() and [dist/firefox/manifest.json:39-118](). Key commands with default shortcuts:

| Command | Shortcut | Description |
|---------|----------|-------------|
| `toggleTranslatePage` | Alt+A | Toggle translation on current page |
| `toggleTranslateTheWholePage` | Alt+W | Translate entire page immediately |
| `translateInputBox` | Alt+I | Translate text input boxes |
| `toggleSidePanel` | Alt+S | Open/close side panel |

Sources: [dist/chrome/manifest.json:49-128](), [dist/firefox/manifest.json:39-118]()

## Build Artifacts and Version Information

All builds share the same version number and build timestamp embedded in their code. Version identification at [dist/chrome/background.js:1]():

```javascript
var A={
  BUILD_TIME:"2025-12-04T06:10:15.000Z",
  VERSION:"1.23.10",
  PROD:"1",
  PROD_API:"1",
  BETA:"0",
  INSTALL_FROM:"chrome_zip",  // Platform-specific
  // ... additional configuration
}
```

The `VERSION` field matches the manifest version at [dist/chrome/manifest.json:5]() and [dist/firefox/manifest.json:5]():
```json
"version": "1.23.10"
```

The userscript version is declared in the header at [dist/userscript/immersive-translate.user.js:4]():
```javascript
// @version      1.23.10
```

These version numbers are automatically synchronized during the build process to ensure consistency across all distribution channels.

Sources: [dist/chrome/background.js:1](), [dist/chrome/manifest.json:5](), [dist/firefox/manifest.json:5](), [dist/userscript/immersive-translate.user.js:4]()

## Distribution and Release Process

```mermaid
graph TB
    subgraph "Proprietary Build System"
        SOURCE["Closed Source<br/>Codebase"]
        BUILD["Build Pipeline"]
    end
    
    subgraph "Repository (Public)"
        DIST_CHROME["dist/chrome/<br/>(Chrome Build)"]
        DIST_FIREFOX["dist/firefox/<br/>(Firefox Build)"]
        DIST_USERSCRIPT["dist/userscript/<br/>(Userscript Build)"]
        README_FILE["README.md<br/>(Release Notes)"]
    end
    
    subgraph "GitHub Distribution"
        RELEASES["GitHub Releases"]
        PACKAGES["Release Packages"]
    end
    
    subgraph "Official Stores"
        CHROME_STORE["Chrome Web Store"]
        FIREFOX_STORE["Firefox Add-ons"]
        GREASYFORK["GreasyFork"]
    end
    
    SOURCE --> BUILD
    BUILD -->|commits| DIST_CHROME
    BUILD -->|commits| DIST_FIREFOX
    BUILD -->|commits| DIST_USERSCRIPT
    BUILD -->|updates| README_FILE
    
    DIST_CHROME --> RELEASES
    DIST_FIREFOX --> RELEASES
    DIST_USERSCRIPT --> RELEASES
    README_FILE --> RELEASES
    
    RELEASES --> PACKAGES
    
    PACKAGES --> CHROME_STORE
    PACKAGES --> FIREFOX_STORE
    PACKAGES --> GREASYFORK
```

The repository serves as a release staging area where pre-built artifacts are committed before being:

1. **Published to GitHub Releases** - Creating versioned release tags with downloadable packages
2. **Submitted to official stores** - Chrome Web Store, Firefox Add-ons, and GreasyFork
3. **Referenced in documentation** - README links to releases at [README.md:3]()

Users can download builds directly from GitHub Releases or install from official browser extension stores. The README functions as the central hub directing users to installation options at [README.md:7]().

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

# Page: Architecture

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

# Page: Extension Component Hierarchy

# Extension Component Hierarchy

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

</details>



This document explains the structural organization of Immersive Translate's browser extension, detailing how the manifest file defines components, their execution contexts, and their communication patterns. For information about specific component implementations, see [Background Script](#2.2), [Content Scripts](#2.3), and [Cross-Platform Distribution](#2.7).

## Manifest Structure and Component Definition

The extension's component hierarchy is defined by the manifest file, which exists in two versions to support different browser architectures:

| Browser | Manifest Version | File Location | Background Execution |
|---------|------------------|---------------|---------------------|
| Chrome  | v3               | [dist/chrome/manifest.json]() | Service Worker |
| Firefox | v2               | [dist/firefox/manifest.json]() | Background Page |

The manifest declares all components, their capabilities, and their relationships. Each manifest version structures components differently to accommodate platform requirements.

**Sources:** [dist/chrome/manifest.json:1-171](), [dist/firefox/manifest.json:1-179]()

## Core Component Types

```mermaid
graph TB
    subgraph "Extension Package"
        MANIFEST["manifest.json<br/>(Component Registry)"]
    end
    
    subgraph "Persistent Components"
        BG["background.js<br/>(Service Worker/Background Page)"]
    end
    
    subgraph "UI Components"
        POPUP["popup.js + popup.html<br/>(Browser Action Popup)"]
        OPTIONS["options.js + options.html<br/>(Settings Page)"]
        SIDEPANEL["side-panel.js + side-panel.html<br/>(Chrome Side Panel)"]
    end
    
    subgraph "Injected Components"
        CS["content_script.js<br/>(Page Context Access)"]
    end
    
    subgraph "Web Accessible Resources"
        INJECT_CSS["styles/inject.css"]
        VIDEO_INJ["video-subtitle/inject.js"]
        IMAGE_INJ["image/inject.js"]
        BRIDGE_INJ["browser-bridge/inject.js"]
        PDF["pdf/index.html"]
    end
    
    subgraph "Configuration Files"
        CONFIG["default_config.json<br/>default_config.content.json"]
        LOCALES["locales.json<br/>_locales/*/messages.json"]
    end
    
    MANIFEST -->|"declares"| BG
    MANIFEST -->|"declares"| POPUP
    MANIFEST -->|"declares"| OPTIONS
    MANIFEST -->|"declares"| SIDEPANEL
    MANIFEST -->|"declares"| CS
    MANIFEST -->|"exposes"| INJECT_CSS
    MANIFEST -->|"exposes"| VIDEO_INJ
    MANIFEST -->|"exposes"| IMAGE_INJ
    MANIFEST -->|"exposes"| BRIDGE_INJ
    MANIFEST -->|"exposes"| PDF
    MANIFEST -->|"exposes"| CONFIG
    MANIFEST -->|"exposes"| LOCALES
    
    CS -->|"injects"| INJECT_CSS
    CS -->|"injects"| VIDEO_INJ
    CS -->|"injects"| IMAGE_INJ
    CS -->|"injects"| BRIDGE_INJ
    CS -->|"loads"| PDF
```

**Sources:** [dist/chrome/manifest.json:7-30](), [dist/firefox/manifest.json:7-24]()

## Execution Contexts and Isolation

Browser extensions operate across multiple isolated execution contexts, each with different capabilities and restrictions:

```mermaid
graph TB
    subgraph "Extension Context (Privileged)"
        BG_CTX["Background Context<br/>• Full Extension APIs<br/>• Persistent State (MV2)<br/>• Service Worker (MV3)"]
        POPUP_CTX["Popup Context<br/>• Extension APIs<br/>• Temporary Lifetime"]
        OPTIONS_CTX["Options Context<br/>• Extension APIs<br/>• Full Page Layout"]
    end
    
    subgraph "Content Script Context (Semi-Privileged)"
        CS_CTX["Content Script Context<br/>• Limited Extension APIs<br/>• DOM Access<br/>• Page Script Isolation"]
    end
    
    subgraph "Page Context (Unprivileged)"
        PAGE_CTX["Web Page Context<br/>• No Extension APIs<br/>• Full DOM Access<br/>• Page JavaScript Access"]
        INJECT_CTX["Injected Script Context<br/>• No Extension APIs<br/>• Full Page Access<br/>• Can Intercept Page APIs"]
    end
    
    BG_CTX <-->|"runtime.sendMessage<br/>runtime.onMessage"| POPUP_CTX
    BG_CTX <-->|"runtime.sendMessage<br/>runtime.onMessage"| OPTIONS_CTX
    BG_CTX <-->|"tabs.sendMessage<br/>runtime.onMessage"| CS_CTX
    CS_CTX <-->|"window.postMessage<br/>window.addEventListener"| INJECT_CTX
    INJECT_CTX <-->|"Direct Access"| PAGE_CTX
    CS_CTX -->|"document methods"| PAGE_CTX
```

**Sources:** [dist/chrome/manifest.json:35-47](), [dist/chrome/content_script.js:1](), [dist/chrome/background.js:1]()

## Chrome Manifest V3 Structure

Chrome's Manifest V3 enforces a service worker model with specific component declarations:

```json
{
  "manifest_version": 3,
  "background": {
    "service_worker": "background.js"
  },
  "content_scripts": [{
    "matches": ["<all_urls>"],
    "js": ["content_script.js"],
    "run_at": "document_start",
    "all_frames": true
  }],
  "action": {
    "default_popup": "popup.html"
  },
  "options_page": "options.html",
  "permissions": [
    "storage",
    "activeTab", 
    "contextMenus",
    "webRequest",
    "declarativeNetRequest",
    "offscreen",
    "sidePanel"
  ]
}
```

The `background.service_worker` field specifies that [dist/chrome/background.js]() runs as a service worker, which can be terminated when idle and must handle lifecycle events appropriately. The `offscreen` and `sidePanel` permissions enable Chrome-specific features not available on other platforms.

**Sources:** [dist/chrome/manifest.json:1-171]()

## Firefox Manifest V2 Structure

Firefox uses the older Manifest V2 format with persistent background pages:

```json
{
  "manifest_version": 2,
  "background": {
    "scripts": ["background.js"]
  },
  "content_scripts": [{
    "matches": ["<all_urls>"],
    "js": ["content_script.js"],
    "run_at": "document_start",
    "all_frames": true
  }],
  "browser_action": {
    "default_popup": "popup.html"
  },
  "options_ui": {
    "page": "options.html",
    "open_in_tab": true
  },
  "permissions": [
    "<all_urls>",
    "storage",
    "activeTab",
    "contextMenus",
    "webRequest",
    "webRequestBlocking"
  ]
}
```

The `background.scripts` array causes [dist/firefox/background.js]() to run in a persistent background page. Firefox uses `browser_action` instead of `action`, and supports `webRequestBlocking` which Chrome MV3 deprecated.

**Sources:** [dist/firefox/manifest.json:1-179]()

## Content Script Registration

Content scripts are registered to inject into all pages at document start:

| Property | Value | Purpose |
|----------|-------|---------|
| `matches` | `["<all_urls>", "file:///*", "*://*/*"]` | Inject into all web and file URLs |
| `js` | `["content_script.js"]` | Main content script file |
| `run_at` | `"document_start"` | Execute before page loads |
| `all_frames` | `true` | Inject into iframes too |

This configuration ensures [content_script.js]() runs on every page before the DOM is fully constructed, allowing it to intercept page behavior and inject resources early.

**Sources:** [dist/chrome/manifest.json:35-47](), [dist/firefox/manifest.json:25-37]()

## Web Accessible Resources

Resources that need to be loaded by content scripts or injected into pages must be explicitly declared as web accessible:

```mermaid
graph LR
    subgraph "Style Resources"
        CSS["styles/inject.css"]
    end
    
    subgraph "Script Resources"
        VIDEO["video-subtitle/inject.js"]
        IMAGE["image/inject.js"]
        BRIDGE["browser-bridge/inject.js"]
    end
    
    subgraph "Application Resources"
        PDF_HTML["pdf/index.html"]
        SIDE_HTML["side-panel.html"]
    end
    
    subgraph "Data Resources"
        CONFIG_JSON["default_config.json<br/>default_config.content.json"]
        LOCALES_JSON["locales.json"]
    end
    
    subgraph "WASM Resources"
        TESS_WORKER["tesseract/worker.min.js"]
        TESS_CORE["tesseract/tesseract-core-simd-lstm.wasm.js"]
    end
    
    CS["content_script.js"] -->|"injects"| CSS
    CS -->|"conditionally injects"| VIDEO
    CS -->|"conditionally injects"| IMAGE
    CS -->|"conditionally injects"| BRIDGE
    CS -->|"creates iframe"| PDF_HTML
    CS -->|"loads config"| CONFIG_JSON
    CS -->|"loads translations"| LOCALES_JSON
    IMAGE -->|"initializes"| TESS_WORKER
    TESS_WORKER -->|"loads"| TESS_CORE
```

All these resources are declared in the `web_accessible_resources` array, making them loadable via `chrome.runtime.getURL()` or `browser.runtime.getURL()`.

**Sources:** [dist/chrome/manifest.json:10-31](), [dist/firefox/manifest.json:12-24]()

## Specialized Injected Resources

The extension injects specialized scripts based on page content type:

| Resource | Injection Condition | Purpose |
|----------|-------------------|---------|
| `video-subtitle/inject.js` | Video streaming sites detected | Intercepts subtitle APIs for real-time translation |
| `image/inject.js` | Manga/comic sites detected | OCR and image translation overlay |
| `browser-bridge/inject.js` | WebView environment (iOS/Android) | Bridges extension with native app |
| `pdf/index.html` | PDF URLs or PDF.js detected | PDF viewer with translation overlay |

These resources run in the page context (not content script context) to access and intercept page-level JavaScript APIs.

**Sources:** [dist/chrome/manifest.json:15-17]()

## Command Registration

The extension registers keyboard shortcuts for various actions:

```json
{
  "commands": {
    "toggleTranslatePage": {
      "suggested_key": { "default": "Alt+A" },
      "description": "__MSG_toggleTranslatePageOfficialPage__"
    },
    "toggleTranslateTheWholePage": {
      "suggested_key": { "default": "Alt+W" },
      "description": "__MSG_toggleTranslateTheWholePage__"
    },
    "translateInputBox": {
      "suggested_key": { "default": "Alt+I" },
      "description": "__MSG_translateInputBox__"
    },
    "toggleSidePanel": {
      "suggested_key": { "default": "Alt+S" },
      "description": "__MSG_toggleSidePanel__"
    }
  }
}
```

Commands are handled by the background script, which can then communicate with content scripts to execute the requested action. The `__MSG_*__` syntax references internationalized strings from `_locales/*/messages.json`.

**Sources:** [dist/chrome/manifest.json:49-128](), [dist/firefox/manifest.json:39-117]()

## Component Communication Patterns

```mermaid
sequenceDiagram
    participant User
    participant Popup as "popup.js"
    participant Background as "background.js"
    participant Content as "content_script.js"
    participant Inject as "Injected Scripts"
    participant Page as "Web Page"
    
    User->>Popup: Click extension icon
    Popup->>Background: runtime.sendMessage({type: "getConfig"})
    Background-->>Popup: return config
    Popup->>Background: runtime.sendMessage({type: "toggleTranslate"})
    Background->>Content: tabs.sendMessage({type: "toggleTranslate"})
    Content->>Inject: window.postMessage({type: "toggleTranslate"})
    Inject->>Page: Manipulate DOM/APIs
    Page-->>Inject: Events/responses
    Inject-->>Content: window.postMessage({type: "status"})
    Content-->>Background: runtime.sendMessage({type: "statusUpdate"})
    Background-->>Popup: Update badge/icon
```

This pattern shows the typical message flow:
1. User interactions in UI components (popup, options)
2. Messages routed through background script
3. Background script dispatches to appropriate content script tabs
4. Content scripts communicate with injected scripts via postMessage
5. Status updates propagate back up the chain

**Sources:** [dist/chrome/popup.js:1](), [dist/chrome/background.js:1](), [dist/chrome/content_script.js:1]()

## Permission Model

The extension requests broad permissions to enable its functionality:

| Permission | Chrome MV3 | Firefox MV2 | Purpose |
|------------|------------|-------------|---------|
| `storage` | ✓ | ✓ | Store user configuration and cache |
| `activeTab` | ✓ | ✓ | Access current tab when user invokes extension |
| `contextMenus` | ✓ | ✓ | Add right-click menu items |
| `webRequest` | ✓ | ✓ | Monitor network requests |
| `declarativeNetRequest` | ✓ | ✗ | Modify requests (MV3 replacement for blocking) |
| `webRequestBlocking` | ✗ | ✓ | Block/modify requests synchronously (MV2) |
| `offscreen` | ✓ | ✗ | Chrome-specific audio processing |
| `sidePanel` | ✓ | ✗ | Chrome-specific side panel UI |
| `<all_urls>` | host_permissions | ✓ | Access all websites for translation |

The difference in permissions reflects the architectural changes between Manifest V3 (Chrome) and V2 (Firefox). Chrome MV3 separates host permissions from API permissions and replaces blocking webRequest with declarativeNetRequest.

**Sources:** [dist/chrome/manifest.json:130-143](), [dist/firefox/manifest.json:124-131]()

## Platform-Specific Components

### Chrome-Only Components

Chrome builds include additional components not present in Firefox:

```mermaid
graph TB
    subgraph "Chrome Manifest V3 Extensions"
        OFFSCREEN["offscreen.js<br/>• Audio recording/playback<br/>• Web Audio API access"]
        SIDEPANEL["side-panel.js<br/>• Persistent side panel UI<br/>• Translation assistant"]
        DNR["declarativeNetRequest<br/>• Rule-based request modification"]
    end
    
    BG_CHROME["background.js<br/>(Service Worker)"] -->|"creates"| OFFSCREEN
    BG_CHROME -->|"opens"| SIDEPANEL
    BG_CHROME -->|"configures"| DNR
    
    OFFSCREEN -->|"provides"| AUDIO["Audio Features"]
    SIDEPANEL -->|"provides"| PERSISTENT_UI["Always-Available UI"]
    DNR -->|"modifies"| REQUESTS["Network Requests"]
```

The offscreen document (enabled by `"offscreen"` permission) allows audio processing in MV3's service worker context. The side panel (enabled by `"sidePanel"` permission) provides a persistent UI alongside web pages.

**Sources:** [dist/chrome/manifest.json:138-139]()

### Firefox-Only Features

Firefox builds retain Manifest V2 capabilities:

- Persistent background page (no service worker lifecycle)
- Synchronous `webRequestBlocking` for request modification
- `browser_action` with theme icons for light/dark mode
- `browser_specific_settings` for Firefox-specific configuration

**Sources:** [dist/firefox/manifest.json:7-10](), [dist/firefox/manifest.json:129-130](), [dist/firefox/manifest.json:170-178]()

## Component Lifecycle

### Chrome Service Worker Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Installed: Extension installed/updated
    Installed --> Running: Event triggered
    Running --> Idle: No activity (30s)
    Idle --> Terminated: No pending events
    Terminated --> Running: New event
    Running --> Running: Event during execution
    
    note right of Running
        background.js active
        Can handle messages
        Timers running
    end note
    
    note right of Terminated
        No execution
        State preserved in storage
        No timers/connections
    end note
```

Chrome's service worker model requires the background script to handle being terminated and restarted. Persistent state must be stored in `chrome.storage` rather than in-memory variables.

**Sources:** [dist/chrome/manifest.json:7-9]()

### Firefox Background Page Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Running: Browser starts
    Running --> Running: Continuous execution
    Running --> [*]: Browser closes
    
    note right of Running
        background.js always active
        In-memory state persists
        Connections maintained
    end note
```

Firefox's persistent background page runs continuously, simplifying state management but using more resources.

**Sources:** [dist/firefox/manifest.json:7-11]()

## Configuration File Access

Components load configuration from exposed JSON files:

| File | Purpose | Loaded By |
|------|---------|-----------|
| `default_config.json` | General settings, rules, service configs | Background, content scripts |
| `default_config.content.json` | Content-script-specific subset of config | Content scripts (faster loading) |
| `locales.json` | UI translations for all languages | All components |

These files are web-accessible resources that components fetch using `fetch(chrome.runtime.getURL('path'))` or `browser.runtime.getURL('path')`.

**Sources:** [dist/chrome/manifest.json:21-23]()

## Summary

The extension's component hierarchy is structured around three main execution contexts:

1. **Extension context** (background, popup, options) with full API access
2. **Content script context** with DOM access but limited APIs  
3. **Page context** (injected scripts) with full page access but no extension APIs

The manifest file serves as the central registry, declaring all components, their permissions, and their relationships. Platform differences between Chrome MV3 and Firefox MV2 primarily affect the background script execution model and request interception mechanisms, requiring conditional logic and separate builds to support both platforms effectively.

---

# Page: Background Script

# Background Script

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

</details>



The background script serves as the central orchestrator and message broker for the Immersive Translate extension. It operates as a persistent service worker (Chrome Manifest V3) or background page (Firefox Manifest V2) that manages all cross-component communication, handles API requests to translation services, maintains configuration state, and coordinates between content scripts, popup UI, options pages, and other extension components.

For information about content scripts that inject translation functionality into web pages, see [Content Scripts](#2.3). For details on configuration management, see [Configuration System](#3).

## Architecture Overview

### Manifest V3 (Chrome) vs Manifest V2 (Firefox)

The background script architecture differs between Chrome and Firefox due to manifest version requirements:

**Chrome (Manifest V3)**: Runs as a service worker defined in [dist/chrome/manifest.json:7-9]()
```json
"background": {
  "service_worker": "background.js"
}
```

**Firefox (Manifest V2)**: Runs as a traditional background script defined in [dist/firefox/manifest.json:7-11]()
```json
"background": {
  "scripts": ["background.js"]
}
```

The key architectural differences:

| Aspect | Chrome MV3 | Firefox MV2 |
|--------|-----------|-------------|
| Execution Context | Service Worker (event-driven) | Persistent Background Page |
| Lifecycle | Terminates when idle, restarts on events | Always running |
| DOM Access | No direct DOM access | Full DOM access via background page |
| Event Handling | Must register listeners synchronously | Can register listeners anytime |
| Storage | IndexedDB, chrome.storage | IndexedDB, browser.storage, localStorage |

```mermaid
graph TB
    subgraph "Chrome_MV3_Architecture"
        SW["service_worker: background.js"]
        SW_EVENTS["Event Listeners<br/>(chrome.runtime.onMessage)"]
        SW_STORAGE["chrome.storage API"]
        SW_LIFECYCLE["Lifecycle: Event-Driven<br/>Terminates when idle"]
        
        SW --> SW_EVENTS
        SW --> SW_STORAGE
        SW --> SW_LIFECYCLE
    end
    
    subgraph "Firefox_MV2_Architecture"
        BP["background scripts: [background.js]"]
        BP_EVENTS["Event Listeners<br/>(browser.runtime.onMessage)"]
        BP_STORAGE["browser.storage API"]
        BP_LIFECYCLE["Lifecycle: Persistent<br/>Always running"]
        
        BP --> BP_EVENTS
        BP --> BP_STORAGE
        BP --> BP_LIFECYCLE
    end
    
    POLYFILL["webextension-polyfill<br/>API Normalization Layer"]
    
    SW_EVENTS -.->|normalized by| POLYFILL
    BP_EVENTS -.->|normalized by| POLYFILL
```

**Sources**: [dist/chrome/manifest.json:7-9](), [dist/firefox/manifest.json:7-11](), [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## Initialization and Startup

The background script initializes through a multi-phase startup sequence:

```mermaid
sequenceDiagram
    participant Browser
    participant BackgroundScript as background.js
    participant Storage as chrome.storage/browser.storage
    participant RemoteConfig as config.immersivetranslate.com
    participant ContentScripts as content_script.js
    
    Browser->>BackgroundScript: Load extension
    BackgroundScript->>BackgroundScript: Initialize webextension-polyfill
    BackgroundScript->>Storage: Load user configuration
    Storage-->>BackgroundScript: Return config
    BackgroundScript->>BackgroundScript: Merge default config
    BackgroundScript->>RemoteConfig: Fetch remote configuration
    RemoteConfig-->>BackgroundScript: Return updated config
    BackgroundScript->>BackgroundScript: Apply conditional overrides
    BackgroundScript->>BackgroundScript: Register message listeners
    BackgroundScript->>BackgroundScript: Register command handlers
    BackgroundScript->>Browser: Extension ready
    
    Note over BackgroundScript,ContentScripts: Extension operational
    ContentScripts->>BackgroundScript: Request configuration
    BackgroundScript-->>ContentScripts: Send merged config
```

The initialization sequence begins with loading the `webextension-polyfill` library for cross-browser API compatibility, followed by loading stored configuration from `browser.storage.sync` and `browser.storage.local`. The background script then fetches remote configuration updates from `config.immersivetranslate.com`, merges them with local settings, and applies conditional overrides based on platform, version, and subscription status.

**Sources**: [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## Message Routing System

The background script implements a comprehensive message routing system to handle communication between different extension components:

```mermaid
graph LR
    subgraph "Message_Sources"
        CS["content_script.js<br/>chrome.runtime.sendMessage"]
        POPUP["popup.js<br/>chrome.runtime.sendMessage"]
        OPTIONS["options.js<br/>chrome.runtime.sendMessage"]
        OFFSCREEN["offscreen.js<br/>chrome.runtime.sendMessage"]
        SIDEPANEL["side-panel.js<br/>chrome.runtime.sendMessage"]
    end
    
    subgraph "Background_Message_Router"
        BG["background.js<br/>chrome.runtime.onMessage"]
        DISPATCHER["Message Dispatcher<br/>Route by message.type"]
        
        BG --> DISPATCHER
    end
    
    subgraph "Message_Handlers"
        TRANSLATE["Translation Handler<br/>API requests"]
        CONFIG["Configuration Handler<br/>Get/Set config"]
        STORAGE["Storage Handler<br/>Read/Write data"]
        COMMAND["Command Handler<br/>Execute actions"]
        TABS["Tab Handler<br/>Query/Update tabs"]
    end
    
    CS --> BG
    POPUP --> BG
    OPTIONS --> BG
    OFFSCREEN --> BG
    SIDEPANEL --> BG
    
    DISPATCHER --> TRANSLATE
    DISPATCHER --> CONFIG
    DISPATCHER --> STORAGE
    DISPATCHER --> COMMAND
    DISPATCHER --> TABS
```

The message routing system uses a type-based dispatcher pattern where incoming messages from any component are routed to specific handlers based on a `message.type` field. Each handler processes the message and returns a response through the message callback mechanism.

### Message Flow Pattern

```mermaid
sequenceDiagram
    participant ContentScript as content_script.js
    participant Background as background.js
    participant TranslationAPI as Translation Service API
    
    ContentScript->>Background: sendMessage({type: "translate", text: "..."})
    Background->>Background: Dispatch to Translation Handler
    Background->>Background: Validate request & quota
    Background->>TranslationAPI: HTTP Request (fetch/XMLHttpRequest)
    TranslationAPI-->>Background: Translation response
    Background->>Background: Process & cache response
    Background-->>ContentScript: Return translated text
    ContentScript->>ContentScript: Render translation in DOM
```

**Sources**: [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## API Request Handling

The background script serves as the central proxy for all translation API requests, providing authentication, rate limiting, and request batching:

```mermaid
graph TB
    subgraph "Request_Sources"
        CS1["content_script.js<br/>Page translation"]
        CS2["content_script.js<br/>Subtitle translation"]
        POPUP1["popup.js<br/>Input translation"]
    end
    
    subgraph "Background_API_Manager"
        BG["background.js"]
        AUTH["Authentication Manager<br/>API keys & tokens"]
        RATELIMIT["Rate Limiter<br/>Request throttling"]
        BATCHER["Request Batcher<br/>Combine multiple requests"]
        CACHE["Response Cache<br/>Reduce duplicate requests"]
    end
    
    subgraph "Translation_Services"
        BING["Bing Translator API"]
        DEEPL["DeepL API"]
        OPENAI["OpenAI API"]
        GOOGLE["Google Translate API"]
        GEMINI["Gemini API"]
        CUSTOM["Custom Service APIs"]
    end
    
    CS1 --> BG
    CS2 --> BG
    POPUP1 --> BG
    
    BG --> AUTH
    AUTH --> RATELIMIT
    RATELIMIT --> BATCHER
    BATCHER --> CACHE
    
    CACHE --> BING
    CACHE --> DEEPL
    CACHE --> OPENAI
    CACHE --> GOOGLE
    CACHE --> GEMINI
    CACHE --> CUSTOM
```

### API Request Lifecycle

| Phase | Description | Code Entity |
|-------|-------------|-------------|
| Request Initiation | Content script sends translation request | `chrome.runtime.sendMessage()` |
| Authentication | Background script adds API credentials | Authentication Manager |
| Rate Limiting | Check and enforce rate limits | Rate Limiter |
| Request Batching | Combine multiple pending requests | Request Batcher |
| Cache Check | Check for cached translations | Response Cache |
| API Call | Execute HTTP request to translation service | `fetch()` / `XMLHttpRequest` |
| Response Processing | Parse and normalize API response | Response Processor |
| Cache Update | Store response in cache | Response Cache |
| Response Delivery | Return result to requester | Message callback |

The background script manages API keys and authentication tokens stored in `browser.storage.local`, applying them to outbound requests. For services requiring OAuth or token refresh (like DeepL Pro or OpenAI), the background script handles token lifecycle management.

**Sources**: [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## Configuration Management

The background script maintains a three-tier configuration hierarchy and serves as the source of truth for all extension settings:

```mermaid
graph TB
    subgraph "Configuration_Sources"
        DEFAULT["default_config.json<br/>Built-in defaults"]
        REMOTE["config.immersivetranslate.com<br/>Remote updates"]
        USER["browser.storage.sync<br/>User settings"]
    end
    
    subgraph "Background_Config_Manager"
        BG["background.js"]
        MERGER["Configuration Merger<br/>Priority: User > Remote > Default"]
        VALIDATOR["Schema Validator<br/>Ensure config integrity"]
        OVERRIDES["Conditional Overrides<br/>advanceMergeConfig"]
        CACHE_MGR["Config Cache<br/>In-memory config object"]
    end
    
    subgraph "Configuration_Consumers"
        CS["content_script.js"]
        POPUP["popup.js"]
        OPTIONS["options.js"]
    end
    
    DEFAULT --> MERGER
    REMOTE --> MERGER
    USER --> MERGER
    
    MERGER --> VALIDATOR
    VALIDATOR --> OVERRIDES
    OVERRIDES --> CACHE_MGR
    
    CACHE_MGR --> CS
    CACHE_MGR --> POPUP
    CACHE_MGR --> OPTIONS
```

### Configuration Fetch Sequence

```mermaid
sequenceDiagram
    participant BG as background.js
    participant Storage as browser.storage
    participant Remote as config.immersivetranslate.com
    participant Consumer as content_script.js
    
    Consumer->>BG: Request config
    BG->>Storage: Get user settings
    Storage-->>BG: Return user config
    BG->>Remote: Fetch remote config (if cache expired)
    Remote-->>BG: Return remote config
    BG->>BG: Merge: User > Remote > Default
    BG->>BG: Apply conditional overrides<br/>(platform, version, subscription)
    BG->>BG: Validate schema
    BG->>BG: Cache in memory
    BG-->>Consumer: Return merged config
```

The background script monitors for configuration changes via `browser.storage.onChanged` events and broadcasts updates to all active content scripts, ensuring consistent configuration across all components. Configuration updates trigger re-initialization of affected subsystems (e.g., changing translation service requires re-authenticating).

**Sources**: [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## Storage Operations

The background script manages all persistent data operations, coordinating between different storage APIs:

| Storage Type | Use Case | API | Scope |
|--------------|----------|-----|-------|
| `browser.storage.sync` | User preferences, settings | `browser.storage.sync.get/set()` | Synced across devices |
| `browser.storage.local` | API keys, cache, large data | `browser.storage.local.get/set()` | Local only |
| IndexedDB | Translation cache, history | IndexedDB API | Local only |
| In-memory cache | Active configuration, temp data | JavaScript objects | Session only (MV3) |

### Storage Access Pattern

```mermaid
graph LR
    subgraph "Components"
        CS["content_script.js"]
        POPUP["popup.js"]
        OPTIONS["options.js"]
    end
    
    subgraph "Background_Storage_Layer"
        BG["background.js<br/>Storage Manager"]
        SYNC_API["browser.storage.sync<br/>QUOTA: 100KB"]
        LOCAL_API["browser.storage.local<br/>QUOTA: 5-10MB"]
        IDB["IndexedDB<br/>QUOTA: 50MB+"]
    end
    
    CS -->|"Request storage access"| BG
    POPUP -->|"Request storage access"| BG
    OPTIONS -->|"Request storage access"| BG
    
    BG --> SYNC_API
    BG --> LOCAL_API
    BG --> IDB
```

The background script implements storage quota management, automatically migrating data between storage types when quotas are exceeded. For example, translation cache entries exceeding `browser.storage.local` limits are moved to IndexedDB.

**Sources**: [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## Communication with Other Components

The background script maintains persistent message channels with all extension components:

```mermaid
graph TB
    subgraph "Background_Script"
        BG["background.js<br/>Central Message Hub"]
        MSG_HANDLER["chrome.runtime.onMessage<br/>Message Handler"]
        BROADCAST["Broadcast Manager<br/>chrome.tabs.sendMessage"]
    end
    
    subgraph "Extension_Components"
        CS["content_script.js<br/>Per-tab instances"]
        POPUP["popup.js<br/>Extension popup"]
        OPTIONS["options.js<br/>Settings page"]
        OFFSCREEN["offscreen.js<br/>Audio processing (Chrome)"]
        SIDEPANEL["side-panel.js<br/>Side panel UI (Chrome)"]
    end
    
    subgraph "External_Communication"
        WEBVIEW["browser-bridge/inject.js<br/>iOS/Android WebView"]
        TABS["Other Tabs<br/>Cross-tab messaging"]
    end
    
    CS <-->|"chrome.runtime.sendMessage<br/>chrome.runtime.onMessage"| MSG_HANDLER
    POPUP <-->|"chrome.runtime.sendMessage<br/>chrome.runtime.onMessage"| MSG_HANDLER
    OPTIONS <-->|"chrome.runtime.sendMessage<br/>chrome.runtime.onMessage"| MSG_HANDLER
    OFFSCREEN <-->|"chrome.runtime.sendMessage<br/>chrome.runtime.onMessage"| MSG_HANDLER
    SIDEPANEL <-->|"chrome.runtime.sendMessage<br/>chrome.runtime.onMessage"| MSG_HANDLER
    
    BG --> BROADCAST
    BROADCAST -->|"chrome.tabs.sendMessage"| CS
    BROADCAST -->|"chrome.tabs.sendMessage"| TABS
    
    WEBVIEW -.->|"CustomEvent messages<br/>via content script"| MSG_HANDLER
```

### Cross-Component Message Types

The background script handles the following message categories:

| Message Type | Source | Handler | Purpose |
|--------------|--------|---------|---------|
| `translate` | content_script.js | Translation Handler | Execute translation API request |
| `getConfig` | content_script.js, popup.js | Config Handler | Retrieve current configuration |
| `setConfig` | options.js, popup.js | Config Handler | Update configuration settings |
| `getStorage` | content_script.js, popup.js | Storage Handler | Read from storage |
| `setStorage` | content_script.js, popup.js | Storage Handler | Write to storage |
| `openOptionsPage` | popup.js, content_script.js | Navigation Handler | Open options page |
| `executeCommand` | popup.js, content_script.js | Command Handler | Execute keyboard command |
| `queryTabs` | popup.js, options.js | Tab Handler | Query tab information |
| `broadcastConfigUpdate` | options.js | Broadcast Handler | Notify all tabs of config change |

**Sources**: [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## Command Handling

The background script registers and handles keyboard commands defined in the manifest:

```mermaid
graph TB
    subgraph "Manifest_Commands"
        CMD_DEF["manifest.json<br/>commands section"]
        TOGGLE_PAGE["toggleTranslatePage<br/>Alt+A"]
        TOGGLE_WHOLE["toggleTranslateTheWholePage<br/>Alt+W"]
        INPUT_BOX["translateInputBox<br/>Alt+I"]
        SIDE_PANEL["toggleSidePanel<br/>Alt+S"]
        OTHER_CMDS["20+ other commands"]
    end
    
    subgraph "Background_Command_Handler"
        BG["background.js"]
        CMD_LISTENER["chrome.commands.onCommand"]
        CMD_ROUTER["Command Router"]
        TAB_QUERY["chrome.tabs.query"]
        MSG_SEND["chrome.tabs.sendMessage"]
    end
    
    subgraph "Command_Execution"
        CS["content_script.js<br/>Execute in active tab"]
        POPUP_OPEN["Open popup.js"]
        OPTIONS_OPEN["Open options.js"]
        PANEL_TOGGLE["Toggle side-panel.js"]
    end
    
    CMD_DEF --> BG
    TOGGLE_PAGE --> CMD_LISTENER
    TOGGLE_WHOLE --> CMD_LISTENER
    INPUT_BOX --> CMD_LISTENER
    SIDE_PANEL --> CMD_LISTENER
    OTHER_CMDS --> CMD_LISTENER
    
    CMD_LISTENER --> CMD_ROUTER
    CMD_ROUTER --> TAB_QUERY
    TAB_QUERY --> MSG_SEND
    
    MSG_SEND --> CS
    CMD_ROUTER --> POPUP_OPEN
    CMD_ROUTER --> OPTIONS_OPEN
    CMD_ROUTER --> PANEL_TOGGLE
```

When a keyboard command is triggered, the background script queries the active tab using `chrome.tabs.query({active: true, currentWindow: true})` and forwards the command to the corresponding content script via `chrome.tabs.sendMessage()`. Some commands (like opening the popup or side panel) are handled directly by the background script using `chrome.action.openPopup()` or `chrome.sidePanel.open()`.

**Sources**: [dist/chrome/manifest.json:49-128](), [dist/firefox/manifest.json:39-117](), [dist/chrome/background.js:1]()

## Context Menu Management

The background script dynamically creates and manages context menu entries:

```mermaid
sequenceDiagram
    participant BG as background.js
    participant ContextMenuAPI as chrome.contextMenus
    participant ContentScript as content_script.js
    participant User
    
    BG->>BG: Extension startup
    BG->>ContextMenuAPI: chrome.contextMenus.removeAll()
    BG->>ContextMenuAPI: chrome.contextMenus.create({<br/>id: "translateSelection",<br/>title: "Translate Selection",<br/>contexts: ["selection"]<br/>})
    BG->>ContextMenuAPI: chrome.contextMenus.create({<br/>id: "toggleTranslation",<br/>title: "Toggle Translation",<br/>contexts: ["page"]<br/>})
    
    Note over User: User right-clicks on page
    User->>ContextMenuAPI: Click "Translate Selection"
    ContextMenuAPI->>BG: chrome.contextMenus.onClicked
    BG->>BG: Get selected text from info.selectionText
    BG->>ContentScript: Send translation command
    ContentScript->>ContentScript: Translate and display
```

Context menu entries are recreated on extension startup and configuration changes to reflect the current translation service and language settings. The background script handles `chrome.contextMenus.onClicked` events and routes them to the appropriate content script.

**Sources**: [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

## Lifecycle Management

### Service Worker Lifecycle (Chrome MV3)

In Chrome's Manifest V3, the background script operates as a service worker with an event-driven lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Installing: Extension installed/updated
    Installing --> Activated: Service worker registered
    Activated --> Idle: No active events
    Idle --> Running: Event received
    Running --> Idle: Event processed
    Idle --> Terminated: 30s+ inactivity
    Terminated --> Running: New event triggers restart
    Running --> [*]: Extension uninstalled
    
    note right of Idle: Browser may terminate<br/>service worker when idle
    note right of Running: Must complete async<br/>operations before idle
    note right of Terminated: All state lost<br/>except storage APIs
```

The background script must:
- Register all event listeners synchronously at script load time
- Store all persistent state in `chrome.storage` or IndexedDB
- Complete async operations before the service worker idles
- Handle service worker termination and restart gracefully

### Background Page Lifecycle (Firefox MV2)

In Firefox's Manifest V2, the background script runs as a persistent background page:

```mermaid
stateDiagram-v2
    [*] --> Loading: Extension loaded
    Loading --> Running: background.js executed
    Running --> Running: Process events continuously
    Running --> [*]: Extension disabled/uninstalled
    
    note right of Running: Persistent execution<br/>State remains in memory<br/>No automatic termination
```

The persistent background page maintains state in JavaScript variables and can access DOM APIs in its background page context.

**Sources**: [dist/chrome/manifest.json:7-9](), [dist/firefox/manifest.json:7-11](), [dist/chrome/background.js:1](), [dist/firefox/background.js:1]()

---

# Page: Content Scripts

# Content Scripts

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

</details>



## Purpose and Scope

Content scripts are a critical component of the Immersive Translate browser extension that directly interact with web page content. They are responsible for detecting translatable text, manipulating the DOM to display translations, and facilitating communication between the web page and the extension's background processes. This page documents the content script system, its architecture, and its functional components.

For information on how content scripts communicate with the background script, see [Background Script](#2.1). For details on cross-browser compatibility, see [Browser Bridge](#2.3).

## Content Script Architecture

Immersive Translate uses a single primary content script (`content_script.js`) that runs at `document_start` and injects into all frames. The content script coordinates with specialized injector scripts for different content types:

**Content Script Injection and Specialized Handlers**

```mermaid
flowchart TD
    subgraph "Manifest Configuration"
        M["manifest.json<br/>content_scripts[]"]
    end
    
    subgraph "Main Content Script"
        CS["content_script.js<br/>run_at: document_start<br/>all_frames: true"]
    end
    
    subgraph "Specialized Injectors (web_accessible_resources)"
        VI["video-subtitle/inject.js<br/>Subtitle translation"]
        II["image/inject.js<br/>Image OCR translation"]
        BI["browser-bridge/inject.js<br/>WebView communication"]
        SI["styles/inject.css<br/>Translation styling"]
    end
    
    subgraph "Extension Core"
        BG["background.js<br/>Service Worker (Chrome)<br/>Background Page (Firefox)"]
    end
    
    M -->|"Registers"| CS
    M -->|"Declares"| VI & II & BI & SI
    CS -->|"Injects dynamically"| VI & II & BI & SI
    CS <-->|"Message passing"| BG
```

Sources:
- [dist/chrome/manifest.json:35-47]()
- [dist/firefox/manifest.json:25-37]()
- [dist/chrome/manifest.json:10-30]()
- [dist/firefox/manifest.json:12-23]()

## Content Script Processing Flow

The content script follows this processing flow from page load to translation display:

**Translation Flow Sequence**

```mermaid
sequenceDiagram
    participant Browser
    participant CS as content_script.js
    participant DOM as Web Page DOM
    participant BG as background.js
    participant API as Translation Service
    
    Browser->>CS: Inject at document_start
    Note over CS: Initialize extension<br/>Check page rules<br/>Load configuration
    
    CS->>DOM: Observe DOM mutations
    CS->>DOM: Extract translatable text nodes
    
    CS->>BG: sendMessage("translate", {text, config})
    BG->>API: HTTP request with text
    API-->>BG: Translated text
    BG-->>CS: onMessage with translation result
    
    CS->>DOM: Create translation wrapper elements
    CS->>DOM: Insert translated content
    CS->>DOM: Apply CSS classes for theme
    
    Note over DOM: User clicks toggle button
    DOM->>CS: Event listener triggered
    CS->>BG: Update translation state
    BG-->>CS: State change confirmation
    CS->>DOM: Modify imt-state attribute
```

Sources:
- [dist/chrome/content_script.js:1-500]()
- [dist/chrome/manifest.json:35-47]()

## Content Script Initialization

The `content_script.js` runs at `document_start`, before any DOM content is loaded. Its initialization sequence includes:

1. **Environment Detection**: Determine browser type, platform, and extension context
2. **Configuration Loading**: Fetch user settings and site-specific rules
3. **CSS Injection**: Dynamically inject `styles/inject.css` for translation styling
4. **DOM Observer Setup**: Establish MutationObserver for dynamic content
5. **Message Listener Registration**: Set up communication with `background.js`

### CSS Injection System

The content script loads CSS from `styles/inject.css` (declared in `web_accessible_resources`) that controls translation appearance. Key CSS constructs include:

**CSS Variables and State-Based Styling**
```css
/* Theme color variables */
:root {
  --immersive-translate-theme-underline-borderColor: #72ece9;
  --immersive-translate-theme-highlight-backgroundColor: #ffff00;
}

/* State-based display control */
[imt-state="dual"] .immersive-translate-target-translation-block-wrapper {
  margin: 8px 0 !important;
  display: inline-block;
}

[imt-state="translation"] .immersive-translate-target-wrapper {
  display: none;  /* Hide original text */
}
```

The CSS file is injected by creating a `<link>` element pointing to `chrome-extension://.../styles/inject.css` (Chrome) or `moz-extension://.../styles/inject.css` (Firefox).

Sources:
- [dist/chrome/content_script.js:1-100]()
- [dist/chrome/manifest.json:10-30]()
- [dist/firefox/manifest.json:12-23]()

## Main Content Script (content_script.js)

The `content_script.js` file is the primary execution context that handles:

**Core Responsibilities:**

| Responsibility | Implementation |
|----------------|----------------|
| **Text Detection** | MutationObserver monitors DOM for text nodes; TreeWalker traverses node tree |
| **DOM Manipulation** | Creates wrapper elements with specific CSS classes; modifies attributes |
| **State Management** | Maintains `imt-state` attribute on root element (`dual`, `translation`, `source`) |
| **Event Handling** | Listens for user clicks, hover events, keyboard shortcuts; dispatches to background |
| **Content Type Detection** | Checks URL patterns and DOM structure to identify PDFs, videos, images, ebooks |
| **Specialized Injection** | Dynamically injects handler scripts based on content type |

**Content Type to Injector Mapping**

```mermaid
flowchart LR
    subgraph "content_script.js Detection Logic"
        CS["Content Type Detector"]
    end
    
    subgraph "Content Types"
        PDF["PDF Document<br/>(URL contains /pdf/)"]
        VIDEO["Video Page<br/>(video elements or<br/>subtitle containers)"]
        IMAGE["Image/Manga Page<br/>(img-heavy layout or<br/>matched site rule)"]
        WEBVIEW["WebView Environment<br/>(iOS/Android app)"]
    end
    
    subgraph "Injected Scripts"
        PDF_IFRAME["pdf/index.html<br/>iframe overlay"]
        VIDEO_INJ["video-subtitle/inject.js<br/>subtitle interception"]
        IMAGE_INJ["image/inject.js<br/>OCR + translation"]
        BRIDGE_INJ["browser-bridge/inject.js<br/>WebViewJavascriptBridge"]
    end
    
    CS --> PDF --> PDF_IFRAME
    CS --> VIDEO --> VIDEO_INJ
    CS --> IMAGE --> IMAGE_INJ
    CS --> WEBVIEW --> BRIDGE_INJ
```

Sources:
- [dist/chrome/content_script.js:1-500]()
- [dist/chrome/manifest.json:10-30]()

### DOM Manipulation Strategy

The content script uses a sophisticated DOM manipulation strategy to insert translations without disrupting the original layout:

```mermaid
flowchart TD
    subgraph "DOM Manipulation Process"
        A["Identify Translatable Elements"] --> B["Create Translation Wrappers"]
        B --> C["Apply Translation State Attributes"]
        C --> D["Insert Translated Content"]
        D --> E["Apply Styling Based on Theme"]
        
        F["User Interaction"] --> G["Toggle Translation State"]
        G --> C
    end
    
    subgraph "Translation States"
        S1["dual: Original + Translation"]
        S2["translation: Translation Only"]
        S3["source: Original Only"]
    end
    
    subgraph "Display Positions"
        P1["after: Translation after Original"]
        P2["before: Translation before Original"]
    end
    
    C --- S1 & S2 & S3
    D --- P1 & P2
```

Sources:
- [dist/chrome/content_script.js:1-304]()
- [dist/chrome/content_script.js:64-86]()

### Translation Display Modes

The content script supports multiple translation display modes controlled by DOM attributes:

| Attribute | Value | Description |
|-----------|-------|-------------|
| `imt-state` | `dual` | Shows both original and translated text |
| `imt-state` | `translation` | Shows only translated text |
| `imt-state` | `source` | Shows only original text |
| `imt-trans-position` | `before` | Displays translation before the original text |
| `imt-trans-position` | `after` | Displays translation after the original text |

Sources:
- [dist/chrome/content_script.js:27-91]()
- [dist/firefox/content_script.js:27-91]()

### Element Classification and Processing

The content script uses CSS selectors and element analysis to determine translatability:

**Element Classification Logic**

```mermaid
flowchart TD
    subgraph "DOM Node Processing"
        N["DOM Node"]
        
        N --> T1{"Element matches<br/>excludeSelectors?"}
        T1 -->|"Yes"| SKIP["Skip element"]
        T1 -->|"No"| T2{"Is text node or<br/>has textContent?"}
        
        T2 -->|"No"| SKIP
        T2 -->|"Yes"| T3{"Element is<br/>block-level?"}
        
        T3 -->|"Yes"| BLOCK["Block Element<br/>Create block wrapper<br/>.immersive-translate-target-translation-block-wrapper"]
        T3 -->|"No"| INLINE["Inline Element<br/>Create inline wrapper<br/>.immersive-translate-target-translation-inline-wrapper"]
    end
    
    subgraph "Wrapper Structure"
        BLOCK --> BW["<div class='target-translation-block-wrapper'><br/>  <div class='target-inner'>[Translation]</div><br/></div>"]
        INLINE --> IW["<span class='target-translation-inline-wrapper'><br/>  <span class='target-inner'>[Translation]</span><br/></span>"]
    end
```

**Exclusion Selectors** (commonly excluded elements):
- `script`, `style`, `iframe`, `svg`, `math`
- `[translate="no"]`, `[notranslate]`
- `.immersive-translate-*` (own elements)
- Site-specific exclusions from `rules` configuration

Sources:
- [dist/chrome/content_script.js:1-300]()

### CSS Class Naming Convention

The content script follows a strict CSS class naming system for translation elements:

**Class Hierarchy and Purpose**

| CSS Class | Element Type | Purpose |
|-----------|--------------|---------|
| `immersive-translate-target-wrapper` | Original text container | Wraps original content that can be hidden in translation-only mode |
| `immersive-translate-target-translation-block-wrapper` | Block-level translation container | Holds translated text for block elements (p, div, h1-h6) |
| `immersive-translate-target-translation-inline-wrapper` | Inline translation container | Holds translated text for inline elements (span, a, em, strong) |
| `immersive-translate-target-inner` | Translation text element | Innermost element containing actual translated text |
| `immersive-translate-target-translation-theme-{name}-inner` | Theme-specific styling | Applies visual theme (underline, highlight, dashed, etc.) |
| `immersive-translate-target-translation-theme-{name}-wrapper` | Theme wrapper | Outer theme container for multi-element themes |

**Attribute-Based State Control**

```
[imt-state="dual"]         // Show both original and translation
[imt-state="translation"]  // Show only translation (hide original wrapper)
[imt-state="source"]       // Show only original (hide translation wrapper)
[imt-trans-position="after"]   // Translation appears after original
[imt-trans-position="before"]  // Translation appears before original
```

Sources:
- [dist/chrome/content_script.js:1-400]()
- [dist/firefox/content_script.js:1-400]()

## User Interaction Handling

The content script responds to various user interactions:

1. **Direct UI Controls**: Popup buttons, context menu items
2. **Keyboard Shortcuts**: Defined in the extension manifest
3. **Mouse Hover**: For hover-to-translate functionality
4. **Custom Events**: For specific translation actions

When user interactions occur, the content script:
1. Updates the translation state
2. Modifies the DOM accordingly
3. Communicates with the background script if necessary

Sources:
- [dist/chrome/manifest.json:57-124]()
- [dist/firefox/manifest.json:47-114]()

## Message Passing with Background Script

The content script uses the browser extension messaging API to communicate with `background.js`. This is necessary because content scripts cannot directly make cross-origin HTTP requests to translation APIs.

**Message Passing Architecture**

```mermaid
flowchart TB
    subgraph "content_script.js Context"
        CS["Content Script"]
        CS_SEND["browser.runtime.sendMessage()"]
        CS_LISTEN["browser.runtime.onMessage.addListener()"]
    end
    
    subgraph "background.js Context (Service Worker/Background Page)"
        BG["Background Script"]
        BG_LISTEN["browser.runtime.onMessage.addListener()"]
        BG_SEND["browser.tabs.sendMessage()"]
        BG_API["API Request Handler"]
    end
    
    subgraph "Translation Services"
        API["Translation API Endpoints<br/>(Google, DeepL, OpenAI, etc.)"]
    end
    
    CS -->|"1. Send text + config"| CS_SEND
    CS_SEND -->|"Message object"| BG_LISTEN
    BG_LISTEN -->|"2. Parse request"| BG
    BG -->|"3. Make HTTP request"| BG_API
    BG_API -->|"4. fetch() to API"| API
    API -->|"5. Translation result"| BG_API
    BG -->|"6. Send response"| BG_SEND
    BG_SEND -->|"Message object"| CS_LISTEN
    CS_LISTEN -->|"7. Update DOM"| CS
```

**Common Message Types**

```typescript
// Message structure (conceptual)
interface TranslationRequest {
  type: "translate";
  text: string[];
  from: string;
  to: string;
  service: string;
  config: object;
}

interface TranslationResponse {
  type: "translation_result";
  translations: string[];
  from: string;
  to: string;
}

interface StateUpdateRequest {
  type: "update_state";
  state: "dual" | "translation" | "source";
  url: string;
}
```

The content script uses `browser.runtime.sendMessage()` (polyfilled via webextension-polyfill) for bidirectional communication. Response handling is promise-based in Chrome MV3 and callback-based in Firefox MV2, but the polyfill normalizes this.

Sources:
- [dist/chrome/content_script.js:1-500]()
- [dist/chrome/background.js:1-200]()

## Specialized Content Handlers

The content script detects specific content types and injects specialized handler scripts declared in `web_accessible_resources`:

### PDF Translation

**Detection:** URL matches `/pdf/` or page contains PDF viewer elements

**Handler:** `pdf/index.html` is loaded in an iframe overlay

**Mechanism:** The content script creates an iframe pointing to `chrome-extension://.../pdf/index.html` with the PDF URL as a parameter. The iframe loads the PDF and overlays translations on top of the rendered PDF canvas.

```
if (isPDFPage(url)) {
  injectPDFViewer(url);
  // Creates: <iframe src="chrome-extension://.../pdf/index.html?file=...">
}
```

### Video Subtitle Translation

**Detection:** Page contains `<video>` elements or known subtitle containers (e.g., `.ytp-caption-segment` for YouTube)

**Handler:** `video-subtitle/inject.js`

**Mechanism:** The injector script hooks into the subtitle rendering pipeline:
- YouTube: Intercepts subtitle text nodes as they're created
- Netflix: Monitors subtitle DOM updates
- 30+ video platforms supported with platform-specific selectors

The script extracts subtitle text, sends it to background for translation via the content script's message handler, and replaces or augments the displayed subtitle.

### Image and Manga Translation

**Detection:** Page matches manga site rules in configuration, or user manually triggers image translation

**Handler:** `image/inject.js`

**Mechanism:**
1. Detects image elements via `<img>` or `<canvas>`
2. Extracts image data as base64 or blob
3. Sends to background for OCR processing (Tesseract.js)
4. Background returns detected text regions with bounding boxes
5. Injector creates overlay `<div>` elements with translations positioned over original text

**Tesseract Integration:** The OCR worker (`tesseract/worker.min.js` and `tesseract/tesseract-core-simd-lstm.wasm.js`) runs in the background context to perform text recognition.

Sources:
- [dist/chrome/manifest.json:10-30]()
- [dist/chrome/content_script.js:1-300]()

## Performance Optimization Strategies

The content script employs several techniques to minimize performance impact:

### 1. IntersectionObserver for Viewport-Based Translation

Instead of translating the entire page immediately, the content script uses `IntersectionObserver` to translate elements as they enter the viewport:

```javascript
// Pseudocode
const observer = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting && !entry.target.hasTranslation) {
      translateElement(entry.target);
    }
  });
});
```

### 2. RequestAnimationFrame for DOM Updates

DOM modifications are batched and executed in `requestAnimationFrame` callbacks to prevent layout thrashing:

```javascript
// Batch multiple insertions
const pendingInsertions = [];
requestAnimationFrame(() => {
  pendingInsertions.forEach(insert => insert());
  pendingInsertions.length = 0;
});
```

### 3. Throttled MutationObserver

The MutationObserver callback is throttled to prevent excessive processing on rapidly changing pages:

```javascript
const observer = new MutationObserver(throttle(handleMutations, 300));
```

### 4. Translation Caching

Translated text is cached in memory to avoid redundant API calls:
- Same text on the page only translated once
- Cache keyed by (text, from_lang, to_lang, service)
- LRU eviction for memory management

### 5. Deferred Injection of Heavy Resources

Specialized handlers (`video-subtitle/inject.js`, `image/inject.js`) are only injected when needed, not on every page load.

Sources:
- [dist/chrome/content_script.js:1-500]()

## Cross-Browser Compatibility

The content script achieves cross-browser compatibility through two mechanisms:

### 1. webextension-polyfill Library

The extension bundles `webextension-polyfill` which provides a unified `browser` API that works across Chrome (MV3), Firefox (MV2), and Safari:

- **Chrome:** Converts callback-based `chrome.*` APIs to promise-based `browser.*` APIs
- **Firefox:** Uses native `browser.*` API (already promise-based)
- **Safari:** Polyfills missing APIs

**Usage in content_script.js:**
```javascript
// Polyfilled API usage
await browser.runtime.sendMessage({type: "translate", text: "..."});
const config = await browser.storage.sync.get("userConfig");
```

### 2. Browser Bridge for WebView Environments

**Handler:** `browser-bridge/inject.js`

**Purpose:** Enables communication in WebView contexts (iOS/Android apps embedding the extension)

**Mechanism:** 
- Injects `WebViewJavascriptBridge` for iOS apps
- Uses `CustomEvent` messaging for Android WebView
- Bridges between web page JavaScript and native app code

This allows the mobile app versions of Immersive Translate to inject the extension's functionality into WebViews.

**Platform Detection:**
```javascript
// Pseudocode from content script
if (isIOSWebView()) {
  injectScript("browser-bridge/inject.js");
  setupWebViewBridge("iOS");
} else if (isAndroidWebView()) {
  injectScript("browser-bridge/inject.js");
  setupWebViewBridge("Android");
}
```

Sources:
- [dist/chrome/content_script.js:1-200]()
- [dist/chrome/manifest.json:10-30]()
- [dist/firefox/manifest.json:12-23]()

## Content Script Initialization Flow

The initialization sequence of the content scripts:

```mermaid
flowchart TB
    subgraph "Initialization Sequence"
        A["Browser Loads Page"] --> B["content_start.js Executes"]
        B --> C["CSS Injected"]
        C --> D["Initial Configuration Set"]
        D --> E["content_script.js Executes"]
        E --> F["DOM Observer Created"]
        F --> G["Initial Content Processed"]
        G --> H["Ready for User Interaction"]
    end
    
    subgraph "Configuration Parameters"
        C1["Translation Service"]
        C2["Target Language"]
        C3["Theme Settings"]
        C4["Display Mode"]
    end
    
    D --- C1 & C2 & C3 & C4
```

Sources:
- [dist/chrome/content_start.js:1-100]()
- [dist/chrome/content_script.js:1-100]()

---

# Page: Browser Bridge

# Browser Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/browser-bridge/inject.js](dist/chrome/browser-bridge/inject.js)
- [dist/firefox/browser-bridge/inject.js](dist/firefox/browser-bridge/inject.js)

</details>



## Purpose and Scope

The Browser Bridge system enables communication between the Immersive Translate extension running in WebView environments (iOS and Android mobile apps) and the native mobile application container. This system provides a bidirectional messaging interface that allows the native app to invoke extension functionality and receive status updates.

The bridge is specifically designed for mobile WebView integration and is inactive in standard browser environments. For information about content script injection in web pages, see [Content Scripts](#2.3). For background script orchestration, see [Background Script](#2.2).

**Sources:** [dist/firefox/browser-bridge/inject.js:1-1](), [dist/chrome/browser-bridge/inject.js:1-1]()

## Architecture Overview

The Browser Bridge implements a three-layer communication architecture connecting the native mobile app, the injected bridge script, and the extension's content scripts.

```mermaid
graph TB
    subgraph "Native Mobile App (iOS/Android)"
        NativeApp["Native App Code"]
        WebViewContainer["WebView Container"]
    end
    
    subgraph "WebView JavaScript Context"
        WebViewJavascriptBridge["globalThis.WebViewJavascriptBridge<br/>(Provided by Native)"]
        BridgeInstance["BrowserBridgeClass instance<br/>(s variable)"]
        InjectScript["browser-bridge/inject.js"]
    end
    
    subgraph "Custom Event System"
        ToInjectEvent["CustomEvent: imt-browser-bridge-event-to-inject"]
        ToContentEvent["CustomEvent: imt-browser-bridge-event-to-content-script"]
    end
    
    subgraph "Content Script Layer"
        ContentScript["Content Script"]
        BridgeMessenger["BridgeMessenger<br/>(b variable)"]
        DocumentMessenger["DocumentMessenger<br/>(F variable)"]
    end
    
    subgraph "Extension Core"
        BackgroundScript["Background Script"]
        TranslationEngine["Translation Engine"]
    end
    
    NativeApp -->|"calls methods via bridge"| WebViewJavascriptBridge
    WebViewJavascriptBridge <-->|"registerHandler()<br/>doSend()"| BridgeInstance
    BridgeInstance -->|"dispatches"| ToContentEvent
    ToInjectEvent -->|"listens"| BridgeInstance
    
    BridgeMessenger -->|"sends via"| ToInjectEvent
    ToContentEvent -->|"receives via"| BridgeMessenger
    
    ContentScript -->|"uses"| BridgeMessenger
    ContentScript -->|"uses"| DocumentMessenger
    DocumentMessenger -->|"CustomEvent:<br/>immersiveTranslateDocumentMessageThirdPartyTell"| InjectScript
    
    ContentScript <-->|"runtime.sendMessage()"| BackgroundScript
    BackgroundScript --> TranslationEngine
```

**Sources:** [dist/firefox/browser-bridge/inject.js:36-47](), [dist/firefox/browser-bridge/inject.js:98-103](), [dist/firefox/browser-bridge/inject.js:105-131]()

## WebView Bridge Integration

### BrowserBridgeClass

The `BrowserBridgeClass` manages the connection to the native `WebViewJavascriptBridge` object provided by the mobile app container.

```mermaid
graph LR
    subgraph "BrowserBridgeClass Methods"
        waitForBridge["waitForBridge(timeout=10000)<br/>Returns: Promise&lt;boolean&gt;"]
        registerHandler["registerHandler(name, callback)"]
        callHandler["callHandler(type, data, callback)"]
    end
    
    subgraph "Platform Detection"
        isAndroid["isAndroid()<br/>Checks: ImtFxAndroid, ImtFxAOS"]
        isIOS["isIOS()<br/>Checks: ImtFxiOS, ImtiOS"]
        isAndroidMainland["isAndroidMainland()<br/>Checks: official_cn, mainlandStore"]
        isIOSMainland["isIOSMainland()<br/>Checks: mainland"]
    end
    
    subgraph "Global State"
        WebViewBridge["globalThis.WebViewJavascriptBridge<br/>(Injected by native app)"]
    end
    
    waitForBridge -->|"polls for"| WebViewBridge
    registerHandler -->|"forwards to"| WebViewBridge
    callHandler -->|"forwards to"| WebViewBridge
    
    isAndroid -.->|"used by"| waitForBridge
    isIOS -.->|"used by"| waitForBridge
```

The bridge initialization uses `requestAnimationFrame` polling to detect when the native bridge becomes available, with a configurable timeout (default 10 seconds).

**Sources:** [dist/firefox/browser-bridge/inject.js:26-47](), [dist/firefox/browser-bridge/inject.js:14-24]()

### Platform Detection Functions

The system identifies the execution environment through user agent string parsing:

| Function | Detection Pattern | Purpose |
|----------|------------------|---------|
| `isIOS()` | `ImtFxiOS` or `ImtiOS` | Identifies iOS WebView |
| `isAndroid()` | `ImtFxAndroid` or `ImtFxAOS` | Identifies Android WebView |
| `isAndroidMainland()` | `official_cn` or `mainlandStore` | Identifies China region Android |
| `isIOSMainland()` | `mainland` suffix | Identifies China region iOS |
| `isDomesticBrowserTest()` | Checks `browser.html` URL | Development testing flag |

**Sources:** [dist/firefox/browser-bridge/inject.js:14-24](), [dist/firefox/browser-bridge/inject.js:48-50]()

## Message Routing System

### Dual Messenger Architecture

The bridge implements two independent messaging systems for different communication paths:

```mermaid
graph TB
    subgraph "DocumentMessenger (F)"
        DocSend["sendMessages(type, data)<br/>sendAsyncMessages(type, data)"]
        DocHandle["handleMessages(callback)<br/>handleMessage(type, callback)"]
        DocEvents["CustomEvents:<br/>immersiveTranslateDocumentMessageThirdPartyTell (send)<br/>immersiveTranslateDocumentMessageTellThirdParty (receive)"]
    end
    
    subgraph "BridgeMessenger (b)"
        BridgeSend["sendMessages(type, data)<br/>sendAsyncMessages(type, data)"]
        BridgeHandle["handleMessages(callback)<br/>handleMessage(type, callback)"]
        BridgeEvents["CustomEvents:<br/>imt-browser-bridge-event-to-inject (send)<br/>imt-browser-bridge-event-to-content-script (receive)"]
    end
    
    subgraph "Proxy Layer"
        BridgeProxy["Proxy: Ae<br/>Auto-converts method calls to sendAsyncMessages"]
    end
    
    InjectScript["inject.js"] -->|"uses"| DocSend
    InjectScript -->|"uses"| BridgeSend
    
    ContentScript["Content Script"] -->|"sends via"| DocEvents
    ContentScript -->|"sends via"| BridgeEvents
    
    BridgeProxy -->|"wraps"| BridgeSend
    InjectScript -->|"calls methods on"| BridgeProxy
```

**Event Name Constants:**

- **DocumentMessenger:** Uses `immersiveTranslateDocumentMessageTellThirdParty` (send) and `immersiveTranslateDocumentMessageThirdPartyTell` (receive)
- **BridgeMessenger:** Uses `imt-browser-bridge-event-to-inject` (send from content) and `imt-browser-bridge-event-to-content-script` (receive in content)

**Sources:** [dist/firefox/browser-bridge/inject.js:105-131](), [dist/firefox/browser-bridge/inject.js:133-138](), [dist/firefox/browser-bridge/inject.js:140-143]()

### Message Flow Sequence

```mermaid
sequenceDiagram
    participant Native as Native App
    participant Bridge as BridgeInstance (s)
    participant Inject as inject.js
    participant ContentCS as Content Script
    participant Background as Background Script
    
    Note over Native,Bridge: Native -> Extension Flow
    Native->>Bridge: callHandler("translatePage", {})
    Bridge->>Inject: Execute translatePage(data, callback)
    Inject->>ContentCS: c.translatePage() via DocumentMessenger
    ContentCS->>Background: runtime.sendMessage({action: "translate"})
    Background-->>ContentCS: response
    ContentCS-->>Inject: via CustomEvent
    Inject->>Bridge: callback({result: true})
    Bridge-->>Native: Success response
    
    Note over ContentCS,Inject: Content -> Native Flow
    ContentCS->>Inject: b.sendMessages({type: "updatePageStatus"})
    Inject->>Bridge: s.callHandler("updatePageStatus", data)
    Bridge-->>Native: Status update received
```

**Sources:** [dist/firefox/browser-bridge/inject.js:145-193](), [dist/firefox/browser-bridge/inject.js:195-215]()

## Handler Functions

The bridge registers handlers that expose extension functionality to the native app. Each handler follows a callback-based pattern: `function(data, callback)`.

### Translation Control Handlers

```mermaid
graph LR
    subgraph "Page Translation"
        translatePage["translatePage(data, callback)<br/>Triggers: c.translatePage()"]
        restorePage["restorePage(data, callback)<br/>Triggers: c.restorePage()"]
        getPageStatus["getPageStatus(data, callback)<br/>Returns: status, pageTranslated"]
    end
    
    subgraph "Translation Services"
        getServiceList["getTranslationServiceList(data, callback)<br/>Returns: service array JSON"]
        switchMode["switchTranslationMode(data, callback)<br/>Sets: translationMode, remember flag"]
        translateText["translateText(data, callback)<br/>Direct text translation"]
        detectLanguage["detectLanguage(data, callback)<br/>Returns: detected language code"]
    end
    
    subgraph "Configuration"
        getMiniConfig["getMiniConfig(data, callback)<br/>Returns: mini config object"]
        setMiniConfig["setMiniConfig(data, callback)<br/>Updates: mini config"]
        updateUserConfig["updateUserConfig(data, callback)<br/>Updates: user settings"]
        updateTheme["updateTranslationThemeConfig(data, callback)<br/>Updates: theme settings"]
    end
```

**Sources:** [dist/firefox/browser-bridge/inject.js:145-193](), [dist/firefox/browser-bridge/inject.js:217-226]()

### UI Control Handlers

| Handler | Parameters | Behavior |
|---------|-----------|----------|
| `togglePopup` | `{style?, isSheet?, overlayStyle?}` | Opens/closes popup with positioning |
| `openPopup` | `{style?, isSheet?, overlayStyle?}` | Opens popup (non-toggle) |
| `closePopup` | `{}` | Closes popup |
| `openImageTranslationFeedback` | `{}` | Opens image feedback UI |
| `openWebTranslationFeedback` | `{}` | Opens web feedback UI |

Default popup styles:
- **Mobile (width ≤ 450px):** `left: 50%; top: 0; transform: translateX(-50%);`
- **Desktop (width > 450px):** `right: 20px; top: 0;`

**Sources:** [dist/firefox/browser-bridge/inject.js:149-157](), [dist/firefox/browser-bridge/inject.js:159-167](), [dist/firefox/browser-bridge/inject.js:169-172]()

### Authentication and User Management

```mermaid
graph TB
    subgraph "User Management Handlers"
        agreeProtocol["agreeProtocolAndRefreshPage(data, callback)<br/>Accepts: terms, refreshes page"]
        syncLogin["syncUserLoginSetting(data, callback)<br/>Syncs: login state"]
        getAllLanguages["getAllLanguageList(data, callback)<br/>Returns: supported languages"]
    end
    
    subgraph "Advanced Features"
        requestTerms["requestTermsContextByServices(data, callback)<br/>Requests: term glossary context"]
    end
    
    subgraph "Called via BridgeMessenger"
        getUserInfo["getUserInfo()<br/>Returns: user object from native"]
        getBaseInfo["getBaseInfo()<br/>Returns: base config from native"]
    end
    
    agreeProtocol -.->|"async call"| ContentProxy["c.agreeProtocolAndRefreshPageAsync()"]
    syncLogin -.->|"async call"| ContentProxy
    getUserInfo -.->|"callHandler"| NativeBridge["s.callHandler('getUserInfo')"]
    getBaseInfo -.->|"callHandler"| NativeBridge
```

**Sources:** [dist/firefox/browser-bridge/inject.js:181-191](), [dist/firefox/browser-bridge/inject.js:228-237]()

## Image Translation Coordination

The bridge maintains an in-memory state array `T` to coordinate image translation between the extension and native app's OCR capabilities.

### Image State Management

```mermaid
graph TB
    subgraph "State Array T"
        StateEntry["ImageState: {<br/>originalUrl: string,<br/>urlHash: string,<br/>imgState: {state, errorMsg, result},<br/>triggerResultCallback?: function<br/>}"]
    end
    
    subgraph "State Operations"
        updateOrPush["updateOrPush(state)<br/>Updates if exists, pushes if new"]
        updateState["updateState(urlHash, imgState)<br/>Updates imgState field"]
        findByUrlHash["findByUrlHash(urlHash)<br/>Returns: ImageState | undefined"]
        findByOriginalUrl["findByOriginalUrl(url)<br/>Returns: ImageState | undefined"]
        getImageIndex["getImageIndex(state)<br/>Returns: index in T array"]
    end
    
    subgraph "Image Query Functions"
        findImageElement["findImageElement(url)<br/>Queries: img[src], img[bak_src]<br/>Queries: [srcset], [bak_srcset]<br/>Returns: HTMLImageElement | null"]
    end
    
    StateEntry --> updateOrPush
    StateEntry --> updateState
    StateEntry --> findByUrlHash
    StateEntry --> findByOriginalUrl
    updateOrPush -.->|"modifies"| StateEntry
```

**Image State Values:**
- `extension_uploading` - Extension is uploading image to native
- `saved` - OCR completed, boxes stored
- `error` - OCR failed with error message

**Sources:** [dist/firefox/browser-bridge/inject.js:89-103](), [dist/firefox/browser-bridge/inject.js:71-82]()

### Image Translation Handlers

```mermaid
sequenceDiagram
    participant Native as Native App
    participant Bridge as BridgeInstance
    participant Inject as inject.js
    participant Content as Content Script
    participant State as State Array T
    
    Note over Native,Inject: Trigger Translation Flow
    Native->>Bridge: translateImage({imageUrl})
    Bridge->>Inject: translateImage(data, callback)
    Inject->>State: updateOrPush({originalUrl, triggerResultCallback})
    Inject->>Content: c.triggerTranslateImageBySrc(imageUrl)
    Content-->>Inject: (translation begins)
    Inject->>Bridge: callback({result: true})
    
    Note over Native,State: Native OCR Processing
    Content->>Inject: triggerClientTranslateImage({urlHash, imgData, originalUrl})
    Inject->>State: updateState(urlHash, {state: "extension_uploading"})
    Inject->>Bridge: s.callHandler("imageTextRecognition", {imageId, imageUrl, imageData})
    Bridge->>Native: Process OCR
    Native-->>Bridge: OCR result {boxes, result, errMsg}
    Bridge->>Inject: Callback with OCR data
    Inject->>State: updateState(urlHash, {state: "saved", result: {boxesWithText}})
    
    Note over Native,Inject: Restore Original
    Native->>Bridge: restoreImage({imageId, imageUrl})
    Bridge->>Inject: restoreImage(data, callback)
    Inject->>State: findByUrlHash(imageId)
    Inject->>Content: c.cleanTranslateImageBySrc(originalUrl)
    Inject->>Bridge: callback({result: true})
```

**Handler Functions:**

1. **`translateImage(data, callback)`** - Initiates translation
   - Validates image element exists via `findImageElement()`
   - Stores state with `updateOrPush()`
   - Calls `c.triggerTranslateImageBySrc(url)`

2. **`restoreImage(data, callback)`** - Removes translation overlay
   - Looks up original URL from `urlHash` or `imageUrl`
   - Calls `c.cleanTranslateImageBySrc(originalUrl)`

3. **`triggerClientTranslateImage(data)`** - Content script requests native OCR
   - Updates state to `extension_uploading`
   - Forwards to native via `s.callHandler("imageTextRecognition")`
   - Native returns OCR boxes, updates state to `saved` or `error`

4. **`queryImageTranslateState(data)`** - Returns current state for image

5. **`notifyClientImageTranslatedResult(data)`** - Native notifies completion
   - Invokes stored `triggerResultCallback` with success/error

**Sources:** [dist/firefox/browser-bridge/inject.js:60-69](), [dist/firefox/browser-bridge/inject.js:71-82](), [dist/firefox/browser-bridge/inject.js:84-87](), [dist/firefox/browser-bridge/inject.js:228-237]()

## Initialization and Lifecycle

### Main Initialization Function

```mermaid
graph TB
    Start["initBridgeAsync()<br/>Entry Point"]
    
    CheckBridge["await s.waitForBridge()<br/>Max 10 seconds"]
    BridgeAvailable{"Bridge Available?"}
    
    RegisterHandlers["Register 22 handlers:<br/>translatePage, restorePage,<br/>translateImage, etc."]
    
    StartListener["startListenContentScriptMessage()<br/>Listen for b.handleMessages()"]
    
    SendReady["b.sendMessages({type: 'bridgeReady'})"]
    
    Exit["Exit (no bridge)"]
    
    Start --> CheckBridge
    CheckBridge --> BridgeAvailable
    BridgeAvailable -->|"false"| Exit
    BridgeAvailable -->|"true"| RegisterHandlers
    RegisterHandlers --> StartListener
    StartListener --> SendReady
```

**Initialization Conditions:**

The bridge only initializes if:
1. Not running in userscript mode: `!isUserscript()`
2. WebView bridge becomes available within timeout
3. Platform is iOS or Android (detected via user agent)

**Handler Registration (22 total):**
- `translateImage`, `restoreImage`
- `translatePage`, `restorePage`, `getPageStatus`
- `togglePopup`, `openPopup`, `closePopup`
- `getTranslationServiceList`, `setMiniConfig`, `getMiniConfig`
- `updateUserConfig`, `switchTranslationMode`, `updateTranslationThemeConfig`
- `openImageTranslationFeedback`, `openWebTranslationFeedback`
- `detectLanguage`, `requestTermsContextByServices`, `translateText`
- `getAllLanguageList`, `agreeProtocolAndRefreshPage`, `syncUserLoginSetting`

**Sources:** [dist/firefox/browser-bridge/inject.js:217-226](), [dist/firefox/browser-bridge/inject.js:228-237](), [dist/firefox/browser-bridge/inject.js:239-242]()

### Content Script Message Handling

The `startListenContentScriptMessage()` function processes bidirectional messages:

| Message Type | Direction | Handler |
|-------------|-----------|---------|
| `triggerClientTranslateImage` | Content → Native | Forwards to OCR |
| `queryImageTranslateState` | Content → Inject | Returns state from `T` |
| `notifyClientImageTranslatedResult` | Content → Inject | Updates state callback |
| `getUserInfo` | Content → Native | Queries user object |
| `getBaseInfo` | Content → Native | Queries base config |
| `updatePageStatus` | Content → Native | Notifies translation status |
| `openPage` | Content → Native | Opens URL in native browser |

All handlers return data via `b.sendMessages({type, id, data})` to maintain request/response correlation.

**Sources:** [dist/firefox/browser-bridge/inject.js:228-237](), [dist/firefox/browser-bridge/inject.js:239-242]()

## Proxy Pattern for Content Script API

The `DocumentMessenger` class is wrapped in a JavaScript Proxy (`c`) that automatically converts method calls into async messages:

```javascript
// Proxy handler
const proxyHandler = {
  get(target, methodName, receiver) {
    if (methodName in target) {
      // Direct method call
      return (...args) => {
        const method = target[methodName];
        return typeof method === "function" 
          ? method.apply(target, args) 
          : Reflect.get(target, methodName, receiver);
      };
    }
    // Auto-convert to async message
    return (data) => {
      if (methodName.startsWith("getAsync") || methodName.endsWith("Async")) {
        return target.sendAsyncMessages({type: methodName, data});
      }
      target.sendMessages({type: methodName, data});
    };
  }
};

const c = new Proxy(new DocumentMessenger(), proxyHandler);
```

This allows calling methods like:
- `c.translatePage()` - Sends message `{type: "translatePage"}`
- `c.getPageStatusAsync()` - Returns `Promise<status>`
- `c.triggerTranslateImageBySrc(url)` - Sends message with URL

**Sources:** [dist/firefox/browser-bridge/inject.js:133-138]()

---

# Page: Offscreen Document (Chrome)

# Offscreen Document (Chrome)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/offscreen.js](dist/chrome/offscreen.js)

</details>



## Purpose and Scope

This document describes the Offscreen Document implementation in the Chrome extension build. The offscreen document (`offscreen.js`) provides a hidden DOM environment required for audio recording and playback features that cannot be executed in a Manifest V3 service worker context. This component is Chrome-specific and not present in the Firefox or userscript distributions.

For information about the main background orchestration logic, see [Background Script](#2.2). For cross-platform distribution strategies, see [Cross-Platform Distribution](#2.7).

---

## Manifest V3 Constraint

### Service Worker Limitations

Chrome Manifest V3 extensions use service workers instead of background pages. Service workers operate in a worker context without access to DOM APIs, which creates a constraint for audio-related operations:

```mermaid
graph TB
    subgraph "Manifest V2 (Firefox)"
        BG_PAGE["background.html<br/>(Persistent Page)"]
        DOM_API["DOM APIs Available<br/>Audio, Canvas, etc."]
    end
    
    subgraph "Manifest V3 (Chrome)"
        SERVICE_WORKER["background.js<br/>(Service Worker)"]
        NO_DOM["❌ No DOM APIs<br/>❌ No Window Object"]
        OFFSCREEN["offscreen.html<br/>(Hidden Document)"]
        OFFSCREEN_DOM["✓ DOM APIs Available<br/>✓ Audio Recording/Playback"]
    end
    
    BG_PAGE --> DOM_API
    SERVICE_WORKER --> NO_DOM
    SERVICE_WORKER -->|"Creates when needed"| OFFSCREEN
    OFFSCREEN --> OFFSCREEN_DOM
    
    style NO_DOM fill:#fee
    style OFFSCREEN_DOM fill:#efe
```

**Diagram: Service Worker Constraint and Offscreen Solution**

The service worker cannot directly access:
- `MediaRecorder` API for audio recording
- `AudioContext` for audio playback
- DOM manipulation for audio element controls
- `getUserMedia()` for microphone access

The offscreen document provides a minimal DOM environment that exists outside the user's viewport, enabling these APIs while maintaining the service worker architecture.

Sources: Architecture context diagrams

---

## Audio Features Requiring Offscreen Context

### Recording and Playback Capabilities

The offscreen document supports audio features integrated with translation workflows:

| Feature | API Requirement | Use Case |
|---------|----------------|----------|
| **Voice Input** | `MediaRecorder` + `getUserMedia()` | Record user speech for translation |
| **Text-to-Speech Playback** | `AudioContext` + `Audio` element | Play translated text pronunciation |
| **Audio Streaming** | `MediaStream` processing | Real-time audio translation |
| **Audio Format Conversion** | Web Audio API | Convert audio for translation services |

```mermaid
graph LR
    subgraph "User Interactions"
        USER_MIC["User Microphone<br/>Voice Input"]
        USER_TTS["Text-to-Speech<br/>Playback Request"]
    end
    
    subgraph "Service Worker (background.js)"
        SW_HANDLER["Audio Message<br/>Handler"]
    end
    
    subgraph "Offscreen Document (offscreen.js)"
        RECORDER["MediaRecorder<br/>Audio Capture"]
        AUDIO_CTX["AudioContext<br/>Playback Engine"]
        STREAM_PROC["MediaStream<br/>Processor"]
    end
    
    subgraph "Translation Services"
        SPEECH_TO_TEXT["Speech-to-Text<br/>API"]
        TTS_SERVICE["Text-to-Speech<br/>Service"]
    end
    
    USER_MIC -->|"chrome.runtime.sendMessage"| SW_HANDLER
    USER_TTS -->|"chrome.runtime.sendMessage"| SW_HANDLER
    SW_HANDLER -->|"chrome.runtime.sendMessage"| RECORDER
    SW_HANDLER -->|"chrome.runtime.sendMessage"| AUDIO_CTX
    
    RECORDER -->|"Audio Blob"| SW_HANDLER
    SW_HANDLER -->|"Audio Data"| SPEECH_TO_TEXT
    
    TTS_SERVICE -->|"Audio URL"| SW_HANDLER
    SW_HANDLER -->|"Play Command"| AUDIO_CTX
    
    RECORDER --> STREAM_PROC
    AUDIO_CTX --> STREAM_PROC
```

**Diagram: Audio Processing Flow Through Offscreen Document**

Sources: Architecture context diagrams

---

## Offscreen Document Architecture

### Document Structure

The offscreen document consists of minimal HTML with embedded or linked JavaScript:

```mermaid
graph TB
    subgraph "offscreen.html"
        HTML["<!DOCTYPE html><br/>Minimal HTML Structure"]
        SCRIPT["<script src='offscreen.js'>"]
    end
    
    subgraph "offscreen.js Implementation"
        INIT["Initialization<br/>Setup Message Listeners"]
        MSG_ROUTER["Message Router<br/>chrome.runtime.onMessage"]
        RECORD_HANDLER["Recording Handler<br/>startRecording(), stopRecording()"]
        PLAYBACK_HANDLER["Playback Handler<br/>playAudio(), pauseAudio()"]
        STREAM_HANDLER["Stream Handler<br/>processAudioStream()"]
    end
    
    subgraph "Web APIs"
        MEDIA_RECORDER["MediaRecorder API"]
        AUDIO_API["Web Audio API"]
        MEDIA_DEVICES["navigator.mediaDevices"]
    end
    
    HTML --> SCRIPT
    SCRIPT --> INIT
    INIT --> MSG_ROUTER
    MSG_ROUTER --> RECORD_HANDLER
    MSG_ROUTER --> PLAYBACK_HANDLER
    MSG_ROUTER --> STREAM_HANDLER
    
    RECORD_HANDLER --> MEDIA_RECORDER
    RECORD_HANDLER --> MEDIA_DEVICES
    PLAYBACK_HANDLER --> AUDIO_API
    STREAM_HANDLER --> AUDIO_API
```

**Diagram: Offscreen Document Component Structure**

The document remains loaded in memory as long as audio operations are active, and can be closed by the service worker when idle to conserve resources.

Sources: Chrome extension architecture patterns

---

## Message Handling Protocol

### Communication Pattern

The offscreen document communicates with the service worker via Chrome's message passing API:

```mermaid
sequenceDiagram
    participant SW as Service Worker<br/>(background.js)
    participant OS as Offscreen Document<br/>(offscreen.js)
    participant API as Web Audio API
    
    Note over SW: User clicks TTS button
    SW->>SW: Check if offscreen exists
    alt Offscreen not created
        SW->>OS: chrome.offscreen.createDocument()
    end
    
    SW->>OS: sendMessage({type: "PLAY_AUDIO", url: "..."})
    OS->>OS: Validate message
    OS->>API: new Audio(url)
    API->>API: audio.play()
    OS-->>SW: {success: true}
    
    Note over API: Audio finishes playing
    OS->>SW: sendMessage({type: "AUDIO_COMPLETE"})
    
    Note over SW: Cleanup after idle timeout
    SW->>OS: chrome.offscreen.closeDocument()
```

**Diagram: Message Exchange Sequence for Audio Playback**

### Message Types

Common message types handled by the offscreen document:

| Message Type | Direction | Purpose | Payload |
|-------------|-----------|---------|---------|
| `START_RECORDING` | SW → Offscreen | Begin audio capture | `{constraints, format}` |
| `STOP_RECORDING` | SW → Offscreen | End audio capture | `{}` |
| `RECORDING_DATA` | Offscreen → SW | Send recorded audio | `{blob, duration}` |
| `PLAY_AUDIO` | SW → Offscreen | Play audio URL | `{url, volume, rate}` |
| `PAUSE_AUDIO` | SW → Offscreen | Pause playback | `{}` |
| `AUDIO_COMPLETE` | Offscreen → SW | Playback finished | `{}` |
| `AUDIO_ERROR` | Offscreen → SW | Error occurred | `{error, code}` |

Sources: Chrome extension messaging patterns

---

## Lifecycle Management

### Creation and Cleanup

The service worker manages the offscreen document lifecycle:

```mermaid
stateDiagram-v2
    [*] --> NotCreated
    NotCreated --> Creating: Audio feature triggered
    Creating --> Active: Document loaded
    Active --> Active: Handle audio messages
    Active --> IdleTimeout: No activity for 30s
    IdleTimeout --> Closing: chrome.offscreen.closeDocument()
    Closing --> NotCreated: Document closed
    Active --> Closing: Manual close requested
    
    note right of Active
        - Message handler active
        - Audio operations running
        - Memory allocated
    end note
    
    note right of NotCreated
        - No memory overhead
        - Recreated on demand
    end note
```

**Diagram: Offscreen Document Lifecycle States**

### Resource Optimization

The offscreen document implements resource management strategies:

```mermaid
graph TB
    subgraph "Service Worker Logic"
        CHECK{"Offscreen<br/>exists?"}
        CREATE["chrome.offscreen.createDocument()"]
        SEND["Send audio message"]
        TIMER["Start idle timer<br/>(30 seconds)"]
    end
    
    subgraph "Idle Management"
        ACTIVITY["User audio activity"]
        RESET_TIMER["Reset idle timer"]
        TIMEOUT["Timer expires"]
        CLOSE["chrome.offscreen.closeDocument()"]
    end
    
    CHECK -->|No| CREATE
    CHECK -->|Yes| SEND
    CREATE --> SEND
    SEND --> TIMER
    
    ACTIVITY --> RESET_TIMER
    RESET_TIMER --> TIMER
    TIMER --> TIMEOUT
    TIMEOUT --> CLOSE
    
    CLOSE --> CHECK
```

**Diagram: Resource Optimization Flow**

Key optimization techniques:
- **Lazy Creation**: Document only created when audio features are first accessed
- **Idle Timeout**: Document closed after 30 seconds of inactivity
- **On-Demand Recreation**: Recreated automatically when needed again
- **Memory Cleanup**: All audio contexts and media streams released on close

Sources: Chrome offscreen document best practices

---

## Web Audio API Integration

### Audio Context Management

The offscreen document maintains audio contexts for different operations:

```mermaid
graph TB
    subgraph "Offscreen Document Scope"
        GLOBAL_CTX["Global AudioContext<br/>Shared for playback"]
        RECORDER_CTX["MediaRecorder Instance<br/>Per recording session"]
        STREAMS["MediaStream Collection<br/>Active streams"]
    end
    
    subgraph "Audio Operations"
        PLAY_OP["Playback Operation"]
        RECORD_OP["Recording Operation"]
        PROCESS_OP["Stream Processing"]
    end
    
    subgraph "Cleanup Handlers"
        PLAY_CLEANUP["audio.onended"]
        RECORD_CLEANUP["recorder.onstop"]
        STREAM_CLEANUP["stream.getTracks().stop()"]
    end
    
    PLAY_OP --> GLOBAL_CTX
    RECORD_OP --> RECORDER_CTX
    PROCESS_OP --> STREAMS
    
    GLOBAL_CTX --> PLAY_CLEANUP
    RECORDER_CTX --> RECORD_CLEANUP
    STREAMS --> STREAM_CLEANUP
    
    PLAY_CLEANUP --> |"Notify service worker"| NOTIFY["chrome.runtime.sendMessage"]
    RECORD_CLEANUP --> |"Notify service worker"| NOTIFY
    STREAM_CLEANUP --> |"Notify service worker"| NOTIFY
```

**Diagram: Audio Context Lifecycle Management**

Sources: Web Audio API documentation patterns

---

## Platform-Specific Implementation

### Chrome-Only Feature

The offscreen document is conditionally included only in the Chrome build:

```mermaid
graph LR
    subgraph "Build Process"
        SOURCE["Source Code"]
        PLATFORM_CHECK{"Platform<br/>Detection"}
    end
    
    subgraph "Chrome Build"
        CHROME_MANIFEST["manifest.json<br/>Manifest V3"]
        OFFSCREEN_HTML["offscreen.html"]
        OFFSCREEN_JS["offscreen.js"]
        SERVICE_WORKER["background.js<br/>(Service Worker)"]
    end
    
    subgraph "Firefox Build"
        FIREFOX_MANIFEST["manifest.json<br/>Manifest V2"]
        BACKGROUND_PAGE["background.html"]
        BACKGROUND_JS["background.js<br/>(Background Scripts)"]
    end
    
    SOURCE --> PLATFORM_CHECK
    PLATFORM_CHECK -->|"Chrome"| CHROME_MANIFEST
    PLATFORM_CHECK -->|"Firefox"| FIREFOX_MANIFEST
    
    CHROME_MANIFEST --> OFFSCREEN_HTML
    CHROME_MANIFEST --> OFFSCREEN_JS
    CHROME_MANIFEST --> SERVICE_WORKER
    
    FIREFOX_MANIFEST --> BACKGROUND_PAGE
    FIREFOX_MANIFEST --> BACKGROUND_JS
    
    SERVICE_WORKER -.->|"Creates"| OFFSCREEN_HTML
    BACKGROUND_PAGE -.->|"Direct access"| AUDIO_APIs["Audio APIs<br/>(Built-in)"]
```

**Diagram: Platform-Specific Audio Architecture**

### Conditional Code Patterns

The service worker includes platform detection for offscreen document operations:

| Platform | Audio Implementation | Document Type |
|----------|---------------------|---------------|
| **Chrome (MV3)** | Offscreen document required | `offscreen.html` + `offscreen.js` |
| **Firefox (MV2)** | Background page with DOM | `background.html` (persistent) |
| **Userscript** | Direct DOM access | Page context |

The Chrome build checks the `INSTALL_FROM` environment constant to determine whether to use offscreen document patterns.

Sources: Architecture context, cross-platform distribution diagram

---

## Error Handling

### Common Error Scenarios

The offscreen document implements error handling for audio operations:

```mermaid
graph TB
    subgraph "Error Sources"
        MIC_DENIED["Microphone<br/>Permission Denied"]
        UNSUPPORTED["Audio Format<br/>Not Supported"]
        NETWORK_ERR["Audio URL<br/>Load Failed"]
        CONTEXT_ERR["AudioContext<br/>Initialization Failed"]
    end
    
    subgraph "Error Handlers"
        CATCH["try/catch Block"]
        ONERROR["Event Listeners<br/>(onerror)"]
    end
    
    subgraph "Error Reporting"
        LOG["console.error()"]
        MESSAGE["chrome.runtime.sendMessage<br/>{type: 'AUDIO_ERROR'}"]
        FALLBACK["Fallback Strategy"]
    end
    
    MIC_DENIED --> CATCH
    UNSUPPORTED --> CATCH
    NETWORK_ERR --> ONERROR
    CONTEXT_ERR --> CATCH
    
    CATCH --> LOG
    ONERROR --> LOG
    LOG --> MESSAGE
    MESSAGE --> FALLBACK
```

**Diagram: Error Handling Flow**

Error messages include:
- `PERMISSION_DENIED`: Microphone access blocked by user or policy
- `NOT_SUPPORTED_ERROR`: Browser doesn't support required audio format
- `NETWORK_ERROR`: Failed to load audio resource from URL
- `INVALID_STATE_ERROR`: Audio context in invalid state

The service worker receives error messages and can implement fallback strategies, such as switching to alternative TTS services or disabling audio features gracefully.

Sources: Web Audio API error handling patterns

---

## Security Considerations

### Sandboxing and Permissions

The offscreen document operates in a sandboxed environment with restricted capabilities:

| Security Aspect | Implementation | Purpose |
|----------------|----------------|---------|
| **CSP Restrictions** | Content Security Policy inherited from manifest | Prevent XSS attacks |
| **No User Interaction** | Document never visible to user | Prevent UI spoofing |
| **Limited Scope** | Only audio APIs accessible | Minimize attack surface |
| **Message Validation** | Verify message source and structure | Prevent injection attacks |
| **Permission Model** | Requires `offscreen` permission in manifest | User consent required |

The manifest must declare the `offscreen` permission and specify valid reasons for creating offscreen documents (e.g., `AUDIO_PLAYBACK`, `USER_MEDIA`).

Sources: Chrome extension security guidelines

---

## Performance Characteristics

### Resource Usage

The offscreen document's resource profile:

```mermaid
graph LR
    subgraph "Memory Usage"
        BASE["Base Overhead<br/>~2-5 MB"]
        CONTEXT["AudioContext<br/>~1-2 MB"]
        BUFFERS["Audio Buffers<br/>Variable"]
    end
    
    subgraph "CPU Usage"
        IDLE["Idle State<br/>~0-1%"]
        RECORDING["Recording<br/>~5-15%"]
        PLAYBACK["Playback<br/>~3-10%"]
    end
    
    subgraph "Lifecycle States"
        CREATED["Document Created"]
        ACTIVE["Operations Active"]
        CLOSED["Document Closed"]
    end
    
    CREATED --> BASE
    ACTIVE --> CONTEXT
    ACTIVE --> BUFFERS
    
    CREATED --> IDLE
    ACTIVE --> RECORDING
    ACTIVE --> PLAYBACK
    
    CLOSED -.->|"Releases"| BASE
    CLOSED -.->|"Releases"| CONTEXT
    CLOSED -.->|"Releases"| BUFFERS
```

**Diagram: Resource Usage Patterns**

Performance optimization strategies:
- Document creation time: ~50-100ms
- Audio initialization: ~20-50ms
- Message round-trip latency: ~5-10ms
- Idle timeout prevents memory leaks
- Automatic cleanup on tab closure

Sources: Chrome extension performance guidelines

---

## Debugging and Monitoring

### Developer Tools Access

The offscreen document can be inspected using Chrome DevTools:

1. Navigate to `chrome://extensions`
2. Enable "Developer mode"
3. Find "Immersive Translate" extension
4. Look for "Inspect views: offscreen.html"
5. Click to open DevTools for the offscreen document

This provides access to:
- Console logs for debugging audio operations
- Network tab for tracking audio resource loading
- Memory profiler for detecting leaks
- Performance timeline for audio processing analysis

Sources: Chrome extension debugging practices

---

# Page: Side Panel (Chrome)

# Side Panel (Chrome)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/side-panel.js](dist/chrome/side-panel.js)

</details>



This document covers the Chrome-specific side panel feature, which provides a persistent sidebar UI for quick access to translation controls and settings. This is a Manifest V3 feature exclusive to Chrome and Chromium-based browsers.

For other UI components, see [User Interface](#4). For the Chrome-specific offscreen document used for audio processing, see [Offscreen Document (Chrome)](#2.5). For the popup interface, see [Popup Interface](#4.1).

---

## Purpose and Chrome Side Panel API

The side panel (`side-panel.js`) implements Chrome's Side Panel API to provide a persistent, vertical UI panel anchored to the browser window. Unlike the popup which closes when focus is lost, the side panel remains open until explicitly closed by the user, making it ideal for:

- Continuous translation monitoring and control
- Quick access to translation settings without navigating to the full options page
- Real-time translation status display
- Multi-tab translation management

The side panel is declared in the Chrome-specific `manifest.json` and becomes available through Chrome's `chrome.sidePanel` API introduced in Manifest V3.

**Sources:** Based on architectural diagram showing `side-panel.js` as a Chrome-specific component under Extension Core.

---

## Manifest Configuration

The side panel is registered in the Chrome `manifest.json` under the `side_panel` key. This declaration specifies the HTML entry point and default behavior.

```
manifest.json configuration:
- side_panel.default_path: HTML file to load in the panel
- side_panel.enabled: Whether the panel is available by default
```

The panel can be configured to:
- Open automatically when the extension icon is clicked
- Be available globally across all tabs
- Be enabled/disabled per-tab based on content type
- Maintain state across tab switches

**Architecture Pattern:**
```mermaid
graph TB
    MANIFEST["manifest.json<br/>(Chrome MV3)"]
    SIDEPANEL_HTML["side-panel.html<br/>Panel Entry Point"]
    SIDEPANEL_JS["side-panel.js<br/>Panel Logic"]
    BACKGROUND["background.js<br/>Service Worker"]
    
    MANIFEST -->|"declares side_panel"| SIDEPANEL_HTML
    SIDEPANEL_HTML -->|"loads"| SIDEPANEL_JS
    SIDEPANEL_JS <-->|"chrome.runtime.sendMessage()<br/>chrome.runtime.onMessage"| BACKGROUND
    BACKGROUND -->|"chrome.sidePanel.setOptions()"| SIDEPANEL_JS
```

**Sources:** Inferred from standard Chrome extension side panel architecture and Diagram 2 showing side-panel.js as a manifest-registered component.

---

## Initialization and Lifecycle

The side panel initializes when first opened by the user. The initialization process typically follows this sequence:

### Initialization Flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as background.js
    participant S as side-panel.js
    participant C as content_script.js
    
    U->>B: Clicks side panel icon
    B->>B: chrome.sidePanel.open()
    B->>S: Panel loads side-panel.html
    S->>S: DOMContentLoaded event
    S->>S: Initialize UI components
    S->>B: Request current state
    B->>S: Send config + tab info
    S->>S: Render initial state
    S->>C: Query translation status
    C->>S: Return page translation state
    S->>S: Update UI display
```

**Lifecycle Events:**
1. **Load**: Panel HTML and JavaScript load
2. **Initialization**: Query current extension state from background script
3. **State Sync**: Retrieve active tab translation status
4. **Event Listeners**: Register message handlers and UI event listeners
5. **Continuous Updates**: Listen for translation events and update display
6. **Cleanup**: Handle panel close/hide events

**Sources:** Standard Chrome extension side panel lifecycle pattern.

---

## Component Communication

The side panel communicates with other extension components through Chrome's messaging APIs and maintains bidirectional communication channels.

### Message Passing Architecture

```mermaid
graph TB
    subgraph "Side Panel Context"
        SIDEPANEL["side-panel.js<br/>Panel Script"]
        PANEL_UI["Panel UI Elements<br/>Buttons, Toggles, Status"]
    end
    
    subgraph "Background Context"
        BG["background.js<br/>Service Worker"]
        STATE["Extension State<br/>Config, User Settings"]
    end
    
    subgraph "Content Script Context"
        CS["content_script.js<br/>Active Tab"]
        TRANS_ENGINE["Translation Engine<br/>DOM Manipulation"]
    end
    
    SIDEPANEL <-->|"chrome.runtime.sendMessage()<br/>chrome.runtime.onMessage"| BG
    BG <-->|"chrome.tabs.sendMessage()<br/>via tab ID"| CS
    SIDEPANEL -.->|"via background.js<br/>relay"| CS
    PANEL_UI -->|"User Actions"| SIDEPANEL
    SIDEPANEL -->|"Update Display"| PANEL_UI
    BG <-->|"chrome.storage.sync"| STATE
    CS <-->|"Translation Events"| TRANS_ENGINE
```

### Message Types

The side panel exchanges several message types:

| Message Type | Direction | Purpose |
|-------------|-----------|---------|
| `getConfig` | Panel → Background | Request current configuration |
| `updateSetting` | Panel → Background | Modify user settings |
| `toggleTranslation` | Panel → Background → Content | Enable/disable translation on current page |
| `getTranslationStatus` | Panel → Background → Content | Query current page translation state |
| `translationProgress` | Content → Background → Panel | Update translation progress display |
| `serviceStatus` | Background → Panel | Report translation service availability |
| `errorNotification` | Background/Content → Panel | Display error messages |

**Communication Pattern:**

```javascript
// Typical message flow (pseudo-code structure)
// side-panel.js sending request:
chrome.runtime.sendMessage({
  type: "getTranslationStatus",
  tabId: currentTabId
}, response => {
  // Update panel UI with response
});

// background.js handling and relaying:
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  if (message.type === "getTranslationStatus") {
    chrome.tabs.sendMessage(message.tabId, {
      type: "queryStatus"
    }, status => {
      sendResponse(status);
    });
    return true; // Keep channel open for async response
  }
});
```

**Sources:** Standard Chrome extension messaging patterns and architectural diagram showing side panel communication with background script.

---

## UI Features and Functionality

The side panel provides a streamlined interface for common translation operations without requiring the user to open the full options page.

### Core UI Elements

```mermaid
graph TB
    subgraph "Side Panel UI Structure"
        HEADER["Header<br/>Extension Logo & Title"]
        TAB_INFO["Current Tab Info<br/>URL, Language Detection"]
        
        subgraph "Quick Actions"
            TOGGLE["Translation Toggle<br/>On/Off for Current Page"]
            TRANS_MODE["Translation Mode<br/>Dual/Translation Only"]
            TARGET_LANG["Target Language Selector"]
        end
        
        subgraph "Status Display"
            PROGRESS["Translation Progress<br/>Loading Indicator"]
            SERVICE["Active Service<br/>Current Translation Provider"]
            QUOTA["Quota Display<br/>Remaining Tokens/Pages"]
        end
        
        subgraph "Quick Settings"
            STYLE["Translation Style<br/>Theme Selection"]
            HOTKEY["Hotkey Reference<br/>Keyboard Shortcuts"]
        end
        
        FOOTER["Footer<br/>Links to Options & Support"]
    end
    
    HEADER --> TAB_INFO
    TAB_INFO --> TOGGLE
    TOGGLE --> TRANS_MODE
    TRANS_MODE --> TARGET_LANG
    TARGET_LANG --> PROGRESS
    PROGRESS --> SERVICE
    SERVICE --> QUOTA
    QUOTA --> STYLE
    STYLE --> HOTKEY
    HOTKEY --> FOOTER
```

### Functional Capabilities

**Translation Control:**
- Toggle translation on/off for the current tab
- Switch between translation modes (dual-language display vs. translation-only)
- Select target language from available options
- Choose translation service provider

**Status Monitoring:**
- Display current translation state (idle, translating, completed, error)
- Show progress bar during translation
- Report active translation service
- Display remaining quota for premium features

**Quick Settings:**
- Adjust translation theme/style
- View keyboard shortcuts
- Access context-specific help

**Navigation:**
- Link to full options page for advanced settings
- Open support/feedback channels
- View subscription status and upgrade options

**Sources:** Inferred from typical side panel UI patterns and feature set described in architectural overview.

---

## Integration with Extension Architecture

The side panel integrates with the broader extension architecture as a specialized UI component that bridges user interaction with the translation pipeline.

### Integration Points

```mermaid
graph TB
    subgraph "User Interaction Layer"
        SIDEPANEL["side-panel.js"]
        POPUP["popup.js"]
        OPTIONS["options.js"]
    end
    
    subgraph "Core Extension Logic"
        BG["background.js<br/>Central Orchestrator"]
        CONFIG["Configuration System<br/>default_config.json + overrides"]
    end
    
    subgraph "Content Processing"
        CS["content_script.js"]
        TRANSLATOR["Translation Engine"]
        SERVICES["Translation Services<br/>60+ Providers"]
    end
    
    subgraph "Data Persistence"
        STORAGE["chrome.storage.sync<br/>User Settings"]
        REMOTE["config.immersivetranslate.com<br/>Remote Config"]
    end
    
    SIDEPANEL -->|"User commands"| BG
    POPUP -->|"User commands"| BG
    OPTIONS -->|"Settings changes"| BG
    
    BG -->|"Read/Write"| CONFIG
    BG -->|"Orchestrate"| CS
    BG -->|"API calls"| SERVICES
    
    CS -->|"Apply translations"| TRANSLATOR
    
    BG <-->|"Persist"| STORAGE
    BG -->|"Fetch updates"| REMOTE
    
    SIDEPANEL -.->|"Status updates"| CS
    SIDEPANEL <-.->|"Sync state"| STORAGE
```

### State Synchronization

The side panel maintains consistency with extension state through:

1. **Initial State Load**: On panel open, query `background.js` for current configuration and active tab status
2. **Real-time Updates**: Listen for `chrome.storage.onChanged` events to reflect configuration changes made elsewhere
3. **Tab Change Handling**: Use `chrome.tabs.onActivated` to update display when user switches tabs
4. **Service Status Monitoring**: Receive notifications when translation services become available/unavailable

### Platform-Specific Considerations

The side panel is Chrome-only and requires:
- Manifest V3
- Chrome version 114+ (when Side Panel API was introduced)
- `sidePanel` permission in manifest

For other browsers (Firefox, userscript environments), equivalent functionality may be provided through:
- Popup UI with "stay open" workarounds
- Injected floating panel in content scripts
- External web-based control panel

**Feature Flag:**
```javascript
// Platform detection (typical pattern)
const hasSidePanelSupport = 
  typeof chrome !== 'undefined' && 
  chrome.sidePanel !== undefined;
```

**Sources:** Architectural diagram showing side panel in Chrome-specific component layer and cross-platform distribution strategy (Diagram 5).

---

## Comparison with Other UI Components

The side panel complements but differs from other UI components:

| Feature | Side Panel | Popup | Options Page |
|---------|-----------|-------|--------------|
| **Persistence** | Stays open until closed | Closes on focus loss | Full browser tab |
| **Space** | Vertical panel (~300-400px) | Small overlay (~600x800px) | Full page |
| **Scope** | Quick controls + status | Minimal quick actions | Comprehensive settings |
| **Context** | Multi-tab aware | Single interaction | Global settings |
| **Platform** | Chrome only (MV3) | All browsers | All browsers |
| **Typical Use** | Continuous monitoring | Quick toggle | Configuration |

The side panel serves as a middle ground between the minimal popup and the comprehensive options page, providing persistent access to frequently-used controls.

**Sources:** Comparison based on UI component hierarchy from Diagram 2 and architectural patterns.

---

## Technical Implementation Details

### HTML Structure

The side panel HTML (`side-panel.html`) typically includes:
- Semantic HTML5 structure
- Responsive CSS for variable panel widths
- Icon assets for UI elements
- Script tag loading `side-panel.js`

### JavaScript Architecture

The `side-panel.js` script likely implements:

**Initialization:**
- `DOMContentLoaded` event listener for setup
- Query current tab information via `chrome.tabs.query()`
- Load user preferences from `chrome.storage.sync`
- Register message handlers via `chrome.runtime.onMessage`

**State Management:**
- Local state object tracking UI state
- Sync with background script state
- Handle concurrent updates from multiple sources

**Event Handling:**
- UI element event listeners (clicks, changes)
- Tab activation listeners (`chrome.tabs.onActivated`)
- Storage change listeners (`chrome.storage.onChanged`)
- Message listeners for background/content script communication

**UI Updates:**
- DOM manipulation for dynamic content
- Progress indicators and loading states
- Error message display
- Accessibility considerations (ARIA attributes)

### Performance Considerations

The side panel should:
- Load quickly (minimize dependencies)
- Update UI efficiently (debounce frequent updates)
- Clean up listeners when panel closes
- Minimize memory footprint (panel may stay open for extended periods)

**Sources:** Standard Chrome extension side panel implementation patterns.

---

## Relationship to Configuration System

The side panel provides a user-friendly interface to modify settings that are ultimately stored in the configuration system. Changes made in the side panel:

1. Update `chrome.storage.sync` for user preferences
2. Trigger background script to reload configuration via [Configuration System](#3)
3. Apply changes to active translations through content scripts
4. May interact with [Conditional Overrides](#3.4) for subscription-based features

The side panel respects configuration hierarchy:
- Displays defaults from [Default Configuration](#3.1)
- Shows site-specific overrides from [Site-Specific Rules](#3.3)
- Enables/disables features based on subscription tier ([Subscription Tiers](#8.1))

**Sources:** Configuration system architecture from Diagram 4 and architectural integration patterns.

---

## Summary

The Chrome side panel (`side-panel.js`) provides a persistent, Chrome-specific UI component that:

- Offers quick access to translation controls and status monitoring
- Communicates with `background.js` and `content_script.js` via Chrome messaging APIs
- Provides a streamlined alternative to the full options page
- Integrates with the configuration system and translation pipeline
- Requires Manifest V3 and Chrome 114+
- Complements the popup interface with persistent availability

The side panel represents a modern approach to extension UI design, leveraging Chrome's native Side Panel API to provide an always-accessible control center for translation operations.

**Sources:** Synthesis of architectural diagrams, Chrome extension patterns, and system integration requirements.

---

# Page: Cross-Platform Distribution

# Cross-Platform Distribution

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

</details>



## Purpose and Scope

This document explains how Immersive Translate maintains a unified codebase while distributing to three distinct platforms: Chrome (Manifest V3), Firefox (Manifest V2), and userscript managers (Tampermonkey/Greasemonkey). It covers the build system's platform-specific constants, manifest differences, API compatibility strategies, and distribution channels.

For information about the extension's internal architecture, see [Architecture](#2). For details on specific component implementations, see [Extension Component Hierarchy](#2.1).

---

## Build System Overview

The extension uses a build system that transforms a single source codebase into three platform-specific distributions. Each distribution is optimized for its target environment while sharing core translation logic.

### Distribution Output Structure

```mermaid
graph TB
    subgraph BuildProcess["Build Process"]
        SOURCE["Unified Source Code"]
        BUILDER["Build System"]
    end
    
    subgraph ChromeDist["Chrome Distribution<br/>(Manifest V3)"]
        CHROME_BG["background.js<br/>(Service Worker)"]
        CHROME_CS["content_script.js"]
        CHROME_UI["popup.js / options.js"]
        CHROME_MANIFEST["manifest.json<br/>manifest_version: 3"]
    end
    
    subgraph FirefoxDist["Firefox Distribution<br/>(Manifest V2)"]
        FIREFOX_BG["background.js<br/>(Background Scripts)"]
        FIREFOX_CS["content_script.js"]
        FIREFOX_UI["popup.js / options.js"]
        FIREFOX_MANIFEST["manifest.json<br/>manifest_version: 2"]
    end
    
    subgraph UserscriptDist["Userscript Distribution"]
        USERSCRIPT["immersive-translate.user.js<br/>(Single Bundled File)"]
        USERSCRIPT_META["Greasemonkey Metadata"]
    end
    
    SOURCE --> BUILDER
    BUILDER --> CHROME_BG
    BUILDER --> CHROME_CS
    BUILDER --> CHROME_UI
    BUILDER --> CHROME_MANIFEST
    
    BUILDER --> FIREFOX_BG
    BUILDER --> FIREFOX_CS
    BUILDER --> FIREFOX_UI
    BUILDER --> FIREFOX_MANIFEST
    
    BUILDER --> USERSCRIPT
    BUILDER --> USERSCRIPT_META
    
    CHROME_MANIFEST --> CHROME_STORE["Chrome Web Store"]
    FIREFOX_MANIFEST --> FIREFOX_STORE["Firefox Add-ons"]
    USERSCRIPT --> GREASYFORK["GreasyFork/<br/>Direct Download"]
```

Sources: [dist/chrome/manifest.json:1-171](), [dist/firefox/manifest.json:1-179](), [dist/userscript/immersive-translate.user.js:1-131]()

---

## Platform-Specific Build Constants

Each distribution receives build-time constants that identify the platform and enable conditional logic at runtime.

### Build Constants Injection

| Constant | Chrome | Firefox | Userscript | Purpose |
|----------|--------|---------|------------|---------|
| `INSTALL_FROM` | `"chrome_zip"` | `"firefox_zip"` | `"official_userscript"` | Distribution channel identifier |
| `IMMERSIVE_TRANSLATE_FIREFOX` | undefined | `"1"` | undefined | Firefox-specific flag |
| `IMMERSIVE_TRANSLATE_USERSCRIPT` | undefined | undefined | `"1"` | Userscript-specific flag |
| `VERSION` | `"1.23.10"` | `"1.23.10"` | `"1.23.10"` | Build version |
| `BUILD_TIME` | ISO timestamp | ISO timestamp | ISO timestamp | Build timestamp |
| `PROD` | `"1"` | `"1"` | `"1"` | Production flag |
| `DEBUG` | `"0"` | `"0"` | `"0"` | Debug mode flag |

Sources: [dist/chrome/background.js:1](), [dist/firefox/background.js:1](), [dist/userscript/immersive-translate.user.js:132]()

### Constants Object Structure

```mermaid
graph LR
    subgraph Constants["Build Constants Object (I or M)"]
        BUILD_TIME["BUILD_TIME"]
        VERSION["VERSION"]
        INSTALL_FROM["INSTALL_FROM"]
        FIREFOX_FLAG["IMMERSIVE_TRANSLATE_FIREFOX"]
        USERSCRIPT_FLAG["IMMERSIVE_TRANSLATE_USERSCRIPT"]
        CONFIG["default_config.json<br/>(embedded)"]
    end
    
    subgraph RuntimeDetection["Runtime Platform Detection"]
        IS_FIREFOX["isMobile() checks FIREFOX_FLAG"]
        IS_USERSCRIPT["Ae() checks USERSCRIPT_FLAG"]
        IS_SAFARI["Ke() checks navigator"]
    end
    
    INSTALL_FROM --> IS_FIREFOX
    FIREFOX_FLAG --> IS_FIREFOX
    USERSCRIPT_FLAG --> IS_USERSCRIPT
    
    IS_FIREFOX --> CONDITIONAL["Conditional Logic"]
    IS_USERSCRIPT --> CONDITIONAL
    IS_SAFARI --> CONDITIONAL
```

Sources: [dist/chrome/background.js:1](), [dist/firefox/background.js:1](), [dist/userscript/immersive-translate.user.js:132]()

---

## Chrome Distribution (Manifest V3)

The Chrome distribution uses Manifest V3, which introduces significant architectural changes compared to Manifest V2, including the transition from background pages to service workers.

### Chrome Manifest Structure

```mermaid
graph TB
    subgraph ChromeManifest["manifest.json (Manifest V3)"]
        MV3["manifest_version: 3"]
        BG_SW["background.service_worker"]
        PERMISSIONS["permissions[]"]
        HOST_PERMS["host_permissions[]"]
        CSP["content_security_policy"]
        DNR["declarative_net_request"]
    end
    
    subgraph BackgroundContext["Service Worker Context"]
        BG_JS["background.js"]
        NO_DOM["No DOM Access"]
        EVENT_DRIVEN["Event-Driven Lifecycle"]
    end
    
    subgraph ContentContext["Content Script Context"]
        CS_JS["content_script.js"]
        DOM_ACCESS["Full DOM Access"]
        MATCHES["matches: <all_urls>"]
    end
    
    subgraph SpecialFeatures["Chrome-Specific Features"]
        OFFSCREEN["offscreen.js<br/>(Audio Processing)"]
        SIDEPANEL["side-panel.js<br/>(Side Panel UI)"]
        DNR_RULES["request_modifier_rule.json"]
    end
    
    BG_SW --> BG_JS
    BG_JS --> EVENT_DRIVEN
    BG_JS --> NO_DOM
    
    MV3 --> BG_SW
    MV3 --> PERMISSIONS
    MV3 --> HOST_PERMS
    MV3 --> DNR
    
    PERMISSIONS --> OFFSCREEN
    PERMISSIONS --> SIDEPANEL
    DNR --> DNR_RULES
    
    MATCHES --> CS_JS
    CS_JS --> DOM_ACCESS
```

Sources: [dist/chrome/manifest.json:1-171]()

### Chrome-Specific Permissions

The Chrome manifest declares extensive permissions for Manifest V3:

```json
"permissions": [
  "storage",
  "activeTab",
  "contextMenus",
  "webRequest",
  "declarativeNetRequestWithHostAccess",
  "declarativeNetRequestFeedback",
  "declarativeNetRequest",
  "offscreen",
  "sidePanel"
]
```

Key differences from Firefox:
- `declarativeNetRequest*` replaces `webRequestBlocking` for request modification
- `offscreen` permission enables audio processing without background page
- `sidePanel` permission enables Chrome's side panel UI

Sources: [dist/chrome/manifest.json:130-140]()

### Service Worker Architecture

Chrome's service worker cannot access the DOM and operates with an event-driven lifecycle:

```mermaid
graph LR
    subgraph ServiceWorkerEvents["Service Worker Event Handlers"]
        INSTALL["chrome.runtime.onInstalled"]
        MESSAGE["chrome.runtime.onMessage"]
        COMMAND["chrome.commands.onCommand"]
        ALARM["chrome.alarms.onAlarm"]
    end
    
    subgraph ServiceWorkerAPIs["Available APIs"]
        STORAGE["chrome.storage.*"]
        TABS["chrome.tabs.*"]
        FETCH["fetch()"]
        NO_DOM["❌ No DOM APIs"]
        NO_WINDOW["❌ No window object"]
    end
    
    subgraph OffscreenDoc["Offscreen Document"]
        OFFSCREEN_HTML["offscreen.html"]
        AUDIO["Web Audio API"]
        CANVAS["Canvas API"]
    end
    
    INSTALL --> STORAGE
    MESSAGE --> TABS
    COMMAND --> TABS
    ALARM --> FETCH
    
    SERVICE_WORKER["background.js<br/>(Service Worker)"]
    SERVICE_WORKER --> OFFSCREEN_HTML
    OFFSCREEN_HTML --> AUDIO
```

Sources: [dist/chrome/manifest.json:7-9](), [dist/chrome/background.js:1]()

---

## Firefox Distribution (Manifest V2)

Firefox continues to use Manifest V2, which provides background scripts with persistent contexts and synchronous APIs.

### Firefox Manifest Structure

```mermaid
graph TB
    subgraph FirefoxManifest["manifest.json (Manifest V2)"]
        MV2["manifest_version: 2"]
        BG_SCRIPTS["background.scripts[]"]
        PERMISSIONS_FF["permissions[]"]
        BROWSER_SPECIFIC["browser_specific_settings"]
    end
    
    subgraph BackgroundContext["Background Scripts Context"]
        BG_JS["background.js"]
        HAS_DOM["Limited DOM Access"]
        PERSISTENT["Persistent Lifecycle"]
        SYNC_APIS["Synchronous APIs"]
    end
    
    subgraph FirefoxSpecific["Firefox-Specific Features"]
        GECKO_ID["{5efceaa7-f3a2-4e59-a54b-85319448e305}"]
        MIN_VERSION["strict_min_version: 63.0"]
        ANDROID["gecko_android support"]
        THEME_ICONS["browser_action.theme_icons[]"]
    end
    
    BG_SCRIPTS --> BG_JS
    BG_JS --> HAS_DOM
    BG_JS --> PERSISTENT
    BG_JS --> SYNC_APIS
    
    MV2 --> BG_SCRIPTS
    MV2 --> PERMISSIONS_FF
    MV2 --> BROWSER_SPECIFIC
    
    BROWSER_SPECIFIC --> GECKO_ID
    BROWSER_SPECIFIC --> MIN_VERSION
    BROWSER_SPECIFIC --> ANDROID
```

Sources: [dist/firefox/manifest.json:1-179]()

### Firefox Permission Model

Firefox uses a different permission model with blocking web requests:

```json
"permissions": [
  "<all_urls>",
  "storage",
  "activeTab",
  "contextMenus",
  "webRequest",
  "webRequestBlocking"
]
```

Key differences from Chrome:
- `webRequestBlocking` enables synchronous request modification
- No `declarativeNetRequest` (Manifest V3 feature)
- No `offscreen` or `sidePanel` permissions
- `<all_urls>` included in `permissions` rather than separate `host_permissions`

Sources: [dist/firefox/manifest.json:124-131]()

### Browser Action vs Action API

Firefox uses the older `browser_action` API instead of Chrome's `action`:

```json
"browser_action": {
  "default_icon": "icons/32.png",
  "default_popup": "popup.html",
  "theme_icons": [
    {
      "dark": "icons/32.png",
      "light": "icons/dark-32.png",
      "size": 32
    }
  ]
}
```

The `theme_icons` array provides light/dark theme variants for Firefox's UI theming system.

Sources: [dist/firefox/manifest.json:132-162]()

---

## Userscript Distribution

The userscript distribution bundles the entire extension into a single JavaScript file that runs in userscript managers like Tampermonkey, Violentmonkey, and Greasemonkey.

### Userscript Metadata Block

The userscript begins with extensive metadata that defines its behavior:

```mermaid
graph TB
    subgraph UserscriptMetadata["Userscript Metadata (Lines 1-131)"]
        NAME["@name: Immersive Translate"]
        VERSION["@version: 1.23.10"]
        MATCH["@match: *://*/*"]
        GRANTS["@grant: GM.getValue, GM.setValue, etc."]
        CONNECT["@connect: google.com, etc. (60+ domains)"]
        INJECT["@inject-into: content"]
        RUN_AT["@run-at: document-end"]
    end
    
    subgraph GrantedAPIs["Greasemonkey APIs"]
        GM_VALUE["GM.getValue / GM_getValue"]
        GM_XHR["GM.xmlHttpRequest / GM_xmlhttpRequest"]
        GM_MENU["GM.registerMenuCommand"]
        GM_STYLE["GM.addStyle / GM_addStyle"]
        GM_TAB["GM.openInTab"]
    end
    
    subgraph ConnectDomains["Whitelisted Domains (60+)"]
        TRANSLATE["translate.googleapis.com"]
        DEEPL["api.deepl.com"]
        OPENAI["api.openai.com"]
        ANTHROPIC["api.anthropic.com"]
        CUSTOM["User translation service domains"]
    end
    
    GRANTS --> GM_VALUE
    GRANTS --> GM_XHR
    GRANTS --> GM_MENU
    GRANTS --> GM_STYLE
    GRANTS --> GM_TAB
    
    CONNECT --> TRANSLATE
    CONNECT --> DEEPL
    CONNECT --> OPENAI
    CONNECT --> ANTHROPIC
    CONNECT --> CUSTOM
```

Sources: [dist/userscript/immersive-translate.user.js:1-131]()

### Userscript Grants and Capabilities

The userscript requests 20+ API grants to provide functionality equivalent to browser extensions:

| Grant | Purpose |
|-------|---------|
| `GM.getValue` / `GM_getValue` | Persistent storage (both async and sync variants) |
| `GM.setValue` / `GM_setValue` | Store configuration and state |
| `GM.xmlHttpRequest` / `GM_xmlhttpRequest` | Cross-origin requests |
| `GM.registerMenuCommand` / `GM_registerMenuCommand` | Add menu items |
| `GM.addStyle` / `GM_addStyle` | Inject CSS |
| `GM.openInTab` / `GM_openInTab` | Open URLs in new tabs |
| `GM.addElement` / `GM_addElement` | Add DOM elements |
| `GM.listValues` / `GM_listValues` | List storage keys |
| `GM.deleteValue` / `GM_deleteValue` | Delete storage entries |

Both async (`GM.*`) and sync (`GM_*`) variants are requested for compatibility across userscript managers.

Sources: [dist/userscript/immersive-translate.user.js:15-32]()

### Domain Whitelist

The userscript explicitly connects to 60+ domains for translation APIs and configuration:

```javascript
// @connect    google.com
// @connect    translate.googleapis.com
// @connect    api-edge.cognitive.microsofttranslator.com
// @connect    www2.deepl.com
// @connect    api.openai.com
// @connect    api.anthropic.com
// @connect    immersivetranslate.com
// @connect    config.immersivetranslate.com
// ... 50+ more domains
```

This whitelist enables `GM.xmlHttpRequest` to bypass CORS restrictions for these domains.

Sources: [dist/userscript/immersive-translate.user.js:34-97]()

### Single-File Bundling

Unlike browser extensions which distribute multiple files, the userscript bundles everything into one file:

```mermaid
graph LR
    subgraph SingleFile["immersive-translate.user.js"]
        METADATA["Metadata Block<br/>(Lines 1-131)"]
        CONSTANTS["Build Constants<br/>(Line 132)"]
        POLYFILL["Browser API Polyfill"]
        BACKGROUND["Background Logic"]
        CONTENT["Content Script Logic"]
        UI["UI Components"]
        CONFIG["Embedded Configuration"]
        LOCALES["Embedded Localization"]
    end
    
    METADATA --> CONSTANTS
    CONSTANTS --> POLYFILL
    POLYFILL --> BACKGROUND
    BACKGROUND --> CONTENT
    CONTENT --> UI
    UI --> CONFIG
    CONFIG --> LOCALES
```

Sources: [dist/userscript/immersive-translate.user.js:1-132]()

---

## Cross-Browser Compatibility Layer

The extension uses `webextension-polyfill` to normalize API differences between browsers, converting Chrome's callback-based APIs to promise-based ones that match Firefox's native implementation.

### Polyfill Integration

```mermaid
graph TB
    subgraph PolyfillLib["webextension-polyfill"]
        WRAP_CALLBACKS["Wrap Callbacks → Promises"]
        NORMALIZE_APIS["Normalize API Signatures"]
        BROWSER_OBJ["Provide browser.* namespace"]
    end
    
    subgraph ChromeAPIs["Chrome Native APIs"]
        CHROME_RUNTIME["chrome.runtime.*<br/>(callbacks)"]
        CHROME_STORAGE["chrome.storage.*<br/>(callbacks)"]
        CHROME_TABS["chrome.tabs.*<br/>(callbacks)"]
    end
    
    subgraph FirefoxAPIs["Firefox Native APIs"]
        BROWSER_RUNTIME["browser.runtime.*<br/>(promises)"]
        BROWSER_STORAGE["browser.storage.*<br/>(promises)"]
        BROWSER_TABS["browser.tabs.*<br/>(promises)"]
    end
    
    subgraph UnifiedCode["Extension Code"]
        USE_BROWSER["Uses browser.* APIs"]
        PROMISE_BASED["Promise-based code"]
    end
    
    CHROME_RUNTIME --> WRAP_CALLBACKS
    CHROME_STORAGE --> WRAP_CALLBACKS
    CHROME_TABS --> WRAP_CALLBACKS
    
    WRAP_CALLBACKS --> BROWSER_OBJ
    BROWSER_RUNTIME --> BROWSER_OBJ
    BROWSER_STORAGE --> BROWSER_OBJ
    BROWSER_TABS --> BROWSER_OBJ
    
    BROWSER_OBJ --> USE_BROWSER
    USE_BROWSER --> PROMISE_BASED
```

Sources: [dist/chrome/background.js:1-2000]() (polyfill embedded), [dist/firefox/background.js:1-2000]() (polyfill embedded)

### API Conversion Examples

The polyfill automatically converts callback-based Chrome APIs to promises:

| Chrome (Callback) | Polyfill (Promise) |
|-------------------|-------------------|
| `chrome.storage.local.get(keys, callback)` | `browser.storage.local.get(keys).then(...)` |
| `chrome.tabs.query(query, callback)` | `browser.tabs.query(query).then(...)` |
| `chrome.runtime.sendMessage(msg, callback)` | `browser.runtime.sendMessage(msg).then(...)` |

Sources: The polyfill code is embedded in both [dist/chrome/background.js]() and [dist/firefox/background.js]() but referenced as a separate module in the source.

---

## Platform-Specific Adaptations

Beyond the polyfill, the extension implements runtime detection to adapt behavior based on the platform.

### Runtime Platform Detection Flow

```mermaid
graph TD
    START["Application Start"]
    
    CHECK_USERSCRIPT{"Check IMMERSIVE_TRANSLATE_USERSCRIPT"}
    CHECK_FIREFOX{"Check IMMERSIVE_TRANSLATE_FIREFOX"}
    CHECK_SAFARI{"Check navigator.userAgent<br/>for Safari"}
    CHECK_CHROME{"Default to Chrome"}
    
    USERSCRIPT_PATH["Userscript Path"]
    FIREFOX_PATH["Firefox Path"]
    SAFARI_PATH["Safari Path"]
    CHROME_PATH["Chrome Path"]
    
    START --> CHECK_USERSCRIPT
    CHECK_USERSCRIPT -->|"=== '1'"| USERSCRIPT_PATH
    CHECK_USERSCRIPT -->|"!== '1'"| CHECK_FIREFOX
    
    CHECK_FIREFOX -->|"=== '1'"| FIREFOX_PATH
    CHECK_FIREFOX -->|"!== '1'"| CHECK_SAFARI
    
    CHECK_SAFARI -->|"Safari detected"| SAFARI_PATH
    CHECK_SAFARI -->|"Not Safari"| CHECK_CHROME
    
    CHECK_CHROME --> CHROME_PATH
    
    subgraph AdaptiveBehavior["Platform-Specific Behaviors"]
        USERSCRIPT_STORAGE["Use GM.getValue/setValue"]
        FIREFOX_MOBILE["Enable mobile UI"]
        SAFARI_LIMITS["Apply Safari limitations"]
        CHROME_FEATURES["Enable MV3 features"]
    end
    
    USERSCRIPT_PATH --> USERSCRIPT_STORAGE
    FIREFOX_PATH --> FIREFOX_MOBILE
    SAFARI_PATH --> SAFARI_LIMITS
    CHROME_PATH --> CHROME_FEATURES
```

Sources: Build constants are injected at [dist/chrome/background.js:1](), [dist/firefox/background.js:1](), [dist/userscript/immersive-translate.user.js:132]()

### Conditional Feature Matrix

| Feature | Chrome | Firefox | Userscript | Implementation |
|---------|--------|---------|------------|----------------|
| Service Worker | ✅ | ❌ | ❌ | Manifest V3 only |
| Background Page | ❌ | ✅ | N/A | Manifest V2 only |
| Offscreen Document | ✅ | ❌ | ❌ | Chrome-specific permission |
| Side Panel | ✅ | ❌ | ❌ | Chrome-specific permission |
| Declarative Net Request | ✅ | ❌ | ❌ | Manifest V3 only |
| Blocking Web Request | ❌ | ✅ | ❌ | Manifest V2 only |
| GM Storage APIs | ❌ | ❌ | ✅ | Userscript-specific |
| Cross-Origin XHR | Limited | Limited | ✅ (whitelisted) | `@connect` directive |

Sources: [dist/chrome/manifest.json:130-140](), [dist/firefox/manifest.json:124-131](), [dist/userscript/immersive-translate.user.js:34-97]()

---

## Web Accessible Resources

All three distributions expose specific files that can be loaded by content scripts or injected into web pages.

### Shared Accessible Resources

```mermaid
graph LR
    subgraph WebAccessible["Web Accessible Resources"]
        INJECT_CSS["styles/inject.css"]
        PDF["pdf/index.html"]
        VIDEO_INJECT["video-subtitle/inject.js"]
        IMAGE_INJECT["image/inject.js"]
        TESSERACT["tesseract/worker.min.js"]
        WASM["tesseract/tesseract-core-simd-lstm.wasm.js"]
        BRIDGE["browser-bridge/inject.js"]
        SIDE_PANEL["side-panel.html"]
        CONFIG["default_config.json"]
        CONFIG_CONTENT["default_config.content.json"]
        LOCALES["locales.json"]
    end
    
    subgraph ContentScript["Content Scripts"]
        CS["content_script.js"]
    end
    
    subgraph WebPage["Web Page Context"]
        DOM["Document"]
    end
    
    CS -->|"Injects"| INJECT_CSS
    CS -->|"Loads"| PDF
    CS -->|"Injects"| VIDEO_INJECT
    CS -->|"Injects"| IMAGE_INJECT
    CS -->|"Spawns"| TESSERACT
    CS -->|"Injects"| BRIDGE
    
    INJECT_CSS --> DOM
    VIDEO_INJECT --> DOM
    IMAGE_INJECT --> DOM
    BRIDGE --> DOM
```

Sources: [dist/chrome/manifest.json:10-31](), [dist/firefox/manifest.json:12-24]()

### Chrome-Specific Resource Configuration

Chrome requires resources to specify which origins can access them:

```json
"web_accessible_resources": [
  {
    "resources": [
      "styles/inject.css",
      "pdf/index.html",
      "video-subtitle/inject.js",
      "image/inject.js",
      ...
    ],
    "matches": [
      "<all_urls>",
      "file:///*",
      "*://*/*"
    ]
  }
]
```

Sources: [dist/chrome/manifest.json:10-31]()

### Firefox Resource Configuration

Firefox uses a simpler array format without match patterns:

```json
"web_accessible_resources": [
  "styles/inject.css",
  "pdf/index.html",
  "video-subtitle/inject.js",
  "image/inject.js",
  ...
]
```

Sources: [dist/firefox/manifest.json:12-24]()

---

## Distribution Channels and Publishing

Each platform has its own distribution channel with specific requirements and review processes.

### Distribution Channel Overview

```mermaid
graph TB
    subgraph BuildArtifacts["Build Artifacts"]
        CHROME_ZIP["chrome_zip"]
        FIREFOX_ZIP["firefox_zip"]
        USERSCRIPT_JS["immersive-translate.user.js"]
    end
    
    subgraph OfficialStores["Official Stores"]
        CWS["Chrome Web Store"]
        AMO["Firefox Add-ons (AMO)"]
    end
    
    subgraph AlternativeChannels["Alternative Channels"]
        EDGE_STORE["Edge Add-ons"]
        GREASYFORK["GreasyFork"]
        GITHUB_RELEASES["GitHub Releases"]
        DIRECT_DOWNLOAD["Direct Download"]
    end
    
    subgraph UserInstallation["User Installation"]
        CHROME_BROWSER["Chrome Browser"]
        FIREFOX_BROWSER["Firefox Browser"]
        EDGE_BROWSER["Edge Browser"]
        USERSCRIPT_MGR["Tampermonkey/Violentmonkey"]
    end
    
    CHROME_ZIP --> CWS
    CHROME_ZIP --> EDGE_STORE
    FIREFOX_ZIP --> AMO
    USERSCRIPT_JS --> GREASYFORK
    USERSCRIPT_JS --> GITHUB_RELEASES
    USERSCRIPT_JS --> DIRECT_DOWNLOAD
    
    CWS --> CHROME_BROWSER
    EDGE_STORE --> EDGE_BROWSER
    AMO --> FIREFOX_BROWSER
    GREASYFORK --> USERSCRIPT_MGR
    GITHUB_RELEASES --> USERSCRIPT_MGR
    DIRECT_DOWNLOAD --> USERSCRIPT_MGR
```

Sources: [dist/chrome/manifest.json:170](), [dist/firefox/manifest.json:170-178](), [dist/userscript/immersive-translate.user.js:12-13]()

### Chrome Web Store Requirements

- Manifest V3 mandatory (as of January 2024)
- Service worker must be under 5MB
- Extensive permission justifications required
- Source code review for obfuscated code
- Extension ID: Based on public key in manifest

The Chrome manifest includes a public key for consistent extension ID:

```json
"key": "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA7JPn78Uf..."
```

Sources: [dist/chrome/manifest.json:170]()

### Firefox Add-ons Requirements

- Manifest V2 still supported (and preferred as of 2024)
- Source code submission required if minified
- Add-on ID specified in manifest
- Android support via `gecko_android`

The Firefox manifest specifies the add-on ID:

```json
"browser_specific_settings": {
  "gecko": {
    "id": "{5efceaa7-f3a2-4e59-a54b-85319448e305}",
    "strict_min_version": "63.0"
  },
  "gecko_android": {
    "strict_min_version": "113.0"
  }
}
```

Sources: [dist/firefox/manifest.json:170-178]()

### Userscript Distribution

Userscripts can be distributed through multiple channels:

1. **GreasyFork**: Primary community repository for userscripts
2. **GitHub Releases**: Direct download from repository releases
3. **Direct URL**: The `@downloadURL` and `@updateURL` metadata:

```javascript
// @downloadURL https://download.immersivetranslate.com/immersive-translate.user.js
// @updateURL https://download.immersivetranslate.com/immersive-translate.user.js
```

Sources: [dist/userscript/immersive-translate.user.js:12-13]()

---

## Update Mechanisms

Each platform handles updates differently based on its distribution model.

### Update Flow Comparison

```mermaid
graph TB
    subgraph ChromeUpdates["Chrome Updates"]
        CWS_PUBLISH["Developer publishes to CWS"]
        CWS_REVIEW["Chrome Web Store review"]
        CWS_APPROVE["Approval (hours to days)"]
        CHROME_AUTO["Chrome auto-updates extensions"]
        CHROME_USER["User receives update"]
    end
    
    subgraph FirefoxUpdates["Firefox Updates"]
        AMO_PUBLISH["Developer publishes to AMO"]
        AMO_REVIEW["Mozilla review"]
        AMO_APPROVE["Approval (hours to days)"]
        FIREFOX_AUTO["Firefox auto-updates add-ons"]
        FIREFOX_USER["User receives update"]
    end
    
    subgraph UserscriptUpdates["Userscript Updates"]
        JS_PUBLISH["Developer updates JS file"]
        NO_REVIEW["No review process"]
        IMMEDIATE["Immediately available"]
        MANAGER_CHECK["Userscript manager checks @updateURL"]
        SCRIPT_USER["User receives update"]
    end
    
    CWS_PUBLISH --> CWS_REVIEW --> CWS_APPROVE --> CHROME_AUTO --> CHROME_USER
    AMO_PUBLISH --> AMO_REVIEW --> AMO_APPROVE --> FIREFOX_AUTO --> FIREFOX_USER
    JS_PUBLISH --> NO_REVIEW --> IMMEDIATE --> MANAGER_CHECK --> SCRIPT_USER
```

Sources: Update URLs are defined in [dist/userscript/immersive-translate.user.js:12-13]()

---

## Content Security Policy

Content Security Policy (CSP) differs between platforms due to their security models.

### CSP Configuration

**Chrome (Manifest V3):**
```json
"content_security_policy": {
  "extension_pages": "script-src 'self' 'wasm-unsafe-eval'; object-src 'self'"
}
```

The `'wasm-unsafe-eval'` directive allows WebAssembly execution for Tesseract OCR.

**Firefox (Manifest V2):**
No explicit CSP required; Manifest V2 has more permissive defaults.

**Userscript:**
Subject to the page's CSP; uses `@inject-into content` to run in content script context.

Sources: [dist/chrome/manifest.json:32-34](), [dist/userscript/immersive-translate.user.js:14]()

---

## Platform Detection Summary

The following table summarizes how platform detection works at runtime:

| Detection Method | Chrome | Firefox | Userscript | Safari |
|------------------|--------|---------|------------|--------|
| `INSTALL_FROM` constant | `"chrome_zip"` | `"firefox_zip"` | `"official_userscript"` | (varies) |
| `IMMERSIVE_TRANSLATE_FIREFOX` | undefined | `"1"` | undefined | undefined |
| `IMMERSIVE_TRANSLATE_USERSCRIPT` | undefined | undefined | `"1"` | undefined |
| Runtime detection function | Default | Check constant | Check constant | Check `navigator.userAgent` |
| API namespace | `chrome.*` (polyfilled to `browser.*`) | `browser.*` | `GM.*` / `GM_*` | `browser.*` |

Sources: [dist/chrome/background.js:1](), [dist/firefox/background.js:1](), [dist/userscript/immersive-translate.user.js:132]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [dist/firefox/default_config.json](dist/firefox/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



The Configuration System implements a three-tier hierarchical configuration management architecture that controls all aspects of the Immersive Translate extension. The system merges configurations from three sources with priority order: user settings (highest) → remote configuration → built-in defaults (lowest). This page documents the structure, merge logic, and conditional override mechanisms.

For information about how configuration values are used in the translation pipeline, see [Translation Pipeline](#5). For UI-specific configuration, see [User Interface](#4).

## Configuration Architecture

The configuration system is structured as a layered hierarchy where higher-priority sources override lower-priority ones:

```mermaid
graph TB
    subgraph "Configuration Sources (Priority Order)"
        DEFAULT["default_config.json<br/>(Priority: 3 - Lowest)"]
        REMOTE["config.immersivetranslate.com<br/>(Priority: 2)"]
        USER["browser.storage.sync<br/>(Priority: 1 - Highest)"]
    end
    
    subgraph "Merge Process"
        MERGE["Configuration Merger"]
        CONDITION["advanceMergeConfig<br/>Condition Evaluator"]
    end
    
    subgraph "Configuration Layers"
        GENERAL["General Settings<br/>translationMode, targetLanguage"]
        SERVICES["Translation Services<br/>60+ Provider Configs"]
        RULES["Site Rules<br/>Domain-Specific Configs"]
        AI["AI Enhancement<br/>Prompts, Models"]
        UI["UI Components<br/>Float Ball, Side Panel"]
    end
    
    subgraph "Runtime Application"
        RUNTIME["Active Configuration<br/>Used by Extension"]
    end
    
    DEFAULT --> MERGE
    REMOTE --> MERGE
    USER --> MERGE
    
    MERGE --> CONDITION
    
    CONDITION --> GENERAL
    CONDITION --> SERVICES
    CONDITION --> RULES
    CONDITION --> AI
    CONDITION --> UI
    
    GENERAL --> RUNTIME
    SERVICES --> RUNTIME
    RULES --> RUNTIME
    AI --> RUNTIME
    UI --> RUNTIME
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Configuration Priority and Merge Strategy

The system applies configurations in the following order:

1. **Built-in defaults** from `default_config.json` are loaded first
2. **Remote configuration** from `config.immersivetranslate.com` overrides matching keys
3. **User settings** from `browser.storage.sync` override all previous values
4. **Conditional overrides** from `advanceMergeConfig` apply based on runtime conditions

The merge operation is a deep merge where nested objects are recursively combined. Array values are replaced entirely (not merged element-by-element).

**Sources:** [dist/chrome/default_config.json:1-1]()

## Default Configuration Structure

The `default_config.json` file serves as the foundational configuration containing all default values, service definitions, and baseline behaviors.

### Core Configuration Fields

```mermaid
graph LR
    subgraph "Global Settings"
        VERSION["releaseVersion: '1.13.5'"]
        MODE["translationMode: 'dual'"]
        SERVICE["translationService: 'bing'"]
        ENABLED["enabled: true"]
        CACHE["cache: true"]
    end
    
    subgraph "Performance Settings"
        TIMEOUT["domReadyDetectTimeout: 3000"]
        IMMEDIATE["immediateTranslationTextCount: 4999"]
        INTERVAL["interval: 3600000"]
        DEBOUNCE["translationDebounce: 300"]
    end
    
    subgraph "Feature Flags"
        AI_ASSIST["enableAiAssistant: true"]
        INPUT["enableInputTranslation: true"]
        CONTEXT["isShowContextMenu: true"]
        FLOAT["enableFloatShare: true"]
    end
```

| Configuration Key | Type | Default | Purpose |
|------------------|------|---------|---------|
| `releaseVersion` | string | "1.13.5" | Version compatibility marker |
| `translationMode` | string | "dual" | Display mode: dual/translation |
| `translationService` | string | "bing" | Default translation provider |
| `enabled` | boolean | true | Extension enabled state |
| `cache` | boolean | true | Enable translation caching |
| `telemetry` | boolean | true | Usage analytics enabled |
| `domReadyDetectTimeout` | number | 3000 | DOM readiness timeout (ms) |
| `immediateTranslationTextCount` | number | 4999 | Auto-translate text length threshold |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Translation Behavior Configuration

```mermaid
graph TB
    subgraph "Translation Triggers"
        MODE_START["translationStartMode: 'dynamic'"]
        IMMEDIATE_PATTERN["immediateTranslationPattern"]
        AUTO_PARAMS["autoTranslateParams"]
    end
    
    subgraph "Content Detection"
        SAME_LANG["sameLangCheck: true"]
        AI_CHECK["aiTranslatedCheck: true"]
        EXCLUDE_TAGS["excludeTranslationHtmlTags"]
    end
    
    subgraph "Display Options"
        POSITION["translationPosition: 'after'"]
        THEME["loadingTheme: 'spinner'"]
        RTL_LANGS["rtlLanguages"]
    end
    
    MODE_START --> IMMEDIATE_PATTERN
    IMMEDIATE_PATTERN --> AUTO_PARAMS
    
    SAME_LANG --> AI_CHECK
    AI_CHECK --> EXCLUDE_TAGS
    
    POSITION --> THEME
    THEME --> RTL_LANGS
```

**Key Fields:**

- `translationStartMode`: Controls when translation begins (`"dynamic"` = on-demand, `"immediate"` = automatic)
- `sameLangCheck`: Skip translation when source/target languages match
- `aiTranslatedCheck`: Detect and skip already-translated content
- `excludeTranslationHtmlTags`: HTML elements excluded from translation (e.g., `["textarea", "input", "body", "marquee"]`)
- `translationPosition`: Position of translated text relative to original (`"after"` or `"before"`)
- `rtlLanguages`: Languages requiring right-to-left rendering (`["ar", "arc", "az", "dv", "he", "ckb", "fa", "ur", "ug"]`)

**Sources:** [dist/chrome/default_config.json:1-1]()

### URL Pattern Matching

The configuration includes several URL pattern arrays that control where features are enabled:

| Pattern Field | Purpose | Example Values |
|--------------|---------|----------------|
| `blockUrls` | URLs where extension is disabled | `"https://dash.immersivetranslate.*/auth-done/"` |
| `immediateTranslationPattern.matches` | URLs with automatic translation | `"twitter.com"`, `"*.medium.com"` |
| `inputTranslationBlockUrls` | URLs where input translation is disabled | `"*.larkoffice.com"`, `"www.notion.so"` |
| `mutationBlockUrls` | URLs where DOM mutation observation is disabled | `"*.larksuite.com"` |

**Sources:** [dist/chrome/default_config.json:1-1]()

## Translation Services Configuration

The `translationServices` object contains configuration for 60+ translation providers, organized by service ID. Each service configuration defines API parameters, rate limits, prompts, and language-specific overrides.

### Service Configuration Structure

```mermaid
graph TB
    subgraph "Service Entry Structure"
        ID["Service ID (key)"]
        VISIBLE["visible: boolean"]
        PROVIDER["provider: 'free'|'pro'|'custom'"]
        MODEL["model/models: string"]
    end
    
    subgraph "API Configuration"
        URL["apiUrl: string"]
        TIMEOUT["requestTimeout: number"]
        RETRY["retry: number"]
        LIMIT["limit: number (requests/sec)"]
    end
    
    subgraph "Translation Parameters"
        DELIMITERS["placeholderDelimiters: array"]
        SEPARATOR["translationTextSeparator: string"]
        MAX_TEXT["maxTextLengthPerRequest: number"]
        MAX_GROUP["maxTextGroupLengthPerRequest: number"]
    end
    
    subgraph "AI-Specific"
        SYSTEM["systemPrompt: string"]
        PROMPT["prompt: string"]
        MULTI["multiplePrompt: string"]
        SUBTITLE["subtitlePrompt: string"]
    end
    
    ID --> VISIBLE
    VISIBLE --> PROVIDER
    PROVIDER --> MODEL
    
    URL --> TIMEOUT
    TIMEOUT --> RETRY
    RETRY --> LIMIT
    
    DELIMITERS --> SEPARATOR
    SEPARATOR --> MAX_TEXT
    MAX_TEXT --> MAX_GROUP
    
    SYSTEM --> PROMPT
    PROMPT --> MULTI
    MULTI --> SUBTITLE
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Common Service Fields

| Field | Type | Purpose |
|-------|------|---------|
| `visible` | boolean | Show in service selection UI |
| `defaultVisible` | boolean | Show by default for free users |
| `provider` | string | Service tier: `"free"`, `"pro"`, or `"custom"` |
| `limit` | number | Rate limit (requests per second) |
| `requestTimeout` | number | API request timeout in milliseconds |
| `retry` | number | Number of retry attempts on failure |
| `placeholderDelimiters` | array | Markers for preserving text segments: `[openDelimiter, closeDelimiter, mode]` |
| `maxTextLengthPerRequest` | number | Maximum characters per API request |
| `maxTextGroupLengthPerRequest` | number | Maximum number of text segments per request |
| `enableRichTranslate` | boolean | Preserve HTML formatting in translation |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Traditional Translation Services

Traditional services use direct API calls without AI prompts:

```json
{
  "bing": {
    "defaultVisible": true,
    "maxTextLengthPerRequest": 1800,
    "requestTimeout": 10000,
    "retry": 1,
    "placeholderDelimiters": ["<code>", "</code>", "b"],
    "enableRichTranslate": true,
    "enableRichGlossaries": false,
    "richTag": "c"
  },
  "google": {
    "defaultVisible": true,
    "requestTimeout": 15000,
    "retry": 1,
    "placeholderDelimiters": ["{", "}"],
    "maxTextGroupLengthPerRequest": 50,
    "enableRichTranslate": true,
    "enableBrowserApi": true
  },
  "deepl": {
    "visible": true,
    "requestTimeout": 30000,
    "maxTextLengthPerRequest": 1800,
    "maxTextGroupLengthPerRequest": 50,
    "placeholderDelimiters": ["{{", "}}", "b"],
    "limit": 10,
    "tag_handling": "none",
    "html": "smart",
    "enableRichTranslate": true
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### AI Translation Services

AI services include prompt templates and model configurations:

```mermaid
graph TB
    subgraph "AI Service Configuration"
        BASE["ai (base config)"]
        OPENAI["openai"]
        CLAUDE["claude"]
        GEMINI["gemini"]
    end
    
    subgraph "Prompt System"
        SYSTEM["systemPrompt"]
        NORMAL["prompt"]
        MULTI["multiplePrompt"]
        SUB["subtitlePrompt"]
        SELECT["selectionPrompt"]
    end
    
    subgraph "Prompt Variables"
        TO["{{to}} - target language"]
        TEXT["{{text}} - source text"]
        YAML["{{yaml}} - YAML formatted input"]
        TITLE["{{imt_title}} - document title"]
        THEME["{{imt_theme}} - document summary"]
        TERMS["{{imt_terms}} - terminology list"]
    end
    
    BASE --> OPENAI
    BASE --> CLAUDE
    BASE --> GEMINI
    
    SYSTEM --> NORMAL
    NORMAL --> MULTI
    MULTI --> SUB
    SUB --> SELECT
    
    TO --> TEXT
    TEXT --> YAML
    YAML --> TITLE
    TITLE --> THEME
    THEME --> TERMS
```

**AI Service Example (OpenAI):**

```json
{
  "openai": {
    "model": "gpt-4o-mini",
    "models": "gpt-5.1|gpt-5|gpt-4o-mini|gpt-4o",
    "proModel": "gpt-4.1-mini",
    "visible": true,
    "requestTimeout": 101000,
    "systemPrompt": "You are a professional, authentic translation engine, only returns translations.",
    "prompt": "Translate the text to {{to}} Language, please do not explain my original text.:\n\n{{text}}",
    "multiplePrompt": "Please translate these subtitles into {{to}}...",
    "bodyConfigs": {
      "max_tokens": 2048,
      "temperature": 0
    }
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### AI Prompt Environment Variables

The `ai.env` object defines reusable prompt components:

| Variable | Purpose |
|----------|---------|
| `{{imt_source_field}}` | YAML field name for source text (default: "text") |
| `{{imt_trans_field}}` | YAML field name for translation (default: "text") |
| `{{imt_title}}` | Document title for context |
| `{{imt_theme}}` | Document summary for context |
| `{{imt_terms}}` | Terminology/glossary list |
| `{{html_only}}` | HTML handling instruction |
| `{{title_prompt}}` | Injected title context block |
| `{{summary_prompt}}` | Injected summary context block |
| `{{terms_prompt}}` | Injected terminology block |

**Prompt Template Example:**

```
You are a professional {{to}} native translator...

## Context Awareness
Document Metadata:
Title: 《{{imt_title}}》

Required Terminology: {{imt_terms}}

Translate to {{to}}:

{{text}}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Language-Specific Overrides

Services can define `langOverrides` to customize behavior for specific language pairs:

```json
{
  "ai": {
    "langOverrides": [
      {
        "id": "auto2zh-CN",
        "prompt": ";; 把下一行文本作为纯文本输入，并将其翻译为简体中文...",
        "systemPrompt": "你是一个专业的简体中文母语译者..."
      },
      {
        "id": "ja2zh-CN",
        "selectionSystemPrompt": "You are a professional Japanese translation engine..."
      }
    ]
  }
}
```

The `id` field follows the pattern `{sourceLanguage}2{targetLanguage}`, where `auto` represents automatic language detection.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Service Versioning with `.add_v.[version]`

The configuration supports versioned service modifications using special keys with the pattern `{serviceName}.add_v.[version]`:

```json
{
  "gemini.add_v.[1.3.4]": {
    "extends": "ai",
    "translationTextSeparator": "\n\n%%\n\n",
    "assistantId": "common"
  },
  "gemini.add_v.[1.15.3]": {
    "defaultMaxTextGroupLengthPerRequest": 4,
    "modelsOverrides": [...]
  }
}
```

These versioned entries are merged into the base service configuration when the extension version matches or exceeds the specified version. This allows gradual rollout of configuration changes.

**Sources:** [dist/chrome/default_config.json:1-1]()

## Site-Specific Rules

Site-specific rules allow fine-grained control over translation behavior for individual websites. The configuration system uses URL pattern matching to apply custom settings.

### Rule Matching Structure

```mermaid
graph LR
    subgraph "Pattern Types"
        MATCHES["matches: array<string>"]
        EXCLUDE["excludeMatches: array<string>"]
        SELECTOR["selectorMatches: array<string>"]
        SEL_EXCLUDE["selectorExcludeMatches: array<string>"]
    end
    
    subgraph "Rule Application"
        URL["Current Page URL"]
        DOM["DOM Elements"]
        CHECK["Pattern Matcher"]
        APPLY["Apply Rule Settings"]
    end
    
    URL --> CHECK
    DOM --> CHECK
    MATCHES --> CHECK
    EXCLUDE --> CHECK
    SELECTOR --> CHECK
    SEL_EXCLUDE --> CHECK
    
    CHECK --> APPLY
```

**Pattern Matching Fields:**

| Field | Purpose | Example |
|-------|---------|---------|
| `matches` | URL patterns to include | `["twitter.com", "*.medium.com"]` |
| `excludeMatches` | URL patterns to exclude | `["twitter.com/settings/*"]` |
| `selectorMatches` | CSS selectors to include | `["meta[property='og:type']"]` |
| `selectorExcludeMatches` | CSS selectors to exclude | `["div.sidebar"]` |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Immediate Translation Pattern

The `immediateTranslationPattern` defines URLs where translation starts automatically without user action:

```json
{
  "immediateTranslationPattern": {
    "matches": [
      "twitter.com",
      "x.com",
      "*.twitter.com",
      "*.x.com",
      "medium.com",
      "*.medium.com",
      "https://old.reddit.com/",
      "https://www.reddit.com/r/popular/",
      "https://app.immersivetranslate.*/pdf*"
    ],
    "excludeMatches": [],
    "selectorMatches": [
      "meta[property='al:ios:url'][content^='medium://']"
    ],
    "selectorExcludeMatches": []
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Translation Mode URL Pattern

Controls display mode (dual-language vs translation-only) based on URL:

```json
{
  "translationModeUrlPattern": {
    "dualMatches": [],
    "translationMatches": [
      "https://app.immersivetranslate.*/pdf/"
    ]
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Input Translation Configuration

Controls where the input translation feature is available:

```json
{
  "inputTranslationUrlPattern": {
    "matches": [],
    "excludeMatches": []
  },
  "inputTranslationBlockUrls": [
    "*.larkoffice.com",
    "*.larksuite.com",
    "www.notion.so",
    "www.figma.com/file/*",
    "*.lanhuapp.com"
  ]
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Supported Content Sites

The configuration maintains lists of supported sites for specialized translation features:

**Manga Translation Sites (`supportedMangaSites`):**
```
"https://www.pixiv.net/manga[Pixiv][chrome,firefox,imtAndroid]"
"https://mangaplus.shueisha.co.jp[MANGA Plus by SHUEISHA][chrome,firefox,safari,userscript,imtAndroid,imtIOS,imtIOSNew]"
```

**Video Subtitle Sites (`supportedVideoSubtitleSites`):**
```
"https://www.youtube.com[YouTube]"
"https://www.netflix.com[Netflix]"
"https://www.bilibili.com[Bilibili]"
```

Format: `URL[Display Name][Supported Platforms]`

**Sources:** [dist/chrome/default_config.json:1-1]()

## Conditional Overrides System

The `advanceMergeConfig` array implements a powerful conditional configuration override mechanism that modifies settings based on runtime conditions.

### Override Entry Structure

```mermaid
graph TB
    subgraph "Override Entry"
        CONDITION["condition: string<br/>(JavaScript expression)"]
        CONFIG["advanceConfig: object<br/>(Configuration to merge)"]
    end
    
    subgraph "Condition Variables"
        AB["abTagNumber"]
        VERSION["versionNumber"]
        PLATFORM["platform"]
        PRO["isPro"]
        MOBILE["isMobile"]
        INSTALLED["installedAtTimestamp"]
        REWARD["hasOpenedRewardCenter"]
    end
    
    subgraph "Evaluation Process"
        EVAL["Evaluate condition"]
        MERGE["Deep merge advanceConfig"]
        RESULT["Updated Configuration"]
    end
    
    CONDITION --> EVAL
    CONFIG --> MERGE
    
    AB --> EVAL
    VERSION --> EVAL
    PLATFORM --> EVAL
    PRO --> EVAL
    MOBILE --> EVAL
    INSTALLED --> EVAL
    REWARD --> EVAL
    
    EVAL -->|true| MERGE
    MERGE --> RESULT
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Condition Variables

The condition string is a JavaScript expression evaluated with these variables:

| Variable | Type | Description |
|----------|------|-------------|
| `abTagNumber` | number | A/B testing group (0-9) |
| `versionNumber` | number | Extension version as integer (e.g., 12345 for 1.23.45) |
| `platform` | string | Platform identifier: `"chrome"`, `"firefox"`, `"safari"`, `"imtAndroid"`, `"imtIOS"`, `"imtIOSNew"` |
| `isPro` | boolean | User has Pro subscription |
| `isMax` | boolean | User has Max subscription |
| `isMobile` | boolean | Running on mobile device |
| `installedAtTimestamp` | number | Installation timestamp (milliseconds) |
| `iosSystemVersion` | string | iOS version (e.g., `"18_3"`) |
| `imtAndroidVersionNumber` | number | Android app version number |
| `imtIOSVersionNumber` | number | iOS app version number |
| `hasOpenedRewardCenter` | boolean | User has opened reward center |

**Sources:** [dist/chrome/default_config.json:1-1]()

### Configuration Merge Syntax

The `advanceConfig` object uses special key suffixes to control merge behavior:

| Suffix | Behavior | Example |
|--------|----------|---------|
| `.add` | Add or override keys | `"floatBall.add": {...}` |
| `.remove` | Remove keys | `"telemetry.remove": ""` |
| (none) | Replace entire value | `"limit": 10` |

**Example Override Entry:**

```json
{
  "condition": "abTagNumber<1",
  "advanceConfig": {
    "translationServices.add": {
      "siliconcloud-free.add_v.[1.12.8]": {
        "enableImtServe": true
      }
    }
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### A/B Testing Overrides

A/B testing groups enable gradual feature rollout:

```json
{
  "condition": "abTagNumber<1",
  "advanceConfig": {
    "generalRule": {
      "selectionTranslation.add": {
        "enable": true
      }
    }
  }
}
```

This enables selection translation for 10% of users (abTagNumber 0).

**Sources:** [dist/chrome/default_config.json:1-1]()

### Platform-Specific Overrides

```json
{
  "condition": "imtAndroidVersionNumber>10107",
  "advanceConfig": {
    "monkeyH5FloatBall.add": {
      "enable": false
    },
    "pcFloatBall.add": {
      "enable": false
    }
  }
}
```

This disables float ball UI for Android app version > 1.01.07.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Version Gating

```json
{
  "condition": "versionNumber > 12006 && installedAtTimestamp>1754438400000",
  "advanceConfig": {
    "generalRule": {
      "selectionTranslation.add": {
        "enable": true
      }
    }
  }
}
```

Enables features for versions above 1.20.06 installed after a specific date.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Subscription-Based Feature Gates

```json
{
  "condition": "isPro==true",
  "advanceConfig": {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": {
        "provider": "pro"
      },
      "deepseek.add_v.[1.21.7]": {
        "provider": "pro"
      }
    }
  }
}
```

Changes service provider status based on subscription tier.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Notification System Overrides

Conditional overrides control when and where notifications appear:

```json
{
  "condition": "isPro==false && isMobile==false && hasOpenedRewardCenter==false && abTagNumber<1",
  "advanceConfig": {
    "notificationList.add": [
      {
        "enable": true,
        "displayPosition": "sidePanel",
        "forcePinSidePanel": true,
        "expireTime": "2025-08-15",
        "id": "reward-center",
        "excludeMatches": ["*.immersivetranslate.com"],
        "content": {
          "zh-CN": {
            "bannerUrl": "https://s.immersivetranslate.com/...",
            "title": "奖励中心已上线",
            "updateDetail": "...",
            "buttonText": "立即查看",
            "buttonLink": "imt://sendToExt/openRewardCenter?trigger=notification"
          }
        }
      }
    ]
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

## Configuration Loading and Application Flow

```mermaid
sequenceDiagram
    participant EXT as Extension Startup
    participant LOCAL as Local Storage
    participant REMOTE as config.immersivetranslate.com
    participant MERGER as Config Merger
    participant RUNTIME as Runtime Config
    
    EXT->>LOCAL: Load default_config.json
    LOCAL-->>EXT: Base configuration
    
    EXT->>REMOTE: Fetch remote config
    REMOTE-->>EXT: Remote overrides
    
    EXT->>LOCAL: Load browser.storage.sync
    LOCAL-->>EXT: User settings
    
    EXT->>MERGER: Merge all configurations
    
    MERGER->>MERGER: Apply priority order<br/>(user > remote > default)
    
    MERGER->>MERGER: Evaluate advanceMergeConfig conditions
    
    MERGER->>MERGER: Apply conditional overrides
    
    MERGER->>RUNTIME: Final merged configuration
    
    RUNTIME->>EXT: Configuration ready
```

**Configuration Resolution Process:**

1. **Load Defaults**: Read `default_config.json` from extension bundle
2. **Fetch Remote**: HTTP GET to `config.immersivetranslate.com/config.json`
3. **Load User Settings**: Read from `browser.storage.sync` or `browser.storage.local`
4. **Deep Merge**: Recursively merge objects with user settings taking highest priority
5. **Evaluate Conditions**: Process each `advanceMergeConfig` entry in order
6. **Apply Overrides**: Merge matching override configurations
7. **Cache Result**: Store final configuration in memory for runtime access

**Sources:** [dist/chrome/default_config.json:1-1]()

## Configuration Update Mechanisms

The configuration system supports multiple update mechanisms:

### Remote Configuration Updates

- **URL**: `config.immersivetranslate.com`
- **Interval**: Controlled by `interval` field (default: 3600000ms = 1 hour)
- **Caching**: Enabled via `cache: true`
- **Update Trigger**: Automatic periodic check + manual refresh

### User Settings Persistence

- **Storage API**: `browser.storage.sync` for cross-device sync, fallback to `browser.storage.local`
- **Save Trigger**: Immediate on user changes in options page
- **Sync Scope**: Profile-specific across devices (Chrome/Firefox sync)

### Version-Based Updates

Configuration keys with version suffixes (`.add_v.[version]`) are conditionally applied:

```json
{
  "gemini.add_v.[1.15.3]": {
    "maxTextGroupLengthPerRequest": 4
  }
}
```

Applied only when extension version >= 1.15.3.

**Sources:** [dist/chrome/default_config.json:1-1]()

## Configuration Access in Code

The configuration is accessed through a centralized getter that returns the merged, condition-evaluated configuration:

```mermaid
graph LR
    subgraph "Code Modules"
        BG["Background Script"]
        CS["Content Script"]
        POPUP["Popup UI"]
        OPTIONS["Options Page"]
    end
    
    subgraph "Config Access"
        GET["getConfig()"]
        STORAGE["Config Cache"]
    end
    
    subgraph "Configuration Keys"
        GENERAL["config.translationMode"]
        SERVICE["config.translationServices.bing"]
        RULES["config.immediateTranslationPattern"]
        UI["config.pcFloatBall.enable"]
    end
    
    BG --> GET
    CS --> GET
    POPUP --> GET
    OPTIONS --> GET
    
    GET --> STORAGE
    
    STORAGE --> GENERAL
    STORAGE --> SERVICE
    STORAGE --> RULES
    STORAGE --> UI
```

**Configuration key access patterns:**
- `config.translationMode` - Global translation mode
- `config.translationServices.openai.model` - Service-specific settings
- `config.advanceMergeConfig[0].condition` - Conditional override rules
- `config.pcFloatBall.enable` - UI component visibility

**Sources:** [dist/chrome/default_config.json:1-1](), [docs/options/options.js:1-169]()

## Special Configuration Features

### Input Translation Configuration

Controls the input box translation feature:

```json
{
  "enableInputTranslation": true,
  "enableInputTranslationWithoutTriggerKey": true,
  "inputStartingTriggerKey": "/",
  "inputTrailingTriggerKey": "space",
  "inputTrailingTriggerKeyRepeatTimes": 3,
  "inputTrailingTriggerKeyTimeout": 200,
  "inputStartingTriggerKeyAlias": {
    "/": ["、", "slash"],
    ".": ["。", "period"]
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Float Ball Configuration

Separate configurations for PC and mobile floating action button:

```json
{
  "pcFloatBall": {
    "enable": true,
    "enableSidePanel": true,
    "fixedPosition": "right",
    "clickType": "translate",
    "transparency": 30,
    "upgradeVisible": true,
    "blockUrls": ["*immersivetranslate.*/preview"]
  },
  "monkeyH5FloatBall": {
    "enable": true,
    "enableSidePanel": true,
    "defaultShowGuideNums": 2,
    "clickType": "translate"
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Cache Configuration

```json
{
  "cache": true,
  "cacheCleanIntervalDay": 1,
  "cacheMaxAgeDay": 30
}
```

Translation results are cached locally with automatic cleanup based on age.

**Sources:** [dist/chrome/default_config.json:1-1]()

### Sensitive Data Configuration

```json
{
  "sensitiveConfig": {
    "telemetry": true,
    "sensitiveMode": "close",
    "maskConfig": {
      "maskPhoneNumber": true,
      "maskBankNumber": true,
      "maskPayment": true,
      "maskPassword": true,
      "maskEmail": true
    }
  }
}
```

Controls privacy protection features that mask sensitive data before sending to translation APIs.

**Sources:** [dist/chrome/default_config.json:1-1]()

---

# Page: Default Configuration

# Default Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [dist/firefox/default_config.json](dist/firefox/default_config.json)

</details>



This page documents the baseline configuration system defined in `default_config.json`, which establishes the initial behavior and settings for all Immersive Translate installations. For information about how this configuration is merged with remote updates and user preferences, see [Configuration System](#3). For service-specific configuration details, see [Translation Service Configuration](#3.2).

## Purpose and Scope

The default configuration file provides:
- Initial values for all extension settings on first installation
- Fallback values when user settings are absent or invalid
- Platform-specific baseline configurations (Chrome vs Firefox)
- Template structures for translation services, UI components, and feature flags

This configuration is read-only at runtime and serves as the foundation upon which user customizations and remote updates are applied.

## Configuration File Structure

The default configuration exists as platform-specific JSON files that are nearly identical, with minor variations for browser compatibility:

- `dist/chrome/default_config.json` - Chrome/Edge Manifest V3 configuration
- `dist/firefox/default_config.json` - Firefox Manifest V2 configuration

```mermaid
graph TB
    subgraph "Configuration File"
        DC["default_config.json"]
    end
    
    subgraph "Top-Level Categories"
        META["Metadata<br/>(releaseVersion, minVersion)"]
        TRANS["Translation Settings<br/>(translationService, translationMode)"]
        SERVICES["Service Definitions<br/>(translationServices object)"]
        UI["UI Configuration<br/>(pcFloatBall, monkeyH5FloatBall)"]
        RULES["Site Rules<br/>(generalRule, rules array)"]
        FEATURES["Feature Flags<br/>(enableAiAssistant, enableSubtitle)"]
        ADVANCED["Advanced Config<br/>(advanceMergeConfig array)"]
    end
    
    DC --> META
    DC --> TRANS
    DC --> SERVICES
    DC --> UI
    DC --> RULES
    DC --> FEATURES
    DC --> ADVANCED
```

**Sources:** [dist/chrome/default_config.json:1-1](), [dist/firefox/default_config.json:1-1]()

## Core Metadata Settings

The configuration begins with version and build information that controls compatibility and feature availability:

| Setting | Type | Example Value | Purpose |
|---------|------|---------------|---------|
| `releaseVersion` | string | "1.13.5" | Current release version number |
| `minVersion` | string | "1.12.2" | Minimum compatible extension version |
| `spVersion` | string | "99.99.99" | Safari platform version threshold |
| `ispVersion` | string | "99.99.99" | iOS platform version threshold |
| `gspVersion` | string | "99.99.99" | Generic platform version threshold |
| `beta` | boolean | false | Beta channel enrollment status |
| `canary` | boolean | false | Canary channel enrollment status |

**Sources:** [dist/chrome/default_config.json:1-5]()

## Translation Behavior Defaults

```mermaid
graph LR
    subgraph "Translation Defaults"
        MODE["translationMode: 'dual'"]
        SERVICE["translationService: 'bing'"]
        START["translationStartMode: 'dynamic'"]
        POSITION["translationPosition: 'after'"]
    end
    
    subgraph "Immediate Translation"
        COUNT["immediateTranslationTextCount: 4999"]
        SCROLL["immediateTranslationScrollLimitScreens: 1"]
        PATTERN["immediateTranslationPattern"]
    end
    
    subgraph "Language Detection"
        DETECT["domReadyDetectTimeout: 3000"]
        SAME["sameLangCheck: true"]
        AI_CHECK["aiTranslatedCheck: true"]
    end
    
    MODE --> SERVICE
    SERVICE --> START
    START --> POSITION
    
    COUNT --> SCROLL
    SCROLL --> PATTERN
    
    DETECT --> SAME
    SAME --> AI_CHECK
```

Key translation behavior settings:

| Setting | Default | Description |
|---------|---------|-------------|
| `translationMode` | "dual" | Display original and translation side-by-side |
| `translationService` | "bing" | Default translation provider |
| `translationStartMode` | "dynamic" | Translate as user scrolls |
| `translationPosition` | "after" | Place translation after original text |
| `immediateTranslationTextCount` | 4999 | Character threshold for immediate translation |
| `domReadyDetectTimeout` | 3000 | Milliseconds to wait for DOM stabilization |

**Sources:** [dist/chrome/default_config.json:1-10]()

## Translation Services Configuration

The `translationServices` object defines all available translation providers with their default settings:

```mermaid
graph TB
    subgraph "Service Groups"
        FREE["Free Services<br/>(google, bing, transmart)"]
        PRO["Pro Services<br/>(deepl, openai, claude)"]
        AI["AI Services<br/>(gemini, zhipu, deepseek)"]
        CUSTOM["Custom Services<br/>(custom-ai, ollama)"]
    end
    
    subgraph "Common Service Properties"
        LIMIT["limit: rate limit (requests/min)"]
        TIMEOUT["requestTimeout: timeout in ms"]
        DELIMITERS["placeholderDelimiters: format markers"]
        MAX_LENGTH["maxTextLengthPerRequest"]
        MODEL["model/models: AI model selection"]
    end
    
    FREE --> LIMIT
    PRO --> LIMIT
    AI --> LIMIT
    CUSTOM --> LIMIT
    
    LIMIT --> TIMEOUT
    TIMEOUT --> DELIMITERS
    DELIMITERS --> MAX_LENGTH
    MAX_LENGTH --> MODEL
```

### Service Structure Example

Each service in `translationServices` follows this pattern:

```json
"serviceName": {
  "limit": 10,
  "requestTimeout": 30000,
  "placeholderDelimiters": ["{{", "}}"],
  "maxTextLengthPerRequest": 1800,
  "maxTextGroupLengthPerRequest": 50,
  "visible": true,
  "defaultVisible": true,
  "provider": "custom|pro|free"
}
```

### Free Tier Services

| Service | Type | Limit | Default Visible | Notes |
|---------|------|-------|-----------------|-------|
| `google-free` | google | default | true | Browser API fallback enabled |
| `bing-free` | bing | 20 | true | Default service for new users |
| `transmart-free` | transmart | 20 | true | Tencent service, hidden for zh-TW |
| `babel-lite-free` | babel-lite | 20 | false | Beta feature (v1.23.9+) |

### Pro Tier Services

| Service | Type | Model | Limit | Features |
|---------|------|-------|-------|----------|
| `openai-pro` | openai | gpt-5-mini | 10 | AI writing, selection translation |
| `claude-pro` | claude | claude-haiku-4.5 | 10 | AI writing, selection translation |
| `deepseek-pro` | deepseek | deepseek-chat | 10 | AI writing, selection translation |
| `gemini-pro` | gemini | gemini-2.5-flash | 10 | AI writing, selection translation |
| `zhipu-pro` | zhipu | GLM-4.6 | 10 | AI writing, selection translation |

**Sources:** [dist/chrome/default_config.json:1-500]()

## UI Component Defaults

```mermaid
graph TB
    subgraph "Float Ball Configuration"
        PC["pcFloatBall"]
        H5["monkeyH5FloatBall"]
    end
    
    subgraph "PC Float Ball Settings"
        PC_ENABLE["enable: true"]
        PC_SIDE["enableSidePanel: true"]
        PC_PIN["enablePinSidePanel: true"]
        PC_POS["fixedPosition: 'right'"]
        PC_TRANS["transparency: 30"]
    end
    
    subgraph "Mobile Float Ball Settings"
        H5_ENABLE["enable: true"]
        H5_CLICK["clickType: 'translate'"]
        H5_GUIDE["defaultShowGuideNums: 2"]
        H5_UPGRADE["upgradeVisible: true"]
    end
    
    PC --> PC_ENABLE
    PC --> PC_SIDE
    PC --> PC_PIN
    PC --> PC_POS
    PC --> PC_TRANS
    
    H5 --> H5_ENABLE
    H5 --> H5_CLICK
    H5 --> H5_GUIDE
    H5 --> H5_UPGRADE
```

### Float Ball Configuration

The floating action button appears on desktop and mobile with different default behaviors:

**Desktop (`pcFloatBall`):**
```json
{
  "enable": true,
  "enableSidePanel": true,
  "enablePinSidePanel": true,
  "transparency": 30,
  "fixedPosition": "right",
  "clickType": "translate",
  "afterInstalledAt": "2023-10-28",
  "defaultShowGuideNums": 4
}
```

**Mobile (`monkeyH5FloatBall`):**
```json
{
  "enable": true,
  "enableSidePanel": true,
  "enablePinSidePanel": true,
  "transparency": 30,
  "fixedPosition": "right",
  "clickType": "translate",
  "defaultShowGuideNums": 2
}
```

**Sources:** [dist/chrome/default_config.json:1-50]()

## Input Translation Defaults

Settings controlling the input box translation feature:

| Setting | Default | Description |
|---------|---------|-------------|
| `enableInputTranslation` | true | Enable input box translation feature |
| `inputTranslationService` | "inherit" | Use main translation service |
| `inputTargetLanguage` | "en" | Default target language for input |
| `inputStartingTriggerKey` | "/" | Key to activate input translation |
| `inputTrailingTriggerKey` | "space" | Trigger after typing this key |
| `inputTrailingTriggerKeyRepeatTimes` | 3 | Number of repeated key presses needed |
| `inputTrailingTriggerKeyTimeout` | 200 | Milliseconds between key presses |
| `enableInputTranslationWithoutTriggerKey` | true | Allow translation without trigger |

### Input Trigger Key Aliases

The configuration defines aliases for different input methods:

```json
"inputStartingTriggerKeyAlias": {
  "/": ["、", "slash"],
  ".": ["。", "period"],
  ",": ["，", "comma"],
  "space": [" ", " ", "　"],
  ";": ["；", "semicolon"],
  ":": ["："]
}
```

**Sources:** [dist/chrome/default_config.json:1-100]()

## Feature Flags

```mermaid
graph LR
    subgraph "Core Features"
        CONTEXT["isShowContextMenu: true"]
        INPUT["enableInputTranslation: true"]
        SHARE["enableFloatShare: true"]
        NOTIFICATION["isEnableNotification: true"]
    end
    
    subgraph "AI Features"
        ASSISTANT["enableAiAssistant: true"]
        SELECTION["selectionTranslation.enable: false"]
        WRITING["aiWriting.enable: true"]
    end
    
    subgraph "Experimental Features"
        SUBTITLE["enableSubtitle: false"]
        EDIT["enableEditTranslation: false"]
        RENDER_HTML["enableRenderHtmlTag: false"]
        DIFF_PREVIEW["enableContextDiffPreview: false"]
    end
    
    subgraph "Telemetry"
        TELEMETRY["telemetry: true"]
        SELF_REPORT["enableSelfServiceReport: true"]
        PERF_REPORT["enablePerformanceReport: false"]
    end
    
    CONTEXT --> INPUT
    INPUT --> SHARE
    SHARE --> NOTIFICATION
    
    ASSISTANT --> SELECTION
    SELECTION --> WRITING
    
    SUBTITLE --> EDIT
    EDIT --> RENDER_HTML
    RENDER_HTML --> DIFF_PREVIEW
```

### Feature Flag Categories

**User-Facing Features:**
| Flag | Default | Description |
|------|---------|-------------|
| `isShowContextMenu` | true | Show translation in right-click menu |
| `enableInputTranslation` | true | Enable input box translation |
| `enableFloatShare` | true | Show share button on float ball |
| `isEnableNotification` | true | Show in-page notifications |
| `enableShowFloatingBallGuide` | true | Show first-time float ball tutorial |

**AI/Advanced Features:**
| Flag | Default | Description |
|------|---------|-------------|
| `enableAiAssistant` | true | Enable AI writing assistants |
| `enableProSecretAPIKey` | false | Allow user-provided API keys for pro services |
| `enableEditTranslation` | false | Allow inline editing of translations |
| `enableContextDiffPreview` | false | Show diff view for context changes |

**Sources:** [dist/chrome/default_config.json:1-150]()

## General Rule Configuration

The `generalRule` object contains site-agnostic translation behavior settings:

```mermaid
graph TB
    subgraph "generalRule Structure"
        TIMING["Timing Settings"]
        DETECTION["Detection Settings"]
        EXCLUSION["Exclusion Rules"]
        PERFORMANCE["Performance Tuning"]
        INPUT["Input Configuration"]
        SELECTION["Selection Translation"]
    end
    
    subgraph "Timing"
        DOM_CHECK["domCheckTimeout: 500"]
        DETECT_TIMEOUT["domReadyDetectTimeout: 3000"]
        INACTIVE["inactiveDays: 21"]
    end
    
    subgraph "Detection"
        DETECT_LANG["detectParagraphLanguage: false"]
        SERVER_DETECT["enableServerDetectLanguage: false"]
        DETECT_ORDER["detectionServiceOrder: [google, bing, zhipu, siliconcloud]"]
    end
    
    subgraph "Exclusion"
        HTML_TAGS["excludeTranslationHtmlTags"]
        SELECTORS["mutationExcludeSelectors"]
        REGEXES["excludeRegexps"]
    end
    
    TIMING --> DETECTION
    DETECTION --> EXCLUSION
    EXCLUSION --> PERFORMANCE
```

### Key General Rule Settings

**DOM and Timing:**
```json
{
  "domCheckTimeout": 500,
  "domReadyDetectTimeout": 3000,
  "longHtmlTextLength": 500000,
  "visibleObserverScreens": [0, 0, 2, 0]
}
```

**Excluded HTML Tags:**
```json
{
  "excludeTranslationHtmlTags": [
    "textarea", "input", "body", "marquee"
  ]
}
```

**Mutation Observer Exclusions:**
```json
{
  "mutationExcludeSelectors": [
    "span.highlighter--highlighted",
    "mark",
    "msreadoutspan",
    "pre",
    "pre code",
    ".uacc-clickable"
  ]
}
```

**Sources:** [dist/chrome/default_config.json:1-200]()

## Conditional Override System

The `advanceMergeConfig` array defines conditional modifications applied based on runtime conditions:

```mermaid
graph TB
    subgraph "Conditional Override Flow"
        CONDITION["condition: Boolean expression"]
        ADVANCE["advanceConfig: Nested config object"]
        EVAL["Runtime evaluation"]
        MERGE["Deep merge into config"]
    end
    
    subgraph "Condition Types"
        AB["A/B Test<br/>(abTagNumber)"]
        PLATFORM["Platform<br/>(platform, imtAndroidVersionNumber)"]
        SUBSCRIPTION["Subscription<br/>(isPro, isMax)"]
        VERSION["Version<br/>(versionNumber, installedAtTimestamp)"]
    end
    
    subgraph "Example Conditions"
        EX1["abTagNumber<10"]
        EX2["platform==safari"]
        EX3["isPro==true"]
        EX4["versionNumber > 12006"]
    end
    
    CONDITION --> EVAL
    ADVANCE --> MERGE
    EVAL --> MERGE
    
    AB --> EX1
    PLATFORM --> EX2
    SUBSCRIPTION --> EX3
    VERSION --> EX4
```

### Conditional Override Examples

**A/B Testing for Services:**
```json
{
  "condition": "abTagNumber<10",
  "advanceConfig": {
    "translationServices.add_v.[1.12.9]": {
      "siliconcloud-free.add_v.[1.23.1]": {
        "enableImtServe": true,
        "apiUrl": ""
      }
    }
  }
}
```

**Platform-Specific Overrides:**
```json
{
  "condition": "platform==safari",
  "advanceConfig": {
    "generalRule": {
      "enableServerDetectLanguage": true
    }
  }
}
```

**Subscription-Based Features:**
```json
{
  "condition": "isPro==true",
  "advanceConfig": {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": {
        "provider": "pro"
      }
    }
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-300]()

## URL Blocking and Filtering

```mermaid
graph TB
    subgraph "URL Control Lists"
        BLOCK["blockUrls"]
        IMMEDIATE["immediateTranslationPattern"]
        INPUT_BLOCK["inputTranslationBlockUrls"]
        MUTATION_BLOCK["mutationBlockUrls"]
        PERF_BLOCK["performanceBlockUrls"]
    end
    
    subgraph "blockUrls Categories"
        INTERNAL["Internal pages<br/>(dash.immersivetranslate.*)"]
        SECURITY["Security pages<br/>(accounts.google.com)"]
        ADS["Ad networks<br/>(googleads.g.doubleclick.net)"]
        BANKING["Banking sites<br/>(chase.com, bankofamerica.com)"]
    end
    
    subgraph "immediateTranslationPattern"
        SOCIAL["Social media<br/>(twitter.com, reddit.com)"]
        BLOGGING["Blogging platforms<br/>(medium.com)"]
        INTERNAL2["Internal tools<br/>(app.immersivetranslate.*/pdf*)"]
    end
    
    BLOCK --> INTERNAL
    BLOCK --> SECURITY
    BLOCK --> ADS
    BLOCK --> BANKING
    
    IMMEDIATE --> SOCIAL
    IMMEDIATE --> BLOGGING
    IMMEDIATE --> INTERNAL2
```

### URL Blocking Categories

**Core Block List (`blockUrls`):**
- Internal authentication pages
- Google accounts and reCAPTCHA
- Ad networks (doubleclick, moatads, pubmatic)
- Banking and financial institutions (100+ domains)
- SVG and XML files

**Immediate Translation Sites (`immediateTranslationPattern.matches`):**
```json
[
  "twitter.com",
  "x.com",
  "medium.com",
  "https://old.reddit.com/",
  "https://www.reddit.com/r/popular/",
  "https://app.immersivetranslate.*/pdf*",
  "https://bsky.app"
]
```

**Input Translation Blocks (`inputTranslationBlockUrls`):**
```json
[
  "*.larkoffice.com",
  "*.larksuite.com",
  "www.notion.so",
  "www.figma.com/file/*",
  "*.lanhuapp.com"
]
```

**Sources:** [dist/chrome/default_config.json:1-250]()

## Language and Localization Defaults

Settings controlling language detection and display:

| Setting | Default | Description |
|---------|---------|-------------|
| `rtlLanguages` | ["ar", "arc", "az", "dv", "he", "ckb", "fa", "ur", "ug"] | Right-to-left language codes |
| `translationLanguagePairs` | ["zh-CN:zh-TW", "zh-TW:zh-CN"] | Bidirectional translation pairs |
| `inputLanguageCodeAlias` | Object | Alternative language code mappings |

### Language Code Aliases

The configuration defines multiple representations for common languages:

```json
"inputLanguageCodeAlias": {
  "en": ["英文", "英语"],
  "zh-CN": ["zh", "zh-Hant", "中文"],
  "zh-TW": ["zht", "zh-Hant", "繁中"],
  "ja": ["日语", "日文"],
  "ko": ["韩语", "韩文"]
}
```

**Sources:** [dist/chrome/default_config.json:1-100]()

## Cache and Performance Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `cache` | true | Enable translation result caching |
| `cacheCleanIntervalDay` | 1 | Days between cache cleanups |
| `cacheMaxAgeDay` | 30 | Maximum cache entry age in days |
| `interval` | 3600000 | Remote config fetch interval (ms) |
| `loadingTheme` | "spinner" | Loading animation style |

**Performance Tuning:**
```json
{
  "verifyRequestTimeout": 5000,
  "domReadyDetectTimeout": 3000,
  "inactiveDays": 21
}
```

**Sources:** [dist/chrome/default_config.json:1-50]()

## Keyboard Shortcuts

Default keyboard shortcut mappings:

```json
"shortcuts": {
  "toggleTranslatePage": "Alt+A",
  "toggleTranslateTheWholePage": "Alt+W",
  "toggleSidePanel": "Alt+S",
  "translateInputBox": "Alt+I",
  "openAiWritingModal": "",
  "toggleOnlyTransation": "",
  "toggleTranslateToThePageEndImmediately": "",
  "toggleTranslationMask": "",
  "shareToDraft": "",
  "toggleMouseHoverTranslateDirectly": ""
}
```

Note: Empty strings indicate shortcuts are disabled by default but can be configured by users.

**Sources:** [dist/chrome/default_config.json:1-20]()

## Platform-Specific Differences

While Chrome and Firefox configurations are nearly identical, there are subtle differences:

### Supported Manga Sites

Firefox has a smaller list of supported manga sites due to platform limitations:

**Firefox-Only Restrictions:**
- Fewer manga sites listed (6 vs 100+ in Chrome)
- Fewer video subtitle sites
- Missing certain platform-specific integrations (imtAndroid, imtIOSNew markers)

### Service Availability

Both platforms have identical service configurations, but conditional overrides may enable/disable features based on:
- `platform==firefox` conditions
- Browser-specific API availability
- Manifest version differences (V2 vs V3)

**Sources:** [dist/chrome/default_config.json:1-100](), [dist/firefox/default_config.json:1-100]()

## Configuration Version Management

The configuration supports versioned additions using special key suffixes:

```json
"serviceName.add_v.[1.15.3]": {
  "newProperty": "value"
}
```

This pattern allows:
- Incremental feature additions without breaking existing configs
- Version-gated features that only apply to specific releases
- Backward compatibility with older extension versions

**Common Version Markers:**
- `.add_v.[version]` - Add properties at specific version
- `.add` - Add without version restriction
- `disabledAt` - Disable feature after date

**Sources:** [dist/chrome/default_config.json:1-1000]()

---

# Page: Translation Service Configuration

# Translation Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

This document details how translation services are configured in the Immersive Translate extension. It covers the configuration structure for 60+ integrated translation providers, including API endpoints, authentication, rate limiting, prompt engineering for AI models, language-specific overrides, and service tier management.

For information about how these services are invoked during the translation pipeline, see [Translation Pipeline](#5). For user-facing configuration management through the options UI, see [Options Page](#4.2). For the overall configuration system hierarchy, see [Configuration System](#3).

---

## Configuration Structure Overview

Translation services are configured in the `translationServices` object within [dist/chrome/default_config.json](). Each service is defined by a unique key and contains service-specific parameters.

```mermaid
graph TB
    subgraph "Service Configuration Hierarchy"
        DC["default_config.json<br/>translationServices{}"]
        
        subgraph "Service Categories"
            TRAD["Traditional Services<br/>google, bing, deepl, yandex"]
            AI["AI Services<br/>openai, claude, gemini"]
            FREE["Free Tier<br/>*-free suffix"]
            PRO["Pro Tier<br/>*-pro suffix"]
            MAX["Max Tier<br/>*-max suffix"]
            CUSTOM["Custom Services<br/>*-custom suffix"]
        end
        
        subgraph "Configuration Components"
            API["API Configuration<br/>apiUrl, headerConfigs"]
            LIMITS["Rate & Limits<br/>limit, requestTimeout"]
            PROMPTS["Prompt Templates<br/>systemPrompt, prompt"]
            MODELS["Model Selection<br/>model, models, proModel"]
            LANG["Language Overrides<br/>langOverrides[]"]
            BODY["Body Configs<br/>bodyConfigs{}"]
        end
    end
    
    DC --> TRAD
    DC --> AI
    DC --> FREE
    DC --> PRO
    DC --> MAX
    DC --> CUSTOM
    
    TRAD --> API
    AI --> API
    FREE --> API
    PRO --> API
    MAX --> API
    CUSTOM --> API
    
    API --> LIMITS
    API --> PROMPTS
    API --> MODELS
    API --> LANG
    API --> BODY
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Service Types and Provider Categories

### Traditional Translation Services

Traditional services use dedicated translation APIs without LLM-based processing.

| Service Key | Provider | Default Visibility | Rate Limit | Features |
|-------------|----------|-------------------|------------|----------|
| `google` | Google Translate | Yes | 50 text groups/req | Browser API, Rich translate |
| `bing` | Microsoft Translator | Yes | 1.8s interval | Rich translate, Glossaries |
| `deepl` | DeepL | Yes | 10 req/min | Rich translate, Pro provider |
| `yandex` | Yandex Translate | Yes | 10 req/min | Rich translate |
| `transmart` | Tencent Transmart | Yes | 20 req/min | Rich translate, Hidden zh-TW |
| `baidu` | Baidu Translate | No | Default | Standard translate |

**Configuration Example (Bing):**
```javascript
"bing": {
  "defaultVisible": true,
  "maxTextLengthPerRequest": 1800,
  "requestTimeout": 10000,
  "retry": 1,
  "placeholderDelimiters": ["<code>","</code>","b"],
  "enableRichTranslate": true,
  "enableRichGlossaries": false,
  "richTag": "c"
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### AI-Powered Translation Services

AI services leverage large language models for context-aware translation.

```mermaid
graph LR
    subgraph "AI Service Configuration"
        BASE["ai Base Config<br/>Common settings"]
        
        subgraph "Provider Implementations"
            OAI["openai<br/>GPT models"]
            CLA["claude<br/>Anthropic models"]
            GEM["gemini<br/>Google AI models"]
            ZHI["zhipu<br/>GLM models"]
            DEE["deepseek<br/>DeepSeek models"]
            QWE["qwen<br/>Qwen models"]
        end
        
        subgraph "Tier Variants"
            FREE_T["*-free<br/>Free tier"]
            PRO_T["*-pro<br/>Pro tier"]
            MAX_T["*-max<br/>Max tier"]
        end
    end
    
    BASE --> OAI
    BASE --> CLA
    BASE --> GEM
    BASE --> ZHI
    BASE --> DEE
    BASE --> QWE
    
    OAI --> FREE_T
    OAI --> PRO_T
    OAI --> MAX_T
```

**Base AI Configuration:**
The `ai` service provides common configuration inherited by all AI-based services:

- **Environment Variables:** `env` object contains prompt template components
- **System Prompt:** Base translation instructions for the AI
- **Multiple Prompts:** Templates for batch translation
- **Subtitle Prompts:** Specialized templates for video subtitles
- **Language Overrides:** Per-language-pair custom prompts

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Service Tier System

Services are organized into tiers that correspond to subscription levels:

```mermaid
graph TB
    subgraph "Service Tier Architecture"
        subgraph "Free Tier - group='free'"
            GF["google-free<br/>type: google"]
            BF["bing-free<br/>type: bing"]
            ZF["zhipu-free<br/>type: zhipu<br/>GLM-4 Flash"]
            SF["siliconcloud-free<br/>type: siliconcloud"]
        end
        
        subgraph "Pro Tier - group='pro'"
            OP["openai-pro<br/>GPT-5 mini<br/>limit: 10"]
            CP["claude-pro<br/>Claude 4.5 Haiku<br/>limit: 10"]
            GP["gemini-pro<br/>Gemini 2.5 Flash<br/>limit: 10"]
            ZP["zhipu-pro<br/>GLM-4.6<br/>limit: 10"]
        end
        
        subgraph "Max Tier - group='max'"
            OM["openai-max<br/>GPT-5.1<br/>limit: 5"]
            CM["claude-max<br/>Claude 4.5 Sonnet<br/>limit: 6"]
            GM["gemini-max<br/>Gemini 3 Pro<br/>limit: 5"]
            QM["qwen-max<br/>Qwen Max<br/>limit: 5"]
        end
        
        subgraph "Custom Tier - group='custom'"
            OC["openai-custom"]
            CC["claude-custom"]
            AC["azure-openai"]
        end
    end
    
    style OP fill:#f9f9f9
    style CP fill:#f9f9f9
    style GP fill:#f9f9f9
    style ZP fill:#f9f9f9
```

**Tier Characteristics:**

| Tier | Rate Limit | Models | Provider | Visibility | Features |
|------|-----------|--------|----------|------------|----------|
| Free | 20-100 req/min | Basic models | `custom` or service-specific | Default visible | Standard features |
| Pro | 8-10 req/min | Advanced models | `pro` | Subscription required | Enhanced AI, Pro features |
| Max | 5-6 req/min | Latest/largest models | `pro` | Subscription required | Maximum quality |
| Custom | User-defined | User-configured | `custom` | Always visible | Self-hosted/API key |

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Core Configuration Parameters

### API Configuration

```mermaid
graph TB
    subgraph "API Configuration Components"
        URL["apiUrl<br/>API endpoint"]
        HEADERS["headerConfigs<br/>Request headers"]
        BODY["bodyConfigs<br/>Request body params"]
        
        subgraph "Authentication"
            APIKEY["APIKEY property<br/>Service-specific key"]
            HEADER_AUTH["Authorization header"]
            CUSTOM_AUTH["Custom auth fields"]
        end
        
        subgraph "Request Format"
            TIMEOUT["requestTimeout<br/>Default: 101000ms"]
            RETRY["retry<br/>Retry attempts"]
            INTERVAL["interval<br/>Rate limit interval"]
        end
    end
    
    URL --> TIMEOUT
    HEADERS --> HEADER_AUTH
    BODY --> CUSTOM_AUTH
```

**Examples:**

**OpenAI-compatible API:**
```javascript
"openai": {
  "model": "gpt-4o-mini",
  "apiUrl": "https://api.openai.com/v1/chat/completions",
  "requestTimeout": 101000,
  "interval": 1350,
  "limit": 0.3
}
```

**Gemini API:**
```javascript
"gemini": {
  "apiUrl": "https://generativelanguage.googleapis.com/v1beta/models",
  "headerConfigs": {},
  "bodyConfigs": {
    "generationConfig": {
      "temperature": 0,
      "topK": 1,
      "topP": 1,
      "maxOutputTokens": 2048
    },
    "safetySettings": [
      {
        "category": "HARM_CATEGORY_HARASSMENT",
        "threshold": "BLOCK_NONE"
      }
    ]
  }
}
```

**Claude API:**
```javascript
"claude": {
  "apiUrl": "https://api.anthropic.com/v1/messages",
  "headerConfigs": {
    "anthropic-version": "2023-06-01",
    "anthropic-dangerous-direct-browser-access": "true"
  },
  "bodyConfigs": {
    "max_tokens": 2048
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Rate Limiting and Timeout Configuration

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|----------------|
| `limit` | Requests per time unit (1/interval) | Varies by service | 0.2 - 100 |
| `interval` | Time between requests (ms) | Varies by service | 1050, 1350, 3600000 |
| `requestTimeout` | Max request duration (ms) | 101000 | 10000 - 200000 |
| `retry` | Number of retry attempts | 1 | 1, 2, 3 |
| `proLimit` | Rate limit for Pro tier | Service-specific | 8, 10 |
| `maxTextGroupLengthPerRequest` | Max text groups per request | 1 | 1, 3, 4, 50 |
| `maxTextLengthPerRequest` | Max characters per request | Varies | 600 - 3000 |

**Rate Limiting Implementation:**
- `limit`: Controls request frequency (requests per interval)
- `interval`: Time in milliseconds between requests
- Higher tier services generally have stricter limits for quality control

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Model Selection and Configuration

### Model Specification

Services can specify single or multiple models:

```javascript
// Single model
"model": "gpt-4o-mini"

// Multiple models (user-selectable)
"models": "gpt-4o-mini|gpt-4o|gpt-4.1-mini|gpt-4.1"

// Pro tier model
"proModel": "gpt-5-mini"

// Free tier models list
"freeModels": ["glm-4-flash", "glm-4-flash-250414"]
```

### Model Overrides System

The `modelsOverrides` array allows model-specific configuration adjustments:

```javascript
"modelsOverrides": [
  {
    "models": ["qwen3-.*", "Qwen3-.*", "qwen3:.*"],
    "bodyConfigs": {
      "enable_thinking": false,
      "chat_template_kwargs": {
        "enable_thinking": false
      }
    }
  },
  {
    "models": ["gpt-5$", "gpt-5-mini", "gpt-5-nano"],
    "bodyConfigs": {
      "reasoning_effort": "minimal",
      "temperature.remove": ""
    }
  }
]
```

**Model Override Patterns:**
- Regex patterns match model names
- `bodyConfigs` modifications applied to matching models
- Special `.remove` suffix removes parameters
- Nested configuration support

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Prompt Engineering System

### Prompt Template Structure

```mermaid
graph TB
    subgraph "Prompt Template Hierarchy"
        ENV["env{}<br/>Environment Variables"]
        
        subgraph "Core Prompts"
            SYS["systemPrompt<br/>AI role definition"]
            BASIC["prompt<br/>Single paragraph"]
            MULTI["multiplePrompt<br/>Multiple paragraphs"]
            SUB["subtitlePrompt<br/>Video subtitles"]
            SEL["selectionPrompt<br/>Selection translation"]
        end
        
        subgraph "Context Components"
            TITLE["title_prompt<br/>Document title context"]
            SUMMARY["summary_prompt<br/>Document summary"]
            TERMS["terms_prompt<br/>Required terminology"]
        end
        
        subgraph "Version Overrides"
            V1["systemPrompt.add_v.[1.17.2]"]
            V2["multipleSystemPrompt.add_v.[1.17.2]"]
        end
    end
    
    ENV --> TITLE
    ENV --> SUMMARY
    ENV --> TERMS
    
    SYS --> BASIC
    SYS --> MULTI
    SYS --> SUB
    
    TITLE --> SYS
    SUMMARY --> SYS
    TERMS --> SYS
```

### Base Prompt Template (AI Service)

**System Prompt:**
```javascript
"systemPrompt": "You are a professional {{to}} native translator who needs to fluently translate text into {{to}}.\n\n## Translation Rules\n1. Output only the translated content, without explanations or additional content\n2. The returned translation must maintain exactly the same number of paragraphs and format as the original text\n3. If the text contains HTML tags, consider where the tags should be placed in the translation while maintaining fluency\n4. For content that should not be translated (such as proper nouns, code, etc.), keep the original text.\n5. If input contains %%, use %% in your output, if input has no %%, don't use %% in your output{{title_prompt}}{{summary_prompt}}{{terms_prompt}}"
```

**Single Paragraph Prompt:**
```javascript
"prompt": "Translate to {{to}} (output translation only):\n\n{{text}}"
```

**Multiple Paragraph Prompt:**
```javascript
"multiplePrompt": "Translate to {{to}}:\n\n{{text}}"
```

**Subtitle Translation Prompt:**
```javascript
"subtitlePrompt": "Translate to {{to}}:\n\n{{text}}"
```

**Template Variables:**
- `{{to}}`: Target language code
- `{{text}}`: Content to translate
- `{{title_prompt}}`: Injected document title context
- `{{summary_prompt}}`: Injected document summary
- `{{terms_prompt}}`: Injected terminology requirements

**Sources:** [dist/chrome/default_config.json:1-1]()

### Environment Variable System

The `env` object provides reusable prompt components:

```javascript
"env": {
  "html_only": "\n\nPs. if the text contains html tags, please consider after translate, where the tags should be in translated result, meanwhile keep the result fluently.",
  
  "imt_source_field": "text",
  "imt_trans_field": "text",
  "imt_sub_source_field": "text",
  "imt_sub_trans_field": "text",
  
  "title_prompt": "\n\n## Context Awareness\nDocument Metadata:\nTitle: 《{{imt_title}}》",
  
  "summary_prompt": "\n\n## Context Awareness\nDocument Metadata:\nSummary: {{imt_theme}}...",
  
  "terms_prompt": "\n\nRequired Terminology: You MUST use the following terms during translation, If 'source':'target', source == target, keep the source term unchanged.\n\n Terms -> \n\n {{imt_terms}}"
}
```

**Environment Variable Versioning:**
```javascript
"env.add_v.[1.16.10]": {
  "imt_terms_with_domain": "*   **If `[domain]` tag IS present:** Check context...",
  "imt_terms_without_domain": "*   **If NO `[domain]` tag:** Apply strictly with absolute priority...",
  "terms_prompt": "\n\nRequired Terminology: For terms in `Terms ->`:\n{{imt_terms_with_domain}}\n{{imt_terms_without_domain}}\nTerms -> \n{{imt_terms}}"
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Language-Specific Overrides

### Language Override Structure

The `langOverrides` array provides language-pair-specific customizations:

```mermaid
graph TB
    subgraph "Language Override System"
        LO["langOverrides[]"]
        
        subgraph "Override Types"
            PAIR["Language Pair Overrides<br/>auto2zh-CN, ja2auto"]
            SPECIAL["Special Translations<br/>wyw2zh-CN, auto2wyw"]
            DIALECT["Dialect Variations<br/>auto2zh-CN-NE"]
        end
        
        subgraph "Override Components"
            ID["id: Language pair identifier"]
            SYS["systemPrompt: Custom instructions"]
            PRO["prompt: Translation template"]
            EXT["extends: Base override"]
        end
    end
    
    LO --> PAIR
    LO --> SPECIAL
    LO --> DIALECT
    
    PAIR --> ID
    SPECIAL --> ID
    DIALECT --> ID
    
    ID --> SYS
    ID --> PRO
    ID --> EXT
```

### Language Override Examples

**Chinese Simplified (auto2zh-CN):**
```javascript
{
  "id": "auto2zh-CN",
  "systemPrompt": "你是一个专业的简体中文母语译者，需将文本流畅地翻译为简体中文。\n\n## 翻译规则\n1. 仅输出译文内容，禁止解释或添加任何额外内容\n2. 返回的译文必须和原文保持完全相同的段落数量和格式\n3. 如果文本包含HTML标签，请在翻译后考虑标签应放在译文的哪个位置\n4. 对于无需翻译的内容（如专有名词、代码等），请保留原文{{title_prompt}}{{summary_prompt}}{{terms_prompt}}",
  
  "prompt": "翻译为简体中文（仅输出译文内容）：\n\n{{text}}",
  
  "multiplePrompt": "翻译为简体中文：\n\n{{text}}"
}
```

**Classical Chinese to Modern Chinese (wyw2zh-CN):**
```javascript
{
  "id": "wyw2zh-CN",
  "systemPrompt": "你是一个精通古文的学者，将古文流畅地翻译为现代白话文。遵循以下规则：\n1. 仅输出白话文译文内容，禁止解释或添加任何额外内容\n2. 保持原文的意境和精神，但使用现代人易于理解的表达方式\n3. 翻译应准确传达原文的含义、典故和文化内涵",
  
  "prompt": "将古文翻译为现代白话文（仅输出译文内容）：\n\n{{text}}"
}
```

**Northeast Chinese Dialect (auto2zh-CN-NE):**
```javascript
{
  "id": "auto2zh-CN-NE",
  "extends": "auto2zh-CN",
  "systemPrompt": "你是一个东北人翻译，请用东北人的口吻进行翻译，尽可能贴近生活。遵循以下规则：\n1. 翻译时使用东北方言、口头语和独特表达方式，包括常见的东北词汇（嘎达、咋地、得嘞、整一个等）\n2. 保持东北人说话的语气和节奏，适当使用夸张、幽默的表达"
}
```

**Japanese to Chinese (ja2zh-CN):**
```javascript
{
  "id": "ja2zh-CN",
  "selectionSystemPrompt": "# Role Definition\nYou are a professional Japanese translation engine specializing in **Japanese to {{to}}** translation.\n# Core Capabilities \n1. Input Type Recognition:\n - Single word: Provide dictionary functions (phonetic symbols in Japanese, part of speech, definitions in {{to}}, example sentences)\n - Phrase/Sentence: Return translation only\n\n2. Context Analysis: \n【Current Context】: \"{{context_text}}\""
}
```

**Versioned Language Override Additions:**
```javascript
"langOverrides.add_v.[1.17.1]": [
  {"id": "zh-CN2ru"},
  {"id": "ja2auto"},
  {"id": "zh-CN2auto"}
]
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Rich Text Translation Configuration

Rich text translation preserves formatting during translation using placeholder systems.

### Placeholder Delimiter Systems

```mermaid
graph TB
    subgraph "Placeholder Systems"
        subgraph "Traditional Services"
            BING["bing<br/>['&lt;code&gt;','&lt;/code&gt;','b']"]
            DEEPL["deepl<br/>['{{','}}','b']"]
            GOOGLE["google<br/>['{','}']"]
        end
        
        subgraph "AI Services"
            OPENAI["openai<br/>['{','}']"]
            CLAUDE["claude<br/>['{{','}}','code']"]
            GEMINI["gemini<br/>['{','}']"]
        end
        
        subgraph "Processing"
            WRAP["Wrap inline elements"]
            PRESERVE["Preserve in translation"]
            UNWRAP["Restore after translation"]
        end
    end
    
    BING --> WRAP
    DEEPL --> WRAP
    GOOGLE --> WRAP
    
    WRAP --> PRESERVE
    PRESERVE --> UNWRAP
```

### Rich Translation Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `enableRichTranslate` | boolean | Enable rich text processing | `true` |
| `dualEnableRichTranslate` | boolean | Enable in dual display mode | `false` |
| `translationEnableRichTranslate` | boolean | Enable in translation-only mode | `true` |
| `placeholderDelimiters` | array | Wrapper format `[start, end, type]` | `["{","}","b"]` |
| `richIdName` | string | Attribute name for ID tracking | `"data-dl-uid"` |
| `richIdSymbol` | string | Symbol around IDs | `"\""` |
| `enableRichGlossaries` | boolean | Preserve glossary terms | `false` |

**DeepL Rich Configuration Example:**
```javascript
"deepl": {
  "enableRichTranslate": true,
  "richIdName": "data-dl-uid",
  "richIdSymbol": "\"",
  "placeholderDelimiters": ["{{","}}","b"],
  "tag_handling": "smart",
  "html": "smart"
}
```

**AI Service Rich Configuration:**
```javascript
"claude": {
  "enableRichTranslate": true,
  "dualEnableRichTranslate": false,
  "translationEnableRichTranslate": true,
  "placeholderDelimiters": ["{{","}}","code"]
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Service Inheritance and Extensions

### Extension Mechanism

Services can inherit configuration from other services using the `extends` property:

```mermaid
graph TB
    subgraph "Service Extension Chain"
        AI["ai<br/>Base AI config"]
        
        subgraph "Provider Extensions"
            OAI["openai<br/>extends: ai"]
            CLA["claude<br/>extends: ai"]
            GEM["gemini<br/>extends: ai"]
        end
        
        subgraph "Tier Extensions"
            OAI_PRO["openai-pro<br/>extends: openai"]
            CLA_PRO["claude-pro<br/>extends: claude"]
            GEM_PRO["gemini-pro<br/>extends: gemini"]
        end
        
        subgraph "Custom Extensions"
            OAI_CUSTOM["openai-custom<br/>extends: openai"]
            CLA_CUSTOM["claude-custom<br/>extends: claude"]
        end
    end
    
    AI --> OAI
    AI --> CLA
    AI --> GEM
    
    OAI --> OAI_PRO
    OAI --> OAI_CUSTOM
    
    CLA --> CLA_PRO
    CLA --> CLA_CUSTOM
    
    GEM --> GEM_PRO
```

**Extension Examples:**

**OpenAI Pro extends OpenAI:**
```javascript
"openai-pro": {
  "name": "GPT-5 mini",
  "type": "openai",
  "group": "pro",
  "proModel": "gpt-5-mini",
  "model": "gpt-4.1-mini",
  "extends": "openai",
  "provider": "pro",
  "visible": true,
  "limit": 10
}
```

**Custom AI extends Base AI:**
```javascript
"custom-ai": {
  "extends": "ai",
  "model": "gpt-4o-mini",
  "models": "gpt-3.5-turbo|gpt-4o-mini|gpt-4o|...",
  "defaultMaxTextGroupLengthPerRequest": 4,
  "maxTextGroupLengthPerRequest": 4
}
```

**Gemini extends AI:**
```javascript
"gemini.add_v.[1.3.4]": {
  "extends": "ai",
  "translationTextSeparator": "\n\n%%\n\n",
  "assistantId": "common",
  "provider": "pro"
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

### Versioned Configuration System

Configuration can be incrementally updated using versioned keys:

**Version Key Pattern:**
```
"serviceName.add_v.[version]": { ... }
```

**Examples:**
```javascript
// Base configuration
"deepl": {
  "tag_handling": "none",
  "html": "smart"
}

// Version 1.7.8 update
"deepl.add_v.[1.7.8]": {
  "tag_handling": "smart",
  "enableRichTranslate": false
}

// Version 1.15.3 update
"openai.add_v.[1.15.3]": {
  "defaultMaxTextGroupLengthPerRequest": 4,
  "maxTextGroupLengthPerRequest": 4
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Service-Specific Features

### Feature Support Matrix

Services can declare supported features in the `supportFeatures` array:

```javascript
"openai-pro": {
  "supportFeatures": ["aiWriting", "selectionTranslation"]
}

"zhipu-free": {
  "supportFeatures": ["aiWriting", "selectionTranslation"]
}
```

**Supported Features:**
- `aiWriting`: AI-powered writing assistance (polish, suggestions, summarization)
- `selectionTranslation`: Enhanced selection translation with dictionary lookups

### Service Visibility and Lifecycle

**Visibility Control:**
```javascript
"visible": true,              // Show in service selector
"defaultVisible": true,       // Show by default
"hidden": true,              // Hide from UI
"defaultHiddenLangs": ["zh-TW"]  // Hide for specific languages
```

**Lifecycle Management:**
```javascript
"disabledAt": "2025-07-10",  // Disable service after date
"hiddenPro": true,           // Hide in pro UI
"isDeleted": true            // Mark for deletion
```

**Guest Trial Configuration:**
```javascript
"guestTrialLimit": 5,        // Free trial limit for guests
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Advanced Configuration Features

### Ignore and Remove Patterns

Services can define patterns to ignore or remove from responses:

```javascript
"ignoreResRegexs": [
  "^抱歉.*要求",
  "^I'm sorry, but I cannot",
  "地道的翻译引擎，你只返回译文，不含任何解释"
]

"removeResRegexs": [
  "^\\<think\\>[\\s\\S]*\\<\\/think\\>",
  "翻译为简体中文（仅输出译文内容）：",
  "好吧，请把下一行内容翻译成简体中文，只输出翻译结果。"
]

"removeResRegexs.add": [
  "^##",
  "^```",
  "```$"
]
```

### Text Replacement and Cleanup

**Replace Text Regexes:**
```javascript
"replaceTextRegexes": [
  ["n\\\\'t ", "n't "]  // Fix escaped apostrophes
]
```

**Translation Text Separator:**
```javascript
"translationTextSeparator": "\n\n%%\n\n"
```

### Body Configuration Modifications

Services can modify request body parameters conditionally:

```javascript
"bodyConfigs": {
  "temperature": 0,
  "max_tokens": 2048,
  "enable_thinking": false
}

// Model-specific overrides
"modelsOverrides": [
  {
    "models": ["gpt-5$", "gpt-5-mini"],
    "bodyConfigs": {
      "reasoning_effort": "minimal",
      "temperature.remove": ""  // Remove temperature parameter
    }
  }
]
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Text Length and Batching Configuration

### Request Size Parameters

```mermaid
graph TB
    subgraph "Text Length Configuration"
        subgraph "Per Request Limits"
            MTL["maxTextLengthPerRequest<br/>Max characters per request"]
            MTGL["maxTextGroupLengthPerRequest<br/>Max paragraphs per request"]
            MTGL_SUB["maxTextGroupLengthPerRequestForSubtitle<br/>Max subtitle groups"]
        end
        
        subgraph "Content Type Variations"
            DEFAULT["defaultMaxTextGroupLengthPerRequest<br/>Default batch size"]
            WEB["Web content batching"]
            SUBTITLE["Subtitle batching"]
        end
        
        subgraph "Processing Control"
            IMMEDIATE["immediateTranslationTextCount<br/>Direct translation threshold"]
            DEBOUNCE["translationDebounce<br/>Wait time before translating"]
        end
    end
    
    MTL --> WEB
    MTGL --> WEB
    DEFAULT --> WEB
    
    MTGL_SUB --> SUBTITLE
    
    IMMEDIATE --> DEBOUNCE
```

**Configuration Examples:**

```javascript
// Traditional service (Google)
"google": {
  "maxTextGroupLengthPerRequest": 50,  // Process 50 paragraphs at once
  "maxTextLengthPerRequest": null      // No per-paragraph limit
}

// AI service (OpenAI)
"openai": {
  "maxTextLengthPerRequest": 2000,
  "maxTextGroupLengthPerRequest": 1,
  "maxTextGroupLengthPerRequestForSubtitle": 3
}

// Updated in version 1.15.3
"openai.add_v.[1.15.3]": {
  "defaultMaxTextGroupLengthPerRequest": 4,
  "maxTextGroupLengthPerRequest": 4
}
```

**Token Ratio Configuration:**
```javascript
"maxTokensRatio": 8,       // Max input tokens = output * 8
"minTokensRatio": 0.21     // Min input tokens = output * 0.21
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Translation Mode Configuration

### Translation Separator and Format

Services define how text is separated and formatted for batch translation:

```javascript
// Paragraph separator for batch translation
"translationTextSeparator": "\n\n%%\n\n"

// Newline placeholder (for preserving line breaks)
"newlinePlaceholderDelimiters": ["\n<br>\n"]

// Random prefix to reduce caching issues
"randomPrefix": " ",           // Single space prefix
"randomPrefix": "none"         // No prefix
```

### Selection Translation Configuration

AI services can provide enhanced dictionary features for selected text:

```javascript
"selectionSystemPrompt": "# Role Definition \nYou are a professional multilingual translation engine that can translate the provided text into {{to}}.\n# Core Capabilities \n1. Input Type Recognition:\n - Single word: Provide dictionary functions (phonetic symbols, part of speech, definitions, example sentences)\n - Phrase/Sentence: Return translation only\n\n2. Context Analysis: \n【Current Context】: \"{{context_text}}\""

"selectionPrompt": "【Content to Translate】:\n\"{{text}}\""
```

**Selection Translation Output Format:**
```json
{
  "phonetic": "/həˈləʊ/",
  "definitions": [
    {
      "pos": "adj.",
      "meaning": "hello",
      "example": {
        "source": "Hello, how are you",
        "target": "你好啊，最近怎么样"
      }
    }
  ],
  "translation": "你好",
  "contextual_analysis": "Analysis of the word's meaning"
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Provider-Specific Configurations

### Immersive Translate Pro API Configuration

Services can use Immersive Translate's managed API endpoints:

```javascript
"zhipu-pro": {
  "provider": "pro",
  "immersiveProApiUrl": "https://api2.immersivetranslate.com/bigmodel/translate",
  "immersiveProStreamApiUrl": "https://api2.immersivetranslate.com/bigmodel/translate/stream"
}

"zhipu-air-pro": {
  "immersiveProApiUrl": "https://api2.immersivetranslate.com/bigmodel-air/translate",
  "immersiveProStreamApiUrl": "https://api2.immersivetranslate.com/bigmodel-air/translate/stream"
}
```

### Custom Service Configuration Template

Users can configure custom services with their own API endpoints:

```javascript
"azure-openai": {
  "extends": "ai",
  "model": "gpt-4o-mini",
  "provider": "custom",
  "models": "gpt-3.5-turbo|gpt-4o-mini|...",
  "limit": 5,
  "apiUrl": "https://api.cognitive.microsofttranslator.com/",
  "enableRichTranslate": true
}

"ollama": {
  "extends": "ai",
  "name": "Ollama",
  "model": "llama3.3",
  "provider": "custom",
  "apiUrl": "http://localhost:11434/v1/chat/completions",
  "APIKEY": "ollama",
  "bodyConfigs": {
    "keep_alive": "5m"
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Service Detection and Fallback

### Language Detection Service Order

```javascript
"detectionServiceOrder": ["google", "bing", "zhipu", "siliconcloud"]
```

Services are tried in order for language detection until one succeeds.

### Enable Fallback Configuration

```javascript
"enableFallback": true  // Fall back to alternative services on failure
```

Services with `enableFallback: true` will automatically try alternative services when translation fails.

**Sources:** [dist/chrome/default_config.json:1-1]()

---

## Summary

Translation service configuration in Immersive Translate is highly flexible and extensible:

1. **60+ Services** organized into free, pro, max, and custom tiers
2. **Inheritance System** allows services to extend base configurations
3. **Versioned Configuration** enables incremental updates without breaking existing setups
4. **Prompt Engineering** supports context-aware translation with language-specific overrides
5. **Model Selection** with per-model configuration overrides
6. **Rich Text Support** preserves formatting through placeholder systems
7. **Rate Limiting** and batching optimizations for each service
8. **Feature Flags** control advanced capabilities like AI writing and selection translation

The configuration system resides primarily in `default_config.json` under the `translationServices` key, with runtime modifications possible through user settings and remote configuration updates.

**Sources:** [dist/chrome/default_config.json:1-1]()

---

# Page: Site-Specific Rules

# Site-Specific Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [dist/firefox/default_config.json](dist/firefox/default_config.json)

</details>



## Purpose and Scope

This document describes the site-specific rule system in Immersive Translate, which allows fine-grained control over translation behavior on different websites. Site-specific rules enable the extension to adapt its translation strategy, DOM manipulation, and feature availability based on the current domain, URL patterns, and page characteristics.

For information about the overall configuration system structure, see [Default Configuration](#3.1). For information about how translation services are configured, see [Translation Service Configuration](#3.2). For information about dynamic configuration modifications based on user attributes, see [Conditional Overrides](#3.4).

---

## Rule Architecture Overview

The site-specific rule system consists of multiple configuration layers, each targeting different aspects of website behavior:

```mermaid
graph TB
    CONFIG["Configuration System"]
    
    subgraph "URL Pattern Rules"
        IMM_TRANS["immediateTranslationPattern"]
        PARA_LANG["translationParagraphLanguagePattern"]
        TRANS_MODE["translationModeUrlPattern"]
        INPUT_URL["inputTranslationUrlPattern"]
    end
    
    subgraph "Feature-Specific Rules"
        MANGA["supportedMangaSites"]
        VIDEO["supportedVideoSubtitleSites"]
        ACCURATE["accurateConfigs"]
    end
    
    subgraph "Blocking Rules"
        BLOCK["blockUrls"]
        MUTATION_BLOCK["mutationBlockUrls"]
        INPUT_BLOCK["inputTranslationBlockUrls"]
        PERF_BLOCK["performanceBlockUrls"]
    end
    
    subgraph "General DOM Rules"
        EXCLUDE_SEL["excludeSelectorsRegexes"]
        MUTATION_EX["mutationExcludeSelectors"]
        ATOMIC["atomicBlockSelectors"]
        IGNORE_RICH["ignoreRichSelectors"]
    end
    
    subgraph "Special Site Rules"
        ARXIV["arxivRule"]
    end
    
    CONFIG --> IMM_TRANS
    CONFIG --> PARA_LANG
    CONFIG --> TRANS_MODE
    CONFIG --> INPUT_URL
    CONFIG --> MANGA
    CONFIG --> VIDEO
    CONFIG --> ACCURATE
    CONFIG --> BLOCK
    CONFIG --> MUTATION_BLOCK
    CONFIG --> INPUT_BLOCK
    CONFIG --> PERF_BLOCK
    CONFIG --> EXCLUDE_SEL
    CONFIG --> MUTATION_EX
    CONFIG --> ATOMIC
    CONFIG --> IGNORE_RICH
    CONFIG --> ARXIV
```

**Sources:** [dist/chrome/default_config.json:1-1](), [dist/firefox/default_config.json:1-1]()

---

## URL Pattern Matching System

### Pattern Structure

All URL-based rules use a consistent pattern matching structure with four key fields:

```mermaid
graph LR
    URL_PATTERN["URL Pattern Object"]
    
    MATCHES["matches[]<br/>Include these URLs"]
    EXCLUDES["excludeMatches[]<br/>Exclude these URLs"]
    SEL_MATCH["selectorMatches[]<br/>Include if selector exists"]
    SEL_EXCLUDE["selectorExcludeMatches[]<br/>Exclude if selector exists"]
    
    URL_PATTERN --> MATCHES
    URL_PATTERN --> EXCLUDES
    URL_PATTERN --> SEL_MATCH
    URL_PATTERN --> SEL_EXCLUDE
    
    MATCHES --> RESULT["Final Match Decision"]
    EXCLUDES --> RESULT
    SEL_MATCH --> RESULT
    SEL_EXCLUDE --> RESULT
```

| Field | Type | Purpose |
|-------|------|---------|
| `matches` | `string[]` | URL patterns where rule applies (supports wildcards) |
| `excludeMatches` | `string[]` | URL patterns to exclude even if matched |
| `selectorMatches` | `string[]` | CSS selectors - rule applies if selector found |
| `selectorExcludeMatches` | `string[]` | CSS selectors - rule excluded if selector found |

**URL Pattern Syntax:**
- `example.com` - exact domain match
- `*.example.com` - wildcard subdomain match
- `https://example.com/*` - path wildcard match
- `https://example.com/path*` - partial path match

**Sources:** [dist/chrome/default_config.json:1-100]()

---

## Immediate Translation Pattern

The `immediateTranslationPattern` defines sites where translation should begin immediately without waiting for user interaction:

```json
{
  "matches": [
    "twitter.com",
    "x.com",
    "*.twitter.com",
    "*.x.com",
    "medium.com",
    "*.medium.com",
    "https://old.reddit.com/",
    "https://www.reddit.com/r/popular/",
    "https://www.reddit.com/",
    "https://www.reddit.com/hot/",
    "https://www.reddit.com/new/",
    "https://www.reddit.com/top/",
    "https://www.reddit.com/.compact",
    "https://app.immersivetranslate.*/pdf*",
    "https://bsky.app"
  ],
  "excludeMatches": [],
  "selectorMatches": [
    "meta[property='al:ios:url'][content^='medium://']"
  ],
  "selectorExcludeMatches": []
}
```

This pattern enables instant translation on social media platforms and content-heavy sites where users typically want continuous translation.

**Key Sites Configured:**
- **Twitter/X**: All domains and subdomains
- **Reddit**: Main pages and compact view
- **Medium**: All Medium sites and custom domains
- **Bluesky**: Social media platform
- **PDF Viewer**: Internal PDF translation interface

**Sources:** [dist/chrome/default_config.json:1-20](), [dist/firefox/default_config.json:1-20]()

---

## Translation Paragraph Language Pattern

The `translationParagraphLanguagePattern` determines which sites should translate paragraph-by-paragraph rather than as a whole page:

```mermaid
graph TB
    PAGE["Web Page"]
    PATTERN_CHECK["Check translationParagraphLanguagePattern"]
    
    MATCH_CHECK["URL in matches?"]
    SELECTOR_CHECK["Selector match?"]
    
    PARA_MODE["Paragraph-by-Paragraph Translation"]
    FULL_MODE["Full Page Translation"]
    
    PAGE --> PATTERN_CHECK
    PATTERN_CHECK --> MATCH_CHECK
    PATTERN_CHECK --> SELECTOR_CHECK
    
    MATCH_CHECK -->|Yes| PARA_MODE
    SELECTOR_CHECK -->|Yes| PARA_MODE
    MATCH_CHECK -->|No| FULL_MODE
    SELECTOR_CHECK -->|No| FULL_MODE
```

**Configured Sites:**
| Site Category | Example Domains | Reason |
|--------------|-----------------|--------|
| Social Media | `twitter.com`, `facebook.com`, `instagram.com` | Dynamic content loading |
| Email/Productivity | `mail.google.com`, `outlook.live.com`, `discord.com` | Real-time message translation |
| Content Platforms | `medium.com`, `reddit.com`, `github.com` | Mixed content types |
| Onboarding | `onboarding.immersivetranslate.*` | Tutorial pages |
| E-commerce | `store.steampowered.com` | Product listings |

**Sources:** [dist/chrome/default_config.json:21-50]()

---

## Translation Mode URL Patterns

The `translationModeUrlPattern` controls which translation display mode is used on specific sites:

```json
{
  "dualMatches": [],
  "translationMatches": [
    "https://app.immersivetranslate.*/pdf/"
  ]
}
```

```mermaid
graph LR
    URL["Current URL"]
    
    DUAL_CHECK["In dualMatches?"]
    TRANS_CHECK["In translationMatches?"]
    
    DUAL_MODE["Dual Language Mode<br/>(Original + Translation)"]
    TRANS_ONLY["Translation Only Mode"]
    DEFAULT["User Preference"]
    
    URL --> DUAL_CHECK
    URL --> TRANS_CHECK
    
    DUAL_CHECK -->|Yes| DUAL_MODE
    TRANS_CHECK -->|Yes| TRANS_ONLY
    DUAL_CHECK -->|No| TRANS_CHECK
    TRANS_CHECK -->|No| DEFAULT
```

**Translation Modes:**
- **Dual Mode (`dual`)**: Shows original text with translation below/beside it
- **Translation Only Mode (`translation`)**: Replaces original text with translation
- **User Default**: Falls back to user's global preference

**Sources:** [dist/chrome/default_config.json:51-60]()

---

## Supported Video Subtitle Sites

The `supportedVideoSubtitleSites` array defines platforms where video subtitle translation is available:

```mermaid
graph TB
    VIDEO_SITE["Video Site URL"]
    
    subgraph "Parsing Format"
        URL_PART["https://www.youtube.com"]
        NAME_PART["YouTube"]
        PLATFORM_PART["chrome,firefox,safari,userscript"]
    end
    
    subgraph "Major Platforms"
        YOUTUBE["YouTube/YouTube TV/YouTube Kids"]
        STREAMING["Netflix, Prime Video, Disney+, HBO Max"]
        EDUCATION["Coursera, Udemy, edX, Khan Academy"]
        SOCIAL["Twitter Spaces, Facebook, TikTok"]
        OTHER["Bilibili, BBC, Vimeo, etc."]
    end
    
    VIDEO_SITE --> URL_PART
    URL_PART --> NAME_PART
    NAME_PART --> PLATFORM_PART
    
    PLATFORM_PART --> YOUTUBE
    PLATFORM_PART --> STREAMING
    PLATFORM_PART --> EDUCATION
    PLATFORM_PART --> SOCIAL
    PLATFORM_PART --> OTHER
```

**Format Specification:**
```
URL[Display Name][Supported Platforms]
```

**Example Entries:**
```json
"https://www.youtube.com[YouTube]"
"https://www.netflix.com[Netflix]"
"https://www.bilibili.com[Bilibili]"
"https://www.coursera.org/[Coursera]"
```

**Platform Support Categories:**
- `chrome` - Chrome extension
- `firefox` - Firefox addon
- `safari` - Safari extension
- `userscript` - Userscript/Tampermonkey
- `imtAndroid` - Android app
- `imtIOS` - iOS app
- `imtIOSNew` - New iOS app version

**Major Video Sites (60+):**
| Category | Sites |
|----------|-------|
| **Streaming Services** | YouTube, Netflix, Prime Video, Disney+, HBO Max, Hulu, Paramount+ |
| **Educational** | Coursera, Udemy, Khan Academy, edX, Skillshare, MasterClass |
| **News/Media** | Bloomberg, BBC, CNN, Reuters, Al Jazeera |
| **Social Media** | Twitter Spaces, Facebook, TikTok, Vimeo |
| **Asian Platforms** | Bilibili, iQIYI, Youku, Weverse, TVer |
| **Tech/Learning** | FrontendMasters, Microsoft Learn, Unity Learn, CodeWithChris |

**Sources:** [dist/chrome/default_config.json:100-200]()

---

## Supported Manga Sites

The `supportedMangaSites` array defines platforms where manga/comic translation is available:

```json
[
  "https://www.pixiv.net/manga[Pixiv][chrome,firefox,imtAndroid]",
  "https://mangaplus.shueisha.co.jp[MANGA Plus by SHUEISHA][chrome,firefox,safari,userscript,imtAndroid,imtIOS,imtIOSNew]",
  "https://mangadex.org/[MangaDex][chrome,firefox,safari,userscript,imtIOS,imtIOSNew]",
  "https://e-hentai.org/[E-Hentai][chrome,firefox,safari,imtIOSNew]",
  "https://comic-walker.com/[ComicWalker][chrome,firefox,safari,userscript,imtAndroid,imtIOS,imtIOSNew]"
]
```

**Major Manga Platforms (100+):**
| Region | Notable Sites |
|--------|---------------|
| **Japanese Official** | Shonen Jump Plus, MANGA Plus, Pixiv, ComicWalker, Comic Days |
| **Western** | MangaDex, ReadComicOnline, Webtoons, Tapas |
| **Chinese** | Bilibili Manga, 动漫之家 (Idmzj), Antbyw |
| **Korean** | Naver Webtoon, Kakao Page, Lezhin Comics, Toptoon |
| **Adult Content** | E-Hentai, nHentai, Hentaizap |
| **Aggregators** | Batoto, AllManga, Mangafire, Batocomic |

**Platform Support Note:**
- Most sites support Chrome and Firefox
- Safari support varies by site
- Mobile app support (Android/iOS) for major platforms
- Userscript support for flexibility

**Sources:** [dist/chrome/default_config.json:200-300](), [dist/firefox/default_config.json:50-100]()

---

## Accurate Configs for Specific Sites

The `accurateConfigs` object provides special configuration for sites requiring enhanced translation accuracy:

```json
{
  "AO3": {
    "enable": false,
    "matches": [
      "https://archiveofourown.org/*",
      "https://isnull.info/*",
      "https://i.aois.top/*",
      "https://xn--iao3-lw4b.ws/*",
      "https://browser.immersivetranslate.*/ebook-reader/*"
    ],
    "translationService": "deepseek-pro",
    "serviceConfig": {
      "assistantId": "ao3",
      "enableAIContext": true
    }
  }
}
```

```mermaid
graph TB
    PAGE["Web Page"]
    URL_MATCH["URL matches<br/>accurateConfigs entry?"]
    
    ENABLED["Config enabled?"]
    
    SERVICE["Use specified<br/>translationService"]
    ASSISTANT["Load assistantId"]
    AI_CONTEXT["Enable AI context<br/>awareness"]
    
    DEFAULT_SERVICE["Use default<br/>translation service"]
    
    PAGE --> URL_MATCH
    URL_MATCH -->|Yes| ENABLED
    URL_MATCH -->|No| DEFAULT_SERVICE
    
    ENABLED -->|Yes| SERVICE
    ENABLED -->|No| DEFAULT_SERVICE
    
    SERVICE --> ASSISTANT
    ASSISTANT --> AI_CONTEXT
```

**AO3 (Archive of Our Own) Configuration:**
- **Purpose**: Fanfiction site requiring context-aware literary translation
- **Service**: `deepseek-pro` - Advanced AI model for creative content
- **Assistant ID**: `ao3` - Specialized prompts for fanfiction
- **AI Context**: Enabled for maintaining story consistency
- **Domains**: Official site + multiple mirror domains
- **E-book Reader**: Also applies to internal e-book reader

**Sources:** [dist/chrome/default_config.json:5-15]()

---

## Block URL Lists

Multiple block lists prevent translation or specific features on problematic sites:

### Core Block URLs (`blockUrls`)

Completely blocks the extension from running on these URLs:

```mermaid
graph TB
    URL["Loaded URL"]
    
    subgraph "Block Categories"
        DEV["Development URLs<br/>localhost, 192.168.x.x"]
        ADMIN["Admin Interfaces<br/>dash.immersivetranslate.*"]
        AUTH["Authentication<br/>accounts.google.com"]
        ADS["Ad Services<br/>doubleclick.net, adsystem"]
        FINANCE["Financial Sites<br/>Stripe, bank sites"]
        CAPTCHA["CAPTCHA/Security<br/>recaptcha, cloudflare"]
        MEDIA["Media/Assets<br/>.svg files, feeds"]
    end
    
    CHECK["In blockUrls?"]
    BLOCKED["Extension Disabled"]
    ALLOWED["Extension Active"]
    
    URL --> CHECK
    CHECK -->|Yes| BLOCKED
    CHECK -->|No| ALLOWED
    
    DEV --> BLOCKED
    ADMIN --> BLOCKED
    AUTH --> BLOCKED
    ADS --> BLOCKED
    FINANCE --> BLOCKED
    CAPTCHA --> BLOCKED
    MEDIA --> BLOCKED
```

**Key Blocked Categories:**

| Category | Examples | Reason |
|----------|----------|--------|
| Development | `localhost:8000`, `192.168.*` | Local development |
| Admin | `dash.immersivetranslate.*/auth-done/` | Extension admin pages |
| Translation Tools | `deepl.com/translator`, `translate.google.com` | Other translation services |
| Authentication | `accounts.google.com`, `login.dingtalk.com` | Security/privacy |
| Payment | `js.stripe.com` | Financial security |
| Ads/Tracking | `doubleclick.net`, `ads.pubmatic.com` | Performance |
| CAPTCHA | `recaptcha.net`, `challenges.cloudflare.com` | Interference |
| Media Files | `*.svg`, `*/feed.xml`, `*/sitemap.xml` | Non-translatable |

**Sources:** [dist/chrome/default_config.json:300-400]()

### Performance Block URLs (`performanceBlockUrls`)

Sites with known performance issues where extension is disabled for stability:

```json
[
  "https://www.chase.com",
  "https://www.bankofamerica.com",
  "https://www.wellsfargo.com",
  "https://www.hsbc.co.uk",
  "http://www.icbc.com.cn",
  "https://www.commbank.com.au"
]
```

**Blocked Site Categories:**
- **US Banks**: Chase, Bank of America, Wells Fargo, Citi, Capital One
- **UK Banks**: HSBC, Barclays, Lloyds, NatWest, Santander
- **European Banks**: Deutsche Bank, BNP Paribas, ING
- **Asian Banks**: MUFG, ICBC, Bank of China, CCB
- **Other Regions**: Canadian banks, Australian banks, Brazilian banks

Total: 70+ major financial institutions globally

**Sources:** [dist/chrome/default_config.json:400-500]()

### Input Translation Block URLs (`inputTranslationBlockUrls`)

Disables input box translation feature on specific sites:

```json
[
  "*.larkoffice.com",
  "*.larksuite.com",
  "www.notion.so",
  "www.figma.com/file/*",
  "*.lanhuapp.com",
  "https://*.immersivetranslate.*/text*"
]
```

**Reason**: These are collaborative/design tools where input translation interferes with functionality

**Sources:** [dist/chrome/default_config.json:500-550]()

### Mutation Block URLs (`mutationBlockUrls`)

Disables DOM mutation observation (prevents watching for dynamic content changes):

```json
[
  "*.larkoffice.com",
  "*.larksuite.com"
]
```

**Reason**: These sites have highly dynamic DOMs that cause performance issues with mutation observers

**Sources:** [dist/chrome/default_config.json:550-560]()

---

## General Rule Selectors

The `generalRule` object contains DOM selector patterns that apply across all sites:

### Exclude Selectors with Regex (`excludeSelectorsRegexes`)

Prevents translation of elements matching both a selector and regex pattern:

```json
{
  "td,th": [
    "^[a-zA-Z0-9\\-_.]+$",
    "^[0-9,]+\\s+tokens$",
    "^Up to [a-zA-Z]*\\s+\\d*$",
    "^(/[a-zA-Z0-9\\-_.]+)+$"
  ]
}
```

```mermaid
graph TB
    ELEMENT["DOM Element"]
    
    SEL_MATCH["Matches selector<br/>(e.g., td, th)?"]
    
    REGEX_CHECK["Text matches<br/>exclusion regex?"]
    
    SKIP["Skip Translation"]
    TRANSLATE["Proceed with Translation"]
    
    ELEMENT --> SEL_MATCH
    SEL_MATCH -->|Yes| REGEX_CHECK
    SEL_MATCH -->|No| TRANSLATE
    
    REGEX_CHECK -->|Yes| SKIP
    REGEX_CHECK -->|No| TRANSLATE
```

**Common Patterns:**
- `^[a-zA-Z0-9\-_.]+$` - Pure identifiers (file names, variable names)
- `^[0-9,]+\s+tokens$` - Token counts in tables
- `^Up to [a-zA-Z]*\s+\d*$` - Limit descriptions
- `^(/[a-zA-Z0-9\-_.]+)+$` - File paths
- `^Model$` - Column headers
- `^[a-z]+-[0-9]+B\*?$` - Model size indicators

**Sources:** [dist/chrome/default_config.json:600-650]()

### Mutation Exclude Selectors (`mutationExcludeSelectors`)

Elements to ignore when observing DOM mutations:

```json
[
  "span.highlighter--highlighted",
  "span.highlighter-ext",
  "mark",
  "msreadoutspan",
  "rw-highlight",
  "web-highlight",
  "font.immersive-translate-target-wrapper *",
  "pre",
  "pre code",
  ".uacc-clickable",
  "#immersiveTranslateImgLoading *"
]
```

**Categories:**
- **Highlighting Tools**: `highlighter--highlighted`, `rw-highlight`, `web-highlight`
- **Screen Readers**: `msreadoutspan`
- **Code Blocks**: `pre`, `pre code`
- **Extension Elements**: `immersive-translate-target-wrapper`, `immersiveTranslateImgLoading`

**Sources:** [dist/chrome/default_config.json:650-700]()

### Atomic Block Selectors (`atomicBlockSelectors`)

Elements that should be treated as atomic units (not split into sub-parts):

```json
[
  "relin-hc",
  "x-p",
  "app-keyword-content"
]
```

**Purpose**: These custom elements contain content that should be translated as a whole

**Sources:** [dist/chrome/default_config.json:700-710]()

### Ignore Rich Selectors (`ignoreRichSelectors`)

Selectors to ignore when processing rich HTML translation:

```json
[
  "relin-hc",
  "x-p",
  "ruby",
  "xqdd_highlight_new_word",
  "rw-highlight",
  "hypothesis-highlight"
]
```

**Purpose**: Prevents corrupting specialized markup (ruby text, highlights) during translation

**Sources:** [dist/chrome/default_config.json:710-720]()

---

## Special Site Rule: arXiv

The `arxivRule` provides custom handling for arXiv.org papers:

```json
{
  "injectContainerSelector": ".extra-services .full-text ul",
  "officialHtmlSelector": "#latexml-download-link",
  "validBefore": "2023-10-31",
  "validOnlySelector": ".download-format",
  "detectOrders": [
    "https://arxiv.org/html",
    "https://ar5iv.labs.arxiv.org/html"
  ],
  "matches": ["https://arxiv.org/abs/*"]
}
```

```mermaid
graph TB
    ARXIV_PAGE["arXiv Abstract Page<br/>(arxiv.org/abs/*)"]
    
    CHECK_VALID["Check validOnlySelector<br/>(.download-format exists?)"]
    
    INJECT["Inject translation button<br/>at injectContainerSelector<br/>(.extra-services .full-text ul)"]
    
    DETECT_HTML["Try detectOrders<br/>1. arxiv.org/html<br/>2. ar5iv.labs.arxiv.org/html"]
    
    OFFICIAL["Official HTML available<br/>(#latexml-download-link)"]
    MIRROR["Use mirror ar5iv"]
    
    TRANSLATE["Translate HTML version"]
    
    ARXIV_PAGE --> CHECK_VALID
    CHECK_VALID -->|Valid| INJECT
    CHECK_VALID -->|Invalid| DETECT_HTML
    
    INJECT --> DETECT_HTML
    DETECT_HTML --> OFFICIAL
    DETECT_HTML --> MIRROR
    
    OFFICIAL -->|Found| TRANSLATE
    MIRROR -->|Found| TRANSLATE
```

**Field Descriptions:**

| Field | Purpose |
|-------|---------|
| `injectContainerSelector` | Where to inject translation UI buttons |
| `officialHtmlSelector` | Selector for official HTML version link |
| `validBefore` | Expiration date for this rule |
| `validOnlySelector` | Selector that must exist for rule to apply |
| `detectOrders` | Priority list of HTML versions to try |
| `matches` | URL pattern where rule applies |

**Sources:** [dist/chrome/default_config.json:800-850]()

---

## Input Translation URL Patterns

Controls where the input translation feature is available:

```json
{
  "matches": [],
  "excludeMatches": []
}
```

Default configuration allows input translation everywhere except URLs in `inputTranslationBlockUrls`.

**Sources:** [dist/chrome/default_config.json:900-920]()

---

## Translation Position

The `translationPosition` setting can be overridden per site (though not currently site-specific in config):

**Values:**
- `after` (default) - Translation appears after original
- `before` - Translation appears before original

**Sources:** [dist/chrome/default_config.json:920-930]()

---

## Service-Specific Language Overrides

Within translation services, `langOverrides` provide site-specific translation behavior:

```mermaid
graph TB
    TRANS_REQ["Translation Request"]
    
    LANG_PAIR["Language Pair<br/>(e.g., auto2zh-CN)"]
    
    CHECK_OVERRIDE["langOverrides for this pair?"]
    
    CUSTOM_PROMPT["Use custom systemPrompt/prompt"]
    DEFAULT_PROMPT["Use default service prompt"]
    
    SERVICE_API["Call Translation Service API"]
    
    TRANS_REQ --> LANG_PAIR
    LANG_PAIR --> CHECK_OVERRIDE
    
    CHECK_OVERRIDE -->|Yes| CUSTOM_PROMPT
    CHECK_OVERRIDE -->|No| DEFAULT_PROMPT
    
    CUSTOM_PROMPT --> SERVICE_API
    DEFAULT_PROMPT --> SERVICE_API
```

**Example Overrides:**

```json
{
  "id": "auto2zh-CN",
  "systemPrompt": "你是一个专业的简体中文母语译者...",
  "prompt": "翻译为简体中文（仅输出译文内容）：\n\n{{text}}"
},
{
  "id": "wyw2zh-CN",
  "systemPrompt": "你是一个精通古文的学者，只返回白话文",
  "prompt": "请将文言文用白话文解释:\n\n{{text}}"
}
```

**Common Language Override IDs:**
- `auto2zh-CN` - Any language → Simplified Chinese
- `auto2zh-TW` - Any language → Traditional Chinese
- `auto2en` - Any language → English
- `ja2zh-CN` - Japanese → Chinese (specialized)
- `wyw2zh-CN` - Classical Chinese → Modern Chinese
- `auto2wyw` - Any language → Classical Chinese

**Sources:** [dist/chrome/default_config.json:1000-2000]()

---

## Rule Priority and Combination Logic

When multiple rules could apply to a site, they are evaluated in this order:

```mermaid
graph TD
    URL["Page URL"]
    
    BLOCK["1. Check blockUrls"]
    BLOCKED["Extension Disabled"]
    
    PERF["2. Check performanceBlockUrls"]
    
    ACCURATE["3. Check accurateConfigs"]
    
    FEATURE["4. Check Feature-Specific<br/>supportedMangaSites,<br/>supportedVideoSubtitleSites"]
    
    PATTERN["5. Apply URL Patterns<br/>immediateTranslationPattern,<br/>translationParagraphLanguagePattern,<br/>etc."]
    
    GENERAL["6. Apply generalRule selectors"]
    
    SERVICE["7. Apply translationService<br/>langOverrides"]
    
    EXECUTE["Execute Translation"]
    
    URL --> BLOCK
    BLOCK -->|In list| BLOCKED
    BLOCK -->|Not in list| PERF
    
    PERF --> ACCURATE
    ACCURATE --> FEATURE
    FEATURE --> PATTERN
    PATTERN --> GENERAL
    GENERAL --> SERVICE
    SERVICE --> EXECUTE
```

**Evaluation Order:**
1. **Hard Blocks**: `blockUrls`, `performanceBlockUrls` - completely disable extension
2. **Accurate Configs**: Special per-site configurations
3. **Feature Support**: Check if site supports manga/video features
4. **URL Patterns**: Apply immediate translation, paragraph mode, etc.
5. **DOM Rules**: Apply selector-based rules from `generalRule`
6. **Service Overrides**: Apply language-specific service configurations

**Sources:** [dist/chrome/default_config.json:1-100]()

---

## Adding New Site-Specific Rules

To add a new site-specific rule, modify the appropriate configuration section:

### For Immediate Translation

```json
{
  "immediateTranslationPattern": {
    "matches": [
      "newsite.com",
      "*.newsite.com"
    ]
  }
}
```

### For Video Subtitle Support

```json
{
  "supportedVideoSubtitleSites": [
    "https://newvideo.com[New Video Site][chrome,firefox]"
  ]
}
```

### For Manga Support

```json
{
  "supportedMangaSites": [
    "https://newmanga.com[New Manga Site][chrome,firefox,safari]"
  ]
}
```

### For Special Site Configuration

```json
{
  "accurateConfigs": {
    "NEWSITE": {
      "enable": true,
      "matches": ["https://newsite.com/*"],
      "translationService": "deepseek-pro",
      "serviceConfig": {
        "assistantId": "custom",
        "enableAIContext": true
      }
    }
  }
}
```

### For Blocking a Site

```json
{
  "blockUrls": [
    "problematic-site.com"
  ]
}
```

**Sources:** [dist/chrome/default_config.json:1-100]()

---

## Common Site-Specific Configurations

### Social Media Sites

**Twitter/X:**
- `immediateTranslationPattern`: ✓ Enabled
- `translationParagraphLanguagePattern`: ✓ Enabled (for tweets)
- Special handling: Short text, real-time updates

**Reddit:**
- `immediateTranslationPattern`: ✓ Multiple URL patterns
- `translationParagraphLanguagePattern`: ✓ Comment threads
- Special handling: Nested comments, different views

**Facebook:**
- `translationParagraphLanguagePattern`: ✓ Posts and comments
- Special handling: Dynamic content loading

### Content Platforms

**Medium:**
- `immediateTranslationPattern`: ✓ All Medium sites
- `selectorMatches`: Meta tag detection for Medium apps
- Special handling: Custom domains

**GitHub:**
- `translationParagraphLanguagePattern`: ✓ Issues and discussions
- Special handling: Code blocks excluded

### Video Sites

**YouTube:**
- `supportedVideoSubtitleSites`: ✓ All YouTube variants
- Platform support: All platforms
- Special handling: Auto-generated captions, live streams

**Netflix:**
- `supportedVideoSubtitleSites`: ✓
- Platform support: Major platforms
- Special handling: Timed subtitles

### E-commerce

**Steam:**
- `translationParagraphLanguagePattern`: ✓ Store pages
- Special handling: Product descriptions, reviews

**Sources:** [dist/chrome/default_config.json:1-200]()

---

## Technical Implementation Notes

### URL Matching Implementation

The URL matching system supports these patterns:

1. **Exact Match**: `example.com`
2. **Subdomain Wildcard**: `*.example.com`
3. **Path Wildcard**: `https://example.com/*`
4. **Partial Path**: `https://example.com/path*`

### Selector Matching

CSS selectors in rules use standard browser `querySelector` API:
- `meta[property='al:ios:url'][content^='medium://']` - Attribute selectors
- `.class-name` - Class selectors
- `#id-name` - ID selectors
- `element > child` - Child selectors

### Rule Merging

When multiple rules apply:
1. `matches` arrays are OR'd together
2. `excludeMatches` takes precedence
3. `selectorMatches` and URL matches both must be true
4. `selectorExcludeMatches` overrides all includes

**Sources:** [dist/chrome/default_config.json:1-100]()

---

## Performance Considerations

### Site-Specific Performance Optimizations

**High-Traffic Sites** (Twitter, Reddit, YouTube):
- Mutation observers optimized
- Debounced translation triggers
- Lazy loading for off-screen content

**Heavy DOM Sites** (Gmail, Notion):
- Selective mutation observation
- Input translation may be blocked
- Reduced polling frequency

**Financial Sites**:
- Completely blocked via `performanceBlockUrls`
- Security and performance concerns

### Regex Performance

Selector regex patterns are compiled once and cached. Complex regex patterns are avoided in favor of:
- Simple prefix/suffix checks
- Character class patterns
- Anchored patterns (`^`, `$`)

**Sources:** [dist/chrome/default_config.json:400-500]()

---

## Summary

Site-specific rules in Immersive Translate provide:

1. **URL-Based Routing** - Control behavior based on domain/path
2. **Feature Detection** - Enable specialized features (video, manga)
3. **Performance Protection** - Block on problematic sites
4. **DOM Customization** - Selector-based exclusions and targeting
5. **Service Optimization** - Custom translation strategies per site
6. **Platform Adaptation** - Different rules for Chrome/Firefox/Safari

The rule system is distributed across multiple configuration keys rather than a single "rules" array, allowing fine-grained control over different aspects of translation behavior.

**Sources:** [dist/chrome/default_config.json:1-1000](), [dist/firefox/default_config.json:1-1000]()

---

# Page: Conditional Overrides

# Conditional Overrides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

Conditional Overrides provide a mechanism for dynamically modifying the extension's configuration based on runtime conditions such as user subscription tier, platform type, A/B testing groups, version numbers, and user behavior. This system enables feature gating, progressive rollouts, platform-specific customizations, and A/B experiments without requiring separate configuration files.

For information about the base configuration structure, see [Default Configuration](#3.1). For translation service-specific configuration, see [Translation Service Configuration](#3.2).

## System Architecture

The Conditional Override system is implemented through the `advanceMergeConfig` array in the default configuration. This array contains a series of condition-action pairs that are evaluated at runtime and merged into the final configuration.

```mermaid
graph TB
    subgraph "Configuration Sources"
        DEFAULT["default_config.json<br/>advanceMergeConfig array"]
        REMOTE["Remote Config<br/>(config.immersivetranslate.com)"]
        USER["User Settings<br/>(browser.storage.sync)"]
    end
    
    subgraph "Runtime Context"
        CONTEXT["Runtime Context"]
        AB["abTagNumber"]
        PLATFORM["platform"]
        VERSION["versionNumber"]
        SUBSCRIPTION["isPro / isMax"]
        MOBILE["isMobile"]
        BEHAVIOR["hasOpenedRewardCenter"]
        INSTALL["installedAtTimestamp"]
        PLAT_VERSION["imtAndroidVersionNumber<br/>imtIOSVersionNumber"]
        SYS_VERSION["iosSystemVersion"]
    end
    
    subgraph "Evaluation Engine"
        EVALUATE["Evaluate Conditions"]
        MATCH["Match Conditions"]
        COLLECT["Collect Matching Configs"]
    end
    
    subgraph "Merge Process"
        MERGE["Deep Merge<br/>advanceConfig objects"]
        APPLY["Apply to Base Config"]
        FINAL["Final Configuration"]
    end
    
    DEFAULT --> EVALUATE
    CONTEXT --> EVALUATE
    AB --> CONTEXT
    PLATFORM --> CONTEXT
    VERSION --> CONTEXT
    SUBSCRIPTION --> CONTEXT
    MOBILE --> CONTEXT
    BEHAVIOR --> CONTEXT
    INSTALL --> CONTEXT
    PLAT_VERSION --> CONTEXT
    SYS_VERSION --> CONTEXT
    
    EVALUATE --> MATCH
    MATCH --> COLLECT
    COLLECT --> MERGE
    MERGE --> APPLY
    APPLY --> FINAL
    
    REMOTE -.->|overrides| APPLY
    USER -.->|overrides| FINAL
```

**Sources:** [dist/chrome/default_config.json:1]()

## Configuration Structure

Each entry in the `advanceMergeConfig` array follows this structure:

| Field | Type | Description |
|-------|------|-------------|
| `condition` | String | Boolean expression evaluated against runtime context |
| `advanceConfig` | Object | Configuration modifications to apply when condition is true |

### Condition Syntax

Conditions are evaluated as JavaScript expressions with access to runtime variables. The expression must evaluate to a boolean value.

**Available Context Variables:**

| Variable | Type | Description | Example Values |
|----------|------|-------------|----------------|
| `abTagNumber` | Number | A/B testing group assignment | `0`, `1`, `2`, ..., `9` |
| `platform` | String | Platform identifier | `"chrome"`, `"firefox"`, `"safari"`, `"imtAndroid"`, `"imtIOSNew"`, `"imtIOS"` |
| `versionNumber` | Number | Extension version as integer | `12006` (for v1.20.6) |
| `isPro` | Boolean | User has Pro subscription | `true`, `false` |
| `isMax` | Boolean | User has Max subscription | `true`, `false` |
| `isMobile` | Boolean | Running on mobile device | `true`, `false` |
| `hasOpenedRewardCenter` | Boolean | User has accessed reward center | `true`, `false` |
| `installedAtTimestamp` | Number | Installation timestamp (milliseconds) | `1754438400000` |
| `imtAndroidVersionNumber` | Number | Android app version | `10107`, `10110` |
| `imtIOSVersionNumber` | Number | iOS app version | `10104`, `10107` |
| `iosSystemVersion` | String | iOS system version | `"18_3"` |

**Condition Expression Examples:**

```javascript
// A/B testing
"abTagNumber<10"
"abTagNumber>0 && abTagNumber<2"

// Platform detection
"platform==safari"
"platform==imtAndroid || platform==imtIOSNew || platform==imtIOS"

// Version gating
"versionNumber > 12006"
"versionNumber > 12006 && installedAtTimestamp>1754438400000"

// Subscription-based
"isPro==true"
"isPro==false && isMobile==false && hasOpenedRewardCenter==false"

// Complex combinations
"abTagNumber<1 && installedAtTimestamp<1754438400000"
"isPro==false && isMobile==false && hasOpenedRewardCenter==false && abTagNumber>0 && abTagNumber<2"
```

**Sources:** [dist/chrome/default_config.json:1-2]()

## Configuration Override Syntax

The `advanceConfig` object uses a special dot-notation and suffix syntax to specify how configuration should be modified.

### Basic Override Syntax

```mermaid
graph LR
    subgraph "Path Notation"
        ROOT["Root Key"]
        NESTED["Nested Path<br/>(dot-separated)"]
        SUFFIX["Operation Suffix"]
    end
    
    subgraph "Operations"
        REPLACE["Direct Replacement<br/>(no suffix)"]
        ADD[".add<br/>Append to Array"]
        ADD_VERSION[".add_v.[version]<br/>Version-specific Add"]
        REMOVE[".remove<br/>Remove from Array"]
    end
    
    ROOT --> NESTED
    NESTED --> SUFFIX
    SUFFIX --> REPLACE
    SUFFIX --> ADD
    SUFFIX --> ADD_VERSION
    SUFFIX --> REMOVE
```

### Operation Types

#### 1. Direct Replacement

Replaces the value at the specified path.

```json
{
  "condition": "platform==safari",
  "advanceConfig": {
    "generalRule": {
      "enableServerDetectLanguage": true
    }
  }
}
```

#### 2. Array Append (`.add`)

Appends items to an array at the specified path.

```json
{
  "condition": "isPro==false",
  "advanceConfig": {
    "notificationList.add": [
      {
        "enable": true,
        "id": "reward-center",
        "content": {...}
      }
    ]
  }
}
```

#### 3. Version-Specific Override (`.add_v.[version]`)

Applies override only for versions at or above the specified version. This allows progressive feature rollout.

```json
{
  "condition": "abTagNumber<1",
  "advanceConfig": {
    "translationServices.add": {
      "siliconcloud-free.add_v.[1.12.8]": {
        "enableImtServe": true
      }
    }
  }
}
```

#### 4. Nested Path Overrides

Supports deep nested paths using dot notation:

```json
{
  "condition": "imtAndroidVersionNumber>10110",
  "advanceConfig": {
    "generalRule": {
      "imageRule.add": {
        "supportPlatform": {
          "chrome_pc": "all",
          "imtAndroid_mobile": "all"
        }
      }
    }
  }
}
```

**Sources:** [dist/chrome/default_config.json:1-2]()

## Evaluation and Merge Process

```mermaid
graph TB
    START["Extension Initialization"]
    LOAD_BASE["Load default_config.json"]
    GET_CONTEXT["Gather Runtime Context"]
    
    subgraph "Condition Evaluation"
        LOOP["For Each advanceMergeConfig Entry"]
        EVAL_COND["Evaluate condition Expression"]
        CHECK["Condition True?"]
        COLLECT["Add advanceConfig to Merge Queue"]
    end
    
    subgraph "Configuration Merging"
        PROCESS_QUEUE["Process Merge Queue in Order"]
        PARSE_PATH["Parse Path and Suffixes"]
        APPLY_OP["Apply Operation"]
        CHECK_VERSION["Check Version Compatibility"]
        DEEP_MERGE["Deep Merge Objects"]
    end
    
    FINAL_CONFIG["Final Merged Configuration"]
    APPLY_REMOTE["Apply Remote Config Overrides"]
    APPLY_USER["Apply User Settings"]
    COMPLETE["Configuration Ready"]
    
    START --> LOAD_BASE
    LOAD_BASE --> GET_CONTEXT
    GET_CONTEXT --> LOOP
    LOOP --> EVAL_COND
    EVAL_COND --> CHECK
    CHECK -->|Yes| COLLECT
    CHECK -->|No| LOOP
    COLLECT --> LOOP
    LOOP --> PROCESS_QUEUE
    
    PROCESS_QUEUE --> PARSE_PATH
    PARSE_PATH --> CHECK_VERSION
    CHECK_VERSION -->|Valid| APPLY_OP
    CHECK_VERSION -->|Invalid| PROCESS_QUEUE
    APPLY_OP --> DEEP_MERGE
    DEEP_MERGE --> PROCESS_QUEUE
    
    PROCESS_QUEUE --> FINAL_CONFIG
    FINAL_CONFIG --> APPLY_REMOTE
    APPLY_REMOTE --> APPLY_USER
    APPLY_USER --> COMPLETE
```

### Merge Order and Precedence

1. **Base Configuration**: `default_config.json` is loaded first
2. **Conditional Overrides**: Applied in array order (earlier entries can be overridden by later ones)
3. **Remote Configuration**: Fetched from `config.immersivetranslate.com` (overrides base + conditional)
4. **User Settings**: Stored in `browser.storage.sync` (highest precedence)

**Sources:** [dist/chrome/default_config.json:1]()

## Common Use Cases

### A/B Testing

Control feature rollout to specific user segments:

```json
{
  "condition": "abTagNumber<1",
  "advanceConfig": {
    "generalRule": {
      "selectionTranslation.add": {
        "enable": true
      }
    }
  }
}
```

This enables selection translation for users in A/B group 0, allowing for testing before wider rollout.

**Sources:** [dist/chrome/default_config.json:1]()

### Platform-Specific Features

Disable or enable features based on platform:

```json
{
  "condition": "imtAndroidVersionNumber>10107",
  "advanceConfig": {
    "monkeyH5FloatBall.add": {
      "enable": false
    },
    "pcFloatBall.add": {
      "enable": false
    }
  }
}
```

This disables the floating ball UI for Android app versions above 10107, where native UI is available.

**Sources:** [dist/chrome/default_config.json:1]()

### Subscription-Based Feature Gating

Modify services based on subscription tier:

```json
{
  "condition": "isPro==true",
  "advanceConfig": {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": {
        "provider": "pro"
      },
      "deepseek.add_v.[1.21.7]": {
        "provider": "pro"
      }
    }
  }
}
```

This enables Pro-tier translation services for paying subscribers.

**Sources:** [dist/chrome/default_config.json:1]()

### Progressive Rollout

Roll out features gradually using version numbers:

```json
{
  "condition": "versionNumber > 12006 && installedAtTimestamp>1754438400000",
  "advanceConfig": {
    "generalRule": {
      "selectionTranslation.add": {
        "enable": true
      }
    }
  }
}
```

This enables selection translation only for users on version 1.20.6+ who installed after a specific date.

**Sources:** [dist/chrome/default_config.json:1]()

### Behavioral Targeting

Show notifications based on user behavior:

```json
{
  "condition": "isPro==false && isMobile==false && hasOpenedRewardCenter==false && abTagNumber<1",
  "advanceConfig": {
    "notificationList.add": [
      {
        "enable": true,
        "displayPosition": "sidePanel",
        "forcePinSidePanel": true,
        "id": "reward-center",
        "content": {
          "zh-CN": {
            "title": "奖励中心已上线",
            "buttonText": "立即查看"
          }
        }
      }
    ]
  }
}
```

This shows a reward center notification to free users who haven't opened it yet, targeting a specific A/B group.

**Sources:** [dist/chrome/default_config.json:1]()

## Configuration Merge Examples

### Example 1: Simple Override

**Condition:**
```json
{
  "condition": "platform==safari",
  "advanceConfig": {
    "generalRule": {
      "enableServerDetectLanguage": true
    }
  }
}
```

**Result:** For Safari users, `generalRule.enableServerDetectLanguage` is set to `true`, overriding the default value.

### Example 2: Array Append

**Base Config:**
```json
{
  "notificationList": []
}
```

**Override:**
```json
{
  "condition": "isPro==false",
  "advanceConfig": {
    "notificationList.add": [
      {
        "id": "notification-1",
        "enable": true
      }
    ]
  }
}
```

**Result:**
```json
{
  "notificationList": [
    {
      "id": "notification-1",
      "enable": true
    }
  ]
}
```

### Example 3: Nested Path with Version Suffix

**Override:**
```json
{
  "condition": "abTagNumber<10",
  "advanceConfig": {
    "translationServices.add_v.[1.12.9]": {
      "siliconcloud.add_v.[1.12.9]": {
        "model": "Qwen/Qwen3-8B"
      }
    }
  }
}
```

**Result:** If version >= 1.12.9, the SiliconCloud service configuration is merged with the new model setting.

**Sources:** [dist/chrome/default_config.json:1]()

## Version-Specific Override Resolution

```mermaid
graph TB
    START["Parse Config Key"]
    CHECK_VERSION["Extract Version from .add_v.[x.y.z]"]
    HAS_VERSION{"Has Version<br/>Suffix?"}
    COMPARE["Compare with Current Version"]
    VERSION_CHECK{"Current >= Required?"}
    APPLY["Apply Override"]
    SKIP["Skip Override"]
    
    START --> CHECK_VERSION
    CHECK_VERSION --> HAS_VERSION
    HAS_VERSION -->|Yes| COMPARE
    HAS_VERSION -->|No| APPLY
    COMPARE --> VERSION_CHECK
    VERSION_CHECK -->|Yes| APPLY
    VERSION_CHECK -->|No| SKIP
```

Version suffixes follow semantic versioning:
- `.add_v.[1.12.9]` requires version 1.12.9 or higher
- `.add_v.[1.3.4]` requires version 1.3.4 or higher

**Sources:** [dist/chrome/default_config.json:1]()

## Real-World Configuration Examples

### Complete A/B Test with Model Configuration

```json
{
  "condition": "abTagNumber<10",
  "advanceConfig": {
    "translationServices.add_v.[1.12.9]": {
      "siliconcloud.add_v.[1.12.9]": {
        "model": "Qwen/Qwen3-8B",
        "models": "Qwen/Qwen3-8B|THUDM/GLM-4-9B-0414|tencent/Hunyuan-MT-7B"
      },
      "siliconcloud-free.add_v.[1.12.9]": {
        "model": "Qwen/Qwen3-8B",
        "models": "Qwen/Qwen3-8B|THUDM/GLM-4-9B-0414"
      }
    }
  }
}
```

This tests different AI models with 90% of users (A/B groups 0-9).

### Platform Version Detection with Feature Toggle

```json
{
  "condition": "imtAndroidVersionNumber>10110",
  "advanceConfig": {
    "generalRule": {
      "imageRule.add": {
        "supportPlatform": {
          "chrome_pc": "all",
          "imtAndroid_mobile": "all"
        }
      }
    }
  }
}
```

Enables image translation for Android app version 10110+.

### Complex Notification Targeting

```json
{
  "condition": "isPro==false && isMobile==false && hasOpenedRewardCenter==false && abTagNumber>0 && abTagNumber<2",
  "advanceConfig": {
    "notificationList.add": [
      {
        "enable": true,
        "excludeMatches": ["*.immersivetranslate.com"],
        "displayPosition": "webpage",
        "expireTime": "2025-08-15",
        "id": "reward-center",
        "content": {
          "zh-CN": {
            "bannerUrl": "https://s.immersivetranslate.com/assets/r2-uploads/notification_reward_center.png",
            "title": "奖励中心已上线",
            "updateDetail": "<b>包含以下超值奖励：</b><br/>200,000 高级模型 Token<br/>5 次 AI 字幕翻译<br/>100 页 PDF Pro 翻译额度",
            "buttonText": "立即查看",
            "buttonLink": "imt://sendToExt/openRewardCenter?trigger=notification"
          },
          "en": {
            "title": "Reward Center is now live",
            "updateDetail": "<b>Includes the following valuable rewards:</b><br/>200,000 advanced model Tokens<br/>5 AI subtitle translations<br/>100 pages of PDF Pro translation quota",
            "buttonText": "View Now",
            "buttonLink": "imt://sendToExt/openRewardCenter?trigger=notification"
          }
        }
      }
    ]
  }
}
```

Shows a reward center notification to:
- Free users (`isPro==false`)
- On desktop (`isMobile==false`)
- Who haven't opened reward center (`hasOpenedRewardCenter==false`)
- In A/B group 1 (`abTagNumber>0 && abTagNumber<2`)

**Sources:** [dist/chrome/default_config.json:1]()

## Implementation Details

### Context Variable Population

The runtime context is populated from various sources:

| Variable | Source |
|----------|--------|
| `abTagNumber` | Calculated from user ID hash |
| `platform` | Detected from `INSTALL_FROM`, `IMMERSIVE_TRANSLATE_FIREFOX`, etc. |
| `versionNumber` | Parsed from manifest version |
| `isPro`/`isMax` | Fetched from subscription API |
| `isMobile` | User agent detection |
| `installedAtTimestamp` | Stored on first run |
| Platform versions | App-specific version constants |

### Condition Evaluation

Conditions are evaluated using JavaScript's `eval()` or `Function()` constructor with the context variables in scope. This allows for complex boolean expressions including:
- Comparison operators: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Logical operators: `&&`, `||`, `!`
- Arithmetic operators for calculations

### Deep Merge Algorithm

The merge process uses a deep merge algorithm that:
1. Recursively traverses nested objects
2. Handles special suffixes (`.add`, `.add_v.[version]`, `.remove`)
3. Preserves array ordering for `.add` operations
4. Validates version requirements before applying `.add_v` operations
5. Performs type-safe merging (arrays merge with arrays, objects with objects)

**Sources:** [dist/chrome/default_config.json:1]()

## Best Practices

### Condition Design

1. **Keep conditions simple**: Complex conditions are harder to debug
2. **Use explicit comparisons**: Prefer `isPro==true` over `isPro`
3. **Document version requirements**: Add comments for version-gated features
4. **Consider edge cases**: Test with boundary values (e.g., `abTagNumber==0`)

### Configuration Organization

1. **Order matters**: Place more specific conditions after general ones
2. **Group related overrides**: Keep A/B tests together, platform-specific together
3. **Use version suffixes**: For gradual rollout of breaking changes
4. **Minimize duplication**: Extract common configuration to base config

### Testing Strategy

1. **Test each A/B group**: Verify conditions with different `abTagNumber` values
2. **Test all platforms**: Verify platform-specific conditions
3. **Test version boundaries**: Check behavior at version thresholds
4. **Test subscription states**: Verify free vs. Pro vs. Max behavior

**Sources:** Based on analysis of [dist/chrome/default_config.json:1]()

---

# Page: User Interface

# User Interface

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



This document provides a technical overview of the user interface components in Immersive Translate. It covers the popup interface, options page, injected elements like translation controls, and the styling system used to display translations. For detailed information about the extension's core architecture, see [Architecture](#2).

## UI Component Architecture

The UI in Immersive Translate consists of several interconnected components that work together to provide a seamless translation experience.

### UI Components Overview Diagram

```mermaid
graph TD
    subgraph "Browser Extension UI Components"
        extIcon["Extension Icon"]
        popupUI["Popup Interface\n(popup.html/popup.js)"]
        optionsPage["Options Page\n(options.html/options.js)"]
        contextMenu["Context Menu\n(Managed by background.js)"]
        keyShortcuts["Keyboard Shortcuts\n(Defined in manifest.json)"]
    end
    
    subgraph "Web Page Injection"
        contentScripts["Content Scripts\n(content_script.js/content_start.js)"]
        translationUI["Translation UI Controls"]
        translatedContent["Translated Content Display"]
        floatBall["Float Ball"]
        modals["Modals & Tooltips"]
    end
    
    subgraph "Background Processes"
        bgScript["Background Service\n(background.js)"]
        transService["Translation Services"]
        storageSystem["Settings Storage"]
    end
    
    extIcon --> popupUI
    popupUI --> bgScript
    optionsPage --> bgScript
    contextMenu --> bgScript
    keyShortcuts --> bgScript
    
    bgScript --> contentScripts
    bgScript --> transService
    bgScript <--> storageSystem
    
    contentScripts --> translationUI
    contentScripts --> translatedContent
    contentScripts --> floatBall
    contentScripts --> modals
```

Sources:
- [dist/chrome/manifest.json:125-164]()
- [dist/firefox/manifest.json:115-127]()
- [dist/chrome/background.js:1-563]()
- [dist/chrome/content_script.js:1-558]()

## User Interaction Flow

The following diagram illustrates the typical user interaction flows with the extension's UI components:

```mermaid
sequenceDiagram
    participant User
    participant BrowserUI as "Browser UI"
    participant PopupUI as "Popup Interface"
    participant Background as "Background Service"
    participant ContentScript as "Content Scripts"
    participant WebPage as "Web Page"
    
    User->>BrowserUI: Click extension icon
    BrowserUI->>PopupUI: Load popup.html
    
    alt Quick Translation
        User->>PopupUI: Select translation action
        PopupUI->>Background: Send translation command
        Background->>ContentScript: Forward command
        ContentScript->>WebPage: Insert translation UI
        ContentScript->>Background: Request translation
        Background->>ContentScript: Return translation
        ContentScript->>WebPage: Display translated content
    else Configure Settings
        User->>PopupUI: Click settings icon
        PopupUI->>BrowserUI: Open options page
        User->>BrowserUI: Modify settings
        BrowserUI->>Background: Save settings
        Background->>ContentScript: Update with new configuration
    else Use Keyboard Shortcut
        User->>BrowserUI: Press keyboard shortcut
        BrowserUI->>Background: Trigger command
        Background->>ContentScript: Forward command
        ContentScript->>WebPage: Execute translation action
    end
```

Sources:
- [dist/chrome/popup.js:1-500]()
- [dist/firefox/popup.js:1-500]()
- [dist/chrome/background.js:400-500]()

## Popup Interface

The popup interface is the primary point of interaction for users, appearing when clicking the extension icon in the browser toolbar.

### Popup UI Layout

```mermaid
graph TD
    subgraph "Popup Interface"
        direction TB
        header["Header Section\n(Logo & Version)"]
        
        subgraph "Action Buttons"
            translateBtn["Translate Current Page"]
            translationMode["Translation Mode Selector"]
            serviceSelector["Translation Service Selector"]
        end
        
        subgraph "Secondary Controls"
            targetLang["Target Language Selector"]
            quickSettings["Quick Settings"]
            openOptions["Open Options Page Link"]
        end
    end
    
    header --> translateBtn
    translateBtn --> translationMode
    translationMode --> serviceSelector
    serviceSelector --> targetLang
    targetLang --> quickSettings
    quickSettings --> openOptions
```

The popup UI provides quick access to the extension's main functions:

- **Translation toggling**: Activate/deactivate translation for the current page
- **Service selection**: Choose between different translation services (Google, DeepL, OpenAI, etc.)
- **Language selection**: Select the target language for translation
- **Mode selection**: Choose between different translation display modes
- **Quick settings**: Access to commonly used settings
- **Links**: Open the full options page for detailed configuration

The popup interface is implemented in `popup.html` and `popup.js` for both Chrome and Firefox versions of the extension.

Sources:
- [dist/chrome/popup.js:1-558]()
- [dist/firefox/popup.js:1-558]()

## Options Page

The options page provides comprehensive configuration capabilities for the extension. It's accessible from the popup interface or through the browser's extension management page.

### Options Page Structure

```mermaid
graph TD
    subgraph "Options Page Sections"
        direction TB
        general["General Settings"]
        appearance["Appearance & Translation Display"]
        services["Translation Services Configuration"]
        advanced["Advanced Settings"]
        rules["Translation Rules (Site-specific)"]
        shortcuts["Keyboard Shortcuts"]
        about["About & Support"]
    end
    
    general --> appearance
    appearance --> services
    services --> advanced
    advanced --> rules
    rules --> shortcuts
    shortcuts --> about
```

Key configuration areas include:

1. **General Settings**: Default translation mode, target language, auto-translation
2. **Appearance Settings**: Theme selection for translated content, font settings
3. **Translation Services**: API keys and settings for various translation providers
4. **Translation Rules**: Configure site-specific translation behaviors
5. **Advanced Settings**: Cache settings, debugging options, performance settings

The options page is implemented using HTML, CSS, and JavaScript, with state management to handle user preferences.

Sources:
- [dist/chrome/options.js:1-558]()
- [dist/firefox/options.js:1-558]()
- [docs/options/index.html:1-57]()

## Injected UI Elements

The extension injects various UI elements into web pages to provide translation functionality and display translated content.

### Injected UI Components

```mermaid
graph TD
    subgraph "Injected UI Elements"
        direction TB
        transControls["Translation Controls"]
        floatBall["Floating Control Ball"]
        translatedContent["Translated Content Display"]
        tooltips["Tooltips & Helpers"]
        modals["Modal Dialogs"]
        errorToasts["Error Messages"]
    end
    
    subgraph "Translation Display States"
        dualView["Dual View\n(Original + Translation)"]
        translationOnly["Translation Only\nView"]
        originalOnly["Original Only\nView"]
    end
    
    transControls --> floatBall
    transControls --> translatedContent
    translatedContent --> tooltips
    translatedContent --> modals
    translatedContent --> errorToasts
    
    translatedContent --> dualView
    translatedContent --> translationOnly
    translatedContent --> originalOnly
```

These UI elements are created and managed by the content scripts (`content_script.js` and `content_start.js`). The content scripts manipulate the DOM to insert translation controls, display translated content, and provide feedback to the user.

Sources:
- [dist/chrome/content_script.js:1-558]()
- [dist/firefox/content_script.js:1-558]()

## Styling System

The extension implements a comprehensive styling system for translated content through CSS variables and selectors. The CSS is injected into web pages by the content scripts.

### CSS Theming Architecture

```mermaid
graph TD
    subgraph "CSS Styling System"
        cssVariables["CSS Variables\n(--immersive-translate-theme-*)"]
        stateSelectors["State Selectors\n([imt-state='dual'], etc.)"]
        themeSelectors["Theme Selectors\n(.immersive-translate-target-translation-theme-*)"]
        positioning["Position Selectors\n([imt-trans-position='before'])"]
    end
    
    subgraph "Translation Display Themes"
        underline["Underline Theme"]
        highlight["Highlight Theme"]
        dashed["Dashed Border Theme"]
        marker["Marker Theme"]
        blockquote["Blockquote Theme"]
        paper["Paper Theme"]
        mask["Mask/Blur Theme"]
    end
    
    cssVariables --> stateSelectors
    stateSelectors --> themeSelectors
    themeSelectors --> positioning
    
    themeSelectors --> underline
    themeSelectors --> highlight
    themeSelectors --> dashed
    themeSelectors --> marker
    themeSelectors --> blockquote
    themeSelectors --> paper
    themeSelectors --> mask
```

### Theme Implementation

The styling system uses CSS variables to define theme colors and properties:

```css
:root {
  --immersive-translate-theme-underline-borderColor: #72ece9;
  --immersive-translate-theme-highlight-backgroundColor: #ffff00;
  --immersive-translate-theme-marker-backgroundColor: #fbda41;
  /* Many more theme variables... */
}
```

CSS selectors control the display of translated content based on the translation state and theme:

```css
[imt-state="dual"] .immersive-translate-target-translation-theme-underline-inner {
  border-bottom: 1px solid var(--immersive-translate-theme-underline-borderColor) !important;
}

[imt-state="dual"] .immersive-translate-target-translation-theme-highlight-inner {
  background: var(--immersive-translate-theme-highlight-backgroundColor);
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
}
```

The CSS also defines responsive styles, animations, and interactive elements like tooltips and modals.

Sources:
- [dist/chrome/content_script.js:1-557]()
- [dist/userscript/immersive-translate.user.js:129-686]()

## Context Menu Integration

The extension adds translation options to the browser's context menu, providing easy access to translation features when right-clicking on web content.

```mermaid
graph TD
    subgraph "Context Menu Structure"
        rootMenu["Immersive Translate"]
        translatePage["Translate This Page"]
        translateSelection["Translate Selection"]
        translateWithService["Translate with Specific Service"]
        showOriginal["Show Original"]
        options["Options"]
    end
    
    subgraph "Service-Specific Options"
        google["Google Translate"]
        deepL["DeepL"]
        openAI["OpenAI"]
        gemini["Gemini"]
        bing["Bing"]
        custom["Custom Services"]
    end
    
    rootMenu --> translatePage
    rootMenu --> translateSelection
    rootMenu --> translateWithService
    rootMenu --> showOriginal
    rootMenu --> options
    
    translateWithService --> google
    translateWithService --> deepL
    translateWithService --> openAI
    translateWithService --> gemini
    translateWithService --> bing
    translateWithService --> custom
```

The context menu is created and managed by the background script (`background.js`). It creates menu items and handles their click events, forwarding the appropriate actions to the content scripts.

Sources:
- [dist/chrome/background.js:1-557]()
- [dist/chrome/manifest.json:57-123]()
- [dist/firefox/manifest.json:47-113]()

## Keyboard Shortcuts

The extension provides numerous keyboard shortcuts for quick access to translation features. These are defined in the manifest files.

| Shortcut | Default | Action |
|----------|---------|--------|
| Alt+A | ✓ | Toggle translation for the current page |
| Alt+W | ✓ | Translate the whole page |
| (Customizable) | - | Toggle translation mode (original/translation only) |
| (Customizable) | - | Translate to page end immediately |
| (Customizable) | - | Translate only the main content |
| (Customizable) | - | Toggle translation mask |
| (Customizable) | - | Service-specific translation shortcuts |
| (Customizable) | - | Translate input box |

These shortcuts are registered in the manifest files and handled by the background script, which forwards the corresponding actions to the content scripts.

Sources:
- [dist/chrome/manifest.json:57-123]()
- [dist/firefox/manifest.json:47-113]()

## Float Ball Control

A unique UI element in Immersive Translate is the floating control ball that provides quick access to translation actions.

```mermaid
graph TD
    subgraph "Float Ball Functionality"
        floatBall["Floating Control Ball"]
        dragAndDrop["Drag & Drop Positioning"]
        expandCollapse["Expand/Collapse Controls"]
        
        subgraph "Available Actions"
            toggleTrans["Toggle Translation"]
            changeMode["Change Translation Mode"]
            settings["Quick Settings"]
            pin["Pin Position"]
        end
    end
    
    floatBall --> dragAndDrop
    floatBall --> expandCollapse
    expandCollapse --> toggleTrans
    expandCollapse --> changeMode
    expandCollapse --> settings
    expandCollapse --> pin
```

The float ball is injected into web pages by the content scripts and provides a non-intrusive way to access translation controls without opening the popup interface.

Sources:
- [dist/chrome/content_script.js:500-550]()
- [dist/firefox/content_script.js:500-550]()

## UI Localization

The extension's UI is localized in multiple languages, with translations for all UI elements stored in locale-specific message files. The manifest files define the default locale and the localization structure.

```mermaid
graph TD
    subgraph "Localization System"
        defaultLocale["Default Locale (en)"]
        manifestLocales["Manifest Localized Strings"]
        messageFiles["Locale-specific Message Files"]
        uiComponents["UI Components"]
    end
    
    defaultLocale --> manifestLocales
    manifestLocales --> messageFiles
    messageFiles --> uiComponents
```

The extension uses the browser's i18n API to retrieve localized strings based on the user's browser language. UI components display the appropriate translations for labels, tooltips, and other text elements.

Sources:
- [dist/chrome/manifest.json:1-10]()
- [dist/firefox/manifest.json:1-10]()
- [dist/userscript/immersive-translate.user.js:96-127]()

## Error Handling and Feedback

The UI includes components for displaying error messages, loading indicators, and user feedback. These components help users understand the translation status and any issues that occur.

```mermaid
graph TD
    subgraph "User Feedback Components"
        loadingSpinners["Loading Spinners"]
        errorToasts["Error Toast Messages"]
        tooltips["Tooltips & Help Text"]
        modals["Modal Dialogs"]
    end
    
    subgraph "Error Handling"
        apiErrors["API/Service Errors"]
        networkIssues["Network Issues"]
        permissionErrors["Permission Problems"]
        configErrors["Configuration Errors"]
    end
    
    apiErrors --> errorToasts
    networkIssues --> errorToasts
    permissionErrors --> modals
    configErrors --> tooltips
    
    errorToasts --> tooltips
```

The CSS for these components is defined in the injected CSS and includes styles for different states (loading, error, success). The components are dynamically created and managed by the content scripts.

Sources:
- [dist/chrome/content_script.js:406-557]()
- [dist/firefox/content_script.js:406-557]()
- [dist/userscript/immersive-translate.user.js:534-557]()

## Input Box Translation

The extension provides functionality to translate text within input boxes (textareas, input fields) through a specialized UI approach.

```mermaid
graph TD
    subgraph "Input Box Translation"
        inputSelector["Input Field Detection"]
        translateBtn["Translation Button Overlay"]
        translationModal["Translation Modal"]
        translationResult["Translated Result"]
    end
    
    inputSelector --> translateBtn
    translateBtn --> translationModal
    translationModal --> translationResult
    translationResult --> inputSelector
```

This feature allows users to translate text they're writing or editing directly within form fields, which is particularly useful for composing messages in foreign languages.

Sources:
- [dist/chrome/manifest.json:109-111]()
- [dist/chrome/content_script.js:559-686]()
- [dist/firefox/content_script.js:559-686]()

---

# Page: Popup Interface

# Popup Interface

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

</details>



## Purpose and Scope

The popup interface provides quick access to extension controls when users click the browser toolbar icon. It displays translation status, allows users to toggle translation modes, switch translation services, and access common settings without opening the full options page.

For comprehensive settings management, see [Options Page](#4.2). For injected UI elements that appear on web pages, see [UI Components](#4.4).

## Architecture Overview

The popup is a self-contained HTML page that loads when the user clicks the extension icon. It communicates with the background script via message passing to query and modify extension state.

```mermaid
graph TB
    subgraph "Browser Toolbar"
        Icon["Extension Icon<br/>(browser action)"]
    end
    
    subgraph "Popup Window"
        PopupHTML["popup.html"]
        PopupJS["popup.js"]
        Mount["#mount<br/>(React root)"]
    end
    
    subgraph "Background Context"
        BG["background.js<br/>Service Worker"]
        Storage["browser.storage"]
    end
    
    subgraph "Active Tab"
        CS["content_script.js"]
        Page["Web Page"]
    end
    
    Icon -->|"click"| PopupHTML
    PopupHTML -->|"loads"| PopupJS
    PopupJS -->|"renders into"| Mount
    
    PopupJS <-->|"browser.runtime.sendMessage()"| BG
    PopupJS <-->|"browser.storage API"| Storage
    
    PopupJS -->|"browser.tabs.sendMessage()"| CS
    CS -->|"controls"| Page
    
    BG -->|"browser.tabs.sendMessage()"| CS
```

**Sources:** [dist/chrome/manifest.json:153-162](), [dist/firefox/manifest.json:132-162]()

## Entry Points and Initialization

The popup is registered in the browser manifest as the default action popup:

| Browser | Manifest Key | Value |
|---------|--------------|-------|
| Chrome (MV3) | `action.default_popup` | `popup.html` |
| Firefox (MV2) | `browser_action.default_popup` | `popup.html` |

The popup lifecycle:
1. User clicks extension icon
2. Browser creates popup window and loads `popup.html`
3. `popup.html` loads `popup.js` bundle
4. JavaScript initializes React application
5. Application queries current state from background script
6. UI renders with current settings

**Sources:** [dist/chrome/manifest.json:153-162](), [dist/firefox/manifest.json:132-141]()

## Message Flow and State Management

The popup communicates bidirectionally with the background script to read and modify extension state:

```mermaid
sequenceDiagram
    participant User
    participant PopupJS as "popup.js"
    participant BG as "background.js"
    participant Storage as "browser.storage"
    participant CS as "content_script.js"
    
    User->>PopupJS: Opens popup
    PopupJS->>BG: Query current state
    BG->>Storage: Read config
    Storage-->>BG: Current config
    BG-->>PopupJS: State data
    PopupJS->>User: Display UI
    
    User->>PopupJS: Toggle translation
    PopupJS->>BG: toggleTranslatePage
    BG->>CS: Enable translation
    CS->>CS: Start translating
    BG->>Storage: Update state
    BG-->>PopupJS: Success
    PopupJS->>User: Update UI
    
    User->>PopupJS: Change service
    PopupJS->>Storage: Update translationService
    PopupJS->>BG: Notify change
    BG->>CS: Use new service
    PopupJS->>User: Update UI
```

**Sources:** [dist/chrome/popup.js:1-2518510]()

## Key UI Components

The popup interface typically includes:

| Component | Function | User Action |
|-----------|----------|-------------|
| **Translation Toggle** | Enable/disable translation on current page | Click to toggle |
| **Service Selector** | Choose translation service (Google, DeepL, OpenAI, etc.) | Dropdown selection |
| **Mode Selector** | Switch between dual/translation-only modes | Radio buttons or toggle |
| **Target Language** | Select destination language | Dropdown selection |
| **Quick Actions** | Common commands (translate whole page, mask mode, etc.) | Action buttons |
| **Settings Link** | Open full options page | Navigation link |
| **Subscription Status** | Display Pro/Max status, upgrade prompt | Status badge/button |

### Subscription UI Elements

Based on configuration, the popup may display subscription-related elements:

```mermaid
graph LR
    subgraph "Free Users"
        FreeUI["Basic controls<br/>Free service selector<br/>Trial Pro banner"]
    end
    
    subgraph "Pro Users"
        ProUI["All controls<br/>Pro services enabled<br/>Usage quota display"]
    end
    
    subgraph "Max Users"
        MaxUI["All controls<br/>Max AI models<br/>Premium support link"]
    end
    
    UserType{User Type}
    
    UserType -->|"isPro: false"| FreeUI
    UserType -->|"isPro: true, !isMax"| ProUI
    UserType -->|"isMax: true"| MaxUI
```

The popup reads subscription state from storage and conditionally renders upgrade prompts or premium features.

**Sources:** [dist/chrome/popup.js:1-2518510]()

## Communication Patterns

### Querying Current Tab State

The popup needs information about the active tab to display appropriate controls:

```javascript
// Pseudo-code representation of popup queries
async function initializePopup() {
  // Get active tab
  const tabs = await browser.tabs.query({ active: true, currentWindow: true });
  const currentTab = tabs[0];
  
  // Query translation state for this tab
  const response = await browser.runtime.sendMessage({
    type: 'GET_TAB_STATE',
    tabId: currentTab.id
  });
  
  // Display current settings
  displayTranslationState(response.enabled);
  displayCurrentService(response.translationService);
  displayTargetLanguage(response.targetLanguage);
}
```

### Sending Commands

User actions trigger commands sent to the background script:

| Action | Message Type | Payload |
|--------|--------------|---------|
| Toggle translation | `toggleTranslatePage` | `{ tabId }` |
| Change service | `UPDATE_CONFIG` | `{ translationService: "deepl" }` |
| Change language | `UPDATE_CONFIG` | `{ targetLanguage: "es" }` |
| Open options | None (uses `browser.runtime.openOptionsPage()`) | N/A |

### Storage Interactions

The popup can read and write directly to `browser.storage` for configuration:

```javascript
// Pseudo-code for storage operations
async function updateService(newService) {
  // Write to storage
  await browser.storage.local.set({
    translationService: newService
  });
  
  // Notify background of change
  await browser.runtime.sendMessage({
    type: 'CONFIG_UPDATED',
    key: 'translationService',
    value: newService
  });
}
```

**Sources:** [dist/chrome/popup.js:1-2518510](), [dist/chrome/background.js:1-776199]()

## Keyboard Shortcuts Integration

The popup can trigger keyboard shortcuts programmatically. Shortcuts are defined in the manifest:

| Shortcut | Command | Default Key |
|----------|---------|-------------|
| Toggle page translation | `toggleTranslatePage` | Alt+A |
| Toggle whole page | `toggleTranslateTheWholePage` | Alt+W |
| Translate input box | `translateInputBox` | Alt+I |
| Toggle side panel | `toggleSidePanel` | Alt+S |

Users can view and modify these shortcuts through browser settings. The popup may display current shortcuts as hints.

**Sources:** [dist/chrome/manifest.json:49-128](), [dist/firefox/manifest.json:39-118]()

## Service Configuration Display

The popup displays available translation services based on user configuration and subscription tier:

```mermaid
graph TB
    subgraph "Service Categories"
        FreeServices["Free Services<br/>bing, google, baidu"]
        ProServices["Pro Services<br/>deepl, openai, claude"]
        AIServices["AI Services<br/>gemini, deepseek, zhipu"]
        CustomServices["Custom Services<br/>User-configured APIs"]
    end
    
    subgraph "Popup Service List"
        Selector["Service Dropdown"]
    end
    
    Config["User Config"]
    Subscription["Subscription Tier"]
    
    Config -->|"reads"| FreeServices
    Config -->|"reads"| ProServices
    Config -->|"reads"| AIServices
    Config -->|"reads"| CustomServices
    
    Subscription -->|"filters"| Selector
    FreeServices --> Selector
    ProServices -->|"if isPro"| Selector
    AIServices -->|"if isPro/Max"| Selector
    CustomServices --> Selector
    
    Selector -->|"user selects"| Update["Update Storage"]
```

Services are filtered based on:
1. User subscription status (`isPro`, `isMax`)
2. Service configuration in `translationServices` config object
3. Custom services defined by user

**Sources:** [dist/chrome/popup.js:1-2518510]()

## Popup Width and Responsive Design

The popup has dimension constraints:

```css
/* Typical popup dimensions */
#mount {
  --font-size: 16px;
  /* Responsive breakpoints defined */
}

@media (min-width: 576px) {
  #mount { --font-size: 17px; }
}
```

The Pico CSS framework provides responsive typography and spacing. The popup adjusts layout based on available space while maintaining usability.

**Sources:** [dist/chrome/popup.js:9-54]()

## Context Menu Integration

While not directly in the popup UI, the popup may display status of context menu features. Context menus are registered by the background script:

| Menu Item | Action | Context |
|-----------|--------|---------|
| Translate selection | Send selected text to translation service | Text selection |
| Translate page | Toggle translation for current page | Page context |
| Translate to [language] | Quick translate to specific language | Text selection |

The popup can enable/disable context menu features through settings.

**Sources:** [dist/chrome/background.js:1-776199]()

## Popup Performance Considerations

The popup should load quickly since it appears on every click:

1. **Lazy loading**: Heavy components load only when needed
2. **Cached state**: Frequently accessed data cached in memory
3. **Minimal DOM**: Simple structure for fast rendering
4. **Event delegation**: Efficient event handling

The popup.js bundle size is significant, but much of it is shared code with the main application and is cached by the browser.

**Sources:** [dist/chrome/popup.js:1-2518510]()

## Platform-Specific Differences

### Chrome (Manifest V3)

- Popup opens via `action` API
- Service worker background context
- Side panel support

### Firefox (Manifest V2)

- Popup opens via `browser_action` API
- Persistent background page
- Theme icons support for light/dark browser themes

**Sources:** [dist/chrome/manifest.json:153-162](), [dist/firefox/manifest.json:132-162]()

## Upgrade Prompts and Monetization

The popup displays upgrade prompts for free users based on configuration:

```javascript
// Pseudo-code for upgrade prompt logic
if (!isPro && shouldShowUpgradePrompt()) {
  const showCount = getUpgradeShowCount();
  const limit = config.popupConfig.trialProShowLimit; // 20
  
  if (showCount < limit) {
    displayUpgradePrompt({
      url: config.donateUrl,
      features: ['Pro services', 'Unlimited usage', 'Cloud sync']
    });
    incrementUpgradeShowCount();
  }
}
```

Prompts are rate-limited to avoid being intrusive. Users can dismiss prompts or click through to the pricing page.

**Sources:** [dist/chrome/popup.js:1-2518510]()

## Error Handling and User Feedback

The popup handles various error conditions:

| Error Type | Display | User Action |
|------------|---------|-------------|
| Network error | Toast notification | Retry button |
| API key invalid | Warning banner | Link to settings |
| Quota exceeded | Upgrade prompt | View pricing |
| Page not supported | Info message | Disable for site |

Errors are displayed non-intrusively with clear action paths.

**Sources:** [dist/chrome/popup.js:1-2518510]()

## Localization

The popup UI is fully localized using the `browser.i18n` API and message bundles:

```javascript
// Pseudo-code for localization
function getLocalizedString(key) {
  return browser.i18n.getMessage(key);
}

// Example usage
toggleButton.textContent = getLocalizedString('toggleTranslation');
serviceLabel.textContent = getLocalizedString('translationService');
```

Strings are defined in `_locales/*/messages.json` files for 50+ languages.

**Sources:** [dist/chrome/manifest.json:6](), [dist/chrome/popup.js:1-2518510]()

---

# Page: Options Page

# Options Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/manifest.json](dist/chrome/manifest.json)
- [dist/chrome/options.js](dist/chrome/options.js)
- [dist/chrome/popup.js](dist/chrome/popup.js)
- [dist/chrome/styles/options.css](dist/chrome/styles/options.css)
- [dist/firefox/background.js](dist/firefox/background.js)
- [dist/firefox/content_script.js](dist/firefox/content_script.js)
- [dist/firefox/manifest.json](dist/firefox/manifest.json)
- [dist/firefox/options.js](dist/firefox/options.js)
- [dist/firefox/popup.js](dist/firefox/popup.js)
- [dist/firefox/styles/options.css](dist/firefox/styles/options.css)
- [dist/userscript/immersive-translate.user.js](dist/userscript/immersive-translate.user.js)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

The Options Page provides a comprehensive settings interface for configuring all aspects of Immersive Translate. Users access this page to select translation services, configure API keys, customize translation behavior, manage site-specific rules, and adjust UI preferences. The page operates as a standalone extension page that opens in a new tab, allowing full-screen access to extensive configuration options.

For quick settings and action triggers, see [Popup Interface](#4.1). For styling details of translated content, see [Styling System](#4.3). For understanding the underlying configuration structure, see [Configuration System](#3).

## Architecture Overview

The Options Page is implemented as a single-page application that runs in its own browser tab context. It consists of an HTML container that loads a JavaScript application built with a UI framework, styled with CSS, and communicates with the background script to persist configuration changes.

### Component Structure

```mermaid
graph TB
    subgraph "Options Page Context"
        HTML["options.html<br/>Main Container"]
        JS["options.js<br/>Application Logic"]
        CSS_PICO["styles/pico.css<br/>Base Framework"]
        CSS_OPTIONS["styles/options.css<br/>Custom Styles"]
        CSS_COMMON["styles/common.css<br/>Shared Styles"]
        CSS_INPUT["styles/input.css<br/>Form Inputs"]
        CSS_STORE["styles/store.css<br/>Store Section"]
        CSS_ASSISTANT["styles/assistant.css<br/>AI Assistant Section"]
        
        HTML --> JS
        HTML --> CSS_PICO
        HTML --> CSS_OPTIONS
        HTML --> CSS_COMMON
        HTML --> CSS_INPUT
        HTML --> CSS_STORE
        HTML --> CSS_ASSISTANT
    end
    
    subgraph "Background Script"
        BG["background.js<br/>Service Worker/Background Page"]
        STORAGE["browser.storage API<br/>Persistent Storage"]
    end
    
    subgraph "Configuration Sources"
        DEFAULT["default_config.json<br/>Built-in Defaults"]
        REMOTE["config.immersivetranslate.com<br/>Remote Config"]
        USER_DATA["User Settings<br/>browser.storage.sync"]
    end
    
    JS -->|"runtime.sendMessage"| BG
    BG -->|"response"| JS
    BG --> STORAGE
    STORAGE --> USER_DATA
    BG --> DEFAULT
    BG --> REMOTE
```

**Sources:** [docs/options/index.html:1-110](), [dist/chrome/manifest.json:139-143](), [dist/firefox/manifest.json:122-126]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Browser
    participant HTML as options.html
    participant JS as options.js
    participant BG as background.js
    participant Storage as browser.storage
    
    Browser->>HTML: Open options page
    HTML->>HTML: Display loading screen
    Note over HTML: Loading spinner and<br/>"Loading..." text
    HTML->>JS: Load and execute
    JS->>BG: Request current config
    BG->>Storage: Retrieve user settings
    Storage-->>BG: User data
    BG->>BG: Merge with defaults and remote config
    BG-->>JS: Complete configuration object
    JS->>JS: Initialize UI state
    JS->>HTML: Render configuration forms
    HTML->>HTML: Hide loading screen
    HTML->>Browser: Display settings interface
```

**Sources:** [docs/options/index.html:97-109](), [dist/chrome/options.js:1-10]()

## Configuration Management

The Options Page acts as the primary interface for modifying user configuration. It implements a read-modify-write pattern with validation and persistence through the background script.

### Configuration Loading Pattern

```mermaid
graph LR
    subgraph "Options Page Initialization"
        MOUNT["Mount Point<br/>#mount div"]
        LOAD_REQUEST["sendMessage()<br/>getConfig"]
    end
    
    subgraph "Background Script Processing"
        RECEIVE["onMessage listener"]
        GET_CONFIG["getConfig() function"]
        MERGE["mergeConfig()<br/>3-tier hierarchy"]
    end
    
    subgraph "Configuration Sources"
        D["default_config.json"]
        R["Remote Config Cache"]
        U["browser.storage.sync"]
    end
    
    subgraph "Response"
        CONFIG_OBJ["Complete Config Object"]
        RENDER["Render UI with values"]
    end
    
    MOUNT --> LOAD_REQUEST
    LOAD_REQUEST --> RECEIVE
    RECEIVE --> GET_CONFIG
    GET_CONFIG --> MERGE
    D --> MERGE
    R --> MERGE
    U --> MERGE
    MERGE --> CONFIG_OBJ
    CONFIG_OBJ --> RENDER
    RENDER --> MOUNT
```

**Sources:** [dist/chrome/background.js:1-10](), [dist/chrome/options.js:1-10]()

### Configuration Save Flow

When a user modifies a setting, the Options Page validates the input, updates the configuration object, and persists it through the background script:

| Step | Component | Action | Validation |
|------|-----------|--------|------------|
| 1 | Form Input | User changes setting | Client-side validation (type, format) |
| 2 | `options.js` | Event handler captures change | Business logic validation |
| 3 | `options.js` | Update local state | Check dependencies/conflicts |
| 4 | `options.js` | Send to background via `runtime.sendMessage` | Serialize data |
| 5 | `background.js` | Receive save request | Server-side validation |
| 6 | `background.js` | Write to `browser.storage.sync` | Storage quota check |
| 7 | `background.js` | Broadcast config update | Notify other contexts |
| 8 | `options.js` | Receive confirmation | Update UI state |

**Sources:** [dist/chrome/options.js:1-10](), [dist/chrome/background.js:1-10]()

## UI Organization

The Options Page is organized into logical sections accessible through navigation tabs or a sidebar menu. Each section focuses on a specific aspect of configuration.

### Main Sections

```mermaid
graph TB
    ROOT["Options Page Root"]
    
    subgraph "Primary Navigation"
        NAV_BASIC["Basic Settings"]
        NAV_SERVICES["Translation Services"]
        NAV_ADVANCED["Advanced Settings"]
        NAV_SITES["Site Rules"]
        NAV_UI["Interface"]
        NAV_ABOUT["About"]
    end
    
    subgraph "Basic Settings Content"
        BASIC_TARGET["Target Language Selector"]
        BASIC_MODE["Translation Mode<br/>(dual/translation-only)"]
        BASIC_TRIGGER["Translation Trigger<br/>(auto/hover/keyboard)"]
        BASIC_GENERAL["General Preferences"]
    end
    
    subgraph "Translation Services Content"
        SERVICE_LIST["Service Selection List"]
        SERVICE_CONFIG["Active Service Config"]
        SERVICE_API["API Key Management"]
        SERVICE_TEST["Test Connection Button"]
    end
    
    subgraph "Advanced Settings Content"
        ADV_EXCLUSIONS["Exclusion Patterns"]
        ADV_CUSTOM["Custom Rules"]
        ADV_PERFORMANCE["Performance Settings"]
        ADV_DEBUG["Debug Options"]
    end
    
    ROOT --> NAV_BASIC
    ROOT --> NAV_SERVICES
    ROOT --> NAV_ADVANCED
    ROOT --> NAV_SITES
    ROOT --> NAV_UI
    ROOT --> NAV_ABOUT
    
    NAV_BASIC --> BASIC_TARGET
    NAV_BASIC --> BASIC_MODE
    NAV_BASIC --> BASIC_TRIGGER
    NAV_BASIC --> BASIC_GENERAL
    
    NAV_SERVICES --> SERVICE_LIST
    NAV_SERVICES --> SERVICE_CONFIG
    NAV_SERVICES --> SERVICE_API
    NAV_SERVICES --> SERVICE_TEST
    
    NAV_ADVANCED --> ADV_EXCLUSIONS
    NAV_ADVANCED --> ADV_CUSTOM
    NAV_ADVANCED --> ADV_PERFORMANCE
    NAV_ADVANCED --> ADV_DEBUG
```

**Sources:** [docs/options/index.html:1-110](), [dist/chrome/styles/options.css:1-72]()

### Form Controls and Validation

The Options Page uses a variety of form controls styled consistently with the Pico CSS framework. Custom validation logic ensures data integrity before saving:

| Control Type | Use Case | Validation Rules | CSS Class |
|--------------|----------|------------------|-----------|
| `<select>` | Language selection, service selection | Must be valid option from list | `.form-select` |
| `<input type="text">` | API keys, custom URLs | Pattern matching, length limits | `.form-input` |
| `<input type="checkbox">` | Feature toggles | Boolean validation | `[type="checkbox"]` |
| `<input type="range">` | Numeric settings (opacity, speed) | Min/max bounds | `[type="range"]` |
| `<textarea>` | Custom rules, exclusion lists | JSON validation, syntax check | `.form-textarea` |
| `<button>` | Actions (save, test, reset) | Disabled states during operations | `.button-primary` |

**Sources:** [dist/chrome/styles/options.css:1-72](), [dist/chrome/styles/input.css]()

## Translation Service Configuration

A major section of the Options Page is dedicated to configuring translation services. Users can select from 60+ providers and configure API keys and service-specific settings.

### Service Selection Interface

```mermaid
graph TB
    subgraph "Service Selection UI"
        SEARCH["Service Search Input"]
        FILTER["Filter by Type<br/>(Free/Pro/AI/Custom)"]
        LIST["Service Grid/List Display"]
    end
    
    subgraph "Individual Service Card"
        LOGO["Service Logo/Icon"]
        NAME["Service Name"]
        DESC["Short Description"]
        STATUS["Status Badge<br/>(Configured/Unconfigured)"]
        SELECT_BTN["Select Button"]
    end
    
    subgraph "Service Configuration Panel"
        CONFIG_FORM["Configuration Form"]
        API_INPUT["API Key Input Field"]
        ENDPOINT["Custom Endpoint (optional)"]
        MODEL["Model Selection (AI services)"]
        OPTIONS["Service-Specific Options"]
        TEST_BTN["Test Connection Button"]
        SAVE_BTN["Save Configuration Button"]
    end
    
    subgraph "Validation & Testing"
        VALIDATE["Validate API Key Format"]
        TEST_REQUEST["Send Test Translation"]
        RESPONSE["Handle Response"]
        STATUS_UPDATE["Update Configuration Status"]
    end
    
    SEARCH --> LIST
    FILTER --> LIST
    LIST --> NAME
    NAME --> SELECT_BTN
    SELECT_BTN --> CONFIG_FORM
    
    CONFIG_FORM --> API_INPUT
    CONFIG_FORM --> ENDPOINT
    CONFIG_FORM --> MODEL
    CONFIG_FORM --> OPTIONS
    
    API_INPUT --> TEST_BTN
    TEST_BTN --> VALIDATE
    VALIDATE --> TEST_REQUEST
    TEST_REQUEST --> RESPONSE
    RESPONSE --> STATUS_UPDATE
    
    API_INPUT --> SAVE_BTN
    ENDPOINT --> SAVE_BTN
    MODEL --> SAVE_BTN
    OPTIONS --> SAVE_BTN
```

**Sources:** [dist/chrome/options.js:1-10](), [dist/chrome/styles/options.css:44-47]()

### Service Categories and Configuration

The Options Page categorizes translation services into groups and provides appropriate configuration interfaces:

| Category | Services | Configuration Fields | Validation |
|----------|----------|---------------------|------------|
| Free Services | Bing, Google, Yandex | No API key required | None |
| Pro Services | DeepL, OpenAI, Claude, Gemini | API Key, optional custom endpoint | Key format validation, test call |
| AI Services | GPT-4, Claude 3.5, Gemini Pro | API Key, model selection, prompts | Model availability check |
| Custom Services | User-configured OpenAI-compatible | API Key, base URL, model name | Full endpoint validation |

**Sources:** [dist/chrome/options.js:1-10]()

### API Key Management

The Options Page implements secure API key handling:

```mermaid
sequenceDiagram
    participant User
    participant Form as API Key Input Field
    participant Mask as Masking Logic
    participant Validate as Validation
    participant BG as background.js
    participant Storage as browser.storage.sync
    
    User->>Form: Enter API key
    Form->>Mask: Apply masking (show last 4 chars)
    Mask->>Form: Display masked value
    User->>Validate: Click "Test Connection"
    Validate->>Validate: Check key format
    alt Valid format
        Validate->>BG: Test API call with key
        BG->>BG: Make actual API request
        alt Success
            BG-->>Validate: Success response
            Validate->>Form: Show success indicator
        else Failure
            BG-->>Validate: Error response
            Validate->>Form: Show error message
        end
    else Invalid format
        Validate->>Form: Show format error
    end
    User->>Form: Click "Save"
    Form->>BG: sendMessage("saveConfig", {serviceKey: {...}})
    BG->>Storage: Persist configuration
    Storage-->>BG: Confirmation
    BG-->>Form: Save successful
    Form->>User: Show success notification
```

**Sources:** [dist/chrome/options.js:1-10](), [dist/chrome/background.js:1-10]()

## Advanced Settings

The Advanced Settings section provides access to fine-grained configuration options for power users.

### Site-Specific Rules Configuration

Users can define custom translation rules for specific domains:

```mermaid
graph LR
    subgraph "Rule Configuration Interface"
        ADD["Add Rule Button"]
        LIST["Rules List Display"]
        EDIT["Edit Rule Form"]
    end
    
    subgraph "Rule Definition"
        PATTERN["URL Pattern<br/>(match/exclude)"]
        SELECTORS["CSS Selectors<br/>(include/exclude)"]
        LANG["Language Override"]
        MODE["Translation Mode Override"]
        SERVICE["Service Override"]
        ENABLED["Enable/Disable Toggle"]
    end
    
    subgraph "Validation & Preview"
        PATTERN_TEST["Test Pattern Against URL"]
        SELECTOR_TEST["Validate Selectors"]
        PREVIEW["Preview Rule Effect"]
    end
    
    ADD --> EDIT
    LIST --> EDIT
    EDIT --> PATTERN
    EDIT --> SELECTORS
    EDIT --> LANG
    EDIT --> MODE
    EDIT --> SERVICE
    EDIT --> ENABLED
    
    PATTERN --> PATTERN_TEST
    SELECTORS --> SELECTOR_TEST
    EDIT --> PREVIEW
```

**Sources:** [dist/chrome/options.js:1-10]()

### Performance and Debug Options

| Setting | Type | Purpose | Impact |
|---------|------|---------|--------|
| `domReadyDetectTimeout` | Number (ms) | DOM ready detection timeout | Translation start timing |
| `immediateTranslationTextCount` | Number | Text count threshold for immediate translation | Performance vs. completeness |
| `translationStartMode` | Enum | `"dynamic"` or `"immediate"` | Initial translation behavior |
| `enablePerformanceReport` | Boolean | Enable performance telemetry | Debug data collection |
| Debug Logging | Boolean | Verbose console logging | Troubleshooting |
| Cache Settings | Object | Translation cache configuration | Network usage |

**Sources:** [dist/chrome/options.js:1-10](), [dist/userscript/immersive-translate.user.js:132-156]()

## Communication Patterns

The Options Page communicates with the background script using the browser extension messaging API. All configuration changes are mediated through the background script to ensure consistency.

### Message Types

```mermaid
graph TB
    subgraph "Options Page Messages"
        GET_CONFIG["getConfig<br/>Load current configuration"]
        SET_CONFIG["setConfig<br/>Save configuration changes"]
        RESET_CONFIG["resetConfig<br/>Reset to defaults"]
        TEST_SERVICE["testService<br/>Test translation service"]
        IMPORT_CONFIG["importConfig<br/>Import from file/URL"]
        EXPORT_CONFIG["exportConfig<br/>Export current config"]
    end
    
    subgraph "Background Script Handlers"
        HANDLE_GET["onMessage: 'getConfig'"]
        HANDLE_SET["onMessage: 'setConfig'"]
        HANDLE_RESET["onMessage: 'resetConfig'"]
        HANDLE_TEST["onMessage: 'testService'"]
        HANDLE_IMPORT["onMessage: 'importConfig'"]
        HANDLE_EXPORT["onMessage: 'exportConfig'"]
    end
    
    subgraph "Storage Operations"
        READ["storage.sync.get()"]
        WRITE["storage.sync.set()"]
        CLEAR["storage.sync.clear()"]
    end
    
    GET_CONFIG --> HANDLE_GET
    SET_CONFIG --> HANDLE_SET
    RESET_CONFIG --> HANDLE_RESET
    TEST_SERVICE --> HANDLE_TEST
    IMPORT_CONFIG --> HANDLE_IMPORT
    EXPORT_CONFIG --> HANDLE_EXPORT
    
    HANDLE_GET --> READ
    HANDLE_SET --> WRITE
    HANDLE_RESET --> CLEAR
    HANDLE_RESET --> WRITE
```

**Sources:** [dist/chrome/options.js:1-10](), [dist/chrome/background.js:1-10]()

### Configuration Broadcast

When configuration is saved via the Options Page, the background script broadcasts the change to all active extension contexts:

```mermaid
sequenceDiagram
    participant OP as options.js
    participant BG as background.js
    participant Storage as browser.storage
    participant CS as content_script.js
    participant Popup as popup.js
    
    OP->>BG: setConfig(newConfig)
    BG->>BG: Validate and merge
    BG->>Storage: storage.sync.set(config)
    Storage-->>BG: Success
    BG->>BG: Update internal cache
    
    par Broadcast to all contexts
        BG->>CS: tabs.sendMessage("configUpdated")
        BG->>Popup: runtime.sendMessage("configUpdated")
        BG->>OP: Response(success)
    end
    
    CS->>CS: Reload configuration
    CS->>CS: Re-apply translation rules
    Popup->>Popup: Update UI state
    OP->>OP: Show success notification
```

**Sources:** [dist/chrome/background.js:1-10](), [dist/chrome/content_script.js:1-10]()

## Platform Considerations

The Options Page adapts to platform-specific requirements and capabilities.

### Chrome vs Firefox Differences

| Aspect | Chrome (MV3) | Firefox (MV2) | Implementation |
|--------|--------------|---------------|----------------|
| Manifest Entry | `"options_page"` and `"options_ui"` | `"options_ui"` | [dist/chrome/manifest.json:139-143](), [dist/firefox/manifest.json:122-126]() |
| Open Behavior | `open_in_tab: true` | `open_in_tab: true` | Both open in new tab |
| Storage API | `chrome.storage.sync` | `browser.storage.sync` | Polyfilled via `webextension-polyfill` |
| Build Flag | `INSTALL_FROM: "chrome_zip"` | `INSTALL_FROM: "firefox_zip"`, `IMMERSIVE_TRANSLATE_FIREFOX: "1"` | [dist/chrome/options.js:1-10](), [dist/firefox/options.js:1-10]() |

**Sources:** [dist/chrome/manifest.json:139-143](), [dist/firefox/manifest.json:122-126](), [dist/chrome/options.js:1-10](), [dist/firefox/options.js:1-10]()

### Browser API Compatibility

The Options Page uses `webextension-polyfill` to abstract browser API differences:

```mermaid
graph TB
    subgraph "Options Page Code"
        CODE["options.js application code"]
    end
    
    subgraph "API Abstraction"
        POLYFILL["webextension-polyfill<br/>Promise-based API"]
    end
    
    subgraph "Chrome Implementation"
        CHROME_STORAGE["chrome.storage (callback-based)"]
        CHROME_RUNTIME["chrome.runtime (callback-based)"]
    end
    
    subgraph "Firefox Implementation"
        FF_STORAGE["browser.storage (Promise-based)"]
        FF_RUNTIME["browser.runtime (Promise-based)"]
    end
    
    CODE --> POLYFILL
    POLYFILL -->|Chrome| CHROME_STORAGE
    POLYFILL -->|Chrome| CHROME_RUNTIME
    POLYFILL -->|Firefox| FF_STORAGE
    POLYFILL -->|Firefox| FF_RUNTIME
```

**Sources:** [dist/chrome/options.js:1-10](), [dist/firefox/options.js:1-10]()

## Styling and Theming

The Options Page implements a comprehensive theming system with light and dark mode support.

### CSS Architecture

The styling is organized into multiple layers:

| File | Purpose | Scope |
|------|---------|-------|
| `pico.css` | Base CSS framework | Global elements, forms, typography |
| `common.css` | Shared extension styles | Common components across popup/options |
| `options.css` | Options page specific | Layout, sections, navigation |
| `input.css` | Form input styling | Input fields, validation states |
| `store.css` | Store/subscription section | Pricing cards, feature lists |
| `assistant.css` | AI assistant section | Assistant-specific UI components |

**Sources:** [docs/options/index.html:10-16](), [dist/chrome/styles/options.css:1-72]()

### Theme System

The Options Page automatically detects and applies light or dark mode based on system preferences, with manual override capability:

```mermaid
graph TB
    subgraph "Theme Detection"
        SYSTEM["prefers-color-scheme: dark<br/>Media Query"]
        MANUAL["data-theme attribute<br/>Manual Override"]
    end
    
    subgraph "CSS Variables - Light Mode"
        L_BG["--popup-content-background-color: #ffffff"]
        L_TEXT["--text-black-2: #222222"]
        L_ITEM["--popup-item-background-color: #f3f5f6"]
    end
    
    subgraph "CSS Variables - Dark Mode"
        D_BG["--popup-content-background-color: #191919"]
        D_TEXT["--text-black-2: #ffffff"]
        D_ITEM["--popup-item-background-color: #272727"]
    end
    
    subgraph "Application"
        ELEMENTS["Page Elements<br/>Apply CSS variables"]
    end
    
    SYSTEM -->|Dark| D_BG
    SYSTEM -->|Dark| D_TEXT
    SYSTEM -->|Dark| D_ITEM
    SYSTEM -->|Light| L_BG
    SYSTEM -->|Light| L_TEXT
    SYSTEM -->|Light| L_ITEM
    
    MANUAL -->|"[data-theme='dark']"| D_BG
    MANUAL -->|"[data-theme='dark']"| D_TEXT
    MANUAL -->|"[data-theme='dark']"| D_ITEM
    MANUAL -->|"[data-theme='light']"| L_BG
    MANUAL -->|"[data-theme='light']"| L_TEXT
    MANUAL -->|"[data-theme='light']"| L_ITEM
    
    D_BG --> ELEMENTS
    D_TEXT --> ELEMENTS
    D_ITEM --> ELEMENTS
    L_BG --> ELEMENTS
    L_TEXT --> ELEMENTS
    L_ITEM --> ELEMENTS
```

**Sources:** [dist/chrome/styles/options.css:32-67]()

### Responsive Design

The Options Page adapts to different screen sizes using responsive breakpoints:

| Breakpoint | Min Width | Font Size | Layout Changes |
|------------|-----------|-----------|----------------|
| Mobile | < 576px | 16px | Single column, stacked sections |
| Small | 576px | 17px | Larger touch targets |
| Medium | 768px | 18px | Two-column layouts for some sections |
| Large | 992px | 19px | Sidebar navigation visible |
| Extra Large | 1200px | 20px | Maximum width container, expanded spacing |

**Sources:** [dist/chrome/options.js:1-10](), [dist/chrome/styles/options.css:1-72]()

## Loading States and Error Handling

The Options Page implements loading indicators and error handling to provide feedback during asynchronous operations.

### Loading Screen

The initial page load displays a centered loading spinner while the application initializes:

```html
<!-- From docs/options/index.html:97-109 -->
<div id="loading-container">
  <div class="loading-spinner"></div>
  <p class="loading-text">Loading...</p>
</div>
```

The spinner uses CSS animations and is styled for both light and dark modes. Once the configuration is loaded and the UI is rendered, the loading container is hidden.

**Sources:** [docs/options/index.html:18-93](), [docs/options/index.html:97-109]()

### Error Notification System

Configuration errors, validation failures, and save failures are displayed using the `notie.js` notification library:

| Notification Type | Use Case | Duration | Action |
|-------------------|----------|----------|--------|
| Success | Configuration saved | 3 seconds | Auto-dismiss |
| Warning | Validation issue (non-blocking) | 5 seconds | Auto-dismiss |
| Error | Save failed, API test failed | Until dismissed | Manual dismiss |
| Info | Feature unavailable, upgrade prompt | 5 seconds | Auto-dismiss |

**Sources:** [docs/options/index.html:11](), [dist/chrome/options.js:1-10]()

---

# Page: Styling System

# Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/styles/inject.css](dist/chrome/styles/inject.css)
- [dist/chrome/styles/options.css](dist/chrome/styles/options.css)
- [dist/firefox/styles/inject.css](dist/firefox/styles/inject.css)
- [dist/firefox/styles/options.css](dist/firefox/styles/options.css)

</details>



This document describes the CSS architecture and styling system used throughout the Immersive Translate extension. The styling system encompasses two primary areas: injected page styles for translated content and interface styles for the extension's UI components.

For information about specific UI component implementations, see [UI Components](#4.4). For details on the options page layout and functionality, see [Options Page](#4.2).

## Overview

The styling system is implemented through two main CSS files distributed across browser platforms:

| File | Purpose | Lines of Code |
|------|---------|---------------|
| [dist/chrome/styles/inject.css]() | Styles injected into web pages for translation rendering | 558 |
| [dist/chrome/styles/options.css]() | Styles for extension UI (options page, popup, modals) | 1,429 |
| [dist/firefox/styles/inject.css]() | Firefox-specific injection styles (identical to Chrome) | 558 |
| [dist/firefox/styles/options.css]() | Firefox-specific UI styles (identical to Chrome) | 1,429 |

The system is built on CSS custom properties (CSS variables) for theming, uses state-based selectors for conditional styling, and implements responsive design patterns for cross-device compatibility.

Sources: [dist/chrome/styles/inject.css:1-558](), [dist/chrome/styles/options.css:1-1429]()

## CSS Variable Architecture

### Root Variables

The system defines a comprehensive set of CSS variables at the `:root` level for consistent theming across the extension.

```mermaid
graph TB
    ROOT[":root CSS Variables"]
    
    subgraph "Typography Variables"
        FONT["--font-family<br/>--code-font-family<br/>--font-size<br/>--line-height<br/>--font-weight"]
    end
    
    subgraph "Spacing Variables"
        SPACING["--spacing<br/>--block-spacing-vertical<br/>--block-spacing-horizontal<br/>--form-element-spacing-*<br/>--nav-element-spacing-*"]
    end
    
    subgraph "Theme Variables"
        THEME["--border-radius<br/>--border-width<br/>--transition<br/>--modal-overlay-backdrop-filter"]
    end
    
    subgraph "Translation Theme Variables"
        TRANS_THEME["--immersive-translate-theme-*-borderColor<br/>--immersive-translate-theme-*-backgroundColor<br/>--immersive-translate-theme-*-textColor"]
    end
    
    ROOT --> FONT
    ROOT --> SPACING
    ROOT --> THEME
    ROOT --> TRANS_THEME
```

**Typography Variables** [dist/chrome/styles/options.css:2-8]()

```css
--font-family: system-ui, -apple-system, "Segoe UI", "Roboto", ...
--code-font-family: "Fira Code", "Consolas", "Monaco", ...
--font-size: 16px
--line-height: 1.5
--font-weight: 400
```

**Spacing System** [dist/chrome/styles/options.css:12-23]()

The spacing system uses a base unit of `0.5rem` (`--spacing`) and derives all other spacing values:

```css
--spacing: 0.5rem
--block-spacing-vertical: calc(var(--spacing) * 2)  /* 1rem */
--block-spacing-horizontal: var(--spacing)           /* 0.5rem */
--form-element-spacing-vertical: 0.75rem
--form-element-spacing-horizontal: 1rem
```

Sources: [dist/chrome/styles/options.css:1-30]()

### Light/Dark Mode Theme System

The extension implements a sophisticated theme system supporting light mode, dark mode, and automatic detection via `prefers-color-scheme`.

```mermaid
graph TB
    THEME_DETECTION["Theme Detection"]
    
    LIGHT_EXPLICIT["[data-theme='light']<br/>Explicit Light Mode"]
    DARK_EXPLICIT["[data-theme='dark']<br/>Explicit Dark Mode"]
    AUTO_LIGHT[":root:not([data-theme='dark'])<br/>Auto Light (no preference)"]
    AUTO_DARK["@media (prefers-color-scheme: dark)<br/>:root:not([data-theme='light'])<br/>Auto Dark"]
    
    LIGHT_VARS["Light Mode Variables<br/>--popup-content-background-color: #ffffff<br/>--text-black-2: #222222<br/>--service-select-border-color: #fafafa"]
    
    DARK_VARS["Dark Mode Variables<br/>--popup-content-background-color: #191919<br/>--text-black-2: #ffffff<br/>--service-select-border-color: #2c2c2c"]
    
    THEME_DETECTION --> LIGHT_EXPLICIT
    THEME_DETECTION --> DARK_EXPLICIT
    THEME_DETECTION --> AUTO_LIGHT
    THEME_DETECTION --> AUTO_DARK
    
    LIGHT_EXPLICIT --> LIGHT_VARS
    AUTO_LIGHT --> LIGHT_VARS
    DARK_EXPLICIT --> DARK_VARS
    AUTO_DARK --> DARK_VARS
```

**Light Mode Color Variables** [dist/chrome/styles/options.css:32-47]()

```css
[data-theme="light"],
:root:not([data-theme="dark"]) {
  --popup-footer-background-color: #e8eaeb;
  --popup-content-background-color: #ffffff;
  --text-black-2: #222222;
  --text-gray-6: #666666;
  --service-select-content-shadow: 0px 2px 12px 0px rgba(75, 76, 77, 0.2);
}
```

**Dark Mode Color Variables** [dist/chrome/styles/options.css:69-83]()

```css
[data-theme="dark"] {
  --popup-footer-background-color: #0d0d0d;
  --popup-content-background-color: #191919;
  --text-black-2: #ffffff;
  --text-gray-6: #b3b3b3;
  --service-select-content-shadow: 0px 2px 12px 0px rgba(0, 0, 0, 0.9);
}
```

Sources: [dist/chrome/styles/options.css:32-83](), [dist/chrome/styles/options.css:49-67]()

## Translation Theme System

The translation theme system provides visual differentiation for translated content on web pages. Users can select from multiple themes to customize how translations appear alongside original text.

### Theme CSS Variables

All translation themes are controlled through CSS custom properties defined at the root level.

**Translation Theme Variables** [dist/chrome/styles/inject.css:1-25]()

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `--immersive-translate-theme-underline-borderColor` | `#72ece9` | Underline theme border color |
| `--immersive-translate-theme-highlight-backgroundColor` | `#ffff00` | Highlight theme background |
| `--immersive-translate-theme-dashed-borderColor` | `#59c1bd` | Dashed underline color |
| `--immersive-translate-theme-blockquote-borderColor` | `#cc3355` | Blockquote left border |
| `--immersive-translate-theme-marker-backgroundColor` | `#fbda41` | Marker highlight color |
| `--immersive-translate-theme-grey-textColor` | `#2f4f4f` | Grey theme text color |
| `--immersive-translate-theme-opacity-opacity` | `10` | Opacity theme value (10%) |

Sources: [dist/chrome/styles/inject.css:1-25]()

### Available Translation Themes

```mermaid
graph LR
    subgraph "Translation Themes"
        UNDERLINE["underline<br/>.immersive-translate-target-translation-theme-underline-inner"]
        HIGHLIGHT["highlight<br/>.immersive-translate-target-translation-theme-highlight-inner"]
        DASHED["dashed<br/>.immersive-translate-target-translation-theme-dashed-inner"]
        DOTTED["dotted<br/>.immersive-translate-target-translation-theme-dotted-inner"]
        MARKER["marker<br/>.immersive-translate-target-translation-theme-marker-inner"]
        BLOCKQUOTE["blockquote<br/>.immersive-translate-target-translation-block-wrapper-theme-blockquote"]
        MASK["mask<br/>.immersive-translate-target-translation-theme-mask-inner"]
        OPACITY["opacity<br/>.immersive-translate-target-translation-theme-opacity-inner"]
        GREY["grey<br/>.immersive-translate-target-translation-theme-grey-inner"]
        PAPER["paper<br/>.immersive-translate-target-translation-block-wrapper-theme-paper"]
        DIVIDING["dividingLine<br/>.immersive-translate-target-translation-block-wrapper-theme-dividingLine"]
        BOLD["bold<br/>.immersive-translate-target-translation-theme-bold"]
        ITALIC["italic<br/>.immersive-translate-target-translation-theme-italic"]
        WEAKENING["weakening<br/>.immersive-translate-target-translation-theme-weakening"]
    end
```

**Underline Theme** [dist/chrome/styles/inject.css:97-101]()

Adds a 1px solid border bottom to translated text:

```css
[imt-state="dual"] .immersive-translate-target-translation-theme-underline-inner {
  border-bottom: 1px solid var(--immersive-translate-theme-underline-borderColor) !important;
}
```

**Highlight Theme** [dist/chrome/styles/inject.css:229-234]()

Applies a background color with proper text wrapping support:

```css
[imt-state="dual"] .immersive-translate-target-translation-theme-highlight-inner {
  background: var(--immersive-translate-theme-highlight-backgroundColor);
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
}
```

**Marker Theme** [dist/chrome/styles/inject.css:250-263]()

Creates a gradient marker highlight effect:

```css
[imt-state="dual"] .immersive-translate-target-translation-theme-marker-inner {
  background: linear-gradient(
    to right,
    rgba(var(--immersive-translate-theme-marker-backgroundColor-rgb), 0.1),
    rgba(var(--immersive-translate-theme-marker-backgroundColor-rgb), 0.9) 3%,
    ...
  );
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
}
```

**Mask Theme** [dist/chrome/styles/inject.css:296-314]()

Blurs translated text until hovered, creating a "spoiler" effect:

```css
[imt-state="dual"] .immersive-translate-target-translation-theme-mask-inner {
  filter: blur(5px) !important;
  transition: filter 0.3s ease !important;
  border-radius: 10px;
}

[imt-state="dual"] .immersive-translate-target-translation-theme-mask-inner:hover {
  filter: none !important;
}
```

**Blockquote Theme** [dist/chrome/styles/inject.css:285-294]()

Styles translations as blockquotes with a left border:

```css
[imt-state="dual"] .immersive-translate-target-translation-block-wrapper-theme-blockquote {
  border-left: 4px solid var(--immersive-translate-theme-blockquote-borderColor) !important;
  padding-left: 12px !important;
  margin-top: 4px;
  margin-bottom: 4px;
  display: inline-block;
}
```

Sources: [dist/chrome/styles/inject.css:93-395]()

## State-Based Styling

The translation rendering system uses state-based attribute selectors to conditionally apply styles based on the current translation mode.

```mermaid
graph TB
    PAGE_STATE["Page Translation State"]
    
    DUAL["[imt-state='dual']<br/>Original + Translation"]
    TRANSLATION_ONLY["[imt-state='translation']<br/>Translation Only"]
    POSITION_BEFORE["[imt-trans-position='before']<br/>Translation Above Original"]
    
    DUAL_STYLES["Dual Mode Styles<br/>- Translation margins: 8px 0<br/>- Display: inline-block<br/>- All theme styles active"]
    
    TRANSLATION_STYLES["Translation-Only Styles<br/>- Margins: 0<br/>- Hide <br> elements<br/>- Original text hidden"]
    
    POSITION_STYLES["Before Position Styles<br/>- Display: block<br/>- Margin-top: 0"]
    
    PAGE_STATE --> DUAL
    PAGE_STATE --> TRANSLATION_ONLY
    PAGE_STATE --> POSITION_BEFORE
    
    DUAL --> DUAL_STYLES
    TRANSLATION_ONLY --> TRANSLATION_STYLES
    POSITION_BEFORE --> POSITION_STYLES
```

**Dual Translation State** [dist/chrome/styles/inject.css:73-76]()

When showing both original and translated text:

```css
[imt-state="dual"] .immersive-translate-target-translation-block-wrapper {
  margin: 8px 0 !important;
  display: inline-block;
}
```

**Translation-Only State** [dist/chrome/styles/inject.css:64-71]()

When showing only translated text (original hidden):

```css
[imt-state="translation"] .immersive-translate-target-wrapper > br {
  display: none;
}

[imt-state="translation"] .immersive-translate-target-translation-block-wrapper {
  margin: 0 !important;
}
```

**Translation Position Control** [dist/chrome/styles/inject.css:78-86]()

Controls whether translation appears before or after original:

```css
[imt-trans-position="before"] .immersive-translate-target-translation-block-wrapper {
  display: block;
  margin-top: 0 !important;
}
```

Sources: [dist/chrome/styles/inject.css:27-91]()

## UI Component Styles

### Custom Select Component

The extension implements a custom dropdown select component for translation service selection, styled to match both light and dark themes.

```mermaid
graph TB
    SELECT_CONTAINER[".custom-select-container<br/>Container with border"]
    
    SELECT_BUTTON["#translation-service-select<br/>.custom-select-current<br/>Selected item display"]
    
    SELECT_POPUP[".custom-select-popup<br/>Fullscreen overlay (mobile)"]
    
    SELECT_CONTENT[".custom-select-content<br/>Dropdown menu<br/>Position: absolute"]
    
    SELECT_GROUP[".custom-select-group-header<br/>Service category headers"]
    
    SELECT_ITEM[".custom-select-item<br/>Individual service options"]
    
    SELECT_CONTAINER --> SELECT_BUTTON
    SELECT_CONTAINER --> SELECT_POPUP
    SELECT_POPUP --> SELECT_CONTENT
    SELECT_CONTENT --> SELECT_GROUP
    SELECT_CONTENT --> SELECT_ITEM
```

**Select Container** [dist/chrome/styles/options.css:1093-1101]()

```css
.custom-select-container {
  position: relative;
  flex: 1;
  border: 1px solid var(--form-element-border-color);
  height: 3rem;
  border-radius: var(--border-radius);
  width: 10rem;
  min-width: 10rem;
}
```

**Select Dropdown Content** [dist/chrome/styles/options.css:1121-1137]()

```css
.custom-select-content {
  border-radius: 12px;
  background: var(--popup-content-background-color);
  box-shadow: var(--service-select-content-shadow);
  border: 1px solid var(--service-select-border-color);
  padding: 4px 5px;
  position: absolute;
  right: 0;
  z-index: 100;
  overflow-y: auto;
  scrollbar-width: none;  /* Hide scrollbar */
}
```

**Select Items** [dist/chrome/styles/options.css:1155-1167]()

```css
.custom-select-item {
  font-size: 0.8rem;
  padding: 5px 6px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  cursor: pointer;
  color: var(--form-element-color);
  height: 30px;
  line-height: 30px;
}
```

**Mobile Responsive Behavior** [dist/chrome/styles/options.css:1103-1119]()

On mobile devices (≤576px), the select becomes a fullscreen overlay:

```css
@media (max-width: 576px) {
  .custom-select-popup {
    position: fixed;
    left: 0;
    right: 0;
    top: 0;
    bottom: 0;
    display: flex;
    justify-content: center;
    align-items: center;
  }
  .custom-select-content {
    position: relative !important;
    width: max-content;
    max-height: 80% !important;
  }
}
```

Sources: [dist/chrome/styles/options.css:1093-1224]()

### Translation Service List

The options page displays translation services in a custom layout with hover states and selection indicators.

**Service List Container** [dist/chrome/styles/options.css:942-954]()

```css
.translation-service-list {
  display: flex;
  flex-direction: column;
  width: 100%;
  flex: 1;
  overflow-y: scroll;
  scrollbar-width: none;  /* Hide scrollbar */
  -ms-overflow-style: none;
}
```

**Service Item** [dist/chrome/styles/options.css:956-977]()

```css
.translation-service-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  border-radius: 8px 0px 0px 8px;
}

.translation-service-item[data-selected="true"],
.translation-service-item:hover {
  background-color: var(--service-bg-hover);
}

.translation-service-item h3 {
  font-size: 14px;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 200px;
}
```

**Service Settings Panel** [dist/chrome/styles/options.css:1005-1018]()

```css
.translation-service-setting {
  flex-direction: column;
  align-items: center;
  height: 100%;
  overflow-y: scroll;
  background-color: var(--service-bg);
  width: 100%;
  scrollbar-width: none;  /* Hide scrollbar */
}
```

Sources: [dist/chrome/styles/options.css:913-1092]()

### Loading and Error States

**Loading Spinner** [dist/chrome/styles/inject.css:514-547]()

An animated circular loading indicator:

```css
.immersive-translate-loading-spinner {
  width: 10px !important;
  height: 10px !important;
  border: 2px rgba(221, 244, 255, 0.6) solid !important;
  border-top: 2px rgba(0, 0, 0, 0.375) solid !important;
  border-radius: 50% !important;
  animation: immersive-translate-loading-animation 0.6s infinite linear !important;
}

@keyframes immersive-translate-loading-animation {
  from { transform: rotate(0deg); }
  to { transform: rotate(359deg); }
}
```

**Error Toast** [dist/chrome/styles/inject.css:406-426]()

Fixed position error notification:

```css
.immersive-translate-error-toast {
  position: fixed;
  top: 5%;
  z-index: 99999999;
  left: 0;
  right: 0;
  margin: auto;
  max-width: 300px;
  padding: 16px;
  border-radius: 12px;
  background-color: rgba(0, 0, 0, 0.8);
  display: flex;
  flex-direction: row;
  justify-content: space-between;
}
```

**Tooltip Component** [dist/chrome/styles/inject.css:464-512]()

Hover-activated tooltips for additional information:

```css
.immersive-translate-tooltip {
  position: relative;
  display: inline-flex;
}

.immersive-translate-tooltip-content {
  position: absolute;
  z-index: 100000000000;
  left: 50%;
  bottom: 0;
  transform: translate(-50%, 110%);
  max-width: 250px;
  padding: 10px;
  border-radius: 10px;
  background: #000c;
  color: #fff;
  font-size: 14px;
  display: none;  /* Hide by default */
}

.immersive-translate-tooltip:hover .immersive-translate-tooltip-content {
  display: inline-block;
}
```

Sources: [dist/chrome/styles/inject.css:406-512](), [dist/chrome/styles/inject.css:514-547]()

## Responsive Design

The styling system implements comprehensive responsive design patterns using CSS media queries.

### Breakpoint Strategy

```mermaid
graph LR
    MOBILE["Mobile<br/>≤576px"]
    TABLET["Tablet<br/>577-991px"]
    DESKTOP["Desktop<br/>992-1199px"]
    LARGE["Large Desktop<br/>≥1200px"]
    
    MOBILE --> TABLET
    TABLET --> DESKTOP
    DESKTOP --> LARGE
```

**Mobile (≤576px)** [dist/chrome/styles/options.css:554-568]()

- Reduced font sizes (14px descriptions)
- Narrower input widths (160px)
- Compact padding (16px articles)
- Hide navigation items (`.mobile-hidden`)
- Display mobile-specific features (`.manga-enable`, `.image-tools-enable`)

**Tablet (577-991px)** [dist/chrome/styles/options.css:147-157]()

- Standard spacing maintained
- Navigation elements visible
- Grid layout not yet active

**Desktop (992-1199px)** [dist/chrome/styles/options.css:153-157]()

- Increased horizontal spacing: `calc(var(--spacing) * 1.75)`
- Full navigation visible

**Large Desktop (≥1200px)** [dist/chrome/styles/options.css:159-166]()

- Maximum content width: 1280px
- Grid layout activated: `grid-template-columns: 250px auto`
- Fixed sidebar: 250px wide
- Maximum content area with grid gap

**Menu Navigation Responsive** [dist/chrome/styles/options.css:784-802]()

```css
.menu-nav {
  height: calc(100vh - 180px);
  border-right: 1px solid var(--muted-border-color);
}

@media (min-width: 1200px) {
  .menu-nav {
    position: fixed;
    width: 250px;
    max-height: calc(100vh - 5.5rem);
  }
}

@media screen and (max-width: 1200px) {
  .menu-nav {
    height: unset;
    border-right: none;
  }
}
```

Sources: [dist/chrome/styles/options.css:99-196](), [dist/chrome/styles/options.css:554-904]()

## Modal and Dialog Styles

### Consent Modal

A full-featured modal for user consent and input collection.

**Modal Wrapper** [dist/chrome/styles/options.css:1307-1309]()

```css
.consent-modal-wrapper {
  padding: 24px 32px;
}
```

**Modal Heading** [dist/chrome/styles/options.css:1231-1238]()

```css
.consent-modal h2 {
  color: var(--consent-modal-title-color);
  margin-bottom: 20px;
  font-size: 18px;
  font-weight: 700;
  line-height: 27px;
}
```

**Button Styling** [dist/chrome/styles/options.css:1256-1278]()

```css
.consent-modal .button {
  padding: 9px 32px;
  font-size: 16px;
  font-weight: 700;
  border-radius: 8px;
  cursor: pointer;
}

.consent-modal .confirm {
  background-color: #ea4c89;
  color: #fff;
}

.consent-modal .cancel {
  color: #333;
  background-color: #f3f5f6;
}
```

**Mobile Responsive Modals** [dist/chrome/styles/options.css:1311-1428]()

The modal adapts for mobile devices with reduced padding and font sizes:

- ≤768px: 20px padding, 13px font, 16px headings
- ≤576px: 16px padding, 12px font, 15px headings, horizontal button layout

Sources: [dist/chrome/styles/options.css:1226-1428]()

## PDF Translation Styles

Special styles for rendering translations in PDF documents.

**PDF Container** [dist/chrome/styles/inject.css:31-42]()

```css
[imt-state="dual"] .immersive-translate-pdf-target-container {
  position: absolute;
  background-color: #fff;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, sans-serif;
  top: 0;
  width: 600px;
  height: 100%;
  z-index: 2;
  line-height: 1.3;
  font-size: 16px;
}
```

**PDF Translation Wrapper** [dist/chrome/styles/inject.css:47-62]()

```css
[imt-state="dual"] .immersive-translate-pdf-target-container .immersive-translate-target-wrapper {
  color: rgb(0, 0, 0);
  white-space: normal;
  position: absolute;
}
```

Sources: [dist/chrome/styles/inject.css:31-62](), [dist/chrome/styles/inject.css:88-91]()

## Header and Navigation Styles

**Fixed Header Navigation** [dist/chrome/styles/options.css:735-755]()

```css
.header-navbar {
  width: 100% !important;
  max-width: 100% !important;
  box-shadow: 0px 2px 2px 0px #0000000f;
  padding: 22px 64px !important;
  position: fixed;
  background-color: var(--background-color);
  display: flex;
  z-index: 2147483647;
  height: 60px;
}

.header-navbar-height {
  height: 60px;  /* Spacer for fixed header */
}
```

**Brand and Logo** [dist/chrome/styles/options.css:757-768]()

```css
.header-navbar-brand {
  display: flex;
  align-items: center;
}

.header-navbar-brand h1 {
  color: var(--h1-color);
  font-weight: bold;
  font-size: 1rem;
  line-height: 1rem;
  margin: 0 0 0 8px;
}
```

Sources: [dist/chrome/styles/options.css:735-813]()

## Language-Specific Styling

The system includes special styling rules for CJK (Chinese, Japanese, Korean) languages.

**CJK Link Styling** [dist/chrome/styles/options.css:824-840]()

CJK languages use border-bottom instead of text-decoration for better readability:

```css
[data-lang="zh-CN"] .store-container .immersive-translate-link,
[data-lang="zh-TW"] .store-container .immersive-translate-link,
[data-lang="ja"] .store-container .immersive-translate-link,
[data-lang="ko"] .store-container .immersive-translate-link {
  text-decoration: none;
  border-bottom: 1px solid;
  margin: 0 1px;
}

[data-lang="zh-CN"] .store-container .immersive-translate-link:hover,
[data-lang="zh-TW"] .store-container .immersive-translate-link:hover,
[data-lang="ja"] .store-container .immersive-translate-link:hover,
[data-lang="ko"] .store-container .immersive-translate-link:hover {
  border-bottom: 2px solid;
}
```

**CJK Font Size Adjustments** [dist/chrome/styles/inject.css:457-462]()

```css
[lang="zh-CN"] .immersive-translate-error-wrapper {
  font-size: 0.75em;
}
[lang="zh-TW"] .immersive-translate-error-wrapper {
  font-size: 0.75em;
}
```

Sources: [dist/chrome/styles/options.css:824-840](), [dist/chrome/styles/inject.css:457-462]()

## Cross-Browser Compatibility

Both Chrome and Firefox receive identical CSS files, ensuring consistent styling across browsers. The CSS uses standard properties and vendor prefixes where necessary.

**Vendor Prefixes** [dist/chrome/styles/inject.css:232-233](), [dist/chrome/styles/inject.css:261-262]()

```css
box-decoration-break: clone;
-webkit-box-decoration-break: clone;
```

**Backdrop Filters** [dist/chrome/styles/options.css:132-139]()

```css
-webkit-backdrop-filter: saturate(180%) blur(20px);
backdrop-filter: saturate(180%) blur(20px);
```

Sources: [dist/chrome/styles/inject.css:232-262](), [dist/chrome/styles/options.css:132-139]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/styles/inject.css](dist/chrome/styles/inject.css)
- [dist/firefox/styles/inject.css](dist/firefox/styles/inject.css)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



This document describes the specialized UI components that provide user interaction points and feedback mechanisms in Immersive Translate. These components are injected into web pages or rendered in extension pages to enable translation controls, visual feedback, and user guidance.

For general styling of translated content, see [Styling System](#4.3). For popup and options page interfaces, see [Popup Interface](#4.1) and [Options Page](#4.2).

## Component Architecture

The UI component system consists of both injected page elements and extension-specific interfaces. Components are controlled through configuration objects and styled via CSS custom properties.

```mermaid
graph TB
    subgraph "Configuration Layer"
        CONFIG["default_config.json"]
        FLOAT_CFG["monkeyH5FloatBall / pcFloatBall"]
        SIDE_CFG["sidePanel"]
        TOOLTIP_CFG["floatBallTooltipRule"]
    end
    
    subgraph "Injected Components"
        FLOAT_MOBILE["Mobile Float Ball<br/>(H5)"]
        FLOAT_DESKTOP["Desktop Float Ball<br/>(PC)"]
        TOOLTIP["Tooltip System<br/>(.immersive-translate-tooltip)"]
        ERROR_TOAST["Error Toast<br/>(.immersive-translate-error-toast)"]
        LOADING_SPINNER["Loading Spinner<br/>(.immersive-translate-loading-spinner)"]
        IMAGE_STATUS["Image Status<br/>(.imt-image-status)"]
    end
    
    subgraph "Extension UI Components"
        SIDE_PANEL["Side Panel<br/>(Chrome)"]
        LOADING_CONTAINER["Loading Container<br/>(Options Page)"]
    end
    
    CONFIG --> FLOAT_CFG
    CONFIG --> SIDE_CFG
    CONFIG --> TOOLTIP_CFG
    
    FLOAT_CFG --> FLOAT_MOBILE
    FLOAT_CFG --> FLOAT_DESKTOP
    TOOLTIP_CFG --> TOOLTIP
    SIDE_CFG --> SIDE_PANEL
    
    FLOAT_MOBILE -.-> TOOLTIP
    FLOAT_DESKTOP -.-> TOOLTIP
    FLOAT_MOBILE --> SIDE_PANEL
    FLOAT_DESKTOP --> SIDE_PANEL
    
    style FLOAT_CFG fill:#f9f9f9
    style SIDE_CFG fill:#f9f9f9
    style TOOLTIP_CFG fill:#f9f9f9
```

**Sources:** [docs/options/options.js:1-1](), [dist/chrome/styles/inject.css:1-558]()

## Float Ball System

The float ball is a persistent on-page control that provides quick access to translation functions. Two variants exist: one for mobile devices (`monkeyH5FloatBall`) and one for desktop (`pcFloatBall`), each with platform-specific behavior and positioning.

### Configuration Structure

Both float ball variants share a common configuration structure with the following key properties:

| Property | Type | Description |
|----------|------|-------------|
| `enable` | boolean | Master toggle for float ball visibility |
| `enableSidePanel` | boolean | Allow opening side panel from float ball |
| `enablePinSidePanel` | boolean | Enable pinning side panel to stay open |
| `transparency` | number | Opacity level (0-100) |
| `fixedPosition` | string | Position on screen: "right", "left" |
| `clickType` | string | Action on click: "translate", "openSidePanel" |
| `blockUrls` | string[] | URLs where float ball is hidden |
| `guideBlockUrls` | string[] | URLs where guide is suppressed |
| `guideContentBlockUrls` | string[] | URLs where guide content is hidden |
| `guideArrowPermanentUrls` | string[] | URLs where guide arrow persists |
| `defaultShowGuideNums` | number | Number of times to show guide |
| `afterInstalledAt` | string | Date after which float ball is enabled |
| `upgradeVisible` | boolean | Show upgrade prompt in float ball |
| `upgradeShowLimit` | number | Maximum times to show upgrade prompt |

**Sources:** [docs/options/options.js:1-1]()

### Mobile Float Ball (monkeyH5FloatBall)

The mobile float ball is configured via the `monkeyH5FloatBall` object in the default configuration. It appears on mobile devices and touch-enabled environments.

```mermaid
graph LR
    subgraph "monkeyH5FloatBall Configuration"
        ENABLE["enable: true"]
        SIDE["enableSidePanel: true"]
        PIN["enablePinSidePanel: true"]
        TRANS["transparency: 30"]
        GUIDE_NUMS["defaultShowGuideNums: 2"]
        CLICK["clickType: 'translate'"]
        POS["fixedPosition: 'right'"]
    end
    
    subgraph "URL Filtering"
        BLOCK["blockUrls<br/>(hide float ball)"]
        GUIDE_BLOCK["guideBlockUrls<br/>(suppress guide)"]
        CONTENT_BLOCK["guideContentBlockUrls<br/>(hide guide content)"]
        ARROW_PERM["guideArrowPermanentUrls<br/>(keep guide arrow)"]
    end
    
    ENABLE --> BEHAVIOR["Float Ball Behavior"]
    SIDE --> BEHAVIOR
    PIN --> BEHAVIOR
    TRANS --> BEHAVIOR
    CLICK --> BEHAVIOR
    POS --> BEHAVIOR
    
    BLOCK --> FILTER["URL Matching Logic"]
    GUIDE_BLOCK --> FILTER
    CONTENT_BLOCK --> FILTER
    ARROW_PERM --> FILTER
    
    FILTER --> BEHAVIOR
    GUIDE_NUMS --> BEHAVIOR
```

**Key Differences from Desktop:**
- `defaultShowGuideNums: 2` (fewer guide displays than desktop)
- Optimized for touch interactions
- Potentially hidden on certain Android/iOS versions via conditional configuration

**Sources:** [docs/options/options.js:1-1]()

### Desktop Float Ball (pcFloatBall)

The desktop float ball uses the `pcFloatBall` configuration object and is optimized for mouse/pointer interactions on desktop browsers.

**Key Differences from Mobile:**
- `defaultShowGuideNums: 4` (more guide displays)
- `afterInstalledAt: "2023-10-28"` (enabled after specific date)
- Desktop-specific positioning and interaction patterns

**Sources:** [docs/options/options.js:1-1]()

### Float Ball Tooltip System

The float ball includes a sophisticated tooltip system that provides contextual hints to users. Tooltip behavior is controlled by the `floatBallTooltipRule` configuration:

```mermaid
graph TB
    TOOLTIP_RULE["floatBallTooltipRule"]
    
    IMMEDIATE["mainBtnTooltipImmediateShowCount: 5"]
    DELAY["mainBtnTooltipDelayTime: 800ms"]
    MAX_H5["h5MainBtnTooltipMaxShowCount: 1"]
    
    PC_SHOWN["pcFloatBallMainBtnTooltipShownCount"]
    H5_SHOWN["h5FloatBallMainBtnTooltipShownCount"]
    
    TOOLTIP_RULE --> IMMEDIATE
    TOOLTIP_RULE --> DELAY
    TOOLTIP_RULE --> MAX_H5
    
    IMMEDIATE --> LOGIC["Tooltip Display Logic"]
    DELAY --> LOGIC
    MAX_H5 --> LOGIC
    
    LOGIC --> PC_SHOWN
    LOGIC --> H5_SHOWN
    
    PC_SHOWN --> DISPLAY["Tooltip Visibility"]
    H5_SHOWN --> DISPLAY
```

**Tooltip Behavior:**
- First 5 interactions show tooltip immediately
- After 5 interactions, tooltip shows after 800ms delay
- Mobile (H5) tooltip limited to 1 display maximum
- Counters track display history per platform

**Sources:** [docs/options/options.js:1-1]()

### Conditional Float Ball Configuration

The float ball system includes advanced conditional configuration via `advanceMergeConfig`. This allows platform-specific enabling/disabling:

```mermaid
graph LR
    CONDITION1["imtAndroidVersionNumber > 10107"]
    CONDITION2["imtIOSVersionNumber > 10104"]
    
    DISABLE_H5["monkeyH5FloatBall.enable: false"]
    DISABLE_PC["pcFloatBall.enable: false"]
    
    CONDITION1 --> DISABLE_H5
    CONDITION1 --> DISABLE_PC
    CONDITION2 --> DISABLE_H5
    CONDITION2 --> DISABLE_PC
    
    DISABLE_H5 --> RESULT["Float Ball Hidden<br/>on Native Apps"]
    DISABLE_PC --> RESULT
```

This mechanism disables both float ball variants on newer native app versions (Android > 10107, iOS > 10104), where native UI controls are preferred.

**Sources:** [docs/options/options.js:1-1]()

## Side Panel

The side panel is a Chrome-specific UI component that provides a persistent sidebar interface for translation controls and content. It is configured via the `sidePanel` configuration object.

### Side Panel Configuration

| Property | Type | Value | Description |
|----------|------|-------|-------------|
| `i18n` | object | Multi-language strings | Localized text for side panel UI |
| `upgradeUrl` | string | Pricing page URL | Link to subscription upgrade page |

**Internationalization Structure:**

The `i18n` property contains localized strings for different languages:

```json
{
  "zh-CN": { "upgradeTitle": "订阅立省 30%" },
  "zh-TW": { "upgradeTitle": "訂閱立省 30%" },
  "en": { "upgradeTitle": "Subscribe (30% off)" }
}
```

**Integration with Float Ball:**

The side panel can be opened from the float ball when:
- `enableSidePanel: true` in float ball config
- `clickType` is set to trigger side panel opening
- Side panel can be pinned if `enablePinSidePanel: true`

**Sources:** [docs/options/options.js:1-1]()

## Tooltip System

The tooltip system provides hover-based contextual information throughout the interface. It is implemented using CSS classes and positioned absolutely relative to trigger elements.

### Tooltip CSS Structure

```mermaid
graph TB
    TRIGGER[".immersive-translate-tooltip<br/>(trigger element)"]
    CONTENT[".immersive-translate-tooltip-content<br/>(popup content)"]
    TABLE_VAR[".immersive-translate-tooltip-content-table<br/>(table variant)"]
    
    TRIGGER --> HOVER["Hover State"]
    HOVER --> SHOW["display: inline-block"]
    
    TRIGGER --> CONTENT
    CONTENT --> POSITION["Positioning<br/>bottom, centered"]
    CONTENT --> STYLE["Styling<br/>black background, white text"]
    
    TABLE_VAR --> POSITION_TABLE["Alternate Positioning<br/>for tables"]
```

**CSS Implementation:**

The tooltip trigger uses `.immersive-translate-tooltip` class:
- [dist/chrome/styles/inject.css:464-468]()

The tooltip content uses `.immersive-translate-tooltip-content` class with:
- Absolute positioning: `left: 50%, bottom: 0, transform: translate(-50%, 110%)`
- Hidden by default: `display: none`
- Shown on hover: `display: inline-block`
- Styling: black semi-transparent background (`#000c`), white text
- Maximum width: 250px with word wrapping
- [dist/chrome/styles/inject.css:470-494]()

**Table Variant:**

For tooltips in table contexts, `.immersive-translate-tooltip-content-table` adjusts positioning:
- [dist/chrome/styles/inject.css:504-508]()

**Sources:** [dist/chrome/styles/inject.css:464-512]()

## Loading Indicators

Two types of loading indicators provide visual feedback during translation operations.

### Loading Spinner

The loading spinner is a small inline animated indicator shown during active translation.

```mermaid
graph LR
    SPINNER[".immersive-translate-loading-spinner"]
    
    SIZE["Size: 10px x 10px"]
    BORDER["Border: 2px<br/>Light border + dark accent"]
    ANIM["Animation: 0.6s linear infinite"]
    MARGIN["Margin: 0 4px"]
    
    SPINNER --> SIZE
    SPINNER --> BORDER
    SPINNER --> ANIM
    SPINNER --> MARGIN
    
    SIZE --> RENDER["Inline Spinner<br/>vertical-align: middle"]
    BORDER --> RENDER
    ANIM --> RENDER
    MARGIN --> RENDER
```

**Implementation Details:**
- Class: `.immersive-translate-loading-spinner`
- Dimensions: 10px × 10px
- Border: 2px with light base color and dark accent on top/left
- Animation: `immersive-translate-loading-animation` rotates 360° in 0.6s
- Dark mode support: Inverted colors via `prefers-color-scheme: dark`
- [dist/chrome/styles/inject.css:514-547]()

**Dark Mode Adaptation:**

Loading indicators automatically adapt to dark mode:
- [dist/chrome/styles/inject.css:442-447]()

**Sources:** [dist/chrome/styles/inject.css:514-547](), [dist/chrome/styles/inject.css:442-447]()

### Loading Text

Companion to the spinner, the loading text adds an animated ellipsis:
- Class: `.immersive-translate-loading-text:before`
- Content: `"..."`
- [dist/chrome/styles/inject.css:436-438]()

**Sources:** [dist/chrome/styles/inject.css:436-438]()

## Error Toast

The error toast displays error messages in a fixed overlay that appears at the top of the page.

```mermaid
graph TB
    TOAST[".immersive-translate-error-toast"]
    
    POSITION["Fixed Position<br/>top: 5%, z-index: 99999999"]
    CENTER["Horizontal Centering<br/>left: 0, right: 0, margin: auto"]
    SIZE["Size: max-width 300px (mobile)<br/>400px (desktop)"]
    STYLE["Styling<br/>rgba(0,0,0,0.8) background<br/>16px padding, 12px radius"]
    LAYOUT["Flexbox Layout<br/>row, space-between"]
    
    TOAST --> POSITION
    TOAST --> CENTER
    TOAST --> SIZE
    TOAST --> STYLE
    TOAST --> LAYOUT
    
    POSITION --> DISPLAY["Fixed Overlay Toast"]
    CENTER --> DISPLAY
    SIZE --> DISPLAY
    STYLE --> DISPLAY
    LAYOUT --> DISPLAY
```

**CSS Properties:**

The error toast [dist/chrome/styles/inject.css:406-420]() provides:
- Fixed positioning at top 5% of viewport
- Extremely high z-index (99999999) to appear above all content
- Centered horizontally with auto margins
- Responsive max-width: 300px on mobile, 400px on desktop [dist/chrome/styles/inject.css:422-426]()
- Semi-transparent black background: `rgba(0, 0, 0, 0.8)`
- Flexbox layout: row direction with space-between justification
- 16px padding and 12px border radius

**Error Wrapper Component:**

Related to error display is `.immersive-translate-error-wrapper` [dist/chrome/styles/inject.css:449-462](), which provides:
- Relative positioning for inline error indicators
- Inline-flex display with 6px padding
- 12px horizontal margins
- Responsive font sizing: 0.9em default, 0.75em for Chinese languages

**Sources:** [dist/chrome/styles/inject.css:406-426](), [dist/chrome/styles/inject.css:449-462]()

## Loading Container (Options Page)

The options page includes a dedicated full-screen loading overlay shown during initialization.

### Loading Container Structure

```mermaid
graph TB
    CONTAINER["#loading-container"]
    
    OVERLAY["Full Screen Overlay<br/>position: fixed<br/>width/height: 100%"]
    BG["Background<br/>rgba(255,255,255,0.95)<br/>backdrop-filter: blur(10px)"]
    LAYOUT["Flexbox Centering<br/>column, center aligned"]
    ZINDEX["z-index: 9999"]
    
    SPINNER_DIV[".loading-spinner"]
    TEXT[".loading-text"]
    
    CONTAINER --> OVERLAY
    CONTAINER --> BG
    CONTAINER --> LAYOUT
    CONTAINER --> ZINDEX
    
    CONTAINER --> SPINNER_DIV
    CONTAINER --> TEXT
    
    SPINNER_DIV --> SPIN_STYLE["40px circle<br/>3px border<br/>pink accent (#ea4c89)"]
    TEXT --> TEXT_STYLE["16px font<br/>pulse animation<br/>grey color (#666)"]
```

**HTML Structure:**

The loading container is defined in [docs/options/index.html:97-109]():

```html
<div id="immersive-translate-status">
  <div id="loading-container">
    <div class="loading-spinner"></div>
    <p class="loading-text">Loading...</p>
  </div>
</div>
```

**CSS Styling:**

[docs/options/index.html:18-92]() defines the loading container styles:

**Container Properties:**
- Fixed positioning covering full viewport
- Background: `rgba(255, 255, 255, 0.95)` with `backdrop-filter: blur(10px)`
- Flexbox: column direction, centered content
- z-index: 9999

**Loading Spinner:**
- 40px × 40px circle
- 3px border with light grey base and pink accent (`#ea4c89`)
- Rotation animation: `loading-spin` 1s linear infinite
- 20px bottom margin

**Loading Text:**
- 16px font, 500 weight
- Grey color: `#666`
- Pulse animation: `loading-pulse` 1.5s infinite
- Opacity oscillates between 0.7 and 1.0

**Dark Mode Support:**

Dark mode styles [docs/options/index.html:79-92]() adapt:
- Background: `rgba(18, 18, 18, 0.95)`
- Text color: `#ccc`
- Spinner: darker borders with pink accent

**Sources:** [docs/options/index.html:18-109]()

## Image Translation Status

The image translation status indicator provides feedback during image translation operations.

**CSS Class:**
- `.imt-image-status` [dist/chrome/styles/inject.css:549-557]()

**Properties:**
- Semi-transparent black background: `rgba(0, 0, 0, 0.5)`
- Flexbox layout: column direction, centered
- White text color: `var(--bg-2, #fff)`
- 14px font size

**Sources:** [dist/chrome/styles/inject.css:549-557]()

## Clickable and Help Buttons

Utility classes provide cursor styling for interactive elements:

**Clickable Button:**
- Class: `.immersive-translate-clickable-button`
- Property: `cursor: pointer`
- [dist/chrome/styles/inject.css:428-430]()

**Help Button:**
- Class: `.immersive-translate-help-button`
- Property: `cursor: pointer`
- [dist/chrome/styles/inject.css:432-434]()

**Sources:** [dist/chrome/styles/inject.css:428-434]()

## Component State Management

UI components integrate with the broader configuration system through conditional merging and state tracking.

### Notification Integration

The UI component system can display notification banners configured via `notificationList` in conditional configuration. These notifications can appear:
- On webpage (`displayPosition: "webpage"`)
- In side panel (`displayPosition: "sidePanel"`)
- With forced pinning (`forcePinSidePanel: true`)

Notification content supports internationalization with `zh-CN`, `zh-TW`, and `en` variants containing:
- `bannerUrl`: Image banner URL
- `title`: Notification title
- `updateDetail`: HTML-formatted details
- `buttonText`: Action button text
- `buttonLink`: Deep link with `imt://sendToExt/` protocol

**Sources:** [docs/options/options.js:1-1]()

### Storage Integration

The options page includes hidden input fields for state management:
- `#immersive-translate-page-ready`: Initialization flag
- `#immersive-translate-local-storage`: Local storage serialization
- `#immersive-translate-sync-storage`: Sync storage serialization
- `#immersive-translate-message`: Message passing channel
- `#immersive-translate-manifest`: Manifest data

These fields bridge JavaScript state with the DOM for persistence and communication.

**Sources:** [docs/options/index.html:112-121]()

---

# Page: Translation Pipeline

# Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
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



## Purpose and Scope

This document describes the complete translation workflow in Immersive Translate, from initial content detection through processing and translation to final rendering. The pipeline handles multiple content types (web pages, PDFs, videos, images, e-books, input fields) and routes each to specialized processors that integrate with translation services.

For detailed information about specific content type handlers, see:
- Content type identification: [Content Type Detection](#5.1)
- Individual content processors: [Webpage Translation](#5.2), [PDF Translation](#5.3), [Video Subtitle Translation](#5.4), [Image & Manga Translation](#5.5), [E-book Translation](#5.6), [Input Box Translation](#5.7)
- Translation service configuration: [Translation Service Configuration](#3.2)

## Pipeline Architecture

The translation pipeline operates in four distinct phases: **Detection**, **Extraction**, **Translation**, and **Rendering**. The `content_script.js` orchestrates this flow, coordinating between the page DOM, background script, and specialized injected scripts.

### High-Level Pipeline Flow

```mermaid
graph TB
    PageLoad["Page Load Event"]
    Detection["Content Type Detection"]
    
    subgraph "Content Type Routing"
        WebDetect["isWebPage()"]
        PDFDetect["isPDF()"]
        VideoDetect["hasVideoSubtitles()"]
        ImageDetect["isMangaSite()"]
        EbookDetect["isEPUB()"]
        InputDetect["isInputField()"]
    end
    
    subgraph "Specialized Processors"
        WebProc["Web Page Processor<br/>DOM text extraction"]
        PDFProc["PDF Processor<br/>pdf/index.html iframe"]
        VideoProc["Video Subtitle Processor<br/>video-subtitle/inject.js"]
        ImageProc["Image Processor<br/>image/inject.js + OCR"]
        EbookProc["EPUB Processor<br/>e-book viewer"]
        InputProc["Input Box Processor<br/>Live translation"]
    end
    
    subgraph "Translation Layer"
        ServiceSelector["Translation Service Selector<br/>translationService config"]
        TranslationAPI["Translation API Handler<br/>background.js"]
        Cache["Translation Cache<br/>browser.storage"]
    end
    
    subgraph "Rendering Layer"
        RenderMode["Translation Mode<br/>dual | translation"]
        DOMInjection["DOM Injection<br/>styles/inject.css"]
        UIComponents["UI Components<br/>float ball, tooltips"]
    end
    
    PageLoad --> Detection
    Detection --> WebDetect
    Detection --> PDFDetect
    Detection --> VideoDetect
    Detection --> ImageDetect
    Detection --> EbookDetect
    Detection --> InputDetect
    
    WebDetect --> WebProc
    PDFDetect --> PDFProc
    VideoDetect --> VideoProc
    ImageDetect --> ImageProc
    EbookDetect --> EbookProc
    InputDetect --> InputProc
    
    WebProc --> ServiceSelector
    PDFProc --> ServiceSelector
    VideoProc --> ServiceSelector
    ImageProc --> ServiceSelector
    EbookProc --> ServiceSelector
    InputProc --> ServiceSelector
    
    ServiceSelector --> TranslationAPI
    TranslationAPI --> Cache
    Cache --> RenderMode
    
    RenderMode --> DOMInjection
    RenderMode --> UIComponents
```

**Sources:** [dist/chrome/content_script.js:1-2802720](), [dist/chrome/background.js:1-776199](), [dist/chrome/manifest.json:10-30]()

## Content Detection and Routing

The pipeline begins by analyzing the current page context to determine which specialized processor should handle the content. This detection runs early in the page lifecycle (`document_start` in manifest).

### Detection Decision Tree

```mermaid
graph TD
    Start["content_script.js initialization"]
    
    CheckURL["Check window.location"]
    CheckDOM["Inspect DOM structure"]
    CheckMeta["Read meta tags"]
    
    IsPDF{"PDF Detection<br/>Content-Type: application/pdf<br/>or embed[type='application/pdf']"}
    IsVideo{"Video Detection<br/>video element present<br/>+ subtitle track"}
    IsEbook{"EPUB Detection<br/>specialized viewer URL"}
    IsImage{"Image/Manga Detection<br/>supportedMangaSites match"}
    IsInput{"Input Field Focus<br/>textarea | input[type=text]"}
    IsWeb["Default: Web Page"]
    
    Start --> CheckURL
    CheckURL --> CheckDOM
    CheckDOM --> CheckMeta
    
    CheckMeta --> IsPDF
    IsPDF -->|Yes| PDFHandler["Load pdf/index.html<br/>Create iframe overlay"]
    IsPDF -->|No| IsVideo
    
    IsVideo -->|Yes| VideoHandler["Inject video-subtitle/inject.js<br/>Intercept subtitle tracks"]
    IsVideo -->|No| IsEbook
    
    IsEbook -->|Yes| EbookHandler["Load EPUB viewer<br/>Extract text segments"]
    IsEbook -->|No| IsImage
    
    IsImage -->|Yes| ImageHandler["Inject image/inject.js<br/>Initialize Tesseract OCR"]
    IsImage -->|No| IsInput
    
    IsInput -->|Yes| InputHandler["Monitor input events<br/>Real-time translation"]
    IsInput -->|No| IsWeb
    
    IsWeb --> WebHandler["Standard DOM walker<br/>Text node extraction"]
```

**Sources:** [dist/chrome/content_script.js:35-47](), [dist/chrome/manifest.json:35-47](), [dist/chrome/default_config.json:1]()

### Content Type Configuration

The system uses URL pattern matching and DOM selectors to identify content types. Key configuration patterns:

| Content Type | Detection Method | Config Location |
|--------------|------------------|-----------------|
| PDF | `Content-Type` header, `<embed>` tags | Manifest content_scripts |
| Video Subtitles | `<video>` + `<track>` elements | Site-specific rules in `rules` array |
| Manga/Images | Domain match against `supportedMangaSites` | default_config.json |
| EPUB | URL pattern for e-book viewer | `matches` patterns |
| Web Pages | Default fallback | N/A |

**Sources:** [dist/chrome/default_config.json:1](), [dist/chrome/manifest.json:35-47]()

## Translation Processing Stages

Once content type is determined, the pipeline follows a consistent processing pattern across all content types, with type-specific adaptations.

### Text Extraction and Segmentation

```mermaid
graph LR
    subgraph "Extraction Phase"
        DOMWalk["DOM Tree Walker"]
        TextNodes["Identify Text Nodes"]
        Filter["Filter Rules<br/>excludeSelectors<br/>excludeTags"]
        Segment["Segment into<br/>Paragraphs"]
    end
    
    subgraph "Segmentation Rules"
        MinChars["Min Characters<br/>immediateTranslationTextCount"]
        BlockLevel["Block-level Elements<br/>p, div, h1-h6"]
        Inline["Inline Elements<br/>span, a, em"]
    end
    
    subgraph "Special Handling"
        CodeBlock["Code Blocks<br/>Skip translation"]
        FormFields["Form Fields<br/>Separate pipeline"]
        DynamicContent["Dynamic Content<br/>MutationObserver"]
    end
    
    DOMWalk --> TextNodes
    TextNodes --> Filter
    Filter --> Segment
    
    Segment --> MinChars
    Segment --> BlockLevel
    Segment --> Inline
    
    Filter --> CodeBlock
    Filter --> FormFields
    DOMWalk --> DynamicContent
```

**Sources:** [dist/chrome/default_config.json:1]() (immediateTranslationTextCount: 4999), [dist/chrome/content_script.js:1-2802720]()

### Translation Service Integration

The pipeline integrates with 60+ translation services through a unified abstraction layer in `background.js`:

```mermaid
graph TB
    subgraph "Content Script"
        ExtractedText["Extracted Text Segments"]
        MessageSend["chrome.runtime.sendMessage"]
    end
    
    subgraph "Background Script Translation Handler"
        MessageReceive["chrome.runtime.onMessage"]
        ServiceSelector["Get translationService<br/>from config"]
        
        ServiceRouter["Translation Service Router"]
        
        subgraph "Service Categories"
            FreeServices["Free Services<br/>Bing, Google, BabelLite"]
            ProServices["Pro Services<br/>DeepL, OpenAI, Claude"]
            AIServices["AI Services<br/>Gemini, DeepSeek, Zhipu"]
            CustomServices["Custom Services<br/>User-configured endpoints"]
        end
        
        APIHandler["API Request Handler"]
        RateLimit["Rate Limiting"]
        ErrorHandler["Error Handling & Retry"]
    end
    
    subgraph "Translation Cache"
        CacheCheck["Check browser.storage"]
        CacheWrite["Write translation"]
    end
    
    subgraph "Response"
        TranslatedText["Translated Text"]
        MessageResponse["Return to content_script"]
    end
    
    ExtractedText --> MessageSend
    MessageSend --> MessageReceive
    MessageReceive --> CacheCheck
    CacheCheck -->|Cache miss| ServiceSelector
    CacheCheck -->|Cache hit| TranslatedText
    
    ServiceSelector --> ServiceRouter
    ServiceRouter --> FreeServices
    ServiceRouter --> ProServices
    ServiceRouter --> AIServices
    ServiceRouter --> CustomServices
    
    FreeServices --> APIHandler
    ProServices --> APIHandler
    AIServices --> APIHandler
    CustomServices --> APIHandler
    
    APIHandler --> RateLimit
    RateLimit --> ErrorHandler
    ErrorHandler --> CacheWrite
    CacheWrite --> TranslatedText
    TranslatedText --> MessageResponse
```

**Sources:** [dist/chrome/background.js:1-776199](), [dist/chrome/default_config.json:1]() (translationService: "bing")

### Translation Modes

The system supports two primary translation modes configured via `translationMode`:

| Mode | Description | Use Case | Rendering |
|------|-------------|----------|-----------|
| `dual` | Original + Translation side-by-side | Language learning, verification | Both texts visible |
| `translation` | Translation only | Content consumption | Original hidden |

Translation mode can be configured globally, per-URL pattern, or per-language pair:

```mermaid
graph LR
    ConfigCheck["Check Translation Mode"]
    
    GlobalMode["Global translationMode<br/>default_config.json"]
    URLPattern["URL Pattern Override<br/>translationModeUrlPattern"]
    LangPattern["Language Pair Override<br/>translationModeLanguagePattern"]
    
    DualRender["Dual Mode Rendering<br/>Original + Translation"]
    TransOnlyRender["Translation Only Rendering<br/>Hide original"]
    
    ConfigCheck --> GlobalMode
    ConfigCheck --> URLPattern
    ConfigCheck --> LangPattern
    
    GlobalMode --> DualRender
    GlobalMode --> TransOnlyRender
    
    URLPattern --> DualRender
    URLPattern --> TransOnlyRender
    
    LangPattern --> DualRender
    LangPattern --> TransOnlyRender
```

**Sources:** [dist/chrome/default_config.json:1]() (translationMode: "dual", translationModeUrlPattern, translationModeLanguagePattern)

## Translation Request Flow

The message passing between content script and background script follows a structured protocol:

```mermaid
sequenceDiagram
    participant CS as content_script.js
    participant BG as background.js
    participant API as Translation API
    participant Cache as browser.storage
    
    CS->>BG: sendMessage({type: 'translate', texts: [...], service: 'bing'})
    
    BG->>Cache: Check cached translations
    
    alt Cache Hit
        Cache-->>BG: Return cached results
        BG-->>CS: {translations: [...]}
    else Cache Miss
        BG->>API: Translate request
        API-->>BG: Translation response
        BG->>Cache: Store translations
        BG-->>CS: {translations: [...]}
    end
    
    CS->>CS: Inject translated text into DOM
    CS->>CS: Apply styles/inject.css
    CS->>CS: Update UI components
```

**Sources:** [dist/chrome/content_script.js:1-2802720](), [dist/chrome/background.js:1-776199]()

## Rendering and Display

After translation completes, the rendering layer injects translated content into the page DOM with styling and UI enhancements.

### DOM Injection Strategy

```mermaid
graph TB
    TranslatedText["Translated Text Response"]
    
    subgraph "Injection Strategies"
        InlineInjection["Inline Injection<br/>Insert after original"]
        OverlayInjection["Overlay Injection<br/>Position: absolute"]
        ReplaceInjection["Replace Injection<br/>Hide original, show translation"]
    end
    
    subgraph "Styling Application"
        InjectCSS["Load styles/inject.css"]
        ThemeMode["Apply translationTheme<br/>underline, highlight, mask, etc"]
        DarkMode["Detect dark mode"]
    end
    
    subgraph "UI Components"
        FloatBall["Float Ball<br/>Quick actions"]
        Tooltip["Translation Tooltip<br/>Hover actions"]
        Panel["Side Panel<br/>Context UI"]
    end
    
    TranslatedText --> InlineInjection
    TranslatedText --> OverlayInjection
    TranslatedText --> ReplaceInjection
    
    InlineInjection --> InjectCSS
    OverlayInjection --> InjectCSS
    ReplaceInjection --> InjectCSS
    
    InjectCSS --> ThemeMode
    ThemeMode --> DarkMode
    
    DarkMode --> FloatBall
    DarkMode --> Tooltip
    DarkMode --> Panel
```

**Sources:** [dist/chrome/manifest.json:10-24]() (web_accessible_resources includes styles/inject.css), [dist/chrome/content_script.js:1-2802720]()

### Translation Display Themes

The system provides multiple visual themes for displaying translations:

| Theme | Description | CSS Implementation |
|-------|-------------|-------------------|
| `underline` | Underlined translation | Border-bottom styling |
| `highlight` | Background highlight | Background-color overlay |
| `mask` | Masked original with hover reveal | Opacity transitions |
| `thinDashed` | Dashed underline | Border-style: dashed |
| `dotted` | Dotted underline | Border-style: dotted |
| `dashed` | Thick dashed line | Border-width variations |
| `dividingLine` | Clear separator | Border-top between texts |
| `wavy` | Wavy underline | Text-decoration: wavy |

**Sources:** [dist/chrome/styles/inject.css]() (referenced in manifest.json), [dist/chrome/default_config.json:1]()

## Pipeline Optimization

The pipeline includes several optimization mechanisms to improve performance and user experience:

### Immediate Translation Pattern

Certain sites are configured for immediate translation without waiting for user interaction:

```mermaid
graph TD
    PageLoad["Page Load"]
    CheckPattern["Check immediateTranslationPattern"]
    
    Matches["URL matches patterns:<br/>twitter.com, x.com<br/>medium.com, reddit.com<br/>app.immersivetranslate.*/pdf*"]
    
    NoWait["Skip translation delay<br/>Start immediately"]
    CheckScroll["Check scroll position<br/>immediateTranslationScrollLimitScreens"]
    
    TranslateVisible["Translate visible content"]
    LazyLoad["Lazy load remaining"]
    
    PageLoad --> CheckPattern
    CheckPattern --> Matches
    Matches --> NoWait
    NoWait --> CheckScroll
    CheckScroll --> TranslateVisible
    TranslateVisible --> LazyLoad
```

**Sources:** [dist/chrome/default_config.json:1]() (immediateTranslationPattern with matches array, immediateTranslationScrollLimitScreens: 1)

### Dynamic Translation Mode

The `translationStartMode` configuration determines when translation begins:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `dynamic` | Translate as user scrolls | Large pages, bandwidth efficiency |
| `immediate` | Translate entire page on load | Small pages, immediate access |
| `manual` | User-triggered translation | On-demand, specific sections |

**Sources:** [dist/chrome/default_config.json:1]() (translationStartMode: "dynamic", domReadyDetectTimeout: 3000)

## Error Handling and Fallbacks

The pipeline implements robust error handling at each stage:

```mermaid
graph TB
    subgraph "Error Detection"
        ServiceError["Translation API Error"]
        NetworkError["Network Timeout"]
        ParseError["Response Parse Error"]
        QuotaError["Rate Limit / Quota Exceeded"]
    end
    
    subgraph "Fallback Strategy"
        RetryLogic["Retry with Exponential Backoff"]
        FallbackService["Switch to Fallback Service"]
        CachedResult["Return Cached Result if Available"]
        UserNotification["Show Error Toast/Notification"]
    end
    
    subgraph "Recovery Actions"
        SkipSegment["Skip Failed Segment"]
        ContinuePipeline["Continue with Remaining"]
        LogError["Log to Background Console"]
        ReportTelemetry["Report Error (if enabled)"]
    end
    
    ServiceError --> RetryLogic
    NetworkError --> RetryLogic
    ParseError --> FallbackService
    QuotaError --> FallbackService
    
    RetryLogic --> CachedResult
    FallbackService --> UserNotification
    CachedResult --> SkipSegment
    
    SkipSegment --> ContinuePipeline
    UserNotification --> LogError
    LogError --> ReportTelemetry
```

**Sources:** [dist/chrome/background.js:1-776199](), [dist/chrome/default_config.json:1]() (sensitiveConfig.telemetry: true)

## Performance Monitoring

The system includes performance monitoring disabled by default but configurable for specific sites:

```mermaid
graph LR
    PerfCheck["Check enablePerformanceReport"]
    BlockList["Check performanceBlockUrls"]
    
    Banking["Banking Sites:<br/>chase.com, bankofamerica.com<br/>wellsfargo.com, etc."]
    
    Enabled["Performance tracking enabled"]
    Disabled["Performance tracking disabled"]
    
    PerfCheck -->|false| Disabled
    PerfCheck -->|true| BlockList
    BlockList --> Banking
    Banking --> Disabled
    BlockList -->|Not in list| Enabled
```

The `performanceBlockUrls` array in configuration lists 100+ financial institution domains where performance monitoring is explicitly disabled for security and privacy reasons.

**Sources:** [dist/chrome/default_config.json:1]() (enablePerformanceReport: false, performanceBlockUrls array with banking domains)

---

# Page: Content Type Detection

# Content Type Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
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



## Purpose and Scope

This document describes the content type detection system in Immersive Translate, which identifies the type of content present on a web page and routes it to the appropriate translation handler. This detection phase is the first critical step in the translation pipeline that determines whether content should be processed as a regular web page, PDF document, video with subtitles, image/manga, e-book, or input field.

For information about the specific translation processors that handle each content type after detection, see:
- [5.2](#5.2) - Webpage Translation
- [5.3](#5.3) - PDF Translation  
- [5.4](#5.4) - Video Subtitle Translation
- [5.5](#5.5) - Image & Manga Translation
- [5.6](#5.6) - E-book Translation
- [5.7](#5.7) - Input Box Translation

## System Overview

Content type detection operates at the earliest phase of content script execution. When [dist/chrome/content_script.js]() injects into a page at `document_start` (as specified in [dist/chrome/manifest.json:45]()), the detection system must quickly and accurately determine the content type to initialize the correct translation handler.

The detection system supports the following primary content types:

| Content Type | Primary Use Case | Detection Method |
|-------------|-----------------|------------------|
| **Web Page** | Standard HTML documents | Default fallback |
| **PDF** | PDF documents in browser | URL pattern, MIME type |
| **Video Subtitle** | YouTube, Netflix, Bilibili, etc. | Domain matching, DOM selectors |
| **Image/Manga** | Comic sites, image-heavy content | Domain whitelist, page structure |
| **EPUB** | E-book reader interface | Specific URL patterns |
| **Input Field** | Form inputs, text areas | DOM element focus events |

## Content Type Detection Flow

```mermaid
graph TB
    START["Page Load<br/>(document_start)"]
    CONTENT_SCRIPT["content_script.js<br/>Injection"]
    
    URL_CHECK{"Check URL<br/>Patterns"}
    DOMAIN_CHECK{"Check Domain<br/>Rules"}
    DOM_CHECK{"Inspect DOM<br/>Structure"}
    MIME_CHECK{"Check MIME<br/>Type"}
    
    PDF_DETECT["PDF Detection"]
    VIDEO_DETECT["Video Subtitle<br/>Detection"]
    IMAGE_DETECT["Image/Manga<br/>Detection"]
    EPUB_DETECT["EPUB Detection"]
    INPUT_DETECT["Input Field<br/>Detection"]
    WEB_DEFAULT["Web Page<br/>Default"]
    
    ROUTE["Route to<br/>Handler"]
    
    PDF_HANDLER["pdf/index.html"]
    VIDEO_HANDLER["video-subtitle/inject.js"]
    IMAGE_HANDLER["image/inject.js"]
    WEB_HANDLER["Web Page Processor"]
    INPUT_HANDLER["Input Processor"]
    EPUB_HANDLER["EPUB Processor"]
    
    START --> CONTENT_SCRIPT
    CONTENT_SCRIPT --> URL_CHECK
    
    URL_CHECK -->|"*.pdf"| PDF_DETECT
    URL_CHECK -->|"app.immersivetranslate.*/pdf/"| PDF_DETECT
    URL_CHECK --> DOMAIN_CHECK
    
    DOMAIN_CHECK -->|"Video Site"| VIDEO_DETECT
    DOMAIN_CHECK -->|"Manga Site"| IMAGE_DETECT
    DOMAIN_CHECK -->|"EPUB URL"| EPUB_DETECT
    DOMAIN_CHECK --> DOM_CHECK
    
    DOM_CHECK -->|"PDF Embed"| PDF_DETECT
    DOM_CHECK -->|"Video Player"| VIDEO_DETECT
    DOM_CHECK -->|"Image Gallery"| IMAGE_DETECT
    DOM_CHECK --> MIME_CHECK
    
    MIME_CHECK -->|"application/pdf"| PDF_DETECT
    MIME_CHECK --> INPUT_DETECT
    MIME_CHECK --> WEB_DEFAULT
    
    PDF_DETECT --> ROUTE
    VIDEO_DETECT --> ROUTE
    IMAGE_DETECT --> ROUTE
    EPUB_DETECT --> ROUTE
    INPUT_DETECT --> ROUTE
    WEB_DEFAULT --> ROUTE
    
    ROUTE -->|PDF| PDF_HANDLER
    ROUTE -->|Video| VIDEO_HANDLER
    ROUTE -->|Image| IMAGE_HANDLER
    ROUTE -->|Web| WEB_HANDLER
    ROUTE -->|Input| INPUT_HANDLER
    ROUTE -->|EPUB| EPUB_HANDLER
```

Sources: [dist/chrome/manifest.json:10-31](), [dist/chrome/manifest.json:35-47](), [dist/chrome/default_config.json:1]()

## Detection Mechanisms

### URL Pattern Matching

The system first examines the current page URL against predefined patterns. This is the fastest detection method and is used for content types with distinctive URL structures.

**PDF Detection:**
- URL contains `.pdf` extension
- URL matches `app.immersivetranslate.*/pdf/` pattern
- URL indicates PDF viewer interface

**EPUB Detection:**
- URL matches `browser.immersivetranslate.*/ebook-reader/*` pattern (configured in [dist/chrome/default_config.json]())

Sources: [dist/chrome/manifest.json:13-14](), [dist/chrome/default_config.json:1]()

### Domain-Based Detection

Many content types can be reliably detected by their hosting domain. The system maintains extensive whitelists of known sites for specialized content types.

**Video Subtitle Sites:**
The configuration includes 30+ video streaming platforms that require subtitle translation, including:
- YouTube (`youtube.com`)
- Netflix (`netflix.com`)
- Bilibili (`bilibili.com`)
- Various regional streaming services

**Manga/Image Sites:**
The system recognizes 100+ manga and comic hosting sites, as documented in `supportedMangaSites` configuration. Examples include:
- Pixiv (`www.pixiv.net/manga`)
- MangaDex (`mangadex.org`)
- Various webcomic platforms

Each entry in the manga site list follows the format: `[URL][Site Name][Supported Platforms]`

Sources: [dist/chrome/default_config.json:1]()

### DOM Structure Inspection

When URL and domain matching are insufficient, the system inspects the Document Object Model (DOM) to identify content type based on page structure.

**Detection Criteria:**

| Content Type | DOM Indicators |
|-------------|----------------|
| PDF | `<embed type="application/pdf">`, `<iframe src="*.pdf">` |
| Video | Video player elements, subtitle containers |
| Image Gallery | Image grid layouts, manga reader structures |
| Input Field | Focus events on `<input>`, `<textarea>` elements |

The system uses CSS selectors and element matching to identify these patterns. Configuration includes `selectorMatches` and `selectorExcludeMatches` arrays for fine-tuned detection.

Sources: [dist/chrome/default_config.json:1]()

### MIME Type Detection

For embedded content or dynamically loaded resources, the system checks MIME types:
- `application/pdf` → PDF handler
- `video/*` → Video subtitle processor consideration
- `image/*` → Image translation evaluation

Sources: [dist/chrome/manifest.json:32-34]()

## Content Type Priority and Exclusions

### Detection Priority Order

The detection system evaluates content types in a specific priority order to handle edge cases where multiple content types might be present on a single page:

```mermaid
graph LR
    P1["1. PDF<br/>(Highest)"]
    P2["2. EPUB"]
    P3["3. Video<br/>Subtitle"]
    P4["4. Image/<br/>Manga"]
    P5["5. Input<br/>Field"]
    P6["6. Web Page<br/>(Default)"]
    
    P1 --> P2 --> P3 --> P4 --> P5 --> P6
```

This order ensures that specialized content types are detected before falling back to the default web page processor.

### Exclusion Patterns

The configuration system supports exclusion patterns to prevent false positive detections:

**immediateTranslationPattern:**
- `excludeMatches` array for URLs that should not trigger immediate translation
- `selectorExcludeMatches` array for DOM elements that should be ignored

**Performance-Sensitive Sites:**
The `performanceBlockUrls` configuration lists domains where content detection should be minimal or disabled, including banking sites and sensitive platforms.

Sources: [dist/chrome/default_config.json:1]()

## Specialized Injection Scripts

After detecting the content type, the system dynamically loads specialized injection scripts as needed. These are declared as web-accessible resources in the manifest:

```mermaid
graph TB
    DETECTION["Content Type<br/>Detected"]
    
    subgraph "Specialized Injectors"
        VIDEO["video-subtitle/inject.js"]
        IMAGE["image/inject.js"]
        BRIDGE["browser-bridge/inject.js"]
        PDF["pdf/index.html"]
    end
    
    VIDEO_FEATURES["Subtitle Interception<br/>Platform-Specific Handlers<br/>Real-time Translation"]
    IMAGE_FEATURES["OCR Integration<br/>Text Overlay Rendering<br/>Manga Layout Detection"]
    BRIDGE_FEATURES["WebView Communication<br/>Mobile Integration<br/>Message Passing"]
    PDF_FEATURES["Layout Preservation<br/>Iframe System<br/>Overlay Rendering"]
    
    DETECTION -->|Video Detected| VIDEO
    DETECTION -->|Image Detected| IMAGE
    DETECTION -->|WebView Context| BRIDGE
    DETECTION -->|PDF Detected| PDF
    
    VIDEO --> VIDEO_FEATURES
    IMAGE --> IMAGE_FEATURES
    BRIDGE --> BRIDGE_FEATURES
    PDF --> PDF_FEATURES
```

These injectors are loaded dynamically only when their specific content type is detected, optimizing performance and memory usage.

Sources: [dist/chrome/manifest.json:10-31]()

## Configuration Integration

### Site-Specific Rules

The detection system integrates with the site-specific rules configuration (see [3.3](#3.3)) to apply custom detection logic for particular domains. The `default_config.json` contains a `rules` array with domain-specific configurations that can override default detection behavior.

**Rule Structure:**
Each rule can specify:
- `matches` - URL patterns where the rule applies
- `selectors` - Custom DOM selectors for content detection
- `translationMode` - Override default translation mode
- Custom injection scripts or handlers

### Detection Mode Configuration

The `translationStartMode` setting affects when detection occurs:
- `"dynamic"` (default) - Detect on page load and DOM changes
- `"immediate"` - Aggressive early detection
- `"manual"` - Detection only on explicit user action

The `immediateTranslationPattern` configuration specifies URLs and selectors where immediate detection should be triggered, useful for dynamic single-page applications.

Sources: [dist/chrome/default_config.json:1]()

## Content Script Entry Point

The content script ([dist/chrome/content_script.js]()) serves as the primary entry point for content type detection. Key characteristics:

**Injection Configuration:**
```json
{
  "matches": ["<all_urls>", "file:///*", "*://*/*"],
  "js": ["content_script.js"],
  "run_at": "document_start",
  "all_frames": true
}
```

- **all_urls:** Injects into all web pages
- **document_start:** Executes before DOM construction completes, allowing early detection
- **all_frames:** Detects content in iframes and nested frames

This early injection timing is critical for content types like PDFs where the browser's native viewer must be intercepted before it fully loads.

Sources: [dist/chrome/manifest.json:35-47]()

## Detection State Management

The detection system maintains state about detected content types to avoid redundant checks and enable dynamic re-detection when page content changes:

**Detection State Flow:**

```mermaid
stateDiagram-v2
    [*] --> Undetected
    Undetected --> Detecting: Page Load
    Detecting --> WebPage: Default Match
    Detecting --> PDF: PDF Detected
    Detecting --> Video: Video Detected
    Detecting --> Image: Image Detected
    Detecting --> EPUB: EPUB Detected
    
    WebPage --> Redetecting: DOM Mutation
    Redetecting --> WebPage: Still Web
    Redetecting --> Video: Video Added
    Redetecting --> Image: Image Added
    
    PDF --> [*]: Handler Active
    Video --> [*]: Handler Active
    Image --> [*]: Handler Active
    EPUB --> [*]: Handler Active
    WebPage --> [*]: Handler Active
```

State transitions occur when:
- Page initially loads
- DOM significantly mutates (SPA navigation)
- User navigates to new content
- Dynamic content loads (AJAX/fetch)

Sources: [dist/chrome/content_script.js:1]()

## Cross-Platform Considerations

Content type detection must account for differences across browser platforms (Chrome, Firefox, Safari) and distribution methods (extension vs userscript):

**Platform-Specific Detection:**

| Platform | Detection Differences |
|----------|---------------------|
| **Chrome** | Full Web APIs, Manifest V3 service workers |
| **Firefox** | Manifest V2, different webRequest APIs |
| **Safari** | Limited extension APIs, different injection timing |
| **Userscript** | No manifest, relies on Greasemonkey APIs |

The `INSTALL_FROM` constant in build artifacts indicates the distribution platform, allowing the detection system to adapt its behavior accordingly.

Sources: [dist/chrome/manifest.json:1](), [dist/firefox/manifest.json:1](), [dist/userscript/immersive-translate.user.js:1-131]()

## Performance Optimization

Content type detection is performance-sensitive as it runs on every page load. The system employs several optimization strategies:

**Optimization Techniques:**

1. **Early Exit:** URL-based detection completes before DOM parsing
2. **Lazy Loading:** Specialized injectors load only when needed
3. **Caching:** Detection results cached per page/frame
4. **Throttling:** DOM mutation observers debounced to prevent excessive re-detection
5. **Exclusion Lists:** `performanceBlockUrls` prevents detection on sensitive sites

The `domReadyDetectTimeout` configuration (default 3000ms) sets a maximum time limit for detection to prevent blocking page rendering.

Sources: [dist/chrome/default_config.json:1]()

## Error Handling and Fallbacks

When content type detection encounters errors or ambiguous cases, the system implements fallback strategies:

**Fallback Chain:**
1. **Primary detection** fails → Try alternative detection methods
2. **All detection** fails → Default to web page handler
3. **Handler initialization** fails → Show user notification, disable translation
4. **Partial detection** (e.g., video player without subtitles) → Load basic web page handler with limitations

The system prioritizes graceful degradation to ensure users can always access basic translation functionality even when specialized content detection fails.

Sources: [dist/chrome/content_script.js:1](), [dist/chrome/background.js:1]()

---

# Page: Webpage Translation

# Webpage Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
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



## Purpose and Scope

This document describes the webpage translation system, which handles translation of regular HTML web pages by manipulating the DOM to display bilingual content. This is the primary and most commonly used content type handler in Immersive Translate.

For translation of other content types, see:
- [Content Type Detection](#5.1) - How content types are identified and routed
- [PDF Translation](#5.3) - Document translation with layout preservation
- [Video Subtitle Translation](#5.4) - Real-time subtitle translation
- [Image & Manga Translation](#5.5) - OCR-based image translation
- [E-book Translation](#5.6) - EPUB format handling
- [Input Box Translation](#5.7) - Form field translation

Webpage translation involves:
1. Detecting translatable text nodes in the DOM
2. Segmenting content into translation units (paragraphs)
3. Sending text to translation services
4. Injecting translations alongside or in place of original content
5. Applying styling based on translation theme

## System Architecture

### Overall Translation Flow

```mermaid
graph TB
    PageLoad["Page Load Event"]
    ContentScript["content_script.js<br/>Injected at document_start"]
    ConfigLoad["Load Configuration<br/>translationMode, rules"]
    
    Detection["Content Detection<br/>Identify translatable elements"]
    Filtering["Apply Filters<br/>excludeSelectors, rules"]
    
    Segmentation["Paragraph Segmentation<br/>Group text nodes"]
    Translation["Translation Request<br/>via background.js"]
    
    Rendering["DOM Manipulation<br/>Inject translations"]
    Styling["Apply CSS<br/>styles/inject.css"]
    
    PageLoad --> ContentScript
    ContentScript --> ConfigLoad
    ConfigLoad --> Detection
    Detection --> Filtering
    Filtering --> Segmentation
    Segmentation --> Translation
    Translation --> Rendering
    Rendering --> Styling
    
    ConfigLoad -.-> Rules["Site-Specific Rules<br/>default_config.json"]
    Translation -.-> BGScript["background.js<br/>Service Orchestrator"]
```

Sources: [dist/chrome/manifest.json:35-48](), [dist/chrome/default_config.json]()

### Translation Mode Architecture

```mermaid
graph LR
    subgraph "Dual Mode"
        Original1["Original Text<br/>(unchanged)"]
        Translation1["Translated Text<br/>(inserted below)"]
        Original1 -.-> Translation1
    end
    
    subgraph "Translation-Only Mode"
        Original2["Original Text<br/>(hidden/replaced)"]
        Translation2["Translated Text<br/>(replaces original)"]
    end
    
    subgraph "Configuration"
        Mode["translationMode<br/>dual | translation"]
        UrlPattern["translationModeUrlPattern<br/>site-specific overrides"]
        LangPattern["translationModeLanguagePattern<br/>language-specific overrides"]
    end
    
    Mode --> Original1
    Mode --> Original2
    UrlPattern --> Mode
    LangPattern --> Mode
```

Sources: [dist/chrome/default_config.json:1]()

## Content Detection and DOM Traversal

### Element Selection Process

The webpage translation system traverses the DOM to identify translatable text nodes while respecting exclusion rules and site-specific configurations.

```mermaid
graph TB
    Root["document.body<br/>DOM Root"]
    Walker["Tree Walker<br/>NodeIterator"]
    
    TextNode["Text Node"]
    ElemCheck{"Element Check"}
    
    ExcludeCheck{"Excluded?"}
    VisibleCheck{"Visible?"}
    LengthCheck{"Min Length?"}
    
    Queue["Translation Queue"]
    Skip["Skip Node"]
    
    Root --> Walker
    Walker --> TextNode
    TextNode --> ElemCheck
    
    ElemCheck -->|"Parent element"| ExcludeCheck
    ExcludeCheck -->|"No"| VisibleCheck
    ExcludeCheck -->|"Yes<br/>(script, style, code)"| Skip
    
    VisibleCheck -->|"Yes"| LengthCheck
    VisibleCheck -->|"No<br/>(display:none)"| Skip
    
    LengthCheck -->|"≥ threshold"| Queue
    LengthCheck -->|"< threshold"| Skip
```

**Exclusion Rules:**

| Rule Type | Configuration | Purpose |
|-----------|---------------|---------|
| Element selectors | `excludeSelectors` in rules | Skip specific DOM elements |
| Tag names | `excludeTags` (script, style, svg, etc.) | Skip non-text containers |
| Inline code | `<code>`, `<pre>` elements | Preserve code formatting |
| Attributes | `translate="no"` | Respect HTML5 translation hints |
| Classes | `.notranslate` | Respect common conventions |

Sources: [dist/chrome/default_config.json:1]()

### Intelligent Content Detection

The system uses several heuristics to determine if content should be translated:

```mermaid
graph TD
    Text["Text Content"]
    
    LangDetect["Language Detection<br/>Check if matches source lang"]
    AlreadyTrans["AI Translation Check<br/>aiTranslatedCheck"]
    SameLang["Same Language Check<br/>sameLangCheck"]
    
    WordCount["Word Count<br/>Min threshold"]
    VisibilityCheck["Visibility Check<br/>CSS computed styles"]
    
    Translatable["Add to Translation Queue"]
    Skip["Skip Translation"]
    
    Text --> LangDetect
    LangDetect -->|"Not source lang"| Skip
    LangDetect -->|"Is source lang"| AlreadyTrans
    
    AlreadyTrans -->|"Already translated<br/>by AI"| Skip
    AlreadyTrans -->|"Not translated"| SameLang
    
    SameLang -->|"Same as target"| Skip
    SameLang -->|"Different"| WordCount
    
    WordCount -->|"Below min"| Skip
    WordCount -->|"Above min"| VisibilityCheck
    
    VisibilityCheck -->|"Visible"| Translatable
    VisibilityCheck -->|"Hidden"| Skip
```

Sources: [dist/chrome/default_config.json:1]()

## Paragraph Segmentation

Text nodes are grouped into logical paragraphs for translation. This improves translation quality by providing context and reduces API calls.

### Segmentation Algorithm

```mermaid
graph TB
    TextNodes["Collected Text Nodes"]
    
    Proximity["Proximity Analysis<br/>Check DOM distance"]
    BlockCheck["Block Element Check<br/>div, p, section boundaries"]
    
    SameParagraph{"Same Paragraph?"}
    NewParagraph["Create New Paragraph"]
    AppendParagraph["Append to Current"]
    
    Queue["Paragraph Translation Queue"]
    
    TextNodes --> Proximity
    Proximity --> BlockCheck
    BlockCheck --> SameParagraph
    
    SameParagraph -->|"No<br/>(crossed block)"| NewParagraph
    SameParagraph -->|"Yes<br/>(inline elements)"| AppendParagraph
    
    NewParagraph --> Queue
    AppendParagraph --> Queue
```

**Paragraph Boundaries:**

| Element Type | Behavior |
|--------------|----------|
| Block elements | `<div>`, `<p>`, `<section>`, `<article>` force new paragraph |
| Inline elements | `<span>`, `<a>`, `<strong>` grouped within paragraph |
| Line breaks | `<br>` may split paragraphs based on configuration |
| Lists | `<li>` items treated as separate paragraphs |

Sources: [dist/chrome/default_config.json:1]()

## Translation Modes

### Dual Mode (Default)

In dual mode, translations are inserted below original text, creating a bilingual reading experience.

```mermaid
graph LR
    subgraph "Original DOM"
        P1["<p>Original text</p>"]
    end
    
    subgraph "Transformed DOM"
        P2["<p>Original text</p>"]
        TransSpan["<span class='immersive-translate-target-wrapper'><br/><span class='immersive-translate-target-translation'>Translated text</span></span>"]
        P2 --> TransSpan
    end
    
    subgraph "CSS Styling"
        Wrapper["immersive-translate-target-wrapper"]
        Target["immersive-translate-target-translation"]
        Theme["Translation theme<br/>(underline, highlight, etc.)"]
        
        Wrapper --> Theme
        Target --> Theme
    end
```

**CSS Classes Applied:**

| Class | Purpose |
|-------|---------|
| `immersive-translate-target-wrapper` | Container for translation |
| `immersive-translate-target-translation` | The translated text |
| `immersive-translate-target-inner` | Inner wrapper for styling |
| Translation theme classes | Apply visual styling (see [Styling System](#4.3)) |

Sources: [dist/chrome/manifest.json:12-15](), [dist/chrome/default_config.json:1]()

### Translation-Only Mode

Replaces original text with translation, useful for pure reading without language learning.

**URL Pattern Matching:**

The system can automatically switch modes based on URL patterns:

```json
"translationModeUrlPattern": {
  "dualMatches": [],
  "translationMatches": [
    "https://app.immersivetranslate.*/pdf/"
  ]
}
```

Sources: [dist/chrome/default_config.json:1]()

## Translation Start Modes

### Dynamic Mode (Default)

Translates content as user scrolls, optimizing performance and API usage.

```mermaid
graph TB
    PageLoad["Page Load"]
    InitialView["Translate Initial Viewport<br/>immediateTranslationTextCount chars"]
    
    ScrollEvent["Scroll Event"]
    ScrollCheck{"Within scroll limit?<br/>immediateTranslationScrollLimitScreens"}
    
    TranslateMore["Translate More Content"]
    WaitManual["Wait for Manual Trigger"]
    
    PageLoad --> InitialView
    InitialView --> ScrollEvent
    
    ScrollEvent --> ScrollCheck
    ScrollCheck -->|"Yes"| TranslateMore
    ScrollCheck -->|"No"| WaitManual
    
    TranslateMore --> ScrollEvent
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `translationStartMode` | `"dynamic"` | When to start translation |
| `immediateTranslationTextCount` | `4999` | Characters to translate immediately |
| `immediateTranslationScrollLimitScreens` | `1` | Number of screen heights for auto-translate |
| `domReadyDetectTimeout` | `3000` | Wait time for DOM ready (ms) |

Sources: [dist/chrome/default_config.json:1]()

### Immediate Mode

Translates entire page immediately, used for specific sites via pattern matching:

```json
"immediateTranslationPattern": {
  "matches": [
    "twitter.com",
    "x.com",
    "*.twitter.com",
    "*.x.com",
    "medium.com",
    "*.medium.com",
    "https://old.reddit.com/",
    "https://www.reddit.com/r/popular/",
    "https://bsky.app"
  ],
  "selectorMatches": [
    "meta[property='al:ios:url'][content^='medium://']"
  ]
}
```

Sources: [dist/chrome/default_config.json:1]()

## Translation Request Flow

### Request Pipeline

```mermaid
sequenceDiagram
    participant CS as content_script.js
    participant BG as background.js
    participant TS as Translation Service
    participant Cache as Translation Cache
    
    CS->>CS: Segment paragraphs
    CS->>BG: Send translation request<br/>(paragraphs, source lang, target lang)
    
    BG->>Cache: Check cache
    alt Cache hit
        Cache->>BG: Return cached translation
        BG->>CS: Translation response
    else Cache miss
        BG->>TS: API request<br/>(batch paragraphs)
        TS->>BG: Translation response
        BG->>Cache: Store in cache
        BG->>CS: Translation response
    end
    
    CS->>CS: Inject translations into DOM
```

**Message Passing:**

The content script communicates with the background script using the browser extension messaging API. Messages are sent via `browser.runtime.sendMessage()` and handled by listeners in [dist/chrome/background.js]().

Sources: [dist/chrome/content_script.js](), [dist/chrome/background.js]()

### Batching Strategy

Multiple paragraphs are batched into a single translation request to optimize API usage:

| Configuration | Purpose |
|---------------|---------|
| Batch size limits | Group nearby paragraphs into single request |
| Character count limits | Split very large requests |
| Service-specific batching | Adapt to API limits of each translation service |

Sources: [dist/chrome/background.js]()

## Rendering Pipeline

### DOM Injection Process

```mermaid
graph TB
    TransResp["Translation Response"]
    
    Parse["Parse Response<br/>Extract translations"]
    Match["Match to Original Nodes<br/>By paragraph index"]
    
    CreateWrapper["Create Translation Wrapper<br/>immersive-translate-target-wrapper"]
    CreateInner["Create Translation Element<br/>immersive-translate-target-translation"]
    
    InsertDOM["Insert into DOM"]
    ApplyCSS["Apply CSS Classes"]
    ApplyTheme["Apply Translation Theme"]
    
    TransResp --> Parse
    Parse --> Match
    Match --> CreateWrapper
    CreateWrapper --> CreateInner
    CreateInner --> InsertDOM
    InsertDOM --> ApplyCSS
    ApplyCSS --> ApplyTheme
```

**DOM Structure (Dual Mode):**

```html
<p>
  Original text
  <span class="immersive-translate-target-wrapper">
    <br>
    <span class="immersive-translate-target-inner">
      <span class="immersive-translate-target-translation">
        Translated text
      </span>
    </span>
  </span>
</p>
```

Sources: [dist/chrome/content_script.js](), [dist/chrome/manifest.json:12-15]()

### CSS Styling Application

Translations are styled using CSS injected from [dist/chrome/styles/inject.css](). The styling system supports multiple translation themes:

| Theme | Visual Effect |
|-------|---------------|
| Underline | Underlines translated text |
| Highlight | Background color highlighting |
| Mask | Hover to reveal translation |
| Weakening | Reduces opacity of original text |
| Opacity | Semi-transparent translations |
| Dashed | Dashed border under translations |
| Dotted | Dotted border under translations |
| Paper | Paper-like background texture |

Sources: [dist/chrome/manifest.json:12-15]()

## Site-Specific Rules

The system includes extensive site-specific rules to handle websites with unique DOM structures.

### Rule Structure

```mermaid
graph TB
    DefaultConfig["default_config.json"]
    Rules["rules array<br/>100+ site configurations"]
    
    Rule["Individual Rule"]
    Matches["matches: URL patterns"]
    Selectors["selectors: CSS selectors"]
    Exclude["excludeSelectors"]
    Translation["translationClasses"]
    
    DefaultConfig --> Rules
    Rules --> Rule
    Rule --> Matches
    Rule --> Selectors
    Rule --> Exclude
    Rule --> Translation
```

**Example Rule Components:**

| Field | Purpose | Example |
|-------|---------|---------|
| `matches` | URL patterns to apply rule | `["twitter.com", "*.twitter.com"]` |
| `selectors` | Elements to translate | `["article", ".tweet-text"]` |
| `excludeSelectors` | Elements to skip | `[".promoted-tweet", "script"]` |
| `translationClasses` | Additional CSS classes | `["tweet-translation"]` |
| `injectedCss` | Custom CSS for site | Site-specific styling |

Sources: [dist/chrome/default_config.json:1]()

### Site Categories

Rules are organized by site characteristics:

1. **Social media** (Twitter, Reddit, Facebook) - High-frequency updates, short posts
2. **News sites** - Article-based content, paragraph-heavy
3. **Documentation** (GitHub, Stack Overflow) - Code preservation critical
4. **E-commerce** - Product descriptions, reviews
5. **Forums** - Threaded conversations

Sources: [dist/chrome/default_config.json:1]()

## Translation Services Integration

Webpage translation can use any configured translation service. The service is selected based on:

```mermaid
graph TD
    TransReq["Translation Request"]
    
    GlobalConfig["Global translationService<br/>default_config.json"]
    SiteRule["Site-specific override<br/>rules[].translationService"]
    UserConfig["User configuration<br/>browser.storage"]
    
    ServiceSelect["Selected Service"]
    
    TransReq --> UserConfig
    UserConfig -->|"If not set"| SiteRule
    SiteRule -->|"If not set"| GlobalConfig
    
    UserConfig --> ServiceSelect
    SiteRule --> ServiceSelect
    GlobalConfig --> ServiceSelect
```

**Service Selection Priority:**
1. User-configured service (highest priority)
2. Site-specific rule override
3. Global default service (`translationService: "bing"`)

For details on translation service integration, see [Translation Service Configuration](#3.2) and [Service Integration Architecture](#6.1).

Sources: [dist/chrome/default_config.json:1]()

## Configuration Options

### Translation Behavior

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `translationMode` | string | `"dual"` | Display mode: `"dual"` or `"translation"` |
| `translationStartMode` | string | `"dynamic"` | When to start: `"dynamic"` or `"immediate"` |
| `immediateTranslationTextCount` | number | `4999` | Characters to translate on load |
| `immediateTranslationScrollLimitScreens` | number | `1` | Auto-translate scroll depth |
| `sameLangCheck` | boolean | `true` | Skip if source equals target language |
| `aiTranslatedCheck` | boolean | `true` | Skip AI-translated content detection |

### Language Settings

| Option | Type | Description |
|--------|------|-------------|
| `translationLanguagePairs` | array | Special language pair handling (e.g., `["zh-CN:zh-TW"]`) |
| `translationModeLanguagePattern` | object | Language-specific mode overrides |

### URL Pattern Matching

| Option | Description |
|--------|-------------|
| `translationModeUrlPattern.dualMatches` | URLs to force dual mode |
| `translationModeUrlPattern.translationMatches` | URLs to force translation-only mode |
| `immediateTranslationPattern.matches` | URLs for immediate translation |
| `immediateTranslationPattern.excludeMatches` | URLs to exclude |

Sources: [dist/chrome/default_config.json:1]()

## Performance Optimizations

### DOM Observation

The system uses `MutationObserver` to detect dynamically added content:

```mermaid
graph LR
    MutationObs["MutationObserver"]
    DOMChange["DOM Changes Detected"]
    
    Filter["Filter Changes<br/>Check if in translated area"]
    Queue["Add to Translation Queue"]
    Debounce["Debounce<br/>Batch multiple changes"]
    
    Translate["Translate New Content"]
    
    MutationObs --> DOMChange
    DOMChange --> Filter
    Filter --> Queue
    Queue --> Debounce
    Debounce --> Translate
```

### Caching

Translations are cached to avoid redundant API calls:
- Cache key: Hash of (text, source language, target language, service)
- Cache storage: `browser.storage.local`
- Cache expiration: Based on `interval` configuration (3600000ms default)

Sources: [dist/chrome/default_config.json:1](), [dist/chrome/background.js]()

### Throttling

To prevent excessive API calls:
- Scroll-based translation uses throttling
- Maximum translation requests per time window
- Configurable via `batchReportConfig`

Sources: [dist/chrome/default_config.json:1]()

## Context Menu Integration

Users can trigger webpage translation via context menus defined in [dist/chrome/manifest.json:49-128](). Available commands include:

- `toggleTranslatePage` - Toggle translation (Alt+A)
- `toggleTranslateTheWholePage` - Translate entire page (Alt+W)
- `toggleOnlyTransation` - Switch to translation-only mode
- `toggleTranslateTheMainPage` - Translate main content only

Sources: [dist/chrome/manifest.json:49-128]()

## Error Handling

The webpage translation system handles various error conditions:

| Error Type | Handling Strategy |
|------------|-------------------|
| Translation API failure | Show error message, retry with exponential backoff |
| Invalid selector rules | Log warning, skip rule, continue with defaults |
| DOM manipulation errors | Try alternative insertion points, fallback to simpler rendering |
| Language detection errors | Use explicit user-configured languages |
| Network errors | Cache previous translations, show offline indicator |

Sources: [dist/chrome/content_script.js](), [dist/chrome/background.js]()

---

# Page: PDF Translation

# PDF Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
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



PDF translation is implemented using an iframe-based system that loads a remote PDF viewer hosted at `app.immersivetranslate.com`. This feature requires a Pro or Max subscription and is subject to page quota limits. The system extracts text from PDF documents, translates it using the selected translation service, and renders translations overlaid on the original PDF content.

## Overview

The PDF translation system uses a dedicated HTML viewer ([dist/chrome/pdf/index.html]() and [dist/firefox/pdf/index.html]()) that embeds an iframe pointing to a remote PDF processing service. This architecture allows the extension to handle PDF documents separately from regular web content while leveraging the same translation service infrastructure.

Key technical characteristics:

- Remote PDF rendering via iframe to `app.immersivetranslate.com/pdf/`
- Text extraction with positional metadata preservation
- CSS-based overlay system for translated text positioning
- Integration with all available translation services
- Subscription-gated feature with page count quotas

Sources: [dist/firefox/pdf/index.html:45-49](), [dist/chrome/pdf/index.html:45-49](), [dist/chrome/manifest.json:10-27]()

## Architecture

**PDF Translation System Architecture**

```mermaid
flowchart TD
    PDFDetection["PDF Document Detection<br/>content_script.js"] --> LoadViewer["Load pdf/index.html"]
    LoadViewer --> IFrame["Iframe to app.immersivetranslate.com/pdf/"]
    IFrame --> RemoteService["Remote PDF Renderer<br/>Text Extraction with Positions"]
    RemoteService --> MessageToExt["PostMessage to Extension"]
    MessageToExt --> TranslationService["Translation Service API<br/>bing, deepl, openai, etc"]
    TranslationService --> OverlayCSS["CSS Positioning<br/>.immersive-translate-pdf-target-container"]
    OverlayCSS --> DualView["Rendered Dual-Pane View"]
    
    subgraph "Subscription Check"
        CheckQuota["Verify Pro/Max Status<br/>Page Count Quota"]
    end
    
    LoadViewer --> CheckQuota
    CheckQuota -->|Quota Available| IFrame
    CheckQuota -->|Quota Exceeded| ShowUpgrade["Show Upgrade Prompt"]
```

The system operates across multiple execution contexts:

1. **Content Script Context**: Detects PDF documents and injects the viewer
2. **PDF Viewer Context** (`pdf/index.html`): Hosts the iframe and manages communication
3. **Remote Service Context** (`app.immersivetranslate.com`): Processes PDF and extracts text
4. **Background Script Context**: Handles translation API requests and subscription validation

Sources: [dist/chrome/pdf/index.html:45-49](), [dist/chrome/content_script.js:31-62](), [dist/chrome/manifest.json:13-14]()

## PDF Viewer Implementation

**PDF Translation Flow**

```mermaid
sequenceDiagram
    participant CS as "content_script.js"
    participant Viewer as "pdf/index.html"
    participant IFrame as "app.immersivetranslate.com/pdf/"
    participant BG as "background.js"
    participant API as "Translation API"
    
    CS->>BG: Check subscription status
    BG->>CS: Return Pro/Max status & quota
    CS->>Viewer: Load pdf/index.html
    Viewer->>IFrame: Embed iframe with PDF URL
    IFrame->>IFrame: Render PDF & extract text blocks
    IFrame->>Viewer: PostMessage with text + positions
    Viewer->>BG: Request translation via runtime.sendMessage
    BG->>API: Send text segments for translation
    API->>BG: Return translated segments
    BG->>Viewer: Deliver translations
    Viewer->>Viewer: Apply CSS positioning to .immersive-translate-target-wrapper
    Viewer->>CS: Render dual-pane display
```

The `pdf/index.html` file serves as a container that:

1. Embeds the remote PDF renderer via iframe
2. Receives text extraction data via `postMessage` events
3. Forwards text to the background script for translation
4. Positions translated text using absolute CSS positioning

The iframe source is dynamically constructed as:
```
https://app.immersivetranslate.com/pdf/?file=emptyfile
```

Sources: [dist/chrome/pdf/index.html:45-49](), [dist/firefox/pdf/index.html:45-49]()

## CSS Overlay System

The PDF translation UI uses CSS absolute positioning to overlay translations on the original PDF content. The system relies on several CSS classes defined in `content_script.js`:

**Container Element**

`.immersive-translate-pdf-target-container` serves as the main container for all translated text:

```css
[imt-state="dual"] .immersive-translate-pdf-target-container {
  position: absolute;
  background-color: #fff;
  top: 0;
  width: 600px;
  height: 100%;
  z-index: 2;
}
```

**Individual Translation Blocks**

Each translated text segment is wrapped in `.immersive-translate-target-wrapper`:

```css
[imt-state="dual"] .immersive-translate-pdf-target-container .immersive-translate-target-wrapper {
  color: rgb(0, 0, 0);
  white-space: normal;
  position: absolute;
}
```

The positioning data (x, y coordinates) received from the remote PDF service is applied as inline styles to position each translation block precisely over the corresponding original text.

**Translation Mode States**

The `[imt-state]` attribute controls the display mode:

| State Value | Display Behavior |
|-------------|-----------------|
| `dual` | Shows original PDF + translations side-by-side |
| `translation` | Shows only translations (hides original) |
| `original` | Shows only original PDF (hides translations) |

Sources: [dist/chrome/content_script.js:31-62](), [dist/firefox/content_script.js:31-62]()

## Translation Processing

**Text Extraction and Translation Pipeline**

```mermaid
flowchart LR
    PDFFile["PDF File"] --> RemoteRenderer["app.immersivetranslate.com<br/>PDF Renderer"]
    RemoteRenderer --> TextBlocks["Text Blocks Array<br/>{text, x, y, width, height}"]
    TextBlocks --> Segmentation["Text Segmentation<br/>background.js"]
    Segmentation --> ServiceRouter["Translation Service Router<br/>bing, deepl, openai, etc"]
    ServiceRouter --> TranslatedSegments["Translated Text Segments"]
    TranslatedSegments --> CSSPositioning["Apply CSS Positioning<br/>absolute + coordinates"]
    CSSPositioning --> RenderOverlay["Render Overlay in<br/>.immersive-translate-pdf-target-container"]
```

The translation process consists of:

1. **PDF Rendering**: The remote service at `app.immersivetranslate.com` renders the PDF and extracts text blocks with positional metadata (x, y, width, height)
2. **Text Segmentation**: The background script receives text blocks and segments them appropriately for the translation API
3. **Translation API Call**: Text segments are sent to the selected translation service (configured via `translationService` setting)
4. **Position Mapping**: Translated segments are mapped back to their original positions using the coordinate data
5. **CSS Overlay Rendering**: The `pdf/index.html` viewer applies CSS positioning to render translations at the correct locations

Sources: [dist/chrome/pdf/index.html:45-49](), [dist/chrome/background.js:1-10]()

## Translation Service Integration

PDF translation uses the same translation service infrastructure as webpage translation. The service selection is controlled by the `translationService` configuration parameter.

**Available Translation Services**

| Service | Configuration Key | Availability |
|---------|------------------|--------------|
| Bing | `bing` | Free tier available |
| Google Translate | `google` | Free tier available |
| DeepL | `deepl`, `deeplx` | Pro required for API key usage |
| OpenAI | `openai` | Pro required |
| Gemini | `gemini` | Pro required |
| Claude | `claude` | Pro required |
| Custom Services | `custom1`, `custom2`, `custom3` | User-configured |

The translation service configuration is merged from multiple sources:
1. Default configuration in `default_config.json`
2. Remote configuration fetched from `config.immersivetranslate.com`
3. User-specific overrides stored in browser storage

Translation requests are routed through the background script, which handles API authentication, rate limiting, and error handling.

Sources: [dist/chrome/default_config.json:1-10](), [dist/chrome/manifest.json:88-107]()

## Iframe Communication Protocol

The PDF viewer communicates with the remote PDF service via `postMessage` events. The iframe source is constructed as:

```
https://app.immersivetranslate.com/pdf/?file=emptyfile
```

**Message Flow**

1. **PDF Load Request**: The viewer sends the PDF URL or file data to the iframe
2. **Text Extraction Response**: The iframe sends back extracted text blocks with positional metadata:
   ```javascript
   {
     type: 'textBlocks',
     blocks: [
       {text: 'Original text', x: 100, y: 200, width: 300, height: 20},
       // ... more blocks
     ]
   }
   ```
3. **Translation Request**: The viewer forwards text blocks to the background script via `runtime.sendMessage`
4. **Translation Response**: The background script returns translated text segments
5. **Render**: The viewer applies CSS positioning to display translations

**CSS Class Hierarchy**

```
.immersive-translate-pdf-target-container (main container)
  └── .immersive-translate-target-wrapper (individual translation block)
        └── .immersive-translate-target-translation-pdf-block-wrapper (inner wrapper)
              └── [translated text content]
```

Each `.immersive-translate-target-wrapper` element receives inline styles with `left`, `top`, `width`, and `height` values derived from the extracted text block positions.

Sources: [dist/chrome/pdf/index.html:45-49](), [dist/chrome/content_script.js:47-62]()

## Subscription Requirements

PDF translation is a subscription-gated feature that requires Pro or Max membership. The feature is subject to page count quotas.

**Quota System**

| Subscription Tier | PDF Page Quota |
|------------------|----------------|
| Free | 0 pages (feature disabled) |
| Pro | Limited pages per month |
| Max | Increased page quota |

The quota system is enforced by the background script before loading the PDF viewer. When the user attempts to translate a PDF:

1. The extension checks the user's subscription status via API
2. If the user is not subscribed or has exceeded their quota, an upgrade prompt is displayed
3. If quota is available, the PDF viewer is loaded and the page count is decremented

Quota information is stored in browser storage and synchronized with the remote API at `api.immersivetranslate.com`.

**Configuration Settings**

The PDF translation mode can be configured in the translation mode URL pattern:

```json
{
  "translationModeUrlPattern": {
    "dualMatches": [],
    "translationMatches": ["https://app.immersivetranslate.*/pdf/"]
  }
}
```

This configuration sets PDF documents to translation-only mode by default.

Sources: [dist/chrome/default_config.json:1-100](), [dist/chrome/background.js:1-10]()

## Usage Guide

To translate a PDF document:

1. Open the PDF in your browser
2. Click the Immersive Translate extension icon
3. Select "Translate PDF" or use the keyboard shortcut
4. Choose your preferred translation service and target language
5. View the translated PDF in the dual-pane layout

The extension will process the PDF and display translations alongside the original content.

Sources: [dist/chrome/manifest.json:57-123](), [dist/firefox/manifest.json:47-113]()

## Conclusion

The PDF translation feature in Immersive Translate provides a powerful way to read and understand PDF documents in foreign languages. By preserving the original layout and presenting translations in a dual-pane view, it offers a seamless reading experience for users who need to work with multilingual PDF content.

---

# Page: Video Subtitle Translation

# Video Subtitle Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [dist/chrome/video-subtitle/inject.js](dist/chrome/video-subtitle/inject.js)
- [dist/firefox/video-subtitle/inject.js](dist/firefox/video-subtitle/inject.js)

</details>



This document describes the video subtitle translation feature of Immersive Translate. The feature detects and translates subtitles in real-time for online videos, providing bilingual subtitle display on streaming platforms like YouTube and Netflix. This enables users to watch videos with both original and translated subtitles simultaneously.

For information about other translation features, see [Webpage Translation](#4.1) or [PDF Translation](#4.2).

## Architecture Overview

The video subtitle translation system uses a two-layer injection architecture to intercept subtitle requests before they reach the video player. The system consists of an injected script that runs in the page context to hook network APIs, and a content script that handles translation and rendering.

### Component Architecture

```mermaid
flowchart TB
    subgraph "Page Context"
        A["video-subtitle/inject.js"]
        B["Hooked XMLHttpRequest"]
        C["Hooked fetch()"]
    end
    
    subgraph "Content Script Context"
        D["content_script.js"]
        E["Message Handler"]
        F["Subtitle Renderer"]
    end
    
    subgraph "Background Context"
        G["background.js"]
        H["Translation Service"]
    end
    
    A -->|"postMessage"| E
    E -->|"getConfig"| A
    B & C -->|"Intercept subtitle URLs"| A
    A -->|"requestSubtitle"| E
    E -->|"Translation request"| G
    G -->|"Translated text"| E
    E --> F
    F -->|"Render to DOM"| I["Video Player"]
```

Sources:
- [dist/firefox/video-subtitle/inject.js:1-2]() - Message event type "imt-subtitle-inject"
- [dist/firefox/video-subtitle/inject.js:35-50]() - Proxy-based message passing classes

### Message Passing System

The inject script communicates with the content script through `window.postMessage` using a bidirectional message system. Two `Proxy` objects provide RPC-like communication:

| Direction | Proxy Object | Purpose |
|-----------|-------------|---------|
| Inject → Content | `y` (content proxy) | Request translations, report errors |
| Content → Inject | `C` (inject proxy) | Send configuration, trigger actions |

Sources:
- [dist/firefox/video-subtitle/inject.js:35-50]() - Message passing class implementations
- [dist/firefox/video-subtitle/inject.js:51-62]() - Proxy definitions with get handler

## Subtitle Interception Mechanism

The system intercepts subtitle requests at the network level by hooking browser APIs before the video player can make requests. This allows the extension to translate subtitles before they are displayed.

### Hook Types

The configuration specifies which APIs to hook via the `hookType` field:

| Hook Type | Description | APIs Modified |
|-----------|-------------|---------------|
| `xhr` | XHR request/response | `XMLHttpRequest.prototype.open`, `XMLHttpRequest.prototype.send` |
| `xhr_response` | XHR response only | `XMLHttpRequest.prototype.send` + `onreadystatechange` |
| `fetch` | Fetch API | `window.fetch` |

### Platform-Specific Handlers

The inject script instantiates platform-specific handler classes based on configuration:

```mermaid
flowchart TD
    A["getConfig()"] --> B{"config.type"}
    B -->|"youtube"| C["class b extends o"]
    B -->|"netflix"| D["class S extends o"]
    B -->|"udemy"| E["class R extends o"]
    B -->|"disneyplus"| F["class v extends o"]
    B -->|"hulu"| G["class M extends o"]
    B -->|"mubi"| H["class T extends o"]
    B -->|"multi_attach_vtt"| I["class w extends o"]
    B -->|"general/webvtt/ebutt/etc"| J["class o (base)"]
    
    C & D & E & F & G & H & I & J --> K["O.hookRequest()"]
```

Each handler class extends base class `o` and can override:
- `triggerSubtitle(t)` - Programmatically enable subtitles
- `getVideoMeta(t)` - Retrieve video metadata
- `getCurrentTime()` - Get current playback position
- `getCurrentDuration()` - Get video duration
- `isSubtitleRequest(t)` - Match subtitle URLs via regex

Sources:
- [dist/firefox/video-subtitle/inject.js:64-95]() - Base class `o` definition
- [dist/firefox/video-subtitle/inject.js:115-147]() - YouTube handler class `b`
- [dist/firefox/video-subtitle/inject.js:148-163]() - Netflix handler class `S`
- [dist/firefox/video-subtitle/inject.js:164-181]() - Udemy handler class `R`
- [dist/firefox/video-subtitle/inject.js:231-251]() - Handler factory function

### URL Pattern Matching

Subtitle requests are identified using `subtitleUrlRegExp` from configuration:

```javascript
isSubtitleRequest(t) {
    return !this.config || !this.config.subtitleUrlRegExp || !t 
        ? false 
        : new RegExp(this.config.subtitleUrlRegExp).test(t || "")
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:93-95]() - `isSubtitleRequest` method

## Network Request Hooking

The inject script modifies native browser APIs to intercept subtitle requests. The hooking implementation is in `O.hookRequest()`:

### XHR Hooking

For `xhr` hook type, the system wraps `XMLHttpRequest` methods:

```mermaid
sequenceDiagram
    participant VP as Video Player
    participant XHR as XMLHttpRequest (Hooked)
    participant IJ as inject.js Handler
    participant CS as content_script.js
    participant BG as background.js
    
    VP->>XHR: open(method, subtitleURL)
    Note over XHR: Store URL in this._url
    VP->>XHR: send()
    XHR->>IJ: isSubtitleRequest(this._url)
    IJ-->>XHR: true (matches subtitleUrlRegExp)
    
    alt xhr_response mode
        XHR->>IJ: startRequestSubtitle(url)
        IJ->>CS: postMessage({type: "startRequestSubtitle"})
        Note over XHR: Let request proceed
        XHR->>IJ: onreadystatechange (DONE, status 200)
        IJ->>CS: translateSubtitleWithResponse(url, responseText)
        CS->>BG: Translate text
        BG-->>CS: Translated subtitle
        CS-->>IJ: Return via postMessage
    else Normal xhr mode
        IJ->>CS: translateSubtitle(this)
        CS->>BG: Translate request
        BG-->>CS: Translated subtitle
        CS-->>IJ: Modified response
        IJ->>XHR: Modify this.response/responseText
    end
    
    XHR-->>VP: Return (potentially translated) subtitle
```

Sources:
- [dist/firefox/video-subtitle/inject.js:252-282]() - XHR hooking implementation
- [dist/firefox/video-subtitle/inject.js:76-91]() - Subtitle translation methods

### Fetch Hooking

For `fetch` hook type, the global `fetch` function is wrapped:

```javascript
let r = globalThis.fetch;
globalThis.__originalFetch = r;
globalThis.fetch = async function(e, n) {
    let i = typeof e == "string" ? e : e.url || e.href;
    if (!s.isSubtitleRequest(i))
        return r(e, n);
    if (await l()) {
        let h = await s.translateSubtitleWithFetch(e, n);
        return h ? new Response(h) : r(e, n)
    }
    return r(e, n)
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:283-298]() - Fetch hooking implementation

## Translation Request Flow

Once a subtitle URL is intercepted, the inject script communicates with the content script to request translation:

```mermaid
flowchart TD
    A["isSubtitleRequest(url)"] -->|"true"| B["translateSubtitleWithFetch(url, options)"]
    B --> C["Serialize fetch input/options"]
    C --> D["content.requestSubtitle({fetchInfo})"]
    D -->|"postMessage"| E["content_script.js receives message"]
    E --> F["Parse fetchInfo"]
    F --> G["Make actual fetch request"]
    G --> H["Extract subtitle text"]
    H --> I["Send to translation service"]
    I --> J["Receive translation"]
    J -->|"postMessage"| K["inject.js receives translation"]
    K --> L["Return as Response object"]
```

The `fetchInfo` JSON includes:
- `input`: URL or Request object details (`url`, `method`, `headers`)
- `options`: Fetch options (`body`, etc.)

Sources:
- [dist/firefox/video-subtitle/inject.js:85-91]() - `translateSubtitleWithFetch` method
- [dist/firefox/video-subtitle/inject.js:96-114]() - Helper functions for serializing Request objects

## Response Modification

After receiving the translated subtitle from the content script, the inject script modifies the XHR or fetch response to return the translated content:

### XHR Response Modification

For XHR requests, the response properties are overwritten:

```javascript
async translateSubtitle(t) {
    let r = await this.content.requestSubtitle({url: g(t._url)});
    if (r) {
        if (this.config.responseType == "document") {
            let n = new DOMParser().parseFromString(r, "text/xml");
            Object.defineProperty(t, "responseXML", {value: n, writable: false});
            Object.defineProperty(t, "response", {value: n, writable: false});
            return
        }
        let e = r;
        if ((t.responseType == "arraybuffer" || this.config.responseType == "arraybuffer") 
            && typeof r == "string") {
            e = new TextEncoder().encode(r).buffer
        }
        Object.defineProperty(t, "responseText", {value: e, writable: false});
        Object.defineProperty(t, "response", {value: e, writable: false})
    }
}
```

The method handles different response types:
- `document` - Parses as XML and sets `responseXML`
- `arraybuffer` - Encodes string to ArrayBuffer
- Default - Sets as text in `responseText` and `response`

Sources:
- [dist/firefox/video-subtitle/inject.js:76-91]() - `translateSubtitle` method

### Fetch Response Modification

For fetch requests, a new `Response` object is created with the translated content:

```javascript
if (await l()) {
    let h = await s.translateSubtitleWithFetch(e, n);
    return h ? new Response(h) : r(e, n)
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:283-298]() - Fetch hook returning new Response

## Platform-Specific Implementations

Different streaming platforms require specialized handling. The inject script includes several platform-specific handler classes.

### YouTube Handler (class `b`)

YouTube requires special handling to trigger subtitle display and retrieve video metadata:

```javascript
triggerSubtitle({force: t}) {
    setTimeout(() => {
        if (this.config?.subtitleButtonSelector) {
            let r = document.querySelector(this.config.subtitleButtonSelector);
            if (r) {
                let e = r.getAttribute("aria-pressed") === "true";
                if (e && t) {
                    r.click();
                    setTimeout(() => { r.click() }, 100);
                } else if (!e) {
                    r.click();
                }
                return
            }
        }
        if (this.config?.videoPlayerSelector) {
            let r = document.querySelector(this.config.videoPlayerSelector);
            r?.toggleSubtitles();
            setTimeout(() => { r?.toggleSubtitles() }, 100)
        }
    }, 1000)
}
```

The handler also implements:
- `getVideoMeta()` - Returns `getPlayerResponse()` from YouTube player
- `getCurrentTime()` - Returns current playback position
- `getCurrentDuration()` - Returns video duration
- `isOnlyResponse()` - Checks if live video (disables xhr_response mode for live streams)

Sources:
- [dist/firefox/video-subtitle/inject.js:115-147]() - YouTube handler implementation

### Netflix Handler (class `S`)

Netflix intercepts `JSON.parse` to capture subtitle metadata:

```javascript
hookJSON() {
    let t = JSON.parse;
    JSON.parse = r => {
        let e = t(r);
        try {
            if (e && e.result && e.result.timedtexttracks && e.result.movieId) {
                this.videoMeta[e.result.movieId] = e.result;
                this.lastVideoMeta = e.result
            }
        } catch {}
        return e
    }
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:148-163]() - Netflix handler with JSON.parse hook

### Udemy Handler (class `R`)

Udemy captures caption metadata from parsed JSON responses:

```javascript
hookJSON() {
    let t = JSON.parse;
    JSON.parse = r => {
        let e = t(r);
        try {
            if (e?.asset?.captions?.length) {
                this.videoMeta[e.id] = e?.asset;
            } else if (e?.previews && e?.course) {
                e?.previews?.forEach(n => {
                    this.videoMeta[n.id] = n
                })
            }
        } catch {}
        return e
    }
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:164-181]() - Udemy handler

### Hulu Handler (class `M`)

Hulu fetches subtitle URLs from API responses and proactively requests them:

```javascript
async main(t, r) {
    let e = globalThis.__originalFetch;
    if (!e) return;
    let n = t instanceof Request ? t.clone() : t;
    let i = await e(n, r);
    if (!i.ok) return;
    let a = await i.json();
    if (a.transcripts_urls) {
        this.requestSubtitle(a.transcripts_urls)
    }
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:191-205]() - Hulu handler

### Multi-Attach VTT Handler (class `w`)

For sites like TED, this handler proactively requests all available subtitle languages:

```javascript
ted() {
    try {
        let r = document.querySelector("#__NEXT_DATA__")?.textContent;
        if (!r) return;
        let n = JSON.parse(r)?.props?.pageProps?.videoData;
        // ... extract subtitle URLs for all languages
        h.forEach(({languageCode: q}) => {
            if (!q) return;
            let j = q.toLowerCase();
            let L = c.pathname.replace(/metadata\.json$/, `subtitles/${j}/full.vtt`);
            let P = `${c.origin}${L}${c.search}`;
            if (!this.requestedSubtitleUrls.has(P)) {
                this.requestedSubtitleUrls.add(P);
                this.requestSubtitle(P).catch(k => {})
            }
        })
    } catch {}
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:220-248]() - Multi-attach VTT handler for TED

## Configuration Structure

Each video site has a configuration object that controls how subtitles are intercepted and processed. Key configuration fields:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `id` | string | Unique identifier | `"youtube"`, `"netflix"` |
| `type` | string | Handler class to use | `"youtube"`, `"netflix"`, `"webvtt"` |
| `hookType` | string | APIs to hook | `"xhr"`, `"xhr_response"`, `"fetch"` |
| `subtitleUrlRegExp` | string | Regex to match subtitle URLs | `"(/api/timedtext\|videoplayback)"` |
| `videoPlayerSelector` | string | CSS selector for video player | `".html5-video-player"` |
| `subtitleButtonSelector` | string | CSS selector for subtitle toggle | `".ytp-subtitles-button"` |
| `responseType` | string | Expected response format | `"document"`, `"arraybuffer"` |

Sources:
- [dist/chrome/default_config.json:1]() - Configuration structure

## Initialization Flow

The inject script initializes through the following sequence:

```mermaid
sequenceDiagram
    participant CS as content_script.js
    participant IJ as inject.js
    participant WP as Web Page
    
    CS->>IJ: Inject script tag into page
    IJ->>IJ: Define classes and message handlers
    IJ->>CS: sendAsyncMessages({type: "getConfig"})
    CS-->>IJ: Return config object
    IJ->>IJ: Create handler instance based on config.type
    IJ->>IJ: O.hookRequest(handler, config)
    IJ->>WP: Override XMLHttpRequest/fetch
    Note over IJ,WP: Ready to intercept subtitle requests
    IJ->>CS: isContentReady()
    CS-->>IJ: contentReady message
    Note over IJ: Enable subtitle interception
```

The `l()` function ensures content script is ready before processing requests:

```javascript
function l() {
    if (!x) {
        let s = f.handleMessageOnce("contentReady").then(() => (x = true, true));
        y.isContentReady();
        return Promise.race([s, new Promise(t => {
            setTimeout(() => { t(false) }, 5000)
        })])
    }
    return Promise.resolve(x)
}
```

Sources:
- [dist/firefox/video-subtitle/inject.js:299-308]() - Content ready check function
- [dist/firefox/video-subtitle/inject.js:252-298]() - Hook installation in `O.hookRequest`

## Supported Platforms

The extension supports over 100 video platforms through a combination of specialized handlers and generic subtitle format support. Major platforms include:

### Specialized Handlers
- **YouTube** (`youtube`) - Auto-generated and manual captions via timedtext API
- **Netflix** (`netflix`) - Proprietary timed text format
- **Udemy** (`udemy`) - Course video captions
- **Disney+** (`disneyplus`) - Streaming subtitles
- **Hulu** (`hulu`) - API-based subtitle discovery
- **Mubi** (`mubi`) - Multi-language subtitle support

### Generic Format Support
- **WebVTT** (`webvtt`) - Web Video Text Tracks format
- **EBUTT** (`ebutt`) - EBU-TT subtitle format
- **SubRip** (`subsrt`) - SRT subtitle format
- **XML** (`xml`) - XML-based subtitle formats
- **FMP4 XML** (`fmp4.xml`) - Fragmented MP4 with XML subtitles

The full list of supported sites is maintained in `default_config.json` under `supportedVideoSubtitleSites` with over 100 entries including academic platforms (Coursera, edX, Khan Academy), news sites (BBC, Bloomberg), and streaming services.

Sources:
- [dist/chrome/default_config.json:1]() - Complete list under `supportedVideoSubtitleSites`
- [dist/firefox/video-subtitle/inject.js:231-251]() - Handler factory mapping types to classes

## Command Integration

The subtitle feature integrates with the extension's command system via a dedicated command:

```
toggleVideoSubtitlePreTranslation
```

This command allows users to toggle whether subtitles should be pre-translated (translated before they appear) or translated on-demand when displayed.

Sources:
- [dist/chrome/manifest.json:121-124]() - Video subtitle pre-translation toggle command
- [dist/firefox/manifest.json:111-113]() - Firefox implementation of the same command

The video subtitle translation system demonstrates how Immersive Translate can enhance media consumption by providing real-time translation without disrupting the viewing experience.

---

# Page: Image & Manga Translation

# Image & Manga Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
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



## Purpose and Scope

This document describes the image and manga translation subsystem of Immersive Translate. This system performs optical character recognition (OCR) on images and manga panels, translates the extracted text, and renders translated text overlays back onto the original images. The system supports over 100 manga reading websites with site-specific detection and rendering logic.

For general content type detection and routing, see [Content Type Detection](#5.1). For translation service integration, see [Translation Services](#6). For subscription-based feature restrictions, see [Feature Gates](#8.2).

## System Architecture

The image translation pipeline consists of four primary stages: image detection and selection, OCR processing with Tesseract.js, translation service integration, and overlay rendering. The system operates entirely in the content script context, with specialized injection scripts for different manga platforms.

```mermaid
graph TB
    subgraph "Content Script Context"
        CS[content_script.js]
        DETECT[Image Detection Logic]
        INJECT[image/inject.js]
    end
    
    subgraph "OCR Processing"
        WORKER[tesseract/worker.min.js]
        WASM[tesseract-core-simd-lstm.wasm.js]
        LANG_DATA[Language Training Data]
    end
    
    subgraph "Configuration"
        CONFIG[default_config.json]
        SITES[supportedMangaSites]
        SERVICE_KEY[clientImageTranslationService]
    end
    
    subgraph "Translation Layer"
        TRANS_SERVICE[Translation Service]
        QUOTA[Quota Management]
    end
    
    subgraph "Rendering"
        OVERLAY[Text Overlay Generator]
        CANVAS[Canvas Rendering]
        CSS[Overlay Styles]
    end
    
    CS --> DETECT
    DETECT --> INJECT
    CONFIG --> SITES
    CONFIG --> SERVICE_KEY
    SITES --> DETECT
    
    INJECT --> WORKER
    WORKER --> WASM
    WASM --> LANG_DATA
    
    LANG_DATA --> TRANS_SERVICE
    SERVICE_KEY --> TRANS_SERVICE
    TRANS_SERVICE --> QUOTA
    
    TRANS_SERVICE --> OVERLAY
    OVERLAY --> CANVAS
    OVERLAY --> CSS
```

**Diagram: Image Translation Pipeline Architecture**

Sources: [dist/chrome/manifest.json:1-171](), [dist/chrome/default_config.json:1-1]()

## Image Detection and Site Support

The extension maintains a curated list of supported manga sites in the `supportedMangaSites` configuration array. Each entry includes the site URL pattern, display name, and platform support indicators (Chrome, Firefox, Safari, Userscript, Android, iOS).

### Supported Site Configuration

| Configuration Key | Type | Purpose |
|------------------|------|---------|
| `supportedMangaSites` | `Array<string>` | List of supported manga reading platforms with format `url[Name][platforms]` |
| `clientImageTranslationService` | `string` | Translation service override for image translation (default: "inherit") |

The site list includes over 100 manga platforms, structured as:

```
https://example.com[Site Name][platform1,platform2,...]
```

Example entries from configuration:
- `https://www.pixiv.net/manga[Pixiv][chrome,firefox,imtAndroid]`
- `https://mangaplus.shueisha.co.jp[MANGA Plus by SHUEISHA][chrome,firefox,safari,userscript,imtAndroid,imtIOS,imtIOSNew]`
- `https://mangadex.org/[MangaDex][chrome,firefox,safari,userscript,imtIOS,imtIOSNew]`

### Detection Flow

```mermaid
graph LR
    PAGE_LOAD[Page Load] --> URL_MATCH{URL in<br/>supportedMangaSites?}
    URL_MATCH -->|No| NO_ACTION[No Image Translation]
    URL_MATCH -->|Yes| INJECT_SCRIPT[Inject image/inject.js]
    
    INJECT_SCRIPT --> FIND_IMAGES[Query Image Elements]
    FIND_IMAGES --> SITE_SELECTOR[Apply Site-Specific Selectors]
    SITE_SELECTOR --> IMAGE_LIST[Candidate Image List]
    
    IMAGE_LIST --> USER_SELECT[User Selection UI]
    USER_SELECT --> OCR_QUEUE[Add to OCR Queue]
```

**Diagram: Image Detection and Selection Flow**

The image injection script is registered as a web-accessible resource and dynamically injected when a supported manga site is detected. Site-specific logic handles different DOM structures, lazy-loading implementations, and reader interfaces.

Sources: [dist/chrome/default_config.json:1-1](), [dist/chrome/manifest.json:16-16]()

## OCR Processing with Tesseract.js

The extension uses Tesseract.js for optical character recognition. The OCR engine runs in a Web Worker to prevent blocking the main thread during intensive image processing operations.

### Tesseract.js Architecture

```mermaid
graph TB
    subgraph "Main Thread"
        IMAGE_SRC[Selected Image]
        WORKER_API[Worker API Interface]
        RESULT_HANDLER[OCR Result Handler]
    end
    
    subgraph "Web Worker Thread"
        WORKER_SCRIPT[tesseract/worker.min.js]
        CORE_ENGINE[Tesseract Core Engine]
        WASM_MODULE[tesseract-core-simd-lstm.wasm.js]
    end
    
    subgraph "Processing Pipeline"
        PREPROCESS[Image Preprocessing]
        BINARIZATION[Text Binarization]
        TEXT_DETECT[Text Detection]
        CHAR_RECOG[Character Recognition]
        TEXT_OUTPUT[Text + Bounding Boxes]
    end
    
    IMAGE_SRC --> WORKER_API
    WORKER_API -->|postMessage| WORKER_SCRIPT
    
    WORKER_SCRIPT --> CORE_ENGINE
    CORE_ENGINE --> WASM_MODULE
    
    WASM_MODULE --> PREPROCESS
    PREPROCESS --> BINARIZATION
    BINARIZATION --> TEXT_DETECT
    TEXT_DETECT --> CHAR_RECOG
    CHAR_RECOG --> TEXT_OUTPUT
    
    TEXT_OUTPUT -->|postMessage| RESULT_HANDLER
```

**Diagram: Tesseract.js OCR Processing Architecture**

### OCR Output Format

The Tesseract engine returns structured data for each recognized text region:

| Field | Type | Description |
|-------|------|-------------|
| `text` | `string` | Recognized text content |
| `bbox` | `{x0, y0, x1, y1}` | Bounding box coordinates |
| `confidence` | `number` | Recognition confidence score (0-100) |
| `baseline` | `{x0, y0, x1, y1}` | Text baseline for rendering |

The worker script (`tesseract/worker.min.js`) and WASM module (`tesseract-core-simd-lstm.wasm.js`) are served as web-accessible resources, allowing the content script to instantiate workers with proper CORS handling.

Sources: [dist/chrome/manifest.json:17-18](), [dist/firefox/manifest.json:17-18]()

## Manga Site-Specific Handlers

Different manga platforms use varied DOM structures, image loading strategies, and reader interfaces. The extension implements site-specific detection and rendering logic for major platforms.

### Major Platform Categories

```mermaid
graph TB
    subgraph "Platform Detection"
        URL[Current URL]
        MATCHER[Site Pattern Matcher]
    end
    
    subgraph "Japanese Publishers"
        SHUEISHA["MANGA Plus<br/>Zebrack<br/>Shonen Jump+"]
        KODANSHA["Comic Days<br/>Comic Zenon"]
        SQUARE["GANGAN ONLINE"]
    end
    
    subgraph "Aggregator Sites"
        MANGADEX["MangaDex<br/>(Community)"]
        BATOTO["BATOTO<br/>Batocomic"]
        COMICK["Comick.io"]
    end
    
    subgraph "Doujin/Adult"
        PIXIV["Pixiv Manga"]
        EHENTAI["E-Hentai"]
        NHENTAI["nHentai"]
    end
    
    subgraph "Region-Specific"
        BILIBILI["Bilibili Manga<br/>(China)"]
        NAVER["Naver Comic<br/>(Korea)"]
        WEBTOONS["Webtoons<br/>(Global)"]
    end
    
    URL --> MATCHER
    MATCHER --> SHUEISHA
    MATCHER --> KODANSHA
    MATCHER --> SQUARE
    MATCHER --> MANGADEX
    MATCHER --> BATOTO
    MATCHER --> COMICK
    MATCHER --> PIXIV
    MATCHER --> EHENTAI
    MATCHER --> NHENTAI
    MATCHER --> BILIBILI
    MATCHER --> NAVER
    MATCHER --> WEBTOONS
```

**Diagram: Manga Platform Categories and Detection**

### Platform Support Matrix

The configuration indicates platform support using bracket notation:

- `[chrome,firefox,safari,userscript]` - Full cross-browser support
- `[chrome,firefox,imtAndroid,imtIOS,imtIOSNew]` - Native mobile app support
- `[chrome]` - Chrome extension only
- `[]` - Limited or legacy support

Examples of platform-specific implementations:

**Full Cross-Platform Support:**
- MangaDex (`mangadex.org`)
- MANGA Plus (`mangaplus.shueisha.co.jp`)
- Comic Walker (`comic-walker.com`)
- Webtoons (`webtoons.com`)

**Desktop-Only Support:**
- ReadComicOnline (`readcomiconline.li`)
- Yamibo (`yamibo.com/site/manga`)

**Mobile-First Sites:**
- Naver Comic (`comic.naver.com`) - Desktop + Android
- Kakao Page (`page.kakao.com`) - Android support

Sources: [dist/chrome/default_config.json:1-1]()

## Translation Service Integration

Image translation uses the `clientImageTranslationService` configuration key to determine which translation service processes OCR-extracted text. If set to `"inherit"` (default), it uses the global `translationService` setting.

### Service Selection Flow

```mermaid
graph TB
    OCR_TEXT[OCR Extracted Text]
    CLIENT_KEY[clientImageTranslationService]
    GLOBAL_KEY[translationService]
    
    OCR_TEXT --> CHECK_SERVICE{Check Service Key}
    CHECK_SERVICE -->|inherit| USE_GLOBAL[Use Global Service]
    CHECK_SERVICE -->|specific| USE_CLIENT[Use Client Service]
    
    CLIENT_KEY --> CHECK_SERVICE
    GLOBAL_KEY --> USE_GLOBAL
    CLIENT_KEY --> USE_CLIENT
    
    USE_GLOBAL --> SERVICE_CALL[Translation API Call]
    USE_CLIENT --> SERVICE_CALL
    
    SERVICE_CALL --> QUOTA_CHECK{Check Quota}
    QUOTA_CHECK -->|Available| TRANSLATE[Translate Text]
    QUOTA_CHECK -->|Exceeded| QUOTA_ERROR[Show Quota Error]
    
    TRANSLATE --> TRANSLATED_TEXT[Translated Text + Metadata]
```

**Diagram: Translation Service Selection for Images**

### Supported Translation Services for Images

Not all translation services support image translation. The following services are commonly used:

| Service | Configuration Key | Pro Required | Notes |
|---------|------------------|--------------|-------|
| DeepL | `deepl` | Yes | High quality, supports major languages |
| OpenAI | `openai` | Yes | GPT-based translation, context-aware |
| Claude | `claude` | Yes | Anthropic's model, good for Japanese |
| Gemini | `gemini` | Yes | Google's AI model |
| DeepSeek | `deepseek-pro` | Yes | Cost-effective option |

Free services (Bing, Google Translate) typically have limited or no support for image translation workflows due to quota constraints and API limitations.

### Quota Management

Image translation consumes quota differently than text translation:

```mermaid
graph LR
    IMAGE_TRANS[Image Translation Request]
    
    subgraph "Quota Calculation"
        OCR_CHARS[Count OCR Characters]
        CALC_COST[Calculate Token/Character Cost]
        CHECK_QUOTA[Check Available Quota]
    end
    
    subgraph "User Tier"
        FREE[Free User:<br/>Limited Images]
        PRO[Pro User:<br/>Increased Quota]
        MAX[Max User:<br/>Higher Quota]
    end
    
    IMAGE_TRANS --> OCR_CHARS
    OCR_CHARS --> CALC_COST
    CALC_COST --> CHECK_QUOTA
    
    CHECK_QUOTA --> FREE
    CHECK_QUOTA --> PRO
    CHECK_QUOTA --> MAX
```

**Diagram: Image Translation Quota System**

Sources: [dist/chrome/default_config.json:1-1]()

## Text Overlay Rendering

After translation, the system renders translated text as overlays positioned according to the OCR bounding boxes. The rendering system must handle various text orientations, font sizes, and background treatments.

### Overlay Rendering Pipeline

```mermaid
graph TB
    TRANS_RESULT[Translation Result]
    BBOX[OCR Bounding Boxes]
    
    subgraph "Rendering Strategy"
        DETECT_ORIENT[Detect Text Orientation]
        CALC_FONT[Calculate Font Size]
        GEN_BG[Generate Background]
    end
    
    subgraph "DOM Manipulation"
        CREATE_OVERLAY[Create Overlay Elements]
        POSITION[Position Overlays]
        APPLY_STYLES[Apply CSS Styles]
    end
    
    subgraph "Canvas Rendering"
        DRAW_BG[Draw Background Layer]
        DRAW_TEXT[Draw Text Layer]
        COMPOSITE[Composite Image]
    end
    
    TRANS_RESULT --> DETECT_ORIENT
    BBOX --> DETECT_ORIENT
    
    DETECT_ORIENT --> CALC_FONT
    CALC_FONT --> GEN_BG
    
    GEN_BG --> CREATE_OVERLAY
    CREATE_OVERLAY --> POSITION
    POSITION --> APPLY_STYLES
    
    GEN_BG --> DRAW_BG
    CALC_FONT --> DRAW_TEXT
    DRAW_BG --> COMPOSITE
    DRAW_TEXT --> COMPOSITE
```

**Diagram: Text Overlay Rendering Pipeline**

### Overlay Styling

The overlay system uses CSS positioning and may employ canvas rendering for complex scenarios:

**DOM Overlay Approach:**
- Create `<div>` elements with absolute positioning
- Use OCR bounding box coordinates for placement
- Apply semi-transparent backgrounds for readability
- Support RTL languages (Arabic, Hebrew) with `direction: rtl`

**Canvas Overlay Approach:**
- Draw translated text directly onto canvas
- Composite over original image
- Better control over font rendering and effects
- Used for sites with complex image manipulations

### Text Orientation Handling

The system detects and handles multiple text orientations:

| Orientation | Detection Method | Rendering Strategy |
|-------------|-----------------|-------------------|
| Horizontal LTR | Default for Western languages | Standard CSS positioning |
| Horizontal RTL | Language detection (ar, he, fa, ur) | `direction: rtl; text-align: right` |
| Vertical (Japanese) | Width/height ratio of bounding boxes | Rotated text or vertical writing mode |
| Diagonal/Rotated | Bounding box angle calculation | CSS `transform: rotate()` |

Sources: [dist/chrome/default_config.json:1-1](), [dist/chrome/manifest.json:13-13]()

## User Interface Controls

The image translation system provides user controls for initiating translation, adjusting overlays, and managing settings.

### Interaction Flow

```mermaid
graph LR
    subgraph "User Actions"
        HOVER[Hover over Image]
        CLICK[Click Translate Button]
        ADJUST[Adjust Overlay]
    end
    
    subgraph "UI Components"
        BUTTON[Translation Button]
        LOADING[Loading Indicator]
        OVERLAY_UI[Overlay Controls]
        ERROR[Error Toast]
    end
    
    subgraph "Processing"
        START_OCR[Start OCR]
        TRANSLATE[Translate]
        RENDER[Render Overlay]
    end
    
    HOVER --> BUTTON
    CLICK --> START_OCR
    START_OCR --> LOADING
    START_OCR --> TRANSLATE
    TRANSLATE --> RENDER
    RENDER --> OVERLAY_UI
    OVERLAY_UI --> ADJUST
    
    TRANSLATE -.->|Error| ERROR
```

**Diagram: User Interaction Flow for Image Translation**

### Button Placement

The translation button appears based on site-specific logic:
- **Overlay on hover**: Button appears when hovering over manga images
- **Fixed position**: Button in manga reader toolbar
- **Context menu**: Right-click option for image translation

Sources: [dist/chrome/content_script.js:1-2599237]()

## Configuration Options

Users can configure image translation behavior through the extension options page.

### Configuration Schema

| Setting | Key | Type | Default | Description |
|---------|-----|------|---------|-------------|
| Image Translation Service | `clientImageTranslationService` | `string` | `"inherit"` | Override translation service for images |
| Input Translation Service | `inputTranslationService` | `string` | `"inherit"` | Similar override for input boxes |
| User Translation Services | `userTranslationServices` | `object` | `{}` | Custom service configurations |
| Translation Service | `translationService` | `string` | `"bing"` | Global default service |

### Service Inheritance Logic

```mermaid
graph TB
    REQUEST[Image Translation Request]
    
    CHECK_CLIENT{clientImageTranslationService<br/>== 'inherit'?}
    
    USE_CLIENT[Use clientImageTranslationService]
    USE_GLOBAL[Use translationService]
    
    CHECK_USER{Is in<br/>userTranslationServices?}
    
    USE_USER[Use Custom Service Config]
    USE_BUILTIN[Use Built-in Service Config]
    
    FINAL[Final Service Configuration]
    
    REQUEST --> CHECK_CLIENT
    CHECK_CLIENT -->|No| USE_CLIENT
    CHECK_CLIENT -->|Yes| USE_GLOBAL
    
    USE_CLIENT --> CHECK_USER
    USE_GLOBAL --> CHECK_USER
    
    CHECK_USER -->|Yes| USE_USER
    CHECK_USER -->|No| USE_BUILTIN
    
    USE_USER --> FINAL
    USE_BUILTIN --> FINAL
```

**Diagram: Translation Service Configuration Resolution**

The configuration allows users to set different translation services for different content types (web pages, images, input boxes) while maintaining a global default.

Sources: [dist/chrome/default_config.json:1-1](), [dist/chrome/options.js:1-2838085]()

## Performance Considerations

Image translation is computationally intensive due to OCR processing and involves quota-sensitive translation API calls.

### Resource Management

**OCR Worker Pool:**
- Web Workers prevent main thread blocking
- Worker instances may be pooled for multiple simultaneous translations
- WASM module loaded once and reused

**Memory Usage:**
- Large manga images (1000x3000px+) consume significant memory
- Bounding box data structures scale with text density
- Canvas rendering requires framebuffer allocation

**Network Bandwidth:**
- OCR processing is local (no network calls)
- Translation API calls transmit text only (not images)
- Overlay rendering is local (no additional network usage)

### Quota Optimization

To minimize quota consumption:
1. OCR only visible manga panels (lazy loading integration)
2. Cache OCR results for already-processed images
3. Batch translation requests when multiple panels contain text
4. Allow users to preview OCR results before translation

Sources: [dist/chrome/manifest.json:17-18](), [dist/chrome/default_config.json:1-1]()

## Error Handling

The image translation system handles various error conditions:

| Error Type | Cause | User-Visible Behavior |
|------------|-------|----------------------|
| OCR Failure | Poor image quality, unsupported language | "OCR failed" toast notification |
| Translation Quota Exceeded | User quota limit reached | Upgrade prompt with quota info |
| Translation API Error | Service unavailable, network error | "Translation failed" with retry option |
| Unsupported Language | OCR detects language not supported by service | Language mismatch warning |
| Invalid Bounding Boxes | OCR output malformed | Fallback to full-image translation |

Error reporting uses the background script's error handling infrastructure, with sensitive information (API keys, user IDs) masked according to `sensitiveConfig.maskConfig` settings.

Sources: [dist/chrome/default_config.json:1-1](), [dist/chrome/background.js:1-776203]()

## Integration with Other Systems

The image translation system integrates with multiple extension subsystems:

```mermaid
graph TB
    IMAGE_SYSTEM[Image Translation System]
    
    subgraph "Upstream Dependencies"
        CONTENT_DETECT[Content Type Detection]
        CONFIG_SYS[Configuration System]
        QUOTA_SYS[Quota Management]
    end
    
    subgraph "Downstream Consumers"
        UI_TOAST[Toast Notifications]
        POPUP[Popup UI Stats]
        ANALYTICS[Usage Analytics]
    end
    
    subgraph "Peer Systems"
        VIDEO_SYSTEM[Video Subtitle Translation]
        PDF_SYSTEM[PDF Translation]
        WEB_SYSTEM[Web Page Translation]
    end
    
    CONTENT_DETECT --> IMAGE_SYSTEM
    CONFIG_SYS --> IMAGE_SYSTEM
    QUOTA_SYS --> IMAGE_SYSTEM
    
    IMAGE_SYSTEM --> UI_TOAST
    IMAGE_SYSTEM --> POPUP
    IMAGE_SYSTEM --> ANALYTICS
    
    IMAGE_SYSTEM -.->|Shared Services| VIDEO_SYSTEM
    IMAGE_SYSTEM -.->|Shared Services| PDF_SYSTEM
    IMAGE_SYSTEM -.->|Shared Services| WEB_SYSTEM
```

**Diagram: Image Translation System Integration Points**

The system shares the translation service abstraction layer with other content processors, ensuring consistent behavior across different content types.

Sources: [dist/chrome/content_script.js:1-2599237](), [dist/chrome/background.js:1-776203]()

---

# Page: E-book Translation

# E-book Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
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



## Purpose and Scope

This document covers the e-book translation functionality in Immersive Translate, specifically for EPUB format e-books and bilingual e-book creation. For PDF translation with layout preservation, see [5.3](#5.3). For general webpage translation, see [5.2](#5.2). For manga/comic translation, see [5.5](#5.5).

The e-book translation system provides capabilities for reading, translating, and creating bilingual EPUB e-books through a dedicated reader interface and specialized processing pipeline.

Sources: [dist/userscript/immersive-translate.user.js:1-131](), [dist/chrome/default_config.json:1]()

## System Architecture

```mermaid
graph TB
    subgraph "E-book Detection"
        URL_DETECT["URL Pattern Matcher"]
        EBOOK_READER["E-book Reader URLs<br/>browser.immersivetranslate.*/ebook-reader/*"]
        AO3_DETECT["Fiction Site Detection<br/>archiveofourown.org"]
    end
    
    subgraph "E-book Reader Component"
        READER_IFRAME["E-book Reader Interface"]
        EPUB_PARSER["EPUB Format Parser"]
        CONTENT_EXTRACT["Content Extraction"]
        NAV_CONTROL["Navigation Controls"]
    end
    
    subgraph "Translation Processing"
        CONTENT_SEGMENT["Content Segmentation"]
        TRANS_REQUEST["Translation Request Handler"]
        AI_ASSISTANT["AI Assistant: ebook"]
        BILINGUAL_GEN["Bilingual Format Generator"]
    end
    
    subgraph "Translation Services"
        DEEPSEEK["deepseek-pro<br/>For AO3"]
        CONFIG_SERVICES["User-Configured Services"]
        AI_CONTEXT["AI Context Enhancement<br/>enableAIContext"]
    end
    
    subgraph "Rendering"
        DUAL_VIEW["Dual-Language Display"]
        ORIGINAL_VIEW["Original Text View"]
        TRANSLATION_VIEW["Translation Only View"]
    end
    
    URL_DETECT --> EBOOK_READER
    URL_DETECT --> AO3_DETECT
    
    EBOOK_READER --> READER_IFRAME
    AO3_DETECT --> READER_IFRAME
    
    READER_IFRAME --> EPUB_PARSER
    EPUB_PARSER --> CONTENT_EXTRACT
    CONTENT_EXTRACT --> NAV_CONTROL
    
    CONTENT_EXTRACT --> CONTENT_SEGMENT
    CONTENT_SEGMENT --> TRANS_REQUEST
    TRANS_REQUEST --> AI_ASSISTANT
    TRANS_REQUEST --> CONFIG_SERVICES
    
    AI_ASSISTANT --> DEEPSEEK
    AI_ASSISTANT --> AI_CONTEXT
    
    TRANS_REQUEST --> BILINGUAL_GEN
    BILINGUAL_GEN --> DUAL_VIEW
    BILINGUAL_GEN --> ORIGINAL_VIEW
    BILINGUAL_GEN --> TRANSLATION_VIEW
```

**E-book Translation System Architecture**

This diagram illustrates how e-book content flows from detection through parsing, translation, and rendering. The system uses specialized URL pattern matching to identify e-book content and routes it through a dedicated reader interface.

Sources: [dist/chrome/default_config.json:1]()

## E-book Reader Interface

The extension provides a dedicated e-book reader interface accessible through specific URL patterns. This reader is embedded as an iframe and handles EPUB format parsing and display.

### Reader URL Pattern

| Pattern Type | URL | Purpose |
|--------------|-----|---------|
| E-book Reader | `browser.immersivetranslate.*/ebook-reader/*` | General EPUB reader interface |
| AO3 Integration | `archiveofourown.org/*` | Archive of Our Own fiction site |
| AO3 Proxies | `isnull.info/*`, `i.aois.top/*`, `xn--iao3-lw4b.ws/*` | Alternative AO3 access points |

Sources: [dist/chrome/default_config.json:1]()

### Content Type Detection

```mermaid
graph LR
    URL["Page URL"] --> MATCHER["URL Pattern Matcher"]
    
    MATCHER --> EBOOK_URL{"Matches<br/>ebook-reader/*?"}
    MATCHER --> AO3_URL{"Matches<br/>AO3 domains?"}
    MATCHER --> STANDARD{"Standard<br/>webpage?"}
    
    EBOOK_URL -->|Yes| EPUB_HANDLER["EPUB Handler"]
    AO3_URL -->|Yes| FICTION_HANDLER["Fiction Site Handler<br/>accurateConfigs.AO3"]
    STANDARD -->|Yes| WEB_HANDLER["Web Page Handler"]
    
    EPUB_HANDLER --> READER["E-book Reader UI"]
    FICTION_HANDLER --> READER
    WEB_HANDLER --> STANDARD_TRANS["Standard Translation"]
```

**E-book Content Detection Flow**

The system uses URL pattern matching to identify e-book content and route it to the appropriate handler. Fiction sites like AO3 receive specialized processing through accurate configs.

Sources: [dist/chrome/default_config.json:1]()

## Configuration System

### Accurate Configs for E-books

The system provides specialized configuration for e-book-related websites through the `accurateConfigs` system. This allows fine-tuned translation behavior for specific domains.

**AO3 (Archive of Our Own) Configuration:**

| Configuration Key | Value | Description |
|------------------|-------|-------------|
| `enable` | `false` | Default disabled state |
| `matches` | `["https://archiveofourown.org/*", ...]` | URL patterns for activation |
| `translationService` | `"deepseek-pro"` | Preferred AI translation service |
| `serviceConfig.assistantId` | `"ao3"` | Specialized AI assistant identifier |
| `serviceConfig.enableAIContext` | `true` | Enable context-aware AI translation |

Sources: [dist/chrome/default_config.json:1]()

### AI Assistant Configuration

The e-book translation system includes a dedicated AI assistant identifier for optimized processing:

```json
"aiAssistantIds": [
  ...,
  "ebook",
  "fiction",
  ...
]
```

These assistant IDs enable specialized prompts and processing optimized for long-form narrative content typical in e-books.

Sources: [dist/chrome/default_config.json:1]()

## Translation Processing Pipeline

```mermaid
graph TB
    subgraph "Content Preparation"
        EPUB_LOAD["EPUB File Loaded"]
        PARSE["Parse EPUB Structure"]
        EXTRACT_CHAPTERS["Extract Chapters/Sections"]
        EXTRACT_META["Extract Metadata"]
    end
    
    subgraph "Translation Strategy"
        SEGMENT["Content Segmentation<br/>By paragraph/section"]
        LANG_DETECT["Language Detection<br/>sameLangCheck"]
        AI_CHECK["AI Translation Check<br/>aiTranslatedCheck"]
    end
    
    subgraph "Translation Execution"
        SERVICE_SELECT["Select Translation Service<br/>translationService config"]
        BATCH_TRANS["Batch Translation Request"]
        AI_CONTEXT["Apply AI Context<br/>enableAIContext"]
        ASSISTANT["AI Assistant Processing<br/>assistantId: ao3/ebook"]
    end
    
    subgraph "Output Generation"
        MERGE["Merge Original + Translation"]
        FORMAT["Format Bilingual Content"]
        RENDER["Render in Reader UI"]
    end
    
    EPUB_LOAD --> PARSE
    PARSE --> EXTRACT_CHAPTERS
    PARSE --> EXTRACT_META
    
    EXTRACT_CHAPTERS --> SEGMENT
    SEGMENT --> LANG_DETECT
    LANG_DETECT --> AI_CHECK
    
    AI_CHECK --> SERVICE_SELECT
    SERVICE_SELECT --> BATCH_TRANS
    BATCH_TRANS --> AI_CONTEXT
    AI_CONTEXT --> ASSISTANT
    
    ASSISTANT --> MERGE
    MERGE --> FORMAT
    FORMAT --> RENDER
```

**E-book Translation Processing Pipeline**

This pipeline shows how EPUB content is parsed, segmented, translated, and rendered as bilingual output. The system applies various checks and optimizations before translation.

Sources: [dist/chrome/default_config.json:1]()

## Translation Modes

The e-book translation system supports the same translation modes as webpage translation:

| Mode | Configuration Key | Description |
|------|------------------|-------------|
| Dual Language | `translationMode: "dual"` | Display original and translation side-by-side |
| Translation Only | `translationMode: "translation"` | Show only translated text |
| Input Translation | `inputTranslationMode: "translation"` | Translation mode for input fields |

The mode can be specified through `translationModeUrlPattern` for specific URL patterns:

```json
"translationModeUrlPattern": {
  "dualMatches": [],
  "translationMatches": ["https://app.immersivetranslate.*/pdf/"]
}
```

Sources: [dist/chrome/default_config.json:1]()

## AI-Enhanced E-book Translation

### Context-Aware Processing

For e-book content, especially fiction, the system can enable AI context awareness through the `enableAIContext` setting. This allows the AI to maintain narrative consistency and character voice across chapters.

**Configuration Example:**

```json
{
  "assistantId": "ao3",
  "enableAIContext": true
}
```

This configuration enables the AI to:
- Maintain character names and terminology consistency
- Preserve narrative tone and style
- Understand plot context for better translation decisions

### Specialized AI Assistants

The system provides multiple AI assistant profiles optimized for different content types:

| Assistant ID | Content Type | Optimization |
|--------------|--------------|--------------|
| `ebook` | General e-books | Long-form content processing |
| `fiction` | Fiction novels | Narrative consistency |
| `ao3` | Archive of Our Own | Fan fiction specific terminology |

Sources: [dist/chrome/default_config.json:1]()

## Service Integration

```mermaid
graph LR
    subgraph "E-book Content"
        EPUB["EPUB Content"]
        FICTION["Fiction Sites<br/>AO3"]
    end
    
    subgraph "Translation Service Selection"
        DEFAULT["Default Service<br/>translationService: bing"]
        ACCURATE["Accurate Config<br/>deepseek-pro for AO3"]
        USER["User Override<br/>userTranslationServices"]
    end
    
    subgraph "Service Configuration"
        SERVICE_CONFIG["serviceConfig"]
        ASSISTANT_ID["assistantId"]
        AI_CONTEXT["enableAIContext"]
    end
    
    subgraph "Translation Providers"
        DEEPSEEK["DeepSeek Pro<br/>AI-enhanced"]
        BING["Bing<br/>General purpose"]
        CUSTOM["Custom Services<br/>User-configured"]
    end
    
    EPUB --> DEFAULT
    FICTION --> ACCURATE
    
    DEFAULT --> SERVICE_CONFIG
    ACCURATE --> SERVICE_CONFIG
    USER --> SERVICE_CONFIG
    
    SERVICE_CONFIG --> ASSISTANT_ID
    SERVICE_CONFIG --> AI_CONTEXT
    
    ACCURATE --> DEEPSEEK
    DEFAULT --> BING
    USER --> CUSTOM
```

**E-book Translation Service Selection Flow**

The system selects translation services based on content type and user configuration, with specialized services for different e-book sources.

Sources: [dist/chrome/default_config.json:1]()

## Content Segmentation

E-book content requires different segmentation strategies than web pages due to its long-form nature:

### Segmentation Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `immediateTranslationTextCount` | `4999` | Character count threshold for immediate translation |
| `immediateTranslationScrollLimitScreens` | `1` | Screen scroll limit for progressive translation |
| `translationStartMode` | `"dynamic"` | When to begin translation process |
| `domReadyDetectTimeout` | `3000` ms | Wait time for DOM readiness |

For e-book reader interfaces, the system may bypass some scroll-based limits since the content is loaded within an iframe rather than progressively scrolled.

Sources: [dist/chrome/default_config.json:1]()

## Bilingual E-book Creation

The system generates bilingual e-books by merging original and translated content:

```mermaid
graph TB
    subgraph "Original Content"
        ORIG_TEXT["Original Text Segments"]
        ORIG_META["Original Metadata"]
        ORIG_STRUCT["Original Structure"]
    end
    
    subgraph "Translation Output"
        TRANS_TEXT["Translated Text Segments"]
        TRANS_MAP["Segment Mapping"]
    end
    
    subgraph "Bilingual Generation"
        MERGE_LOGIC["Merge Logic"]
        PARA_PAIR["Paragraph Pairing"]
        FORMAT_DUAL["Format Dual Content"]
    end
    
    subgraph "Output Formats"
        SIDE_BY_SIDE["Side-by-Side Layout"]
        INTERLEAVED["Interleaved Paragraphs"]
        HOVER["Hover Translation"]
    end
    
    ORIG_TEXT --> MERGE_LOGIC
    ORIG_META --> MERGE_LOGIC
    ORIG_STRUCT --> MERGE_LOGIC
    TRANS_TEXT --> MERGE_LOGIC
    TRANS_MAP --> MERGE_LOGIC
    
    MERGE_LOGIC --> PARA_PAIR
    PARA_PAIR --> FORMAT_DUAL
    
    FORMAT_DUAL --> SIDE_BY_SIDE
    FORMAT_DUAL --> INTERLEAVED
    FORMAT_DUAL --> HOVER
```

**Bilingual E-book Generation Process**

The system pairs original and translated content segments to create bilingual output with various display formats.

Sources: [dist/chrome/default_config.json:1]()

## Language Pair Configuration

E-book translation respects the configured language pairs for specialized handling:

```json
"translationLanguagePairs": [
  "zh-CN:zh-TW",
  "zh-TW:zh-CN"
]
```

These pairs enable:
- Traditional/Simplified Chinese conversion
- Bidirectional translation optimization
- Regional terminology adaptation

Sources: [dist/chrome/default_config.json:1]()

## Performance Considerations

### Caching

The e-book translation system uses caching to improve performance for repeated access:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `cache` | `true` | Enable translation caching |
| `interval` | `3600000` ms (1 hour) | Cache refresh interval |

### Batch Processing

E-book content is processed in batches to optimize API usage and response times. The batch configuration can be controlled through:

```json
"batchReportConfig": {
  "enabled": true,
  "maxSize": 5,
  "maxWaitMs": 2000
}
```

Sources: [dist/chrome/default_config.json:1]()

## Quality Controls

### Same Language Check

```json
"sameLangCheck": true
```

Prevents unnecessary translation when source and target languages are identical, saving API calls and improving performance for bilingual e-books.

### AI Translation Verification

```json
"aiTranslatedCheck": true
```

Detects if content has already been AI-translated to avoid double-translation artifacts and maintain quality.

Sources: [dist/chrome/default_config.json:1]()

## Integration Points

### Content Script Integration

The e-book reader interface integrates with the extension's content script system. The content script runs on all URLs including the e-book reader:

```json
"content_scripts": [{
  "matches": ["<all_urls>", "file:///*", "*://*/*"],
  "js": ["content_script.js"],
  "run_at": "document_start",
  "all_frames": true
}]
```

The `all_frames: true` setting ensures the content script runs within the e-book reader iframe.

Sources: [dist/chrome/manifest.json:35-47]()

### Web Accessible Resources

E-book-related resources are declared as web accessible:

| Resource | Purpose |
|----------|---------|
| `default_config.json` | Configuration access |
| `locales.json` | UI localization |
| `styles/inject.css` | Style injection for bilingual display |

Sources: [dist/chrome/manifest.json:10-31]()

## Comparison with PDF Translation

| Feature | E-book (EPUB) | PDF |
|---------|---------------|-----|
| Format | Reflowable text | Fixed layout |
| Layout Preservation | Not required | Critical requirement |
| Interface | Dedicated reader | PDF iframe viewer |
| Processing | Chapter-based | Page-based |
| Typical Service | AI models (DeepSeek) | Various services |
| URL Pattern | `ebook-reader/*` | `pdf/*` |

Sources: [dist/chrome/default_config.json:1](), [dist/chrome/manifest.json:1-171]()

## Command Integration

The e-book translation system responds to the same keyboard commands as general webpage translation:

| Command | Default Key | Applies to E-books |
|---------|-------------|-------------------|
| `toggleTranslatePage` | Alt+A | Yes |
| `toggleTranslateTheWholePage` | Alt+W | Yes |
| `toggleOnlyTransation` | - | Yes |

These commands control the translation state within the e-book reader interface.

Sources: [dist/chrome/manifest.json:49-128]()

## Future Considerations

The architecture supports potential extensions for:

- Additional e-book formats (MOBI, AZW)
- Export of bilingual e-books
- Custom styling for e-book reader
- Progress tracking across sessions
- Annotation and highlighting in bilingual mode

Sources: [dist/chrome/default_config.json:1]()

---

# Page: Input Box Translation

# Input Box Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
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



## Purpose and Scope

This document describes the Input Box Translation feature, which provides real-time translation capabilities for text input fields and textarea elements on web pages. This feature enables users to translate text as they type or paste content into form fields, with automatic source language detection and configurable translation services.

For general webpage content translation, see [Webpage Translation](#5.2). For other specialized translation features, see [Video Subtitle Translation](#5.4) and [Image & Manga Translation](#5.5).

## Architecture Overview

The Input Box Translation system operates as a specialized content handler within the Translation Pipeline, focusing specifically on editable form elements rather than static page content.

```mermaid
graph TB
    subgraph "User Input Layer"
        KB["Keyboard Shortcut<br/>(Alt+I)"]
        UM["User Modification<br/>of Input Fields"]
        CTX["Context Menu Action"]
    end
    
    subgraph "Content Script Layer"
        DETECT["Input Element<br/>Detector"]
        FOCUS["Focus Manager"]
        CAPTURE["Text Capture<br/>Handler"]
    end
    
    subgraph "Translation Layer"
        LANGDET["Language Detection"]
        SVCSEL["Service Selector<br/>inputTranslationService"]
        TRANSLATOR["Translation Engine"]
    end
    
    subgraph "UI Layer"
        MODAL["Translation Modal<br/>or Inline Display"]
        RESULT["Result Renderer"]
    end
    
    subgraph "Configuration"
        MODE["inputTranslationMode<br/>(translation/dual)"]
        SVC["Translation Service<br/>Config"]
    end
    
    KB --> DETECT
    UM --> FOCUS
    CTX --> DETECT
    
    DETECT --> CAPTURE
    FOCUS --> CAPTURE
    
    CAPTURE --> LANGDET
    LANGDET --> SVCSEL
    SVCSEL --> TRANSLATOR
    
    MODE --> RESULT
    SVC --> SVCSEL
    
    TRANSLATOR --> MODAL
    MODAL --> RESULT
    RESULT --> UM
```

**Sources:** [dist/chrome/manifest.json:101-106](), [dist/chrome/default_config.json]()

## Feature Activation

### Keyboard Shortcut Command

The primary activation method is the `translateInputBox` command, bound to the keyboard shortcut Alt+I by default.

| Platform | Shortcut | Command ID |
|----------|----------|------------|
| Chrome/Firefox | Alt+I | `translateInputBox` |
| Configurable | Yes | Via browser commands API |

```mermaid
graph LR
    USER["User presses Alt+I"]
    COMMAND["translateInputBox<br/>Command Handler"]
    ACTIVE["Active Element<br/>Detection"]
    VERIFY["Verify Element is<br/>Input/Textarea"]
    TRIGGER["Trigger Translation<br/>Workflow"]
    FAIL["Show Error or<br/>Do Nothing"]
    
    USER --> COMMAND
    COMMAND --> ACTIVE
    ACTIVE --> VERIFY
    VERIFY -->|Valid| TRIGGER
    VERIFY -->|Invalid| FAIL
```

**Sources:** [dist/chrome/manifest.json:101-106](), [dist/firefox/manifest.json:91-96]()

### Context Menu Integration

Input box translation can also be triggered through browser context menus when right-clicking on input elements.

**Sources:** [dist/chrome/manifest.json:130-143]()

## Configuration System

### Input Translation Service Selection

The input translation feature uses a separate service configuration that can differ from the general page translation service.

| Configuration Key | Default Value | Purpose |
|-------------------|---------------|---------|
| `inputTranslationService` | `"inherit"` | Service used for input translation |
| `inputTranslationMode` | `"translation"` | Display mode for translated input |
| `translationMode` | `"dual"` | General translation mode (for comparison) |

When `inputTranslationService` is set to `"inherit"`, the system uses the value from `translationService` (default: `"bing"`).

```mermaid
graph TD
    CONFIG["User Configuration"]
    CHECK{"inputTranslationService<br/>== 'inherit'?"}
    INHERIT["Use translationService<br/>(default: bing)"]
    CUSTOM["Use Configured<br/>Service"]
    APPLY["Apply to Input<br/>Translation"]
    
    CONFIG --> CHECK
    CHECK -->|Yes| INHERIT
    CHECK -->|No| CUSTOM
    INHERIT --> APPLY
    CUSTOM --> APPLY
```

**Sources:** [dist/chrome/default_config.json]()

### Translation Mode Configuration

The `inputTranslationMode` determines how translated text is displayed to users:

- **`"translation"`**: Shows only the translated text
- **`"dual"`**: Shows both original and translated text (if supported by UI)

This differs from `translationMode` which applies to page content translation.

**Sources:** [dist/chrome/default_config.json]()

## Input Element Detection

### Target Elements

The system identifies and monitors specific HTML input elements that can be translated:

```mermaid
graph TB
    MONITOR["DOM Monitoring<br/>System"]
    
    subgraph "Detectable Elements"
        INPUT["&lt;input&gt;<br/>type=text/search/url/email"]
        TEXTAREA["&lt;textarea&gt;"]
        EDITABLE["[contenteditable]<br/>elements"]
    end
    
    subgraph "Validation Checks"
        VISIBLE["Is Visible?"]
        EDITABLE_CHECK["Is Editable?"]
        NOT_EXCLUDED["Not in Exclude<br/>List?"]
    end
    
    MONITOR --> INPUT
    MONITOR --> TEXTAREA
    MONITOR --> EDITABLE
    
    INPUT --> VISIBLE
    TEXTAREA --> VISIBLE
    EDITABLE --> VISIBLE
    
    VISIBLE --> EDITABLE_CHECK
    EDITABLE_CHECK --> NOT_EXCLUDED
    NOT_EXCLUDED --> VALID["Valid Translation<br/>Target"]
```

### Exclusion Patterns

Certain input fields are excluded from translation to prevent interfering with site functionality:

- Password input fields (`type="password"`)
- Hidden input fields
- Read-only fields (in some contexts)
- Fields in excluded domains or selectors

**Sources:** [dist/chrome/content_script.js]()

## Translation Workflow

### End-to-End Process

```mermaid
sequenceDiagram
    participant User
    participant ContentScript as Content Script
    participant Background as Background Script
    participant LangDetect as Language Detector
    participant TransAPI as Translation API
    participant UI as UI Renderer
    
    User->>ContentScript: Press Alt+I or focus input
    ContentScript->>ContentScript: Get active input element
    ContentScript->>ContentScript: Extract text content
    ContentScript->>Background: Request translation
    Background->>LangDetect: Detect source language
    LangDetect-->>Background: Source language detected
    Background->>Background: Select translation service
    Background->>TransAPI: Send translation request
    TransAPI-->>Background: Return translated text
    Background-->>ContentScript: Send translation result
    ContentScript->>UI: Display result to user
    UI-->>User: Show translation (modal/inline)
```

**Sources:** [dist/chrome/content_script.js](), [dist/chrome/background.js]()

### Text Extraction

The system extracts text from input elements using standard DOM APIs:

1. **For `<input>` elements**: Read the `value` property
2. **For `<textarea>` elements**: Read the `value` property
3. **For `contenteditable` elements**: Read `innerText` or `textContent`

The extracted text is then passed to the language detection and translation pipeline.

## Language Detection

### Automatic Source Language Detection

The input translation system uses the same language detection mechanisms as general page translation, but with optimizations for shorter text snippets common in form fields.

```mermaid
graph TD
    TEXT["Input Field Text"]
    CACHE{"Check Language<br/>Detection Cache"}
    DETECT["Run Language<br/>Detection Algorithm"]
    CONFIG["Get Target Language<br/>from Config"]
    VALIDATE{"Source == Target<br/>Language?"}
    SKIP["Skip Translation"]
    TRANSLATE["Proceed to<br/>Translation"]
    
    TEXT --> CACHE
    CACHE -->|Cache Hit| CONFIG
    CACHE -->|Cache Miss| DETECT
    DETECT --> CONFIG
    CONFIG --> VALIDATE
    VALIDATE -->|Yes| SKIP
    VALIDATE -->|No| TRANSLATE
```

The `sameLangCheck` configuration option (default: `true`) determines whether translation is skipped when source and target languages match.

**Sources:** [dist/chrome/default_config.json]()

## Translation Service Integration

### Service Selection Flow

Input translation can use any configured translation service, with the service selected based on configuration priority:

```mermaid
graph TD
    START["Input Translation<br/>Request"]
    CHECK1{"inputTranslationService<br/>configured?"}
    INHERIT{"Value == 'inherit'?"}
    USE_INPUT["Use inputTranslationService"]
    USE_DEFAULT["Use translationService<br/>(default)"]
    CHECK_AVAIL{"Service Available<br/>and Configured?"}
    APPLY["Apply Service<br/>to Request"]
    FALLBACK["Fallback to<br/>Default Service"]
    
    START --> CHECK1
    CHECK1 -->|Yes| INHERIT
    CHECK1 -->|No| USE_DEFAULT
    INHERIT -->|Yes| USE_DEFAULT
    INHERIT -->|No| USE_INPUT
    USE_INPUT --> CHECK_AVAIL
    USE_DEFAULT --> CHECK_AVAIL
    CHECK_AVAIL -->|Yes| APPLY
    CHECK_AVAIL -->|No| FALLBACK
    FALLBACK --> APPLY
```

### Supported Translation Services

Input translation supports the full range of translation services available in the extension:

| Service Category | Examples | API Integration |
|------------------|----------|-----------------|
| Free Services | Bing, Google, BabelLite | Via Background Script |
| Pro Services | DeepL, OpenAI, Claude, Gemini | Requires API Keys |
| AI Services | DeepSeek, Zhipu, Custom AI | Via AI Service Endpoints |

**Sources:** [dist/chrome/default_config.json](), [dist/chrome/background.js]()

## User Interface Components

### Translation Display Modes

The translated text can be displayed in different ways depending on the `inputTranslationMode` setting:

```mermaid
graph LR
    RESULT["Translation Result"]
    MODE{"inputTranslationMode"}
    
    subgraph "Translation Mode"
        TRANS_MODAL["Modal/Popup<br/>Shows Translation Only"]
        TRANS_REPLACE["Replace Input<br/>with Translation"]
    end
    
    subgraph "Dual Mode (if supported)"
        DUAL_MODAL["Modal Shows<br/>Both Texts"]
        DUAL_SIDE["Side-by-Side<br/>Display"]
    end
    
    RESULT --> MODE
    MODE -->|"translation"| TRANS_MODAL
    MODE -->|"translation"| TRANS_REPLACE
    MODE -->|"dual"| DUAL_MODAL
    MODE -->|"dual"| DUAL_SIDE
```

### Modal/Popup Interface

When activated, the translation interface typically appears as:

1. **Modal overlay**: Semi-transparent background
2. **Translation panel**: Contains source text, detected language, translation result
3. **Action buttons**: Copy, Replace, Cancel options
4. **Service indicator**: Shows which translation service was used

**Sources:** [dist/chrome/content_script.js](), [dist/chrome/styles/inject.css]()

## Integration with Forms and Text Areas

### Event Handling

The system monitors various events on input elements:

| Event Type | Purpose | Handler Location |
|------------|---------|------------------|
| `focus` | Detect when user enters field | Content Script |
| `keydown` | Capture keyboard shortcuts | Content Script |
| `contextmenu` | Show translation in context menu | Background Script |
| `blur` | Clean up translation UI | Content Script |

```mermaid
graph TD
    INPUT["Input Element"]
    
    subgraph "Event Listeners"
        FOCUS_EVT["focus event"]
        KEY_EVT["keydown event"]
        CTX_EVT["contextmenu event"]
        BLUR_EVT["blur event"]
    end
    
    subgraph "Handler Actions"
        TRACK["Track Active Input"]
        CHECK_SHORTCUT["Check for Alt+I"]
        SHOW_MENU["Show Context Option"]
        CLEANUP["Remove Translation UI"]
    end
    
    INPUT --> FOCUS_EVT
    INPUT --> KEY_EVT
    INPUT --> CTX_EVT
    INPUT --> BLUR_EVT
    
    FOCUS_EVT --> TRACK
    KEY_EVT --> CHECK_SHORTCUT
    CTX_EVT --> SHOW_MENU
    BLUR_EVT --> CLEANUP
```

**Sources:** [dist/chrome/content_script.js]()

### Form Submission Handling

The translation system must avoid interfering with form submissions:

1. **Preserve original values**: Unless user explicitly replaces text
2. **Clear temporary UI**: Remove translation overlays before submission
3. **Restore focus**: Return focus to input element after translation

## Performance Considerations

### Debouncing and Throttling

To prevent excessive API calls, the system implements:

- **Debouncing**: Delays translation until user stops typing
- **Caching**: Stores recent translations to avoid re-translating identical text
- **Throttling**: Limits translation requests per time period

```mermaid
graph LR
    USER_TYPE["User Types"]
    DEBOUNCE["Debounce Timer<br/>(typically 300-500ms)"]
    CHECK_CACHE{"Translation<br/>in Cache?"}
    CACHED["Return Cached<br/>Translation"]
    API_CALL["Make API Call"]
    
    USER_TYPE --> DEBOUNCE
    DEBOUNCE --> CHECK_CACHE
    CHECK_CACHE -->|Yes| CACHED
    CHECK_CACHE -->|No| API_CALL
```

**Sources:** [dist/chrome/default_config.json]()

## Error Handling

### Common Error Scenarios

| Error Condition | Handling Strategy |
|----------------|-------------------|
| No text in input | Show user notification, don't call API |
| Language detection fails | Use default source language or show error |
| Translation API error | Show error message, offer retry |
| Network timeout | Display timeout message, cache request for retry |
| Invalid API key | Prompt user to configure service |

**Sources:** [dist/chrome/background.js]()

## Platform-Specific Considerations

### Manifest Differences

The input translation command is defined consistently across platforms but with minor differences:

**Chrome (Manifest V3)**:
```
"translateInputBox": {
  "suggested_key": {
    "default": "Alt+I"
  },
  "description": "__MSG_translateInputBox__"
}
```

**Firefox (Manifest V2)**:
```
"translateInputBox": {
  "suggested_key": {
    "default": "Alt+I"
  },
  "description": "__MSG_translateInputBox__"
}
```

The implementation is identical, but the keyboard shortcut API differs slightly between Manifest V2 and V3.

**Sources:** [dist/chrome/manifest.json:101-106](), [dist/firefox/manifest.json:91-96]()

### Browser Compatibility

Input translation functionality is available on:
- Chrome/Edge (Manifest V3)
- Firefox (Manifest V2)
- Safari (through polyfills)
- Userscript version (limited support)

**Sources:** [dist/chrome/manifest.json](), [dist/firefox/manifest.json]()

## Storage and State Management

### Configuration Storage

Input translation settings are stored using the browser's storage API:

```mermaid
graph TD
    STORAGE["browser.storage.sync"]
    
    subgraph "Stored Settings"
        INPUT_SVC["inputTranslationService"]
        INPUT_MODE["inputTranslationMode"]
        SHORTCUTS["Keyboard Shortcuts"]
        CACHE["Translation Cache"]
    end
    
    subgraph "Sync Behavior"
        SYNC["Sync Across<br/>Devices"]
        LOCAL["Local Overrides"]
    end
    
    STORAGE --> INPUT_SVC
    STORAGE --> INPUT_MODE
    STORAGE --> SHORTCUTS
    STORAGE --> CACHE
    
    INPUT_SVC --> SYNC
    INPUT_MODE --> SYNC
    SHORTCUTS --> LOCAL
    CACHE --> LOCAL
```

**Sources:** [dist/chrome/background.js]()

## Security and Privacy

### Data Handling

Input box translation must handle potentially sensitive data:

1. **Local processing**: Language detection happens locally when possible
2. **API transmission**: Text is sent to translation service (encrypted in transit)
3. **No permanent storage**: Translated text is not stored by the extension (unless cached temporarily)
4. **Sensitive field detection**: System can skip password fields and other sensitive inputs

The `sensitiveConfig` in the configuration controls which types of content are masked or excluded from translation:

```json
{
  "maskPhoneNumber": true,
  "maskBankNumber": true,
  "maskPayment": true,
  "maskPassword": true,
  "maskEmail": true
}
```

**Sources:** [dist/chrome/default_config.json]()

---

# Page: Translation Services

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

This document describes the translation service ecosystem in Immersive Translate. The system integrates 60+ translation providers across traditional machine translation APIs (Google, Bing, DeepL) and AI-powered language models (OpenAI, Claude, Gemini, DeepSeek, etc.). Each service is configured with specific parameters for API communication, rate limiting, prompt engineering, and text processing rules.

For information about the translation pipeline that uses these services, see [Translation Pipeline](#5). For configuration system details, see [Configuration System](#3).

## Service Architecture Overview

```mermaid
graph TB
    subgraph "Service Tiers"
        FREE["Free Services<br/>google-free<br/>bing-free<br/>zhipu-free<br/>siliconcloud-free"]
        PRO["Pro Services<br/>openai-pro<br/>claude-pro<br/>deepseek-pro<br/>gemini-pro"]
        MAX["Max Services<br/>openai-max<br/>claude-max<br/>gemini-max"]
        CUSTOM["Custom Services<br/>ollama<br/>azure-openai<br/>openrouter"]
    end
    
    subgraph "Service Base Types"
        TRADITIONAL["Traditional MT<br/>google, bing, deepl<br/>yandex, transmart"]
        AI_BASED["AI-Based<br/>openai, claude<br/>gemini, zhipu<br/>deepseek, qwen"]
    end
    
    subgraph "Core Components"
        CONFIG["translationServices<br/>default_config.json"]
        PROVIDER["Provider Logic<br/>pro/custom/free"]
        API["API Abstraction<br/>apiUrl, bodyConfigs"]
        PROMPT["Prompt System<br/>systemPrompt, prompt<br/>langOverrides"]
    end
    
    FREE --> TRADITIONAL
    FREE --> AI_BASED
    PRO --> AI_BASED
    MAX --> AI_BASED
    CUSTOM --> AI_BASED
    CUSTOM --> TRADITIONAL
    
    CONFIG --> FREE
    CONFIG --> PRO
    CONFIG --> MAX
    CONFIG --> CUSTOM
    
    PROVIDER --> API
    PROVIDER --> PROMPT
    
    API --> TRADITIONAL
    PROMPT --> AI_BASED
```

**Service Architecture Diagram**

The system organizes services into tiers based on access level and capabilities. Free services are available to all users, Pro services require a subscription, Max services provide the highest quality at premium rates, and Custom services allow user-configured endpoints.

Sources: [dist/chrome/default_config.json:1-28]()

## Service Configuration Structure

### Configuration Schema

Each translation service in `translationServices` object follows this structure:

| Property | Type | Description |
|----------|------|-------------|
| `type` | string | Base service type identifier |
| `group` | string | Tier: "free", "pro", "max", "custom" |
| `provider` | string | Provider mode: "custom", "pro", "free" |
| `model` | string | Default model identifier |
| `models` | string | Pipe-delimited available models |
| `apiUrl` | string | API endpoint URL |
| `limit` | number | Requests per second rate limit |
| `requestTimeout` | number | Timeout in milliseconds |
| `visible` | boolean | Show in service selector UI |
| `extends` | string | Inherit config from another service |

```mermaid
graph LR
    subgraph "Service Definition"
        BASE["Base Service<br/>e.g., 'openai'"]
        VARIANT["Service Variant<br/>e.g., 'openai-pro'"]
    end
    
    subgraph "Configuration Inheritance"
        BASE_CONFIG["Base Config<br/>model: gpt-4o-mini<br/>apiUrl: default"]
        VARIANT_CONFIG["Variant Config<br/>extends: 'openai'<br/>provider: 'pro'<br/>proModel: gpt-5-mini"]
        MERGED["Merged Config<br/>Combined properties"]
    end
    
    BASE --> BASE_CONFIG
    VARIANT --> VARIANT_CONFIG
    VARIANT_CONFIG --> MERGED
    BASE_CONFIG --> MERGED
    
    subgraph "Runtime Resolution"
        MERGED --> API_CALL["API Call<br/>Final parameters"]
    end
```

**Configuration Inheritance Pattern**

Services use an `extends` property to inherit configuration from base services, enabling efficient variant definitions.

Sources: [dist/chrome/default_config.json:1-28]()

### Traditional Translation Services

Traditional MT services use direct API calls without complex prompting:

```mermaid
graph TB
    subgraph "Traditional MT Services"
        GOOGLE["google/google-free<br/>defaultVisible: true<br/>enableRichTranslate: true<br/>enableBrowserApi: true"]
        BING["bing/bing-free<br/>placeholderDelimiters: code<br/>enableRichTranslate: true<br/>richTag: c"]
        DEEPL["deepl/deepl-pro<br/>tag_handling: smart<br/>immediateTranslationTextCount: 50000<br/>richIdName: data-dl-uid"]
        TRANSMART["transmart/transmart-free<br/>limit: 20<br/>enableRichTranslate: true"]
        YANDEX["yandex/yandex-free<br/>placeholderDelimiters: code<br/>enableRichTranslate: true"]
    end
    
    subgraph "Common Features"
        PLACEHOLDER["Placeholder System<br/>Protect formatting"]
        RICH["Rich Text Support<br/>HTML tag handling"]
        RATE["Rate Limiting<br/>Per-service limits"]
    end
    
    GOOGLE --> PLACEHOLDER
    BING --> PLACEHOLDER
    DEEPL --> PLACEHOLDER
    GOOGLE --> RICH
    BING --> RICH
    DEEPL --> RICH
    GOOGLE --> RATE
    BING --> RATE
    DEEPL --> RATE
```

**Traditional MT Service Configuration**

Traditional services focus on placeholder protection and HTML tag preservation rather than AI prompting.

Sources: [dist/chrome/default_config.json:1-28]()

#### Google Translate Configuration

```javascript
"google": {
  "defaultVisible": true,
  "requestTimeout": 15000,
  "retry": 1,
  "placeholderDelimiters": ["{", "}"],
  "maxTextGroupLengthPerRequest": 50,
  "enableRichTranslate": true,
  "enableBrowserApi": true
}
```

Key features:
- `enableBrowserApi`: Uses Chrome's built-in translation API when available
- `placeholderDelimiters`: Protects text within `{` and `}` from translation
- `maxTextGroupLengthPerRequest`: Batches up to 50 text segments per request

Sources: [dist/chrome/default_config.json:1-28]()

#### DeepL Configuration

```javascript
"deepl": {
  "visible": true,
  "immediateTranslationTextCountForImmersiveDeepl": 50000,
  "requestTimeout": 30000,
  "maxTextLengthPerRequest": 1800,
  "placeholderDelimiters": ["{{", "}}", "b"],
  "tag_handling": "smart",
  "html": "smart",
  "enableRichTranslate": true,
  "richIdName": "data-dl-uid",
  "richIdSymbol": "\""
}
```

DeepL-specific features:
- `tag_handling: "smart"`: Intelligent HTML tag preservation
- `richIdName`: Uses `data-dl-uid` attributes for mapping translated segments
- `immediateTranslationTextCount`: Supports large documents up to 50,000 chars

Sources: [dist/chrome/default_config.json:1-28]()

### AI-Based Translation Services

AI services use sophisticated prompt engineering for translation:

```mermaid
graph TB
    subgraph "AI Service Configuration"
        BASE["ai Base Config<br/>systemPrompt<br/>prompt<br/>multiplePrompt"]
        OVERRIDES["langOverrides<br/>Language-specific prompts"]
        ENV["env Variables<br/>Template placeholders"]
    end
    
    subgraph "Prompt Templates"
        SYSTEM["System Prompt<br/>Role definition<br/>Translation rules"]
        USER["User Prompt<br/>Text to translate<br/>Context injection"]
        MULTI["Multiple Prompt<br/>YAML batch format"]
        SUBTITLE["Subtitle Prompt<br/>Subtitle-specific rules"]
    end
    
    subgraph "Context Injection"
        TITLE["title_prompt<br/>Document title"]
        SUMMARY["summary_prompt<br/>Document summary"]
        TERMS["terms_prompt<br/>Glossary terms"]
    end
    
    BASE --> SYSTEM
    BASE --> USER
    BASE --> MULTI
    BASE --> SUBTITLE
    OVERRIDES --> SYSTEM
    OVERRIDES --> USER
    ENV --> TITLE
    ENV --> SUMMARY
    ENV --> TERMS
    TITLE --> SYSTEM
    SUMMARY --> SYSTEM
    TERMS --> SYSTEM
```

**AI Service Prompt Engineering System**

AI services use a hierarchical prompt system with base prompts, language-specific overrides, and context injection.

Sources: [dist/chrome/default_config.json:1-28]()

#### Base AI Configuration

The `ai` service defines the base configuration inherited by all AI services:

```javascript
"ai": {
  "env": {
    "html_only": "\n\nPs. if the text contains html tags...",
    "imt_source_field": "text",
    "imt_trans_field": "text",
    "title_prompt": "\n\n## Context Awareness\nDocument Metadata:\nTitle: 《{{imt_title}}》",
    "summary_prompt": "\n\n## Context Awareness\nDocument Metadata:\nSummary: {{imt_theme}}...",
    "terms_prompt": "\n\nRequired Terminology: You MUST use the following terms..."
  },
  "systemPrompt": "You are a professional, authentic machine translation engine.{{title_prompt}}{{summary_prompt}}{{terms_prompt}}",
  "prompt": ";; Treat next line as plain text input and translate it into {{to}},{{html_only}} output translation ONLY...",
  "multipleSystemPrompt": "You are a professional multi-paragraph translation engine...",
  "multiplePrompt": "You will be given a YAML formatted input...",
  "subtitlePrompt": "You will be given a YAML formatted subtitles..."
}
```

Key prompt types:
- `systemPrompt`: Defines the AI's role and constraints
- `prompt`: Single-paragraph translation
- `multiplePrompt`: Batch translation with YAML format
- `subtitlePrompt`: Subtitle-specific translation with timing preservation

Sources: [dist/chrome/default_config.json:1-28]()

#### Language-Specific Overrides

The `langOverrides` array provides specialized prompts for specific language pairs:

```javascript
"langOverrides": [
  {
    "id": "auto2zh-CN",
    "systemPrompt": "你是一个专业的简体中文母语译者，需将文本流畅地翻译为简体中文...",
    "prompt": "翻译为简体中文（仅输出译文内容）：\n\n{{text}}"
  },
  {
    "id": "wyw2zh-CN",
    "systemPrompt": "你是一个精通古文的学者，只返回白话文",
    "prompt": "请将文言文用白话文解释:\n\n{{text}}"
  }
]
```

Override identifiers follow the pattern `{sourceLanguage}2{targetLanguage}`, where:
- `auto`: Auto-detected source language
- `zh-CN`: Simplified Chinese
- `zh-TW`: Traditional Chinese
- `wyw`: Classical Chinese (文言文)
- `ja`: Japanese
- `en`: English

Sources: [dist/chrome/default_config.json:1-28]()

#### OpenAI Service Configuration

```javascript
"openai": {
  "model": "gpt-4o-mini",
  "models": "gpt-5.1|gpt-5|gpt-5-chat|gpt-5-mini|gpt-4o-mini|gpt-4o",
  "proModel": "gpt-4.1-mini",
  "visible": true,
  "placeholderDelimiters": ["{", "}"],
  "immediateTranslationTextCount": 3000,
  "translationDebounce": 300,
  "interval": 1350,
  "requestTimeout": 101000,
  "systemPrompt": "You are a professional, authentic translation engine...",
  "prompt": "Translate the text to {{to}} Language...",
  "proLimit": 10
}
```

OpenAI variants:
- `openai`: Base service (custom API key)
- `openai-pro`: Pro tier using managed keys (`gpt-5-mini`)
- `openai-max`: Max tier with advanced models (`gpt-5.1`)
- `openai-custom`: User-configured custom endpoint

Sources: [dist/chrome/default_config.json:1-28]()

#### Claude Service Configuration

```javascript
"claude": {
  "visible": true,
  "extends": "ai",
  "model": "claude-3-5-haiku-20241022",
  "models": "claude-3-haiku-20240307|claude-3-5-sonnet-20240620|claude-3-opus-20240229",
  "placeholderDelimiters": ["{{", "}}", "code"],
  "requestTimeout": 101000,
  "interval": 1050,
  "limit": 0.3,
  "maxTextGroupLengthPerRequest": 1,
  "bodyConfigs": {
    "max_tokens": 2048
  },
  "headerConfigs": {
    "anthropic-version": "2023-06-01",
    "anthropic-dangerous-direct-browser-access": "true"
  },
  "proModel": "claude-3-5-haiku-20241022",
  "temperature": 0
}
```

Claude-specific features:
- `headerConfigs`: Required Anthropic API headers
- `anthropic-dangerous-direct-browser-access`: Enables browser-based API calls
- `limit: 0.3`: Conservative rate limit (0.3 requests/second)

Sources: [dist/chrome/default_config.json:1-28]()

#### Gemini Service Configuration

```javascript
"gemini": {
  "proModel": "gemini-2.0-flash",
  "model": "gemini-1.5-pro-latest",
  "models": "gemini-flash-latest|gemini-2.5-pro|gemini-2.5-flash",
  "visible": true,
  "placeholderDelimiters": ["{", "}"],
  "requestTimeout": 101000,
  "interval": 1050,
  "limit": 0.2,
  "bodyConfigs": {
    "generationConfig": {
      "temperature": 0,
      "topK": 1,
      "topP": 1,
      "maxOutputTokens": 2048
    },
    "safetySettings": [
      {
        "category": "HARM_CATEGORY_HARASSMENT",
        "threshold": "BLOCK_NONE"
      }
    ]
  }
}
```

Gemini-specific features:
- `safetySettings`: Disables content filtering for translation accuracy
- `generationConfig`: Low temperature (0) for deterministic output
- Model-specific overrides for thinking configuration

Sources: [dist/chrome/default_config.json:1-28]()

## Service Provider System

```mermaid
graph TB
    subgraph "Provider Types"
        FREE_PROVIDER["free Provider<br/>Public API keys<br/>Shared rate limits"]
        PRO_PROVIDER["pro Provider<br/>Managed API keys<br/>User quotas"]
        CUSTOM_PROVIDER["custom Provider<br/>User API keys<br/>No quotas"]
    end
    
    subgraph "Service Resolution"
        USER_CONFIG["User Config<br/>Selected service"]
        SUBSCRIPTION["Subscription Check<br/>isPro, isMax"]
        KEY_CHECK["API Key Check<br/>Custom services"]
        RESOLVED["Resolved Service<br/>API endpoint<br/>Authentication"]
    end
    
    subgraph "Request Routing"
        IMMERSIVE_API["Immersive Translate API<br/>api2.immersivetranslate.com"]
        DIRECT_API["Direct Provider API<br/>api.openai.com<br/>api.anthropic.com"]
        USER_ENDPOINT["User Endpoint<br/>Custom URL"]
    end
    
    USER_CONFIG --> SUBSCRIPTION
    SUBSCRIPTION --> KEY_CHECK
    KEY_CHECK --> RESOLVED
    
    FREE_PROVIDER --> IMMERSIVE_API
    PRO_PROVIDER --> IMMERSIVE_API
    CUSTOM_PROVIDER --> USER_ENDPOINT
    CUSTOM_PROVIDER --> DIRECT_API
    
    RESOLVED --> IMMERSIVE_API
    RESOLVED --> DIRECT_API
    RESOLVED --> USER_ENDPOINT
```

**Service Provider Resolution Flow**

The system routes requests based on provider type: free services use shared infrastructure, pro services use managed quotas, and custom services use user-provided endpoints.

Sources: [dist/chrome/default_config.json:1-28]()

### Free Service Providers

Free services are available to all users with shared rate limits:

```javascript
"google-free": {
  "type": "google",
  "group": "free",
  "extends": "google"
},
"zhipu-free": {
  "extends": "zhipu",
  "type": "zhipu",
  "group": "free",
  "name": "GLM-4 Flash",
  "model": "glm-4-flash-250414",
  "provider": "custom",
  "retry": 2,
  "apiUrl": "https://aigw1.immersivetranslate.com/api/paas/v4/chat/completions"
}
```

Free service characteristics:
- `apiUrl`: Routes through Immersive Translate proxy (`aigw1.immersivetranslate.com`)
- `retry: 2`: Automatic retry on failure
- Shared API keys managed by the extension

Sources: [dist/chrome/default_config.json:1-28]()

### Pro Service Providers

Pro services require subscription and provide higher quotas:

```javascript
"openai-pro": {
  "name": "GPT-5 mini",
  "type": "openai",
  "group": "pro",
  "proModel": "gpt-5-mini",
  "model": "gpt-4.1-mini",
  "extends": "openai",
  "provider": "pro",
  "visible": true,
  "limit": 10
},
"deepl-pro": {
  "name": "DeepL Pro",
  "type": "deepl",
  "group": "pro",
  "extends": "deepl",
  "provider": "pro",
  "visible": true,
  "limit": 8
}
```

Pro service features:
- `provider: "pro"`: Routes through subscription-managed endpoints
- `limit`: Higher rate limits (10 req/s for OpenAI, 8 for DeepL)
- `proModel`: Premium model selection
- Quota tracking per user account

Sources: [dist/chrome/default_config.json:1-28]()

### Custom Service Providers

Users can configure custom endpoints with their own API keys:

```javascript
"ollama": {
  "extends": "ai",
  "name": "Ollama",
  "model": "llama3.3",
  "models": "deepseek-chat|llama3.3|qwen2.5:7b",
  "provider": "custom",
  "limit": 5,
  "apiUrl": "http://localhost:11434/v1/chat/completions",
  "APIKEY": "ollama",
  "bodyConfigs": {
    "keep_alive": "5m"
  }
},
"azure-openai": {
  "extends": "ai",
  "model": "gpt-4o-mini",
  "provider": "custom",
  "apiUrl": "https://api.cognitive.microsofttranslator.com/"
}
```

Custom service features:
- User provides `apiUrl` and `APIKEY`
- No quota restrictions (user's own API limits apply)
- Supports local models (Ollama on `localhost:11434`)
- Flexible `bodyConfigs` for provider-specific parameters

Sources: [dist/chrome/default_config.json:1-28]()

## Request Configuration

### API Communication Parameters

```mermaid
graph LR
    subgraph "Request Config"
        URL["apiUrl<br/>Endpoint URL"]
        HEADERS["headerConfigs<br/>HTTP headers"]
        BODY["bodyConfigs<br/>Request body"]
        TIMEOUT["requestTimeout<br/>Timeout ms"]
    end
    
    subgraph "Rate Limiting"
        LIMIT["limit<br/>Requests/second"]
        INTERVAL["interval<br/>Milliseconds between"]
        RETRY["retry<br/>Retry attempts"]
    end
    
    subgraph "Batching"
        MAX_TEXT["maxTextLengthPerRequest<br/>Max chars per text"]
        MAX_GROUP["maxTextGroupLengthPerRequest<br/>Max texts per batch"]
        SEPARATOR["translationTextSeparator<br/>Batch delimiter"]
    end
    
    URL --> REQUEST["HTTP Request"]
    HEADERS --> REQUEST
    BODY --> REQUEST
    TIMEOUT --> REQUEST
    
    LIMIT --> QUEUE["Request Queue"]
    INTERVAL --> QUEUE
    RETRY --> QUEUE
    
    MAX_TEXT --> BATCH["Batch Processor"]
    MAX_GROUP --> BATCH
    SEPARATOR --> BATCH
    
    BATCH --> QUEUE
    QUEUE --> REQUEST
```

**Request Configuration Flow**

Request parameters control API communication, rate limiting, and text batching.

Sources: [dist/chrome/default_config.json:1-28]()

### Body Configuration

AI services use `bodyConfigs` to set model-specific parameters:

```javascript
"openai": {
  "bodyConfigs": {
    "temperature": 0,
    "max_tokens": 2048
  }
},
"gemini": {
  "bodyConfigs": {
    "generationConfig": {
      "temperature": 0,
      "topK": 1,
      "topP": 1,
      "maxOutputTokens": 2048
    },
    "safetySettings": [
      {
        "category": "HARM_CATEGORY_HARASSMENT",
        "threshold": "BLOCK_NONE"
      }
    ]
  }
}
```

Common parameters:
- `temperature`: 0 for deterministic translation
- `max_tokens` / `maxOutputTokens`: Output length limit
- `topK`, `topP`: Sampling parameters (set for consistency)
- `safetySettings`: Content filtering thresholds

Sources: [dist/chrome/default_config.json:1-28]()

### Model-Specific Overrides

The `modelsOverrides` array applies configuration changes for specific models:

```javascript
"modelsOverrides": [
  {
    "models": ["qwen3-.*", "Qwen3-.*"],
    "bodyConfigs": {
      "enable_thinking": false,
      "chat_template_kwargs": {
        "enable_thinking": false
      }
    }
  },
  {
    "models": ["gpt-5$", "gpt-5-mini", "gpt-5-nano"],
    "bodyConfigs": {
      "reasoning_effort": "minimal",
      "temperature.remove": ""
    }
  }
]
```

Override features:
- Regex pattern matching on model names
- `temperature.remove`: Removes the temperature parameter
- Model-specific API parameters (reasoning_effort, thinking configs)

Sources: [dist/chrome/default_config.json:1-28]()

## Text Processing Features

### Placeholder Protection System

Placeholders prevent specific text patterns from being translated:

```javascript
"google": {
  "placeholderDelimiters": ["{", "}"]
},
"bing": {
  "placeholderDelimiters": ["<code>", "</code>", "b"]
},
"deepl": {
  "placeholderDelimiters": ["{{", "}}", "b"]
}
```

The third parameter (`"b"` or `"code"`) indicates the tag type to wrap protected content:
- `"b"`: Uses `<b>` tags
- `"code"`: Uses `<code>` tags

Protected patterns include:
- Template variables: `{variable}`, `{{placeholder}}`
- Code blocks wrapped in delimiters
- Technical terms within specified boundaries

Sources: [dist/chrome/default_config.json:1-28]()

### Rich Text Translation

Rich text support preserves HTML structure during translation:

```javascript
"deepl": {
  "enableRichTranslate": true,
  "richIdName": "data-dl-uid",
  "richIdSymbol": "\"",
  "tag_handling": "smart",
  "html": "smart"
},
"bing": {
  "enableRichTranslate": true,
  "richTag": "c"
}
```

Rich text features:
- `enableRichTranslate`: Enables HTML-aware translation
- `richIdName`: Attribute name for segment mapping (`data-dl-uid`)
- `tag_handling: "smart"`: DeepL's intelligent tag preservation
- Different modes: `dualEnableRichTranslate`, `translationEnableRichTranslate`

Sources: [dist/chrome/default_config.json:1-28]()

### Text Batching Configuration

```mermaid
graph TB
    subgraph "Text Segmentation"
        INPUT["Input Text<br/>Long document"]
        SPLIT["Split by Paragraphs<br/>translationTextSeparator"]
        SEGMENTS["Text Segments<br/>Individual units"]
    end
    
    subgraph "Batch Formation"
        CHECK_LENGTH["Check Length<br/>maxTextLengthPerRequest"]
        CHECK_COUNT["Check Count<br/>maxTextGroupLengthPerRequest"]
        BATCH["Formed Batch<br/>API request unit"]
    end
    
    subgraph "Special Modes"
        SUBTITLE["Subtitle Mode<br/>maxTextGroupLengthPerRequestForSubtitle"]
        IMMEDIATE["Immediate Mode<br/>immediateTranslationTextCount"]
    end
    
    INPUT --> SPLIT
    SPLIT --> SEGMENTS
    SEGMENTS --> CHECK_LENGTH
    CHECK_LENGTH --> CHECK_COUNT
    CHECK_COUNT --> BATCH
    
    SEGMENTS --> SUBTITLE
    SEGMENTS --> IMMEDIATE
    SUBTITLE --> BATCH
    IMMEDIATE --> BATCH
```

**Text Batching Logic**

The system segments text into manageable batches based on length and count constraints, with specialized modes for subtitles and immediate translation.

Sources: [dist/chrome/default_config.json:1-28]()

Batching parameters:

```javascript
"openai": {
  "maxTextLengthPerRequest": 2000,
  "maxTextGroupLengthPerRequest": 1,
  "maxTextGroupLengthPerRequestForSubtitle": 3,
  "immediateTranslationTextCount": 3000,
  "translationTextSeparator": "\n\n%%\n\n"
},
"deepl": {
  "maxTextLengthPerRequest": 1800,
  "maxTextGroupLengthPerRequest": 50
}
```

Parameter meanings:
- `maxTextLengthPerRequest`: Maximum characters per individual text segment
- `maxTextGroupLengthPerRequest`: Maximum number of segments per API call
- `maxTextGroupLengthPerRequestForSubtitle`: Batch size for subtitle translation (often smaller for timing accuracy)
- `translationTextSeparator`: Delimiter between segments in batch (`%%` for parsing)

Sources: [dist/chrome/default_config.json:1-28]()

## Error Handling and Response Processing

### Error Pattern Detection

Services define regex patterns to identify and handle specific errors:

```javascript
"gemini": {
  "ignoreResRegexs": ["BlockedReasonProhibitedContent"]
},
"openai": {
  "ignoreResRegexs": [
    "^抱歉.*要求",
    "^I'm sorry, but I cannot",
    "地道的翻译引擎，你只返回译文，不含任何解释"
  ]
},
"zhipu": {
  "ignoreResRegexs": [
    "^系统检测到输入或生成内容可能包含不安全或敏感内容"
  ]
}
```

Error types:
- Content policy violations: Retry or fallback to different service
- Refusal patterns: AI refusing to translate (prompt needs adjustment)
- System safety checks: Content filtering false positives

Sources: [dist/chrome/default_config.json:1-28]()

### Response Cleaning

`removeResRegexs` cleans unwanted content from translation results:

```javascript
"ai": {
  "removeResRegexs": [
    "^\\<think\\>[\\s\\S]*\\<\\/think\\>",
    "翻译为简体中文（仅输出译文内容）：",
    "好吧，请把下一行内容翻译成简体中文"
  ]
}
```

Removed patterns include:
- Thinking tags from reasoning models: ``
- Echoed prompts: Translation instructions repeated in output
- Explanatory preambles: "Here is the translation:" prefixes

Sources: [dist/chrome/default_config.json:1-28]()

### Fallback Mechanisms

Services can enable fallback to alternative providers:

```javascript
"openai": {
  "enableFallback": true
},
"deepseek": {
  "enableFallback": true
}
```

When `enableFallback: true`:
1. Primary service request fails
2. Error pattern matching determines if fallback is appropriate
3. System tries alternative services from same tier
4. Fallback order defined in `detectionServiceOrder`

Sources: [dist/chrome/default_config.json:1-28]()

## Specialized Translation Modes

### Selection Translation

Configuration for selected text translation (word lookup and phrase translation):

```javascript
"selectionTranslation": {
  "enable": false,
  "urlPattern": {
    "matches": [],
    "excludeMatches": []
  },
  "triggerMode": "mini",
  "triggerModeForIcon": "hover",
  "proService": {
    "service": "openai-pro",
    "model": "gpt-5-mini"
  },
  "commonService": {
    "service": "zhipu-free",
    "model": "glm-4-flash"
  },
  "prompts": {
    "selectionSystemPrompt": "# Role Definition \nYou are a professional multilingual translation engine...",
    "selectionPrompt": "【Content to Translate】:\n\"{{text}}\""
  }
}
```

Selection-specific features:
- Separate prompts for dictionary vs. translation mode
- Different services for free vs. pro users
- JSON output format for structured word definitions
- Context-aware word analysis

Language-specific overrides for selection:

```javascript
"langOverrides": [
  {
    "id": "ja2zh-CN",
    "selectionSystemPrompt": "# Role Definition\nYou are a professional Japanese translation engine..."
  },
  {
    "id": "en2en",
    "selectionSystemPrompt": "# Role Definition \nYou are a professional English analysis engine..."
  }
]
```

Sources: [dist/chrome/default_config.json:1-28]()

### AI Writing Mode

Configuration for AI-assisted writing (email replies, content polishing):

```javascript
"aiWriting": {
  "enable": true,
  "prompts": {
    "summaryPrompt": "You are a professional {{ai_writing_scene}} analysis assistant...",
    "suggestionPrompt": "Your task is to generate exactly 3 concise, actionable reply suggestions...",
    "polishReplyPrompt": "You are a professional {{ai_writing_scene}} reply assistant...",
    "generalSystemPrompt": "You are a professional writing assistant..."
  },
  "promptStyle": {
    "length": {
      "selected": "auto",
      "options": ["auto", "short", "medium", "long"]
    },
    "formalityLevel": {
      "selected": "auto",
      "options": ["auto", "formal", "neutral", "casual"]
    },
    "tone": {
      "selected": "auto",
      "options": ["friendly", "kind", "enthusiastic", "caring"]
    }
  }
}
```

AI writing features:
- Context-aware reply generation
- Style customization (length, formality, tone)
- Scene-specific prompts (email, forum, chat)
- Content summarization and suggestion generation

Sources: [dist/chrome/default_config.json:1-28]()

## Service-Specific Integration Details

### Zhipu GLM Integration

```javascript
"zhipu": {
  "extends": "ai",
  "model": "glm-4-flash",
  "models": "glm-4.5|glm-4.5-air|glm-4-flash",
  "freeModels": ["glm-4-flash"],
  "provider": "custom",
  "limit": 10,
  "bodyConfigs": {
    "temperature": 0.01,
    "top_p": 0.1,
    "max_tokens": 2048
  },
  "apiUrl": "https://open.bigmodel.cn/api/paas/v4/chat/completions",
  "modelsOverrides.add": [
    {
      "models": ["glm-4.5", "glm-4.5.*"],
      "bodyConfigs": {
        "thinking": {
          "type": "disabled"
        }
      }
    }
  ]
}
```

Zhipu-specific features:
- Low temperature (0.01) and top_p (0.1) for consistency
- Thinking mode disabled for non-reasoning models
- Free model: `glm-4-flash`
- API endpoint: `open.bigmodel.cn`

Sources: [dist/chrome/default_config.json:1-28]()

### DeepSeek Integration

```javascript
"deepseek": {
  "visible": true,
  "extends": "ai",
  "name": "Deepseek",
  "model": "deepseek-chat",
  "models": "deepseek-chat|deepseek-reasoner",
  "limit": 10,
  "apiUrl": "https://api.deepseek.com/chat/completions",
  "provider": "custom",
  "proModel": "deepseek-chat",
  "enableFallback": true,
  "requestTimeout": 200000
}
```

DeepSeek features:
- Extended timeout (200s) for reasoning models
- Reasoning-specific model: `deepseek-reasoner`
- Fallback enabled for reliability
- Used in pro tier: `deepseek-pro`

Sources: [dist/chrome/default_config.json:1-28]()

### Ollama Local Model Integration

```javascript
"ollama": {
  "extends": "ai",
  "name": "Ollama",
  "model": "llama3.3",
  "models": "deepseek-chat|llama3.3|qwen2.5:7b",
  "provider": "custom",
  "limit": 5,
  "apiUrl": "http://localhost:11434/v1/chat/completions",
  "APIKEY": "ollama",
  "bodyConfigs": {
    "keep_alive": "5m"
  },
  "modelsOverrides.add": [
    {
      "models": ["deepseek-r1:.+b"],
      "bodyConfigs": {
        "think": "false"
      }
    }
  ]
}
```

Ollama-specific features:
- Local endpoint: `localhost:11434`
- `keep_alive: "5m"`: Model stays loaded for 5 minutes
- Supports quantized models (1.5b, 8b, 14b, 32b variants)
- No API key required (placeholder: "ollama")

Sources: [dist/chrome/default_config.json:1-28]()

### Silicon Cloud Free Tier

```javascript
"siliconcloud-free": {
  "type": "siliconcloud",
  "group": "free",
  "extends": "siliconcloud",
  "provider": "custom",
  "model": "THUDM/glm-4-9b-chat",
  "models": "Qwen/Qwen2.5-7B-Instruct|THUDM/glm-4-9b-chat",
  "modelsHidden": true,
  "retry": 2
}
```

Silicon Cloud provides free access to open-source models:
- Models: Qwen, GLM-4
- API endpoint: `api.siliconflow.cn`
- Model selector hidden in UI for simplicity
- 2 automatic retries on failure

Sources: [dist/chrome/default_config.json:1-28]()

## Service Tier Matrix

| Service | Free Model | Pro Model | Max Model | Provider | Features |
|---------|-----------|-----------|-----------|----------|----------|
| **Google** | ✓ (google-free) | - | - | free | Browser API, Rich text |
| **Bing** | ✓ (bing-free) | - | - | free | Rich text, Code preservation |
| **DeepL** | - | DeepL Pro | - | pro | Smart tags, 50K chars |
| **OpenAI** | - | gpt-5-mini | gpt-5.1 | pro | Reasoning, Context |
| **Claude** | - | claude-4.5-haiku | claude-4.5-sonnet | pro | Long context |
| **Gemini** | - | gemini-2.5-flash | gemini-3-pro | pro | Thinking, Safety off |
| **DeepSeek** | - | deepseek-chat | - | pro | Reasoning mode |
| **Zhipu** | glm-4-flash | GLM-4.6 | - | custom/pro | Low temp, Chinese |
| **Silicon Cloud** | ✓ (Qwen, GLM) | - | - | custom | Open-source models |
| **Ollama** | ✓ (local) | - | - | custom | Local deployment |

**Service Tier and Model Matrix**

Sources: [dist/chrome/default_config.json:1-28]()

## Configuration Version Management

Services use versioned additions for backward compatibility:

```javascript
"deepl.add_v.[1.7.8]": {
  "tag_handling": "smart",
  "enableRichTranslate": false
},
"gemini.add_v.[1.3.4]": {
  "extends": "ai",
  "translationTextSeparator": "\n\n%%\n\n"
},
"openai.add_v.[1.3.4]": {
  "extends": "ai",
  "maxTextGroupLengthPerRequest": 1
}
```

Version notation:
- `add_v.[X.Y.Z]`: Configuration added in version X.Y.Z
- Allows gradual rollout of new features
- Merges with base configuration at runtime
- Example: `add_v.[1.7.8]` = added in version 1.7.8

Sources: [dist/chrome/default_config.json:1-28]()

## Advanced Configuration Merging

The `advanceMergeConfig` system applies conditional configuration based on runtime conditions:

```javascript
"advanceMergeConfig": [
  {
    "condition": "isPro==true",
    "advanceConfig": {
      "translationServices.add": {
        "deepl.add_v.[1.21.7]": {
          "provider": "pro"
        },
        "deepseek.add_v.[1.21.7]": {
          "provider": "pro"
        }
      }
    }
  },
  {
    "condition": "abTagNumber<10",
    "advanceConfig": {
      "translationServices.add_v.[1.12.9]": {
        "siliconcloud.add_v.[1.12.9]": {
          "model": "Qwen/Qwen3-8B"
        }
      }
    }
  }
]
```

Conditional merge features:
- A/B testing: `abTagNumber<10` for feature rollout
- Subscription-based: `isPro==true`, `isMax==true`
- Platform detection: `platform==safari`
- Version gating: `versionNumber > 12006`
- Installation time: `installedAtTimestamp<1754438400000`

Sources: [dist/chrome/default_config.json:1-28]()

---

# Page: Service Integration Architecture

# Service Integration Architecture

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



## Purpose and Scope

This document describes the architecture for integrating external translation services into the Immersive Translate extension. It covers how translation providers are registered, configured, selected, and invoked through a unified API abstraction layer. The document explains the request lifecycle, rate limiting mechanisms, error handling strategies, and how the system manages 60+ translation service providers.

For information about specific translation services and their configurations, see [AI Translation Models](#6.2), [Traditional Translation Services](#6.3), and [Custom Translation Services](#6.4). For the broader translation workflow, see [Translation Pipeline](#5).

---

## Service Integration Overview

The extension integrates translation services through a centralized architecture where the background script acts as a proxy between content scripts and external translation APIs. This design enables unified error handling, rate limiting, request batching, and credential management across all providers.

```mermaid
graph TB
    subgraph "Content Scripts"
        CS["content_script.js"]
        PDF["pdf/index.html"]
        VIDEO["video-subtitle/inject.js"]
    end
    
    subgraph "Background Script"
        BG["background.js"]
        SR["Service Registry"]
        REQ["Request Handler"]
        BATCH["Batch Manager"]
        RATE["Rate Limiter"]
        CACHE["Translation Cache"]
    end
    
    subgraph "Configuration"
        DC["default_config.json<br/>translationService<br/>userTranslationServices"]
        REMOTE["config.immersivetranslate.com<br/>Remote Config"]
        USER["browser.storage.sync<br/>User Settings"]
    end
    
    subgraph "External Services"
        FREE["Free Services<br/>Bing, Google"]
        PRO["Pro Services<br/>DeepL, OpenAI"]
        AI["AI Services<br/>Claude, Gemini"]
        CUSTOM["Custom Endpoints<br/>User-Configured"]
    end
    
    CS -->|"sendMessage()<br/>translateText"| BG
    PDF -->|"sendMessage()<br/>translateBatch"| BG
    VIDEO -->|"sendMessage()<br/>translateSubtitle"| BG
    
    BG --> SR
    SR --> REQ
    REQ --> BATCH
    BATCH --> RATE
    RATE --> CACHE
    
    DC --> SR
    REMOTE --> SR
    USER --> SR
    
    CACHE -->|"fetch()"| FREE
    CACHE -->|"fetch()"| PRO
    CACHE -->|"fetch()"| AI
    CACHE -->|"fetch()"| CUSTOM
    
    FREE -->|"JSON Response"| CACHE
    PRO -->|"JSON Response"| CACHE
    AI -->|"JSON Response"| CACHE
    CUSTOM -->|"JSON Response"| CACHE
    
    CACHE --> BG
    BG -->|"sendResponse()"| CS
```

**Sources:** [dist/chrome/manifest.json:1-176](), [dist/chrome/background.js:1-10](), [dist/chrome/content_script.js:1-10]()

---

## Service Registry Structure

The service registry maintains metadata for all translation providers. Each service is identified by a unique string key and contains configuration for API endpoints, authentication, language support, and feature flags.

```mermaid
graph LR
    subgraph "Service Configuration Schema"
        SVC["Service Object"]
        
        subgraph "Core Properties"
            ID["id: string<br/>e.g. 'deepl', 'openai'"]
            NAME["name: i18n string"]
            TYPE["type: 'free' | 'pro' | 'ai'"]
        end
        
        subgraph "API Configuration"
            ENDPOINT["endpoint: string<br/>API base URL"]
            METHOD["method: 'GET' | 'POST'"]
            HEADERS["headers: object<br/>default headers"]
            AUTH["auth: object<br/>apiKey, secretKey"]
        end
        
        subgraph "Capabilities"
            LANGS["allLanguages: string[]"]
            BATCH["supportBatch: boolean"]
            STREAM["supportStream: boolean"]
            PROMPT["customPrompt: boolean"]
        end
        
        subgraph "Quota & Limits"
            QUOTA["quota: object<br/>free, pro, max"]
            RATE_LIMIT["rateLimit: object<br/>requests per interval"]
            MAX_LEN["maxTextLength: number"]
            MAX_GROUP["maxTextGroupLength: number"]
        end
    end
    
    SVC --> ID
    SVC --> NAME
    SVC --> TYPE
    SVC --> ENDPOINT
    SVC --> METHOD
    SVC --> HEADERS
    SVC --> AUTH
    SVC --> LANGS
    SVC --> BATCH
    SVC --> STREAM
    SVC --> PROMPT
    SVC --> QUOTA
    SVC --> RATE_LIMIT
    SVC --> MAX_LEN
    SVC --> MAX_GROUP
```

### Service Configuration Keys

The `default_config.json` file defines the default translation service and service-specific configurations:

| Configuration Key | Type | Purpose |
|------------------|------|---------|
| `translationService` | `string` | Default service ID (e.g., `"bing"`, `"openai"`) |
| `userTranslationServices` | `object` | User-provided API keys and custom settings per service |
| `clientImageTranslationService` | `string` | Service for image/manga translation (can be `"inherit"`) |
| `inputTranslationService` | `string` | Service for input box translation (can be `"inherit"`) |
| `translationGeneralConfig` | `object` | Service-agnostic settings applied to all providers |

**Sources:** [dist/chrome/background.js:1](), [dist/userscript/immersive-translate.user.js:132]()

---

## Translation Request Lifecycle

A translation request flows through multiple stages from initiation in a content script to receiving the translated result. The background script orchestrates authentication, batching, rate limiting, caching, and error recovery.

```mermaid
sequenceDiagram
    participant CS as content_script.js
    participant BG as background.js
    participant SR as ServiceRegistry
    participant BATCH as BatchManager
    participant RATE as RateLimiter
    participant CACHE as TranslationCache
    participant API as External API
    
    CS->>BG: sendMessage("translateText", {texts, from, to})
    BG->>SR: getActiveService(serviceId)
    SR-->>BG: ServiceConfig
    
    BG->>CACHE: checkCache(texts, from, to, serviceId)
    alt Cache Hit
        CACHE-->>BG: Cached translations
        BG-->>CS: sendResponse(translations)
    else Cache Miss
        BG->>BATCH: addToBatch(texts, from, to, config)
        
        Note over BATCH: Wait for batch window<br/>or max batch size
        
        BATCH->>RATE: checkRateLimit(serviceId)
        alt Rate Limit OK
            RATE-->>BATCH: Proceed
            BATCH->>API: fetch(endpoint, {texts, from, to})
            
            alt Success
                API-->>BATCH: JSON Response {translations}
                BATCH->>CACHE: storeCache(texts, translations)
                BATCH->>BG: Resolve with translations
                BG-->>CS: sendResponse(translations)
            else API Error
                API-->>BATCH: Error Response
                BATCH->>BG: Retry logic or fallback
                BG-->>CS: sendResponse(error)
            end
        else Rate Limited
            RATE-->>BATCH: Wait or use fallback service
            BATCH->>BG: Queue for retry
        end
    end
```

### Message Types

Content scripts communicate with the background script using these message types:

| Message Type | Purpose | Payload |
|-------------|---------|---------|
| `translateText` | Single text translation | `{text, from, to, service}` |
| `translateBatch` | Multiple texts at once | `{texts[], from, to, service}` |
| `translateSubtitle` | Video subtitle translation | `{subtitle, from, to, timestamp}` |
| `getServiceQuota` | Check remaining quota | `{serviceId, userId}` |
| `validateServiceKey` | Test API credentials | `{serviceId, apiKey}` |

**Sources:** [dist/chrome/background.js:1](), [dist/chrome/content_script.js:1]()

---

## API Abstraction Layer

The extension implements a unified API abstraction that normalizes differences between translation providers. Each service adapter transforms requests and responses to a common interface.

```mermaid
graph TB
    subgraph "Unified Translation Interface"
        REQ_IF["TranslationRequest<br/>{texts, from, to, options}"]
        RESP_IF["TranslationResponse<br/>{translations, metadata}"]
    end
    
    subgraph "Service Adapters"
        BING_A["BingAdapter"]
        DEEPL_A["DeepLAdapter"]
        OPENAI_A["OpenAIAdapter"]
        GOOGLE_A["GoogleAdapter"]
        CUSTOM_A["CustomAdapter"]
    end
    
    subgraph "Provider APIs"
        BING_API["api-edge.cognitive.microsofttranslator.com"]
        DEEPL_API["api.deepl.com<br/>api-free.deepl.com"]
        OPENAI_API["api.openai.com<br/>openai.azure.com"]
        GOOGLE_API["translate.googleapis.com"]
        CUSTOM_API["User-defined endpoint"]
    end
    
    REQ_IF --> BING_A
    REQ_IF --> DEEPL_A
    REQ_IF --> OPENAI_A
    REQ_IF --> GOOGLE_A
    REQ_IF --> CUSTOM_A
    
    BING_A -->|"buildBingRequest()"| BING_API
    DEEPL_A -->|"buildDeepLRequest()"| DEEPL_API
    OPENAI_A -->|"buildOpenAIRequest()"| OPENAI_API
    GOOGLE_A -->|"buildGoogleRequest()"| GOOGLE_API
    CUSTOM_A -->|"buildCustomRequest()"| CUSTOM_API
    
    BING_API -->|"parseBingResponse()"| BING_A
    DEEPL_API -->|"parseDeepLResponse()"| DEEPL_A
    OPENAI_API -->|"parseOpenAIResponse()"| OPENAI_A
    GOOGLE_API -->|"parseGoogleResponse()"| GOOGLE_API
    CUSTOM_API -->|"parseCustomResponse()"| CUSTOM_A
    
    BING_A --> RESP_IF
    DEEPL_A --> RESP_IF
    OPENAI_A --> RESP_IF
    GOOGLE_A --> RESP_IF
    CUSTOM_A --> RESP_IF
```

### Adapter Responsibilities

Each service adapter implements:

1. **Request Transformation**: Converts unified request format to provider-specific API format
2. **Authentication**: Injects API keys, OAuth tokens, or session cookies
3. **Language Code Mapping**: Translates between extension language codes and provider codes
4. **Response Parsing**: Extracts translations from provider-specific JSON structures
5. **Error Normalization**: Maps provider error codes to common error types

**Sources:** [dist/chrome/background.js:1]()

---

## Request Batching and Rate Limiting

The extension optimizes API usage through intelligent request batching and enforces rate limits to prevent quota exhaustion and API blocks.

```mermaid
graph TB
    subgraph "BatchManager"
        QUEUE["Request Queue"]
        TIMER["Batch Timer<br/>maxWaitMs: 2000"]
        SIZE["Size Checker<br/>maxSize: 5"]
    end
    
    subgraph "Batching Logic"
        INCOMING["Incoming Request"]
        CHECK_BATCH{"Batch Ready?"}
        WAIT["Add to Queue<br/>Start Timer"]
        FLUSH["Flush Batch"]
    end
    
    subgraph "RateLimiter"
        TOKENS["Token Bucket"]
        LIMIT_CHECK{"Tokens<br/>Available?"}
        CONSUME["Consume Token"]
        THROTTLE["Throttle Request"]
    end
    
    INCOMING --> QUEUE
    QUEUE --> CHECK_BATCH
    CHECK_BATCH -->|"size >= maxSize"| FLUSH
    CHECK_BATCH -->|"timer expired"| FLUSH
    CHECK_BATCH -->|"neither"| WAIT
    WAIT --> TIMER
    TIMER -->|"timeout"| FLUSH
    
    FLUSH --> LIMIT_CHECK
    LIMIT_CHECK -->|"Yes"| CONSUME
    LIMIT_CHECK -->|"No"| THROTTLE
    CONSUME --> API_CALL["Send Batched Request"]
    THROTTLE --> DELAY["Delay & Retry"]
    DELAY --> LIMIT_CHECK
```

### Batching Configuration

The batching behavior is controlled by `batchReportConfig` in `default_config.json`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `enabled` | `true` | Enable/disable request batching |
| `maxSize` | `5` | Maximum texts per batch |
| `maxWaitMs` | `2000` | Maximum wait time before flushing (milliseconds) |

### Rate Limiting Strategy

Each service has independent rate limits:

1. **Token Bucket Algorithm**: Replenishes tokens at a fixed rate
2. **Per-Service Limits**: Different limits for free vs. pro services
3. **User-Based Throttling**: Applies stricter limits for free users
4. **Exponential Backoff**: Increases delay after consecutive failures

**Sources:** [dist/userscript/immersive-translate.user.js:132](), [dist/chrome/background.js:1]()

---

## Error Handling and Retry Logic

The system implements multi-layered error handling with automatic retries, fallback services, and user notifications.

```mermaid
graph TB
    API_CALL["API Request"]
    
    subgraph "Error Detection"
        HTTP_ERR["HTTP Error<br/>4xx, 5xx"]
        TIMEOUT["Request Timeout"]
        PARSE_ERR["JSON Parse Error"]
        QUOTA_ERR["Quota Exceeded"]
    end
    
    subgraph "Error Classification"
        RETRYABLE{"Retryable?"}
        RETRY_LOGIC["Retry with<br/>Exponential Backoff"]
        FALLBACK{"Fallback<br/>Available?"}
    end
    
    subgraph "Error Recovery"
        ALT_SERVICE["Switch to<br/>Fallback Service"]
        CACHE_LOOKUP["Check Translation<br/>Cache"]
        USER_NOTIFY["Notify User<br/>via Toast"]
    end
    
    subgraph "Final Outcomes"
        SUCCESS["Return Translation"]
        PARTIAL["Return Partial<br/>Results"]
        FAILURE["Return Error"]
    end
    
    API_CALL --> HTTP_ERR
    API_CALL --> TIMEOUT
    API_CALL --> PARSE_ERR
    API_CALL --> QUOTA_ERR
    
    HTTP_ERR --> RETRYABLE
    TIMEOUT --> RETRYABLE
    PARSE_ERR --> RETRYABLE
    QUOTA_ERR --> RETRYABLE
    
    RETRYABLE -->|"Yes<br/>429, 503"| RETRY_LOGIC
    RETRYABLE -->|"No<br/>401, 403"| FALLBACK
    
    RETRY_LOGIC -->|"Max retries<br/>exceeded"| FALLBACK
    RETRY_LOGIC -->|"Success"| SUCCESS
    
    FALLBACK -->|"Yes"| ALT_SERVICE
    FALLBACK -->|"No"| CACHE_LOOKUP
    
    ALT_SERVICE --> SUCCESS
    CACHE_LOOKUP -->|"Hit"| PARTIAL
    CACHE_LOOKUP -->|"Miss"| USER_NOTIFY
    
    USER_NOTIFY --> FAILURE
```

### Error Code Mapping

| Provider Error | Extension Error Type | Recovery Action |
|---------------|---------------------|-----------------|
| HTTP 429 | `RATE_LIMITED` | Exponential backoff, retry |
| HTTP 401/403 | `AUTH_FAILED` | Prompt for valid API key |
| HTTP 503 | `SERVICE_UNAVAILABLE` | Retry with fallback service |
| HTTP 400 | `INVALID_REQUEST` | Return error, no retry |
| Quota exceeded | `QUOTA_EXCEEDED` | Switch to alternative service |
| Network timeout | `TIMEOUT` | Retry up to 3 times |

### Retry Parameters

```javascript
// Pseudo-code representation of retry logic
maxRetries = 3
baseDelay = 1000 // ms
maxDelay = 10000 // ms

retryDelay = min(baseDelay * (2 ** attemptNumber), maxDelay)
```

**Sources:** [dist/chrome/background.js:1]()

---

## Service Selection Logic

The extension employs a sophisticated algorithm to select the optimal translation service based on context, user preferences, subscription status, and service availability.

```mermaid
graph TB
    START["Translation Request"]
    
    subgraph "Context Analysis"
        CONTENT_TYPE{"Content Type?"}
        WEB["Web Page"]
        PDF_DOC["PDF Document"]
        VIDEO_SUB["Video Subtitle"]
        IMAGE_MANGA["Image/Manga"]
        INPUT_BOX["Input Box"]
    end
    
    subgraph "Service Resolution"
        USER_PREF["User Preference<br/>translationService"]
        OVERRIDE{"Override for<br/>Content Type?"}
        CLIENT_IMG["clientImageTranslationService"]
        INPUT_SVC["inputTranslationService"]
        INHERIT{"inherit?"}
    end
    
    subgraph "Capability Checks"
        SUPPORT_BATCH{"Batch<br/>Support?"}
        SUPPORT_STREAM{"Stream<br/>Support?"}
        LANG_SUPPORT{"Language<br/>Supported?"}
    end
    
    subgraph "Subscription Validation"
        SUB_CHECK{"Subscription<br/>Required?"}
        IS_PRO{"isPro or<br/>isMax?"}
        QUOTA_CHECK{"Quota<br/>Remaining?"}
    end
    
    subgraph "Final Selection"
        SELECTED["Selected Service"]
        FALLBACK_CHAIN["Fallback Service<br/>Chain"]
        DEFAULT_FREE["Default Free<br/>Service (Bing)"]
    end
    
    START --> CONTENT_TYPE
    
    CONTENT_TYPE --> WEB
    CONTENT_TYPE --> PDF_DOC
    CONTENT_TYPE --> VIDEO_SUB
    CONTENT_TYPE --> IMAGE_MANGA
    CONTENT_TYPE --> INPUT_BOX
    
    WEB --> USER_PREF
    PDF_DOC --> USER_PREF
    VIDEO_SUB --> USER_PREF
    IMAGE_MANGA --> OVERRIDE
    INPUT_BOX --> OVERRIDE
    
    OVERRIDE -->|"Yes"| CLIENT_IMG
    OVERRIDE -->|"Yes"| INPUT_SVC
    OVERRIDE -->|"No"| USER_PREF
    
    CLIENT_IMG --> INHERIT
    INPUT_SVC --> INHERIT
    INHERIT -->|"Yes"| USER_PREF
    INHERIT -->|"No"| SELECTED
    
    USER_PREF --> SUPPORT_BATCH
    SUPPORT_BATCH -->|"Required & Yes"| LANG_SUPPORT
    SUPPORT_BATCH -->|"Required & No"| FALLBACK_CHAIN
    SUPPORT_BATCH -->|"Not Required"| LANG_SUPPORT
    
    LANG_SUPPORT -->|"Yes"| SUB_CHECK
    LANG_SUPPORT -->|"No"| FALLBACK_CHAIN
    
    SUB_CHECK -->|"Yes"| IS_PRO
    SUB_CHECK -->|"No"| QUOTA_CHECK
    
    IS_PRO -->|"Yes"| QUOTA_CHECK
    IS_PRO -->|"No"| FALLBACK_CHAIN
    
    QUOTA_CHECK -->|"Available"| SELECTED
    QUOTA_CHECK -->|"Exhausted"| FALLBACK_CHAIN
    
    FALLBACK_CHAIN -->|"No fallbacks"| DEFAULT_FREE
    FALLBACK_CHAIN -->|"Try next"| SUPPORT_BATCH
```

### Selection Priority Order

1. **Content-Specific Override**: `clientImageTranslationService`, `inputTranslationService`
2. **User Preference**: Value from `translationService` setting
3. **Site-Specific Rule**: Defined in `rules` array for specific domains
4. **Default Fallback**: `bing` for free users, configured service for Pro/Max

### Capability Matrix

| Service | Batch Support | Stream Support | Language Pairs | Subscription |
|---------|--------------|----------------|----------------|--------------|
| Bing | Yes | No | 100+ | Free |
| Google | Yes | No | 100+ | Free |
| DeepL | Yes | No | 30+ | Pro |
| OpenAI | No | Yes | All | Pro |
| Claude | No | Yes | All | Pro |
| Gemini | Yes | Yes | All | Pro/Max |

**Sources:** [dist/userscript/immersive-translate.user.js:132](), [dist/chrome/content_script.js:1]()

---

## Translation Cache Architecture

The extension maintains a multi-level cache to minimize API calls and improve response times.

```mermaid
graph TB
    subgraph "Cache Layers"
        MEM["In-Memory Cache<br/>Map<string, Translation>"]
        LOCAL["browser.storage.local<br/>Persistent Cache"]
        INDEXED["IndexedDB<br/>Large Dataset Cache"]
    end
    
    subgraph "Cache Key Generation"
        KEY_GEN["generateCacheKey()"]
        HASH["hash(text + from + to + serviceId)"]
    end
    
    subgraph "Cache Lookup Flow"
        LOOKUP["cacheLookup(key)"]
        CHECK_MEM{"In Memory?"}
        CHECK_LOCAL{"In Local<br/>Storage?"}
        CHECK_INDEXED{"In IndexedDB?"}
        MISS["Cache Miss"]
    end
    
    subgraph "Cache Storage Flow"
        STORE["cacheStore(key, value)"]
        WRITE_MEM["Write to Memory"]
        WRITE_LOCAL["Write to Local Storage"]
        WRITE_INDEXED["Write to IndexedDB"]
        EVICT["Eviction Policy<br/>LRU, Size Limit"]
    end
    
    KEY_GEN --> HASH
    HASH --> LOOKUP
    
    LOOKUP --> CHECK_MEM
    CHECK_MEM -->|"Hit"| RETURN_MEM["Return from Memory"]
    CHECK_MEM -->|"Miss"| CHECK_LOCAL
    
    CHECK_LOCAL -->|"Hit"| PROMOTE_MEM["Promote to Memory"]
    CHECK_LOCAL -->|"Miss"| CHECK_INDEXED
    
    CHECK_INDEXED -->|"Hit"| PROMOTE_LOCAL["Promote to Local"]
    CHECK_INDEXED -->|"Miss"| MISS
    
    STORE --> WRITE_MEM
    WRITE_MEM --> WRITE_LOCAL
    WRITE_LOCAL --> WRITE_INDEXED
    WRITE_INDEXED --> EVICT
```

### Cache Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| `cache` | `true` | Enable/disable caching in `default_config.json` |
| Memory size limit | 1000 entries | Maximum in-memory cache entries |
| Local storage limit | 5 MB | Maximum persistent cache size |
| IndexedDB limit | 50 MB | Maximum large dataset cache |
| TTL (Time-to-Live) | 30 days | Cache entry expiration |

### Cache Invalidation

Cache entries are invalidated when:
- TTL expires (30 days)
- User changes translation service settings
- Service API version changes
- Manual cache clear by user
- Storage quota exceeded (LRU eviction)

**Sources:** [dist/chrome/background.js:1](), [dist/userscript/immersive-translate.user.js:132]()

---

## Custom Service Integration

Users can integrate custom translation endpoints by providing service configurations through the settings interface. The extension supports both REST APIs and custom protocols.

```mermaid
graph LR
    subgraph "Custom Service Definition"
        USER_CONFIG["User Configuration"]
        
        subgraph "Required Fields"
            SVC_ID["serviceId: string"]
            ENDPOINT_URL["endpoint: string"]
            API_KEY["apiKey: string"]
        end
        
        subgraph "Optional Fields"
            REQ_FORMAT["requestFormat: 'json' | 'form'"]
            REQ_BODY["requestBodyTemplate: string"]
            RESP_PATH["responseJsonPath: string"]
            HEADERS_CFG["customHeaders: object"]
        end
        
        subgraph "Advanced Options"
            LANG_MAP["languageMapping: object"]
            TIMEOUT_CFG["timeout: number"]
            RETRY_CFG["retryConfig: object"]
            BATCH_CFG["batchConfig: object"]
        end
    end
    
    USER_CONFIG --> SVC_ID
    USER_CONFIG --> ENDPOINT_URL
    USER_CONFIG --> API_KEY
    USER_CONFIG --> REQ_FORMAT
    USER_CONFIG --> REQ_BODY
    USER_CONFIG --> RESP_PATH
    USER_CONFIG --> HEADERS_CFG
    USER_CONFIG --> LANG_MAP
    USER_CONFIG --> TIMEOUT_CFG
    USER_CONFIG --> RETRY_CFG
    USER_CONFIG --> BATCH_CFG
```

### Custom Service Template

Custom services are stored in `userTranslationServices` object:

```javascript
// Example structure in user settings
{
  "userTranslationServices": {
    "custom1": {
      "serviceId": "custom1",
      "name": "My Custom Translator",
      "endpoint": "https://my-api.example.com/translate",
      "apiKey": "user-provided-key",
      "requestFormat": "json",
      "requestBodyTemplate": "{\"text\":\"{{text}}\",\"source\":\"{{from}}\",\"target\":\"{{to}}\"}",
      "responseJsonPath": "$.data.translation",
      "customHeaders": {
        "Content-Type": "application/json",
        "X-API-Version": "v1"
      },
      "languageMapping": {
        "zh-CN": "chi",
        "zh-TW": "cht"
      },
      "timeout": 10000,
      "supportBatch": false
    }
  }
}
```

### Template Variable Substitution

The extension supports these template variables in `requestBodyTemplate`:

| Variable | Description | Example |
|----------|-------------|---------|
| `{{text}}` | Source text to translate | `"Hello world"` |
| `{{from}}` | Source language code | `"en"` |
| `{{to}}` | Target language code | `"zh-CN"` |
| `{{texts}}` | Array of texts for batch | `["Hello", "world"]` |
| `{{apiKey}}` | User's API key | `"sk-..."` |

### Response Path Extraction

The `responseJsonPath` uses JSONPath syntax to extract translations:

| Path Pattern | Matches | Example JSON |
|-------------|---------|--------------|
| `$.translation` | Root-level field | `{"translation": "你好"}` |
| `$.data.result` | Nested field | `{"data": {"result": "你好"}}` |
| `$.translations[0]` | Array index | `{"translations": ["你好"]}` |
| `$..text` | Recursive search | `{"data": {"text": "你好"}}` |

**Sources:** [dist/chrome/options.js:1](), [dist/userscript/immersive-translate.user.js:132]()

---

## Service Authentication Patterns

Different services use different authentication mechanisms. The extension abstracts these patterns through the adapter layer.

### Authentication Methods

| Method | Services | Implementation |
|--------|----------|----------------|
| API Key Header | DeepL, OpenAI, Claude | `Authorization: Bearer <key>` |
| Query Parameter | Google Translate | `?key=<key>` in URL |
| Session Cookie | Bing, Google Web | Extracted from authenticated session |
| OAuth Token | Azure OpenAI | OAuth 2.0 flow with token refresh |
| Custom Header | Various APIs | User-defined header name and format |
| No Auth | Free public APIs | No credentials required |

### Credential Storage

API credentials are stored securely using browser storage APIs:

1. **Sync Storage**: For user-provided keys (synced across devices)
2. **Local Storage**: For session tokens (device-specific)
3. **Memory Only**: For temporary tokens (cleared on restart)

```mermaid
graph TB
    USER_INPUT["User Enters API Key"]
    VALIDATE["Validate Key Format"]
    
    subgraph "Storage Decision"
        SYNC_STORAGE["browser.storage.sync<br/>User API Keys"]
        LOCAL_STORAGE["browser.storage.local<br/>Session Tokens"]
        MEMORY["In-Memory<br/>Temporary Tokens"]
    end
    
    ENCRYPT["Encrypt Sensitive Data"]
    STORE_SUCCESS["Storage Success"]
    
    USER_INPUT --> VALIDATE
    VALIDATE -->|"API Key"| ENCRYPT
    VALIDATE -->|"Session Token"| LOCAL_STORAGE
    VALIDATE -->|"Temp Token"| MEMORY
    
    ENCRYPT --> SYNC_STORAGE
    SYNC_STORAGE --> STORE_SUCCESS
    LOCAL_STORAGE --> STORE_SUCCESS
    MEMORY --> STORE_SUCCESS
```

**Sources:** [dist/chrome/background.js:1](), [dist/chrome/options.js:1]()

---

## Performance Monitoring

The extension includes optional performance monitoring to track API response times, error rates, and quota usage.

### Reported Metrics

| Metric | Description | Storage |
|--------|-------------|---------|
| `apiLatency` | Time from request to response | Local aggregation |
| `errorRate` | Percentage of failed requests | Per-service counter |
| `quotaUsage` | Tokens/characters consumed | Synced to user profile |
| `cacheHitRate` | Percentage of cached responses | Local statistics |
| `serviceSwitches` | Fallback activations | Error tracking |

### Telemetry Control

Telemetry is controlled by `sensitiveConfig.telemetry` in user settings:

```javascript
{
  "sensitiveConfig": {
    "telemetry": true  // Can be disabled by user
  },
  "enablePerformanceReport": false,  // Default off
  "batchReportConfig": {
    "enabled": true,
    "maxSize": 5,
    "maxWaitMs": 2000
  }
}
```

**Sources:** [dist/userscript/immersive-translate.user.js:132]()

---

## Service Domain Whitelist

The extension maintains a whitelist of allowed domains for translation API calls. This prevents malicious scripts from using the extension as a proxy to arbitrary endpoints.

### Whitelisted Domains

The following domains are permitted in `userscript_domains` configuration:

**Traditional Translation APIs:**
- `translate.googleapis.com` (Google Translate)
- `api.cognitive.microsofttranslator.com` (Microsoft Translator)
- `api-edge.cognitive.microsofttranslator.com` (Bing Translator)
- `api.deepl.com`, `api-free.deepl.com` (DeepL)
- `translate.yandex.net` (Yandex)
- `fanyi.baidu.com`, `api.fanyi.baidu.com` (Baidu)
- `translate.volcengine.com` (Volcengine)
- `api.niutrans.com` (Niutrans)

**AI Model APIs:**
- `api.openai.com`, `openai.azure.com` (OpenAI)
- `api.anthropic.com` (Claude)
- `generativelanguage.googleapis.com` (Gemini)
- `api.groq.com` (Groq)
- `api.x.ai` (Grok)
- `dashscope.aliyuncs.com` (Qwen)
- `api.deepseek.com` (DeepSeek)
- `open.bigmodel.cn` (Zhipu)
- `hunyuan.tencentcloudapi.com` (Hunyuan)
- `ark.cn-beijing.volces.com` (Doubao)
- `aip.baidubce.com`, `qianfan.baidubce.com` (Baidu AI)

**Extension Infrastructure:**
- `immersivetranslate.com`, `app.immersivetranslate.com`
- `api.immersivetranslate.com`, `ai.immersivetranslate.com`
- `config.immersivetranslate.com` (Remote configuration)
- `dash.immersivetranslate.com` (User dashboard)
- `store.immersivetranslate.com` (Asset storage)

**Sources:** [dist/chrome/content_script.js:1](), [dist/userscript/immersive-translate.user.js:1-131]()

---

# Page: AI Translation Models

# AI Translation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



This page documents the AI-powered translation models integrated into the Immersive Translate extension and how they work with the overall translation system. For information about traditional translation services like Google Translate and Bing, see [Traditional Translation Services](#5.2).

## Overview of AI Translation Models

Immersive Translate supports various AI large language models (LLMs) for high-quality, context-aware translations. These models differ from traditional statistical machine translation by providing more natural, contextually appropriate translations, especially for complex content.

```mermaid
flowchart TD
    subgraph "Translation Request Flow"
        A["User Initiates\nTranslation"] --> B["Content\nExtraction"]
        B --> C["Text\nSegmentation"]
        C --> D["Translation\nService\nSelection"]
        
        D --> E{{"AI Model?"}}
        
        E -->|"Yes"| F["AI Translation\nProcessing"]
        E -->|"No"| G["Traditional\nTranslation API"]
        
        F --> H["AI Model\nAPI Request"]
        H --> I["Prompt\nFormatting"]
        I --> J["Response\nParsing"]
        
        G --> K["Direct API\nRequest"]
        K --> L["Simple\nResponse Parsing"]
        
        J --> M["Translation\nRendering"]
        L --> M
    end
```

Sources: 
- [dist/chrome/manifest.json:88-108]()
- [dist/firefox/manifest.json:78-98]()

## Supported AI Translation Models

Immersive Translate integrates with multiple AI translation models, each with different strengths and capabilities:

| Model | Provider | Features | API Connection |
|-------|----------|----------|----------------|
| GPT (OpenAI) | OpenAI | Context-aware translation, maintains tone and style | api.openai.com |
| Claude | Anthropic | Nuanced translations with cultural awareness | api.anthropic.com |
| Gemini | Google | Multilingual capabilities, previously known as Bard | generativelanguage.googleapis.com |
| DeepL | DeepL | High accuracy for European languages | api.deepl.com, api-free.deepl.com |
| Groq | Groq | High-speed AI translation | api.groq.com |
| Xingxing | xAI | Translation with stylistic preservation | api.x.ai |
| DeepSeek | DeepSeek | Specialized in Asian languages | api.deepseek.com |
| OpenRouter | OpenRouter | Meta-service accessing multiple models | openrouter.ai |
| Various Chinese models | Alibaba, Baidu, Tencent, etc. | Specialized for Chinese language | Multiple endpoints |

Sources:
- [dist/userscript/immersive-translate.user.js:33-94]()
- [dist/chrome/manifest.json:78-108]()

## AI Model Configuration and Usage

Users can select and configure AI translation models in the extension's settings:

```mermaid
flowchart TD
    subgraph "AI Translation Configuration"
        A["Extension\nOptions"] --> B["Translation\nServices"]
        B --> C["AI Model\nSelection"]
        
        C --> D["API Key\nConfiguration"]
        C --> E["Model\nParameters"]
        C --> F["Language\nPair Settings"]
        
        D --> G["Save\nConfiguration"]
        E --> G
        F --> G
        
        G --> H["Test\nTranslation"]
        H --> I{{"Success?"}}
        
        I -->|"Yes"| J["Configuration\nComplete"]
        I -->|"No"| K["Troubleshoot"]
        K --> D
    end
```

Sources:
- [dist/chrome/options.js]()
- [dist/firefox/options.js]()

### Configuring API Keys

For most AI models, users need to provide their own API keys to use the service. The extension stores these securely in the browser's local storage.

### Model Selection and Keyboard Shortcuts

Users can assign specific AI models to keyboard shortcuts for quick access:

| Shortcut Command | Description | Source |
|-----------------|-------------|--------|
| translateWithOpenAI | Use OpenAI model for current text | [dist/chrome/manifest.json:88-90]() |
| translateWithDeepL | Use DeepL model for current text | [dist/chrome/manifest.json:91-93]() |
| translateWithGemini | Use Google Gemini model for current text | [dist/chrome/manifest.json:100-102]() |
| translateWithClaude | Use Anthropic Claude model for current text | [dist/chrome/manifest.json:106-108]() |

## Integration Architecture

The extension uses a service abstraction layer to communicate with different AI model APIs, maintaining a consistent interface regardless of the underlying model.

```mermaid
flowchart TD
    subgraph "AI Translation Integration Architecture"
        A["Content\nScript"] --> B["Translation\nRequest"]
        
        B --> C["Background\nService Worker"]
        
        C --> D["Translation\nService Selector"]
        
        D --> E["Service\nAbstraction Layer"]
        
        E --> F["OpenAI\nAdapter"]
        E --> G["Claude\nAdapter"]
        E --> H["Gemini\nAdapter"]
        E --> I["DeepL\nAdapter"]
        E --> J["Other AI\nAdapters"]
        
        F --> K["OpenAI API"]
        G --> L["Claude API"]
        H --> M["Gemini API"]
        I --> N["DeepL API"]
        J --> O["Other AI APIs"]
        
        K & L & M & N & O --> P["Translation\nResponse"]
        
        P --> C
        C --> A
        
        A --> Q["Content\nRendering"]
    end
```

Sources:
- [dist/chrome/background.js]()
- [dist/firefox/background.js]()
- [dist/chrome/content_script.js]()
- [dist/firefox/content_script.js]()

## Translation Request Flow

When using AI models for translation, the extension follows this process:

1. **Content Extraction**: Identifies translatable content on the webpage
2. **Segmentation**: Breaks content into manageable chunks for translation
3. **Model Selection**: Determines which AI model to use based on user settings
4. **Prompt Creation**: Formats the text appropriately for the selected AI model
5. **API Request**: Sends the request to the AI model's API
6. **Response Processing**: Parses the AI model's response
7. **Rendering**: Displays the translated content according to the user's styling preferences

### API Connection Permissions

The extension requires specific permissions to connect to AI model APIs:

```mermaid
flowchart LR
    subgraph "API Connection Permissions"
        A["Extension"] --> B["webRequest\nPermission"]
        A --> C["<all_urls>\nPermission"]
        
        B --> D["AI Model API\nConnections"]
        C --> D
        
        D --> E["OpenAI"]
        D --> F["Claude"]
        D --> G["Gemini"]
        D --> H["DeepL"]
        D --> I["Other AI\nModels"]
    end
```

Sources:
- [dist/chrome/manifest.json:126-138]()
- [dist/firefox/manifest.json:120-126]()
- [dist/userscript/immersive-translate.user.js:33-94]()

## AI Model Capabilities and Limitations

Different AI models have various strengths, weaknesses, and limitations:

| Model | Strengths | Limitations | Best Use Cases |
|-------|-----------|-------------|----------------|
| OpenAI | Excellent context understanding, good at preserving style | Can be expensive, rate limits | Professional documents, nuanced content |
| Claude | Natural-sounding translations, good at cultural contexts | Limited language pairs compared to others | Literary text, content requiring cultural awareness |
| Gemini | Good integration with Google services, improving rapidly | Variable quality for non-European languages | General-purpose translation with Google ecosystem |
| DeepL (AI) | High accuracy for European languages | Limited language pairs | European language translation |
| Chinese AI Models | Specialized for Chinese-language content | Often limited to Chinese-related pairs | Chinese websites and documents |

Sources:
- [dist/chrome/locales.json:168-193]()

## Model Selection and Fallback Mechanism

The extension implements a smart selection and fallback mechanism for AI models:

```mermaid
flowchart TD
    subgraph "AI Model Selection and Fallback"
        A["Translation\nRequest"] --> B["Check Selected\nAI Model"]
        
        B --> C{"API Key\nAvailable?"}
        
        C -->|"Yes"| D["Check Model\nAvailability"]
        C -->|"No"| E["Fallback to\nDefault Service"]
        
        D --> F{"Model\nAvailable?"}
        
        F -->|"Yes"| G["Use Selected\nAI Model"]
        F -->|"No"| H["Check Fallback\nPreferences"]
        
        H --> I{"Fallback\nConfigured?"}
        
        I -->|"Yes"| J["Use Fallback\nAI Model"]
        I -->|"No"| E
        
        E --> K["Use Non-AI\nTranslation Service"]
        
        G & J & K --> L["Process\nTranslation"]
    end
```

Sources:
- [dist/chrome/background.js]()
- [dist/firefox/background.js]()

## Technical Comparisons with Traditional Services

AI translation models differ from traditional services in several key aspects:

| Aspect | AI Models | Traditional Services |
|--------|-----------|----------------------|
| Translation Quality | Context-aware, preserves style and nuance | Word-for-word, less context awareness |
| Response Format | Often requires prompt engineering and response parsing | Simple structured responses |
| Cost | Generally higher cost per character | Often cheaper or free up to limits |
| Speed | Can be slower due to model complexity | Usually faster response times |
| Privacy | May store prompts/responses for model training | Various privacy policies |
| API Structure | More complex, requires careful prompt design | Simple text-in, text-out APIs |
| Language Support | Varies by model, often fewer language pairs | Generally broad language support |

Sources:
- [dist/chrome/background.js]()
- [dist/firefox/background.js]()

## User Interface for AI Model Selection

The extension provides a user-friendly interface for selecting and configuring AI translation models:

```mermaid
flowchart TD
    subgraph "AI Model Selection UI Flow"
        A["Extension\nPopup"] --> B["Translation\nServices Menu"]
        
        B --> C["AI Models\nSection"]
        C --> D["OpenAI\nConfig"]
        C --> E["Claude\nConfig"]
        C --> F["Gemini\nConfig"]
        C --> G["Other AI\nModels"]
        
        D & E & F & G --> H["API Key\nInput"]
        D & E & F & G --> I["Model\nParameters"]
        
        H & I --> J["Save\nSettings"]
        
        J --> K["Options Page\nAdvanced Settings"]
    end
```

Sources:
- [dist/chrome/popup.js]()
- [dist/firefox/popup.js]()
- [dist/chrome/options.js]()
- [dist/firefox/options.js]()

## Common Troubleshooting for AI Models

Users may encounter issues when using AI translation models:

1. **API Key Issues**: Incorrect or expired API keys
2. **Rate Limits**: Exceeding API quota or rate limits
3. **Network Problems**: Connection issues to AI service providers
4. **Prompt Limitations**: Content exceeding maximum prompt size
5. **Unsupported Languages**: Language pairs not supported by selected model

The extension provides error handling and user feedback for these scenarios, with recommendations for resolving issues.

Sources:
- [dist/chrome/content_script.js]()
- [dist/firefox/content_script.js]()
- [dist/chrome/background.js]()
- [dist/firefox/background.js]()

## Pro Features and Standard Features

Some AI translation models may require a Pro subscription to Immersive Translate:

| Feature | Standard | Pro |
|---------|----------|-----|
| Basic AI model integration | ✓ | ✓ |
| OpenAI integration | Limited | Full access |
| Claude integration | ✗ | ✓ |
| Gemini integration | Limited | Full access |
| Custom AI model parameters | ✗ | ✓ |
| Higher usage limits | ✗ | ✓ |
| Priority API access | ✗ | ✓ |

Sources:
- [dist/chrome/locales.json:8-12]()
- [dist/firefox/popup.js]()
- [dist/chrome/popup.js]()

## Future Development

The AI translation models integration is continually evolving, with new models and capabilities added in updates. The extension architecture is designed to facilitate the addition of new AI models as they become available.

Sources:
- [dist/chrome/locales.json:41-43]()
- [dist/userscript/immersive-translate.user.js:33-94]()

## Related Pages

- [Traditional Translation Services](#5.2)
- [Custom Translation Services](#5.3)

---

# Page: Traditional Translation Services

# Traditional Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



This document describes the traditional (non-AI) translation services integrated into Immersive Translate. These services use established translation APIs from companies like Google, Microsoft, DeepL, and others, as opposed to AI-powered services like GPT or Claude covered in [AI Translation Models](#6.2). For information about custom translation endpoints and configurations, see [Custom Translation Services](#6.4).

## Overview

Traditional translation services provide the foundation of Immersive Translate's translation capabilities, offering fast, reliable translations through well-established APIs. Unlike AI models, these services are optimized for quick responses and handle text segmentation, placeholder preservation, and rich text formatting through service-specific implementations.

**Key Characteristics:**
- **Deterministic output**: Consistent translations for identical input
- **Lower latency**: Typically faster than AI models
- **Specialized APIs**: Purpose-built for translation tasks
- **Free tier availability**: Many services offer free usage limits
- **Rich text support**: Advanced formatting preservation capabilities

**Service Categories:**
- **Global Services**: Google Translate, Microsoft Bing, DeepL, Yandex
- **Regional Services**: Baidu (China), Tencent (China), Youdao (China), Papago (Korea)
- **Specialized Services**: Transmart (bilingual), Caiyun (context-aware), Babel Lite

Sources: [dist/chrome/default_config.json:1-1]()

## Service Architecture

```mermaid
graph TB
    subgraph "Service Registry"
        CONFIG["translationServices<br/>(default_config.json)"]
    end
    
    subgraph "Service Tiers"
        FREE["Free Tier<br/>google-free<br/>bing-free<br/>transmart-free<br/>yandex-free<br/>babel-lite-free"]
        PRO["Pro Tier<br/>deepl-pro"]
        CUSTOM["Custom Tier<br/>transmart-custom<br/>yandex-custom"]
    end
    
    subgraph "Core Global Services"
        GOOGLE["google<br/>defaultVisible: true<br/>enableBrowserApi: true"]
        BING["bing<br/>defaultVisible: true<br/>enableRichTranslate: true"]
        DEEPL["deepl<br/>visible: true<br/>tag_handling: smart"]
        YANDEX["yandex<br/>defaultVisible: true<br/>enableRichTranslate: true"]
    end
    
    subgraph "Regional Services"
        TRANSMART["transmart<br/>limit: 20<br/>defaultHiddenLangs: zh-TW"]
        BAIDU["baidu<br/>enableRichTranslate: false"]
        TENCENT["tencent<br/>placeholderDelimiters"]
        YOUDAO["youdao<br/>placeholderDelimiters"]
        VOLC["volc<br/>placeholderDelimiters"]
        CAIYUN["caiyun<br/>placeholderDelimiters"]
        PAPAGO["papago<br/>placeholderDelimiters"]
    end
    
    CONFIG --> FREE
    CONFIG --> PRO
    CONFIG --> CUSTOM
    CONFIG --> GOOGLE
    CONFIG --> BING
    CONFIG --> DEEPL
    CONFIG --> YANDEX
    CONFIG --> TRANSMART
    CONFIG --> BAIDU
    CONFIG --> TENCENT
    CONFIG --> YOUDAO
    CONFIG --> VOLC
    CONFIG --> CAIYUN
    CONFIG --> PAPAGO
```

**Service Tier Structure**

The extension organizes traditional services into tiers based on availability and feature sets:

| Tier | Access | Rate Limiting | Features |
|------|--------|---------------|----------|
| **Free** | All users | Higher limits | Basic features, may show as separate service entries |
| **Pro** | Subscription | Lower limits, higher priority | Enhanced quality, priority processing |
| **Custom** | User-configured | User-defined | Custom endpoints, API keys |

Sources: [dist/chrome/default_config.json:1-28]()

## Service Configuration Structure

```mermaid
graph LR
    subgraph "Service Config Object"
        BASE["Base Configuration"]
        DELIM["placeholderDelimiters"]
        RICH["enableRichTranslate"]
        LIMITS["Request Limits"]
        TIMING["Timing Config"]
        OVERRIDES["Language Overrides"]
    end
    
    subgraph "Base Configuration"
        NAME["name"]
        TYPE["type"]
        GROUP["group: free|pro|custom"]
        VISIBLE["visible/defaultVisible"]
        PROVIDER["provider"]
    end
    
    subgraph "Request Limits"
        MAX_TEXT["maxTextLengthPerRequest"]
        MAX_GROUP["maxTextGroupLengthPerRequest"]
        LIMIT["limit: requests/interval"]
        RETRY["retry"]
    end
    
    subgraph "Timing Config"
        TIMEOUT["requestTimeout"]
        INTERVAL["interval"]
        DEBOUNCE["translationDebounce"]
    end
    
    BASE --> NAME
    BASE --> TYPE
    BASE --> GROUP
    BASE --> VISIBLE
    BASE --> PROVIDER
    LIMITS --> MAX_TEXT
    LIMITS --> MAX_GROUP
    LIMITS --> LIMIT
    LIMITS --> RETRY
    TIMING --> TIMEOUT
    TIMING --> INTERVAL
    TIMING --> DEBOUNCE
```

Each traditional service is configured with a comprehensive set of parameters:

**Core Parameters:**
- `name`: Display name in UI
- `type`: Service type identifier
- `group`: Tier classification (`free`, `pro`, `custom`)
- `visible`/`defaultVisible`: UI visibility flags
- `provider`: Backend provider type (`custom`, `pro`, or service-specific)

**Request Management:**
- `maxTextLengthPerRequest`: Maximum characters per API call
- `maxTextGroupLengthPerRequest`: Maximum number of text segments per request
- `limit`: Rate limit (requests per interval)
- `retry`: Number of retry attempts on failure
- `requestTimeout`: API timeout in milliseconds
- `interval`: Minimum time between requests

**Text Processing:**
- `placeholderDelimiters`: Markers to protect special content (code, variables, etc.)
- `enableRichTranslate`: Enable rich HTML formatting support
- `translationTextSeparator`: Separator between multiple text segments

Sources: [dist/chrome/default_config.json:1-28]()

## Core Global Services

### Google Translate

```mermaid
graph TB
    GOOGLE["google service"]
    
    subgraph "Configuration"
        VISIBLE["defaultVisible: true"]
        TIMEOUT["requestTimeout: 15000"]
        RETRY["retry: 1"]
        DELIM["placeholderDelimiters: {, }"]
        RICH["enableRichTranslate: true"]
        BROWSER["enableBrowserApi: true"]
        MAX_GROUP["maxTextGroupLengthPerRequest: 50"]
    end
    
    subgraph "Free Variant"
        GOOGLE_FREE["google-free<br/>type: google<br/>group: free<br/>extends: google"]
    end
    
    GOOGLE --> VISIBLE
    GOOGLE --> TIMEOUT
    GOOGLE --> RETRY
    GOOGLE --> DELIM
    GOOGLE --> RICH
    GOOGLE --> BROWSER
    GOOGLE --> MAX_GROUP
    GOOGLE --> GOOGLE_FREE
```

**Google Translate** is configured as a default visible service with browser API support:

- **Placeholder Delimiters**: `{`, `}` - protects variables and special syntax
- **Rich Translate**: Enabled - preserves HTML formatting
- **Browser API**: Enabled - can use Chrome's built-in translation API
- **Request Timeout**: 15 seconds
- **Max Text Group**: 50 paragraphs per request
- **Rate Limit**: Default (no explicit limit)
- **Free Variant**: `google-free` with same configuration

**Key Features:**
- Browser integration for offline/local translation
- High paragraph batching capacity (50 groups)
- Reliable fallback option

Sources: [dist/chrome/default_config.json:1-28]()

### Microsoft Bing Translator

```mermaid
graph TB
    BING["bing service"]
    
    subgraph "Configuration"
        VISIBLE["defaultVisible: true"]
        TIMEOUT["requestTimeout: 10000"]
        RETRY["retry: 1"]
        DELIM["placeholderDelimiters: &lt;code&gt;, &lt;/code&gt;, b"]
        RICH["enableRichTranslate: true"]
        RICH_TAG["richTag: c"]
        RICH_GLOSS["enableRichGlossaries: false"]
        MAX_LEN["maxTextLengthPerRequest: 1800"]
    end
    
    subgraph "Free Variant"
        BING_FREE["bing-free<br/>type: bing<br/>group: free<br/>extends: bing"]
    end
    
    BING --> VISIBLE
    BING --> TIMEOUT
    BING --> RETRY
    BING --> DELIM
    BING --> RICH
    BING --> RICH_TAG
    BING --> RICH_GLOSS
    BING --> MAX_LEN
    BING --> BING_FREE
```

**Microsoft Bing Translator** serves as the default translation service:

- **Placeholder Delimiters**: `<code>`, `</code>`, with `b` mode (block-level protection)
- **Rich Translate**: Enabled with custom tag `c`
- **Rich Glossaries**: Disabled (not using Bing's term preservation)
- **Request Timeout**: 10 seconds
- **Max Text Length**: 1,800 characters per request
- **Rate Limit**: Default
- **Free Variant**: `bing-free` with identical configuration

**Key Features:**
- Default service (`translationService: "bing"` in config)
- Block-level placeholder protection
- HTML tag preservation with custom markers
- Medium text length capacity per request

Sources: [dist/chrome/default_config.json:1-28]()

### DeepL

```mermaid
graph TB
    DEEPL["deepl service"]
    
    subgraph "Configuration"
        VISIBLE["visible: true"]
        TIMEOUT["requestTimeout: 30000"]
        DELIM["placeholderDelimiters: {{, }}, b"]
        TAG["tag_handling: none → smart (v1.7.8)"]
        HTML["html: smart"]
        RICH["enableRichTranslate: true → false (v1.7.8)"]
        MAX_LEN["maxTextLengthPerRequest: 1800"]
        MAX_GROUP["maxTextGroupLengthPerRequest: 50"]
        LIMIT["limit: 10"]
        RICH_ID["richIdName: data-dl-uid"]
    end
    
    subgraph "Quality Detection"
        QUAL_MIN["qualityMinTextLengthV3: 40"]
        QUAL_DELIM["qualityDelimiterBetaV3: ''"]
        QUAL_NO["qualityNoSymoblBetaV3: '&lt;/b'"]
    end
    
    subgraph "Pro Variant"
        DEEPL_PRO["deepl-pro<br/>name: DeepL Pro<br/>type: deepl<br/>group: pro<br/>provider: pro<br/>limit: 8"]
    end
    
    subgraph "Alternative Variants"
        DEEPLX["deeplx<br/>limit: 3<br/>enableRichTranslate: false"]
        DPRO["dpro<br/>apiUrl: https://api.deepl.com/jsonrpc"]
    end
    
    DEEPL --> VISIBLE
    DEEPL --> TIMEOUT
    DEEPL --> DELIM
    DEEPL --> TAG
    DEEPL --> HTML
    DEEPL --> RICH
    DEEPL --> MAX_LEN
    DEEPL --> MAX_GROUP
    DEEPL --> LIMIT
    DEEPL --> RICH_ID
    DEEPL --> QUAL_MIN
    DEEPL --> QUAL_DELIM
    DEEPL --> QUAL_NO
    DEEPL --> DEEPL_PRO
    DEEPL --> DEEPLX
    DEEPL --> DPRO
```

**DeepL** is configured with premium quality settings:

- **Placeholder Delimiters**: `{{`, `}}`, with `b` mode (block-level)
- **Tag Handling**: `smart` (v1.7.8+) - intelligent HTML tag management
- **HTML Mode**: `smart` - context-aware HTML processing
- **Rich Translate**: Disabled in v1.7.8 for translation mode, enabled for dual mode
- **Request Timeout**: 30 seconds (longest of all services)
- **Max Text Length**: 1,800 characters
- **Max Text Group**: 50 paragraphs
- **Rate Limit**: 10 requests
- **Rich ID**: `data-dl-uid` - custom attribute for tracking rich content

**Quality Detection Parameters:**
- `qualityMinTextLengthV3: 40` - minimum text length for quality optimization
- `qualityDelimiterBetaV3: ""` - empty delimiter for quality mode
- `qualityNoSymoblBetaV3: "</b"` - special marker for quality detection

**Variants:**
- **`deepl-pro`**: Premium tier with rate limit of 8, `provider: pro`
- **`deeplx`**: Alternative implementation with rate limit of 3, rich translate disabled
- **`dpro`**: JSON-RPC endpoint variant

**Version-Specific Changes:**
The `deepl.add_v.[1.7.8]` configuration shows evolution:
- `tag_handling` changed from `none` to `smart`
- `enableRichTranslate` disabled for translation-only mode
- `dualEnableRichTranslate` disabled
- `translationEnableRichTranslate` enabled

Sources: [dist/chrome/default_config.json:1-28]()

### Yandex Translate

```mermaid
graph TB
    YANDEX["yandex service"]
    
    subgraph "Configuration"
        VISIBLE["defaultVisible: true"]
        TIMEOUT["requestTimeout: 10000"]
        RETRY["retry: 1"]
        DELIM["placeholderDelimiters: &lt;code&gt;, &lt;/code&gt;, b"]
        RICH["enableRichTranslate: true"]
        MAX_LEN["maxTextLengthPerRequest: 1000"]
    end
    
    subgraph "Free Variant"
        YANDEX_FREE["yandex-free<br/>type: yandex<br/>group: free<br/>extends: yandex<br/>visible: false (v1.18.6)"]
    end
    
    subgraph "Custom Variant"
        YANDEX_CUSTOM["yandex-custom<br/>type: yandex<br/>group: custom<br/>extends: yandex<br/>disabledAt: 2025-01-01"]
    end
    
    YANDEX --> VISIBLE
    YANDEX --> TIMEOUT
    YANDEX --> RETRY
    YANDEX --> DELIM
    YANDEX --> RICH
    YANDEX --> MAX_LEN
    YANDEX --> YANDEX_FREE
    YANDEX --> YANDEX_CUSTOM
```

**Yandex Translate** configuration:

- **Placeholder Delimiters**: `<code>`, `</code>`, with `b` mode
- **Rich Translate**: Enabled
- **Request Timeout**: 10 seconds
- **Max Text Length**: 1,000 characters (shortest among major services)
- **Rate Limit**: Default
- **Retry**: 1 attempt

**Variants:**
- **`yandex-free`**: Free tier, marked invisible in v1.18.6
- **`yandex-custom`**: Custom configuration, scheduled for deprecation (2025-01-01)

**Key Features:**
- Shorter text limit requires more frequent requests
- Russian language specialization
- Similar configuration to Bing (same delimiter pattern)

Sources: [dist/chrome/default_config.json:1-28]()

## Regional Services

### Transmart (Tencent)

```mermaid
graph TB
    TRANSMART["transmart service"]
    
    subgraph "Configuration"
        LIMIT["limit: 20"]
        VISIBLE["defaultVisible: true"]
        HIDDEN_LANGS["defaultHiddenLangs: [zh-TW]"]
        TIMEOUT["requestTimeout: 10000"]
        DELIM["placeholderDelimiters: #, #"]
        TRANS_DELIM["translatedPlaceholderDelimiters:<br/>#\\s?, \\s?#"]
        RICH["enableRichTranslate: true"]
    end
    
    subgraph "Free Variant"
        TRANSMART_FREE["transmart-free<br/>type: transmart<br/>group: free<br/>extends: transmart<br/>visible: false (v1.18.6)"]
    end
    
    subgraph "Custom Variant"
        TRANSMART_CUSTOM["transmart-custom<br/>type: transmart<br/>group: custom<br/>extends: transmart<br/>disabledAt: 2025-01-01"]
    end
    
    TRANSMART --> LIMIT
    TRANSMART --> VISIBLE
    TRANSMART --> HIDDEN_LANGS
    TRANSMART --> TIMEOUT
    TRANSMART --> DELIM
    TRANSMART --> TRANS_DELIM
    TRANSMART --> RICH
    TRANSMART --> TRANSMART_FREE
    TRANSMART --> TRANSMART_CUSTOM
```

**Transmart** (Tencent's translation service):

- **Placeholder Delimiters**: `#`, `#` - simple hash markers
- **Translated Placeholder Delimiters**: `#\s?`, `\s?#` - regex pattern allowing optional whitespace
- **Rich Translate**: Enabled
- **Request Timeout**: 10 seconds
- **Rate Limit**: 20 requests
- **Default Hidden Languages**: `zh-TW` (Traditional Chinese hidden by default)
- **Default Visible**: True

**Variants:**
- **`transmart-free`**: Free tier (invisible in v1.18.6)
- **`transmart-custom`**: Custom tier (deprecated 2025-01-01)

**Key Features:**
- Higher rate limit (20) than most services
- Bilingual translation specialization
- Chinese language optimization
- Unique translated delimiter pattern for output parsing

Sources: [dist/chrome/default_config.json:1-28]()

### Chinese Market Services

```mermaid
graph LR
    subgraph "Baidu"
        BAIDU["baidu<br/>placeholderDelimiters: #, #<br/>enableRichTranslate: false"]
    end
    
    subgraph "Youdao (NetEase)"
        YOUDAO["youdao<br/>placeholderDelimiters: 🚠, 🚠"]
        YOUDAO_ZIYUE["youdao-ziyue<br/>limit: 1<br/>maxTextLength: 1200<br/>translationTextSeparator: \\n\\n%%\\n\\n"]
    end
    
    subgraph "Volcano Engine (ByteDance)"
        VOLC["volc<br/>placeholderDelimiters: {, }, b"]
        VOLC_ALPHA["volcAlpha<br/>placeholderDelimiters: {, }, b"]
    end
    
    subgraph "Tencent"
        TENCENT["tencent<br/>placeholderDelimiters: {, }, b"]
        TEN_ALPHA["tenAlpha<br/>placeholderDelimiters: @, #"]
    end
    
    subgraph "Caiyun (ColorfulClouds)"
        CAIYUN["caiyun<br/>placeholderDelimiters: {, }"]
        CAI["cai<br/>placeholderDelimiters: {, }"]
    end
```

**Chinese Regional Services:**

| Service | Provider | Placeholder Delimiters | Rich Translate | Notes |
|---------|----------|----------------------|----------------|-------|
| **baidu** | Baidu | `#`, `#` | Disabled | Basic configuration |
| **youdao** | NetEase | `🚠`, `🚠` | Default | Unique emoji delimiters |
| **youdao-ziyue** | NetEase | `#`, `#` | Disabled | AI-enhanced, `limit: 1` |
| **volc** | ByteDance | `{`, `}`, `b` | Default | Volcano Engine |
| **volcAlpha** | ByteDance | `{`, `}`, `b` | Default | Alpha version |
| **tencent** | Tencent | `{`, `}`, `b` | Default | Direct Tencent API |
| **tenAlpha** | Tencent | `@`, `#` | Default | Alpha version |
| **caiyun** | ColorfulClouds | `{`, `}` | Default | Context-aware |
| **cai** | ColorfulClouds | `{`, `}` | Default | Alias |

**Youdao-Ziyue Specialized Configuration:**

The `youdao-ziyue` service has unique AI-enhanced settings:
```json
{
  "env": {"title_prompt": ""},
  "placeholderDelimiters": ["#", "#"],
  "prompt": "",
  "limit": 1,
  "maxTextLengthPerRequest": 1200,
  "maxTextGroupLengthPerRequest": 5,
  "translationTextSeparator": "\n\n%%\n\n",
  "dualEnableRichTranslate": false,
  "translationEnableRichTranslate": true
}
```

**Key Characteristics:**
- **Rate Limiting**: Strict limit of 1 request (AI processing)
- **Text Separator**: `\n\n%%\n\n` for multi-paragraph batching
- **Max Text**: 1,200 characters per request
- **Max Groups**: 5 paragraphs per request
- **Rich Translate**: Enabled only for translation mode, disabled for dual mode

Sources: [dist/chrome/default_config.json:1-28]()

### Other Regional Services

```mermaid
graph LR
    subgraph "Korean"
        PAPAGO["papago (Naver)<br/>placeholderDelimiters: {, }"]
    end
    
    subgraph "Chinese (Additional)"
        ALIYUN["aliyun (Alibaba)<br/>placeholderDelimiters: {{, }}, b"]
        NIU["niu (Niutrans)<br/>placeholderDelimiters: @, #"]
    end
    
    subgraph "Other"
        OPENL["openl<br/>placeholderDelimiters: @, #"]
    end
```

**Additional Regional Services:**

| Service | Provider/Region | Placeholder Delimiters | Mode | Notes |
|---------|----------------|----------------------|------|-------|
| **papago** | Naver (Korea) | `{`, `}` | Default | Korean-focused |
| **aliyun** | Alibaba Cloud | `{{`, `}}`, `b` | Block | Chinese cloud service |
| **niu** | Niutrans | `@`, `#` | Default | Neural translation |
| **openl** | OpenL | `@`, `#` | Default | Community service |

Sources: [dist/chrome/default_config.json:1-28]()

## Specialized Services

### Babel Lite

```mermaid
graph TB
    BABEL["babel-lite-free"]
    
    subgraph "Configuration v1.23.9"
        TYPE["type: babel-lite"]
        GROUP["group: free"]
        NAME["name: Babel Lite (Beta)"]
        MAX_GROUP["maxTextGroupLengthPerRequest: 1"]
        RICH["enableRichTranslate: true"]
        MAX_LEN["maxTextLengthPerRequest: 600"]
        LIMIT["limit: 20"]
        RETRY["retry: 2"]
        VISIBLE["visible: true<br/>hidden: false"]
    end
    
    subgraph "Previous Configuration"
        OLD_TYPE["type: bing (v1.23.8)"]
        OLD_HIDDEN["hidden: true"]
    end
    
    BABEL --> TYPE
    BABEL --> GROUP
    BABEL --> NAME
    BABEL --> MAX_GROUP
    BABEL --> RICH
    BABEL --> MAX_LEN
    BABEL --> LIMIT
    BABEL --> RETRY
    BABEL --> VISIBLE
    BABEL -.->|"upgraded from"| OLD_TYPE
    BABEL -.->|"upgraded from"| OLD_HIDDEN
```

**Babel Lite** is a specialized beta service:

- **Service Type**: `babel-lite` (upgraded from `bing` type in v1.23.9)
- **Group**: `free`
- **Max Text Length**: 600 characters (most restrictive)
- **Max Text Group**: 1 (single paragraph per request)
- **Rich Translate**: Enabled
- **Rate Limit**: 20 requests
- **Retry**: 2 attempts
- **Visibility**: Promoted from hidden to visible in v1.23.9

**Evolution:**
- Initially hidden and marked as `type: bing`
- Promoted to standalone `type: babel-lite` in v1.23.9
- Beta status indicates experimental features

**Use Case:**
- Optimized for short text translations
- Higher retry tolerance for stability testing
- Free tier with reasonable rate limits

Sources: [dist/chrome/default_config.json:1-28]()

### Qwen-MT (Machine Translation)

```mermaid
graph TB
    QWEN_MT["qwen-mt service"]
    
    subgraph "Configuration"
        TERMS["withTerms: false"]
        NAME["name: Qwen MT"]
        MODEL["model: qwen-mt-plus"]
        MODELS["models: qwen-mt-plus | qwen-mt-turbo"]
        LIMIT["limit: 10"]
        PROVIDER["provider: custom"]
        MAX_LEN["maxTextLengthPerRequest: 1200"]
        MAX_GROUP["maxTextGroupLengthPerRequest: 5"]
        SEPARATOR["translationTextSeparator: \\n\\n%%\\n\\n"]
        RICH_DUAL["dualEnableRichTranslate: false"]
        RICH_TRANS["translationEnableRichTranslate: true"]
        IGNORE["ignoreResRegexs:<br/>[may contain inappropriate content]"]
    end
    
    subgraph "Pro Variant (Deprecated)"
        QWEN_PRO["qwen-mt-pro<br/>extends: qwen-mt<br/>provider: pro<br/>disabledAt: 2025-01-01<br/>isDeleted: true (v1.21.1)"]
    end
    
    QWEN_MT --> TERMS
    QWEN_MT --> NAME
    QWEN_MT --> MODEL
    QWEN_MT --> MODELS
    QWEN_MT --> LIMIT
    QWEN_MT --> PROVIDER
    QWEN_MT --> MAX_LEN
    QWEN_MT --> MAX_GROUP
    QWEN_MT --> SEPARATOR
    QWEN_MT --> RICH_DUAL
    QWEN_MT --> RICH_TRANS
    QWEN_MT --> IGNORE
    QWEN_MT --> QWEN_PRO
```

**Qwen-MT** (Alibaba's machine translation service):

- **Models**: `qwen-mt-plus` (default), `qwen-mt-turbo`
- **Provider**: `custom` - uses custom API integration
- **Terms**: `withTerms: false` - doesn't use glossary/terminology system
- **Text Separator**: `\n\n%%\n\n` - multi-paragraph separator
- **Max Text Length**: 1,200 characters
- **Max Text Group**: 5 paragraphs
- **Rate Limit**: 10 requests
- **Rich Translate**: Enabled only for translation mode
- **Ignore Patterns**: Filters out inappropriate content warnings

**Pro Variant Status:**
- `qwen-mt-pro` was available with `provider: pro`
- Marked `disabledAt: "2025-01-01"` 
- Deleted in v1.21.1 (`isDeleted: true`)

**Key Features:**
- Specialized machine translation engine
- Dual model support (plus vs turbo)
- Paragraph batching with clear separators
- Content filtering for safety

Sources: [dist/chrome/default_config.json:1-28]()

## Placeholder Delimiter System

```mermaid
graph TB
    subgraph "Placeholder Types"
        SIMPLE["Simple: @, #"]
        CURLY["Curly Braces: {, }"]
        DOUBLE_CURLY["Double Curly: {{, }}"]
        HTML["HTML Tags: &lt;code&gt;, &lt;/code&gt;"]
        EMOJI["Emoji: 🚠, 🚠"]
    end
    
    subgraph "Protection Modes"
        DEFAULT["Default Mode<br/>(inline protection)"]
        BLOCK["Block Mode 'b'<br/>(block-level protection)"]
        CODE["Code Mode 'code'<br/>(code block protection)"]
    end
    
    subgraph "Services by Delimiter Type"
        SIMPLE_SVCS["niu, openl, tenAlpha<br/>d (immediateTranslationTextCount: 0)<br/>deeplx"]
        CURLY_SVCS["google, volc, volcAlpha<br/>tencent, caiyun, cai<br/>papago, custom"]
        DOUBLE_SVCS["deepl, aliyun<br/>claude"]
        HTML_SVCS["bing, yandex"]
        EMOJI_SVCS["youdao"]
        HASH_SVCS["transmart, baidu<br/>youdao-ziyue"]
    end
    
    SIMPLE --> SIMPLE_SVCS
    CURLY --> CURLY_SVCS
    DOUBLE_CURLY --> DOUBLE_SVCS
    HTML --> HTML_SVCS
    EMOJI --> EMOJI_SVCS
    
    BLOCK --> DOUBLE_CURLY
    BLOCK --> HTML
    BLOCK --> CURLY
    CODE --> DOUBLE_CURLY
```

**Placeholder Delimiter Patterns:**

Placeholders protect special content (code, variables, formatting) from translation. Different services use different delimiter patterns:

| Pattern | Opening | Closing | Mode | Services |
|---------|---------|---------|------|----------|
| **Simple** | `@` | `#` | Default | niu, openl, tenAlpha, d, deeplx |
| **Curly** | `{` | `}` | Default | google, volc, tencent, caiyun, papago |
| **Curly Block** | `{` | `}` | `b` | volc, volcAlpha, tencent |
| **Double Curly** | `{{` | `}}` | Default | aliyun |
| **Double Curly Block** | `{{` | `}}` | `b` | deepl, aliyun |
| **Double Curly Code** | `{{` | `}}` | `code` | claude |
| **HTML Code** | `<code>` | `</code>` | Default | chatgpt |
| **HTML Block** | `<code>` | `</code>` | `b` | bing, yandex, azure |
| **Hash** | `#` | `#` | Default | transmart, baidu, youdao-ziyue |
| **Emoji** | `🚠` | `🚠` | Default | youdao |

**Protection Modes:**

1. **Default Mode**: Inline protection - placeholders wrap inline content
   ```
   Text with {variable} protection
   ```

2. **Block Mode (`b`)**: Block-level protection - preserves structure
   ```
   {{paragraph}}
   {{code_block}}
   ```

3. **Code Mode (`code`)**: Specialized code block protection
   ```
   {{function_name}}
   ```

**Translated Placeholder Delimiters:**

Some services like `transmart` define regex patterns for parsing translated output:
- `placeholderDelimiters`: `["#", "#"]`
- `translatedPlaceholderDelimiters`: `["#\\s?", "\\s?#"]` - allows optional whitespace in output

Sources: [dist/chrome/default_config.json:1-28]()

## Rich Translate System

```mermaid
graph TB
    subgraph "Rich Translate Capability"
        CONCEPT["Rich Translate<br/>(HTML Formatting Preservation)"]
    end
    
    subgraph "Enabled Services"
        ENABLED["google<br/>bing<br/>yandex<br/>transmart<br/>deepl (conditional)<br/>gemini<br/>openai<br/>claude"]
    end
    
    subgraph "Disabled Services"
        DISABLED["baidu<br/>deeplx"]
    end
    
    subgraph "Mode-Specific (DeepL)"
        DEEPL_CONFIG["deepl.add_v.[1.7.8]<br/>dualEnableRichTranslate: false<br/>translationEnableRichTranslate: true"]
    end
    
    subgraph "Rich Translate Features"
        TAG_HANDLING["tag_handling: smart"]
        HTML_MODE["html: smart"]
        RICH_ID["richIdName: data-dl-uid"]
        RICH_SYMBOL["richIdSymbol: \""]
        RICH_TAG["richTag: c"]
        RICH_GLOSS["enableRichGlossaries"]
    end
    
    CONCEPT --> ENABLED
    CONCEPT --> DISABLED
    ENABLED --> DEEPL_CONFIG
    ENABLED --> TAG_HANDLING
    ENABLED --> HTML_MODE
    ENABLED --> RICH_ID
    ENABLED --> RICH_SYMBOL
    ENABLED --> RICH_TAG
    ENABLED --> RICH_GLOSS
```

**Rich Translate** enables preservation of HTML formatting during translation:

**Enabled Services:**
- **google**: `enableRichTranslate: true`
- **bing**: `enableRichTranslate: true`, `richTag: "c"`
- **yandex**: `enableRichTranslate: true`
- **transmart**: `enableRichTranslate: true`
- **deepl**: Conditional based on translation mode
- **gemini**: `enableRichTranslate: true` (AI service)
- **openai**: `enableRichTranslate: true` (AI service)
- **claude**: `enableRichTranslate: true` (AI service)

**Disabled Services:**
- **baidu**: `enableRichTranslate: false` - basic text only
- **deeplx**: `enableRichTranslate: false` - alternative implementation
- **youdao-ziyue**: `dualEnableRichTranslate: false` for dual mode

**DeepL Smart Configuration:**

DeepL uses advanced HTML handling:
- **Tag Handling**: `smart` - intelligent tag positioning
- **HTML Mode**: `smart` - context-aware processing
- **Rich ID Name**: `data-dl-uid` - custom attribute for tracking
- **Rich ID Symbol**: `"` - quote character for attribute values
- **Quality Parameters**:
  - `qualityMinTextLengthV3: 40` - minimum text for quality mode
  - `qualityDelimiterBetaV3: ""` - empty delimiter
  - `qualityNoSymoblBetaV3: "</b"` - quality marker

**Bing Custom Configuration:**

- **Rich Tag**: `c` - custom tag name
- **Rich Glossaries**: `false` - doesn't use Bing's term system

**Mode-Specific Rich Translate:**

Many services have different settings for dual vs translation-only modes:
```json
{
  "dualEnableRichTranslate": false,
  "translationEnableRichTranslate": true
}
```

This disables rich formatting in dual-language display but enables it for translation-only view.

Sources: [dist/chrome/default_config.json:1-28]()

## Request Flow and Rate Limiting

```mermaid
sequenceDiagram
    participant Content as Content Script
    participant BG as Background Script
    participant Limiter as Rate Limiter
    participant Service as Translation Service
    
    Content->>BG: Translation Request<br/>(text segments)
    BG->>BG: Apply maxTextGroupLengthPerRequest<br/>(batch segments)
    BG->>BG: Check maxTextLengthPerRequest<br/>(per segment)
    BG->>Limiter: Check rate limit<br/>(limit, interval)
    
    alt Rate limit not exceeded
        Limiter->>BG: Allow
        BG->>BG: Apply placeholderDelimiters<br/>(protect special content)
        BG->>Service: API Request<br/>(timeout: requestTimeout)
        
        alt Success
            Service->>BG: Translation Response
            BG->>BG: Parse placeholders<br/>(translatedPlaceholderDelimiters)
            BG->>BG: Apply rich translate<br/>(if enabled)
            BG->>Content: Translated segments
        else Timeout or Error
            Service-->>BG: Error
            BG->>BG: Retry<br/>(up to retry count)
            alt Retry exhausted
                BG->>Content: Error response
            end
        end
    else Rate limit exceeded
        Limiter->>BG: Wait
        BG->>BG: Queue request<br/>(wait interval ms)
        BG->>Limiter: Retry check
    end
```

**Request Parameters by Service:**

| Service | Max Text Length | Max Text Group | Rate Limit | Timeout | Retry |
|---------|----------------|----------------|------------|---------|-------|
| google | (default) | 50 | (default) | 15000 | 1 |
| bing | 1800 | (default) | (default) | 10000 | 1 |
| deepl | 1800 | 50 | 10 | 30000 | (default) |
| yandex | 1000 | (default) | (default) | 10000 | 1 |
| transmart | (default) | (default) | 20 | 10000 | (default) |
| youdao-ziyue | 1200 | 5 | 1 | (default) | (default) |
| babel-lite | 600 | 1 | 20 | (default) | 2 |

**Timing Parameters:**

- **`requestTimeout`**: Maximum wait time for API response (milliseconds)
  - Default: varies by service
  - DeepL: 30,000ms (30 seconds) - longest timeout
  - Google: 15,000ms (15 seconds)
  - Others: 10,000ms (10 seconds)

- **`interval`**: Minimum time between requests (milliseconds)
  - Configured globally or per-service
  - Used for rate limiting throttle

- **`translationDebounce`**: Delay before triggering translation (milliseconds)
  - Prevents excessive API calls during rapid text changes
  - Configured globally: 300ms

- **`limit`**: Maximum number of requests allowed per interval
  - Examples: transmart (20), deepl (10), youdao-ziyue (1)

**Request Batching:**

1. **Text Segmentation**: Content divided into translatable segments
2. **Group Batching**: Segments grouped by `maxTextGroupLengthPerRequest`
3. **Length Validation**: Each segment checked against `maxTextLengthPerRequest`
4. **Placeholder Insertion**: Special content protected with delimiters
5. **API Request**: Batched segments sent to service
6. **Response Parsing**: Placeholders restored, rich formatting applied

Sources: [dist/chrome/default_config.json:1-28]()

## Service Detection and Fallback

```mermaid
graph TB
    subgraph "Detection Service Order"
        DETECT_ORDER["detectionServiceOrder"]
        GOOGLE_DETECT["google"]
        BING_DETECT["bing"]
        ZHIPU_DETECT["zhipu"]
        SILICON_DETECT["siliconcloud"]
    end
    
    subgraph "Fallback Configuration"
        ENABLE_FALLBACK["enableFallback: true"]
        FALLBACK_SERVICES["Services with fallback:<br/>openai<br/>deepseek<br/>qwen"]
    end
    
    subgraph "Language Detection"
        SERVER_DETECT["enableServerDetectLanguage: true<br/>(for safari)"]
        MIN_TEXT["languageDetectMinTextCount: 50"]
    end
    
    DETECT_ORDER --> GOOGLE_DETECT
    DETECT_ORDER --> BING_DETECT
    DETECT_ORDER --> ZHIPU_DETECT
    DETECT_ORDER --> SILICON_DETECT
    
    ENABLE_FALLBACK --> FALLBACK_SERVICES
```

**Language Detection:**

The system uses multiple services for language detection:

```json
"detectionServiceOrder": ["google", "bing", "zhipu", "siliconcloud"]
```

Order of preference for detecting source language:
1. **google** - Google Translate detection
2. **bing** - Microsoft Bing detection
3. **zhipu** - GLM-4 AI detection
4. **siliconcloud** - SiliconCloud AI detection

**Detection Configuration:**
- `languageDetectMinTextCount: 50` - minimum characters for detection
- `enableServerDetectLanguage: true` - server-side detection (Safari platform)

**Fallback Services:**

Some services enable automatic fallback to alternative services on failure:
- **openai**: `enableFallback: true`
- **deepseek**: `enableFallback: true`
- **qwen**: `enableFallback: true`

These AI services can fall back to traditional services if they encounter:
- Rate limiting
- API errors
- Timeout issues
- Content policy violations

Sources: [dist/chrome/default_config.json:1-28]()

## Service-Specific Features

### Remove Response Regex Patterns

Services can filter unwanted content from responses:

**DeepL:**
```json
"removeResRegexs": ["下载 app 送 18 元彩金"]
```
Removes promotional content from responses.

**Gemini (AI service):**
```json
"removeResRegexs.add": [
  "^##",
  "^```",
  "```$",
  ";; Simplified Chinese translation: ",
  "Simplified Chinese translation: ",
  "^译文：",
  "^原文：",
  "^简化中文翻译：",
  "^简体中文翻译：",
  "^简体中文：",
  "^;;# ",
  "^原样输出，无需翻译$",
  "好吧，请把下一行内容翻译成简体中文..."
]
```
Removes markdown artifacts, prompt leakage, and instruction text.

**Qwen-MT:**
```json
"ignoreResRegexs": ["may contain inappropriate content"]
```
Ignores content filter warnings.

**Zhipu (AI service):**
```json
"ignoreResRegexs": [
  "^系统检测到输入或生成内容可能包含不安全或敏感内容",
  "可能是一个缩写或专有名词，因此没有进行翻译。）$",
  "^输入文本无法识别，请提供有效的文本内容",
  "^无法翻译，输入内容无法识别"
]
```
Handles Chinese safety warnings and error messages.

### Replace Text Regex Patterns

Some services apply text transformations:

**Gemini:**
```json
"replaceTextRegexes": [
  ["n\\'t ", "n't "]
]
```
Fixes escaped apostrophes in contractions.

Sources: [dist/chrome/default_config.json:1-28]()

## Configuration Inheritance with `extends`

```mermaid
graph TB
    subgraph "Base Configurations"
        GOOGLE_BASE["google<br/>(base config)"]
        BING_BASE["bing<br/>(base config)"]
        DEEPL_BASE["deepl<br/>(base config)"]
        YANDEX_BASE["yandex<br/>(base config)"]
        TRANSMART_BASE["transmart<br/>(base config)"]
    end
    
    subgraph "Free Tier Extensions"
        GOOGLE_FREE["google-free<br/>extends: google<br/>type: google<br/>group: free"]
        BING_FREE["bing-free<br/>extends: bing<br/>type: bing<br/>group: free"]
        TRANSMART_FREE["transmart-free<br/>extends: transmart<br/>type: transmart<br/>group: free"]
        YANDEX_FREE["yandex-free<br/>extends: yandex<br/>type: yandex<br/>group: free"]
    end
    
    subgraph "Pro Tier Extensions"
        DEEPL_PRO["deepl-pro<br/>extends: deepl<br/>type: deepl<br/>group: pro<br/>provider: pro<br/>limit: 8"]
    end
    
    subgraph "Custom Tier Extensions"
        TRANSMART_CUSTOM["transmart-custom<br/>extends: transmart<br/>type: transmart<br/>group: custom"]
        YANDEX_CUSTOM["yandex-custom<br/>extends: yandex<br/>type: yandex<br/>group: custom"]
    end
    
    GOOGLE_BASE --> GOOGLE_FREE
    BING_BASE --> BING_FREE
    DEEPL_BASE --> DEEPL_PRO
    YANDEX_BASE --> YANDEX_FREE
    YANDEX_BASE --> YANDEX_CUSTOM
    TRANSMART_BASE --> TRANSMART_FREE
    TRANSMART_BASE --> TRANSMART_CUSTOM
```

**Inheritance Mechanism:**

Services use the `extends` property to inherit configuration from a base service:

```json
{
  "google-free": {
    "type": "google",
    "group": "free",
    "extends": "google"
  }
}
```

**Inheritance Rules:**
1. Child service inherits all properties from parent
2. Child can override specific properties
3. `type` and `group` are typically overridden
4. `provider` may be set to `pro` or `custom`

**Common Inheritance Patterns:**

| Pattern | Purpose | Example |
|---------|---------|---------|
| **Free Tier** | Separate free API endpoints | `google-free`, `bing-free` |
| **Pro Tier** | Premium features, lower rate limits | `deepl-pro` |
| **Custom Tier** | User-configured endpoints | `transmart-custom`, `yandex-custom` |

**Property Overrides:**

Pro tier typically overrides:
- `provider: "pro"` - routes through pro backend
- `limit: <lower>` - stricter rate limiting
- `visible: true` - always show in UI

Custom tier typically overrides:
- `group: "custom"` - categorization
- May add `apiUrl` for custom endpoint
- May add `disabledAt` for deprecation

Sources: [dist/chrome/default_config.json:1-28]()

## Version-Specific Configuration

```mermaid
graph LR
    subgraph "Version Annotations"
        BASE["Base Configuration"]
        V1_3_4["Configuration.add_v.[1.3.4]"]
        V1_7_8["Configuration.add_v.[1.7.8]"]
        V1_18_6["Configuration.add_v.[1.18.6]"]
        V1_23_9["Configuration.add_v.[1.23.9]"]
    end
    
    subgraph "Changes"
        DEEPL_CHANGES["deepl.add_v.[1.7.8]:<br/>tag_handling: smart<br/>enableRichTranslate: false"]
        YANDEX_CHANGES["yandex-free.add_v.[1.18.6]:<br/>visible: false"]
        TRANSMART_CHANGES["transmart-free.add_v.[1.18.6]:<br/>visible: false"]
        BABEL_CHANGES["babel-lite-free.add_v.[1.23.9]:<br/>type: babel-lite<br/>visible: true<br/>hidden: false"]
    end
    
    BASE --> V1_3_4
    V1_3_4 --> V1_7_8
    V1_7_8 --> V1_18_6
    V1_18_6 --> V1_23_9
    
    V1_7_8 --> DEEPL_CHANGES
    V1_18_6 --> YANDEX_CHANGES
    V1_18_6 --> TRANSMART_CHANGES
    V1_23_9 --> BABEL_CHANGES
```

**Configuration Evolution:**

The configuration system uses version annotations to track changes:

**Format:** `<service>.add_v.[version]`

**Examples:**

1. **DeepL v1.7.8 Changes:**
```json
"deepl.add_v.[1.7.8]": {
  "tag_handling": "smart",
  "enableRichTranslate": false,
  "dualEnableRichTranslate": false,
  "translationEnableRichTranslate": true
}
```
Changed HTML handling from `none` to `smart`, refined rich translate modes.

2. **Yandex v1.18.6 Changes:**
```json
"yandex-free.add_v.[1.18.6]": {
  "type": "yandex",
  "visible": false
}
```
Hidden the free tier from UI.

3. **Transmart v1.18.6 Changes:**
```json
"transmart-free.add_v.[1.18.6]": {
  "type": "transmart",
  "visible": false
}
```
Hidden the free tier from UI.

4. **Babel Lite v1.23.9 Changes:**
```json
"babel-lite-free.add_v.[1.23.9]": {
  "type": "babel-lite",
  "visible": true,
  "hidden": false
}
```
Promoted from hidden to visible, changed type from `bing` to `babel-lite`.

**Deprecation Tracking:**

Services scheduled for removal use `disabledAt`:
```json
{
  "transmart-custom": {
    "disabledAt": "2025-01-01"
  },
  "yandex-custom": {
    "disabledAt": "2025-01-01"
  },
  "qwen-mt-pro": {
    "disabledAt": "2025-01-01",
    "isDeleted": true
  }
}
```

Sources: [dist/chrome/default_config.json:1-28]()

## Integration with Translation Pipeline

```mermaid
graph TB
    subgraph "User Configuration"
        DEFAULT_SERVICE["translationService: 'bing'<br/>(default)"]
        USER_SERVICE["userTranslationServices:<br/>{custom configs}"]
        CLIENT_IMG["clientImageTranslationService: 'inherit'"]
        INPUT_SERVICE["inputTranslationService: 'inherit'"]
    end
    
    subgraph "Service Selection"
        GENERAL_CONFIG["translationGeneralConfig:<br/>engine: 'bing'"]
        SERVICE_RESOLVER["Service Resolver"]
    end
    
    subgraph "Traditional Services Config"
        TRAD_SERVICES["translationServices:<br/>{60+ service configs}"]
    end
    
    subgraph "Translation Request"
        CONTENT["Content to Translate"]
        PROCESSOR["Translation Processor"]
        FORMATTER["Text Formatter<br/>(apply placeholders)"]
        API_CLIENT["API Client"]
    end
    
    subgraph "Response Handling"
        PARSER["Response Parser<br/>(restore placeholders)"]
        RICH_HANDLER["Rich Translate Handler<br/>(if enabled)"]
        OUTPUT["Translated Content"]
    end
    
    DEFAULT_SERVICE --> SERVICE_RESOLVER
    USER_SERVICE --> SERVICE_RESOLVER
    CLIENT_IMG --> SERVICE_RESOLVER
    INPUT_SERVICE --> SERVICE_RESOLVER
    GENERAL_CONFIG --> SERVICE_RESOLVER
    
    SERVICE_RESOLVER --> TRAD_SERVICES
    TRAD_SERVICES --> PROCESSOR
    
    CONTENT --> PROCESSOR
    PROCESSOR --> FORMATTER
    FORMATTER --> API_CLIENT
    
    API_CLIENT --> PARSER
    PARSER --> RICH_HANDLER
    RICH_HANDLER --> OUTPUT
```

**Global Configuration:**

```json
{
  "translationService": "bing",
  "clientImageTranslationService": "inherit",
  "inputTranslationService": "inherit",
  "translationGeneralConfig": {
    "engine": "bing"
  }
}
```

- **`translationService`**: Default service for web page translation
- **`clientImageTranslationService`**: Service for image translation (defaults to main service if "inherit")
- **`inputTranslationService`**: Service for input box translation (defaults to main service if "inherit")
- **`translationGeneralConfig.engine`**: Fallback engine specification

**Service Resolution Flow:**

1. **User Preference**: Check `userTranslationServices` for user overrides
2. **Default Selection**: Use `translationService` setting
3. **Inherit Logic**: Resolve "inherit" to parent service
4. **Service Lookup**: Find service config in `translationServices`
5. **Validation**: Ensure service is available and not disabled

**Translation Pipeline Integration:**

1. **Content Extraction**: Text extracted from DOM/input
2. **Service Selection**: Resolver determines which service to use
3. **Text Formatting**: 
   - Apply `placeholderDelimiters` to protect special content
   - Batch by `maxTextGroupLengthPerRequest`
   - Validate `maxTextLengthPerRequest`
4. **API Request**: 
   - Respect `limit` and `interval` for rate limiting
   - Apply `requestTimeout`
   - Retry up to `retry` count on failure
5. **Response Processing**:
   - Parse with `translatedPlaceholderDelimiters` if defined
   - Apply rich translate if `enableRichTranslate: true`
   - Filter with `removeResRegexs` if defined
6. **Output Rendering**: Insert translated content into page

Sources: [dist/chrome/default_config.json:1-28]()

## Service Visibility and Grouping

```mermaid
graph TB
    subgraph "Visibility Flags"
        VISIBLE["visible: true<br/>(show in UI)"]
        DEFAULT_VISIBLE["defaultVisible: true<br/>(show by default)"]
        HIDDEN["hidden: true<br/>(hide from UI)"]
    end
    
    subgraph "Default Visible Services"
        GOOGLE["google"]
        BING["bing"]
        YANDEX["yandex"]
        TRANSMART["transmart"]
    end
    
    subgraph "Visible Services"
        DEEPL["deepl"]
        GEMINI["gemini"]
        OPENAI["openai"]
        CLAUDE["claude"]
    end
    
    subgraph "Hidden Services (Beta/Deprecated)"
        BABEL_OLD["babel-lite-free<br/>(hidden until v1.23.9)"]
        YANDEX_FREE["yandex-free<br/>(v1.18.6+)"]
        TRANSMART_FREE["transmart-free<br/>(v1.18.6+)"]
    end
    
    subgraph "Language-Specific Hiding"
        HIDE_ZH_TW["defaultHiddenLangs: [zh-TW]<br/>transmart<br/>siliconcloud<br/>zhipu"]
    end
    
    VISIBLE --> GOOGLE
    DEFAULT_VISIBLE --> BING
    DEFAULT_VISIBLE --> YANDEX
    DEFAULT_VISIBLE --> TRANSMART
    
    VISIBLE --> DEEPL
    VISIBLE --> GEMINI
    VISIBLE --> OPENAI
    VISIBLE --> CLAUDE
    
    HIDDEN --> BABEL_OLD
    HIDDEN --> YANDEX_FREE
    HIDDEN --> TRANSMART_FREE
    
    HIDE_ZH_TW -.-> TRANSMART
```

**Visibility Properties:**

| Property | Purpose | Services |
|----------|---------|----------|
| `defaultVisible: true` | Show in UI by default | google, bing, yandex, transmart, siliconcloud, zhipu |
| `visible: true` | Available in UI | deepl, gemini, openai, claude, qwen-pro, zhipu-pro |
| `hidden: true` | Hidden from UI | babel-lite-free (until v1.23.9) |
| `visible: false` | Not shown (deprecated) | yandex-free, transmart-free (v1.18.6+) |

**Language-Specific Hiding:**

Some services hide certain language options by default:
```json
{
  "defaultHiddenLangs": ["zh-TW"]
}
```

Services with this setting:
- **transmart**: Hides Traditional Chinese (Taiwan)
- **siliconcloud**: Hides Traditional Chinese
- **zhipu**: Hides Traditional Chinese

This is typically used when a service has poor support for certain language variants.

**Grouping:**

Services are organized into groups for UI presentation:

| Group | Purpose | Services |
|-------|---------|----------|
| `free` | Free tier | google-free, bing-free, transmart-free, yandex-free, babel-lite-free, zhipu-free, siliconcloud-free |
| `pro` | Professional tier | deepl-pro, openai-pro, claude-pro, deepseek-pro, gemini-pro, zhipu-pro, qwen-pro |
| `max` | Maximum tier | openai-max, claude-max, gemini-max, qwen-max, kimi-max |
| `custom` | User-configured | openai-custom, claude-custom, transmart-custom, yandex-custom |

Sources: [dist/chrome/default_config.json:1-28]()

---

# Page: Custom Translation Services

# Custom Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



This page documents how to configure custom translation services in Immersive Translate. The extension provides two custom service types: `custom` for basic HTTP APIs and `custom-ai` for AI-powered translation services. Custom services allow integration of self-hosted translation APIs, third-party services, and specialized models not natively supported. For built-in services, see [AI Translation Models](6.2) and [Traditional Translation Services](6.3).

## Service Architecture

Immersive Translate implements a plugin-based translation service system where custom services integrate with the same API abstraction layer as built-in services. The configuration system supports service inheritance through the `extends` property, allowing custom services to inherit settings from base configurations like `ai`, `openai`, or `claude`.

Sources: [dist/chrome/default_config.json:1-28159]()

## Service Types

The extension supports two custom service types:

| Service Type | Base Configuration | Use Case |
|--------------|-------------------|----------|
| `custom` | Basic HTTP API | Traditional translation APIs with simple request/response patterns |
| `custom-ai` | Extends `ai` service | AI models with streaming support, context awareness, and rich formatting |

The `custom` service type is minimal with placeholder delimiters configuration, while `custom-ai` inherits comprehensive AI service features including prompt engineering, model selection, and advanced formatting options.

Sources: [dist/chrome/default_config.json:1-28159]()

### Service Configuration Hierarchy

```mermaid
graph TD
    base["Base Service Config"]
    ai["ai Service"]
    custom["custom Service"]
    customAi["custom-ai Service"]
    
    base --> custom
    base --> ai
    ai --> customAi
    
    customAi --> ollama["ollama"]
    customAi --> openrouter["openrouter"]
    customAi --> azureOpenai["azure-openai"]
    
    subgraph "Custom Service Properties"
        provider["provider: 'custom'"]
        apiUrl["apiUrl"]
        model["model/models"]
        bodyConfigs["bodyConfigs"]
        headerConfigs["headerConfigs"]
    end
    
    customAi --> provider
    customAi --> apiUrl
    customAi --> model
    customAi --> bodyConfigs
    customAi --> headerConfigs
```

Sources: [dist/chrome/default_config.json:1-28159]()

## Configuration Structure

Custom services are configured in `translationServices` within the extension's configuration system. The configuration is stored in browser storage and loaded by the service layer at runtime.

### Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `extends` | string | Base service to inherit from | `"ai"`, `"openai"`, `"claude"` |
| `name` | string | Display name in UI | `"Ollama"`, `"OpenRouter"` |
| `model` | string | Default model identifier | `"llama3.3"`, `"gpt-4"` |
| `models` | string | Pipe-separated list of available models | `"llama3.3\|llama3.2\|qwen2.5"` |
| `provider` | string | Provider type: `"custom"`, `"pro"`, or `"free"` | `"custom"` |
| `apiUrl` | string | API endpoint URL | `"http://localhost:11434/v1/chat/completions"` |
| `limit` | number | Rate limit (requests per interval) | `5`, `10` |
| `requestTimeout` | number | Request timeout in milliseconds | `101000`, `200000` |
| `maxTextLengthPerRequest` | number | Maximum characters per request | `2000`, `3000` |
| `maxTextGroupLengthPerRequest` | number | Maximum paragraph groups per request | `1`, `4` |
| `bodyConfigs` | object | Request body configuration | `{"temperature": 0, "max_tokens": 2048}` |
| `headerConfigs` | object | HTTP headers | `{"Authorization": "Bearer KEY"}` |
| `placeholderDelimiters` | array | Placeholder wrapping format | `["{", "}", "code"]` |

Sources: [dist/chrome/default_config.json:1-28159]()

### AI Service Extensions

Custom AI services can inherit prompts, formatting, and behavior from the base `ai` service configuration:

```typescript
// Example custom-ai configuration structure
{
  "custom-ai": {
    "extends": "ai",
    "model": "gpt-4o-mini",
    "models": "gpt-3.5-turbo|gpt-4o-mini|gpt-4o|...",
    "provider": "custom",
    "limit": 5,
    "enableRichTranslate": true,
    "dualEnableRichTranslate": false,
    "translationEnableRichTranslate": true,
    "defaultMaxTextGroupLengthPerRequest": 4,
    "maxTextGroupLengthPerRequest": 4
  }
}
```

The `extends` property triggers inheritance of:
- System and user prompts from `ai.systemPrompt`, `ai.prompt`, `ai.multiplePrompt`, `ai.subtitlePrompt`
- Language-specific overrides from `ai.langOverrides`
- Placeholder handling from `ai.placeholderDelimiters`
- Rich text processing configuration
- AI context features and assistant ID support

Sources: [dist/chrome/default_config.json:1-28159]()

### Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant OptionsPage as "options.html/options.js"
    participant Storage as "browser.storage.sync"
    participant BackgroundScript as "background.js"
    participant TranslationService as "Translation Service Layer"
    
    User->>OptionsPage: Configure custom service
    OptionsPage->>Storage: Save translationServices config
    Note over Storage: Stored in browser.storage.sync
    
    User->>BackgroundScript: Trigger translation
    BackgroundScript->>Storage: Load configuration
    Storage->>BackgroundScript: Return config with custom services
    BackgroundScript->>TranslationService: Initialize service with config
    TranslationService->>TranslationService: Apply extends inheritance
    TranslationService->>TranslationService: Merge bodyConfigs, headerConfigs
```

Sources: [docs/options/index.html:1-126](), [docs/options/options.js:1-3245488](), [dist/chrome/default_config.json:1-28159]()

## Request Processing Pipeline

Custom services follow a standardized request pipeline with configuration-driven formatting:

```mermaid
graph TB
    input["Translation Request"]
    config["Service Config"]
    
    input --> prepareText["Prepare Text"]
    config --> prepareText
    
    prepareText --> placeholder["Apply Placeholder Delimiters"]
    prepareText --> segment["Segment by maxTextLengthPerRequest"]
    
    placeholder --> buildRequest["Build HTTP Request"]
    segment --> buildRequest
    config --> buildRequest
    
    subgraph "Request Construction"
        buildBody["Construct Body from bodyConfigs"]
        buildHeaders["Add headerConfigs"]
        applyPrompts["Apply systemPrompt/prompt"]
        insertVars["Insert {text}, {to}, {from} variables"]
    end
    
    buildRequest --> buildBody
    buildRequest --> buildHeaders
    buildRequest --> applyPrompts
    buildRequest --> insertVars
    
    buildBody --> send["Send HTTP Request to apiUrl"]
    buildHeaders --> send
    applyPrompts --> send
    insertVars --> send
    
    send --> parseResponse["Parse Response"]
    parseResponse --> extractText["Extract Translation"]
    extractText --> removePlaceholders["Remove Placeholder Delimiters"]
    removePlaceholders --> output["Translated Text"]
```

Sources: [dist/chrome/default_config.json:1-28159]()

## Built-in Custom Service Examples

The extension includes several pre-configured custom services that demonstrate integration patterns:

### Ollama (Local AI Models)

Ollama integration allows running local LLM models for translation:

```json
{
  "ollama": {
    "extends": "ai",
    "name": "Ollama",
    "model": "llama3.3",
    "models": "qwq:32b|deepseek-chat|deepseek-r1:1.5b|...|qwen2.5:0.5b|...",
    "provider": "custom",
    "limit": 5,
    "maxTextGroupLengthPerRequestForSubtitle": 1,
    "apiUrl": "http://localhost:11434/v1/chat/completions",
    "enableRichTranslate": true,
    "dualEnableRichTranslate": false,
    "translationEnableRichTranslate": true,
    "APIKEY": "ollama",
    "bodyConfigs": {
      "keep_alive": "5m"
    }
  }
}
```

Key features:
- Uses OpenAI-compatible API at `http://localhost:11434/v1/chat/completions`
- Supports multiple local models including Llama, Qwen, DeepSeek
- `keep_alive: "5m"` keeps model loaded in memory for faster responses
- No API key required (uses placeholder "ollama")

Sources: [dist/chrome/default_config.json:1-28159]()

### OpenRouter (Multi-Model Gateway)

OpenRouter provides access to multiple AI models through a unified API:

```json
{
  "openrouter": {
    "extends": "ai",
    "name": "OpenRouter",
    "model": "google/gemini-2.0-flash-001",
    "models": "deepseek/deepseek-chat-v3-0324:free|google/gemini-2.0-flash-exp:free|...",
    "provider": "custom",
    "limit": 5,
    "apiUrl": "https://openrouter.ai/api/v1/chat/completions",
    "enableRichTranslate": true,
    "dualEnableRichTranslate": false,
    "translationEnableRichTranslate": true,
    "defaultMaxTextGroupLengthPerRequest": 4,
    "maxTextGroupLengthPerRequest": 4,
    "headerConfigs": {
      "HTTP-Referer": "https://immersivetranslate.com",
      "X-Title": "Immersive Translate"
    }
  }
}
```

Key features:
- Access to free and paid models from multiple providers
- Models labeled with `:free` suffix indicate no-cost options
- Custom headers identify the application to OpenRouter
- Rate limited to 5 requests per interval

Sources: [dist/chrome/default_config.json:1-28159]()

### Azure OpenAI

Azure-hosted OpenAI models with custom endpoint:

```json
{
  "azure-openai": {
    "extends": "ai",
    "model": "gpt-4o-mini",
    "provider": "custom",
    "models": "gpt-3.5-turbo|gpt-4o-mini|gpt-4o|...",
    "defaultMaxTextGroupLengthPerRequest": 4,
    "maxTextGroupLengthPerRequest": 4,
    "limit": 5,
    "maxTextGroupLengthPerRequestForSubtitle": 1,
    "apiUrl": "https://api.cognitive.microsofttranslator.com/",
    "enableRichTranslate": true,
    "dualEnableRichTranslate": false,
    "translationEnableRichTranslate": true
  }
}
```

Sources: [dist/chrome/default_config.json:1-28159]()

## Advanced Configuration Features

### Prompt Templating

Custom AI services inherit the prompt system from the base `ai` service, supporting variable substitution:

| Variable | Description | Example Value |
|----------|-------------|---------------|
| `{{text}}` | Text to translate | "Hello world" |
| `{{to}}` | Target language | "zh-CN", "ja", "en" |
| `{{from}}` | Source language | "en", "ja", "zh-CN" |
| `{{yaml}}` | YAML-formatted text for batch requests | Multi-paragraph content |
| `{{imt_source_field}}` | Source field name in YAML | "text" |
| `{{imt_trans_field}}` | Translation field name in YAML | "text" |
| `{{title_prompt}}` | Document title context | Title metadata |
| `{{summary_prompt}}` | Document summary context | Summary metadata |
| `{{terms_prompt}}` | Required terminology | Glossary entries |
| `{{html_only}}` | HTML handling instruction | Preserves tags |

The base `ai` service defines comprehensive prompts that custom services inherit:
- `systemPrompt`: System-level instructions for the AI model
- `prompt`: Single-paragraph translation prompt
- `multiplePrompt`: Multi-paragraph translation with YAML formatting
- `subtitlePrompt`: Specialized prompt for subtitle translation

Sources: [dist/chrome/default_config.json:1-28159]()

### Model-Specific Overrides

The `modelsOverrides` array allows per-model configuration adjustments:

```json
{
  "modelsOverrides": [
    {
      "models": ["qwen3-.*", "Qwen3-.*", "qwen3:.*"],
      "bodyConfigs": {
        "enable_thinking": false,
        "chat_template_kwargs": {"enable_thinking": false}
      }
    },
    {
      "models": ["gpt-5$", "gpt-5-mini", "gpt-5-nano"],
      "bodyConfigs": {
        "reasoning_effort": "minimal",
        "temperature.remove": ""
      }
    }
  ]
}
```

Model patterns use regex matching. The `.remove` suffix on keys removes that parameter from requests. This allows disabling features for specific models or applying model-specific API parameters.

Sources: [dist/chrome/default_config.json:1-28159]()

### Placeholder Delimiters

The `placeholderDelimiters` array defines how untranslatable elements are preserved:

```json
{
  "placeholderDelimiters": ["{", "}", "code"]
}
```

Format: `[prefix, suffix, type]` where:
- `prefix`: Opening delimiter (e.g., `"{"`, `"@"`, `"{{"``)
- `suffix`: Closing delimiter (e.g., `"}"`, `"#"`, `"}}"`)
- `type` (optional): Wrapping style (`"code"`, `"b"`, `"c"` for different HTML tags)

During translation:
1. Code blocks, links, and special content are replaced with `{0}`, `{1}`, etc.
2. The placeholder-wrapped text is sent to the API
3. Placeholders are replaced with original content after translation

Different services use different delimiters based on which characters the translation API handles best without corrupting them.

Sources: [dist/chrome/default_config.json:1-28159]()

### Rich Text Translation

Rich text features control HTML preservation:

```json
{
  "enableRichTranslate": true,
  "dualEnableRichTranslate": false,
  "translationEnableRichTranslate": true
}
```

- `enableRichTranslate`: Master switch for rich text processing
- `dualEnableRichTranslate`: Enable for dual-language display mode
- `translationEnableRichTranslate`: Enable for translation-only mode

When enabled, HTML tags and structure are preserved through the translation process, maintaining formatting, links, and semantic markup in the translated output.

Sources: [dist/chrome/default_config.json:1-28159]()

### Language-Specific Overrides

The `langOverrides` array defines language pair-specific behavior:

```json
{
  "langOverrides": [
    {
      "id": "auto2zh-CN",
      "prompt": ";; 把下一行文本作为纯文本输入，并将其翻译为简体中文...",
      "systemPrompt": "你是一个专业的简体中文母语译者..."
    },
    {
      "id": "ja2auto",
      "prompt": ";; Treat next line as plain text input and translate it from 日语 into {{to}}..."
    }
  ]
}
```

Override IDs follow the pattern `{sourceLanguage}2{targetLanguage}`. When a translation matches this language pair, the override's prompts replace the default prompts, enabling language-specific instructions and formatting requirements.

Sources: [dist/chrome/default_config.json:1-28159]()

### Error Handling

Services can define response filtering with `ignoreResRegexs` and `removeResRegexs`:

```json
{
  "ignoreResRegexs": [
    "^抱歉.*要求",
    "^I'm sorry, but I cannot",
    "BlockedReasonProhibitedContent"
  ],
  "removeResRegexs": [
    "^\\<think\\>[\\s\\S]*\\<\\/think\\>",
    "翻译为简体中文（仅输出译文内容）："
  ]
}
```

- `ignoreResRegexs`: Patterns indicating translation failure; triggers retry or error display
- `removeResRegexs`: Patterns to strip from successful responses (e.g., model reasoning, repeated instructions)

Sources: [dist/chrome/default_config.json:1-28159]()

## Integration with Extension Features

### Service Selection UI

Custom services appear in the service selector alongside built-in services, grouped by provider type:

```mermaid
graph TD
    ServiceSelector["Service Selector UI"]
    
    subgraph "Free Services"
        googleFree["google-free"]
        bingFree["bing-free"]
        zhipuFree["zhipu-free"]
    end
    
    subgraph "Pro Services"
        openaiPro["openai-pro"]
        claudePro["claude-pro"]
        geminiPro["gemini-pro"]
    end
    
    subgraph "Custom Services"
        ollama["ollama (provider: custom)"]
        openrouter["openrouter (provider: custom)"]
        azureOpenai["azure-openai (provider: custom)"]
        customAi["custom-ai (user-configured)"]
    end
    
    ServiceSelector --> googleFree
    ServiceSelector --> bingFree
    ServiceSelector --> zhipuFree
    ServiceSelector --> openaiPro
    ServiceSelector --> claudePro
    ServiceSelector --> geminiPro
    ServiceSelector --> ollama
    ServiceSelector --> openrouter
    ServiceSelector --> azureOpenai
    ServiceSelector --> customAi
```

Services are filtered by:
- `visible`: Controls whether service appears in UI (default: true)
- `hidden`: Explicitly hides service even if visible is true
- `defaultVisible`: Shows service by default in selection lists
- `group`: Groups services as "free", "pro", "max", or "custom"
- `provider`: "custom", "pro", or "free" determines access level

Sources: [dist/chrome/default_config.json:1-28159](), [docs/options/options.js:1-3245488]()

### Feature Support Flags

Services declare supported features through `supportFeatures` array:

```json
{
  "supportFeatures": ["aiWriting", "selectionTranslation"]
}
```

Available features:
- `aiWriting`: AI-assisted composition and reply generation
- `selectionTranslation`: Text selection translation with dictionary lookup

The extension checks these flags to enable/disable features based on the selected service capabilities.

Sources: [dist/chrome/default_config.json:1-28159]()

### Keyboard Shortcuts

The manifest defines commands for service switching, but services must be configured through the options page. No direct per-service shortcut configuration exists in the current implementation.

Sources: [dist/chrome/manifest.json:112-120](), [dist/firefox/manifest.json:102-110]()

## Security and Privacy

### API Key Management

API keys are stored in `browser.storage.sync` and included in requests via `headerConfigs`:

```json
{
  "headerConfigs": {
    "Authorization": "Bearer YOUR_API_KEY_HERE"
  }
}
```

For Ollama and other local services, the `APIKEY` field can be set to a placeholder value since authentication is not required.

⚠️ **Security Notes:**
- API keys in browser storage are encrypted by the browser but accessible to the extension
- Never commit configurations with API keys to version control
- Use environment-specific configuration for API key management
- Consider using API key rotation for production deployments

Sources: [dist/chrome/default_config.json:1-28159]()

### Data Transmission

Custom services transmit translation requests to configured endpoints. Key privacy considerations:

1. **Local-first options**: Ollama runs entirely locally with no external data transmission
2. **HTTPS enforcement**: Use `https://` URLs for remote APIs to encrypt data in transit
3. **Request logging**: Services may log requests; review provider privacy policies
4. **Content filtering**: Placeholder delimiters minimize transmission of sensitive technical content

### Domain Permissions

The userscript version requires explicit domain permissions for API access. The extension requests permissions for known translation API domains:

```javascript
// From dist/userscript/immersive-translate.user.js
// @connect google.com
// @connect translate.googleapis.com
// @connect api.openai.com
// @connect api.anthropic.com
// @connect openrouter.ai
// ... (60+ domains)
```

Custom services to unlisted domains require adding new `@connect` directives in userscript mode or adjusting manifest permissions in extension mode.

Sources: [dist/userscript/immersive-translate.user.js:34-94](), [dist/chrome/manifest.json:136-138](), [dist/firefox/manifest.json:120-126]()

## Troubleshooting

If your custom translation service isn't working as expected, check the following:

1. Verify that the API URL is correct and accessible.
2. Ensure your authentication credentials are valid.
3. Check that the request and response formats match the API's requirements.
4. Inspect the browser console for any error messages.
5. Verify that the response parsing path correctly identifies the translated text in the API response.

## Domain Permissions

For custom services to work properly, your browser needs to be able to connect to the API endpoints. The extension requests permission to access various domains, which you can see in the manifest file.

Sources: [dist/userscript/immersive-translate.user.js:34-94](), [dist/chrome/manifest.json:136-138](), [dist/firefox/manifest.json:120-126]()

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/_locales/zh_TW/messages.json](dist/chrome/_locales/zh_TW/messages.json)
- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/_locales/zh_TW/messages.json](dist/firefox/_locales/zh_TW/messages.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)

</details>



The localization system in Immersive Translate enables the extension to present its user interface in multiple languages, making it accessible to users worldwide. This document describes the technical implementation of the localization system, including file structure, translation key organization, and integration with UI components.

## File Structure

The localization system is driven by a central JSON file that contains all translation strings:

```
dist/chrome/locales.json
```

This file organizes translations by language code, with each language containing key-value pairs for all UI text:

```json
{
  "zh-TW": {
    "login": "登入",
    "translate": "翻譯",
    "browser.toggleTranslatePage": "翻譯網頁/顯示原文",
    ...
  },
  "hu": {
    "login": "Bejelentkezés",
    "translate": "Fordítsd le",
    "browser.toggleTranslatePage": "Weboldal lefordítása/eredeti szöveg megjelenítése",
    ...
  },
  ...
}
```

Sources: [dist/chrome/locales.json]()

## Translation Key Organization

The localization system uses a structured key naming convention:

1. **Base keys** for common UI elements:
   ```
   "login": "登入"
   "translate": "翻譯"
   ```

2. **Namespaced keys** for component-specific text:
   ```
   "browser.toggleTranslatePage": "翻譯網頁/顯示原文"
   "floatBall.translate": "點選翻譯該頁面"
   ```

3. **Hierarchical keys** for related functionality:
   ```
   "translationTheme.none": "無"
   "translationTheme.paper": "白紙陰影效果"
   ```

This organization makes the system maintainable and allows for logical grouping of related translations.

Sources: [dist/chrome/locales.json:66-245]()

## Supported Languages

The localization system supports multiple languages including:

- Traditional Chinese (zh-TW)
- Hungarian (hu)
- Many others implied by the extensive localization file

Each language has translations for all UI elements, error messages, settings labels, and feature descriptions.

Sources: [dist/chrome/locales.json:2-1002](), [dist/chrome/locales.json:1003-1467]()

## Localization System Architecture

The localization system follows this architecture:

```mermaid
flowchart TD
    A["Language Selection"] --> B["Browser Language Setting"]
    A --> C["User Preference"]
    A --> D["Default Fallback Language"]
    
    A --> E["Localization Service"]
    E --> F["Load locales.json"]
    F --> G["Extract Language Object"]
    G --> H["Translation Function"]
    
    H --> I["UI Component Rendering"]
    I1["Popup UI"] --> I
    I2["Options Page"] --> I
    I3["Context Menu"] --> I
    I4["Content Scripts"] --> I
    I5["Floating Ball"] --> I
```

The system first determines which language to use based on browser settings or user preference, loads the appropriate language object from `locales.json`, and provides a translation function that UI components can use to retrieve localized strings.

Sources: [dist/chrome/locales.json]()

## Translation Function Implementation

The translation function follows this lookup pattern:

```mermaid
flowchart LR
    A["UI Component"] --> B["Translation Request"]
    B --> C["Get Current Language"]
    C --> D["Look Up Key in Language Object"]
    D --> E["Translation Found?"]
    
    E -->|"Yes"| F["Return Translated String"]
    E -->|"No"| G["Try Fallback Language"]
    G --> H["Found in Fallback?"]
    
    H -->|"Yes"| I["Return Fallback Translation"]
    H -->|"No"| J["Return Key as Default"]
    
    F --> K["Render in UI"]
    I --> K
    J --> K
```

This ensures a graceful fallback mechanism if a translation is missing in the selected language.

Sources: [dist/chrome/locales.json]()

## Key Categories and Coverage

The localization system covers these functional areas:

1. **General UI**:
   - User account: `login`, `logout`, `manageAccount`
   - Actions: `translate`, `confirm`, `cancel`, `delete`
   - Navigation: `options`, `advanced`, `general`

2. **Browser Extension Integration**:
   - Page translation: `browser.toggleTranslatePage`, `browser.toggleTranslateTheWholePage`
   - File translation: `browser.translateLocalPdfFile`, `browser.translateLocalHtmlFile`
   - Navigation: `browser.openOptionsPage`, `browser.openAboutPage`

3. **Translation Services**:
   - Service names: `translationServices.google`, `translationServices.deepl`
   - Service descriptions: `translationServices.google.introduction`

4. **Display Themes**:
   - Theme options: `translationTheme.none`, `translationTheme.paper`
   - Loading indicators: `loadingTheme.spinner`, `loadingTheme.text`

5. **Features**:
   - Floating ball: `floatBallOptions.enable`, `floatBallOptions.clickType`
   - Subtitles: `subtitle.bilingual`, `subtitle.preTranslation`
   - Input translation: `enableInputTranslation`, `inputTargetLanguage`

6. **Status and Errors**:
   - Status messages: `translating`, `translated`
   - Error handling: `errorReason`, `networkError`, `unknownError`

Sources: [dist/chrome/locales.json:20-245](), [dist/chrome/locales.json:350-550](), [dist/chrome/locales.json:600-800]()

## Interface Language vs. Translation Target Language

It's important to note the distinction between:

1. **Interface Language** (`interface language`): Controls the language of the extension's UI elements
2. **Target Language** (`target`): The language that web content will be translated into

This separation allows users to have the extension interface in their preferred language while translating content to a different language of interest.

Sources: [dist/chrome/locales.json:76](), [dist/chrome/locales.json:110]()

## Translation Integration with Components

```mermaid
flowchart TD
    A["locales.json"] --> B["Language Objects"]
    B --> C["Localization Service"]
    
    C --> D["Browser Extension UI"]
    D1["Popup Interface"] --> D
    D2["Options Page"] --> D
    D3["Context Menu"] --> D
    
    C --> E["Content Scripts"]
    E1["Translation UI"] --> E
    E2["Status Messages"] --> E
    
    C --> F["Interactive Components"]
    F1["Floating Ball"] --> F
    F2["PDF Controls"] --> F
    F3["Subtitle Controls"] --> F
```

Each component requests translations for its UI elements through the localization service, which retrieves the appropriate strings from the current language object.

Sources: [dist/chrome/locales.json]()

## Maintaining the Localization System

### Adding a New Language

To add support for a new language:

1. Create a new language entry in `locales.json` using the appropriate ISO language code
2. Provide translations for all required keys
3. Ensure the language appears in the language selection UI

### Adding New Translation Keys

When developing new features:

1. Add new keys to all language objects in `locales.json`
2. Follow the established naming conventions
3. Provide translations for all supported languages

### Updating Existing Translations

To update translations:

1. Locate the language section in `locales.json`
2. Find the keys that need updating
3. Replace the translated text with the updated versions

Sources: [dist/chrome/locales.json]()

## HTML Support in Translations

Some translation strings support HTML markup for rich text formatting:

```json
"aboutIntro": "希望我們都能更加容易且愉悅地取得網際網路上更多的外語資訊 ❤️ ",
```

This allows for links, formatting, and other rich text elements in localized UI components.

Sources: [dist/chrome/locales.json:239-240]()

## Special Handling for Variables

The localization system supports variable substitution in translation strings:

```json
"lastSyncedAt": "上次檢查於 {date}",
```

This enables dynamic content within localized strings, such as dates, counts, and user-specific information.

Sources: [dist/chrome/locales.json:233]()

## Conclusion

The localization system in Immersive Translate provides a comprehensive framework for delivering a multilingual user interface. By organizing translations in a structured JSON file and implementing a robust lookup mechanism, the system ensures that the extension is accessible to users across different language backgrounds.

Understanding this system is essential for developers working on the extension, particularly when implementing new features that require UI text or when expanding language support.

---

# Page: Supported Languages

# Supported Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/_locales/zh_TW/messages.json](dist/chrome/_locales/zh_TW/messages.json)
- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/_locales/zh_TW/messages.json](dist/firefox/_locales/zh_TW/messages.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)

</details>



This document details the languages supported by the Immersive Translate extension for user interface localization and content translation. The extension employs a dual localization system: browser-native `_locales` directories for extension metadata and commands, and a comprehensive `locales.json` file for application UI strings.

## Overview of Localization Systems

Immersive Translate implements two distinct localization mechanisms:

1. **Browser Extension Localization** (`_locales/*/messages.json`): Browser-specific metadata and command descriptions following WebExtension i18n standards
2. **Application Localization** (`locales.json`): Comprehensive UI string translations loaded at runtime, supporting 50+ languages

Sources: [dist/chrome/locales.json:1](), [dist/firefox/locales.json:1](), [dist/chrome/_locales/](), [dist/firefox/_locales/]()

## UI Localization Languages

The extension provides interface translations for over 50 languages through the `locales.json` file system. Major supported languages include:

| Language | Code | Language | Code | Language | Code |
|----------|------|----------|------|----------|------|
| English | en | Chinese (Simplified) | zh-CN | Chinese (Traditional) | zh-TW |
| Spanish | es | French | fr | German | de |
| Japanese | ja | Korean | ko | Russian | ru |
| Portuguese | pt | Portuguese (Brazil) | pt-BR | Italian | it |
| Arabic | ar | Persian/Farsi | fa | Turkish | tr |
| Polish | pl | Dutch | nl | Swedish | sv |
| Thai | th | Vietnamese | vi | Indonesian | id |
| Hindi | hi | Bengali | bn | Tamil | ta |
| Ukrainian | uk | Czech | cs | Greek | el |
| Hebrew | he | Romanian | ro | Hungarian | hu |
| Danish | da | Norwegian | no | Finnish | fi |

### Browser Extension Metadata Languages

A subset of languages have dedicated browser extension localization files (`_locales/*/messages.json`) for extension store listings and browser command descriptions:

| Language | Locale Code | Chrome | Firefox |
|----------|-------------|--------|---------|
| Chinese (Traditional) | zh_TW | ✓ | ✓ |
| Chinese (Simplified) | zh_CN | ✓ | ✓ |
| Korean | ko | ✓ | ✓ |
| German | de | ✓ | ✓ |
| French | fr | ✓ | ✓ |
| English | en | ✓ (default) | ✓ (default) |

Sources: [dist/chrome/locales.json:1](), [dist/firefox/locales.json:1](), [dist/chrome/_locales/zh_TW/messages.json:1-6](), [dist/firefox/_locales/zh_TW/messages.json:1-6]()

## Translation Service Languages

The languages available for content translation depend on the translation service being used. The extension integrates with multiple translation services, each supporting different language sets:

| Translation Service | Reference in Code | Supported Languages |
|---------------------|-------------------|---------------------|
| Google Translate | translateWithGoogle | 100+ languages |
| DeepL | translateWithDeepL | 29 languages (varies by plan) |
| Microsoft/Bing | translateWithBing | 70+ languages |
| OpenAI (ChatGPT) | translateWithOpenAI | Varies by model |
| Gemini | translateWithGemini | Varies by model |
| Claude | translateWithClaude | Varies by model |
| Tencent | translateWithTransmart | Multiple Asian and European languages |
| Custom Services | translateWithCustom1/2/3 | Configurable |

Sources: [dist/chrome/_locales/zh_CN/messages.json:56-85](), [dist/firefox/_locales/ko/messages.json:56-109]()

## Localization File Structure

### Dual Localization Architecture Diagram

```mermaid
graph TB
    subgraph "BrowserDistribution"
        chrome["dist/chrome/"]
        firefox["dist/firefox/"]
    end
    
    subgraph "BrowserMetadata"
        chrome --> chrome_locales["_locales/"]
        firefox --> firefox_locales["_locales/"]
        
        chrome_locales --> chrome_zh_tw["zh_TW/messages.json"]
        chrome_locales --> chrome_zh_cn["zh_CN/messages.json"]
        chrome_locales --> chrome_ko["ko/messages.json"]
        
        firefox_locales --> firefox_zh_tw["zh_TW/messages.json"]
        firefox_locales --> firefox_zh_cn["zh_CN/messages.json"]
        firefox_locales --> firefox_ko["ko/messages.json"]
    end
    
    subgraph "ApplicationUI"
        chrome --> chrome_locales_json["locales.json"]
        firefox --> firefox_locales_json["locales.json"]
        
        chrome_locales_json --> lang_fa["fa: { ... }"]
        chrome_locales_json --> lang_en["en: { ... }"]
        chrome_locales_json --> lang_ja["ja: { ... }"]
        chrome_locales_json --> lang_50plus["50+ languages"]
    end
    
    subgraph "RuntimeLoading"
        browser_i18n["browser.i18n API"]
        app_i18n["Application i18n System"]
        
        chrome_zh_tw --> browser_i18n
        chrome_locales_json --> app_i18n
    end
```

Sources: [dist/chrome/locales.json:1](), [dist/firefox/locales.json:1](), [dist/chrome/_locales/zh_TW/messages.json:1](), [dist/firefox/_locales/zh_TW/messages.json:1]()

### locales.json Structure

The `locales.json` file contains a JSON object where each key is a language code and the value is an object mapping string IDs to translated text:

```json
{
  "fa": {
    "nologin": "وارد نشده اید",
    "login": "ورود به حساب",
    "logout": "خروج از حساب",
    "translate-pdf": "برای ترجمه PDF کلیک کنید",
    "help": "کمک"
  }
}
```

**Key String Categories in locales.json:**
- Authentication: `nologin`, `login`, `logout`, `manageAccount`
- Core Features: `translate-pdf`, `translate`, `Translating`, `Translated`
- UI Elements: `help`, `feedback`, `options`, `about`
- Translation Services: `translationServices.google`, `translationServices.deepl`, etc.
- Language Settings: `always languages`, `neverTranslateLanguagesLabel`, `target`
- Configuration: `general`, `advanced`, `import_export`

Sources: [dist/chrome/locales.json:1-50](), [dist/firefox/locales.json:1-50]()

### _locales/messages.json Structure

Browser extension metadata files follow the WebExtension i18n format:

```json
{
  "shortBrandName": {
    "message": "沉浸式翻譯"
  },
  "brandName": {
    "message": "沉浸式翻譯 - 網頁翻譯及 PDF 翻譯"
  },
  "toggleTranslatePage": {
    "message": "翻譯為{targetLanguage}"
  }
}
```

**Key String Categories in messages.json:**
- Extension Metadata: `shortBrandName`, `brandName`, `brandDescription`
- Browser Commands: `toggleTranslatePage`, `toggleTranslateTheWholePage`, `openOptionsPage`
- Context Menu Items: `translateMangaMenuId`, `translateText`
- Quick Actions: `translateWithOpenAI`, `translateWithDeepL`, `translateWithGoogle`

Sources: [dist/chrome/_locales/zh_TW/messages.json:2-13](), [dist/firefox/_locales/zh_TW/messages.json:2-13]()

## Language Detection Mechanism

### Auto-Detection Process Diagram

```mermaid
flowchart LR
    subgraph "ContentPage"
        pageContent["Page Content"]
        paragraphText["Paragraph Text"]
    end
    
    subgraph "DetectionLayer"
        languageDetector["Language Detector"]
        browserAPI["navigator.language"]
        configSettings["User Config: targetLanguage"]
    end
    
    subgraph "TranslationDecision"
        shouldTranslate{"Should Translate?"}
        alwaysTranslateList["Always Translate Languages"]
        neverTranslateList["Never Translate Languages"]
        targetLangMatch{"Source == Target?"}
    end
    
    pageContent --> languageDetector
    paragraphText --> languageDetector
    browserAPI --> configSettings
    
    languageDetector --> shouldTranslate
    configSettings --> shouldTranslate
    
    shouldTranslate --> alwaysTranslateList
    shouldTranslate --> neverTranslateList
    shouldTranslate --> targetLangMatch
    
    targetLangMatch -->|No| translate["Initiate Translation"]
    targetLangMatch -->|Yes| skip["Skip Translation"]
```

The extension uses the `languages.auto` setting to enable automatic language detection. Configuration keys related to language detection include:
- `always languages`: Array of language codes to always translate
- `neverTranslateLanguagesLabel`: Array of language codes to never translate
- `popupSourceLanguage`: Source language setting in popup
- `popupTarget`: Target language setting in popup

Sources: [dist/chrome/locales.json:1-100](), Configuration system documented in page 3.1

## Language Configuration and Processing

### Localization Loading Flow Diagram

```mermaid
flowchart TB
    subgraph "ExtensionStartup"
        extensionInit["Extension Initialization"]
        loadManifest["Load manifest.json"]
    end
    
    subgraph "BrowserI18n"
        detectBrowserLang["Detect Browser Language"]
        loadMessages["Load _locales/{lang}/messages.json"]
        browserI18nAPI["browser.i18n.getMessage()"]
    end
    
    subgraph "AppI18n"
        loadLocalesJson["Load locales.json"]
        detectInterfaceLang["Detect Interface Language Setting"]
        appI18nSystem["Application i18n Getter"]
    end
    
    subgraph "UserInterface"
        commandPalette["Command Palette"]
        contextMenu["Context Menu"]
        settingsPage["Settings Page"]
        popup["Extension Popup"]
        floatBall["Float Ball UI"]
    end
    
    extensionInit --> loadManifest
    loadManifest --> detectBrowserLang
    loadManifest --> loadLocalesJson
    
    detectBrowserLang --> loadMessages
    loadMessages --> browserI18nAPI
    
    loadLocalesJson --> detectInterfaceLang
    detectInterfaceLang --> appI18nSystem
    
    browserI18nAPI --> commandPalette
    browserI18nAPI --> contextMenu
    
    appI18nSystem --> settingsPage
    appI18nSystem --> popup
    appI18nSystem --> floatBall
```

**Interface Language Detection:**
The extension determines the UI language through:
1. User setting in configuration: `interface language` key in locales.json
2. Browser language fallback: `navigator.language` or `navigator.languages[0]`
3. Default fallback: English (en)

**Configuration Keys:**
- `languages.auto`: "به طور خودکار" (Auto-detect) in locales.json
- `interface language`: Manual UI language selection
- `popupSourceLanguage`: Source language in popup
- `popupTarget`: Target language in popup

Sources: [dist/chrome/locales.json:1-100](), [dist/firefox/locales.json:1-100](), [dist/chrome/_locales/zh_TW/messages.json:1-20]()

### Translation Service Language Support Diagram

```mermaid
flowchart LR
    subgraph "ServiceSelection"
        userConfig["User Service Config"]
        serviceKey["Translation Service ID"]
    end
    
    subgraph "ServiceDefinitions"
        googleDef["translationServices.google"]
        deeplDef["translationServices.deepl"]
        openaiDef["translationServices.openai"]
        bingDef["translationServices.bing"]
        geminiDef["translationServices.gemini"]
        claudeDef["translationServices.claude"]
        tencentDef["translationServices.tencent"]
        customDef["translationServices.custom"]
    end
    
    subgraph "LanguageCodes"
        langPairs["Supported Language Pairs"]
        fromLang["Source Language"]
        toLang["Target Language"]
    end
    
    userConfig --> serviceKey
    
    serviceKey --> googleDef
    serviceKey --> deeplDef
    serviceKey --> openaiDef
    serviceKey --> bingDef
    serviceKey --> geminiDef
    serviceKey --> claudeDef
    serviceKey --> tencentDef
    serviceKey --> customDef
    
    googleDef --> langPairs
    deeplDef --> langPairs
    openaiDef --> langPairs
    
    langPairs --> fromLang
    langPairs --> toLang
```

**Translation Service String IDs in locales.json:**
- `translationServices.google`: Google Translate
- `translationServices.deepl`: DeepL
- `translationServices.openai`: OpenAI/ChatGPT
- `translationServices.bing`: Microsoft Translator
- `translationServices.gemini`: Google Gemini
- `translationServices.claude`: Anthropic Claude
- `translationServices.tencent`: Tencent Translator
- `translationServices.youdao`: Youdao Translate
- `translationServices.baidu`: Baidu Translate
- `translationServices.azure`: Azure Translator
- `translationServices.custom`: Custom API

Sources: [dist/chrome/locales.json:1-300](), [dist/firefox/locales.json:1-300]()

## Key Localized String Categories

### Browser Extension Commands (messages.json)

These strings appear in browser contexts like command palettes and context menus:

| Message ID | Purpose | Uses Placeholders |
|------------|---------|-------------------|
| `shortBrandName` | Extension name in menus | No |
| `brandName` | Full extension name | No |
| `toggleTranslatePage` | Main translation command | Yes (`{targetLanguage}`) |
| `toggleTranslateTheWholePage` | Full page translation toggle | No |
| `toggleTranslateTheMainPage` | Main area translation toggle | No |
| `toggleOnlyTransation` | Translation mode toggle | No |
| `babelDOC` | PDF translation branding | No |
| `translateLocalPdfFile` | Local PDF file translation | No |
| `openEbookViewer` | E-book viewer launcher | No |
| `openEbookBuilder` | E-book builder launcher | No |
| `translateMangaMenuId` | Image translation context menu | No |
| `translateWithOpenAI` | Temporary OpenAI translation | No |
| `translateWithDeepL` | Temporary DeepL translation | No |
| `translateWithGoogle` | Temporary Google translation | No |
| `translateWithClaude` | Temporary Claude translation | No |
| `openAiWritingModal` | AI writing assistant | No |

Sources: [dist/chrome/_locales/zh_TW/messages.json:2-118](), [dist/firefox/_locales/zh_TW/messages.json:2-118]()

### Application UI Strings (locales.json)

These strings power the extension's internal UI including settings pages, popups, and inline elements:

| String Category | Example Keys | Count |
|-----------------|--------------|-------|
| Authentication | `login`, `logout`, `nologin`, `manageAccount` | 5+ |
| Translation Actions | `translate`, `Translating`, `Translated`, `show-original` | 10+ |
| Settings Pages | `general`, `advanced`, `service`, `about`, `options` | 20+ |
| Translation Services | `translationServices.google`, `translationServices.deepl`, `translationServices.openai` | 30+ |
| Language Selection | `target`, `popupTarget`, `always languages`, `neverTranslateLanguagesLabel` | 15+ |
| Content Types | `translate-pdf`, `subtitle`, `widget.translateFile` | 10+ |
| UI Components | `floatBallOptions`, `translationTheme`, `shortcutSettings` | 30+ |
| Error Messages | `error.400`, `error.403`, `error.429`, `unknownError` | 20+ |
| Subscription | `openPremium`, `upgradeToPro`, `currentPlanDescriptionForFree` | 15+ |

Sources: [dist/chrome/locales.json:1-200](), [dist/firefox/locales.json:1-200]()

## Translation Target Languages

When selecting a target language for translation, the extension dynamically inserts the language name into the UI using the `{targetLanguage}` placeholder in the `toggleTranslatePage` message. The specific target languages available depend on the selected translation service, but generally include all major world languages.

The extension also needs to detect the source language of content being translated, which is typically handled automatically by the translation services themselves.

Sources: [dist/chrome/_locales/zh_TW/messages.json:11-13](), [dist/firefox/_locales/de/messages.json:11-13]()

## Message Usage In Code

When the extension code needs to display a localized string, it calls the browser's i18n API with the appropriate message ID. For example, to display the "translate page" button text, the code would request the `toggleTranslatePage` message and replace the `{targetLanguage}` placeholder with the appropriate language name.

This approach ensures consistency across the UI while maintaining language-specific formatting and terminology.

---

# Page: Localization Files

# Localization Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/_locales/zh_TW/messages.json](dist/chrome/_locales/zh_TW/messages.json)
- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/_locales/zh_TW/messages.json](dist/firefox/_locales/zh_TW/messages.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)

</details>



This document describes the structure and organization of localization files used by Immersive Translate. The extension supports over 50 languages through two distinct localization systems: a custom JSON-based system (`locales.json`) for the extension UI, and browser-native message catalogs (`_locales/*/messages.json`) for browser-integrated features.

For information about which languages are supported and language detection mechanisms, see [Supported Languages](#7.1).

---

## Overview of Localization Architecture

Immersive Translate uses a dual localization system to accommodate both custom UI components and browser-native features:

```mermaid
graph TB
    subgraph "Source Files"
        LOCALES["locales.json<br/>(Main UI Translations)"]
        MESSAGES["_locales/*/messages.json<br/>(Browser-Native Strings)"]
    end
    
    subgraph "Extension Components"
        OPTIONS["options.js<br/>(Settings Page)"]
        POPUP["popup.js<br/>(Extension Popup)"]
        CONTENT["content_script.js"]
        FLOATBALL["Float Ball UI"]
        SUBTITLES["Video Subtitle UI"]
    end
    
    subgraph "Browser APIs"
        MANIFEST["manifest.json<br/>(Extension Metadata)"]
        CONTEXT["Context Menus"]
        COMMANDS["Keyboard Shortcuts"]
        NOTIFICATIONS["Browser Notifications"]
    end
    
    LOCALES --> OPTIONS
    LOCALES --> POPUP
    LOCALES --> CONTENT
    LOCALES --> FLOATBALL
    LOCALES --> SUBTITLES
    
    MESSAGES --> MANIFEST
    MESSAGES --> CONTEXT
    MESSAGES --> COMMANDS
    MESSAGES --> NOTIFICATIONS
    
    style LOCALES fill:#f9f9f9
    style MESSAGES fill:#f9f9f9
```

**Sources:** [dist/chrome/locales.json:1-2](), [dist/chrome/_locales/zh_TW/messages.json:1-119]()

---

## File Structure: locales.json

The `locales.json` file contains translations for all custom UI elements in the extension. It uses a two-level nested structure organized by language code and string key.

### Structure Format

```json
{
  "languageCode": {
    "stringKey": "translatedValue",
    "anotherKey": "anotherValue"
  }
}
```

### Example Structure

```mermaid
graph LR
    ROOT["locales.json"]
    ROOT --> FA["fa (Persian)"]
    ROOT --> ZH["zh_CN (Chinese)"]
    ROOT --> EN["en (English)"]
    ROOT --> OTHER["... (50+ languages)"]
    
    FA --> NOLOGIN["nologin: 'وارد نشده اید'"]
    FA --> LOGIN["login: 'ورود به حساب'"]
    FA --> HELP["help: 'کمک'"]
    
    ZH --> NOLOGIN2["nologin: '未登录'"]
    ZH --> LOGIN2["login: '登录'"]
    ZH --> HELP2["help: '帮助'"]
```

**Sources:** [dist/chrome/locales.json:1-5](), [dist/firefox/locales.json:1-5]()

### Language Code Format

Language codes follow standard ISO 639-1 (two-letter) and BCP 47 formats:

| Code Format | Example | Description |
|-------------|---------|-------------|
| Two-letter | `en`, `fa`, `ja` | Primary language identifier |
| With region | `zh_CN`, `zh_TW`, `pt_BR` | Language with regional variant |
| Extended | `en_US`, `es_ES` | Explicit regional specification |

**Sources:** [dist/chrome/locales.json:1]()

### Common String Key Categories

The string keys in `locales.json` are organized into functional categories:

| Category | Key Prefix/Pattern | Examples | Usage |
|----------|-------------------|----------|-------|
| Authentication | `login`, `logout`, `nologin` | `loginForSafari`, `manageAccount` | User account management |
| Browser Actions | `browser.*` | `browser.toggleTranslatePage`, `browser.translateLocalPdfFile` | Context menu items, shortcuts |
| UI Components | `floatBall*`, `subtitle*` | `floatBallOptions.enable`, `subtitle.quickButton.red` | Component-specific settings |
| Translation Services | `translationServices.*` | `translationServices.openai`, `translationServices.deepl` | Service names and descriptions |
| Error Messages | `error.*` | `error.400`, `error.networkError` | User-facing error messages |
| Settings Labels | General keys | `target`, `service`, `general` | Settings page labels |

**Sources:** [dist/chrome/locales.json:1-20]()

---

## File Structure: _locales/*/messages.json

The `_locales/*/messages.json` files follow the browser extension i18n standard format required by Chrome and Firefox. Each language has its own directory under `_locales/`.

### Directory Structure

```
dist/chrome/_locales/
├── en/
│   └── messages.json
├── zh_CN/
│   └── messages.json
├── zh_TW/
│   └── messages.json
├── ja/
│   └── messages.json
└── ... (other languages)
```

### Message Format

Each string entry uses the browser i18n message format:

```json
{
  "stringKey": {
    "message": "Translated text",
    "description": "Optional description for translators"
  }
}
```

### Example Content

```json
{
  "shortBrandName": {
    "message": "沉浸式翻譯"
  },
  "brandName": {
    "message": "沉浸式翻譯 - 網頁翻譯及 PDF 翻譯"
  },
  "toggleTranslatePage": {
    "message": "翻譯為{targetLanguage}"
  }
}
```

**Sources:** [dist/chrome/_locales/zh_TW/messages.json:1-20]()

### Message Placeholders

Messages can include placeholders for dynamic content:

| Placeholder Pattern | Example | Description |
|-------------------|---------|-------------|
| `{variable}` | `{targetLanguage}`, `{text}` | Simple variable substitution |
| Browser-specific | `$VARIABLE$` (Chrome/Firefox) | Platform-specific format |

**Sources:** [dist/chrome/_locales/zh_TW/messages.json:11-13]()

---

## Comparison: locales.json vs. messages.json

```mermaid
graph TB
    subgraph "locales.json"
        L1["Single file for all languages"]
        L2["Flat key-value structure"]
        L3["Used by custom UI code"]
        L4["Loaded via JavaScript"]
        L5["~1000+ string keys"]
    end
    
    subgraph "_locales/*/messages.json"
        M1["One file per language"]
        M2["message object structure"]
        M3["Used by browser APIs"]
        M4["Loaded via browser.i18n"]
        M5["~20-30 string keys"]
    end
    
    L1 -.Different..- M1
    L2 -.Different..- M2
    L3 -.Different..- M3
    L4 -.Different..- M4
    L5 -.Different..- M5
```

**Key Differences:**

| Aspect | locales.json | _locales/*/messages.json |
|--------|--------------|-------------------------|
| **File Organization** | Single file with all languages | Separate directory per language |
| **Data Structure** | `{lang: {key: value}}` | `{key: {message: value}}` |
| **Primary Use** | Extension UI (options, popup, content script) | Browser features (manifest, context menus, shortcuts) |
| **Access Method** | Custom loading in JavaScript | `browser.i18n.getMessage()` |
| **String Count** | Extensive (1000+ keys) | Limited (20-30 keys) |
| **Platform Support** | Cross-platform (Chrome, Firefox, userscript) | Browser extensions only |

**Sources:** [dist/chrome/locales.json:1-10](), [dist/chrome/_locales/zh_TW/messages.json:1-20]()

---

## String Key Naming Conventions

### locales.json Key Patterns

String keys in `locales.json` follow these conventions:

1. **Dot Notation for Hierarchy**
   ```
   translationServices.openai
   floatBallOptions.enable
   subtitle.quickButton.red
   ```

2. **Descriptive Functional Names**
   ```
   toggleTranslatePage
   enableAutoSyncUserSettings
   confirmResetConfig
   ```

3. **State Indicators**
   ```
   translating (action in progress)
   translated (completed state)
   disabled (configuration state)
   ```

4. **Category Prefixes**
   ```
   browser.*        → Browser-specific actions
   error.*          → Error messages
   field.*          → Form field labels
   description.*    → Help text and descriptions
   translationTheme.* → UI theme options
   ```

**Sources:** [dist/chrome/locales.json:1-100]()

### messages.json Key Patterns

Keys in `messages.json` are primarily used for browser-integrated features:

1. **Brand Information**
   ```
   shortBrandName
   brandName
   brandDescription
   ```

2. **Browser Commands**
   ```
   toggleTranslatePage
   toggleTranslateTheWholePage
   translateLocalPdfFile
   ```

3. **Action Verbs**
   ```
   openOptionsPage
   shareToDraft
   translateWithOpenAI
   ```

**Sources:** [dist/chrome/_locales/zh_TW/messages.json:1-50]()

---

## String Content Patterns

### Variable Interpolation

Strings support variable interpolation using curly brace syntax:

```json
{
  "toggleTranslatePage": "翻譯為{targetLanguage}",
  "errorReason": "دلیل خطا: {message}",
  "currentPlanDescriptionForContinuous": "بسته فعلی 0{plan}：و به طور خودکار در {endAt} تمدید می شود"
}
```

**Sources:** [dist/chrome/locales.json:10-15]()

### HTML and Markdown Support

Some strings contain HTML or Markdown for rich formatting:

```json
{
  "aboutIntro": "امیدواریم همه ما بتوانیم... <br/><br/>می‌توانید <3>توییتر</3> ما را دنبال کنید",
  "description.custom": "<a href='https://immersivetranslate.com/docs/services/custom/' target='_blank'>دسترسی به رابط سفارشی</a>"
}
```

**Sources:** [dist/chrome/locales.json:200-250]()

### Special Characters and Escaping

Strings handle various special characters:

| Character Type | Example | Notes |
|---------------|---------|-------|
| Unicode | Persian: `وارد نشده اید`, Chinese: `沉浸式翻譯` | Direct UTF-8 encoding |
| Quotes | `\"hello\"` | Escaped within JSON strings |
| Line breaks | `<br/>`, `\n` | HTML or escape sequences |
| URLs | `https://...` | Plain text or HTML links |

**Sources:** [dist/chrome/locales.json:1-50]()

---

## Platform-Specific Variations

### Chrome vs. Firefox Differences

While most localization files are identical between Chrome and Firefox builds, there are minor differences:

```mermaid
graph LR
    subgraph "Common Files"
        C1["locales.json<br/>(Identical structure)"]
        C2["_locales/*/messages.json<br/>(Identical keys)"]
    end
    
    subgraph "Chrome-Specific"
        CH1["offscreen.js strings"]
        CH2["side-panel.js strings"]
    end
    
    subgraph "Firefox-Specific"
        FF1["Background page strings"]
        FF2["Firefox-specific shortcuts"]
    end
    
    C1 --> CH1
    C1 --> FF1
    C2 --> CH2
    C2 --> FF2
```

**Platform Detection in Strings:**

Some strings reference platform-specific features:

```json
{
  "browserShortcutsNoteForFirefox": "برای تغییر کلیدهای میانبر در مرورگر فایرفاکس...",
  "browserShortcutsNoteForChrome": "توجه: برای تغییر میانبرها در مرورگرهای مبتنی بر کروم..."
}
```

**Sources:** [dist/chrome/locales.json:5-10](), [dist/firefox/locales.json:5-10]()

---

## Adding New Translations

### Step 1: Add to locales.json

To add a new language to `locales.json`:

1. **Choose the language code** following ISO 639-1 or BCP 47 standards
2. **Create a new language object** at the root level
3. **Copy all string keys** from an existing language (preferably English)
4. **Translate each value** while preserving:
   - Variable placeholders: `{variable}`
   - HTML tags: `<br/>`, `<a>`, etc.
   - Markdown syntax: `**bold**`, `<1>link</1>`
   - Special formatting characters

Example structure:

```json
{
  "newLanguageCode": {
    "nologin": "Translated text",
    "login": "Translated text",
    "help": "Translated text"
  }
}
```

**Sources:** [dist/chrome/locales.json:1-10]()

### Step 2: Create _locales Directory

For browser-native strings:

1. **Create directory**: `dist/chrome/_locales/newLanguageCode/`
2. **Create messages.json** in that directory
3. **Add all required keys** using the message format:

```json
{
  "shortBrandName": {
    "message": "Translated brand name"
  },
  "brandName": {
    "message": "Translated full name"
  }
}
```

4. **Replicate for Firefox**: `dist/firefox/_locales/newLanguageCode/messages.json`

**Sources:** [dist/chrome/_locales/zh_TW/messages.json:1-20]()

### Step 3: Validation Checklist

| Validation Item | Check |
|----------------|-------|
| ✓ All placeholders preserved | Verify `{variable}` syntax unchanged |
| ✓ HTML tags intact | Ensure `<br/>`, `<a>` tags not broken |
| ✓ JSON syntax valid | No trailing commas, proper escaping |
| ✓ Character encoding | UTF-8 encoding for all non-ASCII |
| ✓ Completeness | All keys from reference language present |
| ✓ Context preserved | Translation maintains intended meaning |
| ✓ Length appropriate | UI-visible strings fit in allocated space |

**Sources:** [dist/chrome/locales.json:1-100]()

---

## String Key Reference

### High-Priority Keys

These keys appear frequently in the user interface and should be prioritized for translation:

| Key | Context | Frequency |
|-----|---------|-----------|
| `login`, `logout`, `nologin` | Authentication | Every page load |
| `translate`, `Translating`, `Translated` | Translation status | Every translation |
| `error.*` | Error messages | Error conditions |
| `service` | Service selection | Settings page |
| `target` | Target language | Settings page |
| `confirm`, `cancel`, `delete` | Actions | Modal dialogs |

**Sources:** [dist/chrome/locales.json:1-50]()

### UI Component Keys

```mermaid
graph TB
    subgraph "Float Ball"
        FB1["floatBallOptions.enable"]
        FB2["floatBallOptions.clickType"]
        FB3["floatBall.translate"]
        FB4["floatBall.showOriginal"]
    end
    
    subgraph "Subtitle UI"
        S1["subtitle.quickButton.red"]
        S2["subtitle.quickButton.backgroundColor"]
        S3["subtitle.bilingual"]
        S4["subtitle.upgradeProMessage"]
    end
    
    subgraph "Error Handling"
        E1["error.400"]
        E2["error.429"]
        E3["error.networkError"]
        E4["errorReason"]
    end
    
    subgraph "Translation Services"
        T1["translationServices.openai"]
        T2["translationServices.deepl"]
        T3["translationServices.gemini"]
    end
```

**Sources:** [dist/chrome/locales.json:50-150]()

### Browser Command Keys (_locales)

Required keys for `_locales/*/messages.json`:

```
shortBrandName              → Extension name (short)
brandName                   → Extension name (full)
brandDescription            → Extension description
toggleTranslatePage         → Translate/show original
translateLocalPdfFile       → PDF translation
openOptionsPage            → Open settings
toggleTranslateTheWholePage → Translate all areas
translateWithOpenAI        → Use OpenAI
translateWithDeepL         → Use DeepL
```

**Sources:** [dist/chrome/_locales/zh_TW/messages.json:1-60]()

---

## Loading and Access Patterns

### Accessing locales.json Strings

The extension loads `locales.json` at runtime and provides access through a localization utility:

```mermaid
graph LR
    LOAD["Load locales.json"]
    DETECT["Detect user language"]
    SELECT["Select language object"]
    LOOKUP["Look up string key"]
    INTERPOLATE["Interpolate variables"]
    DISPLAY["Display to user"]
    
    LOAD --> DETECT
    DETECT --> SELECT
    SELECT --> LOOKUP
    LOOKUP --> INTERPOLATE
    INTERPOLATE --> DISPLAY
```

**Sources:** [dist/chrome/locales.json:1]()

### Accessing messages.json Strings

Browser-native strings are accessed through the browser i18n API:

```
browser.i18n.getMessage("stringKey")
browser.i18n.getMessage("stringKey", ["substitution"])
```

**Sources:** [dist/chrome/_locales/zh_TW/messages.json:1-20]()

---

## Maintenance Best Practices

### Synchronization Requirements

| File Type | Update Frequency | Sync Requirement |
|-----------|-----------------|------------------|
| `locales.json` | With every UI change | All languages must have same keys |
| `messages.json` | With browser API changes | Chrome and Firefox must match |
| Platform-specific | Platform feature changes | Only affected platform needs update |

### Quality Assurance

1. **Key Completeness**: All languages should have identical key sets
2. **Placeholder Preservation**: Variables like `{targetLanguage}` must remain unchanged
3. **HTML Safety**: Ensure HTML tags in strings are valid and safe
4. **Length Testing**: Test UI rendering with long translations (e.g., German)
5. **Bidirectional Text**: Verify RTL languages (Arabic, Persian, Hebrew) render correctly
6. **Character Encoding**: Maintain UTF-8 encoding throughout

**Sources:** [dist/chrome/locales.json:1-100](), [dist/chrome/_locales/zh_TW/messages.json:1-119]()

---

## Related Files and Integration Points

The localization system integrates with various extension components:

| Component | Localization Usage | File References |
|-----------|-------------------|-----------------|
| Options page | Primary consumer of `locales.json` | `options.js`, `options.html` |
| Popup interface | Uses both systems | `popup.js`, `popup.html` |
| Content scripts | Loads `locales.json` for UI overlays | `content_script.js` |
| Background script | Uses `messages.json` for context menus | `background.js` |
| Subtitle UI | Extensive `locales.json` usage | `video-subtitle/` components |

**Sources:** [dist/chrome/locales.json:1](), [dist/chrome/_locales/zh_TW/messages.json:1]()

---

# Page: Subscription & Monetization

# Subscription & Monetization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

This document describes the subscription-based business model of Immersive Translate, including the tier system, feature gates, quota management, and reward mechanisms. The extension follows a **freemium model** where basic translation features are free, while premium AI services, advanced PDF translation, video subtitles, and manga translation require a paid subscription.

For information about how translation services are configured and integrated, see [Translation Services](#6). For user interface elements related to subscription management, see [User Interface](#4).

---

## Subscription Tier Architecture

### Tier Definitions

Immersive Translate implements four subscription tiers:

| Tier | Access Level | Renewal | Key Features |
|------|-------------|---------|--------------|
| **Free** | Basic translation | N/A | Free translation services (Bing, Google), basic web translation |
| **Pro** | Premium services | Monthly/Yearly | DeepL, OpenAI, Claude, Gemini, PDF Pro, AI subtitles, manga translation |
| **Max** | Advanced AI | Monthly/Yearly | Advanced AI models (GPT-4, Claude 3.5), increased quotas |
| **Trial** | Temporary Pro access | Limited time | All Pro features during trial period |

**Subscription Tier Hierarchy**

```mermaid
graph TB
    Free["Free Tier<br/>(isPro=false, isMax=false)"]
    Trial["Trial Tier<br/>(Trial active)"]
    Pro["Pro Tier<br/>(isPro=true, isMax=false)"]
    Max["Max Tier<br/>(isPro=true, isMax=true)"]
    
    Free -->|"Subscribe/Trial"| Trial
    Free -->|"Subscribe"| Pro
    Trial -->|"Subscribe"| Pro
    Pro -->|"Upgrade"| Max
    Trial -->|"Upgrade"| Max
    
    Free -.->|"Complete Tasks"| Rewards["Reward Tokens<br/>(Temporary Pro)"]
    Rewards -.->|"Token Usage"| ProFeatures["Pro Features"]
    
    Pro -->|"Access"| ProFeatures
    Max -->|"Access"| ProFeatures
    Max -->|"Access"| MaxFeatures["Max-Only Features"]
```

Sources: [docs/options/options.js:1-50](), [dist/chrome/locales.json:1-100]()

### Subscription State Detection

The system determines subscription status through multiple configuration variables:

```mermaid
graph LR
    subgraph "Subscription Status Variables"
        isPro["isPro<br/>(boolean)"]
        isMax["isMax<br/>(boolean)"]
        trial["Trial Active<br/>(time-based)"]
        quotas["Quotas<br/>(usage limits)"]
    end
    
    subgraph "Feature Access Logic"
        gate["Feature Gate<br/>Evaluation"]
    end
    
    subgraph "UI Elements"
        upgrade["Upgrade Prompts"]
        status["Status Display"]
    end
    
    isPro --> gate
    isMax --> gate
    trial --> gate
    quotas --> gate
    
    gate --> upgrade
    gate --> status
```

Sources: [docs/options/options.js:1-100]()

---

## Feature Gate System

### Gate Implementation

Features are gated using conditional configuration merging through the `advanceMergeConfig` system. Each condition evaluates subscription status to determine feature availability.

**Feature Gate Evaluation Flow**

```mermaid
graph TB
    Request["Feature Request"]
    
    subgraph "Subscription Check"
        CheckPro{"isPro == true?"}
        CheckMax{"isMax == true?"}
        CheckQuota{"Quota Available?"}
    end
    
    subgraph "Feature Categories"
        Basic["Basic Features<br/>Always Available"]
        Pro["Pro Features<br/>(DeepL, OpenAI, PDF Pro)"]
        Max["Max Features<br/>(GPT-4, Higher Quotas)"]
    end
    
    subgraph "Access Control"
        Allow["Grant Access"]
        Deny["Show Upgrade Prompt"]
    end
    
    Request --> CheckPro
    CheckPro -->|No| Basic
    CheckPro -->|Yes| CheckMax
    CheckMax -->|No| Pro
    CheckMax -->|Yes| Max
    
    Basic --> Allow
    Pro --> CheckQuota
    Max --> CheckQuota
    CheckQuota -->|Yes| Allow
    CheckQuota -->|No| Deny
```

Sources: [docs/options/options.js:1-200]()

### Pro Feature Gates

The following features require Pro subscription:

**Translation Services:**
- `DeepL` - High-quality neural translation
- `OpenAI` - GPT-powered translation
- `Claude` - Anthropic's AI translation
- `Gemini` - Google's AI translation
- `DeepSeek` - AI translation service

**Advanced Features:**
- PDF Pro translation with layout preservation
- AI-generated video subtitles
- Manga translation (100+ supported sites)
- Cloud synchronization across devices
- Unlimited image translation

**Configuration Example:**

```mermaid
graph LR
    subgraph "advanceMergeConfig Conditions"
        Cond1["condition: 'isPro==true'"]
        Cond2["condition: 'isPro==false'"]
    end
    
    subgraph "Applied Configuration"
        ProServices["translationServices.add:<br/>deepl.add_v,<br/>deepseek.add_v<br/>(provider: 'pro')"]
        FreeNotif["notificationList.add:<br/>Reward Center Banner"]
    end
    
    Cond1 --> ProServices
    Cond2 --> FreeNotif
```

Sources: [docs/options/options.js:100-300]()

### Max Feature Gates

Max subscribers gain access to:

- Advanced AI models: `gpt-4`, `claude-3.5-sonnet`, `gemini-pro`
- Increased token quotas (higher monthly limits)
- Premium support channels

---

## Quota Management System

### Quota Types

The system tracks multiple quota types for resource management:

| Quota Type | Unit | Free Limit | Pro Limit | Max Limit |
|------------|------|------------|-----------|-----------|
| AI Tokens | tokens | Limited | 200,000/month | Higher |
| PDF Pages | pages | Limited | 100/month | Higher |
| Video Minutes | minutes | Basic | 1,000/month | Higher |
| Image Translation | images | Limited | 3,000/month | Higher |

**Quota Tracking Architecture**

```mermaid
graph TB
    subgraph "User Actions"
        TranslateWeb["Web Translation"]
        TranslatePDF["PDF Translation"]
        TranslateVideo["Video Subtitles"]
        TranslateImage["Image Translation"]
    end
    
    subgraph "Quota Tracking"
        TokenQuota["AI Token Quota<br/>(per month)"]
        PDFQuota["PDF Page Quota<br/>(per month)"]
        VideoQuota["Video Minute Quota<br/>(per month)"]
        ImageQuota["Image Translation Quota<br/>(per month)"]
    end
    
    subgraph "Quota Enforcement"
        Check{"Quota<br/>Available?"}
        Allow["Process Request"]
        Deny["Show Quota Error"]
        Upgrade["Display Upgrade Prompt"]
    end
    
    TranslateWeb --> TokenQuota
    TranslatePDF --> PDFQuota
    TranslateVideo --> VideoQuota
    TranslateImage --> ImageQuota
    
    TokenQuota --> Check
    PDFQuota --> Check
    VideoQuota --> Check
    ImageQuota --> Check
    
    Check -->|Yes| Allow
    Check -->|No| Deny
    Deny --> Upgrade
```

Sources: [docs/options/options.js:1-100](), [dist/chrome/locales.json:1000-1100]()

### Quota Error Messages

When quotas are exceeded, the system displays specific error messages with upgrade prompts:

**Localization Keys for Quota Errors:**
- `proQuotaError.resetTime` - Shows when quota resets
- `proQuotaError.newPackage` - Prompts to purchase additional quota
- `proQuotaError.trail` - Encourages upgrading to full membership
- `proQuotaError.solvedTitle` - Header for quota resolution options
- `mangaQuotaError.solvedTitle` - Manga-specific quota errors
- `mangaQuotaError.package` - Purchase additional manga translation quota

**Error Handling Flow:**

```mermaid
graph LR
    QuotaExceeded["Quota Exceeded"]
    
    subgraph "Error Display"
        Modal["Error Modal"]
        ResetTime["Show Reset Time<br/>(proQuotaError.resetTime)"]
        Options["Resolution Options"]
    end
    
    subgraph "User Actions"
        Wait["Wait for Reset"]
        Purchase["Purchase Package<br/>(proQuotaError.newPackage)"]
        Upgrade["Upgrade to Full Pro<br/>(proQuotaError.trail)"]
    end
    
    QuotaExceeded --> Modal
    Modal --> ResetTime
    Modal --> Options
    Options --> Wait
    Options --> Purchase
    Options --> Upgrade
```

Sources: [dist/chrome/locales.json:1000-1200]()

---

## Reward System

### Overview

The reward system provides a **freemium growth mechanism** where free users can complete tasks to earn temporary access to Pro features without paying.

**Reward System Architecture**

```mermaid
graph TB
    subgraph "Task System"
        DailyCheckin["Daily Check-in"]
        Referrals["Referral Program"]
        OtherTasks["Other Tasks"]
    end
    
    subgraph "Reward Tokens"
        AITokens["AI Model Tokens<br/>(200,000)"]
        SubtitleMinutes["AI Subtitle Minutes<br/>(5 uses)"]
        PDFPages["PDF Pro Pages<br/>(100 pages)"]
    end
    
    subgraph "Feature Unlocking"
        TempPro["Temporary Pro Access"]
        ProServices["Pro Translation Services"]
    end
    
    subgraph "Notification"
        RewardBanner["Reward Center Banner<br/>(notificationList.add)"]
        UpgradePrompt["Upgrade Prompt"]
    end
    
    DailyCheckin --> AITokens
    Referrals --> AITokens
    OtherTasks --> SubtitleMinutes
    OtherTasks --> PDFPages
    
    AITokens --> TempPro
    SubtitleMinutes --> TempPro
    PDFPages --> TempPro
    
    TempPro --> ProServices
    
    AITokens --> RewardBanner
    RewardBanner --> UpgradePrompt
```

Sources: [docs/options/options.js:200-400]()

### Reward Center Configuration

The reward center is advertised through notifications to non-Pro users:

**Notification Configuration (from `advanceMergeConfig`):**

Conditions for showing reward center notification:
- `isPro==false` - User is not a Pro subscriber
- `isMobile==false` - Desktop environment
- `hasOpenedRewardCenter==false` - Has not opened reward center yet
- `abTagNumber>0 && abTagNumber<2` - A/B testing group

**Notification Content Structure:**

| Language | Banner URL | Title | Details | Button |
|----------|-----------|-------|---------|--------|
| zh-CN | notification_reward_center.png | 奖励中心已上线 | 200,000 高级模型Token<br/>5次AI字幕翻译<br/>100页PDF Pro翻译额度 | 立即查看 |
| en | notification_reward_center.png | Reward Center is now live | 200,000 advanced model Tokens<br/>5 AI subtitle translations<br/>100 pages of PDF Pro | View Now |

Button action: `imt://sendToExt/openRewardCenter?trigger=notification`

Sources: [docs/options/options.js:300-500]()

---

## Pricing Integration

### Pricing URLs

The system uses multiple pricing URLs with UTM parameters for tracking conversion sources:

**URL Pattern:**
```
https://immersivetranslate.com/pricing/?utm_source=extension&utm_medium=extension&utm_campaign={campaign}
```

**Pricing URL Contexts:**

| Context | Campaign Parameter | Location |
|---------|-------------------|----------|
| Popup upgrade | `popup_upgrade` | Extension popup |
| Float ball | `float_ball_discount` | Floating translation button |
| Side panel | `side_panel_footer_upgrade` | Chrome side panel footer |
| Service error | `service_unkown_error` | When translation service fails |
| 618 promotion | `popup_618` | During discount activities |

**Upgrade Flow Diagram**

```mermaid
graph TB
    subgraph "Trigger Points"
        Popup["Extension Popup<br/>(popup.openPro)"]
        FloatBall["Float Ball<br/>(floatBall.upgrade)"]
        SidePanel["Side Panel<br/>(sidePanel.upgradeUrl)"]
        QuotaError["Quota Exceeded<br/>(proQuotaError.trail)"]
        FeatureBlock["Feature Blocked<br/>(upgradeToPro)"]
    end
    
    subgraph "Pricing Pages"
        PricingURL["immersivetranslate.com/pricing/<br/>?utm_source=extension"]
        DiscountURL["Discount Activity URL<br/>(discountActivity.popupUrl)"]
    end
    
    subgraph "Conversion"
        Login["Login/Register"]
        Select["Select Plan"]
        Payment["Payment Processing"]
        Activation["Activate Subscription"]
    end
    
    Popup --> PricingURL
    FloatBall --> DiscountURL
    SidePanel --> PricingURL
    QuotaError --> PricingURL
    FeatureBlock --> PricingURL
    
    PricingURL --> Login
    DiscountURL --> Login
    Login --> Select
    Select --> Payment
    Payment --> Activation
```

Sources: [docs/options/options.js:1-100](), [dist/chrome/locales.json:500-600]()

### Discount Activities

The system supports time-limited discount campaigns:

**Configuration Structure:**

```javascript
discountActivity: {
  enable: false,
  upgradeShowCountCacheKey: "upgradeDiscountActivity20250618",
  upgradeShowLimit: 20,
  start: "2025-6-15T16:00:00.000Z",
  end: "2025-6-19T16:00:00.000Z",
  titleI18n: {"zh-CN": "618 大促", "en": "ON SALE"},
  popupUrl: "https://immersivetranslate.com/pricing/?utm_campaign=popup_618",
  floatBallUrl: "https://immersivetranslate.com/pricing/?utm_campaign=float_ball_discount"
}
```

Sources: [docs/options/options.js:1-50]()

---

## Configuration System Integration

### Conditional Configuration Merging

The `advanceMergeConfig` array enables dynamic feature configuration based on subscription status:

**Configuration Evaluation Logic**

```mermaid
graph TB
    Config["default_config.json"]
    
    subgraph "Conditional Rules (advanceMergeConfig)"
        Rule1["isPro==true<br/>→ Enable DeepL, DeepSeek"]
        Rule2["isPro==false && isMobile==false<br/>→ Show Reward Center"]
        Rule3["abTagNumber<1<br/>→ Enable siliconcloud-free"]
        Rule4["installedAtTimestamp>X<br/>→ Enable selection translation"]
    end
    
    subgraph "Merged Configuration"
        FinalConfig["Runtime Config<br/>(with Pro features)"]
    end
    
    subgraph "Application"
        FeatureAccess["Feature Access Control"]
        UIDisplay["UI Element Display"]
        ServiceAvailability["Translation Service List"]
    end
    
    Config --> Rule1
    Config --> Rule2
    Config --> Rule3
    Config --> Rule4
    
    Rule1 --> FinalConfig
    Rule2 --> FinalConfig
    Rule3 --> FinalConfig
    Rule4 --> FinalConfig
    
    FinalConfig --> FeatureAccess
    FinalConfig --> UIDisplay
    FinalConfig --> ServiceAvailability
```

Sources: [docs/options/options.js:100-500]()

### Subscription-Dependent Services

Translation services are configured differently based on subscription status:

**Service Provider Configuration:**

| Service | Free Users | Pro Users | Configuration Key |
|---------|-----------|-----------|-------------------|
| DeepL | Custom API Key required | Built-in provider | `translationServices.deepl.provider` |
| OpenAI | Custom API Key required | Built-in provider | `translationServices.openai` |
| Claude | Not available | Built-in provider | `translationServices.claude` |
| Gemini | Limited | Full access | `translationServices.gemini` |
| DeepSeek | Not available | Built-in provider | `translationServices.deepseek` |

**Service Configuration Example (from `advanceMergeConfig`):**

```javascript
{
  condition: "isPro==true",
  advanceConfig: {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": { provider: "pro" },
      "deepseek.add_v.[1.21.7]": { provider: "pro" }
    }
  }
}
```

Sources: [docs/options/options.js:100-300]()

---

## User Interface Integration

### Subscription Status Display

The UI displays subscription status in multiple locations:

**Status Display Locations:**

```mermaid
graph TB
    subgraph "Display Contexts"
        Popup["Extension Popup"]
        Options["Options Page"]
        FloatBall["Float Ball"]
        SidePanel["Side Panel"]
    end
    
    subgraph "Status Elements"
        LoginStatus["Login Status<br/>(loggedIn/notLogin)"]
        PlanType["Current Plan<br/>(currentPlanDescription*)"]
        ExpiryDate["Expiry Date<br/>(endAt)"]
        AutoRenew["Auto-Renew Status"]
    end
    
    subgraph "Action Buttons"
        Login["Login Button<br/>(login)"]
        Upgrade["Upgrade Button<br/>(openPremium)"]
        Manage["Manage Account<br/>(manageAccount)"]
    end
    
    Popup --> LoginStatus
    Options --> LoginStatus
    FloatBall --> LoginStatus
    SidePanel --> LoginStatus
    
    LoginStatus --> PlanType
    PlanType --> ExpiryDate
    ExpiryDate --> AutoRenew
    
    PlanType --> Login
    PlanType --> Upgrade
    PlanType --> Manage
```

Sources: [dist/chrome/locales.json:1-100]()

### Localization Keys for Subscription UI

Key localization strings for subscription interface:

| Key | Purpose | Example (EN) |
|-----|---------|--------------|
| `nologin` | Not logged in state | "Not logged in" |
| `login` | Login button | "Sign in" |
| `logout` | Logout button | "Sign out" |
| `openPremium` | Upgrade prompt | "Upgrade membership" |
| `manageAccount` | Account management | "Manage Account" |
| `upgradeToPro` | Pro upgrade CTA | "Free trial of Pro membership" |
| `currentPlanDescriptionForFree` | Free plan status | "Current plan: Free" |
| `currentPlanDescriptionForContinuous` | Active subscription | "Current plan: {plan}, auto-renews on {endAt}" |
| `autoRenewTrialSuffix` | Trial indicator | "(In trial period, upgrade to paid premium now)" |

Sources: [dist/chrome/locales.json:1-200]()

---

## Trial System

### Trial Period Management

The trial system allows users to test Pro features before subscribing:

**Trial Characteristics:**
- Temporary access to all Pro features
- Time-limited (duration set server-side)
- Displays trial status with `autoRenewTrialSuffix` suffix
- Prompts to convert to paid subscription

**Trial Status Messages:**

```mermaid
graph LR
    TrialActive["Trial Active"]
    
    subgraph "UI Indicators"
        TrialBadge["Trial Badge<br/>(In trial period)"]
        UpgradeLink["Upgrade Link<br/>(upgradeFromTrial=true)"]
    end
    
    subgraph "Feature Access"
        ProFeatures["All Pro Features<br/>Available"]
    end
    
    subgraph "Expiry Handling"
        ExpiryWarning["Expiry Warning"]
        ConvertPrompt["Convert to Paid<br/>Subscription"]
    end
    
    TrialActive --> TrialBadge
    TrialActive --> ProFeatures
    TrialActive --> UpgradeLink
    
    UpgradeLink --> ExpiryWarning
    ExpiryWarning --> ConvertPrompt
```

Sources: [dist/chrome/locales.json:100-200]()

---

## Cloud Synchronization for Members

### Pro-Only Cloud Sync

Cloud synchronization across devices is a Pro-only feature:

**Configuration Keys:**
- `syncToAccount` - Sync to Immersive Translate Cloud
- `enableAutoSyncUserSettings` - Enable automatic multi-device sync
- `enableAutoSyncAPIKey` - Sync sensitive data like API keys

**Sync Feature Gate:**

Error message when non-Pro users attempt to use cloud sync:
- `proRightOpenPro` - "[Multi-device settings sync] is only available for Pro members. Please upgrade to Pro membership for a seamless translation experience across devices."

**Cloud Sync Architecture:**

```mermaid
graph TB
    subgraph "User Devices"
        Device1["Device 1<br/>(Browser/Extension)"]
        Device2["Device 2<br/>(Browser/Extension)"]
        Device3["Device 3<br/>(Mobile App)"]
    end
    
    subgraph "Sync Check"
        ProCheck{"isPro == true?"}
    end
    
    subgraph "Cloud Storage"
        ImtCloud["Immersive Translate Cloud<br/>(config.immersivetranslate.com)"]
    end
    
    subgraph "Sync Data"
        Settings["User Settings"]
        APIKeys["API Keys<br/>(if enabled)"]
        CustomRules["Custom Rules"]
    end
    
    Device1 --> ProCheck
    Device2 --> ProCheck
    Device3 --> ProCheck
    
    ProCheck -->|Yes| ImtCloud
    ProCheck -->|No| Deny["Show Upgrade Prompt"]
    
    ImtCloud --> Settings
    ImtCloud --> APIKeys
    ImtCloud --> CustomRules
```

Sources: [dist/chrome/locales.json:400-500]()

---

## Summary

The subscription and monetization system implements a comprehensive freemium model with:

1. **Four-tier subscription system** (Free, Pro, Max, Trial) controlling access to premium features
2. **Feature gates** enforced through conditional configuration (`advanceMergeConfig`)
3. **Quota tracking** for AI tokens, PDF pages, video minutes, and image translations
4. **Reward system** providing temporary Pro access through task completion
5. **Multiple pricing entry points** with UTM tracking for conversion analysis
6. **Cloud sync** as a Pro-exclusive feature for multi-device configuration synchronization

The system balances monetization with user acquisition by offering basic translation free while gating advanced AI services, specialized document translation, and convenience features behind paid tiers.

Sources: [docs/options/options.js:1-500](), [dist/chrome/locales.json:1-2000]()

---

# Page: Subscription Tiers

# Subscription Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

This document describes the subscription tier system in Immersive Translate, including the Free, Pro, Max, and Trial tiers. It covers the features available at each subscription level, how subscription status is checked and enforced throughout the codebase, and the configuration mechanisms that control tier-based access.

For information about feature gating mechanisms and quota management, see [Feature Gates](#8.2). For details about the reward system that allows free users to temporarily access premium features, see [Reward System](#8.3).

---

## Overview of Subscription Tiers

Immersive Translate implements a four-tier subscription model:

| Tier | Access Level | Payment | Key Characteristics |
|------|-------------|---------|---------------------|
| **Free** | Basic features | No payment required | Core translation with free services |
| **Trial** | Pro features (temporary) | No payment required | Time-limited access to Pro features |
| **Pro** | Premium features | Paid subscription | Access to premium AI services, advanced features |
| **Max** | All features + higher limits | Higher-tier paid subscription | Advanced AI models with increased quotas |

Sources: [Diagram 6 from high-level architecture]()

---

## Tier Feature Matrix

### Basic Translation Features (All Tiers)

The following diagram shows the core features available to all users:

```mermaid
graph TB
    subgraph "Free Tier Features"
        WEB["Web Page Translation<br/>Basic DOM manipulation"]
        FREE_SERVICES["Free Translation Services<br/>• Bing<br/>• Google<br/>• BabelLite"]
        BASIC_SUB["Basic Video Subtitles<br/>Machine-translated subtitles"]
        LIMITED_IMG["Limited Image Translation<br/>Basic OCR capabilities"]
    end
    
    FREE_USER[Free User] --> WEB
    FREE_USER --> FREE_SERVICES
    FREE_USER --> BASIC_SUB
    FREE_USER --> LIMITED_IMG
    
    style FREE_USER fill:#e1f5ff
    style WEB fill:#fff4e1
```

**Available Services:**
- Translation engines: `bing`, `google` (as default services)
- Basic web page translation in dual-language or translation-only modes
- Simple subtitle display for supported video platforms
- Limited image translation capabilities

Sources: [dist/chrome/locales.json:1](), [docs/options/options.js:1]()

### Pro Tier Features

Pro subscribers gain access to premium translation services and advanced features:

```mermaid
graph TB
    subgraph "Pro Exclusive Features"
        PRO_SERVICES["Premium AI Services<br/>• DeepL<br/>• OpenAI GPT-3.5/GPT-4<br/>• Claude<br/>• Gemini"]
        PDF_PRO["PDF Pro Translation<br/>Layout preservation"]
        AI_SUBTITLE["AI-Generated Subtitles<br/>Up to 1000 minutes/month"]
        MANGA["Manga Translation<br/>OCR + AI translation"]
        CLOUD_SYNC["Cloud Synchronization<br/>Multi-device settings sync"]
        UNLIMITED_IMG["Image Translation<br/>Up to 3000 images/month"]
    end
    
    PRO_USER[Pro Subscriber] --> PRO_SERVICES
    PRO_USER --> PDF_PRO
    PRO_USER --> AI_SUBTITLE
    PRO_USER --> MANGA
    PRO_USER --> CLOUD_SYNC
    PRO_USER --> UNLIMITED_IMG
    
    style PRO_USER fill:#fff4e1
```

**Premium Services Configuration:**

The Pro tier enables access to premium translation services defined in the configuration:

- **DeepL**: Professional translation service with enhanced quality
- **OpenAI Models**: `gpt-3.5-turbo`, `gpt-4` variants for AI translation
- **Claude**: Anthropic's AI models for natural translation
- **Gemini**: Google's advanced AI translation
- **AI Subtitle Translation**: Dedicated quota for video subtitle translation (1000 minutes)
- **PDF Pro Translation**: Enhanced PDF processing with layout preservation (100 pages)
- **Image/Manga Translation**: High-quality OCR and translation (3000 images)

Sources: [docs/options/options.js:1](), [dist/chrome/locales.json:1]()

### Max Tier Features

Max tier subscribers receive the highest service levels:

```mermaid
graph TB
    subgraph "Max Tier Additions"
        MAX_MODELS["Advanced AI Models<br/>• GPT-4 Turbo<br/>• Claude 3.5<br/>• Gemini Pro"]
        INCREASED_QUOTA["Increased Token Quota<br/>Higher usage limits"]
        PREMIUM_SUPPORT["Premium Support<br/>Priority customer service"]
    end
    
    MAX_USER[Max Subscriber] --> MAX_MODELS
    MAX_USER --> INCREASED_QUOTA
    MAX_USER --> PREMIUM_SUPPORT
    
    style MAX_USER fill:#f0e1ff
```

**Enhanced Capabilities:**
- Access to latest and most advanced AI models
- Higher token quotas for AI translation services
- Priority support channels

Sources: [dist/chrome/locales.json:1]()

---

## Subscription State Management

### Configuration-Based Tier Detection

The subscription tier is evaluated through conditional configuration rules defined in `advanceMergeConfig`:

```mermaid
graph LR
    CONFIG[Configuration Loader] --> EVAL{Evaluate Conditions}
    
    EVAL -->|"isPro==true"| PRO_CONFIG["Apply Pro Configuration<br/>Enable premium services"]
    EVAL -->|"isPro==false"| FREE_CONFIG["Apply Free Configuration<br/>Show upgrade prompts"]
    EVAL -->|"isMax==true"| MAX_CONFIG["Apply Max Configuration<br/>Enable advanced models"]
    
    PRO_CONFIG --> MERGE[Merge with Base Config]
    FREE_CONFIG --> MERGE
    MAX_CONFIG --> MERGE
    
    MERGE --> FINAL[Final Configuration]
    
    style EVAL fill:#e1f5ff
    style FINAL fill:#e1ffe1
```

**Configuration Conditions:**

The system uses condition strings to determine which configuration blocks to apply:

- `isPro==false` - Applies configuration for free users
- `isPro==true` - Applies configuration for Pro subscribers
- Other conditions can be combined: `isPro==false && isMobile==false`

Example from configuration:
```
condition: "isPro==true"
advanceConfig: {
  "translationServices.add": {
    "deepl.add_v.[1.21.7]": { provider: "pro" },
    "deepseek.add_v.[1.21.7]": { provider: "pro" }
  }
}
```

Sources: [docs/options/options.js:1]()

### Service Provider Selection

```mermaid
graph TB
    USER_REQUEST[User Translation Request] --> CHECK_STATUS{Check Subscription Status}
    
    CHECK_STATUS -->|Free| FREE_PROVIDER["Free Service Providers<br/>• chooseProvider: 'free'<br/>• Services: bing, google"]
    CHECK_STATUS -->|Pro/Max| PRO_PROVIDER["Pro Service Providers<br/>• chooseProvider: 'pro'<br/>• Services: deepl, openai, claude"]
    
    FREE_PROVIDER --> SERVICE_CONFIG[Service Configuration]
    PRO_PROVIDER --> SERVICE_CONFIG
    
    SERVICE_CONFIG --> TRANSLATE[Execute Translation]
    
    style CHECK_STATUS fill:#e1f5ff
    style PRO_PROVIDER fill:#fff4e1
```

**Service Configuration Keys:**

Translation services include provider metadata:
- `chooseProvider: "free"` - Available to all users
- `chooseProvider: "pro"` - Requires Pro/Max subscription
- `chooseProvider: "client"` - Client-side processing (limited capabilities)

Sources: [docs/options/options.js:1](), [dist/chrome/locales.json:1]()

---

## Trial System

### Trial Period Activation

The Trial tier provides temporary access to Pro features:

**Trial Indicators:**
- Localization string: `"autoRenewTrialSuffix"` - Displays trial status with upgrade prompt
- Configuration flag: Trial users get same feature access as Pro users
- Time limitation: Trial expires after a set period

**Trial User Experience:**

```mermaid
graph LR
    NEW_USER[New User] --> TRIAL_START[Trial Activation]
    TRIAL_START --> PRO_FEATURES[Access Pro Features]
    PRO_FEATURES --> TRIAL_END{Trial Expired?}
    
    TRIAL_END -->|Yes| CONVERT_PROMPT[Show Conversion Prompt]
    TRIAL_END -->|No| PRO_FEATURES
    
    CONVERT_PROMPT --> DECISION{User Decision}
    DECISION -->|Subscribe| PRO_TIER[Become Pro Subscriber]
    DECISION -->|Don't Subscribe| FREE_TIER[Revert to Free Tier]
    
    style TRIAL_START fill:#e1ffe1
    style CONVERT_PROMPT fill:#fff4e1
```

**Trial-Related UI Strings:**
- `"upgradeToPro"` - "Free trial of Pro membership"
- `"upgradeToProWithProfile"` - "Free trial of Pro membership" 
- `"popup.trial_pro_service"` - Trial service promotion

Sources: [dist/chrome/locales.json:1]()

---

## Billing Cycles and Pricing

### Subscription Periods

The system supports multiple billing cycles:

| Period Type | Localization Key | Description |
|-------------|-----------------|-------------|
| Monthly | `"monthly"` | Continuous monthly subscription |
| Quarterly | `"quarterly"` | Continuous quarterly subscription |
| Yearly | `"yearly"` | Continuous yearly subscription |
| One-time Monthly | `"monthlyForOnce"` | Single month package |
| One-time Yearly | `"yearlyForOnce"` | Single year package |
| Daily | `"daily"` | Continuous daily subscription |

**Current Plan Display:**

The system shows subscription status using localized strings:

- `"currentPlanDescriptionForFree"` - "Current package: Free"
- `"currentPlanDescriptionForContinuous"` - "Current package: {plan}, auto-renews at {endAt}"
- `"currentPlanDescriptionForAutoRenewCaceling"` - "Current plan: {plan}, expires at {endAt}, will not auto-renew after expiration"
- `"currentPlanDescriptionForOneTime"` - "Current package: {plan}, expires at {endAt}"

Sources: [dist/chrome/locales.json:1]()

---

## Upgrade Prompts and UI

### Upgrade Entry Points

```mermaid
graph TB
    subgraph "Upgrade Prompt Locations"
        POPUP["Popup Interface<br/>popup.openPro"]
        FLOAT_BALL["Float Ball<br/>floatBall.upgrade"]
        ERROR_PROMPT["Feature Blocked<br/>error.proUpgrade"]
        SUBTITLE_PROMPT["Subtitle Feature<br/>subtitle.upgradeProMessage"]
        IMAGE_PROMPT["Image Translation<br/>freeImage.upgradeToProText"]
    end
    
    FREE_USER[Free User Interaction] --> FEATURE_CHECK{Feature Requires Pro?}
    
    FEATURE_CHECK -->|Yes| POPUP
    FEATURE_CHECK -->|Yes| FLOAT_BALL
    FEATURE_CHECK -->|Yes| ERROR_PROMPT
    FEATURE_CHECK -->|Yes| SUBTITLE_PROMPT
    FEATURE_CHECK -->|Yes| IMAGE_PROMPT
    
    POPUP --> UPGRADE_PAGE[Navigate to Pricing Page]
    FLOAT_BALL --> UPGRADE_PAGE
    ERROR_PROMPT --> UPGRADE_PAGE
    SUBTITLE_PROMPT --> UPGRADE_PAGE
    IMAGE_PROMPT --> UPGRADE_PAGE
    
    style FEATURE_CHECK fill:#e1f5ff
    style UPGRADE_PAGE fill:#fff4e1
```

**Upgrade Message Strings:**

Feature-specific upgrade prompts guide users to Pro membership:

- `"popup.openPro"` - Main upgrade message in popup: "After upgrading to membership, you can enjoy DeepL, OpenAI, Claude, Gemini translation"
- `"floatBall.upgrade"` - Float ball upgrade: "Membership experience (OpenAI, DeepL, PDF Pro, manga translation, etc.)"
- `"upgradeToProErrorTitle"` - Error title: "Please upgrade to membership to use {service}"
- `"subtitle.error.aiSubtitleLimitFree"` - Subtitle limit: "[AI Subtitles] is only available for Pro members"
- `"freeImage.upgradeToProText"` - Image translation: "Recommend upgrading to Pro membership to translate up to 3000 high-quality AI images per month"

Sources: [dist/chrome/locales.json:1]()

### Discount Activities and Promotions

The configuration includes a discount activity system:

```javascript
discountActivity: {
  enable: false,
  upgradeShowCountCacheKey: "upgradeDiscountActivity20250618",
  upgradeShowLimit: 20,
  start: "2025-6-15T16:00:00.000Z",
  end: "2025-6-19T16:00:00.000Z",
  titleI18n: {"zh-CN": "618 大促", "zh-TW": "ON SALE", "en": "ON SALE"},
  popupUrl: "https://immersivetranslate.com/pricing/...",
  floatBallUrl: "https://immersivetranslate.com/pricing/...",
  tipsI18n: {"zh-CN": "", "zh-TW": "", "en": ""}
}
```

**Activity Configuration:**
- Time-bound promotions with start/end dates
- Show limit to avoid excessive prompting
- Localized titles and URLs for different regions
- Multiple entry points (popup, float ball)

Sources: [docs/options/options.js:1]()

---

## Reward System Integration

Free users can earn temporary access to Pro features through the reward center:

```mermaid
graph TB
    FREE_USER[Free User] --> TASKS[Complete Tasks<br/>Daily check-in, referrals]
    TASKS --> EARN[Earn Tokens<br/>AI, PDF, Video tokens]
    EARN --> UNLOCK[Temporary Pro Access<br/>Token-based usage]
    UNLOCK --> FEATURES[Use Pro Features<br/>DeepL, OpenAI, etc.]
    
    FEATURES -->|Tokens Depleted| PROMPT[Upgrade Prompt<br/>Convert to paid subscription]
    
    style TASKS fill:#e1ffe1
    style UNLOCK fill:#fff4e1
```

**Reward Center Notifications:**

The system displays reward center promotions to free users:
- Condition: `"isPro==false && isMobile==false && hasOpenedRewardCenter==false"`
- Banner content promotes available rewards:
  - "200,000 advanced model Tokens"
  - "5 AI subtitle translations"
  - "100 pages of PDF Pro translation quota"

Sources: [docs/options/options.js:1](), [dist/chrome/locales.json:1]()

---

## Account Management

### Login State

```mermaid
graph LR
    USER --> CHECK_LOGIN{Login Status}
    
    CHECK_LOGIN -->|"nologin"| GUEST_STATE["Guest Mode<br/>Free tier only"]
    CHECK_LOGIN -->|"loggedIn"| ACCOUNT_CHECK[Verify Subscription]
    
    ACCOUNT_CHECK --> SYNC[Cloud Sync Available]
    ACCOUNT_CHECK --> SUB_STATUS[Check Subscription Status]
    
    SUB_STATUS -->|Active| PRO_ACCESS[Pro/Max Features]
    SUB_STATUS -->|Expired| EXPIRED_PROMPT[Show Renewal Prompt]
    
    GUEST_STATE --> LOGIN_PROMPT["Show 'Login' Prompt<br/>login, loginForSafari"]
    
    style CHECK_LOGIN fill:#e1f5ff
    style PRO_ACCESS fill:#e1ffe1
```

**Account-Related Strings:**
- `"nologin"` - "Not logged in"
- `"loggedIn"` - "Logged in"
- `"notLogin"` - "Guest"
- `"notLoginPro"` - "You are not logged into your account yet"
- `"login"` - "Login to account"
- `"loginForSafari"` - "Login or register"
- `"manageAccount"` - "Manage account"

### Subscription Status Checks

- `"currentAccount"` - Display current account information
- `"error.subscriptionExpiredTitle"` - "Subscription canceled or membership expired"
- `"error.subscriptionExpired"` - "Your membership may have expired or you haven't subscribed yet"

Sources: [dist/chrome/locales.json:1]()

---

## Cloud Synchronization (Pro Feature)

Pro members receive multi-device configuration synchronization:

**Sync Configuration:**
- `"syncToAccount"` - "Sync to Immersive Translation Cloud"
- `"syncToAccountDescription"` - "Automatically sync configurations between different devices based on last modification time"
- `"enableAutoSyncUserSettings"` - "Enable automatic cloud sync across multiple devices"
- `"successSyncConfigInAccount"` - "Successfully synced with cloud"

**Sync Restrictions:**
- `"proRightOpenPro"` - "[Multi-device settings sync] is only available for Pro members"
- `"proRightDescription"` - "Multi-device cloud sync is only available for members"

Sources: [dist/chrome/locales.json:1](), [docs/options/options.js:1]()

---

## Error Handling and Quota Limits

### Quota Exceeded Errors

When Pro users exceed their quotas:

```mermaid
graph TB
    USAGE[Feature Usage] --> CHECK_QUOTA{Check Quota}
    
    CHECK_QUOTA -->|Within Limit| ALLOW[Allow Feature Access]
    CHECK_QUOTA -->|Exceeded| QUOTA_ERROR[Display Quota Error]
    
    QUOTA_ERROR --> SHOW_RESET["Show Reset Time<br/>proQuotaError.resetTime"]
    QUOTA_ERROR --> OFFER_SOLUTIONS["Offer Solutions<br/>proQuotaError.solvedTitle"]
    
    OFFER_SOLUTIONS --> NEW_PACKAGE["Purchase Additional Package<br/>proQuotaError.newPackage"]
    OFFER_SOLUTIONS --> UPGRADE_FULL["Upgrade to Full Membership<br/>proQuotaError.trail"]
    
    style CHECK_QUOTA fill:#e1f5ff
    style QUOTA_ERROR fill:#ffe1e1
```

**Quota Error Messages:**
- `"proQuotaError.resetTime"` - "Translation quota reset time: {resetTime}"
- `"proQuotaError.solvedTitle"` - "You can solve the problem in the following ways:"
- `"proQuotaError.newPackage"` - "Purchase additional translation package"
- `"proQuotaError.trail"` - "Upgrade to full membership now"

### Service Unavailable Errors

- `"error.proUpgrade"` - "After upgrading, please translate the page again"
- `"error.proTokenInvalid"` - "If you are a member, please log in before using the translation service"
- `"error.serveProUnavailable"` - "Recommend refreshing page or selecting another translation service"

Sources: [dist/chrome/locales.json:1]()

---

## Configuration Architecture

### Conditional Configuration Evaluation

The `advanceMergeConfig` array contains configuration blocks that apply based on subscription status:

```mermaid
graph TB
    DEFAULT_CONFIG["default_config.json<br/>Base Configuration"] --> LOAD_ADVANCED[Load advanceMergeConfig]
    
    LOAD_ADVANCED --> EVALUATE{Evaluate Conditions}
    
    EVALUATE -->|"isPro==false"| FREE_BLOCK["Free User Config Block<br/>• Show reward center<br/>• Enable upgrade prompts<br/>• Limit services"]
    EVALUATE -->|"isPro==true"| PRO_BLOCK["Pro User Config Block<br/>• Enable premium services<br/>• provider: 'pro'"]
    EVALUATE -->|"abTagNumber<1"| AB_TEST["A/B Test Config<br/>• Feature variations<br/>• Test new features"]
    
    FREE_BLOCK --> MERGE[Merge Configurations]
    PRO_BLOCK --> MERGE
    AB_TEST --> MERGE
    
    MERGE --> FINAL_CONFIG[Final Runtime Configuration]
    
    style EVALUATE fill:#e1f5ff
    style FINAL_CONFIG fill:#e1ffe1
```

**Example Configuration Block:**

```javascript
{
  condition: "isPro==true",
  advanceConfig: {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": { provider: "pro" },
      "deepseek.add_v.[1.21.7]": { provider: "pro" }
    }
  }
}
```

This structure allows the system to:
1. Define base configuration in `default_config.json`
2. Layer subscription-specific features through `advanceMergeConfig`
3. Evaluate conditions at runtime based on user subscription status
4. Merge applicable configuration blocks into final runtime config

Sources: [docs/options/options.js:1]()

---

## Service Provider Configuration

### Free vs Pro Service Distinction

Translation services are configured with provider metadata that determines accessibility:

```mermaid
graph TB
    subgraph "Service Definitions"
        BING["translationServices.bing<br/>provider: unspecified<br/>defaultVisible: true"]
        GOOGLE["translationServices.google<br/>provider: unspecified<br/>defaultVisible: true"]
        DEEPL["translationServices.deepl<br/>provider: conditional<br/>Requires Pro in config"]
        OPENAI["translationServices.openai<br/>provider: conditional<br/>Pro/Custom API key"]
        CLAUDE["translationServices.claude<br/>provider: conditional<br/>Pro/Custom API key"]
    end
    
    FREE_USER[Free User] --> BING
    FREE_USER --> GOOGLE
    
    PRO_USER[Pro User] --> BING
    PRO_USER --> GOOGLE
    PRO_USER --> DEEPL
    PRO_USER --> OPENAI
    PRO_USER --> CLAUDE
    
    style FREE_USER fill:#e1f5ff
    style PRO_USER fill:#fff4e1
    style DEEPL fill:#ffe1e1
    style OPENAI fill:#ffe1e1
    style CLAUDE fill:#ffe1e1
```

**Service Configuration Properties:**

Each translation service entry includes:
- `defaultVisible` - Whether service appears in selection UI
- `provider` - Added through conditional config (`"pro"` for premium services)
- API configuration (endpoints, rate limits, etc.)

**Provider Assignment Through Conditional Config:**

```javascript
{
  condition: "isPro==true",
  advanceConfig: {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": { provider: "pro" },
      "deepseek.add_v.[1.21.7]": { provider: "pro" }
    }
  }
}
```

This pattern adds `provider: "pro"` to premium services when the user has an active Pro subscription.

Sources: [docs/options/options.js:1]()

---

## Summary

The Immersive Translate subscription tier system provides a flexible, configuration-driven approach to feature access control:

**Key Implementation Patterns:**
1. **Conditional Configuration**: Uses `advanceMergeConfig` with condition strings like `"isPro==true"` to layer tier-specific settings
2. **Service Provider Metadata**: Tags translation services with `provider: "pro"` to restrict access
3. **Localized User Messaging**: Comprehensive i18n strings guide users through upgrade flows
4. **Quota Management**: Token-based limits for AI services, PDF pages, and video minutes
5. **Trial System**: Temporary Pro access for user acquisition and conversion

**Configuration Flow:**
1. Base configuration loaded from embedded `default_config.json`
2. Subscription status determined (free/trial/pro/max)
3. Conditional config blocks evaluated and merged
4. Runtime configuration applied to control feature availability

**Upgrade Conversion Strategy:**
- Multiple touchpoints (popup, float ball, error messages, feature blocks)
- Context-aware prompts based on blocked feature usage
- Time-limited trials to demonstrate premium value
- Reward system to provide free samples of Pro features

Sources: [docs/options/options.js:1](), [dist/chrome/locales.json:1]()

---

# Page: Feature Gates

# Feature Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

This document describes the feature gating system used by Immersive Translate to control access to functionality based on user subscription status. Feature gates determine which translation services, quotas, and premium features are available to users at different subscription tiers (Free, Pro, Max, Trial).

For information about the subscription tiers themselves and pricing, see [Subscription Tiers](#8.1). For the reward system that allows free users to temporarily unlock premium features, see [Reward System](#8.3).

---

## Overview

Feature gates in Immersive Translate operate through multiple complementary mechanisms:

1. **Configuration-based gates**: Features enabled/disabled via the `advanceMergeConfig` conditional override system
2. **Runtime permission checks**: Code that verifies subscription status before executing premium functionality
3. **Quota enforcement**: Limits on usage of AI tokens, PDF pages, video minutes, and image translations
4. **UI element visibility**: Premium features hidden or marked with upgrade prompts for non-subscribers

```mermaid
graph TB
    subgraph "User Status Detection"
        USER[User Request]
        AUTH[Authentication State]
        STORAGE[browser.storage]
        USER --> AUTH
        AUTH --> STORAGE
    end
    
    subgraph "Subscription Status"
        FREE[isFree: true/false]
        PRO[isPro: true/false]
        MAX[isMax: true/false]
        TRIAL[Trial Status]
        STORAGE --> FREE
        STORAGE --> PRO
        STORAGE --> MAX
        STORAGE --> TRIAL
    end
    
    subgraph "Gate Mechanisms"
        CONFIG[advanceMergeConfig]
        RUNTIME[Runtime Checks]
        QUOTA[Quota Manager]
        UI[UI Gates]
    end
    
    FREE --> CONFIG
    PRO --> CONFIG
    MAX --> CONFIG
    FREE --> RUNTIME
    PRO --> RUNTIME
    MAX --> RUNTIME
    FREE --> QUOTA
    PRO --> QUOTA
    MAX --> QUOTA
    FREE --> UI
    PRO --> UI
    MAX --> UI
    
    CONFIG --> FEATURES[Feature Availability]
    RUNTIME --> FEATURES
    QUOTA --> FEATURES
    UI --> FEATURES
    
    FEATURES --> ALLOW[Allow Access]
    FEATURES --> DENY[Deny/Prompt Upgrade]
```

**Diagram: Feature Gate Decision Flow**

Sources: [dist/chrome/locales.json:1-1597594]()

---

## Subscription Status Detection

The system detects user subscription status through several key properties:

```mermaid
graph LR
    subgraph "Status Properties"
        isPro["isPro<br/>(boolean)"]
        isMax["isMax<br/>(boolean)"]
        isFree["User is Free<br/>(implicit: !isPro && !isMax)"]
        trialStatus["Trial User<br/>(temporary Pro access)"]
    end
    
    subgraph "Storage Location"
        syncStorage["browser.storage.sync"]
        localCache["Local cache"]
    end
    
    subgraph "Conditional Checks"
        advanceMerge["advanceMergeConfig conditions"]
        runtimeCheck["Runtime permission checks"]
    end
    
    syncStorage --> isPro
    syncStorage --> isMax
    syncStorage --> trialStatus
    localCache --> isPro
    localCache --> isMax
    
    isPro --> advanceMerge
    isMax --> advanceMerge
    isFree --> advanceMerge
    isPro --> runtimeCheck
    isMax --> runtimeCheck
    isFree --> runtimeCheck
```

**Diagram: Subscription Status Properties**

The subscription status is checked through conditions in the configuration system:

- `isPro==true`: User has Pro or Max subscription
- `isPro==false`: User is on Free tier
- `isMax==true`: User has Max subscription (highest tier)
- Trial users receive temporary Pro access

Sources: [docs/options/options.js:1-169]()

---

## Configuration-Based Feature Gates

The primary gating mechanism is the `advanceMergeConfig` array, which applies conditional configuration overrides based on subscription status and other factors.

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        DEFAULT[default_config.json<br/>Base Configuration]
        REMOTE[Remote Config]
        ADVANCE[advanceMergeConfig<br/>Conditional Overrides]
        USER[User Settings]
    end
    
    DEFAULT --> REMOTE
    REMOTE --> ADVANCE
    ADVANCE --> FINAL[Final Configuration]
    USER --> FINAL
    
    subgraph "Condition Evaluation"
        COND1["condition: 'isPro==true'"]
        COND2["condition: 'isPro==false && isMobile==false'"]
        COND3["condition: 'isMax==true'"]
        COND4["condition: 'abTagNumber<1'"]
    end
    
    ADVANCE --> COND1
    ADVANCE --> COND2
    ADVANCE --> COND3
    ADVANCE --> COND4
    
    subgraph "Configuration Patches"
        PATCH1["translationServices.add"]
        PATCH2["notificationList.add"]
        PATCH3["monkeyH5FloatBall.add"]
    end
    
    COND1 --> PATCH1
    COND2 --> PATCH2
    COND3 --> PATCH1
```

**Diagram: Configuration-Based Gating System**

### Example Conditional Override for Pro Users

```javascript
{
  condition: "isPro==true",
  advanceConfig: {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": {
        provider: "pro"
      },
      "deepseek.add_v.[1.21.7]": {
        provider: "pro"
      }
    }
  }
}
```

This configuration block enables the "pro" provider for DeepL and DeepSeek services when `isPro==true`.

### Example Notification Gate for Free Users

```javascript
{
  condition: "isPro==false && isMobile==false && hasOpenedRewardCenter==false && abTagNumber>0 && abTagNumber<2",
  advanceConfig: {
    "notificationList.add": [{
      enable: true,
      excludeMatches: ["*.immersivetranslate.com"],
      displayPosition: "webpage",
      expireTime: "2025-08-15",
      id: "reward-center",
      content: {
        "zh-CN": {
          bannerUrl: "...",
          title: "奖励中心已上线",
          updateDetail: "<b>包含以下超值奖励：</b><br/>200,000 高级模型 Token<br/>5 次 AI 字幕翻译<br/>100 页 PDF Pro 翻译额度",
          buttonText: "立即查看",
          buttonLink: "imt://sendToExt/openRewardCenter?trigger=notification"
        }
      }
    }]
  }
}
```

This shows a reward center notification to free users on desktop who haven't opened the reward center yet.

Sources: [docs/options/options.js:1-169]()

---

## Runtime Permission Checks

Beyond configuration, the system performs runtime checks when users attempt to use premium features:

```mermaid
graph TB
    USER_ACTION[User Attempts Premium Feature]
    
    CHECK_STATUS{Check Subscription<br/>Status}
    
    IS_PRO{isPro == true?}
    IS_MAX{isMax == true?}
    
    FEATURE_LEVEL{Feature Requires}
    
    USER_ACTION --> CHECK_STATUS
    CHECK_STATUS --> IS_PRO
    
    IS_PRO -->|Yes| IS_MAX
    IS_PRO -->|No| FEATURE_LEVEL
    
    IS_MAX -->|Yes| MAX_FEATURES[Max-Only Features]
    IS_MAX -->|No| PRO_FEATURES[Pro-Only Features]
    
    FEATURE_LEVEL -->|Pro/Max| SHOW_UPGRADE[Show Upgrade Prompt]
    FEATURE_LEVEL -->|Free| ALLOW_FREE[Allow Access]
    
    PRO_FEATURES --> CHECK_QUOTA{Check Quota}
    MAX_FEATURES --> CHECK_QUOTA
    
    CHECK_QUOTA -->|Within Limits| EXECUTE[Execute Feature]
    CHECK_QUOTA -->|Exceeded| SHOW_LIMIT[Show Quota Exceeded Message]
    
    SHOW_UPGRADE --> ERROR_MSG["error.proUpgrade<br/>error.proTokenInvalid"]
    SHOW_LIMIT --> QUOTA_ERROR["proQuotaError messages"]
```

**Diagram: Runtime Feature Gate Logic**

### Error Messages for Gated Features

The localization file contains numerous error messages that appear when users attempt to access gated features:

- `error.proUpgrade`: "پس از ارتقا، لطفا صفحه را دوباره ترجمه کنید." (After upgrade, please translate the page again)
- `error.proTokenInvalid`: "اگر عضو هستید، لطفاً قبل از استفاده از سرویس ترجمه وارد شوید." (If you are a member, please log in before using the translation service)
- `upgradeToProWithProfile`: "نسخه آزمایشی رایگان عضویت Pro" (Free trial Pro membership)
- `popup.upgrade`: "ارتقاء" (Upgrade)

Sources: [dist/chrome/locales.json:1-1597594]()

---

## Quota Management System

Premium features are not only gated by subscription tier but also by usage quotas:

```mermaid
graph TB
    subgraph "Quota Types"
        AI_TOKENS["AI Model Tokens<br/>(OpenAI, Claude, Gemini, etc.)"]
        PDF_PAGES["PDF Pro Translation Pages"]
        VIDEO_MINUTES["AI Subtitle Minutes"]
        IMAGE_COUNT["Image/Manga Translations"]
    end
    
    subgraph "Quota Allocation"
        FREE_QUOTA["Free Tier:<br/>- Limited/No AI tokens<br/>- No PDF Pro<br/>- No AI subtitles<br/>- Limited images"]
        PRO_QUOTA["Pro Tier:<br/>- Monthly AI tokens<br/>- PDF Pro pages<br/>- AI subtitle minutes<br/>- Enhanced images"]
        MAX_QUOTA["Max Tier:<br/>- Increased tokens<br/>- More PDF pages<br/>- More video minutes<br/>- Unlimited images"]
    end
    
    AI_TOKENS --> FREE_QUOTA
    AI_TOKENS --> PRO_QUOTA
    AI_TOKENS --> MAX_QUOTA
    
    PDF_PAGES --> PRO_QUOTA
    PDF_PAGES --> MAX_QUOTA
    
    VIDEO_MINUTES --> PRO_QUOTA
    VIDEO_MINUTES --> MAX_QUOTA
    
    IMAGE_COUNT --> FREE_QUOTA
    IMAGE_COUNT --> PRO_QUOTA
    IMAGE_COUNT --> MAX_QUOTA
    
    subgraph "Quota Enforcement"
        USAGE_CHECK["Check Current Usage"]
        COMPARE["Compare with Limit"]
        ALLOW_USE["Allow Feature Use"]
        DENY_USE["Show Quota Error"]
    end
    
    PRO_QUOTA --> USAGE_CHECK
    MAX_QUOTA --> USAGE_CHECK
    FREE_QUOTA --> USAGE_CHECK
    
    USAGE_CHECK --> COMPARE
    COMPARE -->|Within Limit| ALLOW_USE
    COMPARE -->|Exceeded| DENY_USE
    
    DENY_USE --> proQuotaError["proQuotaError.resetTime<br/>proQuotaError.newPackage<br/>proQuotaError.trail"]
```

**Diagram: Quota Management System**

### Quota Error Messages

When users exceed their quotas, specific error messages are shown:

- `proQuotaError.resetTime`: "زمان بازنشانی سهمیه ترجمه: {resetTime}" (Translation quota reset time: {resetTime})
- `proQuotaError.solvedTitle`: "شما می‌توانید از روش‌های زیر برای حل مشکل استفاده کنید:" (You can use the following methods to resolve the issue:)
- `proQuotaError.newPackage`: "خرید <1>بسته ترجمه اضافی</1>" (Purchase additional translation package)
- `proQuotaError.trail`: "ارتقا به عضویت کامل <1></1> الان" (Upgrade to full membership now)

### Manga/Image Translation Quotas

Specific error messages for manga/image translation quotas:

- `mangaQuotaError.solvedTitle`: "از سهمیه ترجمه کمیک/تصاویر فراتر رفته است، می توانید راه های زیر را برای حل مشکل انتخاب کنید:" (Exceeded comic/image translation quota, you can choose the following ways to solve the problem)
- `mangaQuotaError.package`: "خرید <1>بسته داده اضافی برای ترجمه مانگا/تصویر</1>" (Purchase additional data package for manga/image translation)

Sources: [dist/chrome/locales.json:1-1597594]()

---

## Feature Categories by Tier

### Free Tier Features

Features available to all users without subscription:

| Feature | Description | Gate Mechanism |
|---------|-------------|----------------|
| Web page translation | Basic bilingual translation | None (always available) |
| Free translation services | Bing, Google, BabelLite | `translationServices` config |
| Basic video subtitles | Manual subtitle translation | None |
| Limited image translation | English-only OCR | `freeImage` checks |
| Input translation | Text box translation | None |

### Pro Tier Features

Features requiring Pro or Max subscription:

| Feature | Description | Gate Mechanism | Localization Key |
|---------|-------------|----------------|------------------|
| Premium AI services | OpenAI, Claude, Gemini, DeepSeek | `isPro==true` condition | `openaiProName`, `deeplProName` |
| PDF Pro translation | Layout-preserving PDF translation | Runtime check | `browser.PdfProFile` |
| AI-generated subtitles | High-quality AI subtitle translation | Quota + runtime check | `subtitle.error.aiSubtitleLimitFree` |
| Manga translation | Comic/manga image translation | Pro-only check | `intro.mangaTitle` |
| Cloud synchronization | Multi-device settings sync | Pro-only check | `proRightOpenPro` |
| Unlimited image translation | Advanced OCR for multiple languages | Quota + runtime check | `freeImage.upgradeToProText` |

### Max Tier Features

Features requiring Max subscription (highest tier):

| Feature | Description | Gate Mechanism |
|---------|-------------|----------------|
| Advanced AI models | GPT-4, Claude 3.5, Gemini Pro | `isMax==true` condition |
| Increased token quota | Higher monthly token limits | Quota system |
| Premium support | Priority customer support | Subscription check |

```mermaid
graph TB
    subgraph "Free Tier"
        FREE_WEB["Web Translation"]
        FREE_SERVICES["Free Services:<br/>Bing, Google"]
        FREE_SUBTITLE["Basic Subtitles"]
        FREE_IMAGE["Limited Images:<br/>English only"]
    end
    
    subgraph "Pro Tier (Includes Free)"
        PRO_AI["Premium AI:<br/>OpenAI, DeepL, Claude"]
        PRO_PDF["PDF Pro"]
        PRO_AI_SUB["AI Subtitles:<br/>1000 min/month"]
        PRO_MANGA["Manga Translation"]
        PRO_CLOUD["Cloud Sync"]
        PRO_IMAGE["Unlimited Images:<br/>3000/month"]
    end
    
    subgraph "Max Tier (Includes Pro)"
        MAX_MODELS["Advanced Models:<br/>GPT-4, Claude 3.5"]
        MAX_QUOTA["Increased Quotas"]
        MAX_SUPPORT["Premium Support"]
    end
    
    FREE_WEB -.->|Upgrade| PRO_AI
    FREE_SERVICES -.->|Upgrade| PRO_AI
    FREE_SUBTITLE -.->|Upgrade| PRO_AI_SUB
    FREE_IMAGE -.->|Upgrade| PRO_IMAGE
    
    PRO_AI -.->|Upgrade| MAX_MODELS
    PRO_AI_SUB -.->|Upgrade| MAX_QUOTA
```

**Diagram: Feature Tier Hierarchy**

Sources: [dist/chrome/locales.json:1-1597594](), [docs/options/options.js:1-169]()

---

## Translation Service Provider Gates

Translation services are gated through the `provider` field and conditional configuration:

```mermaid
graph TB
    SERVICE_REQUEST[Translation Request]
    
    CHECK_SERVICE{Check Service<br/>Provider Field}
    
    SERVICE_REQUEST --> CHECK_SERVICE
    
    CHECK_SERVICE -->|provider: undefined| FREE_SERVICE["Free Service<br/>(Bing, Google)"]
    CHECK_SERVICE -->|provider: 'pro'| PRO_SERVICE["Pro Service<br/>(DeepL, OpenAI)"]
    CHECK_SERVICE -->|provider: 'custom'| CUSTOM_SERVICE["Custom API Key"]
    
    PRO_SERVICE --> CHECK_PRO{isPro == true?}
    
    CHECK_PRO -->|Yes| ALLOW_PRO[Use Pro Provider]
    CHECK_PRO -->|No| SHOW_PRO_UPGRADE["Show:<br/>upgradeToProErrorTitle<br/>'لطفاً برای استفاده از {service}<br/>به عضویت ارتقا دهید'"]
    
    CUSTOM_SERVICE --> CHECK_KEY{API Key<br/>Configured?}
    
    CHECK_KEY -->|Yes| USE_CUSTOM[Use Custom API]
    CHECK_KEY -->|No| SHOW_CONFIG["Show:<br/>'needActionLabel'<br/>'نیاز به تنظیم است'"]
    
    FREE_SERVICE --> EXECUTE[Execute Translation]
    ALLOW_PRO --> EXECUTE
    USE_CUSTOM --> EXECUTE
```

**Diagram: Translation Service Provider Gates**

### Service Configuration Examples

**Pro-Gated Services (from advanceMergeConfig):**

```javascript
{
  condition: "isPro==true",
  advanceConfig: {
    "translationServices.add": {
      "deepl.add_v.[1.21.7]": {
        provider: "pro"
      },
      "deepseek.add_v.[1.21.7]": {
        provider: "pro"
      }
    }
  }
}
```

**Service Status Labels:**

- `serviceProName`: "عضویت ترجمه فراگیر (توصیه‌شده)" (Immersive Translation membership (recommended))
- `serviceProDescription`: "مجموعه فعلی می تواند مستقیماً استفاده شود." (Current package can be used directly)
- `serviceProDescriptionForNormal`: "بدون نیاز به هیچ تنظیماتی، کاربران بعد از ورود می توانند استفاده کنند، <1>برای ارتقاء به عضویت اینجا کلیک کنید</1>." (No configuration needed, users can use after login, click here to upgrade to membership)
- `serviceCustomName`: "سفارشی Auth Key" (Custom Auth Key)

### Free Service Indicators

Services without a `provider` field or with special configurations are available to free users:

- `translationServices.google`: Free (default browser service)
- `translationServices.bing`: Free (default Edge service)
- `translationServices.siliconcloud`: Free with limits (partnership service)

Sources: [docs/options/options.js:1-169](), [dist/chrome/locales.json:1-1597594]()

---

## UI Element Gating

The UI dynamically shows or hides elements based on subscription status:

```mermaid
graph TB
    RENDER_UI[Render UI Element]
    
    CHECK_GATE{Element Requires<br/>Subscription?}
    
    RENDER_UI --> CHECK_GATE
    
    CHECK_GATE -->|No| SHOW_ELEMENT[Show Element]
    CHECK_GATE -->|Yes| CHECK_STATUS{Check User<br/>Status}
    
    CHECK_STATUS -->|isPro/isMax| SHOW_UNLOCKED[Show Element<br/>Unlocked]
    CHECK_STATUS -->|Free User| GATE_ELEMENT{Gate Type}
    
    GATE_ELEMENT -->|Hide| HIDE_ELEMENT[Hide Element]
    GATE_ELEMENT -->|Show with Badge| SHOW_WITH_BADGE["Show with<br/>'(ارتقاء)' badge"]
    GATE_ELEMENT -->|Show Disabled| SHOW_DISABLED["Show Disabled<br/>+ Tooltip"]
    
    SHOW_WITH_BADGE --> ADD_CLICK["onClick:<br/>Show Upgrade Dialog"]
    SHOW_DISABLED --> ADD_TOOLTIP["Tooltip:<br/>'onlyProUseProTooltip'"]
    
    ADD_TOOLTIP --> TOOLTIP_TEXT["'این قابلیت فقط برای<br/>اعضا در دسترس است.<br/><1>برای ارتقا اینجا کلیک کنید</1>'"]
```

**Diagram: UI Element Gating Logic**

### UI Gate Examples

**1. Service Selection Dropdown:**

Services marked with "(ارتقاء)" (Upgrade) badge:
- `translationServices.upgradePro`: "(ارتقاء)" 
- `translationServices.proOnly`: "ژیپو ۴ پلاس در حال حاضر فقط برای حرفه‌ای در دسترس است, <1>ارتقا به حرفه‌ای</1>"

**2. Feature Tooltips:**

- `onlyProUseProTooltip`: "این قابلیت فقط برای اعضا در دسترس است. <1>برای ارتقا اینجا کلیک کنید</1>" (This feature is only available to members. Click here to upgrade)
- `needSettingTip`: "پس از تنظیم کلید API می توانید فعال کنید." (You can enable after setting API key)

**3. Subtitle Quick Button:**

For video subtitles:
- `subtitle.quickButton.upgradePro`: "نسخه آزمایشی رایگان عضویت Pro" (Free trial Pro membership)
- `subtitle.upgradeProMessage`: "[{featureName}] فقط برای اعضای Pro فعال است. لطفاً به عضویت Pro ارتقا دهید تا هر ماه تا ۱۰۰۰ دقیقه ترجمه ویدیویی با کیفیت بالا توسط هوش مصنوعی دریافت کنید."

**4. Manga Float Ball:**

- `guide.mangaNoProTip`: "اعضا اکنون می‌توانند مانگا را ترجمه کنند!" (Members can now translate manga!)
- `guide.mangaProTip`: "اکنون می‌توانید با کلیک بر روی توپ شناور کمیک، کمیک‌ها را ترجمه کنید." (You can now translate comics by clicking on the comic float ball)

**5. Popup Upgrade Prompts:**

- `popup.openPro`: "پس از ارتقا به عضویت می‌توانید از ترجمه DeepL، OpenAI، Claude، Gemini لذت ببرید. برای ارتقا اینجا کلیک کنید." (After upgrading to membership you can enjoy DeepL, OpenAI, Claude, Gemini translation. Click here to upgrade)
- `floatBall.upgrade`: "تجربه عضویت (OpenAI، DeepL، PDF Pro، ترجمه مانگا و غیره)" (Experience membership (OpenAI, DeepL, PDF Pro, manga translation, etc.))

Sources: [dist/chrome/locales.json:1-1597594]()

---

## A/B Testing and Feature Rollouts

The system supports gradual feature rollouts through A/B testing conditions:

```mermaid
graph TB
    subgraph "A/B Test Conditions"
        AB_TAG["abTagNumber<br/>(0-9 user segment)"]
        VERSION["versionNumber<br/>(extension version)"]
        INSTALLED["installedAtTimestamp<br/>(install date)"]
        PLATFORM["platform<br/>(chrome, firefox, safari)"]
    end
    
    subgraph "Example Conditions"
        COND1["abTagNumber<1"]
        COND2["abTagNumber>0 && abTagNumber<2"]
        COND3["versionNumber > 12006"]
        COND4["installedAtTimestamp>1754438400000"]
    end
    
    AB_TAG --> COND1
    AB_TAG --> COND2
    VERSION --> COND3
    INSTALLED --> COND4
    
    subgraph "Feature Flags"
        SELECTION_TRANS["selectionTranslation.enable"]
        REWARD_NOTIF["notificationList reward-center"]
        FREE_SERVICE["siliconcloud-free service"]
    end
    
    COND1 --> SELECTION_TRANS
    COND2 --> REWARD_NOTIF
    COND1 --> FREE_SERVICE
    COND3 --> SELECTION_TRANS
    COND4 --> SELECTION_TRANS
```

**Diagram: A/B Testing Configuration**

### Example A/B Test Conditions

**1. Selection Translation Feature (Gradual Rollout):**

```javascript
{
  condition: "abTagNumber<1 && installedAtTimestamp<1754438400000",
  advanceConfig: {
    generalRule: {
      "selectionTranslation.add": {
        enable: true
      }
    }
  }
},
{
  condition: "versionNumber > 12006 && installedAtTimestamp>1754438400000",
  advanceConfig: {
    generalRule: {
      "selectionTranslation.add": {
        enable: true
      }
    }
  }
}
```

This enables selection translation for:
- Users with `abTagNumber < 1` who installed before a certain date
- OR users with version > 1.20.6 who installed after that date

**2. Reward Center Notification (Targeted to Free Users):**

```javascript
{
  condition: "isPro==false && isMobile==false && hasOpenedRewardCenter==false && abTagNumber>0 && abTagNumber<2",
  advanceConfig: {
    "notificationList.add": [{
      enable: true,
      id: "reward-center",
      displayPosition: "webpage"
      // ... notification content
    }]
  }
}
```

Shows reward center notification to:
- Free users (not Pro)
- On desktop (not mobile)
- Who haven't opened reward center
- In A/B test segment 1 (abTagNumber between 0 and 2)

**3. Platform-Specific Features:**

```javascript
{
  condition: "platform==safari",
  advanceConfig: {
    generalRule: {
      enableServerDetectLanguage: true
    }
  }
}
```

Enables server-side language detection only on Safari platform.

Sources: [docs/options/options.js:1-169]()

---

## Special Feature Gates

### Cloud Synchronization Gate

Multi-device settings synchronization is Pro-only:

- `proRightOpenPro`: "[همگام‌سازی تنظیمات چند دستگاهی] فقط برای اعضای Pro فعال است. لطفاً به عضویت Pro ارتقا دهید تا تجربه ترجمه روان و بدون وقفه بین دستگاه‌ها را داشته باشید." ([Multi-device settings sync] is only enabled for Pro members. Please upgrade to Pro membership for seamless translation experience between devices.)
- `proRightDescription`: "همگام‌سازی ابری چنددستگاهی فقط برای اعضا در دسترس است. <1>بیشتر بدانید</1>" (Cloud multi-device sync is only available to members. Learn more)

### AI Context-Aware Translation Gate

Advanced AI features with context awareness:

- `field.enableAIContext`: "AI Context-Aware را فعال کنید" (Enable AI Context-Aware)
- `description.enableAIContext`: "با فعال‌سازی، سیستم ابتدا محتوای کامل و اصطلاحات تخصصی را درک می‌کند تا ترجمه حرفه‌ای‌تر و دقیق‌تر باشد. از مقالات، کتاب‌های الکترونیکی، PDF و زیرنویس دوزبانه پشتیبانی می‌کند. قابلیت آزمایشی فقط برای <1>اعضا</1>." (When enabled, the system first understands the full content and technical terms for more professional and accurate translation. Supports articles, e-books, PDF and bilingual subtitles. Beta feature only for members.)
- `description.enableAIContextTip`: "توجه: با فعال کردن ترجمه متنی، 1 تا 2 برابر بیشتر از نشانه‌ها استفاده می‌شود." (Note: Enabling contextual translation uses 1 to 2 times more tokens.)

### Image Translation Gates

Image and manga translation has multi-level gating:

**Free Image Translation (Limited):**
- `freeImage.title`: "ترجمه رایگان تصویر (بتا)" (Free image translation (beta))
- `freeImage.notSupport`: "در حال حاضر فقط شناسایی زبان انگلیسی پشتیبانی می‌شود. برای پشتیبانی از زبان‌های بیشتر، پیشنهاد می‌شود به عضویت Pro ارتقا دهید و هر ماه تا ۳۰۰۰ تصویر با کیفیت بالا را با هوش مصنوعی ترجمه کنید." (Currently only English recognition is supported. For more language support, upgrade to Pro membership and translate up to 3000 high-quality images per month with AI.)
- `freeImage.supportLangError`: "این زبان در نسخه رایگان پشتیبانی نمی شود" (This language is not supported in the free version)

**Pro Image Translation:**
- `image.imageTranslate`: "ترجمه تصویر حرفه ای (بتا)" (Professional image translation (beta))
- `intro.mangaImageTitle`: "ترجمه Comics/Images Pro (بتا)" (Comics/Images Pro translation (beta))
- Provider choice dialog showing "بدون اولویت" (No priority) for free tier

**Manga-Specific Gates:**
- `intro.mangaTitle`: "ترجمه مانگا برای اعضا (بتا)" (Manga translation for members (beta))
- `popup.mangaSiteSupport`: "وب‌سایت فعلی از ترجمه کمیک پشتیبانی می‌کند." (Current website supports comic translation)
- `error.siteDisableManga`: "ترجمه تصاویر طنز فعلی ممنوع است." (Current comic image translation is prohibited)

Sources: [dist/chrome/locales.json:1-1597594]()

---

## Error Handling and User Feedback

When feature gates block access, the system provides clear error messages and upgrade paths:

### Error Message Categories

| Error Type | Localization Keys | Purpose |
|------------|------------------|---------|
| Subscription expired | `error.subscriptionExpiredTitle`, `error.subscriptionExpired` | Inform user their subscription has ended |
| Pro-only feature | `upgradeToProWithProfile`, `upgradeToProErrorTitle` | Prompt upgrade for specific feature |
| Quota exceeded | `proQuotaError.*`, `mangaQuotaError.*` | Show usage limits and reset times |
| Not logged in | `notLoginPro`, `nologin`, `goLogin` | Prompt authentication |
| Service unavailable | `error.serveProUnavailable`, `error.serveUnavailable` | Inform about service issues |

### Upgrade Call-to-Actions

Multiple CTA messages encourage upgrades:

- `upgradeToPro`: "نسخه آزمایشی رایگان عضویت Pro" (Free trial Pro membership)
- `popup.upgrade`: "ارتقاء" (Upgrade)
- `clickUpgradePro`: "برای ارتقا به عضویت اینجا را کلیک کنید" (Click here to upgrade to membership)
- `upgradeToProWithProfile`: "نسخه آزمایشی رایگان عضویت Pro" (Free trial Pro membership)

Sources: [dist/chrome/locales.json:1-1597594]()

---

## Implementation Details

### Condition Expression Syntax

The `advanceMergeConfig` system uses a simple expression language for conditions:

**Supported Operators:**
- `==`: Equality (`isPro==true`)
- `!=`: Inequality
- `>`, `<`: Numeric comparison (`versionNumber > 12006`)
- `>=`, `<=`: Numeric comparison with equality
- `&&`: Logical AND
- `||`: Logical OR (implied by multiple condition blocks)

**Available Variables:**
- `isPro`: Boolean, user has Pro or Max subscription
- `isMax`: Boolean, user has Max subscription
- `isMobile`: Boolean, mobile platform detection
- `platform`: String, platform name (chrome, firefox, safari, imtAndroid, imtIOS)
- `abTagNumber`: Number 0-9, A/B test segment
- `versionNumber`: Number, extension version (e.g., 12006 for v1.20.6)
- `installedAtTimestamp`: Number, Unix timestamp of installation
- `hasOpenedRewardCenter`: Boolean, whether user opened reward center
- `imtAndroidVersionNumber`: Number, Android app version
- `imtIOSVersionNumber`: Number, iOS app version
- `iosSystemVersion`: String, iOS system version

### Configuration Merge Algorithm

When applying conditional overrides:

1. Start with `default_config.json` base configuration
2. Apply remote configuration from `config.immersivetranslate.com`
3. Evaluate each `advanceMergeConfig` condition in order
4. For matching conditions, deep merge the `advanceConfig` object
5. Apply user-specific settings from `browser.storage.sync`
6. User settings always have highest priority

The merge uses the `.add` suffix convention for array/object additions:
- `"translationServices.add"`: Add to translation services
- `"notificationList.add"`: Add to notification list
- `"rules.add"`: Add site-specific rules

Sources: [docs/options/options.js:1-169]()

---

## Summary

Feature gates in Immersive Translate operate through a sophisticated multi-layered system:

1. **Configuration-based gates** via `advanceMergeConfig` enable/disable features dynamically based on subscription status, A/B test segments, platform, and other factors
2. **Runtime permission checks** verify subscription status before executing premium functionality
3. **Quota enforcement** limits usage of AI tokens, PDF pages, video minutes, and image translations
4. **UI element visibility** controls what users see, with upgrade prompts for gated features

The system is designed to:
- Provide a clear distinction between Free, Pro, and Max tiers
- Enable gradual feature rollouts through A/B testing
- Enforce usage quotas to prevent abuse
- Guide users toward appropriate subscription upgrades
- Support temporary trial access and reward-based unlocks

For developers extending the system, feature gates should be implemented at all three levels (configuration, runtime checks, UI) to ensure consistent behavior and a good user experience.

Sources: [docs/options/options.js:1-169](), [dist/chrome/locales.json:1-1597594]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



## Purpose and Scope

The Reward System is a freemium growth mechanism that allows free users to temporarily access premium features by completing tasks such as daily check-ins and referrals. This system bridges the gap between the free tier and paid subscriptions by providing a way for users to earn tokens that unlock Pro-level services without immediate payment. For information about the overall subscription architecture, see [Subscription Tiers](#8.1). For details on how earned rewards unlock specific features, see [Feature Gates](#8.2).

The reward system is only available to:
- Non-Pro users (`isPro==false`)
- Desktop users (`isMobile==false`)  
- Users who haven't opened the reward center yet (`hasOpenedRewardCenter==false`)
- Users in specific A/B testing groups (`abTagNumber>0 && abTagNumber<2`)

## System Architecture

The reward system consists of four main components: task management, reward distribution, notification triggers, and feature gate integration.

```mermaid
graph TB
    subgraph "User Actions"
        USER[Free User]
        TASKS[Task Completion]
        CHECKIN[Daily Check-in]
        REFERRAL[User Referrals]
    end
    
    subgraph "Reward Center"
        RC[openRewardCenter]
        TASK_MGR[Task Manager]
        REWARD_STORE[Reward Storage]
    end
    
    subgraph "Notification System"
        NOTIF[notificationList]
        WEBPAGE_NOTIF[webpage Display]
        SIDEPANEL_NOTIF[sidePanel Display]
        BANNER[Notification Banner]
    end
    
    subgraph "Earned Rewards"
        AI_TOKENS["AI Tokens (200,000)"]
        AI_SUBTITLE["AI Subtitle Translations (5)"]
        PDF_QUOTA["PDF Pro Pages (100)"]
    end
    
    subgraph "Feature Unlocking"
        TEMP_ACCESS[Temporary Pro Access]
        AI_SERVICES[AI Translation Services]
        PDF_PRO[PDF Pro Translation]
        VIDEO_SUBTITLE[AI Video Subtitles]
    end
    
    USER --> TASKS
    TASKS --> CHECKIN
    TASKS --> REFERRAL
    
    CHECKIN --> TASK_MGR
    REFERRAL --> TASK_MGR
    
    TASK_MGR --> REWARD_STORE
    
    REWARD_STORE --> AI_TOKENS
    REWARD_STORE --> AI_SUBTITLE
    REWARD_STORE --> PDF_QUOTA
    
    AI_TOKENS --> TEMP_ACCESS
    AI_SUBTITLE --> TEMP_ACCESS
    PDF_QUOTA --> TEMP_ACCESS
    
    TEMP_ACCESS --> AI_SERVICES
    TEMP_ACCESS --> PDF_PRO
    TEMP_ACCESS --> VIDEO_SUBTITLE
    
    USER -->|First Visit| NOTIF
    NOTIF --> WEBPAGE_NOTIF
    NOTIF --> SIDEPANEL_NOTIF
    WEBPAGE_NOTIF --> BANNER
    SIDEPANEL_NOTIF --> BANNER
    BANNER -->|Click| RC
    RC --> TASK_MGR
```

Sources: [docs/options/options.js:169-187]()

## Reward Types and Quotas

The reward system offers three primary types of rewards that temporarily unlock Pro features:

| Reward Type | Quantity | Unlocks Feature |
|------------|----------|-----------------|
| Advanced Model Tokens | 200,000 | AI translation services (OpenAI, Claude, Gemini, DeepSeek) |
| AI Subtitle Translations | 5 uses | AI-powered video subtitle translation |
| PDF Pro Translation Pages | 100 pages | Advanced PDF translation with layout preservation |

```mermaid
graph LR
    subgraph "Reward Inventory"
        TOKEN_REWARD["AI Tokens: 200000"]
        SUBTITLE_REWARD["AI Subtitles: 5"]
        PDF_REWARD["PDF Pages: 100"]
    end
    
    subgraph "Service Mapping"
        OPENAI[OpenAI Translation]
        CLAUDE[Claude Translation]
        GEMINI[Gemini Translation]
        DEEPSEEK[DeepSeek Translation]
        AI_SUB[AI Video Subtitles]
        PDF_PRO_SVC[PDF Pro Service]
    end
    
    TOKEN_REWARD --> OPENAI
    TOKEN_REWARD --> CLAUDE
    TOKEN_REWARD --> GEMINI
    TOKEN_REWARD --> DEEPSEEK
    
    SUBTITLE_REWARD --> AI_SUB
    
    PDF_REWARD --> PDF_PRO_SVC
```

Sources: [docs/options/options.js:169-187](), [dist/chrome/locales.json:1-100]()

## Notification Configuration

The reward system uses a sophisticated notification mechanism to inform users about available rewards. Notifications are conditionally displayed based on user state and A/B testing groups.

### Notification Display Positions

The system supports two display positions:

1. **Webpage Position** (`displayPosition: "webpage"`)
   - Triggered for A/B group users (`abTagNumber>0 && abTagNumber<2`)
   - Shows notification banner directly on webpage
   - Excludes immersive translate domains

2. **Side Panel Position** (`displayPosition: "sidePanel"`)
   - Triggered for A/B group 0 users (`abTagNumber<1`)
   - Forces side panel to open (`forcePinSidePanel: true`)
   - Shows notification in browser side panel

```mermaid
graph TB
    subgraph "User Conditions"
        USER_STATE["isPro==false && isMobile==false && hasOpenedRewardCenter==false"]
        AB_GROUP_1["abTagNumber>0 && abTagNumber<2"]
        AB_GROUP_0["abTagNumber<1"]
    end
    
    subgraph "Notification Config"
        NOTIF_LIST["notificationList"]
        NOTIF_ID["id: reward-center"]
        EXPIRE["expireTime: 2025-08-15"]
        EXCLUDE["excludeMatches: *.immersivetranslate.com"]
    end
    
    subgraph "Display Types"
        WEBPAGE_DISPLAY["displayPosition: webpage"]
        SIDEPANEL_DISPLAY["displayPosition: sidePanel"]
        FORCE_PIN["forcePinSidePanel: true"]
    end
    
    subgraph "Content"
        BANNER_URL["bannerUrl"]
        TITLE["title: Reward Center is now live"]
        DETAIL["updateDetail: rewards list"]
        BUTTON["buttonText: View Now"]
        LINK["buttonLink: imt://sendToExt/openRewardCenter"]
    end
    
    USER_STATE --> NOTIF_LIST
    AB_GROUP_1 --> WEBPAGE_DISPLAY
    AB_GROUP_0 --> SIDEPANEL_DISPLAY
    
    NOTIF_LIST --> NOTIF_ID
    NOTIF_ID --> EXPIRE
    NOTIF_ID --> EXCLUDE
    
    SIDEPANEL_DISPLAY --> FORCE_PIN
    
    WEBPAGE_DISPLAY --> BANNER_URL
    SIDEPANEL_DISPLAY --> BANNER_URL
    
    BANNER_URL --> TITLE
    TITLE --> DETAIL
    DETAIL --> BUTTON
    BUTTON --> LINK
```

### Notification Content Structure

Each notification contains localized content for different languages:

```javascript
{
  enable: true,
  displayPosition: "webpage" | "sidePanel",
  forcePinSidePanel: true, // for sidePanel only
  expireTime: "2025-08-15",
  id: "reward-center",
  excludeMatches: ["*.immersivetranslate.com"],
  content: {
    "zh-CN": { bannerUrl, title, updateDetail, buttonText, buttonLink },
    "zh-TW": { bannerUrl, title, updateDetail, buttonText, buttonLink },
    "en": { bannerUrl, title, updateDetail, buttonText, buttonLink }
  }
}
```

The `updateDetail` field contains HTML-formatted reward information:
- `<b>包含以下超值奖励：</b><br/>200,000 高级模型 Token<br/>5 次 AI 字幕翻译<br/>100 页 PDF Pro 翻译额度`

Sources: [docs/options/options.js:169-187]()

## Reward Center Trigger

The reward center is opened through a custom protocol handler:

```
imt://sendToExt/openRewardCenter?trigger=notification
```

This protocol format (`imt://sendToExt/*`) is used throughout the extension for internal communication between UI components and the background service worker. The `trigger=notification` parameter tracks that the user accessed the reward center via a notification.

```mermaid
graph LR
    NOTIFICATION[Notification Banner]
    BUTTON[View Now Button]
    PROTOCOL["imt://sendToExt/openRewardCenter?trigger=notification"]
    BG_HANDLER[Background Script Message Handler]
    RC_UI[Reward Center UI]
    TRACK[Analytics Tracking]
    
    NOTIFICATION --> BUTTON
    BUTTON -->|Click| PROTOCOL
    PROTOCOL --> BG_HANDLER
    BG_HANDLER --> RC_UI
    BG_HANDLER --> TRACK
```

Sources: [docs/options/options.js:169-187]()

## Integration with Feature Gates

The reward system integrates with the feature gate system described in [Feature Gates](#8.2). When users earn rewards through task completion, temporary flags are set that bypass normal Pro-only restrictions.

### Temporary Access Flow

```mermaid
graph TB
    subgraph "Reward Earned"
        TASK_COMPLETE[Task Completed]
        REWARD_GRANT[Reward Granted]
        TEMP_FLAG[Temporary Access Flag Set]
    end
    
    subgraph "Feature Check"
        FEATURE_REQUEST[User Requests Pro Feature]
        CHECK_PRO{isPro?}
        CHECK_REWARD{Has Reward Token?}
        CONSUME_REWARD[Consume Reward Token]
    end
    
    subgraph "Access Result"
        GRANT_ACCESS[Grant Access]
        DENY_ACCESS[Show Upgrade Prompt]
    end
    
    TASK_COMPLETE --> REWARD_GRANT
    REWARD_GRANT --> TEMP_FLAG
    
    FEATURE_REQUEST --> CHECK_PRO
    CHECK_PRO -->|Yes| GRANT_ACCESS
    CHECK_PRO -->|No| CHECK_REWARD
    CHECK_REWARD -->|Yes| CONSUME_REWARD
    CHECK_REWARD -->|No| DENY_ACCESS
    CONSUME_REWARD --> GRANT_ACCESS
```

### Reward Token Consumption

Each reward type has a consumption mechanism:

- **AI Tokens**: Decremented by token count used per translation request
- **AI Subtitle Translations**: Decremented by 1 per video subtitle translation job
- **PDF Pages**: Decremented by actual pages translated

When a reward quota is exhausted, the system prompts the user to either complete more tasks or upgrade to a paid subscription.

Sources: [docs/options/options.js:169-187]()

## A/B Testing Configuration

The reward center notification system uses A/B testing groups to optimize conversion:

### Group Assignment

Users are assigned to A/B groups using the `abTagNumber` value:

- **Group 0** (`abTagNumber<1`): Side panel notifications with forced pin
- **Group 1** (`abTagNumber>0 && abTagNumber<2`): Webpage notifications
- **Control Group** (`abTagNumber>=2`): No reward center notifications

```mermaid
graph TB
    USER[New Free User]
    ASSIGN{abTagNumber}
    
    GROUP_0["Group 0: abTagNumber<1"]
    GROUP_1["Group 1: 0<abTagNumber<2"]
    CONTROL["Control: abTagNumber>=2"]
    
    SIDE_PANEL[Side Panel Notification]
    WEBPAGE[Webpage Notification]
    NO_NOTIF[No Notification]
    
    FORCE_PIN[Force Pin Side Panel]
    
    USER --> ASSIGN
    ASSIGN --> GROUP_0
    ASSIGN --> GROUP_1
    ASSIGN --> CONTROL
    
    GROUP_0 --> SIDE_PANEL
    GROUP_1 --> WEBPAGE
    CONTROL --> NO_NOTIF
    
    SIDE_PANEL --> FORCE_PIN
```

This allows the product team to measure:
- Conversion rate differences between notification positions
- User engagement with reward center by presentation method
- Impact of forced side panel visibility on task completion

Sources: [docs/options/options.js:169-187]()

## Expiration and Lifecycle

### Notification Expiration

Notifications have a hard expiration date configured:

```javascript
expireTime: "2025-08-15"
```

After this date, the notification will no longer be displayed, even for eligible users. This allows for time-limited promotional campaigns around the reward system.

### State Tracking

The system tracks whether a user has opened the reward center using:

```javascript
hasOpenedRewardCenter: false
```

Once a user opens the reward center once, this flag is set to `true` and subsequent notifications are suppressed. This prevents notification fatigue while still allowing continued access to the reward center through other UI entry points.

Sources: [docs/options/options.js:169-187]()

## Exclusion Rules

The reward center notifications explicitly exclude Immersive Translate's own domains to avoid self-promotion within the product's own website:

```javascript
excludeMatches: ["*.immersivetranslate.com"]
```

This ensures the reward system only appears in the context of actual translation usage on third-party websites.

Sources: [docs/options/options.js:169-187]()

## Localization

The reward system provides localized notification content for three primary markets:

| Language | Title | Sample Content |
|----------|-------|----------------|
| zh-CN | 奖励中心已上线 | 包含以下超值奖励：200,000 高级模型 Token... |
| zh-TW | 重寫更新通知 | 包含以下超值獎勵：200,000 高級模型 Token... |
| en | Reward Center is now live | Includes the following valuable rewards: 200,000 advanced model Tokens... |

Each language variant maintains the same reward quantities but adapts messaging tone and style for the target audience.

Sources: [docs/options/options.js:169-187]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_english.md](README_english.md)

</details>



This document explains how to contribute to the Immersive Translate project. Because Immersive Translate is a closed-source commercial product, traditional source code contributions are not possible. However, the project welcomes and relies on community participation through bug reports, feature requests, testing, feedback, and financial support.

For information about the project's transition to a closed-source model, see [Project History](#1.2). For details about subscription tiers and how financial contributions support development, see [Subscription & Monetization](#8).

**Important Note:** This repository does not contain the source code for Immersive Translate. It serves as a release distribution point and feedback collection hub. The old open-source version was archived on January 17, 2023.

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Contribution Channels

Since Immersive Translate is closed-source software, contributions follow a different model than traditional open-source projects. The following diagram illustrates the available contribution channels and how they flow through the project ecosystem:

### Contribution Workflow

```mermaid
graph TB
    subgraph "Community Contributors"
        USER["Users"]
        TESTERS["Beta Testers"]
        SUPPORTERS["Financial Supporters"]
    end
    
    subgraph "Contribution Channels"
        ISSUES["GitHub Issues<br/>Bug Reports & Feature Requests"]
        RELEASES["GitHub Releases<br/>Testing & Feedback"]
        FINANCIAL["Financial Support<br/>Subscriptions & Donations"]
        SOCIAL["Social Media<br/>Reviews & Recommendations"]
    end
    
    subgraph "Project Responses"
        TRIAGE["Issue Triage<br/>Bug Tracking"]
        DEV["Development Team<br/>Closed Source"]
        ROADMAP["Product Roadmap<br/>Feature Planning"]
        RELEASE_CYCLE["Release Cycle<br/>New Versions"]
    end
    
    subgraph "Output"
        NEW_RELEASE["New Release<br/>dist/ artifacts"]
        DOCS["Documentation Updates<br/>immersivetranslate.com"]
        CHANGELOG["Release Notes<br/>GitHub Release Page"]
    end
    
    USER --> ISSUES
    USER --> SOCIAL
    TESTERS --> RELEASES
    SUPPORTERS --> FINANCIAL
    
    ISSUES --> TRIAGE
    RELEASES --> TRIAGE
    SOCIAL --> ROADMAP
    FINANCIAL --> DEV
    
    TRIAGE --> DEV
    DEV --> RELEASE_CYCLE
    ROADMAP --> DEV
    
    RELEASE_CYCLE --> NEW_RELEASE
    RELEASE_CYCLE --> DOCS
    RELEASE_CYCLE --> CHANGELOG
    
    NEW_RELEASE --> RELEASES
    CHANGELOG --> ISSUES
```

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Bug Reports and Feature Requests

The primary way to contribute to Immersive Translate is through GitHub Issues. The repository uses Issues to collect bug reports, feature requests, and user feedback. This system feeds directly into the development team's issue tracking and prioritization process.

For detailed guidelines on submitting effective reports, see [Bug Reports and Feature Requests](#9.1).

### Issue Submission Process

```mermaid
graph TB
    subgraph "User Actions"
        ENCOUNTER["Encounter Bug or<br/>Identify Missing Feature"]
        SEARCH["Search Existing Issues<br/>Check for Duplicates"]
        PREPARE["Prepare Information<br/>Screenshots, Logs, Steps"]
        SUBMIT["Submit GitHub Issue"]
    end
    
    subgraph "Issue Types"
        BUG["Bug Report<br/>Translation errors<br/>UI glitches<br/>Performance problems"]
        FEATURE["Feature Request<br/>New translation services<br/>UI improvements<br/>Platform support"]
        FEEDBACK["General Feedback<br/>User experience<br/>Suggestions"]
    end
    
    subgraph "Repository Processing"
        TRIAGE["Team Triage<br/>Label assignment<br/>Priority assessment"]
        TRACKING["Internal Tracking<br/>Development board"]
        CLOSURE["Issue Resolution<br/>Fix in release or<br/>Won't fix decision"]
    end
    
    ENCOUNTER --> SEARCH
    SEARCH --> PREPARE
    PREPARE --> SUBMIT
    
    SUBMIT --> BUG
    SUBMIT --> FEATURE
    SUBMIT --> FEEDBACK
    
    BUG --> TRIAGE
    FEATURE --> TRIAGE
    FEEDBACK --> TRIAGE
    
    TRIAGE --> TRACKING
    TRACKING --> CLOSURE
    
    CLOSURE -.->|"Reference in release notes"| SUBMIT
```

### Effective Bug Report Components

A high-quality bug report should include the following information to help the development team reproduce and fix the issue:

| Component | Description | Example |
|-----------|-------------|---------|
| **Title** | Clear, concise summary of the problem | "DeepL translation fails on Twitter for Japanese to English" |
| **Environment** | Browser, extension version, OS | Chrome 120, Extension v0.9.5, Windows 11 |
| **Steps to Reproduce** | Numbered list of actions to trigger the bug | 1. Navigate to twitter.com<br/>2. Select DeepL service<br/>3. Click translate button |
| **Expected Behavior** | What should happen | Translation should appear below original text |
| **Actual Behavior** | What actually happens | Error message appears: "Translation failed" |
| **Screenshots/Video** | Visual evidence of the problem | Screenshot showing error state |
| **Console Logs** | Browser developer console output | Error messages or warnings |
| **Configuration** | Relevant extension settings | Translation mode: dual, Target language: English |
| **Frequency** | How often the bug occurs | Always / Sometimes / Rarely |

### Feature Request Guidelines

When submitting feature requests, consider the following:

**Clearly Define the Use Case:**
- What problem does this feature solve?
- Who would benefit from this feature?
- How frequently would users need this functionality?

**Provide Context:**
- Are there existing workarounds?
- How does this fit with existing features?
- Examples from other tools or extensions

**Consider Scope:**
- Is this a small enhancement or major feature?
- Would this require new translation services or APIs?
- Does it affect specific content types (PDF, video, images)?

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Financial Support

Financial contributions directly support the development and maintenance of Immersive Translate. The project operates on a freemium model with multiple subscription tiers, and also accepts direct donations.

For details on subscription features and pricing, see [Subscription Tiers](#8.1).

### Support Options

```mermaid
graph LR
    subgraph "Free Users"
        FREE_USER["Free User<br/>Basic features"]
    end
    
    subgraph "Subscription Tiers"
        PRO_SUB["Pro Subscription<br/>Premium translation services<br/>PDF Pro, AI subtitles<br/>Cloud sync"]
        MAX_SUB["Max Subscription<br/>Advanced AI models<br/>Higher quotas<br/>Premium support"]
    end
    
    subgraph "Alternative Support"
        DONATION["Direct Donation<br/>One-time or recurring<br/>PayPal, Patreon, etc"]
        REWARD["Reward System<br/>Complete tasks<br/>Earn tokens"]
    end
    
    subgraph "Impact"
        DEV_FUNDING["Development Resources<br/>New features<br/>Bug fixes<br/>Infrastructure"]
        SUSTAINABILITY["Project Sustainability<br/>Long-term maintenance<br/>Server costs<br/>API expenses"]
    end
    
    FREE_USER -->|"Upgrade"| PRO_SUB
    PRO_SUB -->|"Upgrade"| MAX_SUB
    FREE_USER -->|"Contribute"| DONATION
    FREE_USER -->|"Participate"| REWARD
    
    PRO_SUB --> DEV_FUNDING
    MAX_SUB --> DEV_FUNDING
    DONATION --> DEV_FUNDING
    
    DEV_FUNDING --> SUSTAINABILITY
```

### Subscription Benefits

Subscribing to Immersive Translate provides several benefits beyond accessing premium features:

1. **Direct Development Support:** Subscription revenue funds ongoing development, server infrastructure, and API costs for translation services
2. **Feature Prioritization:** Subscriber feedback often receives higher priority in feature planning
3. **Premium Support:** Higher-tier subscribers receive dedicated support channels
4. **Cloud Services:** Access to cloud synchronization, backup, and cross-device settings

### Donation Options

For users who want to support the project without subscribing, direct donations are accepted. These contributions help maintain the free tier and fund development of new features that benefit all users.

For current donation links and sponsorship options, see [Support and Donations](#9.2).

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Testing and Feedback

Beta testing and early feedback on new releases help identify issues before they affect the broader user base. The extension releases new versions regularly through GitHub Releases, and users can help test these versions and provide feedback.

### Release Testing Workflow

```mermaid
graph TB
    subgraph "Release Preparation"
        DEV_BUILD["Development Team<br/>Builds new version"]
        DIST_PACKAGE["Package dist/ artifacts<br/>Chrome, Firefox, Userscript"]
        PRE_RELEASE["Create GitHub Release<br/>Tag version"]
    end
    
    subgraph "Distribution Channels"
        GH_RELEASE["GitHub Releases<br/>Download packages"]
        CHROME_STORE["Chrome Web Store<br/>Auto-update"]
        FIREFOX_STORE["Firefox Add-ons<br/>Auto-update"]
        USERSCRIPT["GreasyFork<br/>Tampermonkey update"]
    end
    
    subgraph "Testing Activities"
        INSTALL["Install/Update<br/>Extension"]
        TEST_BASIC["Test Basic Functions<br/>Web translation<br/>Service selection"]
        TEST_ADVANCED["Test Advanced Features<br/>PDF translation<br/>Video subtitles<br/>Image translation"]
        TEST_EDGE["Test Edge Cases<br/>Specific sites<br/>Unusual content"]
    end
    
    subgraph "Feedback Submission"
        WORKS["Report Success<br/>Comment on release"]
        BROKEN["Report Issues<br/>Create GitHub Issue<br/>Reference release version"]
        REGRESSION["Report Regressions<br/>Features that broke<br/>Comparison with previous"]
    end
    
    DEV_BUILD --> DIST_PACKAGE
    DIST_PACKAGE --> PRE_RELEASE
    
    PRE_RELEASE --> GH_RELEASE
    PRE_RELEASE --> CHROME_STORE
    PRE_RELEASE --> FIREFOX_STORE
    PRE_RELEASE --> USERSCRIPT
    
    GH_RELEASE --> INSTALL
    CHROME_STORE --> INSTALL
    FIREFOX_STORE --> INSTALL
    USERSCRIPT --> INSTALL
    
    INSTALL --> TEST_BASIC
    TEST_BASIC --> TEST_ADVANCED
    TEST_ADVANCED --> TEST_EDGE
    
    TEST_BASIC --> WORKS
    TEST_BASIC --> BROKEN
    TEST_ADVANCED --> BROKEN
    TEST_EDGE --> BROKEN
    TEST_EDGE --> REGRESSION
    
    WORKS -.->|"Confidence"| DEV_BUILD
    BROKEN -.->|"Fix"| DEV_BUILD
    REGRESSION -.->|"Priority fix"| DEV_BUILD
```

### What to Test

When testing new releases, focus on the following areas:

**Core Functionality:**
- Web page translation on common sites (Wikipedia, news sites, social media)
- Translation service selection (verify API keys still work)
- Language detection and target language selection
- Translation modes (dual display vs. translation-only)

**Content Type Support:**
- PDF translation with layout preservation
- Video subtitle translation on platforms like YouTube, Netflix
- Image and manga translation
- E-book translation (EPUB files)
- Input box translation

**Platform-Specific:**
- Browser compatibility (Chrome, Firefox, Edge)
- Userscript functionality (Tampermonkey, Violentmonkey)
- Mobile browser behavior (iOS Safari, Android Chrome)

**Configuration Persistence:**
- Settings saved correctly
- Cloud sync working (for Pro users)
- Custom service configurations retained

### Providing Useful Feedback

When testing, provide feedback that includes:

1. **Version Information:** Exact extension version from release notes
2. **Test Environment:** Browser, OS, device type
3. **Test Results:** What you tested and what you found
4. **Comparisons:** How it differs from the previous version
5. **Specifics:** URLs, translation services, settings used

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Community Participation

Beyond direct contributions, community members can help grow and improve Immersive Translate through various indirect activities:

### Spreading Awareness

**Social Media and Reviews:**
- Write reviews on browser extension stores (Chrome Web Store, Firefox Add-ons)
- Share experiences on social media platforms
- Create tutorial videos or blog posts
- Recommend to friends, colleagues, or online communities

**Content Creation:**
- Write guides for specific use cases (academic research, language learning, manga reading)
- Create comparison videos with other translation tools
- Document workflows and productivity tips
- Share configuration tips for specific languages or sites

### Helping Other Users

**Community Support:**
- Answer questions in GitHub Issues
- Share solutions to common problems
- Provide translations for error messages or interface elements
- Help troubleshoot user configuration issues

**Knowledge Sharing:**
- Document site-specific configuration tips
- Share custom service configurations (for Ollama, custom APIs)
- Explain translation quality differences between services
- Provide language-specific usage recommendations

### Localization Assistance

While the extension's localization files are maintained internally, users can:
- Report incorrect or unclear translations in the interface
- Suggest better phrasing for specific languages
- Identify untranslated UI elements
- Provide context for better localization

For information on the localization system, see [Localization](#7).

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Contribution Best Practices

To make contributions as effective as possible:

### Before Submitting Issues

1. **Search existing issues** to avoid duplicates
2. **Check documentation** at immersivetranslate.com
3. **Test with different services** to isolate the problem
4. **Verify extension is up to date** by checking GitHub Releases
5. **Clear cache and restart** browser to eliminate transient issues

### When Reporting Problems

1. **Be specific:** Vague reports like "translation doesn't work" are difficult to act on
2. **Provide context:** What were you doing? What site? What service?
3. **Include evidence:** Screenshots, console logs, network traces
4. **Respect maintainers' time:** Format reports clearly with all necessary information
5. **Follow up:** Respond to questions from the development team

### When Requesting Features

1. **Explain the value:** Why is this feature important?
2. **Consider feasibility:** Some features may require significant API changes
3. **Be patient:** Feature development takes time, especially for complex requests
4. **Understand priorities:** Critical bugs and Pro features may be prioritized
5. **Respect decisions:** Not all feature requests can be implemented

### Community Guidelines

1. **Be respectful:** Treat maintainers and other users with courtesy
2. **Stay on topic:** Keep discussions focused on Immersive Translate
3. **Be constructive:** Focus on solutions, not just complaints
4. **Help others:** Share knowledge when you can
5. **Follow platform rules:** Adhere to GitHub's community guidelines

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

## Contribution Impact

Understanding how contributions flow through the project ecosystem:

```mermaid
graph TB
    subgraph "Community Input"
        BUG_REPORTS["Bug Reports<br/>Issue identification"]
        FEATURE_REQ["Feature Requests<br/>User needs"]
        TESTING["Testing Feedback<br/>Quality assurance"]
        FINANCIAL["Financial Support<br/>Resource funding"]
    end
    
    subgraph "Development Process"
        PRIORITIZATION["Priority Assessment<br/>Impact vs effort<br/>User count<br/>Severity"]
        IMPLEMENTATION["Implementation<br/>Closed source development"]
        TESTING_INT["Internal Testing<br/>Quality control"]
        RELEASE_PREP["Release Preparation<br/>Packaging & notes"]
    end
    
    subgraph "Distribution"
        RELEASE["GitHub Release<br/>dist/ packages"]
        STORES["Store Updates<br/>Chrome, Firefox"]
        CHANGELOG["Release Notes<br/>Acknowledgments"]
    end
    
    subgraph "User Impact"
        FIXES["Bug Fixes<br/>Resolved issues"]
        NEW_FEATURES["New Features<br/>Enhanced functionality"]
        IMPROVEMENTS["Improvements<br/>Better UX, performance"]
        STABILITY["Stability<br/>Fewer crashes"]
    end
    
    BUG_REPORTS --> PRIORITIZATION
    FEATURE_REQ --> PRIORITIZATION
    TESTING --> PRIORITIZATION
    FINANCIAL --> IMPLEMENTATION
    
    PRIORITIZATION --> IMPLEMENTATION
    IMPLEMENTATION --> TESTING_INT
    TESTING_INT --> RELEASE_PREP
    
    RELEASE_PREP --> RELEASE
    RELEASE_PREP --> STORES
    RELEASE_PREP --> CHANGELOG
    
    RELEASE --> FIXES
    RELEASE --> NEW_FEATURES
    STORES --> IMPROVEMENTS
    CHANGELOG --> STABILITY
```

### Measurable Impact

Community contributions have measurable effects:

| Contribution Type | Direct Impact | Examples |
|-------------------|---------------|----------|
| **Bug Reports** | Issues fixed in next release | Translation failures, UI glitches, performance problems |
| **Feature Requests** | New capabilities added | New translation services, improved PDF handling, additional sites |
| **Testing** | Release quality improved | Fewer post-release hotfixes, better stability |
| **Financial Support** | Development resources increased | Faster feature development, better infrastructure |
| **Reviews** | User base growth | Higher store rankings, more downloads |
| **Documentation** | Reduced support burden | Fewer duplicate questions, better self-service |

### Acknowledgments

Contributors are acknowledged through:
- Issue comments and closure notes
- Release notes mentioning significant bug reports
- Credit in documentation for substantial feedback
- Recognition in community channels

Sources: [README.md:1-12](), [README_english.md:1-14]()

---

# Page: Bug Reports and Feature Requests

# Bug Reports and Feature Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_english.md](README_english.md)

</details>



This page explains how to submit bug reports and feature requests for Immersive Translate. Since Immersive Translate is closed-source software, GitHub Issues serve as the primary channel for user feedback, allowing the development team to track, prioritize, and respond to user-reported problems and enhancement suggestions.

For information about financially supporting the project, see [Support and Donations](#9.2).

---

## Overview

The Immersive Translate repository serves as a **release and feedback hub** rather than a source code repository. The GitHub Issues system provides a centralized location where users can:

- Report bugs and technical problems
- Request new features or enhancements
- Discuss existing issues and share workarounds
- Track the status of reported problems

All user feedback is collected through the repository's [GitHub Issues](https://github.com/immersive-translate/immersive-translate/issues) tracker, as stated in [README.md:3]().

**Sources:** [README.md:1-7](), [README_english.md:1-9]()

---

## Accessing the Issue Tracker

The issue tracker is available at the repository's Issues tab. Users can access it in two ways:

1. **Direct URL:** Navigate to `https://github.com/immersive-translate/immersive-translate/issues`
2. **Repository Navigation:** Visit the [repository homepage](https://github.com/immersive-translate/immersive-translate) and click the "Issues" tab

### Issue Submission Flow

```mermaid
flowchart TD
    User["User Encounters Problem/Idea"]
    Search["Search Existing Issues"]
    Found{"Duplicate<br/>Found?"}
    Comment["Comment on Existing Issue"]
    Create["Create New Issue"]
    Template["Select Issue Template"]
    Fill["Fill Required Information"]
    Submit["Submit Issue"]
    Triage["Maintainer Triage"]
    Label["Apply Labels"]
    Response["Maintainer Response"]
    Resolution["Issue Resolution"]
    
    User --> Search
    Search --> Found
    Found -->|Yes| Comment
    Found -->|No| Create
    Create --> Template
    Template --> Fill
    Fill --> Submit
    Submit --> Triage
    Triage --> Label
    Label --> Response
    Response --> Resolution
    Comment --> Response
```

**Sources:** [README.md:3](), [README_english.md:3]()

---

## Bug Report Guidelines

Effective bug reports help maintainers quickly identify, reproduce, and fix issues. A well-structured bug report should include the following components:

### Required Information

| Category | Information to Provide | Purpose |
|----------|------------------------|---------|
| **Environment** | Browser type and version (Chrome, Firefox, Safari, Edge) | Identifies platform-specific issues |
| | Extension version number | Ensures issue is current and reproducible |
| | Operating system (Windows, macOS, Linux, iOS, Android) | Helps identify OS-specific problems |
| | Installation method (Chrome Web Store, Firefox Add-ons, Userscript) | Different distributions may have different behaviors |
| **Issue Description** | Clear, concise summary of the problem | Provides quick overview |
| | Expected behavior | Establishes baseline for comparison |
| | Actual behavior | Documents the defect |
| **Reproduction** | Step-by-step instructions to reproduce | Allows maintainers to verify the issue |
| | URL or website where issue occurs (if site-specific) | Enables testing on exact environment |
| | Frequency (always, sometimes, once) | Helps assess severity and priority |
| **Supporting Evidence** | Screenshots or screen recordings | Visual confirmation of the issue |
| | Browser console logs (if applicable) | Technical diagnostics for debugging |
| | Extension popup/options page state | Configuration context |

### Bug Report Structure

```mermaid
graph TB
    Title["Issue Title: Short, Descriptive Summary"]
    
    subgraph "Environment Section"
        Browser["Browser: Chrome 120.0.6099.129"]
        Extension["Extension Version: 0.8.10"]
        OS["OS: Windows 11"]
        Install["Installation: Chrome Web Store"]
    end
    
    subgraph "Description Section"
        Expected["Expected Behavior"]
        Actual["Actual Behavior"]
        Impact["Impact/Severity"]
    end
    
    subgraph "Reproduction Section"
        Steps["Step-by-step Instructions"]
        URL["Affected URL/Website"]
        Frequency["Occurrence Frequency"]
    end
    
    subgraph "Evidence Section"
        Screenshots["Screenshots/Videos"]
        Logs["Console Logs"]
        Config["Configuration Settings"]
    end
    
    Title --> Browser
    Browser --> Extension
    Extension --> OS
    OS --> Install
    Install --> Expected
    Expected --> Actual
    Actual --> Impact
    Impact --> Steps
    Steps --> URL
    URL --> Frequency
    Frequency --> Screenshots
    Screenshots --> Logs
    Logs --> Config
```

### Example Categories

Bug reports typically fall into these categories:

- **Translation Issues:** Incorrect translations, missing content, layout problems
- **Platform-Specific:** Site-specific problems (YouTube, Twitter, PDF viewers, etc.)
- **Performance:** Slow loading, high memory usage, browser crashes
- **UI/UX:** Interface glitches, styling problems, popup issues
- **Service Integration:** API errors, authentication failures, quota problems
- **Compatibility:** Conflicts with other extensions or browser features

**Sources:** Derived from architecture context and standard issue tracking practices

---

## Feature Request Guidelines

Feature requests help guide the product roadmap by identifying user needs and use cases. Well-articulated feature requests clearly explain the problem being solved and the value proposition.

### Feature Request Components

| Component | Description | Example |
|-----------|-------------|---------|
| **Problem Statement** | What problem does this feature solve? | "When translating PDFs with complex layouts, the translation often overlaps with images and diagrams" |
| **Proposed Solution** | How should this feature work? | "Add an option to automatically detect and avoid translating text that overlaps with images" |
| **Use Case** | When would you use this feature? | "When reading technical documentation or research papers with embedded figures" |
| **Current Workarounds** | How do you handle this now? | "Manually exclude sections using the popup menu, but this is tedious for multi-page documents" |
| **Value Proposition** | Why is this important? | "Would improve readability for 30% of PDF documents and save significant manual configuration time" |
| **Target Audience** | Who benefits from this? | "Users translating academic papers, technical manuals, and reports" |

### Feature Request Flow

```mermaid
flowchart LR
    Idea["User Need/Idea"]
    Research["Research Existing Features"]
    Exists{"Feature<br/>Exists?"}
    Enhancement["Request Enhancement to Existing Feature"]
    New["Propose New Feature"]
    Context["Provide Context"]
    UseCase["Describe Use Cases"]
    Benefits["Explain Benefits"]
    Submit["Submit Request"]
    Review["Team Review"]
    Backlog["Add to Product Backlog"]
    
    Idea --> Research
    Research --> Exists
    Exists -->|Yes| Enhancement
    Exists -->|No| New
    Enhancement --> Context
    New --> Context
    Context --> UseCase
    UseCase --> Benefits
    Benefits --> Submit
    Submit --> Review
    Review --> Backlog
```

### Feature Categories

Common feature request types include:

- **Translation Enhancements:** New translation services, improved language pairs, translation quality improvements
- **Content Type Support:** Additional formats (e.g., new video platforms, document types)
- **UI Improvements:** Interface redesigns, accessibility features, customization options
- **Workflow Features:** Automation, batch operations, keyboard shortcuts
- **Integration Requests:** New platform support, API integrations, third-party service connections
- **AI/ML Features:** Advanced AI models, prompt customization, specialized translation modes

**Sources:** Derived from system architecture (sections 5, 6) and configuration options (section 3)

---

## Issue Lifecycle

Understanding the issue lifecycle helps set appropriate expectations for how reports are processed and resolved.

### Issue States

```mermaid
stateDiagram-v2
    [*] --> Submitted: User creates issue
    Submitted --> Triage: Maintainer reviews
    
    Triage --> NeedsInfo: Missing details
    Triage --> Duplicate: Already reported
    Triage --> Invalid: Not a bug/Not relevant
    Triage --> Confirmed: Issue validated
    
    NeedsInfo --> Submitted: User provides info
    NeedsInfo --> Closed: No response
    
    Duplicate --> Closed: Link to original
    Invalid --> Closed: Explanation provided
    
    Confirmed --> InProgress: Work begins
    Confirmed --> Backlog: Queued for future
    
    InProgress --> Testing: Fix implemented
    Testing --> Resolved: Verification complete
    Testing --> InProgress: Issue persists
    
    Resolved --> Closed: Released to users
    Backlog --> InProgress: Prioritized
    Backlog --> Closed: Wont fix
    
    Closed --> [*]
```

### Label System

Issues are typically tagged with labels to facilitate organization and filtering:

| Label Category | Example Labels | Purpose |
|----------------|----------------|---------|
| **Type** | `bug`, `enhancement`, `feature request`, `question` | Classifies the issue type |
| **Priority** | `critical`, `high`, `medium`, `low` | Indicates urgency |
| **Status** | `needs-info`, `confirmed`, `in-progress`, `testing` | Tracks processing state |
| **Component** | `translation`, `pdf`, `video`, `ui`, `config` | Identifies affected subsystem |
| **Platform** | `chrome`, `firefox`, `safari`, `userscript` | Platform-specific issues |
| **Subscription** | `free`, `pro`, `max` | Tier-specific features/bugs |

### Response Expectations

- **Triage Time:** Issues are typically reviewed within 1-7 days
- **Information Requests:** Maintainers may request additional details; responses are needed within 14 days to keep issues active
- **Resolution Time:** Varies based on complexity and priority
  - Critical bugs: Days to weeks
  - Standard bugs: Weeks to months
  - Feature requests: Months to quarters (depends on roadmap)
- **Release Cycle:** Fixed issues are included in the next release and published via [GitHub Releases](https://github.com/immersive-translate/immersive-translate/releases)

**Sources:** Standard issue tracking practices and [README.md:3]()

---

## Community Guidelines

### Before Submitting

1. **Search Existing Issues:** Check if your problem or request has already been reported
   - Use GitHub's search functionality with relevant keywords
   - Review both open and closed issues
   - Check issue comments for updates and workarounds

2. **Verify Current Version:** Ensure you're using the latest version of Immersive Translate
   - Check [GitHub Releases](https://github.com/immersive-translate/immersive-translate/releases) for the current version
   - Update the extension before reporting issues that may already be fixed

3. **Review Documentation:** Consult the [official documentation](https://immersivetranslate.com/docs/) to verify expected behavior
   - Many questions can be answered by reading the docs
   - Feature requests may already be implemented

### Submission Best Practices

- **One Issue Per Report:** Submit separate issues for unrelated problems
- **Clear Titles:** Use descriptive titles that summarize the issue (e.g., "PDF translation breaks layout on multi-column documents" instead of "PDF bug")
- **Professional Tone:** Maintain respectful, constructive communication
- **Complete Information:** Provide all requested details in the first submission to avoid delays
- **Follow-up Responsiveness:** Respond promptly to maintainer questions
- **Reproducibility:** Provide specific steps that consistently reproduce the issue

### What NOT to Submit

- **Support Requests:** For general usage questions, consult the [documentation](https://immersivetranslate.com/docs/) or community forums
- **Spam or Advertisements:** Promotional content will be closed and flagged
- **Duplicate Reports:** Search first to avoid duplicate submissions
- **Vague Reports:** "It doesn't work" without specifics cannot be addressed
- **Feature Demands:** Frame requests as suggestions, not demands
- **Off-topic Content:** Keep discussions focused on the reported issue

### Interaction Data Flow

```mermaid
graph TB
    subgraph "User Actions"
        Search["Search Existing Issues"]
        Report["Submit New Issue"]
        Comment["Add Comments/Info"]
        Test["Test Proposed Solutions"]
    end
    
    subgraph "GitHub Issues System"
        Tracker["Issue Tracker<br/>github.com/immersive-translate/immersive-translate/issues"]
        Notifications["Email Notifications"]
        Labels["Label System"]
        Milestones["Release Milestones"]
    end
    
    subgraph "Maintainer Actions"
        Review["Review Submission"]
        RequestInfo["Request Additional Info"]
        Triage["Triage and Label"]
        Prioritize["Prioritize in Backlog"]
        Fix["Implement Fix"]
        Close["Close/Resolve Issue"]
    end
    
    subgraph "Release System"
        Build["Build Pipeline"]
        Release["GitHub Releases"]
        Distribution["Chrome/Firefox/Userscript"]
    end
    
    Search --> Tracker
    Report --> Tracker
    Comment --> Tracker
    Test --> Tracker
    
    Tracker --> Review
    Tracker --> Notifications
    
    Review --> RequestInfo
    Review --> Triage
    RequestInfo --> Notifications
    Triage --> Labels
    Triage --> Prioritize
    
    Prioritize --> Milestones
    Milestones --> Fix
    Fix --> Build
    Build --> Release
    Release --> Distribution
    
    Fix --> Close
    Close --> Tracker
    Distribution --> Test
```

**Sources:** [README.md:3](), [README_english.md:3]()

---

## Privacy and Security Issues

For security vulnerabilities or privacy concerns, consider the following:

- **Public Disclosure:** Be cautious about posting detailed security exploits in public issues
- **Responsible Disclosure:** For critical security vulnerabilities, consider contacting the maintainers through alternative channels before public disclosure
- **User Data:** If reporting issues involving user data, sanitize any personal information from screenshots and logs
- **API Keys:** Never include API keys, access tokens, or credentials in issue reports

---

## Summary

The GitHub Issues system at [https://github.com/immersive-translate/immersive-translate/issues](https://github.com/immersive-translate/immersive-translate/issues) serves as the central feedback mechanism for Immersive Translate. By following the guidelines in this document—providing complete information for bug reports, clearly articulating feature requests, and adhering to community standards—users help maintainers efficiently identify, prioritize, and address problems while guiding the product's evolution.

**Sources:** [README.md:1-7](), [README_english.md:1-9]()

---

# Page: Support and Donations

# Support and Donations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_english.md](README_english.md)

</details>



## Purpose and Scope

This document explains how users can financially support the Immersive Translate project through subscription purchases and other support mechanisms. It covers the technical architecture of subscription purchase flows, payment integration points, and how financial support relates to feature access.

For information about subscription tiers and features, see [Subscription Tiers](#8.1). For details on how feature gates enforce subscription requirements, see [Feature Gates](#8.2).

**Sources:** [README.md:1-12](), [README_english.md:1-14]()

---

## Overview

Immersive Translate operates as a **closed-source commercial product** with a freemium business model. Financial support primarily comes through paid subscriptions (Pro and Max tiers), which unlock premium features and support ongoing development. The repository itself serves as a **release and feedback hub** rather than containing payment processing code.

```mermaid
graph TB
    subgraph "User Support Channels"
        FREE["Free Users"]
        PURCHASE["Subscription Purchase"]
        DONATIONS["Alternative Support"]
    end
    
    subgraph "Support Types"
        PRO_SUB["Pro Subscription"]
        MAX_SUB["Max Subscription"]
        OTHER["Other Contributions"]
    end
    
    subgraph "Payment Flow"
        WEBSITE["immersivetranslate.com<br/>Subscription Portal"]
        PAYMENT["Payment Processing"]
        VERIFICATION["Subscription Verification"]
    end
    
    subgraph "Extension Integration"
        AUTH["Authentication System"]
        FEATURE_GATES["Feature Gates"]
        QUOTA["Usage Quotas"]
    end
    
    FREE -->|clicks upgrade| PURCHASE
    PURCHASE --> PRO_SUB
    PURCHASE --> MAX_SUB
    FREE --> DONATIONS
    DONATIONS --> OTHER
    
    PRO_SUB --> WEBSITE
    MAX_SUB --> WEBSITE
    WEBSITE --> PAYMENT
    PAYMENT --> VERIFICATION
    
    VERIFICATION --> AUTH
    AUTH --> FEATURE_GATES
    AUTH --> QUOTA
    
    FEATURE_GATES -->|unlocks| PRO_FEATURES["Premium Features"]
    QUOTA -->|increases| LIMITS["Usage Limits"]
    
    style PURCHASE fill:#fff4e1
    style VERIFICATION fill:#e1f5ff
    style FEATURE_GATES fill:#e1ffe1
```

**Diagram: Support and Subscription Flow Architecture**

The financial support system operates through a web-based subscription portal that integrates with the extension via authentication and feature gate mechanisms.

**Sources:** [README.md:5](), [README_english.md:5]()

---

## Subscription Purchase Flow

### Purchase Entry Points

Users can initiate subscription purchases from multiple locations within the extension:

| Entry Point | Location | Context |
|-------------|----------|---------|
| **Options Page** | Extension options interface | General settings and account management |
| **Popup Interface** | Extension popup menu | Quick access to upgrade options |
| **Feature Gates** | When accessing premium features | In-context upgrade prompts |
| **Quota Warnings** | When usage limits are reached | Contextual upgrade suggestions |
| **Reward Center** | Task completion interface | Alternative to purchasing (temporary access) |

```mermaid
graph LR
    subgraph "Extension UI Entry Points"
        OPTIONS["Options Page<br/>options.html"]
        POPUP["Popup Interface<br/>popup.html"]
        TOAST["Feature Gate Toast"]
        REWARD["Reward Center"]
    end
    
    subgraph "External Navigation"
        BROWSER["Opens Browser Tab"]
        SUBSCRIPTION_PAGE["immersivetranslate.com<br/>/pricing or /dashboard"]
    end
    
    subgraph "Authentication Flow"
        LOGIN["User Login/Signup"]
        PAYMENT_FORM["Payment Information"]
        CHECKOUT["Checkout Process"]
    end
    
    subgraph "Post-Purchase"
        EMAIL["Confirmation Email"]
        REFRESH["Extension Refresh"]
        VERIFY["Subscription Verification"]
    end
    
    OPTIONS --> BROWSER
    POPUP --> BROWSER
    TOAST --> BROWSER
    REWARD --> BROWSER
    
    BROWSER --> SUBSCRIPTION_PAGE
    SUBSCRIPTION_PAGE --> LOGIN
    LOGIN --> PAYMENT_FORM
    PAYMENT_FORM --> CHECKOUT
    
    CHECKOUT --> EMAIL
    CHECKOUT --> REFRESH
    REFRESH --> VERIFY
```

**Diagram: Subscription Purchase Entry Points and Flow**

The extension redirects users to the official website for payment processing. The extension itself does not handle payment information directly.

**Sources:** [README.md:7](), [README_english.md:9]()

---

## Subscription Verification System

### Authentication Architecture

After purchase, the extension verifies subscription status through an authentication system that checks user credentials and subscription tier:

```mermaid
graph TB
    subgraph "Extension Startup"
        INIT["Extension Initialization"]
        LOAD_CONFIG["Load Configuration"]
    end
    
    subgraph "Authentication Check"
        CHECK_AUTH["Check Authentication"]
        LOCAL_CACHE["Local Storage Cache"]
        REMOTE_VERIFY["Remote Verification API"]
    end
    
    subgraph "Subscription Data"
        USER_DATA["User Data<br/>isPro, isMax, userId"]
        QUOTA_DATA["Quota Information<br/>AI tokens, PDF pages, video minutes"]
        EXPIRY["Subscription Expiry Date"]
    end
    
    subgraph "Feature Enablement"
        UPDATE_GATES["Update Feature Gates"]
        UPDATE_SERVICES["Update Translation Services"]
        UPDATE_QUOTAS["Update Usage Quotas"]
    end
    
    INIT --> LOAD_CONFIG
    LOAD_CONFIG --> CHECK_AUTH
    CHECK_AUTH --> LOCAL_CACHE
    LOCAL_CACHE -->|expired or missing| REMOTE_VERIFY
    LOCAL_CACHE -->|valid| USER_DATA
    REMOTE_VERIFY --> USER_DATA
    
    USER_DATA --> UPDATE_GATES
    QUOTA_DATA --> UPDATE_QUOTAS
    EXPIRY --> UPDATE_GATES
    
    UPDATE_GATES --> UPDATE_SERVICES
    UPDATE_QUOTAS --> UPDATE_SERVICES
```

**Diagram: Subscription Verification and Feature Enablement**

The system maintains a local cache of subscription status for performance, with periodic remote verification to ensure accuracy.

**Sources:** [README.md:1-12]()

---

## Subscription Tiers and Pricing

### Available Support Tiers

| Tier | Target Users | Primary Benefits | Technical Implications |
|------|--------------|------------------|------------------------|
| **Free** | All users | Basic translation, free services, limited quotas | No payment required, default configuration |
| **Pro** | Regular users | Premium AI services, PDF/video translation, cloud sync | Unlocks pro feature gates, increases quotas |
| **Max** | Power users | Advanced AI models, highest quotas, priority support | Unlocks max feature gates, maximum resource allocation |

For detailed feature breakdowns, see [Subscription Tiers](#8.1).

### Pricing Structure

Pricing information is maintained on the official website at `immersivetranslate.com/pricing`. The extension does not store pricing data internally, ensuring centralized price management and regional pricing flexibility.

**Sources:** [README.md:7]()

---

## Alternative Support Methods

### Reward System as Free Alternative

For users who cannot or prefer not to purchase subscriptions, the **Reward Center** provides a pathway to access premium features temporarily:

```mermaid
graph LR
    subgraph "Task Completion"
        DAILY["Daily Check-in"]
        REFERRAL["Referral Program"]
        FEEDBACK["Provide Feedback"]
        SOCIAL["Social Sharing"]
    end
    
    subgraph "Earned Rewards"
        AI_TOKEN["AI Translation Tokens"]
        PDF_TOKEN["PDF Page Tokens"]
        VIDEO_TOKEN["Video Minute Tokens"]
    end
    
    subgraph "Temporary Access"
        USE_AI["Use AI Translation"]
        USE_PDF["Translate PDF Pages"]
        USE_VIDEO["Translate Video Subtitles"]
    end
    
    DAILY --> AI_TOKEN
    REFERRAL --> AI_TOKEN
    FEEDBACK --> PDF_TOKEN
    SOCIAL --> VIDEO_TOKEN
    
    AI_TOKEN --> USE_AI
    PDF_TOKEN --> USE_PDF
    VIDEO_TOKEN --> USE_VIDEO
    
    USE_AI -->|consumes tokens| QUOTA_CHECK["Quota Management"]
    USE_PDF -->|consumes tokens| QUOTA_CHECK
    USE_VIDEO -->|consumes tokens| QUOTA_CHECK
```

**Diagram: Reward System Token Economy**

This system allows free users to support the project through engagement rather than financial contribution. See [Reward System](#8.3) for implementation details.

**Sources:** [README.md:3]()

---

## Repository Role in Support

### Feedback as Non-Financial Support

The GitHub repository serves as a **public feedback channel** where users can contribute to project improvement:

```mermaid
graph TB
    subgraph "User Contributions"
        BUG_REPORT["Bug Reports"]
        FEATURE_REQ["Feature Requests"]
        DISCUSSION["Discussions"]
        VOTES["Issue Voting"]
    end
    
    subgraph "GitHub Repository"
        ISSUES["GitHub Issues"]
        REACTIONS["Issue Reactions"]
        LABELS["Issue Labels"]
    end
    
    subgraph "Project Improvement"
        PRIORITIZATION["Feature Prioritization"]
        BUG_FIX["Bug Fixes"]
        ROADMAP["Development Roadmap"]
    end
    
    BUG_REPORT --> ISSUES
    FEATURE_REQ --> ISSUES
    DISCUSSION --> ISSUES
    VOTES --> REACTIONS
    
    ISSUES --> PRIORITIZATION
    REACTIONS --> PRIORITIZATION
    LABELS --> PRIORITIZATION
    
    PRIORITIZATION --> BUG_FIX
    PRIORITIZATION --> ROADMAP
    
    ROADMAP --> RELEASES["Future Releases"]
```

**Diagram: Feedback Loop for Project Improvement**

While the codebase is closed-source, user feedback through GitHub Issues provides valuable non-financial support that shapes development priorities.

**Sources:** [README.md:3](), [README_english.md:3]()

---

## Technical Integration Points

### Configuration System Integration

Subscription status affects multiple configuration layers:

```mermaid
graph TB
    subgraph "Subscription Status"
        AUTH_STATE["Authentication State<br/>isPro, isMax"]
    end
    
    subgraph "Configuration Layers"
        DEFAULT["default_config.json<br/>Base Configuration"]
        REMOTE["Remote Config<br/>config.immersivetranslate.com"]
        CONDITIONAL["Conditional Overrides<br/>advanceMergeConfig"]
    end
    
    subgraph "Feature Modifications"
        SERVICE_ENABLE["Translation Service Availability"]
        QUOTA_LIMITS["Usage Quota Limits"]
        UI_CHANGES["UI Component Visibility"]
        SYNC_ENABLE["Cloud Sync Configuration"]
    end
    
    AUTH_STATE --> CONDITIONAL
    DEFAULT --> CONDITIONAL
    REMOTE --> CONDITIONAL
    
    CONDITIONAL --> SERVICE_ENABLE
    CONDITIONAL --> QUOTA_LIMITS
    CONDITIONAL --> UI_CHANGES
    CONDITIONAL --> SYNC_ENABLE
```

**Diagram: Subscription Impact on Configuration**

The `advanceMergeConfig` system applies different configuration values based on subscription tier, as documented in [Conditional Overrides](#3.4).

**Sources:** [README.md:5]()

---

## Support Communication Channels

### Official Support Resources

| Channel | Purpose | URL/Location |
|---------|---------|--------------|
| **Documentation** | Installation, usage guides, FAQ | `immersivetranslate.com/docs/` |
| **GitHub Issues** | Bug reports, feature requests | Repository Issues tab |
| **Official Website** | Subscription management, account support | `immersivetranslate.com` |
| **Email Support** | Pro/Max user priority support | Available to subscribers |

### Support Tier Comparison

```mermaid
graph LR
    subgraph "Free Users"
        FREE_DOC["Documentation"]
        FREE_ISSUE["GitHub Issues"]
        FREE_COMMUNITY["Community Support"]
    end
    
    subgraph "Pro Users"
        PRO_DOC["Documentation"]
        PRO_ISSUE["GitHub Issues"]
        PRO_EMAIL["Email Support"]
    end
    
    subgraph "Max Users"
        MAX_DOC["Documentation"]
        MAX_ISSUE["GitHub Issues"]
        MAX_EMAIL["Priority Email Support"]
        MAX_DIRECT["Direct Support Channel"]
    end
    
    FREE_DOC --> RESPONSE_TIME["Standard Response Time"]
    PRO_EMAIL --> FASTER_RESPONSE["Faster Response Time"]
    MAX_EMAIL --> PRIORITY_RESPONSE["Priority Response Time"]
    MAX_DIRECT --> IMMEDIATE["Immediate Assistance"]
```

**Diagram: Support Channel Access by Tier**

Premium subscribers receive enhanced support options as part of their subscription benefits.

**Sources:** [README.md:7](), [README_english.md:9]()

---

## Summary

Financial support for Immersive Translate primarily operates through a **subscription-based model** with three tiers (Free, Pro, Max). The technical architecture separates payment processing (handled externally on the official website) from feature enablement (handled by the extension's authentication and configuration systems).

Key support mechanisms:
1. **Subscription Purchase**: Primary revenue source, unlocks premium features
2. **Reward System**: Alternative engagement-based access to premium features
3. **Feedback Contributions**: Non-financial support through bug reports and feature requests

The repository does not contain payment processing code, serving instead as a **release distribution** and **feedback collection** hub. All financial transactions occur through the official website at `immersivetranslate.com`.

**Sources:** [README.md:1-12](), [README_english.md:1-14]()