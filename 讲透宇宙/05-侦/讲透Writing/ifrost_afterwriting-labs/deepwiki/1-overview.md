<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- afterwriting.zip
- bundle/js/afterwriting.js
- gfx/icons/dev/fquerysandbox.svg
- gfx/icons/dev/test.svg
- html/afterwriting.html
- html/index.html
- index.html
- js/utils/common.js
- package-lock.json
- package.json

</details>



This document provides an introduction to the afterwriting-labs project, a comprehensive toolkit for post-processing screenplays written in the Fountain format. 'afterwriting labs offers a variety of features for screenwriters, including PDF generation, screenplay analysis, statistics, and more, available through web, offline, and command-line interfaces.

For detailed build instructions and development setup, see [Development](#5). For CLI usage information, see [Command Line Interface](#6.1).

## What is 'afterwriting labs?

'afterwriting labs is a toolkit for processing screenplays written in the Fountain format, a plain text markup syntax designed for screenwriting. The project provides tools for converting Fountain scripts to properly formatted PDF documents, analyzing screenplay content, and displaying various statistics. It operates as both a web application and a command-line tool.

Sources: [package.json:1-87](), [README.md:1-36]()

## Key Features

The core functionality of 'afterwriting labs includes:

| Feature | Description |
|---------|-------------|
| **PDF Generation** | Convert Fountain screenplays to industry-standard formatted PDF documents |
| **Screenplay Analysis** | Extract information about number of pages, action/dialogue time, and locations |
| **Statistics** | Analyze location distribution, page balance, dialogue, and more |
| **Experimental Features** | Script pulse visualization, character identification, and other tools |
| **File Storage** | Support for local storage, Dropbox, and Google Drive integration |
| **Fountain Editor** | Basic screenplay editor with auto-complete functionality |
| **Format Conversion** | Import .fdx (Final Draft) files into Fountain format |

Sources: [README.md:8-19](), [package.json:4-9]()

## System Architecture

'afterwriting labs follows a modular, plugin-based architecture that separates concerns into well-defined components. The system uses a Bootstrap mechanism to initialize the application and load the necessary plugins.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["Command Line (awc.js)"]
        WebApp["Web Application (index.html)"]
        Offline["Offline App (afterwriting.html)"]
    end

    subgraph "Core Framework"
        Bootstrap["Bootstrap System"]
        Context["Protoplast Context"]
        PluginSystem["Plugin System"]
    end

    subgraph "Plugins"
        Editor["Editor Plugin"]
        Stats["Stats Plugin"]
        Preview["Preview Plugin"]
        IO["IO Plugin"]
        Settings["Settings Plugin"]
        Info["Info Plugin"]
        Monitor["Monitor Plugin"]
    end

    subgraph "Core Components"
        ScriptModel["Script Model"]
        FountainParser["Fountain Parser"]
        FountainLiner["Fountain Liner"]
        PdfMaker["PDF Maker"]
        TextStats["Text Stats"]
    end

    subgraph "Storage Services"
        LocalStorage["Local Storage"]
        Dropbox["Dropbox API"]
        GoogleDrive["Google Drive API"]
    end

    CLI --> Bootstrap
    WebApp --> Bootstrap
    Offline --> Bootstrap
    
    Bootstrap --> Context
    Context --> PluginSystem
    
    PluginSystem --> Editor
    PluginSystem --> Stats
    PluginSystem --> Preview
    PluginSystem --> IO
    PluginSystem --> Settings
    PluginSystem --> Info
    PluginSystem --> Monitor
    
    Editor --> ScriptModel
    IO --> ScriptModel
    
    ScriptModel --> FountainParser
    ScriptModel --> FountainLiner
    
    Preview --> PdfMaker
    PdfMaker --> FountainParser
    PdfMaker --> TextStats
    
    IO --> LocalStorage
    IO --> Dropbox
    IO --> GoogleDrive
```

Sources: [package.json:74-84](), [html/index.html:1-21](), [html/afterwriting.html:1-19]()

## Application Entry Points

'afterwriting labs can be accessed through multiple entry points:

1. **Web Application**: The primary interface, hosted at [afterwriting.com](http://afterwriting.com)
2. **Offline Application**: A downloadable package for local use
3. **Command Line Interface (CLI)**: A Node.js CLI for scripting and automation

### Web and Offline Interfaces

Both web and offline interfaces use the same core codebase but with slight differences in initialization. The web interface provides cloud storage options like Dropbox and Google Drive integration, while the offline version focuses on local file operations.

```mermaid
graph LR
    subgraph "Web Interface"
        WebIndex["index.html"]
        AfterwritingJS["afterwriting.js"]
        CSS["afterwriting.css"]
    end

    subgraph "Offline Interface"
        OfflineIndex["afterwriting.html"]
        ZipPackage["afterwriting.zip"]
    end

    subgraph "Shared Components"
        PDFJS["pdf.min.js"]
        CoreLibs["Core Libraries"]
    end

    WebIndex --> AfterwritingJS
    WebIndex --> CSS
    WebIndex --> PDFJS
    
    OfflineIndex --> AfterwritingJS
    OfflineIndex --> CSS
    OfflineIndex --> PDFJS
    
    ZipPackage --> OfflineIndex
```

Sources: [html/index.html:1-21](), [html/afterwriting.html:1-19](), [index.html:1-21](), [afterwriting.zip]()

### Command Line Interface (CLI)

The CLI provides a way to access 'afterwriting labs functionality through the command line, particularly for PDF generation and script analysis. It's installed via npm and exposed through the `afterwriting` command.

```mermaid
graph TD
    NPM["npm package: afterwriting"]
    CLI["CLI Entry Point (awc.js)"]
    CoreModules["Core Modules"]
    PDFGen["PDF Generation"]
    Stats["Script Analysis"]
    
    NPM --> CLI
    CLI --> CoreModules
    CoreModules --> PDFGen
    CoreModules --> Stats
```

Sources: [package.json:16-18](), [README.md:21-25]()

## Core Components

'afterwriting labs is built around several key components that handle different aspects of screenplay processing.

### Script Model and Parsing

The Script Model is the central component that manages screenplay content. It works with the Fountain Parser to convert Fountain syntax into a structured format that other components can work with.

```mermaid
graph LR
    ScriptModel["Script Model"]
    FountainParser["aw-parser"]
    FountainLiner["aw-liner"]
    
    FountainInput["Fountain Text Input"]
    StructuredData["Structured Script Data"]
    
    FountainInput --> ScriptModel
    ScriptModel --> FountainParser
    FountainParser --> StructuredData
    StructuredData --> FountainLiner
    FountainLiner --> ScriptModel
```

Sources: [package.json:75-76]()

### PDF Generation

The PDF generation pipeline converts Fountain screenplays into formatted PDF documents according to industry standards.

```mermaid
graph TD
    subgraph "Input"
        FountainScript["Fountain Script"]
        Settings["PDF Settings"]
    end

    subgraph "Processing"
        Parser["Fountain Parser"] 
        PdfController["PDF Controller"]
        PdfMaker["PDF Maker"]
        Liner["Fountain Liner"]
        PDFKit["PDFKit Library"]
    end

    subgraph "Output"
        PDF["PDF Document"]
    end

    FountainScript --> Parser
    Parser --> Liner
    Liner --> PdfMaker
    Settings --> PdfMaker
    PdfController --> PdfMaker
    PdfMaker --> PDFKit
    PDFKit --> PDF
```

Sources: [package.json:81]()

### Storage System

The storage system provides interfaces for loading and saving screenplays from various sources, including local storage, Dropbox, and Google Drive.

```mermaid
graph LR
    subgraph "IO Controllers"
        OpenController["Open Controller"]
        SaveController["Save Controller"]
    end

    subgraph "IO Model"
        IOModel["IO Model"]
        ScriptModel["Script Model"]
    end

    subgraph "Storage Services"
        LocalStorage["Local Storage"]
        Dropbox["Dropbox API"]
        GoogleDrive["Google Drive API"]
    end

    OpenController --> IOModel
    SaveController --> IOModel
    IOModel --> ScriptModel
    
    OpenController --> LocalStorage
    OpenController --> Dropbox
    OpenController --> GoogleDrive
    
    SaveController --> LocalStorage
    SaveController --> Dropbox
    SaveController --> GoogleDrive
```

Sources: [package.json:40](), [package.json:79-80]()

## Plugin Architecture

'afterwriting labs uses a plugin architecture to organize functionality into discrete, manageable modules. This design allows for easy extension and maintenance of the codebase.

```mermaid
graph TD
    subgraph "Core Framework"
        Bootstrap["Bootstrap"]
        PluginSystem["Plugin System"]
        Context["Protoplast Context"]
    end

    subgraph "Plugins"
        EditorPlugin["Editor Plugin"]
        StatsPlugin["Stats Plugin"]
        PreviewPlugin["Preview Plugin"]
        IoPlugin["IO Plugin"]
        SettingsPlugin["Settings Plugin"]
        InfoPlugin["Info Plugin"]
        MonitorPlugin["Monitor Plugin"]
    end

    subgraph "Plugin Dependencies"
        RequireJS["RequireJS"]
        jQuery["jQuery"]
        D3["D3.js"]
        Handlebars["Handlebars"]
        PDFKit["PDFKit"]
        Protoplast["Protoplast"]
    end

    Bootstrap --> PluginSystem
    PluginSystem --> EditorPlugin
    PluginSystem --> StatsPlugin
    PluginSystem --> PreviewPlugin
    PluginSystem --> IoPlugin
    PluginSystem --> SettingsPlugin
    PluginSystem --> InfoPlugin
    PluginSystem --> MonitorPlugin

    Context --> PluginSystem

    RequireJS --> Context
    jQuery --> EditorPlugin
    jQuery --> IoPlugin
    D3 --> StatsPlugin
    Handlebars --> PluginSystem
    PDFKit --> PreviewPlugin
    Protoplast --> Context
```

Each plugin is responsible for a specific feature set and can be developed, tested, and maintained independently:

| Plugin | Responsibility |
|--------|----------------|
| Editor | Fountain text editing capabilities |
| Stats | Script analysis and statistics |
| Preview | PDF preview and generation |
| IO | File operations (open/save) |
| Settings | Application configuration |
| Info | Application information and help |
| Monitor | Performance monitoring and debugging |

Sources: [package.json:74-84]()

## Version and Release Information

The current version of 'afterwriting labs is 1.17.3, released on December 28, 2020. The project is maintained under the MIT license.

Sources: [package.json:2-3](), [js/utils/common.js:1-8](), [README.md:28-36]()

## Where to Go Next

For more detailed information about specific aspects of 'afterwriting labs, refer to the following wiki pages:

- [Project Structure](#1.1) - Organization of the codebase
- [Getting Started](#1.2) - Installation and basic usage
- [Core Architecture](#2) - Detailed architecture information
- [Features](#3) - Comprehensive feature documentation
- [Development](#5) - Guide for developers
- [CLI](#6) - Command-line interface documentation

---

