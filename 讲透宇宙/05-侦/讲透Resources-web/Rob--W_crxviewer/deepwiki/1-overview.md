<!-- source: DeepWiki mcp.deepwiki.com · repo Rob--W/crxviewer · page 1 Overview · fetched 2026-11-16 -->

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

