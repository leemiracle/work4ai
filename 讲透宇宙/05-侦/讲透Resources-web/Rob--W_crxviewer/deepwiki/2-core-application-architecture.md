<!-- source: DeepWiki mcp.deepwiki.com · repo Rob--W/crxviewer · page 2 Core Application Architecture · fetched 2026-11-16 -->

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

