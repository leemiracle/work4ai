<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_config.yml](_config.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

de4js is a browser-based JavaScript deobfuscator and unpacker that transforms obfuscated, minified, or encoded JavaScript code into readable format. The system operates as a Progressive Web App (PWA) built with Jekyll static site generation, providing both online and offline capabilities for analyzing and cleaning JavaScript code.

This document covers the overall system architecture and core components of de4js. For specific build configuration details, see [Build System](#5.1). For information about the browser extension functionality, see [Browser Extension](#7). For detailed component documentation, see [Architecture](#4).

## System Architecture

The de4js system consists of four primary architectural layers: the static site foundation, the client-side web application, the deobfuscation processing engine, and optional external enhancements.

### Core System Components

```mermaid
graph TB
    subgraph "Static Site Foundation"
        Jekyll["Jekyll Site Generator<br/>_config.yml"]
        Layouts["_layouts/default.html<br/>Main UI Template"]
        Assets["assets/<br/>CSS, Images, Icons"]
    end
    
    subgraph "Client Application Layer"
        MainJS["main.js<br/>Application Controller"]
        ServiceWorker["sw.js<br/>PWA Service Worker"]
        Workbox["workbox-config.js<br/>Caching Strategy"]
    end
    
    subgraph "Processing Engine"
        Workers["worker/<br/>decode.js, format.js"]
        CoreLib["lib/<br/>Core Algorithms"]
        ConfigData["_data/<br/>methods.yml, options.yml"]
    end
    
    subgraph "External Enhancements"
        UserScript["userscript/<br/>de4js_helper.user.js"]
        ThirdParty["third_party/<br/>External Libraries"]
    end
    
    Jekyll --> Layouts
    Jekyll --> Assets
    Layouts --> MainJS
    MainJS --> ServiceWorker
    MainJS --> Workers
    Workers --> CoreLib
    Workers --> ConfigData
    ServiceWorker --> Workbox
    UserScript -.-> MainJS
    ThirdParty --> CoreLib
```

Sources: [_config.yml:1-33](), [package.json:1-42](), [README.md:1-136]()

### Deobfuscation Processing Pipeline

The system processes JavaScript code through a multi-stage pipeline that handles detection, decoding, formatting, and output generation.

```mermaid
graph LR
    subgraph "Input Processing"
        TextInput["Direct Text Input"]
        FileUpload["File Upload Handler"]
        URLFetch["Remote URL Fetcher"]
        DragDrop["Drag & Drop Interface"]
    end
    
    subgraph "Main Thread Controller"
        MainController["main.js<br/>Application Orchestrator"]
        AutoDetect["Automatic Detection<br/>methods.yml configuration"]
        MethodSelect["Manual Method Selection<br/>options.yml configuration"]
    end
    
    subgraph "Worker Thread Processing"
        DecodeWorker["worker/decode.js<br/>Deobfuscation Processing"]
        FormatWorker["worker/format.js<br/>Code Formatting"]
    end
    
    subgraph "Core Algorithm Library"
        ObfuscatorIO["lib/obfuscatorio.js<br/>Obfuscator.io decoder"]
        ArrayDecode["lib/arraydecode.js<br/>Array-based decoder"]
        CleanSource["lib/cleansource.js<br/>General cleaner"]
        Utils["lib/utils.js<br/>Common utilities"]
    end
    
    subgraph "Output Generation"
        Beautify["js-beautify integration<br/>Code formatting"]
        Highlight["highlight.js integration<br/>Syntax highlighting"]
        Results["Formatted Output<br/>Download capability"]
    end
    
    TextInput --> MainController
    FileUpload --> MainController
    URLFetch --> MainController
    DragDrop --> MainController
    
    MainController --> AutoDetect
    MainController --> MethodSelect
    MainController --> DecodeWorker
    
    DecodeWorker --> ObfuscatorIO
    DecodeWorker --> ArrayDecode
    DecodeWorker --> CleanSource
    DecodeWorker --> Utils
    
    DecodeWorker --> FormatWorker
    FormatWorker --> Beautify
    FormatWorker --> Highlight
    FormatWorker --> Results
```

Sources: [README.md:19-37](), Package.json dependencies section

## Key Functional Components

### Static Site Generation

de4js uses Jekyll as its static site generator, configured through `_config.yml` with the `jekyll-theme-hacker` theme. The build process is orchestrated through npm scripts that combine Jekyll site generation with Workbox service worker generation.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Jekyll Config | `_config.yml` | Site metadata, build configuration |
| Main Layout | `_layouts/default.html` | Primary UI template |
| Build Scripts | `package.json` | npm build automation |
| Workbox Config | `workbox-config.js` | Service worker generation |

Sources: [_config.yml:1-33](), [package.json:6-11]()

### Progressive Web App Features

The system implements PWA capabilities through a service worker (`sw.js`) generated by Workbox CLI. This enables offline functionality, caching strategies, and app-like behavior in browsers.

```mermaid
graph TB
    subgraph "PWA Infrastructure"
        ServiceWorker["sw.js<br/>Service Worker Entry Point"]
        WorkboxConfig["workbox-config.js<br/>Caching Rules & Strategies"]
        Manifest["manifest.webmanifest<br/>App Metadata"]
    end
    
    subgraph "Caching Strategy"
        Precache["Static Asset Precaching<br/>CSS, JS, Images"]
        RuntimeCache["Runtime Caching<br/>Dynamic Content"]
        OfflineSupport["Offline Fallbacks<br/>Network-first strategy"]
    end
    
    subgraph "Build Integration"
        WorkboxCLI["workbox-cli<br/>npm dependency"]
        BuildScript["npm run build<br/>Jekyll + Workbox"]
        Generated["Generated sw.js<br/>Final service worker"]
    end
    
    ServiceWorker --> WorkboxConfig
    WorkboxConfig --> Precache
    WorkboxConfig --> RuntimeCache
    WorkboxConfig --> OfflineSupport
    
    WorkboxCLI --> BuildScript
    BuildScript --> Generated
    Generated --> ServiceWorker
```

Sources: [package.json:7-8](), [package.json:39]()

### Deobfuscation Engine

The core deobfuscation functionality is implemented across multiple specialized modules in the `lib/` directory, each targeting specific obfuscation methods:

| Module | Purpose | Supported Formats |
|--------|---------|-------------------|
| `obfuscatorio.js` | Obfuscator.io decoder | Obfuscator.io output |
| `arraydecode.js` | Array-based deobfuscation | Javascript Obfuscator, Free JS Obfuscator |
| `cleansource.js` | General code cleaning | Various minification formats |
| `utils.js` | Common utilities | Shared functionality |

Sources: [README.md:24-37]()

### External Integrations

de4js integrates with external services and libraries to enhance its capabilities:

- **JS Nice Integration**: Optional enhancement via userscript for advanced code analysis
- **Third-party Libraries**: Mathematical expression evaluation, code beautification, syntax highlighting
- **Build Dependencies**: Babel transpilation, ESLint code quality, Workbox PWA functionality

Sources: [README.md:7-17](), [package.json:37-40]()

## Technology Stack

### Frontend Technologies
- **Jekyll**: Static site generation with Ruby-based templating
- **Progressive Web App**: Service worker-based offline functionality
- **Web Workers**: Background processing for CPU-intensive deobfuscation
- **ES6+ JavaScript**: Modern JavaScript with Babel transpilation

### Build and Development
- **npm**: Package management and build script orchestration  
- **Workbox CLI**: Service worker generation and caching strategies
- **Docker**: Containerized development environment support
- **ESLint**: Code quality and style enforcement

### Third-party Dependencies
- **js-beautify**: JavaScript code formatting
- **highlight.js**: Syntax highlighting for output
- **mathjs**: Mathematical expression evaluation
- **clipboard.js**: Copy-to-clipboard functionality

Sources: [package.json:1-42](), [README.md:50-92](), [_config.yml:1-33]()

---

