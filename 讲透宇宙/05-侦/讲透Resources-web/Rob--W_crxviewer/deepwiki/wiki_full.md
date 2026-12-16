# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [external/builder.js](external/builder.js)
- [package.json](package.json)
- [src/crxviewer.js](src/crxviewer.js)

</details>



This document provides a comprehensive overview of the CRX Viewer system, a cross-browser extension that enables users to view and analyze the source code of browser extensions [README.md:1-3](). The system supports extensions from multiple marketplaces including the Chrome Web Store, Firefox Add-ons, Opera Add-ons, and Microsoft Edge Add-ons [README.md:18-24]().

This overview covers the high-level architecture, core components, and integration mechanisms. For details on getting started, cloning, installing dependencies, and building, see [Getting Started](#1.1). For information regarding document icons and store listing assets, see [Assets and Store Listings](#1.2). For deep dives into specific subsystems, see [Core Application Architecture](#2), [Browser Extension System](#3), [File Processing Pipeline](#4), and [Build and Development System](#5).

Sources: [README.md:1-59]()

## System Purpose and Scope

CRX Viewer transforms binary extension packages (CRX, XPI files) into an accessible, searchable interface that allows developers and users to examine extension source code, manifest files, and assets. The system operates as a browser extension that can process extensions from URLs or direct file uploads, providing syntax highlighting, file search capabilities, and content analysis tools [README.md:12-48]().

Sources: [README.md:12-48]()

## High-Level System Architecture

The CRX Viewer system consists of several interconnected components that handle URL parsing, file processing, content rendering, and browser integration:

Diagram: High-Level System Architecture
```mermaid
graph TB
    subgraph "Browser Integration Layer"
        BG["background.js"]
        Popup["popup.js"]
        ContextMenu["bg-contextmenu.js"]
        Options["options.js"]
    end
    
    subgraph "Core Application"
        Viewer["crxviewer.js"]
        URLHandler["cws_pattern.js"]
        UI["crxviewer.html"]
    end
    
    subgraph "File Processing Engine"
        CRXParser["crx-to-zip.js"]
        ZipProcessor["zip.js"]
        Beautifier["beautify.js"]
        SearchEngine["search-worker.js"]
    end
    
    subgraph "Platform Targets"
        ChromeManifest["manifest.json"]
        FirefoxManifest["manifest_firefox.json"]
        OperaManifest["manifest_opera.json"]
    end
    
    BG --> Viewer
    Popup --> URLHandler
    ContextMenu --> URLHandler
    Options --> BG
    
    Viewer --> CRXParser
    Viewer --> ZipProcessor
    Viewer --> Beautifier
    Viewer --> SearchEngine
    
    URLHandler --> Viewer
    UI --> Viewer
    
    BG --> ChromeManifest
    BG --> FirefoxManifest  
    BG --> OperaManifest
```

Sources: [src/crxviewer.js:1-190](), [README.md:1-59]()

## Multi-Browser Extension Architecture

CRX Viewer maintains a unified codebase while supporting different browser platforms through conditional compilation and platform-specific manifest files managed by build scripts [external/builder.js:38-187]().

Diagram: Multi-Browser Architecture
```mermaid
graph LR
    subgraph "Shared Core Logic"
        CoreViewer["crxviewer.js"]
        URLPatterns["cws_pattern.js"]
        CommonLibs["zip.js beautify.js"]
    end
    
    subgraph "Chrome/Edge Platform"
        ChromeManifest["manifest.json"]
        ServiceWorker["service_worker.js"]
    end
    
    subgraph "Firefox Platform"  
        FirefoxManifest["manifest_firefox.json"]
        BackgroundScript["background.js"]
    end
    
    subgraph "Opera Platform"
        OperaManifest["manifest_opera.json"]
        OperaWorker["service_worker.js"]
    end
    
    CoreViewer --> ChromeManifest
    CoreViewer --> FirefoxManifest
    CoreViewer --> OperaManifest
    
    URLPatterns --> ChromeManifest
    URLPatterns --> FirefoxManifest
    URLPatterns --> OperaManifest
    
    ServiceWorker --> ChromeManifest
    BackgroundScript --> FirefoxManifest
    OperaWorker --> OperaManifest
```

Sources: [src/crxviewer.js:29-189](), [external/builder.js:38-187]()

## Core Data Processing Pipeline

The system processes extension files through a structured pipeline that handles multiple input sources, uncompressing archives via `zip.js` [src/crxviewer.js:30-31]() and managing files through `handleZipEntries` [src/crxviewer.js:47-126]().

Diagram: Data Processing Pipeline
```mermaid
flowchart TD
    Input["UserInput"] --> InputType{InputType}
    
    InputType -->|StoreURL| URLParse["cws_pattern.js"]
    InputType -->|FileUpload| FileInput["HTMLFileInput"]
    InputType -->|BlobURL| BlobInput["URL.createObjectURL"]
    
    URLParse --> Download["NetworkDownload"]
    FileInput --> Process["FileProcessing"]
    BlobInput --> Process
    Download --> Process
    
    Process --> FormatCheck{FileFormat}
    FormatCheck -->|CRXFile| CRXConvert["crx-to-zip.js"]
    FormatCheck -->|ZIPXPI| DirectZip["zip.js"]
    
    CRXConvert --> Extract["ArchiveExtraction"]
    DirectZip --> Extract
    
    Extract --> FileList["crxviewer.js"]
    Extract --> SearchIndex["search-worker.js"]
    
    FileList --> Display["crxviewer.html"]
    SearchIndex --> Display
    
    Display --> FileSelect["FileSelection"]
    FileSelect --> ViewFile["viewFileInfo()"]
    
    ViewFile --> ContentType{ContentType}
    ContentType -->|TextCode| TextRender["TextRendering"]
    ContentType -->|Image| ImageRender["ImageDisplay"]
    ContentType -->|Archive| NestedZip["NestedArchive"]
    
    TextRender --> Beautify["beautify.js"]
    TextRender --> Highlight["Prism"]
```

Sources: [src/crxviewer.js:30-189]()

## Browser Extension Integration Points

CRX Viewer integrates with browser functionality through multiple APIs and user interface elements as detailed across the browser manifests and background runtimes [README.md:15-35]().

| Integration Point | Chrome/Edge | Firefox | Opera | Implementation Details |
|-------------------|-------------|---------|-------|------------------------|
| Extension Button | `action` API | `page_action` API | `action` API | Toolbar interaction [README.md:17-25]() |
| Context Menus | `contextMenus` API | `contextMenus` API | `contextMenus` API | Link right-click source viewing [README.md:50-52]() |
| URL Matching | `declarativeContent` | `page_action.show_matches` | `declarativeContent` | Store detection [README.md:18-24]() |
| File Downloads | `downloads` API | `downloads` API | `downloads` API | Download as ZIP/CRX [README.md:28-36]() |
| Settings Storage | `storage.sync` | `storage.sync` | `storage.sync` | Preferences management [README.md:50-52]() |

Sources: [README.md:15-52]()

## Extension Store URL Support

The system recognizes and processes URLs from multiple extension marketplaces through pattern matching and utility functions defined in the URL parsing subsystem [README.md:18-24]().

Diagram: Store URL Routing
```mermaid
graph TB
    URLInput["ExtensionStoreURL"] --> PatternMatch["cws_pattern.js"]
    
    PatternMatch --> CWS{ChromeWebStore}
    PatternMatch --> MEA{MicrosoftEdge}
    PatternMatch --> Opera{OperaAddons}
    PatternMatch --> AMO{FirefoxAddons}
    PatternMatch --> ATN{Thunderbird}
    
    CWS --> CWSDownload["CRXDownload"]
    MEA --> MEADownload["CRXDownload"]
    Opera --> OperaDownload["DirectDownload"]
    AMO --> AMODownload["XPIDownload"]
    ATN --> ATNDownload["XPIDownload"]
    
    CWSDownload --> Process["FileProcessingPipeline"]
    MEADownload --> Process
    OperaDownload --> Process
    AMODownload --> Process
    ATNDownload --> Process
```

Sources: [README.md:18-24]()

## Key System Components

### Core Application Engine
- **`crxviewer.js`**: Main application logic containing `handleZipEntries()` for file listing, `viewFileInfo()` for content rendering, and extensive MIME type handling [src/crxviewer.js:32-190]().
- **`crxviewer.html`**: Primary user interface with file browser, search controls, and content display areas [README.md:34-44]().

### Build and Development System
- **`package.json`**: Defines project metadata and development dependencies like `less` and `shelljs` [package.json:1-20]().
- **`external/builder.js`**: Provides preprocessing directives (`#if`, `#include`, `#expand`) to generate browser-specific distributions [external/builder.js:38-187]().

Sources: [src/crxviewer.js:32-190](), [package.json:1-20](), [external/builder.js:38-187]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [external/builder.js](external/builder.js)
- [make.js](make.js)
- [package.json](package.json)

</details>



## Purpose and Scope
This page details the developer setup for the CRX Viewer codebase. It covers cloning the repository, installing Node.js dependencies via `package.json`, executing build orchestration through `make.js`, and loading the resulting cross-browser extensions or running the online web demo.

Sources: [package.json:1-20](), [make.js:1-23]()

---

## Repository Cloning and Dependency Installation
To obtain the source code and prepare the local environment, clone the official repository using `git` and install the required development dependencies using `npm`.

1. Clone the repository:
   ```bash
   git clone https://github.com/Rob--W/crxviewer.git
   cd crxviewer
   ```
2. Install dependencies:
   ```bash
   npm install
   ```

The project relies on `shelljs` for task running and `less` for compiling stylesheets, as specified in `package.json` [package.json:16-19]().

Sources: [package.json:1-20](), [README.md:1-10]()

---

## Build System Architecture and Orchestration
The build system is driven by `make.js`, a Node.js script utilizing `shelljs/make` [make.js:1-13]() and a custom preprocessor located in `external/builder.js` [external/builder.js:1-187](). 

The preprocessor (`external/builder.js`) evaluates conditional compilation directives (such as `//#if`, `//#else`, `//#endif`, `#expand`, and `#include`) within HTML, JavaScript, and CSS files based on platform flags (`CHROME`, `FIREFOX`, `OPERA`, `WEB`) [external/builder.js:38-112]().

### Build Pipeline Workflow

```mermaid
graph TD
    UserCommand["npm / node make.js <target>"] --> MakeScript["make.js"]
    MakeScript --> TargetFunction["target.chrome() / target.firefox() / target.opera() / target.web()"]
    TargetFunction --> BuildConfig["getBuildConfig(options)"]
    BuildConfig --> BuilderEngine["external/builder.js: preprocess()"]
    BuilderEngine --> LessCompiler["node_modules/.bin/lessc"]
    LessCompiler --> DistOutput["dist/ (chrome, firefox, opera, web)"]

    classDef default stroke:#000,fill:none;
```
*Sources: [make.js:38-80](), [external/builder.js:38-187]()*

---

## Running Build Targets
The build tool `make.js` exposes several targets that compile source files from `src/` into platform-specific directories under `dist/` [make.js:17-30]().

To run a specific build target, execute it with `node`:
```bash
node make.js chrome
node make.js firefox
node make.js opera
node make.js web
node make.js all
```

### Target Definitions
- **`target.all()`**: Executes all platform builds sequentially [make.js:123-128]().
- **`target.chrome()`**: Builds the Chrome extension package, strips Firefox-specific files, compiles LESS, and packages the result into `dist/chrome/` and `dist/crxviewer.zip` [make.js:130-150]().
- **`target.opera()`**: Builds the Opera extension using `manifest_opera.json` and outputs to `dist/opera/` and `dist/crxviewer_opera.zip` [make.js:152-170]().
- **`target.firefox()`**: Builds the Firefox WebExtension addon using `manifest_firefox.json`, omits service worker files in favor of event pages, and outputs to `dist/firefox/` and `dist/crxviewer_firefox.zip` [make.js:172-191]().
- **`target.web()`**: Builds the standalone web demo version into `dist/web/` for deployment as a hosted viewer [make.js:193-222]().

Sources: [make.js:123-222]()

---

## Extension Deployment and Usage
Once built, the extension or hosted viewer can be loaded into a browser or served locally for testing.

### Extension Deployment Architecture

```mermaid
graph TD
    BuildOutput["dist/ (chrome, firefox, opera)"] --> UnpackedExtension["Unpacked Extension Directory"]
    UnpackedExtension --> BrowserExtensionSystem["Browser Extension Runtime"]
    BrowserExtensionSystem --> LoadChrome["chrome://extensions (Developer Mode)"]
    BrowserExtensionSystem --> LoadFirefox["about:debugging#/runtime/this-firefox"]
    DistWeb["dist/web/"] --> HostedViewer["Local Web Server / Online Demo (robwu.nl/crxviewer)"]

    classDef default stroke:#000,fill:none;
```
*Sources: [make.js:18-23](), [README.md:1-14]()*

### Loading an Unpacked Extension
1. Open your browser's extension management page (`chrome://extensions` or `about:debugging`).
2. Enable **Developer Mode**.
3. Click **Load unpacked** (Chrome/Opera) or **Load Temporary Add-on...** (Firefox).
4. Select the corresponding build output directory:
   - Chrome: `dist/chrome/` [make.js:20]()
   - Firefox: `dist/firefox/` [make.js:22]()
   - Opera: `dist/opera/` [make.js:21]()

### Using the Hosted Viewer / Web Build
The `dist/web/` directory contains a standalone version of CRX Viewer [make.js:23](). It can be served via any local static web server or accessed through the public online demo [README.md:12-13](), allowing users to inspect `.crx`, `.nex`, `.xpi`, or `.zip` files directly from disk or via URL without installing the browser extension [README.md:46]().

Sources: [make.js:17-23](), [README.md:11-14]()

---

# Page: Assets and Store Listings

# Assets and Store Listings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chrome-web-store/icon-128padded.png](chrome-web-store/icon-128padded.png)
- [chrome-web-store/screenshot-1280x800.png](chrome-web-store/screenshot-1280x800.png)
- [chrome-web-store/screenshot-640x400.png](chrome-web-store/screenshot-640x400.png)
- [firefox-stuff/screenshot-button-popup.png](firefox-stuff/screenshot-button-popup.png)
- [firefox-stuff/screenshot-viewer.png](firefox-stuff/screenshot-viewer.png)
- [opera-addon-gallery/icon64.png](opera-addon-gallery/icon64.png)
- [opera-addon-gallery/screenshot1-cws.png](opera-addon-gallery/screenshot1-cws.png)
- [opera-addon-gallery/screenshot2-viewer.png](opera-addon-gallery/screenshot2-viewer.png)
- [opera-addon-gallery/screenshot3-contextmenu.png](opera-addon-gallery/screenshot3-contextmenu.png)
- [src/icons/icon.svg](src/icons/icon.svg)

</details>



## Purpose and Scope

This section documents the visual assets, icons, vector graphics, and promotional screenshots utilized for browser extension store listings, marketplace submissions, and runtime branding in the CRX Viewer codebase. It details how assets are organized across directories (`chrome-web-store/`, `firefox-stuff/`, `opera-addon-gallery/`, and `src/icons/`) and how they map to build configurations and manifest declarations.

Sources: [chrome-web-store/icon-128padded.png](), [src/icons/icon.svg]()

## Asset Categories and Directory Structure

The repository organizes marketplace and UI assets into distinct platform-specific directories. These assets are referenced by distribution packages during the build orchestration handled by build scripts.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ExtensionIcons["Extension Icons"]
        StoreScreenshots["Marketplace Screenshots"]
        VectorSource["Scalable Vector Graphics"]
    end
    
    subgraph "CodeEntitySpace"
        ChromeStoreDir["chrome-web-store/"]
        FirefoxStuffDir["firefox-stuff/"]
        OperaGalleryDir["opera-addon-gallery/"]
        SourceIconsDir["src/icons/"]
        VectorIcon["src/icons/icon.svg"]
    end
    
    ExtensionIcons --> ChromeStoreDir
    ExtensionIcons --> OperaGalleryDir
    ExtensionIcons --> SourceIconsDir
    StoreScreenshots --> ChromeStoreDir
    StoreScreensshots --> FirefoxStuffDir
    StoreScreensshots --> OperaGalleryDir
    VectorSource --> VectorIcon
    VectorIcon --> SourceIconsDir
```

**Directory Organization Table**

| Directory Path | Target Marketplace / Platform | Primary Content Types |
|----------------|-------------------------------|------------------------|
| `chrome-web-store/` | Chrome Web Store, Microsoft Edge, Opera | Promotional screenshots (`screenshot-640x400.png`, `screenshot-1280x800.png`) and padded icons (`icon-128padded.png`) |
| `firefox-stuff/` | Mozilla Add-ons (AMO) | Interface and popup screenshots (`screenshot-viewer.png`, `screenshot-button-popup.png`) |
| `opera-addon-gallery/` | Opera Add-ons Gallery | Gallery banners, screenshots (`screenshot1-cws.png`, `screenshot2-viewer.png`, `screenshot3-contextmenu.png`), and icons (`icon64.png`) |
| `src/icons/` | Cross-browser runtime | Master SVG vector graphic (`icon.svg`) and runtime raster icons |

Sources: [chrome-web-store/screenshot-640x400.png](), [firefox-stuff/screenshot-viewer.png](), [opera-addon-gallery/screenshot1-cws.png](), [src/icons/icon.svg]()

## Extension Icons and Vector Master

The core visual identifier of CRX Viewer is defined as a scalable vector graphic (`src/icons/icon.svg`), which includes metadata for rendering exports such as 128x128 padded store icons and smaller toolbar icons.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        SVGSource["src/icons/icon.svg"]
        PaddedIcon["chrome-web-store/icon-128padded.png"]
        OperaIcon["opera-addon-gallery/icon64.png"]
        RuntimeIcon16["src/icons/16.png"]
    end
    
    subgraph "BuildIntegration"
        ManifestChrome["manifest.json"]
        ManifestFirefox["manifest_firefox.json"]
        ManifestOpera["manifest_opera.json"]
    end
    
    SVGSource --> PaddedIcon
    SVGSource --> OperaIcon
    SVGSource --> RuntimeIcon16
    
    RuntimeIcon16 --> ManifestChrome
    RuntimeIcon16 --> ManifestFirefox
    RuntimeIcon16 --> ManifestOpera
```

**Icon Specifications Table**

| File Entity | Dimensions / Format | Export Purpose / Role |
|-------------|---------------------|-----------------------|
| `src/icons/icon.svg` | Vector (XML/SVG) | Master source vector graphic with Inkscape metadata [src/icons/icon.svg:1-78]() |
| `chrome-web-store/icon-128padded.png` | 128x128 PNG | Store listing icon with padding for Chrome Web Store rendering [chrome-web-store/icon-128padded.png:1-6]() |
| `opera-addon-gallery/icon64.png` | 64x64 PNG | Opera Add-on gallery listing icon [opera-addon-gallery/icon64.png:1-11]() |

Sources: [src/icons/icon.svg](), [chrome-web-store/icon-128padded.png](), [opera-addon-gallery/icon64.png]()

## Promotional Screenshots

Marketplace listings require specific screenshot dimensions to demonstrate the extension's file processing, source code viewing, and context menu interactions.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CWSSmall["chrome-web-store/screenshot-640x400.png"]
        CWSLarge["chrome-web-store/screenshot-1280x800.png"]
        FFViewer["firefox-stuff/screenshot-viewer.png"]
        FFPopup["firefox-stuff/screenshot-button-popup.png"]
        Opera1["opera-addon-gallery/screenshot1-cws.png"]
        Opera2["opera-addon-gallery/screenshot2-viewer.png"]
        Opera3["opera-addon-gallery/screenshot3-contextmenu.png"]
    end
    
    subgraph "TargetStores"
        ChromeWebStore["Chrome Web Store"]
        MozillaAMO["Firefox Add-ons (AMO)"]
        OperaAddons["Opera Add-ons Gallery"]
    end
    
    CWSSmall --> ChromeWebStore
    CWSLarge --> ChromeWebStore
    FFViewer --> MozillaAMO
    FFPopup --> MozillaAMO
    Opera1 --> OperaAddons
    Opera2 --> OperaAddons
    Opera3 --> OperaAddons
```

**Screenshot Inventory Table**

| File Path | Resolution | Description |
|-----------|------------|-------------|
| `chrome-web-store/screenshot-640x400.png` | 640x400 | Compact promotional display for Chrome Web Store [chrome-web-store/screenshot-640x400.png:1-120]() |
| `chrome-web-store/screenshot-1280x800.png` | 1280x800 | High-resolution interface overview for Chrome Web Store [chrome-web-store/screenshot-1280x800.png:1-639]() |
| `firefox-stuff/screenshot-viewer.png` | 1044x835 | Full viewer UI showcase for Mozilla Add-ons [firefox-stuff/screenshot-viewer.png:1-596]() |
| `firefox-stuff/screenshot-button-popup.png` | 549x519 | Extension popup menu interaction view [firefox-stuff/screenshot-button-popup.png:1-72]() |
| `opera-addon-gallery/screenshot1-cws.png` | Variable | Gallery promotional screenshot 1 [opera-addon-gallery/screenshot1-cws.png:1-31]() |
| `opera-addon-gallery/screenshot2-viewer.png` | 959x623 | Viewer interface view for Opera gallery [opera-addon-gallery/screenshot2-viewer.png:1-26]() |
| `opera-addon-gallery/screenshot3-contextmenu.png` | 475x263 | Context menu interaction display for Opera [opera-addon-gallery/screenshot3-contextmenu.png:1-32]() |

Sources: [chrome-web-store/screenshot-640x400.png](), [chrome-web-store/screenshot-1280x800.png](), [firefox-stuff/screenshot-viewer.png](), [firefox-stuff/screenshot-button-popup.png](), [opera-addon-gallery/screenshot1-cws.png](), [opera-addon-gallery/screenshot2-viewer.png](), [opera-addon-gallery/screenshot3-contextmenu.png]()

---

# Page: Core Application Architecture

# Core Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chrome-platform-info.js](src/chrome-platform-info.js)
- [src/crxviewer.html](src/crxviewer.html)
- [src/crxviewer.js](src/crxviewer.js)

</details>



This page details the main application components that handle extension file viewing, URL processing, and user interface rendering in CRX Viewer. This includes the core viewer logic, extension store URL handling, and the primary user interface system.

For information about browser extension integration and background processes, see [Browser Extension System](#3). For details about file processing libraries and cryptographic operations, see [File Processing Pipeline](#4).

## System Overview

CRX Viewer's core architecture consists of three primary components that work together to provide extension source code viewing capabilities:

```mermaid
graph TB
    subgraph "Core Application Architecture"
        MainViewer["src/crxviewer.js<br/>Main Viewer Application"]
        URLHandler["src/cws_pattern.js<br/>URL Processing Engine"]
        UISystem["User Interface System"]
        
        subgraph UISystem ["User Interface System"]
            HTMLStructure["src/crxviewer.html<br/>DOM Structure"]
            CSSStyles["src/crxviewer.less<br/>Visual Styling"]
            SearchWorker["src/search-worker.js<br/>Content Search"]
        end
    end
    
    subgraph "External Input Sources"
        UserInput["User Input"]
        FileUpload["Local Files"]
        StoreURLs["Extension Store URLs"]
        DirectDownload["Direct Downloads"]
    end
    
    subgraph "Supporting Libraries"
        ZipJS["lib/zip.js<br/>Archive Processing"]
        TextWriter["EfficientTextWriter<br/>Text Processing"]
        Beautify["src/beautify.js<br/>Code Formatting"]
        Prism["lib/prism.js<br/>Syntax Highlighting"]
    end
    
    UserInput --> URLHandler
    FileUpload --> MainViewer
    StoreURLs --> URLHandler
    DirectDownload --> MainViewer
    
    URLHandler --> MainViewer
    MainViewer --> UISystem
    MainViewer --> ZipJS
    MainViewer --> TextWriter
    MainViewer --> Beautify
    MainViewer --> Prism
    
    SearchWorker --> ZipJS
    SearchWorker --> TextWriter
    SearchWorker --> Beautify
```

**Sources:** [src/crxviewer.js:1-50](), [src/cws_pattern.js:1-50](), [src/crxviewer.html:1-50](), [src/search-worker.js:1-50]()

## 2.1. Main Viewer Application

The `src/crxviewer.js` file serves as the central orchestrator for file processing, archive extraction, content rendering, and user interactions. It coordinates the unpacking of zip and CRX files via `handleZipEntries()` [src/crxviewer.js:47-126](), builds the interactive file tree, and manages file viewing sessions through `viewFileInfo()` [src/crxviewer.js:187-282]().

For a comprehensive deep dive into the core viewer logic, archive extraction workflows, and rendering mechanisms, see [Main Viewer Application](#2.1).

**Sources:** [src/crxviewer.js:47-126](), [src/crxviewer.js:187-282]()

## 2.2. Extension Store URL Handling

The `src/cws_pattern.js` system handles parsing and generation of marketplace URLs for Chrome Web Store, Firefox Add-ons, Opera, Edge, and Thunderbird. It normalizes inputs, constructs download links with appropriate platform parameters using functions like `get_crx_url()`, and facilitates direct extension retrieval.

For detailed information on URL parsing patterns and marketplace integration, see [Extension Store URL Handling](#2.2).

**Sources:** [src/cws_pattern.js:18-60](), [src/cws_pattern.js:106-177]()

## 2.3. User Interface and Search System

The user interface layer is built using `src/crxviewer.html`, `src/crxviewer.css` / `src/crxviewer.less`, and `src/search-worker.js`. It provides a responsive file explorer layout defined in `src/crxviewer.html` [src/crxviewer.html:19-61](), theme support, real-time regex filtering, and background text searching through `SearchTask` instances managed by the search worker [src/search-worker.js:140-169]().

For complete documentation on the interface layout, theming, search worker functionality, and text processing utilities, see [User Interface and Search System](#2.3).

**Sources:** [src/crxviewer.html:19-61](), [src/crxviewer.html:121-135](), [src/search-worker.js:140-169]()

---

# Page: Main Viewer Application

# Main Viewer Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chrome-platform-info.js](src/chrome-platform-info.js)
- [src/crxviewer.html](src/crxviewer.html)
- [src/crxviewer.js](src/crxviewer.js)

</details>



This document covers the core application logic in `src/crxviewer.js` that orchestrates extension file viewing, content rendering, and user interactions within the CRX Viewer. This is the primary controller that manages the viewer interface after an extension file has been loaded.

For information about URL parsing and extension store integration, see [Extension Store URL Handling](#2.2). For details about the user interface components and search workers, see [User Interface and Search System](#2.3).

## Core Architecture Overview

The main viewer application operates as a state-driven system that processes ZIP archives and presents their contents through a file browser interface with content-specific rendering capabilities.

```mermaid
graph TB
    Initialize["initialize()"] --> LoadFile["File Loading"]
    LoadFile --> HandleBlob["handleBlob()"]
    HandleBlob --> CreateReader["zip.createReader()"]
    CreateReader --> GetEntries["zipReader.getEntries()"]
    GetEntries --> HandleZipEntries["handleZipEntries()"]
    
    HandleZipEntries --> FileList["Generate File List UI"]
    HandleZipEntries --> GenericTypes["Categorize by getGenericType()"]
    HandleZipEntries --> InitialView["renderInitialViewFromUrlParams()"]
    
    FileList --> UserClick["User File Selection"]
    UserClick --> ViewFileInfo["viewFileInfo()"]
    
    ViewFileInfo --> GetMimeType["getMimeTypeForFilename()"]
    GetMimeType --> SelectHandler["Select Content Handler"]
    
    SelectHandler --> TextHandler["handlers.text"]
    SelectHandler --> ImageHandler["handlers.image"] 
    SelectHandler --> ZipHandler["handlers['application/zip']"]
    
    TextHandler --> BeautifyCheck["beautify.getType()"]
    TextHandler --> SyntaxHighlight["Prism.rob.highlightSource()"]
    TextHandler --> SearchEngine["SearchEngineElement"]
    
    ImageHandler --> DataURL["zip.Data64URIWriter"]
    ZipHandler --> NestedViewer["Open in New CRX Viewer"]
```

**Core File Processing and Display Architecture**

The system follows a pipeline approach where files are extracted, categorized, and rendered using specialized handlers based on content type.

Sources: [src/crxviewer.js:47-126](), [src/crxviewer.js:187-897](), [src/crxviewer.js:1561-1626]()

## File Processing Pipeline

The viewer processes extension archives through a multi-stage pipeline that extracts, categorizes, and prepares files for display.

```mermaid
flowchart TD
    ZipBlob["Zip Blob Input"] --> ZipReader["zip.BlobReader"]
    ZipReader --> ExtractEntries["Extract All Entries"]
    
    ExtractEntries --> ProcessEntry["For Each Entry"]
    ProcessEntry --> CheckDirectory{"entry.directory?"}
    CheckDirectory -->|Yes| SkipEntry["Skip Directory"]
    CheckDirectory -->|No| ProcessFile["Process File"]
    
    ProcessFile --> GetGenericType["getGenericType(filename)"]
    GetGenericType --> CategoryCode["'code'"]
    GetGenericType --> CategoryImages["'images'"] 
    GetGenericType --> CategoryMarkup["'markup'"]
    GetGenericType --> CategoryLocales["'locales'"]
    GetGenericType --> CategoryMisc["'misc'"]
    
    ProcessFile --> CreateListItem["Create List Item Element"]
    CreateListItem --> AttachZipEntry["listItem.zipEntry = entry"]
    CreateListItem --> AttachClickHandler["addEventListener('click')"]
    
    AttachClickHandler --> ViewFileInfo["viewFileInfo(entry)"]
    ViewFileInfo --> DetermineHandler["Determine Content Handler"]
    
    DetermineHandler --> GetMimeType["getMimeTypeForFilename()"]
    GetMimeType --> SelectWriter["Select zip.Writer Type"]
    
    SelectWriter --> EfficientTextWriter["EfficientTextWriter"]
    SelectWriter --> Data64URIWriter["zip.Data64URIWriter"]
    SelectWriter --> BlobWriter["zip.BlobWriter"]
    
    EfficientTextWriter --> TextCallback["Text Content Handler"]
    Data64URIWriter --> ImageCallback["Image Content Handler"]
    BlobWriter --> ZipCallback["Nested Archive Handler"]
```

**File Processing and Handler Selection Pipeline**

Files are categorized using `getGenericType()` for UI filtering and processed through content-specific handlers based on MIME type detection.

Sources: [src/crxviewer.js:127-163](), [src/crxviewer.js:165-185](), [src/crxviewer.js:197-282]()

## Content Rendering System

The viewer uses a handler-based system where different content types are processed by specialized rendering functions with caching and UI integration.

```mermaid
graph TB
    subgraph "Content Handlers"
        TextHandler["handlers.text"]
        ImageHandler["handlers.image"]
        ZipHandler["handlers['application/zip']"]
    end
    
    subgraph "Text Rendering Pipeline"
        TextHandler --> CreatePres["Create preRaw & preBeauty"]
        CreatePres --> FileToolbar["Create File-Specific Toolbar"]
        FileToolbar --> DownloadLink["createDownloadLink()"]
        FileToolbar --> ContentVerifier["createContentVerifier()"]
        FileToolbar --> GoToLine["Go to Line Button"]
        FileToolbar --> ToggleBeautify["Toggle Beautify Button"]
        
        ToggleBeautify --> SelectPre["selectPre()"]
        SelectPre --> ViewTextSource["viewTextSource()"]
        ViewTextSource --> PrismHighlight["Prism.rob.highlightSource()"]
        
        CreatePres --> SearchEngineElement["SearchEngineElement"]
        SearchEngineElement --> FindButtons["Find Prev/Next/All Buttons"]
    end
    
    subgraph "Image Rendering"
        ImageHandler --> ImageToolbar["Image-Specific Toolbar"]
        ImageToolbar --> ImageDownload["Download Link"]
        ImageToolbar --> ImageVerifier["Content Verifier"]
        ImageHandler --> DisplayImage["Display <img> Element"]
        DisplayImage --> ImageInfo["Show Width/Height Info"]
    end
    
    subgraph "Nested Archive Rendering"
        ZipHandler --> GenerateURL["Generate Viewer URL"]
        GenerateURL --> NestedParams["URL Parameters for Navigation"]
        ZipHandler --> OpenButton["'View in New CRX Viewer' Button"]
    end
    
    subgraph "Caching System"
        ViewFileInfo --> CheckCache{"entry._cachedResult?"}
        CheckCache -->|Yes| UseCached["Use Cached Content"]
        CheckCache -->|No| ExtractData["Extract Data with Writer"]
        ExtractData --> CacheResult["entry._cachedResult = result"]
        CacheResult --> CacheCallback["entry._cachedCallback"]
    end
```

**Content Handler Architecture and Caching System**

Each content type has a dedicated handler with specialized UI components. Results are cached per entry to improve performance when switching between files.

Sources: [src/crxviewer.js:283-623](), [src/crxviewer.js:688-815]()

## Search and Filtering System

The application provides multi-layered search and filtering capabilities through filename patterns, content search, and file type categorization.

| Filter Type | Implementation | Scope |
|-------------|----------------|-------|
| Filename Filter | `checkAndApplyFilter()` | RegExp-based filename matching |
| Content Search | `TextSearchEngine` | Full-text search in file contents |
| Type Filters | Generic type checkboxes | File category filtering |
| In-File Search | `SearchEngineElement` | Search within displayed file |

```mermaid
graph TB
    subgraph "Global Search System"
        FileFilter["file-filter input"] --> CheckAndApplyFilter["checkAndApplyFilter()"]
        CheckAndApplyFilter --> PatternMatch["RegExp Pattern Matching"]
        CheckAndApplyFilter --> GrepSearch["grepSearch()"]
        
        GrepSearch --> TextSearchEngine["textSearchEngine"]
        TextSearchEngine --> SearchWorker["search-worker.js"]
        SearchWorker --> ResultCallback["Update UI with Results"]
    end
    
    subgraph "File Type Filtering"
        TypeCheckboxes["data-filter-type checkboxes"] --> UpdateFileListView["updateFileListView()"]
        UpdateFileListView --> ToggleClasses["Toggle gfilter-* classes"]
        ToggleClasses --> RenderTotalFileSize["renderTotalFileSize()"]
    end
    
    subgraph "In-File Search"
        SearchEngineElement --> SetElement["setElement()"]
        SetElement --> ConnectToDOM["connect()"]
        ConnectToDOM --> HighlightAll["highlightAll()"]
        ConnectToDOM --> FindNext["findNext()"]
        ConnectToDOM --> FindPrev["findPrev()"]
    end
    
    subgraph "Search Pattern Parsing"
        SearchTerm["Search Term Input"] --> ParsePattern["TextSearchEngine.parsePatternAsRegExp()"]
        ParsePattern --> RegexpTerm["regexp: or iregexp: patterns"]
        ParsePattern --> CaseTerm["case: prefix for case-sensitive"]
        ParsePattern --> PlainText["Plain text (case-insensitive)"]
    end
```

**Multi-Level Search and Filter Architecture**

The search system operates at multiple levels: filename filtering, content search across all files, type-based filtering, and in-file search with regex support.

Sources: [src/crxviewer.js:1003-1208](), [src/crxviewer.js:1371-1558]()

## UI State Management

The viewer manages complex UI state including panel resizing, scroll position preservation, and view synchronization across different content modes.

```mermaid
stateDiagram-v2
    [*] --> InitialView
    InitialView --> FileSelected : User clicks file
    
    state FileSelected {
        [*] --> LoadingContent
        LoadingContent --> ContentReady
        
        state ContentReady {
            [*] --> RawView
            RawView --> BeautifiedView : Toggle beautify
            BeautifiedView --> RawView : Toggle beautify
        }
    }
    
    FileSelected --> FileSelected : Switch to different file
    FileSelected --> ScrollManagement : saveScroll/restoreScroll
    
    state PanelSystem {
        [*] --> NormalView
        NormalView --> ToggledView : Click toggler
        ToggledView --> NormalView : Click toggler
        NormalView --> ResizedView : Drag resizer
        ResizedView --> NormalView : Drag resizer
    }
```

**UI State Management Flow**

The application maintains state for content viewing, panel layout, and scroll positions to provide a smooth user experience when navigating between files.

Sources: [src/crxviewer.js:666-687](), [src/crxviewer.js:1316-1369]()

## Initialization and URL Parameter Processing

The viewer supports rich URL-based navigation with parameters for file selection, search highlighting, and view configuration.

```mermaid
flowchart TD
    Initialize["initialize()"] --> GetPlatformInfo["getPlatformInfoAsync()"]
    GetPlatformInfo --> Initialize2["initialize2()"]
    
    Initialize2 --> CheckParams{"URL Parameters"}
    CheckParams -->|noview| ShowAdvancedOpener["showAdvancedOpener()"]
    CheckParams -->|crx| ProcessCrxUrl["Process CRX URL"]
    CheckParams -->|blob| ProcessBlobUrl["Process Blob URL"]
    CheckParams -->|inside[]| OpenEmbeddedZip["openEmbeddedZipFile()"]
    
    ProcessCrxUrl --> OpenCRXinViewer["openCRXinViewer()"]
    ProcessBlobUrl --> LoadCachedUrl["loadCachedUrlInViewer()"]
    OpenEmbeddedZip --> NestedExtraction["Nested Archive Extraction"]
    
    OpenCRXinViewer --> HandleBlob["handleBlob()"]
    HandleBlob --> CreateZipReader["zip.createReader()"]
    CreateZipReader --> HandleZipEntries["handleZipEntries()"]
    HandleZipEntries --> RenderInitialView["renderInitialViewFromUrlParams()"]
    
    RenderInitialView --> ParseQParams["Parse q, qb, qf, qh, qi params"]
    ParseQParams --> ApplyFileFilter["Apply file filter"]
    ParseQParams --> SelectTargetFile["Select target file"]
    ParseQParams --> ConfigureSearch["Configure search highlighting"]
```

**Initialization Flow and URL Parameter Processing**

The viewer processes URL parameters to restore specific views, including file selection, search terms, beautification settings, and search result positioning.

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `q` | File filter pattern | `?q=manifest` |
| `qf` | Specific file to select | `?qf=manifest.json` |
| `qb` | Beautification enabled | `?qb=1` |
| `qh` | Highlight all search results | `?qh=1` |
| `qi` | Jump to nth search result | `?qi=3` |

Sources: [src/crxviewer.js:1561-1626](), [src/crxviewer.js:1210-1287]()

---

# Page: Extension Store URL Handling

# Extension Store URL Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cws_pattern.js](src/cws_pattern.js)

</details>



## Purpose and Scope

This document covers the URL pattern recognition and conversion system that enables CRX Viewer to work with multiple browser extension marketplaces. The system handles URL parsing, extension ID extraction, download URL generation, and cross-platform compatibility for Chrome Web Store, Firefox Add-ons, Opera Add-ons, Microsoft Edge Add-ons, and Thunderbird Add-ons [src/cws_pattern.js:18-60]().

For information about the main viewer application that consumes these URLs, see [Main Viewer Application](#2.1). For details about the build system that processes these patterns across browsers, see [Multi-Browser Support](#3.1).

Sources: [src/cws_pattern.js:18-60]()

## Architecture Overview

The URL handling system consists of pattern recognition, URL conversion, and platform-specific download URL generation implemented across store-specific regular expressions and helper functions:

```mermaid
graph TB
    Input["User Input URL"] --> Parser["URL Pattern Parser"]
    
    Parser --> CWS["cws_pattern<br/>Chrome Web Store"]
    Parser --> MEA["mea_pattern<br/>Microsoft Edge"]
    Parser --> OWS["ows_pattern<br/>Opera Add-ons"]
    Parser --> AMO["amo_pattern<br/>Firefox Add-ons"]
    Parser --> ATN["atn_pattern<br/>Thunderbird Add-ons"]
    
    CWS --> ExtractorCWS["get_extensionID()"]
    MEA --> ExtractorMEA["mea_pattern.exec()"]
    OWS --> ExtractorOWS["ows_pattern.exec()"]
    AMO --> ExtractorAMO["amo_pattern.exec()"]
    ATN --> ExtractorATN["atn_pattern.exec()"]
    
    ExtractorCWS --> Generator["get_crx_url()"]
    ExtractorMEA --> Generator
    ExtractorOWS --> Generator
    ExtractorAMO --> Generator
    ExtractorATN --> Generator
    
    Generator --> PlatformInfo["getPlatformInfo()"]
    PlatformInfo --> DownloadURL["Download URL"]
```

**URL Pattern Recognition and Conversion System**

Sources: [src/cws_pattern.js:18-60](), [src/cws_pattern.js:71-132]()

## URL Pattern Recognition

The system uses regular expressions defined in [src/cws_pattern.js]() to identify and parse URLs from different extension marketplaces:

### Store URL Patterns

| Store | Pattern Variable | Line Reference | Example Pattern |
|-------|-----------------|---------------- |-----------------|
| Chrome Web Store | `cws_pattern` | [src/cws_pattern.js:19]() | `chrome.google.com/webstore/.../[extensionId]` |
| Microsoft Edge | `mea_pattern` | [src/cws_pattern.js:28]() | `microsoftedge.microsoft.com/addons/.../[extensionId]` |
| Opera | `ows_pattern` | [src/cws_pattern.js:33]() | `addons.opera.com/.../[slug]` |
| Firefox AMO | `amo_pattern` | [src/cws_pattern.js:39]() | `addons.mozilla.org/.../[slug]` |
| Thunderbird | `atn_pattern` | [src/cws_pattern.js:54]() | `addons.thunderbird.net/.../[slug]` |

### Download URL Patterns

```mermaid
graph LR
    StoreURL["Store Listing URL"] --> Detector["Pattern Detection"]
    
    Detector --> CWSDownload["cws_download_pattern<br/>clients2.google.com"]
    Detector --> MEADownload["mea_download_pattern<br/>edge.microsoft.com"]
    Detector --> OWSDownload["ows_download_pattern<br/>addons.opera.com"]
    Detector --> AMODownload["amo_download_pattern<br/>addons.mozilla.org"]
    Detector --> ATNDownload["atn_download_pattern<br/>addons.thunderbird.net"]
    
    CWSDownload --> ExtensionID["Extension ID"]
    MEADownload --> ExtensionID
    OWSDownload --> Slug["Add-on Slug"]
    AMODownload --> Slug
    ATNDownload --> Slug
```

**Download URL Pattern Matching System**

Sources: [src/cws_pattern.js:20](), [src/cws_pattern.js:29](), [src/cws_pattern.js:35](), [src/cws_pattern.js:40](), [src/cws_pattern.js:55]()

## URL Conversion and Generation

### Extension ID Extraction

The `get_extensionID(url)` function handles Chrome Web Store URL parsing and direct download validation:

```mermaid
graph TD
    URL["Input URL"] --> Exec1["cws_pattern.exec()"]
    URL --> Exec2["cws_download_pattern.exec()"]
    
    Exec1 --> Match1{"Match Found?"}
    Exec2 --> Match2{"Match Found?"}
    
    Match1 -->|Yes| Return1["return match[1]"]
    Match2 -->|Yes| Return2["return match[1]"]
    
    Match1 -->|No| Check2["Check Download Pattern"]
    Match2 -->|No| ReturnNull["return null"]
    
    Check2 --> Exec2
```

**Extension ID Extraction Logic**

Sources: [src/cws_pattern.js:71-76]()

### Platform-Specific Download URL Generation

The `get_crx_url(extensionID_or_url)` function generates appropriate download URLs based on the detected store [src/cws_pattern.js:111-132]():

```mermaid
graph TB
    Input["extensionID_or_url"] --> CheckOWS["ows_pattern.exec()"]
    Input --> CheckAMO["amo_pattern.exec()"]
    Input --> CheckATN["atn_pattern.exec()"]
    Input --> CheckMEA["mea_pattern.exec()"]
    Input --> CheckCWS["get_extensionID()"]
    
    CheckOWS -->|Match| OWSUrl["addons.opera.com/extensions/download/"]
    CheckAMO -->|Match| XPIUrl["get_xpi_url()"]
    CheckATN -->|Match| ATNUrl["get_xpi_url() + thunderbird path"]
    CheckMEA -->|Match| MEAUrl["edge.microsoft.com/extensionwebstorebase/v1/crx"]
    CheckCWS -->|Match| CWSUrl["clients2.google.com/service/update2/crx"]
    
    CWSUrl --> PlatformInfo["getPlatformInfo()"]
    PlatformInfo --> CWSParams["Add platform parameters"]
```

**Download URL Generation Flow**

Sources: [src/cws_pattern.js:111-139]()

## Platform-Specific Handling

### Chrome Web Store URL Construction

The Chrome Web Store URL generation logic builds query parameters using platform detection metadata [src/cws_pattern.js:142-177]().

### Firefox Add-on Platform Detection

The `get_xpi_url(amoDomain, addonSlug)` function includes platform-specific parameters according to Mozilla's Olympia server constants [src/cws_pattern.js:78-104]():

```mermaid
graph LR
    UA["navigator.userAgent"] --> Check["Platform Detection"]
    
    Check --> Mac["ua.includes('Mac')<br/>platformId = 3"]
    Check --> Win["ua.includes('Win')<br/>platformId = 5"]
    Check --> Android["ua.includes('Android')<br/>platformId = 7"]
    Check --> Linux["Default Linux<br/>platformId = 2"]
    
    Mac --> URL["XPI Download URL"]
    Win --> URL
    Android --> URL
    Linux --> URL
```

**Firefox Platform Detection System**

Sources: [src/cws_pattern.js:78-104]()

## Integration with Main Application

### URL Processing in Viewer Initialization

The main application consumes these URL parsing utilities to transform store page links into direct download requests during application startup [src/crxviewer.js:1577-1594]().

Sources: [src/crxviewer.js:1577-1594]()

---

# Page: User Interface and Search System

# User Interface and Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chrome-platform-info.js](src/chrome-platform-info.js)
- [src/crxviewer-dark.less](src/crxviewer-dark.less)
- [src/crxviewer.html](src/crxviewer.html)
- [src/crxviewer.less](src/crxviewer.less)
- [src/lib/efficienttextwriter.js](src/lib/efficienttextwriter.js)
- [src/lib/prettify/prettify.css](src/lib/prettify/prettify.css)
- [src/search-tools.js](src/search-tools.js)
- [src/search-tools.less](src/search-tools.less)
- [src/search-worker.js](src/search-worker.js)
- [src/test-search-tools.htm](src/test-search-tools.htm)

</details>



## Purpose and Scope

This document details the user interface layout, styling architecture, content search infrastructure, and text processing utilities of CRX Viewer. This encompasses the responsive multi-panel HTML/CSS design (`src/crxviewer.html`, `src/crxviewer.less`, `src/crxviewer-dark.less`), the Web Worker-driven search system (`src/search-worker.js`), the client-side search engine logic (`src/search-tools.js`), and text optimization streams (`src/lib/efficienttextwriter.js`).

For details on core file processing, see [Main Viewer Application](#2.1). For details on store URL patterns, see [Extension Store URL Handling](#2.2).

## Main UI Layout and Architecture

The user interface is structured around a flexible multi-panel layout defined in `src/crxviewer.html` [src/crxviewer.html:1-133]() and styled via Less stylesheets in `src/crxviewer.less` [src/crxviewer.less:1-257]() and `src/crxviewer-dark.less` [src/crxviewer-dark.less:1-118](). 

### Core UI Structure and Code Entity Mapping

```mermaid
flowchart TD
    subgraph Natural Language Space
        TopNav["Top Navigation Bar"]
        FileBrowser["File Browser Panel"]
        ContentArea["Source Code Display Panel"]
        FooterArea["Page Footer"]
    end

    subgraph Code Entity Space
        TopBar["div#top-bar [src/crxviewer.html:20-62]()"]
        FileFilterInput["input#file-filter [src/crxviewer.html:22-30]()"]
        LeftPanelDiv["div#left-panel [src/crxviewer.html:119-127]()"]
        FileListOl["ol#file-list [src/crxviewer.html:121]()"]
        RightPanelDiv["div#right-panel [src/crxviewer.html:128-133]()"]
        SourceCodeDiv["div#source-code [src/crxviewer.html:130-132]()"]
        FooterEl["footer [src/crxviewer.html:134-137]()"]
    end

    TopNav --> TopBar
    TopNav --> FileFilterInput
    FileBrowser --> LeftPanelDiv
    FileBrowser --> FileListOl
    ContentArea --> RightPanelDiv
    ContentArea --> SourceCodeDiv
    FooterArea --> FooterEl
```

**Sources:** [src/crxviewer.html:20-137](), [src/crxviewer.less:35-125](), [src/crxviewer.less:194-229]()

### Layout Dimensions and Theming

The layout relies on CSS constants declared in `src/crxviewer.less` [src/crxviewer.less:11-18](), controlling panel widths, bar heights, and resizer gutters. Theme adaptation (dark and light modes) is managed using media queries (`@media (prefers-color-scheme: dark)`) in `src/crxviewer-dark.less` [src/crxviewer-dark.less:1-118]() and `src/lib/prettify/prettify.css` [src/lib/prettify/prettify.css:18-164]().

| Variable / Rule | Value / Selector | Purpose |
|-----------------|------------------|---------|
| `@rightPanelWidth` | `250px` | Default width for `div#left-panel` [src/crxviewer.less:11](), [src/crxviewer.less:204]() |
| `@resizerWidth` | `8px` | Width of the panel resize handle [src/crxviewer.less:12](), [src/crxviewer.less:215]() |
| `@topBarHeight` | `2rem` | Height of `div#top-bar` [src/crxviewer.less:15](), [src/crxviewer.less:40]() |
| `@footerHeight` | `3rem` | Height of page footer [src/crxviewer.less:16](), [src/crxviewer.less:224]() |
| Color Scheme | `color-scheme: dark light` [src/crxviewer.html:15]() | Directs browser UI chrome based on system theme preferences |

**Sources:** [src/crxviewer.less:7-18](), [src/crxviewer.html:15](), [src/crxviewer-dark.less:1-118]()

---

## File Filtering and Management System

Files loaded into the extension are filtered dynamically via `input#file-filter` [src/crxviewer.html:22]() and group checkboxes (`input[data-filter-type]`) [src/crxviewer.html:32-52]().

### Filter Syntax Patterns

The search and filter input (`input#file-filter`) accepts regular expressions combined with content search directives [src/crxviewer.html:22-30](), parsed by worker and UI scripts:

| Pattern Syntax | Description | Example |
|----------------|-------------|---------|
| `[regexp]` | Filters by file path using regular expression | `\.js$` [src/crxviewer.html:139]() |
| `[regexp]!term` | Filename filter + case-insensitive text search | `\.html$!http:` [src/crxviewer.html:145]() |
| `[regexp]!case:term` | Filename filter + case-sensitive text search | `\.js$!case:addEventListener` |
| `[regexp]!regexp:pat` | Filename filter + case-sensitive regex search | `\.json$!regexp:"version"` |
| `[regexp]!iregexp:pat` | Filename filter + case-insensitive regex search | `!iregexp:(chrome\|browser)\.` [src/crxviewer.html:144]() |

**Sources:** [src/crxviewer.html:21-30](), [src/crxviewer.html:138-146]()

---

## Content Search Architecture

Content search operations are delegated to `src/search-worker.js` to ensure the main thread remains responsive during text processing across large unpacked extensions.

### Search Worker Pipeline and Code Association

```mermaid
flowchart TD
    subgraph Natural Language Space
        MainApp["Main UI Event Handler"]
        SearchWorker["Background Search Worker"]
        ZipExtractor["Archive Data Reader"]
        CodeFormatter["Code Beautifier"]
    end

    subgraph Code Entity Space
        OnMessage["self.onmessage [src/search-worker.js:39-61]()"]
        LoadFromZip["loadFromZip() [src/search-worker.js:77-103]()"]
        GetFileData["getFileData() [src/crxviewer.js:108-134]()"]
        TaskClass["SearchTask [src/search-worker.js:140-169]()"]
        BeautifyCall["beautify() [src/search-worker.js:119-131]()"]
    end

    MainApp --> OnMessage
    SearchWorker --> LoadFromZip
    ZipExtractor --> GetFileData
    GetFileData --> BeautifyCall
    LoadFromZip --> TaskClass
```

**Sources:** [src/search-worker.js:39-61](), [src/search-worker.js:77-103](), [src/search-worker.js:108-134](), [src/search-worker.js:119-131](), [src/search-worker.js:140-169]()

### Asynchronous Search Execution

`SearchTask` instances [src/search-worker.js:140-169]() iterate over prioritized filenames [src/search-worker.js:63-75]() in batches. If file data is not yet extracted or beautified, `getFileData()` [src/search-worker.js:108-134]() invokes `beautify()` asynchronously [src/search-worker.js:119-131]() and pauses the task until resumed (`pendingSearch.resume()`) [src/search-worker.js:129]().

**Sources:** [src/search-worker.js:63-75](), [src/search-worker.js:108-134](), [src/search-worker.js:140-169]()

---

## Text Display and Search Highlighting

Source code viewing and inline match highlighting are managed by `src/search-tools.js` and styled via `src/search-tools.less`.

### SearchEngineLogic and Binary Search

`SearchEngineLogic` [src/search-tools.js:54-68]() computes line offsets via getters [src/search-tools.js:78-87]() and executes searches using `RegExp.prototype.exec` generators. Navigation methods `findNext()` [src/search-tools.js:136-150]() and `findPrev()` [src/search-tools.js:106-134]() query result indexes.

Array searches are optimized using the generic `binarySearch()` helper function [src/search-tools.js:32-51](), which evaluates midpoint values with ceiling/floor boundary controls:

```javascript
function binarySearch(array, evaluate, useCeiling = false) {
    let left = 0;
    let right = array.length - 1;
    while (left <= right) {
        let mid = Math.floor(left + (right - left) / 2);
        let rating = evaluate(array[mid]);
        if (rating > 0) {
            left = mid + 1;
        } else if (rating < 0) {
            right = mid - 1;
        } else {
            return mid;
        }
    }
    let mid = useCeiling ? left : right;
    if (mid === array.length) --mid;
    if (mid === -1) ++mid;
    return mid;
}
```
*Sources:* [src/search-tools.js:32-51]()

**Sources:** [src/search-tools.js:32-87](), [src/search-tools.js:106-150]()

---

## Text Processing Utilities

### EfficientTextWriter Implementation

To read text from zip archives efficiently without excessive memory overhead, `src/lib/efficienttextwriter.js` implements `EfficientTextWriter` [src/lib/efficienttextwriter.js:13-31]() over `zip.Writer`. It wraps native `TextDecoder` streams to parse chunks incrementally:

```javascript
function EfficientTextWriter(encoding) {
    this.chunks = [];
    this.decoder = new TextDecoder(encoding);
}
EfficientTextWriter.prototype = Object.create(zip.Writer.prototype);
EfficientTextWriter.prototype.writeUint8Array = function(chunk, callback) {
    var text = this.decoder.decode(chunk, {stream: true});
    this.chunks.push(text);
    callback();
};
EfficientTextWriter.prototype.getData = function(callback) {
    this.chunks.push(this.decoder.decode());
    callback(this.chunks.join(''));
};
```
*Sources:* [src/lib/efficienttextwriter.js:13-30]()

**Sources:** [src/lib/efficienttextwriter.js:13-31]()

### Highlighting Styles

Visual representation of search hits uses SVG overlay containers positioned over the text area (`src/search-tools.less`):
* `.search-result-highlight`: Highlights all matching search terms with an orange stroke and semi-transparent yellow fill (`rgba(255, 255, 100, 0.3)`) [src/search-tools.less:19-23]().
* `.search-result-match`: Highlights the currently active match with a thick red stroke and transparent fill [src/search-tools.less:25-29]().

**Sources:** [src/search-tools.less:10-29]()

---

# Page: Browser Extension System

# Browser Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background.js](src/background.js)
- [src/manifest.json](src/manifest.json)

</details>



This document explains how CRX Viewer operates as a cross-browser extension, detailing the platform-specific features, background processes, and browser integration mechanisms that enable the extension to function across Chrome, Firefox, and Opera with their different APIs and permission models.

For information about the core application logic that processes extension files, see [Core Application Architecture](#2). For details about the build system that generates platform-specific packages, see [Build and Development System](#5).

## Extension Architecture Overview

CRX Viewer implements a multi-browser extension architecture that adapts to different browser APIs while maintaining shared core functionality. The system uses platform-specific manifest files and conditional compilation to handle browser differences [src/manifest.json:1-43]().

```mermaid
graph TB
    subgraph "Browser Integration Layer"
        Chrome["Chrome/Edge Browser<br/>Manifest V3"]
        Firefox["Firefox Browser<br/>Manifest V2"]
        Opera["Opera Browser<br/>Manifest V3"]
    end
    
    subgraph "Extension Runtime Components"
        BackgroundScript["background.js<br/>Page Action Controller"]
        ServiceWorker["service_worker.js<br/>Chrome/Opera Runtime"]
        ContextMenu["bg-contextmenu.js<br/>Context Menu Handler"]
    end
    
    subgraph "Manifest Configuration System"
        ChromeManifest["manifest.json<br/>Chrome/Edge Config"]
        FirefoxManifest["manifest_firefox.json<br/>Firefox Config"]
        OperaManifest["manifest_opera.json<br/>Opera Config"]
    end
    
    Chrome --> ChromeManifest
    Firefox --> FirefoxManifest
    Opera --> OperaManifest
    
    ChromeManifest --> ServiceWorker
    FirefoxManifest --> BackgroundScript
    OperaManifest --> ServiceWorker
    
    BackgroundScript --> ContextMenu
    ServiceWorker --> ContextMenu
```

**Extension Runtime Architecture**

This diagram shows how CRX Viewer adapts to different browser environments through manifest-driven configuration and platform-specific runtime components.

Sources: [src/background.js:1-168](), [src/manifest.json:1-43]()

## 3.1. Multi-Browser Support

CRX Viewer maintains distinct manifest files and configuration strategies to support Chrome, Firefox, and Opera. Each platform configuration accommodates specific manifest versions (Manifest V3 for Chrome/Opera and Manifest V2 for Firefox) and varying permission requirements [src/manifest.json:1-43]().

For detailed information on manifest files, browser-specific configurations, permission models, and API differences, see [Multi-Browser Support](#3.1).

Sources: [src/manifest.json:1-43]()

## 3.2. Background Scripts and Extension Runtime

The extension runtime relies on background scripts and service workers to manage browser actions, context menus, and lifecycle events. In Chrome and Opera, a service worker (`service_worker.js`) handles background processes [src/manifest.json:8-10](), while Firefox utilizes background scripts and event pages [src/background.js:15-168]().

For detailed explanations of `background.js`, `service_worker.js`, and `bg-contextmenu.js` for managing page actions and context menus, see [Background Scripts and Extension Runtime](#3.2).

Sources: [src/background.js:1-168](), [src/manifest.json:8-10]()

## 3.3. Extension Popup Interface

User interactions with the browser toolbar trigger popup interfaces that allow users to download extensions and launch the viewer directly from browser action icons [src/manifest.json:11-18](). 

For detailed documentation on `popup.js` and `popup.html` functionality, see [Extension Popup Interface](#3.3).

Sources: [src/manifest.json:11-18]()

## 3.4. User Configuration System

CRX Viewer provides options pages (`options.html` and `options.js`) for users to customize extension behavior, such as controlling context menu visibility, action click behaviors, and storage preferences [src/background.js:32-33]().

For explanations of the options interface and preference management logic, see [User Configuration System](#3.4).

Sources: [src/background.js:32-33](), [src/manifest.json:24-27]()

---

# Page: Multi-Browser Support

# Multi-Browser Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chrome-platform-info.js](src/chrome-platform-info.js)
- [src/crxviewer.html](src/crxviewer.html)
- [src/manifest.json](src/manifest.json)
- [src/manifest_firefox.json](src/manifest_firefox.json)
- [src/manifest_opera.json](src/manifest_opera.json)

</details>



This document details the multi-browser support implementation in CRX Viewer, covering the manifest file configurations, permission models, and platform-specific adaptations for Chrome, Firefox, and Opera. The system maintains a single core codebase while generating browser-specific packages through distinct manifest configurations and compatibility shims.

For information about the background scripts that implement browser-specific functionality, see [Background Scripts and Extension Runtime](#3.2). For details about the build system that generates these configurations, see [Build System and Packaging](#5.1).

## Manifest Configuration Architecture

The CRX Viewer utilizes separate manifest files to target different browser platforms, each tailored to the specific extension architecture (Manifest V2 for Firefox, Manifest V3 for Chrome and Opera).

**Manifest File Structure and Code Entities**
```mermaid
graph TB
    subgraph "Source Manifests"
        ChromeManifest["manifest.json"]
        FirefoxManifest["manifest_firefox.json"]
        OperaManifest["manifest_opera.json"]
    end
    
    subgraph "Browser-Specific Entrypoints"
        ChromeWorker["service_worker.js"]
        FirefoxScripts["background.scripts[]"]
        OperaWorker["service_worker.js"]
    end
    
    subgraph "Shared Components"
        SharedIcons["icons/*.png"]
        SharedUI["popup.html / options.html"]
        PlatformInfo["chrome-platform-info.js"]
    end
    
    ChromeManifest --> ChromeWorker
    FirefoxManifest --> FirefoxScripts
    OperaManifest --> OperaWorker
    
    FirefoxScripts --> PlatformInfo
    
    ChromeManifest --> SharedIcons
    FirefoxManifest --> SharedIcons
    OperaManifest --> SharedIcons
    
    ChromeManifest --> SharedUI
    FirefoxManifest --> SharedUI
    OperaManifest --> SharedUI
```

Sources: [src/manifest.json:1-43](), [src/manifest_firefox.json:1-65](), [src/manifest_opera.json:1-42]()

## Browser-Specific Configuration Details

### Chrome Extension Configuration (`manifest.json`)

The Chrome manifest uses Manifest V3 with modern extension APIs and a background service worker.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `manifest_version` | `3` | Uses latest Chrome extension format [src/manifest.json:6]() |
| `minimum_chrome_version` | `"88"` | Ensures service worker support [src/manifest.json:7]() |
| `background.service_worker` | `"service_worker.js"` | Modern background execution context [src/manifest.json:8-10]() |
| `action` | Action object | Always visible toolbar button [src/manifest.json:11-18]() |
| `declarativeContent` | Permission | Dynamic page action behavior [src/manifest.json:33]() |

**Key Chrome-specific features:**
- Uses `action` instead of legacy browser actions [src/manifest.json:11-18]()
- Requires `declarativeContent` for state-dependent toolbar icon states [src/manifest.json:33]()
- Implements strict host permissions with optional broad access (`optional_host_permissions`) [src/manifest.json:35-41]()

Sources: [src/manifest.json:1-43]()

### Firefox Extension Configuration (`manifest_firefox.json`)

The Firefox manifest maintains Manifest V2 compatibility, utilizing traditional background scripts and page actions.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `manifest_version` | `2` | Firefox platform compatibility requirement [src/manifest_firefox.json:5]() |
| `browser_specific_settings.gecko.strict_min_version` | `"115.0"` | Minimum supported Firefox version [src/manifest_firefox.json:8]() |
| `browser_specific_settings.gecko.id` | `"crxviewer-firefox@robwu.nl"` | Extension UUID for AMO [src/manifest_firefox.json:9]() |
| `background.scripts` | Array of scripts | Traditional background execution context [src/manifest_firefox.json:15-21]() |
| `page_action` | Conditional UI | Contextual display via `show_matches` [src/manifest_firefox.json:24-44]() |

**Key Firefox-specific features:**
- Uses `page_action` with `show_matches` targeting extension store URLs (`chrome.google.com`, `addons.mozilla.org`, etc.) [src/manifest_firefox.json:24-44]()
- Loads platform detection helpers like `chrome-platform-info.js` directly into the background scope [src/manifest_firefox.json:17]()
- Broad permissions including `webRequest` and `webRequestBlocking` for interception [src/manifest_firefox.json:59-62]()

Sources: [src/manifest_firefox.json:1-65]()

### Opera Extension Configuration (`manifest_opera.json`)

The Opera manifest follows Manifest V3 with Opera-specific developer metadata and gallery host permissions.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `manifest_version` | `3` | Modern Opera extension format [src/manifest_opera.json:5]() |
| `minimum_opera_version` | `"74"` | Ensures compatibility [src/manifest_opera.json:6]() |
| `developer` | Developer info object | Opera store author metadata [src/manifest_opera.json:7-10]() |
| `host_permissions` | Extended list | Includes Opera add-ons gallery access [src/manifest_opera.json:35-40]() |

**Key Opera-specific features:**
- Includes `developer` metadata block [src/manifest_opera.json:7-10]()
- Explicit `host_permissions` entry for `*://addons.opera.com/*` [src/manifest_opera.json:38]()

Sources: [src/manifest_opera.json:1-42]()

## Permission Model Comparison

**Permission Architecture Overview**
```mermaid
graph TB
    subgraph "Core Permissions"
        CorePerms["tabs<br/>storage<br/>contextMenus<br/>downloads"]
    end
    
    subgraph "Chrome Permissions"
        ChromePerms["declarativeContent<br/>host_permissions: clients2.google.com<br/>optional_host_permissions: *://*/*"]
    end
    
    subgraph "Firefox Permissions"
        FirefoxPerms["alarms<br/>cookies<br/>webRequest<br/>webRequestBlocking<br/>*://*/* (full permission)"]
    end
    
    subgraph "Opera Permissions"
        OperaPerms["declarativeContent<br/>host_permissions: addons.opera.com & clients2<br/>*://*/*"]
    end
    
    CorePerms --> ChromePerms
    CorePerms --> FirefoxPerms
    CorePerms --> OperaPerms
```

Sources: [src/manifest.json:28-41](), [src/manifest_firefox.json:54-64](), [src/manifest_opera.json:28-41]()

| Permission | Chrome | Firefox | Opera | Purpose |
|------------|--------|---------|-------|---------|
| `tabs` | ✓ | ✓ | ✓ | Access tab metadata and URLs [src/manifest.json:29](), [src/manifest_firefox.json:55](), [src/manifest_opera.json:29]() |
| `storage` | ✓ | ✓ | ✓ | Persist user preferences [src/manifest.json:30](), [src/manifest_firefox.json:56](), [src/manifest_opera.json:30]() |
| `contextMenus` | ✓ | ✓ | ✓ | Right-click action integration [src/manifest.json:31](), [src/manifest_firefox.json:57](), [src/manifest_opera.json:31]() |
| `downloads` | ✓ | ✓ | ✓ | Handle extension package downloads [src/manifest.json:32](), [src/manifest_firefox.json:58](), [src/manifest_opera.json:32]() |
| `declarativeContent` | ✓ | ✗ | ✓ | Trigger page actions conditionally [src/manifest.json:33](), [src/manifest_opera.json:33]() |
| `alarms` | ✗ | ✓ | ✗ | Background timer management in Firefox [src/manifest_firefox.json:59]() |
| `cookies` | ✗ | ✓ | ✗ | Cookie access for cross-origin fetches [src/manifest_firefox.json:60]() |
| `webRequest` / `webRequestBlocking` | ✗ | ✓ | ✗ | Inspect and block HTTP transactions [src/manifest_firefox.json:61-62]() |

Sources: [src/manifest.json:28-34](), [src/manifest_firefox.json:54-64](), [src/manifest_opera.json:28-34]()

## Background Script Architecture and Runtime Adaptation

The extension runtime environment requires different setup routines for MV2 (Firefox) versus MV3 (Chrome/Opera). 

**Background Execution Flow**
```mermaid
graph LR
    subgraph "Firefox Background Scripts [src/manifest_firefox.json]"
        CP["chrome-platform-info.js"] --> CW["cws_pattern.js"]
        CW --> BG["background.js"]
        BG --> CM["bg-contextmenu.js"]
    end
    
    subgraph "Chrome/Opera Service Worker [src/manifest.json]"
        SW["service_worker.js"]
    end
    
    CP -.-> Init["Runtime Initialization"]
    SW -.-> Init
```

Sources: [src/manifest.json:8-10](), [src/manifest_firefox.json:15-21](), [src/chrome-platform-info.js:1-53]()

Platform information utilities (`chrome-platform-info.js`) handle discrepancies between native `chrome.runtime.getPlatformInfo` availability across engines by falling back to user-agent parsing via `getPlatformInfoFallback()` if necessary [src/chrome-platform-info.js:35-67]().

Sources: [src/chrome-platform-info.js:1-125]()

## Host Permission Strategies

Different browsers demand distinct permission boundaries:

- **Chrome:** Employs minimal default host permissions restricted to CRX download endpoints (`*://clients2.google.com/...`), relying on `optional_host_permissions` (`*://*/*`) for broad source viewing on-demand [src/manifest.json:35-41]().
- **Firefox:** Requires full host access (`*://*/*`) alongside `webRequest` permissions to operate effectively across diverse addon galleries and custom URLs [src/manifest_firefox.json:59-64]().
- **Opera:** Mandates required host permissions for both Google update endpoints and Opera extensions (`*://addons.opera.com/*`) plus general wildcards [src/manifest_opera.json:35-40]().

Sources: [src/manifest.json:35-42](), [src/manifest_firefox.json:54-64](), [src/manifest_opera.json:35-42]()

---

# Page: Background Scripts and Extension Runtime

# Background Scripts and Extension Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background.js](src/background.js)
- [src/bg-contextmenu.js](src/bg-contextmenu.js)
- [src/service_worker.js](src/service_worker.js)

</details>



This document covers the background script system that manages the CRX Viewer extension's runtime behavior across different browsers. The background scripts handle page action visibility, context menu creation, platform detection, and extension lifecycle events. For information about the user-facing popup interface, see [Extension Popup Interface](#3.3). For details about user configuration settings, see [User Configuration System](#3.4).

## Architecture Overview

The background script system consists of several core components orchestrated via `src/service_worker.js` [src/service_worker.js:1-9]() in MV3 environments or loaded as event/background pages in MV2 environments. These components include `src/background.js` for page action handling and blob downloads [src/background.js:1-168](), `src/bg-contextmenu.js` for context menu management [src/bg-contextmenu.js:1-155](), and `src/chrome-platform-info.js` for platform detection.

**Background Script Architecture (Code Entity Mapping)**
```mermaid
graph TB
    subgraph "Code Entity Space: Background Modules"
        ServiceWorker["src/service_worker.js"] --> BackgroundJS["src/background.js"]
        ServiceWorker --> ContextMenuJS["src/bg-contextmenu.js"]
        ServiceWorker --> PlatformInfo["src/chrome-platform-info.js"]
    end
    
    subgraph "Core Functions & Handlers"
        BackgroundJS --> TabCheck["tabsOnUpdatedCheckPageAction()"]
        BackgroundJS --> ToggleAction["togglePageAction()"]
        ContextMenuJS --> MenuCheck["isMenuRegistrationCompleted()"]
        ContextMenuJS --> ContextClick["contextMenusOnClicked()"]
    end
    
    subgraph "Browser Extension APIs"
        TabCheck --> TabsAPI["chrome.tabs.onUpdated"]
        ToggleAction --> StorageAPI["chrome.storage.sync / session"]
        MenuCheck --> MenuAPI["chrome.contextMenus"]
    end
```

Sources: [src/background.js:1-168](), [src/bg-contextmenu.js:1-155](), [src/service_worker.js:1-9]()

## Page Action Management System

The page action system provides contextual button visibility on extension store pages, with specialized implementations across browser engines.

### Firefox Page Action Implementation

In Firefox, dynamic handling is required due to event page and API constraints [src/background.js:27-167]().

**Firefox Page Action Flow**
```mermaid
flowchart TD
    StartBG["Extension Startup"] --> RegisterListener["registerTabsOnUpdatedForPageAction()"]
    RegisterListener --> CheckUserPref["storage.sync.get showPageAction"]
    
    CheckUserPref --> EnabledCheck{"showPageAction enabled?"}
    
    EnabledCheck -->|true| UnregisterListener["unregisterTabsOnUpdatedForPageAction()"]
    EnabledCheck -->|false| KeepListener["Keep tabs.onUpdated listener"]
    
    TabUpdate["tabs.onUpdated event"] --> ShowCheck["tabsOnUpdatedCheckPageAction()"]
    ShowCheck --> URLMatch["showPageActionIfNeeded(tab)"]
    
    URLMatch --> PatternTest{"URL matches patterns?"}
    PatternTest -->|true| ShowAction["pageAction.show(tabId)"]
    PatternTest -->|false| HideAction["pageAction.hide(tabId)"]
```

| Challenge | Solution | Code Reference |
|-----------|----------|----------------|
| Event page persistence | Use `runtime.onSuspend` and `alarms.onAlarm` for wakeup | [src/background.js:90-114]() |
| Dynamic vs static match | Toggle `tabs.onUpdated` listener depending on pref | [src/background.js:116-151]() |
| Session state tracking | Use `storage.session` when available | [src/background.js:138-150]() |
| Tab state synchronization | Track `tabIdsBeforePageActionPrefRead` | [src/background.js:56-123]() |

Sources: [src/background.js:27-168]()

## Context Menu System

The context menu system (`src/bg-contextmenu.js`) provides right-click integration for viewing extension source code across various contexts [src/bg-contextmenu.js:1-155]().

**Context Menu Code Entities**
```mermaid
graph TB
    subgraph "Initialization and Persistence"
        Start["Startup"] --> IsReg["isMenuRegistrationCompleted()"]
        IsReg -->|False| RemoveAll["chrome.contextMenus.removeAll()"]
        RemoveAll --> CheckPref["checkContextMenuPref()"]
        CheckPref --> MarkReg["markMenuRegistrationCompleted()"]
    end
    
    subgraph "Dynamic Updates"
        StorageChange["chrome.storage.onChanged"] --> HandleChange["Update link menu & actions"]
        HandleChange --> UpdateMenu["updateLinkMenu()"]
    end
```

### Menu Persistence Strategy

To avoid redundant `contextMenus.create` calls across browser restarts and session changes while mitigating known platform bugs, `src/bg-contextmenu.js` uses a dummy menu item verification pattern [src/bg-contextmenu.js:77-120]().

- `isMenuRegistrationCompleted(callback)` checks if the dummy item exists via `chrome.contextMenus.update` [src/bg-contextmenu.js:78-107]().
- `markMenuRegistrationCompleted()` creates an invisible dummy menu item (`MENU_ID_DUMMY_NEVER_SHOWN`) [src/bg-contextmenu.js:108-120]().

Sources: [src/bg-contextmenu.js:38-146]()

## Extension Lifecycle Management

Background processes handle installation, startup, suspension, and storage changes.

| Event | Purpose | Code Reference |
|-------|---------|----------------|
| `storage.onChanged` | Toggle page actions and update context menus dynamically | [src/background.js:148](), [src/bg-contextmenu.js:38-60]() |
| `runtime.onSuspend` | Schedule wakeup alarm for event page persistence in Firefox | [src/background.js:90-105]() |
| `alarms.onAlarm` | Wake up event page to keep `tabs.onUpdated` listener active | [src/background.js:107-114]() |

Sources: [src/background.js:27-114](), [src/bg-contextmenu.js:38-60]()

---

# Page: Extension Popup Interface

# Extension Popup Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/domain-fronter.js](src/domain-fronter.js)
- [src/lib/crx-to-zip.js](src/lib/crx-to-zip.js)
- [src/popup.html](src/popup.html)
- [src/popup.js](src/popup.js)

</details>



## Purpose and Scope

This document covers the popup interface system that provides direct user interaction with the CRX Viewer extension through the browser toolbar. The popup serves as the primary entry point for downloading extensions and launching the source code viewer from extension store pages.

For information about the broader extension runtime system, see [Background Scripts and Extension Runtime](#3.2). For details about user configuration options that affect popup behavior, see [User Configuration System](#3.4).

Sources: [src/popup.js:1-62]()

## Popup Interface Architecture

The popup interface is implemented as a browser extension popup (`src/popup.html`) that appears when users click the extension icon in their browser toolbar [src/popup.html:1-62](). The system automatically detects whether the current tab contains a supported extension store URL and provides appropriate actions via `src/popup.js`.

```mermaid
graph TB
    subgraph "BrowserContext"
        Toolbar["BrowserToolbarIcon"]
        ActiveTab["CurrentActiveTab"]
        ExtensionAPI["ExtensionAPIs"]
    end
    
    subgraph "PopupInterface"
        PopupWindow["PopupWindow"]
        InitFunction["initialize()"]
        ReadySystem["ready() / ready2()"]
        UIButtons["UIActionButtons"]
    end
    
    subgraph "ActionHandlers"
        DownloadHandler["doDownload()"]
        ViewSourceHandler["doViewSource()"]
        InstallHandler["doInstall()"]
    end
    
    subgraph "BackendIntegration"
        URLProcessor["get_crx_url()"]
        CRXProcessor["openCRXasZip()"]
        TabManager["chrome.tabs"]
        DownloadManager["XMLHttpRequest"]
    end
    
    Toolbar --> PopupWindow
    ActiveTab --> InitFunction
    ExtensionAPI --> InitFunction
    
    PopupWindow --> InitFunction
    InitFunction --> ReadySystem
    ReadySystem --> UIButtons
    
    UIButtons --> DownloadHandler
    UIButtons --> ViewSourceHandler
    UIButtons --> InstallHandler
    
    DownloadHandler --> CRXProcessor
    ViewSourceHandler --> TabManager
    InstallHandler --> DownloadManager
    
    InitFunction --> URLProcessor
    URLProcessor --> CRXProcessor
```

**Popup Interface System Overview**

Sources: [src/popup.js:1-202](), [src/popup.html:1-62]()

## Initialization and URL Validation

The popup initialization process validates the current tab's URL and determines available actions. The system uses asynchronous coordination between platform detection and tab querying to ensure proper setup [src/popup.js:21-62]().

| Phase | Function | Purpose |
|-------|----------|---------|
| Platform Detection | `getPlatformInfoAsync()` | Loads browser-specific platform information [src/popup.js:24-28]() |
| Tab Query | `chrome.tabs.query()` | Gets current active tab URL [src/popup.js:31-35]() |
| URL Processing | `get_crx_url()` | Converts store URL to CRX download URL [src/popup.js:37]() |
| Validation | `can_viewsource_crx_url()` | Checks if URL is supported [src/popup.js:39]() |
| Storage Sync | `chrome.storage.sync.get()` | Loads user preferences [src/popup.js:53-61]() |

```mermaid
sequenceDiagram
    participant User
    participant PopupWindow as "popup.js"
    participant TabAPI as "chrome.tabs"
    participant StorageAPI as "chrome.storage"
    participant URLProcessor as "get_crx_url()"
    
    User->>PopupWindow: "Click extension icon"
    PopupWindow->>PopupWindow: "initialize()"
    PopupWindow->>TabAPI: "query active tab"
    PopupWindow->>StorageAPI: "get user preferences"
    
    TabAPI-->>PopupWindow: "cws_url"
    PopupWindow->>URLProcessor: "process store URL"
    URLProcessor-->>PopupWindow: "crx_url, filename"
    
    PopupWindow->>PopupWindow: "can_viewsource_crx_url()"
    alt Valid extension URL
        PopupWindow->>PopupWindow: "ready()"
        StorageAPI-->>PopupWindow: "actionClickAction setting"
        PopupWindow->>PopupWindow: "ready2()"
        PopupWindow->>User: "Show popup interface"
    else Invalid URL
        PopupWindow->>PopupWindow: "hide/disable extension"
        PopupWindow->>PopupWindow: "window.close()"
    end
```

**Popup Initialization Sequence**

The initialization process coordinates multiple asynchronous operations through the `initialize()` function [src/popup.js:21-62](). The system validates URLs using the `can_viewsource_crx_url()` function and automatically closes the popup if the current tab doesn't contain a supported extension store URL [src/popup.js:39-47]().

Sources: [src/popup.js:21-62](), [src/popup.js:39-47]()

## Action Button System

The popup provides three primary actions depending on the browser platform and user configuration [src/popup.html:45-51](). Each action is handled by a dedicated function that manages the complete workflow from user interaction to completion [src/popup.js:134-185]().

```mermaid
graph LR
    subgraph "UserActions"
        DownloadBtn["DownloadButton"]
        ViewSourceBtn["ViewSourceButton"]
        InstallBtn["InstallAsNEXButton"]
    end
    
    subgraph "ActionHandlers"
        DoDownload["doDownload()"]
        DoViewSource["doViewSource()"]
        DoInstall["doInstall()"]
    end
    
    subgraph "ProcessingPipeline"
        CRXProcessor["openCRXasZip()"]
        ProgressHandler["onXHRprogress()"]
        DownloadTrigger["tryTriggerDownload()"]
        TabCreator["chrome.tabs.create()"]
    end
    
    DownloadBtn --> DoDownload
    ViewSourceBtn --> DoViewSource
    InstallBtn --> DoInstall
    
    DoDownload --> CRXProcessor
    DoDownload --> ProgressHandler
    CRXProcessor --> DownloadTrigger
    
    DoViewSource --> TabCreator
    DoInstall --> DownloadTrigger
    
    ProgressHandler --> DownloadBtn
    ProgressHandler --> InstallBtn
```

**Action Button Processing Flow**

### Download Action

The download action converts the extension to ZIP format and triggers a browser download. The process includes progress tracking and error handling:

- Prevents duplicate downloads with the `hasDownloadedOnce` flag [src/popup.js:133-138]()
- Uses `openCRXasZip()` to process the CRX file [src/popup.js:139-146]()
- Displays progress indicators during download via `onXHRprogress()` [src/popup.js:146](), [src/popup.js:170-182]()

### View Source Action

The view source action opens the main CRX Viewer interface in a new browser tab:

- Queries the last focused window tab [src/popup.js:150-154]()
- Creates a new tab with `crxviewer.html` URL and encoded query parameters (`crx`, `zipname`) [src/popup.js:156-158]()
- Positions the new tab adjacent to the current tab and closes the popup [src/popup.js:160-166]()

### Opera Install Action

Opera-specific functionality allows installing extensions directly as `.nex` files [src/popup.html:50-52](), [src/popup.js:185-202]():

- Replaces `.zip` extension with `.nex` in the filename [src/popup.js:186]()
- Fetches the CRX file via `XMLHttpRequest` with `responseType = 'blob'` [src/popup.js:192-194]()
- Tracks download progress using `onXHRprogress()` [src/popup.js:195]()

Sources: [src/popup.js:134-202](), [src/popup.html:45-52]()

## User Preference Integration

The popup system integrates with user preferences to support different default behaviors when the extension icon is clicked [src/popup.js:53-61](). This allows users to customize whether the popup appears or if a specific action executes immediately [src/popup.js:72-81]().

| Setting Value | Behavior | Implementation |
|---------------|----------|----------------|
| `popup` | Show popup interface | Default behavior, keeps popup open [src/popup.js:73-75]() |
| `download` | Immediate download | Calls `doDownload()` automatically [src/popup.js:76-77]() |
| `view-source` | Open viewer directly | Calls `doViewSource()` automatically [src/popup.js:78-80]() |

The preference system uses Chrome's storage sync API to maintain settings across browser sessions and devices [src/popup.js:53-61](). The `gActionClickAction` variable stores the current setting [src/popup.js:17](), which is loaded during initialization [src/popup.js:53-61]() and applied in the `ready2()` function [src/popup.js:72-83]().

```mermaid
flowchart TD
    UserClick["UserClicksExtensionIcon"] --> LoadPrefs["LoadChromeStorageSync"]
    LoadPrefs --> CheckAction{"gActionClickActionValue"}
    
    CheckAction -->|"popup"| ShowPopup["DisplayPopupInterface"]
    CheckAction -->|"download"| AutoDownload["doDownload()"]
    CheckAction -->|"view-source"| AutoViewSource["doViewSource()"]
    
    ShowPopup --> UserChoice["UserSelectsAction"]
    UserChoice --> ManualAction["ExecuteSelectedAction"]
    
    AutoDownload --> DownloadComplete["DownloadAndClose"]
    AutoViewSource --> ViewerOpen["OpenViewerAndClose"]
```

**User Preference Flow**

Sources: [src/popup.js:17](), [src/popup.js:53-61](), [src/popup.js:72-81]()

## Browser Platform Differences

The popup system handles platform-specific differences through conditional compilation directives (`#if FIREFOX`, `#if OPERA`) and API variations [src/popup.js:40-44](), [src/popup.js:67-69](), [src/popup.js:162-164]().

### Chrome and Opera

- Uses `chrome.action.disable()` for action management [src/popup.js:43]()
- Opera includes additional `.nex` installation support via conditional DOM elements and `doInstall()` [src/popup.html:50-52](), [src/popup.js:185-202]()

### Firefox

- Uses `chrome.pageAction.hide()` with contextual display [src/popup.js:40-44]()
- Maintains `cookieStoreId` context for new tabs in `doViewSource()` [src/popup.js:162-164]()
- Injects `domain-fronter.js` script to handle restricted Mozilla domain downloads [src/popup.html:53-55]()

The platform detection system coordinates with `getPlatformInfoAsync()` to ensure proper API usage across different browser environments [src/popup.js:24-28]().

Sources: [src/popup.js:40-44](), [src/popup.js:67-69](), [src/popup.js:162-164](), [src/popup.html:50-55]()

## Error Handling and Progress Feedback

The popup system provides comprehensive error handling and user feedback throughout the extension processing workflow [src/popup.js:115-149]().

### Progress Tracking

The `onXHRprogress()` function creates dynamic progress bars for download and installation operations:

- Checks for an existing `<progress>` element or creates one dynamically [src/popup.js:170-175]()
- Updates progress based on `lengthComputable` XHR events (`loaded` / `total`) [src/popup.js:176-181]()

### Error Management

Error conditions are handled through callback functions and custom dialog alerts:

- Network or processing errors invoke `alert()` with detailed exception text [src/popup.js:115-132](), [src/popup.js:141-146]()
- Invalid URLs automatically close the popup and disable the action [src/popup.js:39-47]()
- Host permission prompts handle missing `http(s)` origins via `showPermissionPrompt()` [src/popup.js:84-114]()

Sources: [src/popup.js:39-47](), [src/popup.js:84-132](), [src/popup.js:170-182]()

---

# Page: User Configuration System

# User Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/options.html](src/options.html)
- [src/options.js](src/options.js)

</details>



## Purpose and Scope

The User Configuration System manages user preferences for the CRX Viewer browser extension through a dedicated options page interface (`src/options.html` and `src/options.js`). This system controls context menu visibility, custom URL patterns, optional permissions (such as all-URL access in Chrome), and browser-specific features like Firefox page actions. Configuration data is persisted and synchronized using browser storage APIs.

For information about how these configuration settings affect background script behavior, see [Background Scripts and Extension Runtime](#3.2). For details on the extension popup interface, see [Extension Popup Interface](#3.3).

## Configuration Storage Architecture

```mermaid
graph TB
    subgraph "Storage Layer"
        StorageSync["chrome.storage.sync API"]
    end
    
    subgraph "Configuration Keys"
        ShowContextMenu["showContextMenu: boolean"]
        ContextMenuPatterns["contextmenuPatterns: string[]"]  
        ShowPageAction["showPageAction: boolean (Firefox only)"]
    end
    
    subgraph "Options Interface"
        OptionsHTML["src/options.html"]
        OptionsJS["src/options.js"]
    end
    
    subgraph "Background Integration"
        BackgroundJS["background.js"]
        ContextMenuHandler["chrome.contextMenus API"]
        PageActionHandler["chrome.pageAction API"]
    end
    
    OptionsJS --> StorageSync
    StorageSync --> ShowContextMenu
    StorageSync --> ContextMenuPatterns
    StorageSync --> ShowPageAction
    
    OptionsHTML --> OptionsJS
    OptionsJS --> ShowContextMenu
    OptionsJS --> ContextMenuPatterns
    OptionsJS --> ShowPageAction
    
    BackgroundJS --> StorageSync
    ShowContextMenu --> ContextMenuHandler
    ContextMenuPatterns --> ContextMenuHandler
    ShowPageAction --> PageActionHandler
```

**Configuration Storage Architecture**: Shows how user preferences are stored using `chrome.storage.sync` and accessed by both the options interface and background scripts.

Sources: [src/options.js:36](), [src/options.js:78-91](), [src/options.html:67-72]()

## User Interface Components

The options interface consists of several interactive elements that allow users to configure extension behavior:

| Component | Element ID | Purpose | Storage Key |
|-----------|-----------|---------|-------------|
| Optional Permissions Checkbox (Chrome) | `hasAccessToAllURLs` | Request optional host permissions (`*://*/*`) | N/A (`chrome.permissions`) |
| Context Menu Checkbox | `contextmenu` | Enable/disable context menu items | `showContextMenu` |
| URL Patterns Textarea | `contextmenuPatterns` | Define custom URL patterns for context menu | `contextmenuPatterns` |
| Pattern Validation Output | `contextmenuPatternsOutput` | Display validation results and errors | N/A |
| Page Action Checkbox (Firefox) | `pageaction` | Control Firefox page action visibility | `showPageAction` |

```mermaid
graph LR
    subgraph "DOM Elements"
        PermissionCheckbox["#hasAccessToAllURLs checkbox"]
        ContextMenuCheckbox["#contextmenu checkbox"]
        ContextMenuPatterns["#contextmenuPatterns textarea"]
        PageActionCheckbox["#pageaction checkbox"]
    end
    
    subgraph "Event Handlers"
        OnChangePermission["hasAccessToAllURLs.onchange"]
        OnChangeContextMenu["contextmenu.onchange"]
        OnInputPatterns["contextmenuPatternsInput.oninput"]
        OnChangePageAction["pageaction.onchange"]
    end
    
    subgraph "Storage & Permissions Operations"
        RequestPermission["chrome.permissions.request()"]
        SetShowContextMenu["storageArea.set({showContextMenu})"]
        SetContextMenuPatterns["storageArea.set({contextmenuPatterns})"]
        SetShowPageAction["storageArea.set({showPageAction})"]
    end
    
    PermissionCheckbox --> OnChangePermission
    ContextMenuCheckbox --> OnChangeContextMenu
    ContextMenuPatterns --> OnInputPatterns
    PageActionCheckbox --> OnChangePageAction
    
    OnChangePermission --> RequestPermission
    OnChangeContextMenu --> SetShowContextMenu
    OnInputPatterns --> SetContextMenuPatterns
    OnChangePageAction --> SetShowPageAction
```

**Options Interface Event Flow**: Demonstrates how user interactions with DOM elements trigger storage or permission operations through event handlers.

Sources: [src/options.js:25-33](), [src/options.js:38-41](), [src/options.js:43-76](), [src/options.js:94-96](), [src/options.html:51-72]()

## URL Pattern Validation System

The system includes validation logic for custom URL patterns that users can define for context menu activation [src/options.js:43-76]():

```mermaid
flowchart TD
    UserInput["User types in #contextmenuPatterns textarea"]
    --> OnInput["contextmenuPatternsInput.oninput event"]
    
    OnInput --> SplitLines["Split input by newlines"]
    SplitLines --> ProcessLine["Process each line with .trim()"]
    
    ProcessLine --> EmptyCheck{"Is line empty?"}
    EmptyCheck -->|Yes| NextLine["Continue to next line"]
    EmptyCheck -->|No| RegexValidation["Validate with regex pattern"]
    
    RegexValidation --> RegexCheck{"/^(\*|https?|ftp|file|data):\/\/\*?[^/*]*\/.test(line)"}
    RegexCheck -->|Valid| AddPattern["Add to patterns array"]
    RegexCheck -->|Invalid| SetError["Set errorMsg with line number"]
    
    AddPattern --> NextLine
    SetError --> DisplayError["Display error in #contextmenuPatternsOutput"]
    NextLine --> MoreLines{"More lines?"}
    MoreLines -->|Yes| ProcessLine
    MoreLines -->|No| SavePatterns["storageArea.set({contextmenuPatterns})"]
    
    SavePatterns --> DisplaySuccess["Display success message with pattern count"]
```

**URL Pattern Validation Flow**: Shows the validation logic that ensures user-provided URL patterns conform to the required format.

The validation regex `/^(\*|https?|ftp|file|data):\/\/\*?[^/*]*\//` enforces these rules:
- Must start with a valid protocol (`*`, `http`, `https`, `ftp`, `file`, or `data`)
- May contain at most one `*` wildcard as a subdomain
- Can contain any number of `*` wildcards in the path portion

Sources: [src/options.js:43-76](), [src/options.html:37-46]()

## Cross-Browser Configuration Differences

The configuration system adapts to different browser capabilities using preprocessor conditional blocks (`<!--#if CHROME-->` and `<!--#if FIREFOX-->`):

```mermaid
graph TB
    subgraph "Common Configuration"
        CommonShowContextMenu["showContextMenu setting"]
        CommonContextMenuPatterns["contextmenuPatterns setting"]
    end
    
    subgraph "Chrome-Specific Configuration"
        ChromePermission["hasAccessToAllURLs / chrome.permissions"]
        ChromeConditional["<!--#if CHROME--> preprocessing"]
    end
    
    subgraph "Firefox-Specific Configuration"
        FirefoxPageAction["showPageAction setting"]
        FirefoxOnlyHTML["#pageaction-wrapper element"]
        FirefoxConditional["<!--#if FIREFOX--> preprocessing"]
    end
    
    subgraph "Storage Initialization"
        GetDefaults["storageArea.get() with defaults"]
        CommonDefaults["showContextMenu: true, contextmenuPatterns: []"]
        FirefoxDefaults["showPageAction: true (Firefox only)"]
    end
    
    CommonShowContextMenu --> GetDefaults
    CommonContextMenuPatterns --> GetDefaults
    ChromePermission --> ChromeConditional
    FirefoxPageAction --> FirefoxOnlyHTML
    FirefoxConditional --> FirefoxPageAction
    
    GetDefaults --> CommonDefaults
    GetDefaults --> FirefoxDefaults
```

**Browser-Specific Configuration**: Illustrates how the system includes browser-specific options (optional permissions for Chrome, page actions for Firefox) while maintaining common settings across all targets.

Sources: [src/options.html:50-56](), [src/options.html:67-72](), [src/options.js:11-34](), [src/options.js:78-91]()

## Integration with Extension Runtime

The configuration system integrates with background scripts and runtime listeners through shared storage access and permission changes:

```mermaid
sequenceDiagram
    participant User
    participant OptionsPage as "options.js"
    participant StorageSync as "chrome.storage.sync"
    participant RuntimeAPI as "chrome.storage.onChanged"
    participant BackgroundScript as "background.js / bg-contextmenu.js"
    
    User->>OptionsPage: Toggle context menu checkbox or change page action
    OptionsPage->>StorageSync: set({showContextMenu / showPageAction})
    StorageSync->>RuntimeAPI: storage.onChanged event
    RuntimeAPI->>BackgroundScript: Notify listeners of updated settings
    
    User->>OptionsPage: Toggle all-URLs permission (Chrome)
    OptionsPage->>OptionsPage: chrome.permissions.request() / remove()
    Note over OptionsPage,BackgroundScript: Updates permission state dynamically
```

**Configuration-Runtime Integration**: Shows how option changes propagate from the user interface to active extension functionality via `chrome.storage.sync` and `chrome.storage.onChanged`.

Sources: [src/options.js:25-33](), [src/options.js:38-41](), [src/options.js:98-103]()

## Options Page Behavior

The options page supports both embedded (`#optionsV2`) and standalone viewing modes:

```mermaid
graph TD
    OptionsPageLoad["options.html loads"]
    --> CheckHash{"location.hash === '#optionsV2'?"}
    
    CheckHash -->|Yes| EmbeddedMode["Embedded options mode"]
    CheckHash -->|No| StandaloneMode["Standalone options mode"]
    
    EmbeddedMode --> KeepBase["Keep <base target='_blank'> element"]
    StandaloneMode --> RemoveBase["Remove base element - links open in same tab"]
    
    KeepBase --> InitializeOptions["Initialize option values from storage"]
    RemoveBase --> InitializeOptions
    
    InitializeOptions --> LoadStorageDefaults["storageArea.get() with default values"]
    LoadStorageDefaults --> SetFormValues["Set checkbox and textarea values"]
```

**Options Page Initialization**: Shows how the page adapts its behavior based on how it is opened (embedded vs. standalone).

Sources: [src/options.html:10-11](), [src/options.js:78-91](), [src/options.js:106-109]()

---

# Page: File Processing Pipeline

# File Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/domain-fronter.js](src/domain-fronter.js)
- [src/lib/crx-to-zip.js](src/lib/crx-to-zip.js)
- [src/lib/zip.js/deflate.js](src/lib/zip.js/deflate.js)
- [src/lib/zip.js/inflate.js](src/lib/zip.js/inflate.js)
- [src/lib/zip.js/z-worker.js](src/lib/zip.js/z-worker.js)
- [src/lib/zip.js/zip.js](src/lib/zip.js/zip.js)
- [src/popup.html](src/popup.html)

</details>



This page documents the system for converting, parsing, and processing extension files from CRX format through to displayable content. The pipeline encompasses format conversion, archive extraction, domain-fronted network retrieval, code formatting, syntax highlighting, and cryptographic signature verification. 

As a parent page, this section provides a high-level overview of the pipeline architecture. For implementation specifics, refer to the child pages:
- [CRX and Archive Processing](#4.1)
- [Code Formatting and Syntax Highlighting](#4.2)
- [Cryptographic Operations and Certificate Parsing](#4.3)

For information about the main viewer interface and content rendering, see [Main Viewer Application](#2.1). For details about browser extension integration points, see [Browser Extension System](#3).

## Pipeline Architecture Overview

The file processing pipeline transforms extension files from raw network inputs or local file drops into an interactive, syntax-highlighted file tree structure. The workflow coordinates network routing, binary structure parsing, archive inflation, and text processing.

**File Processing Pipeline Code Entity Flow**

```mermaid
flowchart TD
    Start[""User Input / URL Retrieval""] --> DomainFronter[""DomainFronter.modifyBeforeRequest() (src/domain-fronter.js:47-58)""]
    DomainFronter --> CRXtoZIP[""CRXtoZIP() (src/lib/crx-to-zip.js:16-93)""]
    CRXtoZIP --> ZipReader[""zip.createReader() (src/lib/zip.js/zip.js)""]
    ZipReader --> ArchiveExtract[""Archive Extraction & Inflation (src/lib/zip.js/inflate.js)""]
    ArchiveExtract --> CodeFormatting[""Code Beautification & Highlighting""]
    CodeFormatting --> CryptoVerify[""COSE & ASN.1 Verification""]
```
Sources: [src/lib/crx-to-zip.js:16-93](), [src/domain-fronter.js:47-58](), [src/lib/zip.js/zip.js:1-50]()

## Sub-Topics and Pipeline Modules

The pipeline is modularized into distinct subsystems responsible for file ingestion, text transformation, and security verification.

### CRX and Archive Processing

The ingestion phase handles raw extension inputs (CRX v2, CRX v3, or ZIP archives). It validates headers, calculates binary offsets, extracts embedded public keys via protocol buffer parsing, and extracts archive entries using `zip.js`. Network access restrictions on Mozilla domains are resolved via domain fronting.

For deep technical details on header parsing, version detection, and archive extraction, see [CRX and Archive Processing](#4.1).

**CRX Conversion and Extraction Modules**

```mermaid
graph TB
    subgraph "Ingestion Layer"
        Popup["popup.html / popup.js"]
        DomainFronter[""DomainFronter (src/domain-fronter.js:31-141)""]
    end
    
    subgraph "Parser Layer"
        CRXtoZIP[""CRXtoZIP (src/lib/crx-to-zip.js:16-93)""]
        GetProto[""getPublicKeyFromProtoBuf (src/lib/crx-to-zip.js:109-209)""]
    end
    
    subgraph "Extraction Layer"
        ZipReader[""zip.createReader (src/lib/zip.js/zip.js:931-936)""]
        Inflater[""Inflater (src/lib/zip.js/inflate.js:1-50)""]
    end
    
    Popup --> DomainFronter
    DomainFronter --> CRXtoZIP
    CRXtoZIP --> GetProto
    CRXtoZIP --> ZipReader
    ZipReader --> Inflater
```
Sources: [src/lib/crx-to-zip.js:16-209](), [src/domain-fronter.js:31-141](), [src/lib/zip.js/zip.js:931-936]()

### Code Formatting and Syntax Highlighting

Once archive files are extracted into memory, source code files (such as JavaScript, JSON, CSS, and HTML) are processed to improve readability. The viewer utilizes dedicated formatting modules and Web Workers to run syntax highlighting asynchronously without locking the main thread.

For detailed documentation on the beautification system and Prism-based highlighting pipelines, see [Code Formatting and Syntax Highlighting](#4.2).

Sources: [src/lib/zip.js/z-worker.js:1-51]()

### Cryptographic Operations and Certificate Parsing

To ensure extension integrity and inspect signing metadata, the pipeline parses cryptographic signatures (such as COSE structures in modern packages) and ASN.1-encoded certificates. Hash utilities (`sha256.js`, `spark-md5.js`) compute identifiers and verify public keys against extension IDs.

For complete coverage of COSE parsing, certificate structures, and cryptographic hash utilities, see [Cryptographic Operations and Certificate Parsing](#4.3).

Sources: [src/lib/crx-to-zip.js:9-10](), [src/popup.html:56]()

---

# Page: CRX and Archive Processing

# CRX and Archive Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/domain-fronter.js](src/domain-fronter.js)
- [src/lib/crx-to-zip.js](src/lib/crx-to-zip.js)
- [src/lib/zip.js/deflate.js](src/lib/zip.js/deflate.js)
- [src/lib/zip.js/inflate.js](src/lib/zip.js/inflate.js)
- [src/lib/zip.js/mime-types.js](src/lib/zip.js/mime-types.js)
- [src/lib/zip.js/z-worker.js](src/lib/zip.js/z-worker.js)
- [src/lib/zip.js/zip.js](src/lib/zip.js/zip.js)
- [src/popup.html](src/popup.html)

</details>



This document details the file processing pipeline that handles Chrome Extension (`.crx`), Opera extension (`.nex`), and Mozilla XPI/ZIP files within CRX Viewer. The architecture converts extension containers into standard ZIP archives, manages cross-origin network access via domain fronting to bypass restrictions on extension marketplaces, and utilizes the `zip.js` library for archive parsing and extraction.

## Processing Pipeline Overview

The extension ingestion and processing pipeline transforms remote or local extension files into extractable ZIP streams.

### High-Level Processing Flow

```mermaid
flowchart TD
    Input["Input Sources"] --> InputTypes["Input Type Detection"]
    InputTypes -->|URL| DomainFront["DomainFronter.modifyBeforeRequest()"]
    InputTypes -->|Blob/File| DirectProcess["Direct Processing"]
    InputTypes -->|ArrayBuffer| DirectProcess
    
    DomainFront --> XHR["XMLHttpRequest with Headers"]
    XHR --> CRXData["CRX Binary Data"]
    DirectProcess --> CRXData
    
    CRXData --> CRXtoZIP["CRXtoZIP()"]
    CRXtoZIP --> FormatCheck["CRX Format Detection"]
    
    FormatCheck -->|"Cr24 v2"| CRX2["CRX2 Processing"]
    FormatCheck -->|"Cr24 v3"| CRX3["CRX3 Processing"]
    FormatCheck -->|"PK..."| ZipDirect["Direct ZIP Processing"]
    
    CRX2 --> PublicKey2["Public Key Extraction"]
    CRX3 --> PublicKey3["ProtoBuf Public Key"]
    
    PublicKey2 --> ZipExtract["ZIP Data Extraction"]
    PublicKey3 --> ZipExtract
    ZipDirect --> ZipExtract
    
    ZipExtract --> ZipReader["ZipReader"]
    ZipReader --> FileList["Entry Enumeration"]
    FileList --> Content["File Content Access"]
```

Sources: [src/lib/crx-to-zip.js:17-93](), [src/domain-fronter.js:47-58](), [src/lib/zip.js/zip.js:557-706]()

## CRX Format Processing

The `CRXtoZIP` function implemented in `src/lib/crx-to-zip.js` parses container headers, strips cryptographic wrappers, and yields standard ZIP blobs.

### CRX Format Detection and Parsing

```mermaid
flowchart TD
    Start["ArrayBuffer Input"] --> HeaderCheck["Check First 4 Bytes"]
    
    HeaderCheck -->|"50 4b 03 04"| ZipFile["Standard ZIP File"]
    HeaderCheck -->|"43 72 32 34"| CRXFile["CRX Magic 'Cr24'"]
    HeaderCheck --> Other["Check for ZIP Patterns"]
    
    CRXFile --> VersionCheck["Read Version Bytes 4-7"]
    VersionCheck -->|"02 00 00 00"| CRX2Parse["CRX2 Format Parsing"]
    VersionCheck -->|"03 00 00 00"| CRX3Parse["CRX3 Format Parsing"]
    
    CRX2Parse --> PubKeyLen["calcLength() for Public Key"]
    CRX2Parse --> SigLen["calcLength() for Signature"]
    PubKeyLen --> ZipOffset2["zipStartOffset = 16 + publicKeyLength + signatureLength"]
    
    CRX3Parse --> HeaderLen["calcLength() for CRX3 Header"]
    HeaderLen --> ZipOffset3["zipStartOffset = 12 + crx3HeaderLength"]
    ZipOffset3 --> ProtoBuf["getPublicKeyFromProtoBuf()"]
    
    ZipOffset2 --> ExtractZip["Extract ZIP Data"]
    ProtoBuf --> ExtractZip
    ZipFile --> ExtractZip
    
    ExtractZip --> BlobCreate["new Blob() with ZIP data"]
```

Sources: [src/lib/crx-to-zip.js:17-93](), [src/lib/crx-to-zip.js:94-101](), [src/lib/crx-to-zip.js:109-136]()

### Public Key Extraction and Nested Handling

The system extracts public keys differently depending on whether the file uses CRX2 or CRX3 formatting:

| Format | Structure Header | Extraction Technique |
|---|---|---|
| CRX2 | Magic (`Cr24`) + Version (2) + PubKeyLen + SigLen | `getBinaryString()` converted via `btoa()` [src/lib/crx-to-zip.js:45-52]() |
| CRX3 | Magic (`Cr24`) + Version (3) + HeaderLength + Protobuf Header | `getPublicKeyFromProtoBuf()` via varint wire-format decoding [src/lib/crx-to-zip.js:53-61]() |
| Nested CRX | CRX3 header prepended to a CRX2 container (common on Opera addons) | Recursive `CRXtoZIP()` evaluation [src/lib/crx-to-zip.js:63-84]() |

Sources: [src/lib/crx-to-zip.js:45-84](), [src/lib/crx-to-zip.js:109-209]()

## Domain Fronting for Network Access

To bypass restrictive browser extension server configurations (such as Firefox blocking response reads from Mozilla domains like `addons.mozilla.org`), the `DomainFronter` class in `src/domain-fronter.js` transparently reroutes `XMLHttpRequest` instances through designated front endpoints [src/domain-fronter.js:5-26]().

### Domain Fronting Implementation

```mermaid
flowchart TD
    Request["XMLHttpRequest.open()"] --> DomainMap["DOMAIN_FRONTS.get()"]
    
    DomainMap -->|"Match Found"| ModifyURL["url.hostname = domainFront"]
    DomainMap -->|"No Match"| DirectRequest["Direct Request"]
    
    ModifyURL --> Register["Register webRequest Listeners"]
    Register --> SendHeaders["_onBeforeSendHeaders"]
    
    SendHeaders --> HostRestore["Restore Original Host Header"]
    SendHeaders --> CacheControl["Add Cache-Control: no-cache"]
    
    HostRestore --> ResponseHeaders["_onHeadersReceived"]
    ResponseHeaders --> RedirectCheck["Check for Redirects"]
    
    RedirectCheck -->|"3xx Status"| ModifyRedirect["Apply Domain Fronting to Location"]
    RedirectCheck -->|"Other"| Complete["Request Complete"]
    
    ModifyRedirect --> Complete
    DirectRequest --> Complete
```

The domain fronting mapping registers rules for target domains:

```javascript
DOMAIN_FRONTS.set('addons.mozilla.org', 'services.addons.mozilla.org');
```
[src/domain-fronter.js:20-25]()

Sources: [src/domain-fronter.js:20-141]()

## ZIP Archive Processing

Once converted to a ZIP blob or stream, the `zip.js` core library handles directory traversal, decompression, and entry access [src/lib/zip.js/zip.js:557-706]().

### ZIP Reader Architecture

```mermaid
classDiagram
    class Reader {
        +number size
        +init(callback, onerror)
        +readUint8Array(index, length, callback, onerror)
    }
    
    class BlobReader {
        +FileReader reader
        +readUint8Array()
    }
    
    class Data64URIReader {
        +init()
        +readUint8Array()
    }
    
    class TextReader {
        +init()
        +readUint8Array()
    }
    
    class ZipReader {
        +getEntries(callback)
        +close(callback)
    }
    
    class Entry {
        +string filename
        +boolean directory
        +getData(writer, onend, onprogress, checkCrc32)
    }
    
    Reader <|-- BlobReader
    Reader <|-- Data64URIReader
    Reader <|-- TextReader
    
    ZipReader --> Entry : yields
    ZipReader --> Reader : reads from
```

Sources: [src/lib/zip.js/zip.js:111-195](), [src/lib/zip.js/zip.js:557-606](), [src/lib/zip.js/zip.js:641-706]()

### Archive Entry Extraction Flow

The archive extraction logic processes local headers, verifies methods (such as uncompressed Stored or Deflated blocks via `inflate.js`), and computes CRC32 checksums [src/lib/zip.js/zip.js:452-490]().

Sources: [src/lib/zip.js/zip.js:452-500](), [src/lib/zip.js/inflate.js:36-60]()

## Error Handling and Validation

The conversion and archive pipelines incorporate explicit error checking to catch invalid inputs or corrupted streams:

| Error Type | Trigger Condition | Code Reference |
|---|---|---|
| Invalid Header | Missing `Cr24` or valid ZIP magic bytes | [src/lib/crx-to-zip.js:35-36]() |
| Version Mismatch | Unsupported CRX version byte | [src/lib/crx-to-zip.js:41-42]() |
| Unrecognized Format | Archive structure unrecognized by `zip.js` | [src/lib/zip.js/zip.js:32-40]() |
| CRC Failure | Checksum mismatch during extraction | [src/lib/zip.js/zip.js:33]() |

Sources: [src/lib/crx-to-zip.js:35-42](), [src/lib/zip.js/zip.js:32-40]()

---

# Page: Code Formatting and Syntax Highlighting

# Code Formatting and Syntax Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/beautify/beautifier.js](src/lib/beautify/beautifier.js)
- [src/lib/beautify/beautify-json.js](src/lib/beautify/beautify-json.js)
- [src/lib/beautify/beautify.js](src/lib/beautify/beautify.js)
- [src/lib/beautify/minify.json.js](src/lib/beautify/minify.json.js)
- [src/lib/beautify/worker-beautify.js](src/lib/beautify/worker-beautify.js)
- [src/lib/prettify/prism-source-extensions.js](src/lib/prettify/prism-source-extensions.js)
- [src/lib/prettify/prism.js](src/lib/prettify/prism.js)
- [src/lib/prettify/test-prism-language-detect.js](src/lib/prettify/test-prism-language-detect.js)
- [src/lib/prettify/test-prism-li-lines.js](src/lib/prettify/test-prism-li-lines.js)
- [src/lib/prettify/test-prism-source-extensions.html](src/lib/prettify/test-prism-source-extensions.html)

</details>



This document covers the code formatting and syntax highlighting systems used in CRX Viewer to transform raw extension source files into readable, properly formatted, and syntax-highlighted displays. These systems work together to provide users with an enhanced code viewing experience when examining browser extension source code.

For information about file processing and archive extraction, see [CRX and Archive Processing](#4.1). For details about the cryptographic operations that may be applied to processed files, see [Cryptographic Operations and Certificate Parsing](#4.3).

## System Architecture Overview

The code formatting and syntax highlighting system consists of two main subsystems that work in coordination: the Prism.js-based syntax highlighting engine (`src/lib/prettify/prism.js` and `src/lib/prettify/prism-source-extensions.js`) and the js-beautify-based code formatting engine (`src/lib/beautify/beautify.js` and `src/lib/beautify/worker-beautify.js`). Both systems utilize Web Workers for performance optimization and include safety mechanisms to prevent code injection attacks.

```mermaid
graph TB
    subgraph "Code Processing Pipeline"
        RawCode["Raw Source Code"]
        
        subgraph "Beautification System"
            BeautifyJS["beautify() in beautify.js"]
            BeautifyWorker["worker-beautify.js Web Worker"]
            Beautifier["beautifier.js Library"]
            JSONBeautify["json_beautify() in beautify-json.js"]
        end
        
        subgraph "Syntax Highlighting System"
            PrismExt["prism-source-extensions.js"]
            PrismCore["prism.js Core"]
            LanguageDetect["detectLanguage()"]
            LineWrap["wrapSourceLines()"]
        end
        
        subgraph "Output Generation"
            SafeHTML["Safe HTML Output"]
            LineNumbers["Line-numbered Display"]
        end
    end
    
    RawCode --> BeautifyJS
    BeautifyJS --> BeautifyWorker
    BeautifyWorker --> Beautifier
    BeautifyWorker --> JSONBeautify
    
    Beautifier --> PrismExt
    PrismExt --> LanguageDetect
    PrismExt --> PrismCore
    PrismCore --> LineWrap
    LineWrap --> SafeHTML
    SafeHTML --> LineNumbers
```

**Architecture Overview**: The system processes raw source code through sequential beautification and syntax highlighting stages, with Web Worker isolation for performance and security.

Sources: [src/lib/beautify/beautify.js:10-115](), [src/lib/prettify/prism-source-extensions.js:32-142](), [src/lib/beautify/worker-beautify.js:15-70]()

## Syntax Highlighting System

The syntax highlighting system is built around a customized Prism.js implementation (`src/lib/prettify/prism.js`) with specific extensions for viewing untrusted source code safely (`src/lib/prettify/prism-source-extensions.js`). The core functionality is provided by `Prism.rob` namespace extensions.

```mermaid
graph TD
    subgraph "Prism.rob Code Entities"
        DetectLang["Prism.rob.detectLanguage()"]
        ExtToLang["Prism.rob.extToLanguage()"]
        HighlightSource["Prism.rob.highlightSource()"]
        WrapLines["Prism.rob.wrapSourceLines()"]
    end
    
    subgraph "Language Detection & Parsing"
        FileExt["File Extension Analysis"]
        ContentHeuristic["Content-based Detection"]
        LangMap["Language Mapping Table"]
    end
    
    subgraph "Safety Systems"
        XSSPrevention["XSS Prevention invariants"]
        SafeHTML["HTML Tag Stack Validation"]
        ProcessTag["processTag()"]
    end
    
    DetectLang --> FileExt
    DetectLang --> ContentHeuristic
    FileExt --> ExtToLang
    ExtToLang --> LangMap
    
    HighlightSource --> DetectLang
    HighlightSource --> WrapLines
    
    WrapLines --> ProcessTag
    ProcessTag --> XSSPrevention
    XSSPrevention --> SafeHTML
```

**Syntax Highlighting Flow**: Language detection drives the highlighting process, with multiple safety layers to ensure secure HTML output.

Sources: [src/lib/prettify/prism-source-extensions.js:32-142]()

### Line Numbering and HTML Safety

The `Prism.rob.wrapSourceLines()` function provides line numbering while maintaining HTML safety through careful parsing and validation [src/lib/prettify/prism-source-extensions.js:55-142](). It uses internal data structures (`tag_stack_head`, `tag_stack_tail`) and `processTag()` to balance tags across lines [src/lib/prettify/prism-source-extensions.js:98-122]().

```mermaid
graph LR
    subgraph "Line Processing Safety"
        Input["safeHtml string"]
        Parse["tag_regex parsing"]
        Validate["assert() invariants"]
        
        subgraph "Tag Stack Management"
            HeadStack["tag_stack_head[]"]
            TailStack["tag_stack_tail[]"]
            ProcessTag["processTag()"]
        end
        
        Output["<ol class='line-nums'> HTML"]
    end
    
    Input --> Parse
    Parse --> ProcessTag
    ProcessTag --> HeadStack
    ProcessTag --> TailStack
    HeadStack --> Validate
    TailStack --> Validate
    Validate --> Output
```

**Line Wrapping Safety**: The system maintains balanced HTML tags across line breaks while preventing XSS through input validation.

Sources: [src/lib/prettify/prism-source-extensions.js:55-142](), [src/lib/prettify/prism-source-extensions.js:95-122]()

## Code Beautification System

The beautification system uses the js-beautify library (`src/lib/beautify/beautifier.js` and `src/lib/beautify/beautify-json.js`) wrapped in a Web Worker architecture (`src/lib/beautify/beautify.js` and `src/lib/beautify/worker-beautify.js`) for performance and isolation. The system supports multiple code types with configurable formatting options.

```mermaid
graph TB
    subgraph "Beautification Interface Code Entities"
        BeautifyMain["beautify(options, callback)"]
        GetType["beautify.getType(filename)"]
        MessageIntercept["beautify.maybeInterceptMessageEvent()"]
    end
    
    subgraph "Worker Management"
        WorkerCheck["isWorkerAvailable flag"]
        MessageID["_messageID counter"]
        WorkerInstance["Worker instance"]
    end
    
    subgraph "Formatting Options"
        IndentSize["indent_size: 4"]
        IndentChar["indent_char: ' '"]
        PreserveNewlines["preserve_newlines: true"]
        BraceStyle["brace_style: 'collapse'"]
        WrapLength["wrap_line_length"]
    end
    
    BeautifyMain --> WorkerCheck
    BeautifyMain --> MessageID
    GetType --> BeautifyMain
    WorkerCheck --> WorkerInstance
    WorkerInstance --> IndentSize
    WorkerInstance --> IndentChar
    WorkerInstance --> PreserveNewlines
    WorkerInstance --> BraceStyle
    WorkerInstance --> WrapLength
```

**Beautification Configuration**: The system provides consistent formatting options across all supported code types through centralized configuration.

The `beautify.getType()` function determines the appropriate beautification engine based on file extensions [src/lib/beautify/beautify.js:91-106]():
- JavaScript: `.js` files → `js` beautifier [src/lib/beautify/beautify.js:94-95]()
- CSS: `.css` files → `css` beautifier [src/lib/beautify/beautify.js:96-97]()
- HTML: `.htm`, `.html`, `.xhtml` files → `html` beautifier [src/lib/beautify/beautify.js:98-101]()
- JSON: `.json` files → `json` beautifier [src/lib/beautify/beautify.js:102-103]()

Sources: [src/lib/beautify/beautify.js:46-106]()

### Web Worker Beautification Process

The Web Worker implementation (`src/lib/beautify/worker-beautify.js`) isolates the beautification process and handles both main thread and nested worker scenarios [src/lib/beautify/worker-beautify.js:23-53]().

```mermaid
sequenceDiagram
    participant MT as "Main Thread"
    participant BW as "beautify.js"
    participant WW as "worker-beautify.js"
    participant BE as "beautifier.js"
    
    MT->>BW: beautify(options, callback)
    BW->>BW: Check isWorkerAvailable
    BW->>WW: postMessage({messageID, source, type, options})
    
    WW->>WW: Extract data from event
    WW->>BE: beautify(type, source, options)
    
    alt CSS
        BE->>BE: beautifier.css(source, options)
    else HTML
        BE->>BE: beautifier.html(source, options)
    else JavaScript
        BE->>BE: beautifier.js(source, options)
    else JSON
        BE->>BE: json_beautify(source)
    end
    
    BE-->>WW: Formatted result
    WW->>BW: postMessage({messageID, result})
    BW->>MT: callback(result)
```

**Web Worker Communication**: The beautification process uses message passing with unique message IDs to handle concurrent requests safely.

Sources: [src/lib/beautify/worker-beautify.js:23-67](), [src/lib/beautify/beautify.js:64-90]()

Sources: [src/lib/beautify/beautify.js:1-115](), [src/lib/beautify/worker-beautify.js:1-70](), [src/lib/beautify/beautifier.js:1-63](), [src/lib/beautify/beautify-json.js:1-21](), [src/lib/prettify/prism-source-extensions.js:1-142]()

---

# Page: Cryptographic Operations and Certificate Parsing

# Cryptographic Operations and Certificate Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asn1lite.js](src/asn1lite.js)
- [src/lib/modern-crypto.js](src/lib/modern-crypto.js)
- [src/lib/sha256.js](src/lib/sha256.js)
- [src/lib/spark-md5.min.js](src/lib/spark-md5.min.js)
- [src/lib/uint8arraywriter.js](src/lib/uint8arraywriter.js)
- [src/mozcose.js](src/mozcose.js)
- [src/test-asn1.html](src/test-asn1.html)
- [src/testdata/cose.sig](src/testdata/cose.sig)
- [src/testdata/mozilla.rsa](src/testdata/mozilla.rsa)

</details>



This document covers the cryptographic subsystem responsible for parsing and validating digital certificates and signatures within CRX and extension package files. The system handles Mozilla's COSE (CBOR Object Signing and Encryption) format signatures, ASN.1/DER certificate processing via `asn1lite.js`, and cryptographic hash calculations for file integrity verification using `ModernCrypto`.

For general file processing and archive handling, see [CRX and Archive Processing](#4.1). For code formatting and syntax highlighting operations, see [Code Formatting and Syntax Highlighting](#4.2).

Sources: [src/mozcose.js:1-154](), [src/asn1lite.js:1-295](), [src/lib/modern-crypto.js:1-50]()

## Certificate Processing Pipeline

The certificate processing system operates in two main phases: signature format detection and certificate data extraction. The system handles both raw DER-encoded X.509 certificates and certificates embedded within Mozilla COSE signatures.

```mermaid
flowchart TD
    Input["Binary Certificate Data"] --> Detect["Format Detection"]
    
    Detect -->|"DER Format"| DERPath["Direct ASN.1 Parsing"]
    Detect -->|"COSE Format"| COSEPath["COSE Signature Parsing"]
    Detect -->|"Unknown"| Error["Parse Error"]
    
    COSEPath --> ExtractCert["parseMozCOSE"]
    ExtractCert --> DERCert["Extracted DER Certificate"]
    DERCert --> DERPath
    
    DERPath --> ASN1Parse["parseDERTLVs"]
    ASN1Parse --> CertParse["parseCertificate"]
    CertParse --> Subject["Subject Information"]
    
    Subject --> CN["Common Name"]
    Subject --> OU["Organizational Unit"]
```
Sources: [src/mozcose.js:105-148](), [src/asn1lite.js:140-157](), [src/test-asn1.html:18-43]()

## COSE Signature Parser (`mozcose.js`)

The `parseMozCOSE` function implements Mozilla's variant of COSE signature parsing [src/mozcose.js:105-148](). It extracts DER-encoded certificates from CBOR-encoded signature containers using helper functions like `decodeInitial` [src/mozcose.js:23-84]() and `decodeValue` [src/mozcose.js:86-95]() to navigate the nested binary format.

| Component | Purpose | Code Symbol / Function |
|-----------|---------|------------------------|
| CBOR Initial Byte Decoder | Parses CBOR major types and lengths | `decodeInitial` [src/mozcose.js:23-84]() |
| CBOR Value Matcher | Validates major types and expected values | `decodeValue` [src/mozcose.js:86-95]() |
| COSE Signature Parser | Extracts certificates from COSE structure | `parseMozCOSE` [src/mozcose.js:105-148]() |
| Certificate Locator | Locates DER certificate data via Key ID | `kid=4` check [src/mozcose.js:142-144]() |

The parser follows Mozilla's specific COSE structure:
1. CBOR Tag 98 (`cose-sign`) [src/mozcose.js:110]()
2. Array with four elements: protected headers, unprotected headers, payload (`null`), signatures array [src/mozcose.js:116-119]()
3. Each signature contains protected/unprotected headers and signature bytes [src/mozcose.js:127-130]()
4. Certificate data is stored in the `kid` (Key ID) map entry with key `4` [src/mozcose.js:142-144]()

```mermaid
graph TD
    COSEInput["COSE Signature Bytes"] --> CBORTag["CBOR Tag 98 Detection"]
    CBORTag --> MainArray["4-Element Array Parse"]
    
    MainArray --> Protected["Protected Headers"]
    MainArray --> Unprotected["Unprotected Headers"]  
    MainArray --> Payload["Payload Null"]
    MainArray --> Signatures["Signatures Array"]
    
    Signatures --> SigLoop["For Each Signature"]
    SigLoop --> SigArray["3-Element Signature Array"]
    
    SigArray --> SigProtected["Signature Protected Headers"]
    SigArray --> SigUnprotected["Signature Unprotected Headers"]
    SigArray --> SigBytes["Signature Bytes"]
    
    SigProtected --> MapParse["parseInitial Map"]
    MapParse --> KeySearch["Search Key ID 4"]
    KeySearch --> DERBytes["Extract DER Certificate"]
```
Sources: [src/mozcose.js:12-148]()

## ASN.1 Certificate Parser (`asn1lite.js`)

The ASN.1 parser provides DER (Distinguished Encoding Rules) decoding for X.509 certificates. It implements a lightweight ASN.1 decoder in `asn1lite.js` focused on extracting certificate subject information without external libraries.

### TLV Structure Processing

The parser operates on Tag-Length-Value (TLV) structures via `parseDERTLV` [src/asn1lite.js:66-122]() and `parseDERTLVs` [src/asn1lite.js:140-157]() with support for universal and context-specific tag classes:

```mermaid
graph LR
    TLVInput["DER Bytes"] --> TagParse["parseDERTLV Tag Parsing"]
    TagParse --> LengthParse["Length Parsing"]  
    LengthParse --> ValueParse["Value Extraction"]
    
    ValueParse --> Universal["Universal Types"]
    ValueParse --> Context["Context-Specific Class"]
    
    Universal --> SEQUENCE["SEQUENCE Type 16"]
    Universal --> SET["SET Type 17"]
    Universal --> OID["OBJECT IDENTIFIER Type 6"]
    Universal --> UTF8["UTF8String Type 12"]
    Universal --> PrintableString["PrintableString Type 19"]
```
Sources: [src/asn1lite.js:66-122](), [src/asn1lite.js:140-157]()

### Certificate Subject Extraction

The certificate parser targets subject information extraction using OID mapping:
- Common Name: `2.5.4.3` (`OID_ID_AT_COMMONNAME` [src/asn1lite.js:27]())
- Organizational Unit: `2.5.4.11` (`OID_ID_AT_ORGANIZATIONALUNITNAME` [src/asn1lite.js:29]())

Helper functions `parseOID` [src/mozcose.js/../src/asn1lite.js:166-181]() and `parseDirectoryString` [src/asn1lite.js:190-205]() convert raw TLV values into JavaScript arrays and strings.

Sources: [src/asn1lite.js:24-30](), [src/asn1lite.js:166-205]()

## Hash Calculation System (`modern-crypto.js`)

The `ModernCrypto` module [src/lib/modern-crypto.js:15-50]() provides hash calculation utilities using the Web Crypto API (`crypto.subtle.digest`) with fallback support for MD5 via the `SparkMD5` library [src/lib/spark-md5.min.js:1]() and SHA-256 via CryptoJS (`src/lib/sha256.js`).

```mermaid
graph TD
    HashInput["Uint8Array Data"] --> AlgoSelect{"Hash Algorithm"}
    
    AlgoSelect -->|"MD5"| SparkMD5["SparkMD5.ArrayBuffer.hash"]
    AlgoSelect -->|"SHA-1"| WebCrypto1["crypto.subtle.digest SHA-1"]
    AlgoSelect -->|"SHA-256"| WebCrypto256["crypto.subtle.digest SHA-256"]
    AlgoSelect -->|"SHA-384"| WebCrypto384["crypto.subtle.digest SHA-384"]
    AlgoSelect -->|"SHA-512"| WebCrypto512["crypto.subtle.digest SHA-512"]
    
    SparkMD5 --> HexOutput["Hexadecimal String"]
    WebCrypto1 --> BinaryHash["Binary Hash Buffer"]
    WebCrypto256 --> BinaryHash
    WebCrypto384 --> BinaryHash
    WebCrypto512 --> BinaryHash
    
    BinaryHash --> HexConvert["binaryToHex"]
    HexConvert --> HexOutput
```
Sources: [src/lib/modern-crypto.js:15-50](), [src/lib/spark-md5.min.js:1](), [src/lib/sha256.js:1-16]()

## Testing and Validation

The test suite in `test-asn1.html` [src/test-asn1.html:1-85]() validates both COSE and ASN.1 parsing pathways using sample test files:

| Test File | Format | Expected Subject Result |
|-----------|--------|-------------------------|
| `testdata/cose.sig` [src/testdata/cose.sig:1]() | COSE Signature | `{"OU": "Production", "CN": "crxviewer-firefox@robwu.nl"}` [src/test-asn1.html:74]() |
| `testdata/mozilla.rsa` [src/testdata/mozilla.rsa:1]() | DER Certificate | `{"OU": "Production", "CN": "crxviewer-firefox@robwu.nl"}` [src/test-asn1.html:74]() |

The `fetchData` [src/test-asn1.html:60-71]() and `verify` [src/test-asn1.html:45-58]() helper functions confirm that parsing yields identical certificate attributes across different input container formats.

Sources: [src/test-asn1.html:45-84](), [src/testdata/mozilla.rsa:1](), [src/testdata/cose.sig:1]()

---

# Page: Build and Development System

# Build and Development System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [external/builder.js](external/builder.js)
- [make.js](make.js)
- [package.json](package.json)

</details>



This document explains the build pipeline, development dependencies, and multi-platform distribution system that enables CRX Viewer to function as both a browser extension across multiple platforms and as a web-based demo application.

The build system handles conditional compilation, asset processing, and platform-specific packaging for Chrome, Firefox, Opera, and web deployment targets. For deep technical details on build orchestration and preprocessing, see [Build System and Packaging](#5.1). For information regarding test suites and browser compatibility shims, see [Testing and Browser Compatibility](#5.2).

## Build Architecture Overview

The CRX Viewer build system uses a custom preprocessor and build orchestration tool to generate platform-specific distributions from a shared codebase. The system consists of two primary components: a build orchestrator (`make.js`) and a preprocessing engine (`external/builder.js`).

```mermaid
graph TB
    subgraph "Source Code"
        SRC["src/"]
        MANIFESTS["Platform Manifests"]
        ASSETS["Assets & Icons"]
        LESS["crxviewer.less"]
    end
    
    subgraph "Build System"
        MAKE["make.js"]
        BUILDER["external/builder.js"]
        LESSC["LESS Compiler"]
    end
    
    subgraph "Build Targets"
        CHROME["Chrome Build<br/>dist/chrome/"]
        FIREFOX["Firefox Build<br/>dist/firefox/"]
        OPERA["Opera Build<br/>dist/opera/"]
        WEB["Web Build<br/>dist/web/"]
    end
    
    subgraph "Packages"
        CHROME_ZIP["crxviewer.zip"]
        FIREFOX_ZIP["crxviewer_firefox.zip"]
        OPERA_ZIP["crxviewer_opera.zip"]
        WEB_DEMO["Web Demo"]
    end
    
    SRC --> MAKE
    MANIFESTS --> MAKE
    ASSETS --> MAKE
    LESS --> LESSC
    
    MAKE --> BUILDER
    BUILDER --> CHROME
    BUILDER --> FIREFOX  
    BUILDER --> OPERA
    BUILDER --> WEB
    
    LESSC --> CHROME
    LESSC --> FIREFOX
    LESSC --> OPERA
    LESSC --> WEB
    
    CHROME --> CHROME_ZIP
    FIREFOX --> FIREFOX_ZIP
    OPERA --> OPERA_ZIP
    WEB --> WEB_DEMO
```

**Sources:** [make.js:1-222](), [external/builder.js:1-187](), [package.json:1-20]()

## Build System and Packaging

The build pipeline compiles platform-specific extensions (`dist/chrome/`, `dist/firefox/`, `dist/opera/`) and the standalone web demo (`dist/web/`) using `make.js` [make.js:20-23]() and `external/builder.js` [external/builder.js:38-186](). It incorporates conditional defines (`CHROME`, `FIREFOX`, `OPERA`, `WEB`) and packages the output into distributable `.zip` archives via 7-Zip [make.js:148]().

For detailed information on build targets, orchestration functions, preprocessing directives, and file linting, see [Build System and Packaging](#5.1).

**Sources:** [make.js:20-23](), [make.js:130-222](), [external/builder.js:38-186]()

## Testing and Browser Compatibility

The development system includes dedicated in-browser test suites (such as `test-search-tools.htm` and `test-asn1.html`) and prism highlighting validation tests [make.js:86-90]() to verify parser correctness and search logic independently of the main extension runtime. 

For detailed information on test pages, validation logic, and browser compatibility shims, see [Testing and Browser Compatibility](#5.2).

**Sources:** [make.js:85-90]()

## Development Dependencies and Environment

The development environment relies on Node.js and configuration packages defined in `package.json` [package.json:1-20]().

### Dependencies and Tools

| Dependency | Purpose | Source Reference |
|------------|---------|------------------|
| `shelljs` | Cross-platform shell execution for `make.js` | [package.json:18]() |
| `less` | LESS stylesheet compiler with strict math support | [package.json:17](), [make.js:79]() |
| `7-Zip` | External CLI tool for generating platform `.zip` packages | [make.js:148](), [make.js:168]() |
| `git` | Version hash generation for build metadata | [make.js:32-36]() |

### Version Management

Version strings injected during the build process are extracted dynamically from the local Git repository history using `git log` [make.js:32-36]().

```mermaid
graph LR
    GIT["git log --format=%H -n1"] --> HASH["Git Hash String"]
    HASH --> DEF["VERSION Build Define"]
```

**Sources:** [package.json:1-20](), [make.js:32-36]()

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [external/builder.js](external/builder.js)
- [make.js](make.js)
- [package.json](package.json)

</details>



This section documents the build system architecture that transforms the CRX Viewer source code into distributable browser extensions for multiple platforms. The build system handles conditional compilation, file preprocessing, CSS compilation, and platform-specific packaging via `make.js` [make.js:1-222]() and `external/builder.js` [external/builder.js:38-186]().

For information about browser-specific manifest configurations, see [Multi-Browser Support](#3.1). For details about development dependencies and polyfills, see [Testing and Browser Compatibility](#5.2).

## Build Orchestration

The build system is orchestrated by `make.js`, a Node.js script that uses the ShellJS library (`require('shelljs/make')`) to provide cross-platform build commands [make.js:1-13](). The system defines core directories (`ROOT_DIR`, `BUILD_DIR`, `SRC_DIR`, `CHROME_BUILD_DIR`, `OPERA_BUILD_DIR`, `FIREFOX_BUILD_DIR`, `WEB_BUILD_DIR`) and file extension whitelist rules (`ALLOWED_FILES`) [make.js:17-30]().

### Build Targets and Directory Structure

```mermaid
graph TD
    Root["ROOT_DIR"] --> SRC["SRC_DIR<br/>src/"]
    Root --> BUILD["BUILD_DIR<br/>dist/"]
    
    BUILD --> Chrome["CHROME_BUILD_DIR<br/>dist/chrome/"]
    BUILD --> Opera["OPERA_BUILD_DIR<br/>dist/opera/"]
    BUILD --> Firefox["FIREFOX_BUILD_DIR<br/>dist/firefox/"]
    BUILD --> Web["WEB_BUILD_DIR<br/>dist/web/"]
    
    SRC --> ManifestChrome["manifest.json"]
    SRC --> ManifestOpera["manifest_opera.json"]
    SRC --> ManifestFirefox["manifest_firefox.json"]
    
    Chrome --> ZipChrome["target.chrome() → ../crxviewer.zip"]
    Opera --> ZipOpera["target.opera() → ../crxviewer_opera.zip"]
    Firefox --> ZipFirefox["target.firefox() → ../crxviewer_firefox.zip"]
```

**Build Directory Structure and Packaging (`target.chrome()`, `target.opera()`, `target.firefox()`)**

The build system defines specific output directories for each platform and generates compressed packages using `7z` compression [make.js:17-30](). Each target invokes `build(setup, dest_dir)` to process source files through conditional compilation and copy platform-specific resources [make.js:76-80]().

Sources: [make.js:17-30](), [make.js:147-149](), [make.js:167-169](), [make.js:188-190]()

### Build Configuration System

The configuration builder function `getBuildConfig(options)` establishes base build rules and applies platform-specific overrides [make.js:38-68](). It queries the git repository via `getVersionString()` to embed the current commit hash into `VERSION` [make.js:32-36]().

```mermaid
graph LR
    Config["getBuildConfig(options)"] --> Defines["defines:<br/>CHROME / FIREFOX / OPERA / WEB<br/>VERSION: getVersionString()"]
    Config --> MkDirs["mkdirs:<br/>dest_dir + 'icons'"]
    Config --> Copy["copy:<br/>SRC_DIR + 'lib' → dest<br/>SRC_DIR + 'icons/*.png' → dest/icons"]
    Config --> Preprocess["preprocess:<br/>SRC_DIR + '*.html' → dest<br/>SRC_DIR + '*.js' → dest<br/>SRC_DIR + 'lib/crx-to-zip.js' → dest/lib"]
    
    Defines --> OverrideDefines["options.defines override"]
    Copy --> OverrideCopy["options.copy override"]
    Preprocess --> OverridePreprocess["options.preprocess override"]
```

**Build Configuration Flow (`getBuildConfig`)**

The configuration system merges base settings with platform definitions.

Sources: [make.js:38-68](), [make.js:32-36]()

## File Preprocessing System

The preprocessing engine in `external/builder.js` (`preprocess()`) implements a subset of the Firefox preprocessor, supporting conditional compilation directives within JavaScript, HTML, and CSS source files [external/builder.js:38-186]().

### Preprocessing Directives

| Directive | Purpose | Example |
|-----------|---------|---------|
| `#if` | Conditional inclusion | `#if CHROME` [external/builder.js:123] |
| `#elif` | Alternative condition | `#elif FIREFOX` [external/builder.js:127] |
| `#else` | Default case | `#else` [external/builder.js:138] |
| `#endif` | End conditional block | `#endif` [external/builder.js:147] |
| `#include` | File inclusion | `#include lib/common.js` [external/builder.js:158] |
| `#expand` | Variable expansion | `#expand __VERSION__` [external/builder.js:153] |
| `#error` | Build-time error | `#error "Unsupported"` [external/builder.js:163] |

Sources: [external/builder.js:38-186]()

### Preprocessing State Machine

```mermaid
stateDiagram-v2
    [*] --> STATE_NONE
    STATE_NONE --> STATE_IF_TRUE: "#if condition == true"
    STATE_NONE --> STATE_IF_FALSE: "#if condition == false"
    
    STATE_IF_TRUE --> STATE_ELSE_FALSE: "#else"
    STATE_IF_TRUE --> STATE_NONE: "#endif"
    STATE_IF_TRUE --> STATE_IF_TRUE: "#elif condition == true"
    STATE_IF_TRUE --> STATE_ELSE_FALSE: "#elif condition == false"
    STATE_IF_FALSE --> STATE_ELSE_TRUE: "#else"
    STATE_IF_FALSE --> STATE_NONE: "#endif"
    STATE_IF_FALSE --> STATE_IF_TRUE: "#elif condition == true"
    STATE_IF_FALSE --> STATE_IF_FALSE: "#elif condition == false"
    
    STATE_ELSE_TRUE --> STATE_NONE: "#endif"
    STATE_ELSE_FALSE --> STATE_NONE: "#endif"
```

**Preprocessing State Machine (`preprocess`)**

The preprocessor maintains state (`STATE_NONE`, `STATE_IF_FALSE`, `STATE_ELSE_TRUE`, `STATE_IF_TRUE`, `STATE_ELSE_FALSE`) on a stack to track nested blocks [external/builder.js:95-152]().

Sources: [external/builder.js:95-152]()

### Preprocessing Operations

The build system executes directory creation, file copying, and preprocessing via `build(setup, output_root_dir)` [make.js:76-80]().

```mermaid
graph TD
    Build["build(setup, output_root_dir)"] --> Clean["cleanDirectory(output_root_dir)"]
    Clean --> BuilderBuild["builder.build(setup)"]
    BuilderBuild --> Less["exec('lessc --strict-math=on src/crxviewer.less output/crxviewer.css')"]
    
    BuilderBuild --> PreprocessCall["preprocess(inFilename, outFilename, defines)"]
    PreprocessCall --> Read["fs.readFileSync(inFilename)"]
    PreprocessCall --> Eval["vm.runInNewContext(code, defines)"]
    PreprocessCall --> Write["fs.writeFileSync(outFilename, out)"]
```

**File Processing Pipeline (`build`, `preprocess`)**

Build orchestration invokes `cleanDirectory()` [make.js:69-74](), `builder.build()` [external/builder.js:187](), and LESS compilation [make.js:79]().

Sources: [make.js:76-80](), [external/builder.js:38-186]()

## Platform-Specific Build Processes

Each build target executes customized post-processing steps and calls `lintDir()` to validate output integrity [make.js:92-121]().

### Chrome Extension Build

```mermaid
graph TD
    Chrome["target.chrome()"] --> SetupChrome["getBuildConfig(CHROME: true)"]
    SetupChrome --> BuildChrome["build(setup, CHROME_BUILD_DIR)"]
    BuildChrome --> RmFirefox["removeFirefoxSpecificFiles()"]
    BuildChrome --> RmTestsChrome["removeTestFiles()"]
    BuildChrome --> ZipChrome["exec('7z a ../crxviewer.zip * -tzip')"]
    ZipChrome --> LintChrome["lintDir(CHROME_BUILD_DIR)"]
```

**Chrome Extension Build Process (`target.chrome`)**

The Chrome build targets `CHROME_BUILD_DIR`, removes `domain-fronter.js` via `removeFirefoxSpecificFiles()` [make.js:82-84](), strips test artifacts via `removeTestFiles()` [make.js:85-90](), and bundles the directory into `crxviewer.zip` [make.js:130-150]().

Sources: [make.js:130-150](), [make.js:82-90]()

### Firefox Add-on Build

```mermaid
graph TD
    Firefox["target.firefox()"] --> SetupFirefox["getBuildConfig(FIREFOX: true)"]
    SetupFirefox --> CopyManifest["cp(manifest_firefox.json → manifest.json)"]
    CopyManifest --> BuildFirefox["build(setup, FIREFOX_BUILD_DIR)"]
    BuildFirefox --> RmTestsFirefox["removeTestFiles()"]
    BuildFirefox --> RmServiceWorker["rm('service_worker.js')"]
    RmServiceWorker --> ZipFirefox["exec('7z a ../crxviewer_firefox.zip * -tzip')"]
    ZipFirefox --> LintFirefox["lintDir(FIREFOX_BUILD_DIR)"]
```

**Firefox Add-on Build Process (`target.firefox`)**

The Firefox target copies `manifest_firefox.json` to `manifest.json` [make.js:182](), removes `service_worker.js` because Firefox utilizes event pages instead of service workers [make.js:187](), and generates `crxviewer_firefox.zip` [make.js:172-191]().

Sources: [make.js:172-191]()

### Web Demo Build

```mermaid
graph TD
    Web["target.web()"] --> SetupWeb["Custom setup definition (WEB: true)"]
    SetupWeb --> CopyWeb["Copy search-worker.js, search-tools.js, lib/, chrome-platform-info.js, asn1lite.js, mozcose.js"]
    CopyWeb --> PreprocessWeb["Preprocess crxviewer.html, crxviewer.js, cws_pattern.js, lib/crx-to-zip.js"]
    PreprocessWeb --> BuildWeb["build(setup, WEB_BUILD_DIR)"]
    BuildWeb --> LintWeb["lintDir(WEB_BUILD_DIR)"]
```

**Web Demo Build Process (`target.web`)**

The web target bundles a standalone version omitting extension background scripts and context menu handlers [make.js:193-222]().

Sources: [make.js:193-222]()

## Build Quality Assurance

### File Validation System

The linting function `lintDir(dest_dir)` validates output directories for configuration regressions [make.js:92-121]().

```mermaid
graph TD
    Lint["lintDir(dest_dir)"] --> Find["find(dest_dir)"]
    Find --> DotCheck["Check for dot files /\/\.[^\/]*$/"]
    Find --> UnprocessedCheck["Check for unprocessed directives grep('//#')"]
    Find --> AllowedCheck["Check against ALLOWED_FILES whitelist"]
    
    DotCheck --> Warn1["echo(WARNING: Found dot file)"]
    UnprocessedCheck --> Warn2["echo(WARNING: unprocessed text)"]
    AllowedCheck --> Warn3["echo(WARNING: Unrecognized file)"]
```

**Build Validation Process (`lintDir`)**

`lintDir` inspects every generated file against `ALLOWED_FILES` (`manifest.json`, `.css`, `.html`, `.js`, `.png`) and scans for unexpanded preprocessor tokens [make.js:24-30](), [make.js:92-121]().

Sources: [make.js:92-121](), [make.js:24-30]()

### Build Dependencies

Development dependencies are declared in `package.json` [package.json:1-20]():

| Dependency | Version | Purpose |
|------------|---------|---------|
| `less` | ^2.7.1 | CSS preprocessing [package.json:17]() |
| `shelljs` | ^0.8.5 | Cross-platform shell execution [package.json:18]() |

External CLI dependencies required by `make.js` include `7z` for archiving [make.js:148](), `git` for version extraction [make.js:34](), and `lessc` for stylesheet compilation [make.js:79]().

Sources: [package.json:16-19](), [make.js:34](), [make.js:79](), [make.js:148]()

## CSS Compilation System

The build pipeline compiles `src/crxviewer.less` into `crxviewer.css` using `lessc` with strict math rules enabled [make.js:79]():

```javascript
exec(ROOT_DIR + '/node_modules/.bin/lessc --strict-math=on "' + SRC_DIR + 'crxviewer.less" "' + output_root_dir + 'crxviewer.css"');
```

Sources: [make.js:79]()

---

# Page: Testing and Browser Compatibility

# Testing and Browser Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asn1lite.js](src/asn1lite.js)
- [src/background.js](src/background.js)
- [src/lib/prettify/test-prism-language-detect.js](src/lib/prettify/test-prism-language-detect.js)
- [src/lib/prettify/test-prism-li-lines.js](src/lib/prettify/test-prism-li-lines.js)
- [src/lib/prettify/test-prism-source-extensions.html](src/lib/prettify/test-prism-source-extensions.html)
- [src/mozcose.js](src/mozcose.js)
- [src/search-tools.js](src/search-tools.js)
- [src/search-tools.less](src/search-tools.less)
- [src/test-asn1.html](src/test-asn1.html)
- [src/test-search-tools.htm](src/test-search-tools.htm)

</details>



## Purpose and Scope

This document details the in-browser test suites and cross-browser compatibility layers utilized in CRX Viewer. The architecture ensures robust validation of internal logic—such as text search, ASN.1/COSE parsing, and syntax highlighting—via specialized HTML test harnesses. Additionally, it documents browser compatibility shims and platform-specific background handlers that manage discrepancies across Chrome, Firefox, and Opera extension runtimes.

---

## 1. In-Browser Test Suites

CRX Viewer relies on dedicated HTML test pages executed directly within browser contexts to verify core utility modules without requiring external build-time test runners.

### Search Tools Test Suite

The search engine logic [src/search-tools.js:54-940]() is validated using `src/test-search-tools.htm` [src/test-search-tools.htm:1-227](). This harness verifies regular expression indexing, line and column offset mapping, multi-line result splitting, and directional navigation (`findNext`, `findPrev`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TestHarness["TestSearchRunner"]
        AssertionLogic["AssertEqualMatcher"]
    end
    
    subgraph "CodeEntitySpace"
        TestScript["src/test-search-tools.htm"] -->|Instantiates| EngineLogic["SearchEngineLogic src/search-tools.js:54"]
        EngineLogic -->|Computes Line Offsets| LineOffsets["lineOffsets src/search-tools.js:78"]
        EngineLogic -->|Executes Queries| RunQuery["runQuery src/search-tools.js:156"]
        EngineLogic -->|Navigates Matches| NavMethods["findNext / findPrev src/search-tools.js:106-136"]
        AssertionLogic -->|Validates Output| Serialize["serializeResult src/test-search-tools.htm:20"]
    end
    
    TestScript -.-> TestHarness
    Serialize -.-> AssertionLogic
```

Sources: [src/test-search-tools.htm:1-227](), [src/search-tools.js:54-156]()

### ASN.1 and COSE Certificate Parser Tests

Certificate and signature verification routines (`asn1lite.js` and `mozcose.js`) are tested via `src/test-asn1.html` [src/test-asn1.html:1-85](). The harness loads test fixtures (`testdata/cose.sig` and `testdata/mozilla.rsa`) and asserts correct decoding of DER-encoded TLVs and Mozilla COSE signature structures.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CertificateParserTest["CertificateParserTestRunner"]
        FileFixtureLoader["TestFixtureLoader"]
    end
    
    subgraph "CodeEntitySpace"
        HTMLRunner["src/test-asn1.html"] -->|Loads Blob| FetchData["fetchData src/test-asn1.html:60"]
        FetchData -->|Decodes TLVs| ParseDER["parseDERTLVs src/asn1lite.js:140"]
        FetchData -->|Parses COSE| ParseMoz["parseMozCOSE src/mozcose.js:105"]
        ParseDER -->|Validates OIDs & Strings| ASN1Module["asn1lite.js src/asn1lite.js:1-296"]
        ParseMoz -->|Extracts Subject Info| MozCOSEModule["mozcose.js src/mozcose.js:1-155"]
    end
    
    HTMLRunner -.-> CertificateParserTest
    FetchData -.-> FileFixtureLoader
```

Sources: [src/test-asn1.html:1-85](), [src/asn1lite.js:140-157](), [src/mozcose.js:105-148]()

### Syntax Highlighting and Language Detection Tests

Prism-based syntax highlighting and extension mapping logic are tested through dedicated test scripts:
- `src/lib/prettify/test-prism-li-lines.js` [src/lib/prettify/test-prism-li-lines.js:1-133]() validates `Prism.rob.highlightSource()`.
- `src/lib/prettify/test-prism-language-detect.js` [src/lib/prettify/test-prism-language-detect.js:1-74]() tests `Prism.rob.detectLanguage()` against recognized extension mappings and language dictionaries.

Sources: [src/lib/prettify/test-prism-li-lines.js:1-133](), [src/lib/prettify/test-prism-language-detect.js:1-74](), [src/lib/prettify/test-prism-source-extensions.html:1-13]()

---

## 2. Browser Compatibility Shims and Polyfills

CRX Viewer implements compatibility layers to smooth out discrepancies between Chrome, Firefox, and Opera extension APIs.

### Storage Sync Compatibility Architecture

Different browsers exhibit varying levels of support for `chrome.storage.sync`. The polyfill logic ensures robust fallback behaviors.

```mermaid
flowchart TD
    Start["Extension Startup"] --> CheckAPI["Check chrome.storage.sync availability"]
    
    CheckAPI -->|"API Missing"| Fallback1["chrome.storage.sync = chrome.storage.local"]
    CheckAPI -->|"API Present"| TestSync["Test sync.get(null) call"]
    
    TestSync -->|"Error in callback"| SetFlag["isNotSupportedForSure = true"] 
    TestSync -->|"Success"| RestoreMethods["Restore original sync methods"]
    
    SetFlag --> Fallback2["chrome.storage.sync = chrome.storage.local"]
    
    RestoreMethods --> CheckEmpty["Check if sync storage empty"]
    CheckEmpty -->|"Has data"| Complete["Setup complete"]
    CheckEmpty -->|"Empty"| Migrate["Copy from storage.local to storage.sync"]
    
    Migrate --> Complete
    Fallback1 --> Complete
    Fallback2 --> Complete
```

Sources: [src/storage-sync-polyfill.js:16-51]()

### Background Script Platform-Specific Workarounds

In `src/background.js`, conditional preprocessing directives (`//#if FIREFOX`) and runtime feature detections handle platform-specific behaviors such as download handling and event page listener registrations:

- **Firefox Tab Filters**: Firefox implementations of `chrome.tabs.onUpdated` require try-catch blocks around filter objects due to API evolution differences across versions (`bugzil.la/1713819`, `bugzil.la/1329507`, `bugzil.la/1680279`) [src/background.js:78-88]().
- **Event Page Suspension Management**: To prevent listeners from un-registering after suspension in older Firefox builds, alarm-based wakeup routines are scheduled [src/background.js:107-114]().

Sources: [src/background.js:15-114]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asn1lite.js](src/asn1lite.js)
- [src/crxviewer.js](src/crxviewer.js)
- [src/cws_pattern.js](src/cws_pattern.js)
- [src/domain-fronter.js](src/domain-fronter.js)
- [src/lib/crx-to-zip.js](src/lib/crx-to-zip.js)
- [src/mozcose.js](src/mozcose.js)
- [src/popup.html](src/popup.html)
- [src/test-asn1.html](src/test-asn1.html)

</details>



This page serves as a comprehensive glossary for the CRX Viewer project, defining codebase-specific terms, architectural abbreviations, domain concepts, and technical acronyms used across the extension source code and documentation.

## Term Definitions and Code Pointers

| Term / Concept | Description | Code Pointers |
| --- | --- | --- |
| **CRX** | The file format used by Google Chrome (and Chromium-based browsers) for distributing and installing browser extensions. It encapsulates a zip archive with prepended header metadata (`Cr24`, CRX2, or CRX3). | `src/lib/crx-to-zip.js` [src/lib/crx-to-zip.js:16-93]() |
| **XPI** | Cross-Platform Installer; the file format used by Mozilla Firefox and other Gecko-based browsers (and Thunderbird) for extensions, which is structurally a standard ZIP archive. | `src/cws_pattern.js` [src/cws_pattern.js:78-104]() |
| **NEX** | Opera's legacy extension format (similar to CRX files used by Chromium). Supported via specialized installation triggers and viewers. | `src/crxviewer.js` [src/crxviewer.js:175-180](), `src/popup.html` [src/popup.html:50-52]() |
| **CWS** | Chrome Web Store, the official marketplace for Google Chrome extensions. The application parses its URLs to extract extension IDs and fetch CRX download links. | `src/cws_pattern.js` [src/cws_pattern.js:18-25]() |
| **AMO** | Add-ons Mozilla Organization (`addons.mozilla.org`), the official repository for Firefox extensions and themes. | `src/cws_pattern.js` [src/cws_pattern.js:38-51]() |
| **ATN** | Add-ons Thunderbird Network (`addons.thunderbird.net`), the official extension marketplace for Thunderbird add-ons. | `src/cws_pattern.js` [src/cws_pattern.js:53-59]() |
| **MEA** | Microsoft Edge Addons store, the repository for Microsoft Edge browser extensions. | `src/cws_pattern.js` [src/cws_pattern.js:27-30]() |
| **OWS** | Opera Add-ons Store (`addons.opera.com`), the marketplace gallery for Opera browser extensions. | `src/cws_pattern.js` [src/cws_pattern.js:32-36]() |
| **COSE** | CBOR Object Signing and Encryption. Used in modern Mozilla XPI/signed extension packages to encapsulate signatures and cryptographic keys. | `src/mozcose.js` [src/mozcose.js:105-148]() |
| **EOCD** | End of Central Directory record in ZIP archives, marking the logical end of the central directory structure. | `src/crxviewer.js` |
| **Domain Fronting** | A networking technique that hides the true destination host of an HTTPS request by using a permitted front domain in the SNI/TLS handshake while specifying the target host in the HTTP `Host` header. Used in CRX Viewer to bypass restrictive fetch policies on Mozilla domains. | `src/domain-fronter.js` [src/domain-fronter.js:5-117]() |
| **Page Action** | A browser extension action that appears inside the address bar (or toolbar) contextually based on the current page URL rather than globally for all pages. | `src/cws_pattern.js` [src/cws_pattern.js:61-67]() |
| **DeclarativeContent** | A legacy extension API used to take actions (such as showing a page action) based on URL patterns or CSS selectors without requiring content script injection into every page. | `src/cws_pattern.js` [src/cws_pattern.js:64-64]() |
| **Generic Type** | A high-level file categorization classification (`code`, `markup`, `images`, `locales`, `misc`) derived from file extensions and paths to allow bulk filtering in the UI file list. | `src/crxviewer.js` [src/crxviewer.js:127-163]() |
| **gcount** | Generic type count; the numerical badge indicator shown next to file filter checkboxes representing how many files match a specific generic type category. | `src/crxviewer.js` [src/crxviewer.js:117-123]() |
| **Content Verifier** | Logic verifying package signatures, public keys, and cryptographic hashes (`sha256`, `spark-md5`) associated with extension packages. | `src/lib/crx-to-zip.js` [src/lib/crx-to-zip.js:44-61]() |
| **Embedded Zip** | A scenario where a file extraction step encounters a nested container (such as a CRX file wrapped inside another CRX structure or nested archive fragment). | `src/lib/crx-to-zip.js` [src/lib/crx-to-zip.js:63-84]() |
| **Advanced Opener** | The background or utility routing logic that intercepts store navigation requests and launches the viewer interface with parsed parameters. | `src/crxviewer.js` [src/crxviewer.js:125-125]() |
| **Platform ID** | A numeric identifier representing target operating systems or CPU architectures used when querying platform-specific builds from marketplaces like AMO. | `src/cws_pattern.js` [src/cws_pattern.js:84-100]() |

Sources: `src/crxviewer.js`, `src/cws_pattern.js`, `src/lib/crx-to-zip.js`, `src/domain-fronter.js`, `src/mozcose.js`, `src/popup.html`

---

## Architecture-to-Code Mapping

The following diagram bridges the natural language concepts of external marketplaces and internal processing layers to their corresponding code entities within the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CWS["Chrome Web Store"]
        AMO["Mozilla Add-ons"]
        CRX["CRX Binary Container"]
        COSE["COSE Signature"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CWS_P["cws_pattern.js / get_crx_url()"]
        AMO_P["cws_pattern.js / get_xpi_url()"]
        CRX_Z["crx-to-zip.js / CRXtoZIP()"]
        MOZ_C["mozcose.js / parseMozCOSE()"]
    end

    CWS --> CWS_P
    AMO --> AMO_P
    CRX --> CRX_Z
    COSE --> MOZ_C
```

Sources: `src/cws_pattern.js`, `src/lib/crx-to-zip.js`, `src/mozcose.js`

---

## Security & Parsing Pipeline Concepts

```mermaid
graph LR
    subgraph Parsing ["Parsing Workflow"]
        RawFile["Raw ArrayBuffer"] --> CheckHeader{"Check Header"}
        CheckHeader -->|Cr24 / CRX2 / CRX3| ParseCRX["cr-to-zip.js"]
        CheckHeader -->|CBOR Tag 98| ParseCOSE["mozcose.js"]
        CheckHeader -->|DER TLV| ParseASN1["asn1lite.js"]
    end

    ParseCRX --> ExtractZip["zip.js Archive Extraction"]
    ParseCOSE --> ExtractCert["Extract DER Certificate"]
    ExtractCert --> ParseASN1
```

Sources: `src/lib/crx-to-zip.js`, `src/mozcose.js`, `src/asn1lite.js`